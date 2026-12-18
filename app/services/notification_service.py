"""Notification delivery service with quiet hours, global toggle, and HTML-safe Telegram messaging."""

import logging
from aiogram import Bot
from aiogram.exceptions import TelegramAPIError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud
from app.db.models import Reminder, User
from app.utils.datetime_utils import (
    escape_html,
    format_clock_time,
    to_local,
    is_in_quiet_hours,
    adjust_for_quiet_hours,
    utc_now,
    to_utc,
)
from app.bot.keyboards.inline import get_notification_actions_keyboard

logger = logging.getLogger(__name__)


async def deliver_reminder_notification(
    bot: Bot,
    session: AsyncSession,
    reminder: Reminder,
    user: User
) -> str:
    """
    Deliver reminder notification to Telegram user.
    Returns one of:
      - "SENT": successfully delivered
      - "DELAYED": shifted to end of quiet hours (keep reminder ACTIVE at new due_at)
      - "SKIPPED_DISABLED": user disabled global notifications
      - "FAILED": Telegram API error
    """
    settings = user.settings if user else None
    user_tz = settings.timezone if settings else "Europe/Moscow"
    time_fmt = settings.time_format if settings else "24h"

    if settings and not settings.notifications_enabled:
        logger.info(f"Skipping notification for reminder {reminder.id}: user disabled notifications.")
        return "SKIPPED_DISABLED"

    now_utc = utc_now()
    now_local = to_local(now_utc, user_tz)

    # Check quiet hours
    disable_sound = False
    if settings and settings.quiet_hours_enabled:
        if is_in_quiet_hours(now_local, settings.quiet_start, settings.quiet_end):
            if settings.quiet_action == "delay":
                shifted_local = adjust_for_quiet_hours(now_local, settings.quiet_end or "07:00")
                shifted_utc = to_utc(shifted_local, user_tz)
                await crud.update_reminder_due_at(session, reminder.id, shifted_utc, status="ACTIVE")
                logger.info(f"Reminder {reminder.id} delayed until quiet_end: {shifted_local}")
                return "DELAYED"
            else:
                disable_sound = True

    due_local = to_local(reminder.due_at, user_tz)
    time_str = format_clock_time(due_local, time_fmt)
    rec_line = "\n🔁 <i>Повторяющееся</i>" if reminder.is_recurring else ""

    text_msg = (
        f"🔔 <b>НАПОМИНАНИЕ</b>\n\n"
        f"<b>{escape_html(reminder.text)}</b>\n\n"
        f"⏰ {time_str}{rec_line}"
    )

    reply_markup = get_notification_actions_keyboard(reminder.id)

    try:
        await bot.send_message(
            chat_id=user.telegram_id,
            text=text_msg,
            reply_markup=reply_markup,
            parse_mode="HTML",
            disable_notification=disable_sound
        )
        await crud.create_notification_log(
            session=session,
            reminder_id=reminder.id,
            user_id=user.id,
            scheduled_at=reminder.due_at,
            status="SENT"
        )
        return "SENT"
    except TelegramAPIError as e:
        logger.error(f"Failed to send Telegram notification for reminder {reminder.id}: {e}")
        await crud.create_notification_log(
            session=session,
            reminder_id=reminder.id,
            user_id=user.id,
            scheduled_at=reminder.due_at,
            status="FAILED",
            error_message=str(e)
        )
        return "FAILED"
