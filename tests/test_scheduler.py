"""Unit tests for background scheduler and duplicate notification prevention."""

import pytest
import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from unittest.mock import AsyncMock

from app.db import crud
from app.db.models import User
from app.services.reminder_service import create_new_reminder
from app.services.scheduler_service import SchedulerService


@pytest.mark.asyncio
async def test_scheduler_processes_due_reminders(test_db_session: AsyncSession, test_user: User, mock_bot):
    past_dt_local = datetime.datetime(2026, 8, 15, 10, 0, 0)
    reminder = await create_new_reminder(
        session=test_db_session,
        user=test_user,
        text="Срочная задача",
        target_dt_local=past_dt_local
    )

    scheduler = SchedulerService(bot=mock_bot)
    await scheduler.process_due_reminders(session=test_db_session)

    mock_bot.send_message.assert_called_once()
    
    fetched = await crud.get_reminder_by_id(test_db_session, reminder.id)
    assert fetched.status == "COMPLETED"


@pytest.mark.asyncio
async def test_scheduler_no_duplicate_notifications(test_db_session: AsyncSession, test_user: User, mock_bot):
    past_dt_local = datetime.datetime(2026, 8, 15, 10, 0, 0)
    await create_new_reminder(
        session=test_db_session,
        user=test_user,
        text="Одноразовое сообщение",
        target_dt_local=past_dt_local
    )

    scheduler = SchedulerService(bot=mock_bot)
    
    # First tick processes the reminder
    await scheduler.process_due_reminders(session=test_db_session)
    assert mock_bot.send_message.call_count == 1

    # Second tick immediately afterwards finds 0 due reminders because status is COMPLETED
    await scheduler.process_due_reminders(session=test_db_session)
    assert mock_bot.send_message.call_count == 1  # count remains 1


@pytest.mark.asyncio
async def test_scheduler_event_driven_sleep_and_wake_hook(test_db_session: AsyncSession, test_user: User, mock_bot):
    from app.db import database as db_module
    from app.utils.datetime_utils import utc_now, to_local

    scheduler = SchedulerService(bot=mock_bot)

    # No upcoming reminders -> capped at 6h idle safety window
    assert scheduler._compute_sleep_seconds(None) == 21600.0

    # Upcoming reminder 2h from now -> ~7200.5s
    now_ref = datetime.datetime(2026, 12, 24, 12, 0, 0)
    assert scheduler._compute_sleep_seconds(now_ref + datetime.timedelta(hours=2), now_utc=now_ref) == pytest.approx(7200.5, abs=0.2)

    # Create future reminder and verify process_due_reminders returns its due_at
    future_local = to_local(utc_now() + datetime.timedelta(hours=3), test_user.settings.timezone)
    created = await create_new_reminder(
        session=test_db_session,
        user=test_user,
        text="Future check",
        target_dt_local=future_local,
    )
    next_due = await scheduler.process_due_reminders(session=test_db_session)
    assert next_due is not None
    assert abs((next_due.replace(tzinfo=None) - created.due_at.replace(tzinfo=None)).total_seconds()) < 2.0

    # Wake callback fires when reminder changes
    scheduler._wake_event.clear()
    db_module.set_scheduler_wake_callback(scheduler.notify_schedule_changed)
    try:
        assert not scheduler._wake_event.is_set()
        db_module.notify_scheduler_changed()
        assert scheduler._wake_event.is_set()
    finally:
        db_module.set_scheduler_wake_callback(None)


@pytest.mark.asyncio
async def test_init_db_falls_back_to_sqlite_when_primary_db_fails(tmp_path):
    from app.db import database as db_module

    orig_engine = db_module.engine
    orig_using_fallback = db_module.using_fallback_db
    orig_reason = db_module.fallback_reason

    class _FailingEngine:
        url = "postgresql+asyncpg://user:pass@ep-fake.neon.tech/neondb"

        def begin(self):
            raise RuntimeError("Your account or project has exceeded the quota")

        async def dispose(self):
            return None

    fb_path = tmp_path / "fb.db"
    fb_engine = None
    try:
        db_module.engine = _FailingEngine()
        db_module.using_fallback_db = False
        db_module.fallback_reason = None

        await db_module.init_db(fallback_url=f"sqlite+aiosqlite:///{fb_path.as_posix()}")
        fb_engine = db_module.engine
        assert db_module.using_fallback_db is True
        assert "exceeded the quota" in (db_module.fallback_reason or "")

        async with db_module.AsyncSessionLocal() as session:
            user = await crud.get_or_create_user(session, telegram_id=999000111, first_name="FallbackTest")
            assert user.telegram_id == 999000111
            fetched = await crud.get_user_by_telegram_id(session, 999000111)
            assert fetched is not None
            assert fetched.first_name == "FallbackTest"
    finally:
        if fb_engine is not None and fb_engine is not orig_engine:
            await fb_engine.dispose()
        db_module.engine = orig_engine
        db_module.AsyncSessionLocal.configure(bind=orig_engine)
        db_module.using_fallback_db = orig_using_fallback
        db_module.fallback_reason = orig_reason
