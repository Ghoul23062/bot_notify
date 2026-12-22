"""Notification delivery service with quiet hours, global toggle, and localized HTML-safe Telegram messaging."""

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
from app.utils.i18n import t, normalize_lang
from app.bot.keyboards.inline import get_notification_actions_keyboard

logger = logging.getLogger(__name__)


async def deliver_reminder_notification(
    bot: Bot,
    session: AsyncSession,
    reminder: Reminder,
    user: User
) -> str:
    """
    Deliver reminder notification to Telegram user in their chosen language ('uk' or 'ru').
    Returns one of: "SENT", "DELAYED", "SKIPPED_DISABLED", "FAILED".
    """
    settings = user.settings if user else None
    user_tz = settings.timezone if settings else "Europe/Kyiv"
    time_fmt = settings.time_format if settings else "24h"
    lang = normalize_lang(settings.language if settings else "uk")

    if settings and not settings.notifications_enabled:
        logger.info(f"Skipping notification for reminder {reminder.id}: user disabled notifications.")
        return "SKIPPED_DISABLED"

    now_utc = utc_now()
    now_local = to_local(now_utc, user_tz)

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
    rec_part = f" • {t('recurring_tag', lang)}" if reminder.is_recurring else ""

    text_msg = (
        f"{t('notification_title', lang)}\n\n"
        f"📌 <b>{escape_html(reminder.text)}</b>\n"
        f"⏰ {time_str}{rec_part}"
    )

    reply_markup = get_notification_actions_keyboard(reminder.id, lang=lang)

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
