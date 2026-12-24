"""Event-driven background scheduler that sleeps until the next due reminder."""

import asyncio
import datetime
import logging
from typing import Optional
from aiogram import Bot
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db.database import AsyncSessionLocal, set_scheduler_wake_callback, release_idle_connections
from app.db import crud
from app.utils.datetime_utils import utc_now
from app.services.notification_service import deliver_reminder_notification
from app.services.reminder_service import calculate_next_occurrence

logger = logging.getLogger(__name__)


class SchedulerService:
    def __init__(self, bot: Bot):
        self.bot = bot
        self._task: Optional[asyncio.Task] = None
        self._running = False
        self._wake_event = asyncio.Event()
        self._idle_safety_seconds = 6 * 3600

    def notify_schedule_changed(self) -> None:
        """Wake scheduler immediately so it recalculates the next due timestamp."""
        self._wake_event.set()

    def _compute_sleep_seconds(
        self,
        next_due: Optional[datetime.datetime],
        now_utc: Optional[datetime.datetime] = None,
    ) -> float:
        """Compute bounded sleep interval until the earliest due reminder."""
        if next_due is None:
            return float(self._idle_safety_seconds)
        now_ref = now_utc or utc_now()
        next_naive = next_due.replace(tzinfo=None)
        now_naive = now_ref.replace(tzinfo=None)
        delta = (next_naive - now_naive).total_seconds()
        if delta <= 0:
            return 1.0
        return min(delta + 0.5, float(self._idle_safety_seconds))

    async def start(self):
        """Start event-driven background scheduler loop."""
        self._running = True
        set_scheduler_wake_callback(self.notify_schedule_changed)
        self._task = asyncio.create_task(self._poll_loop())
        logger.info("Background reminder scheduler started (event-driven smart sleep).")

    async def stop(self):
        """Stop background scheduler cleanly."""
        self._running = False
        set_scheduler_wake_callback(None)
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        logger.info("Background reminder scheduler stopped.")

    async def _poll_loop(self):
        """Sleep until the earliest due reminder (or wake signal) and release idle DB pools."""
        while self._running:
            self._wake_event.clear()
            try:
                next_due = await self.process_due_reminders()
            except Exception as e:
                logger.error(f"Error during scheduler processing loop: {e}", exc_info=True)
                try:
                    await asyncio.wait_for(self._wake_event.wait(), timeout=60.0)
                except asyncio.TimeoutError:
                    pass
                continue

            sleep_sec = self._compute_sleep_seconds(next_due)
            if sleep_sec > 60.0:
                await release_idle_connections()
            try:
                await asyncio.wait_for(self._wake_event.wait(), timeout=sleep_sec)
            except asyncio.TimeoutError:
                pass

    async def process_due_reminders(self, session: Optional[AsyncSession] = None) -> Optional[datetime.datetime]:
        """Query due items, lock them, send notifications, handle recurrences, and return next due timestamp."""
        if session is not None:
            return await self._process_with_session(session)
        async with AsyncSessionLocal() as db_session:
            return await self._process_with_session(db_session)

    async def _process_with_session(self, session: AsyncSession) -> Optional[datetime.datetime]:
        now_utc = utc_now()
        due_reminders = await crud.get_due_reminders(session, now_utc)

        if not due_reminders:
            return await crud.get_next_due_timestamp(session)

        logger.info(f"Found {len(due_reminders)} due reminders to process.")

        for reminder in due_reminders:
            user = reminder.user
            user_tz = user.settings.timezone if (user and user.settings) else "Europe/Moscow"

            old_status = reminder.status
            reminder.status = "PROCESSING"
            await session.commit()

            outcome = await deliver_reminder_notification(
                bot=self.bot,
                session=session,
                reminder=reminder,
                user=user
            )

            # If shifted to end of quiet hours, deliver_reminder_notification already set new due_at & ACTIVE
            if outcome == "DELAYED":
                continue

            if outcome == "FAILED":
                # Restore previous status so it can be retried on next tick (unless recurring)
                await crud.update_reminder_status(session, reminder.id, old_status)
                continue

            # Outcome is SENT or SKIPPED_DISABLED
            if reminder.is_recurring and reminder.recurrence_rule:
                next_due = calculate_next_occurrence(reminder.due_at, reminder.recurrence_rule, user_tz)
                # Advance past current time to prevent catch-up spam after prolonged downtime
                safety = 0
                while next_due and next_due <= now_utc and safety < 500:
                    next_due = calculate_next_occurrence(next_due, reminder.recurrence_rule, user_tz)
                    safety += 1

                if next_due and (not reminder.recurrence_end_at or next_due <= reminder.recurrence_end_at):
                    await crud.update_reminder_due_at(session, reminder.id, next_due, status="ACTIVE")
                else:
                    await crud.update_reminder_status(session, reminder.id, "COMPLETED")
            else:
                await crud.update_reminder_status(session, reminder.id, "COMPLETED")

        return await crud.get_next_due_timestamp(session)
