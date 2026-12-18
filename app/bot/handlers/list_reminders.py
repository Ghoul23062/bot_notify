"""Handlers for viewing active reminders list (/list) and today's schedule (/today)."""

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.exceptions import TelegramBadRequest
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud
from app.db.models import User
from app.utils.datetime_utils import escape_html, utc_now, to_local, format_clock_time
from app.bot.keyboards.inline import (
    get_reminders_list_keyboard,
    get_main_menu_keyboard,
    NUMBER_EMOJIS
)
from app.bot.keyboards.callbacks import NavigationCallback

router = Router()


@router.message(Command("list"))
async def cmd_list(message: Message, user: User, user_tz: str, session: AsyncSession):
    """Handle /list command."""
    time_fmt = user.settings.time_format if user.settings else "24h"
    await show_reminders_list(message, user.id, user_tz, session, page=0, time_format=time_fmt)


@router.message(Command("today"))
async def cmd_today(message: Message, user: User, user_tz: str, session: AsyncSession):
    """Handle /today command."""
    time_fmt = user.settings.time_format if user.settings else "24h"
    await show_today_reminders(message, user.id, user_tz, session, page=0, time_format=time_fmt)


@router.callback_query(NavigationCallback.filter(F.target == "list"))
async def nav_list(call: CallbackQuery, callback_data: NavigationCallback, user: User, user_tz: str, session: AsyncSession):
    """Show active reminders via callback navigation immediately answering query."""
    await call.answer()
    time_fmt = user.settings.time_format if user.settings else "24h"
    await show_reminders_list(call, user.id, user_tz, session, page=callback_data.page, time_format=time_fmt)


@router.callback_query(NavigationCallback.filter(F.target == "today"))
async def nav_today(call: CallbackQuery, callback_data: NavigationCallback, user: User, user_tz: str, session: AsyncSession):
    """Show today's reminders via callback navigation immediately answering query."""
    await call.answer()
    time_fmt = user.settings.time_format if user.settings else "24h"
    await show_today_reminders(call, user.id, user_tz, session, page=callback_data.page, time_format=time_fmt)


async def _send_or_edit(target, text: str, reply_markup):
    if isinstance(target, Message):
        await target.answer(text, parse_mode="HTML", reply_markup=reply_markup)
    else:
        try:
            await target.message.edit_text(text, parse_mode="HTML", reply_markup=reply_markup)
        except TelegramBadRequest as e:
            if "message is not modified" not in str(e).lower():
                raise


async def show_reminders_list(
    target,
    user_id: int,
    user_tz: str,
    session: AsyncSession,
    page: int = 0,
    time_format: str = "24h",
):
    """Format and send active reminders list with numbered selection buttons."""
    reminders = await crud.get_active_reminders_for_user(session, user_id)

    if not reminders:
        msg_text = "📋 <b>У вас нет активных напоминаний.</b>\n\nЧтобы создать новое, просто напишите или наговорите мне!"
        await _send_or_edit(target, msg_text, get_main_menu_keyboard())
        return

    per_page = 5
    max_page = max(0, (len(reminders) - 1) // per_page)
    page = max(0, min(page, max_page))
    start_idx = page * per_page
    page_items = reminders[start_idx:start_idx + per_page]

    now_local = to_local(utc_now(), user_tz)

    lines = ["📋 <b>МОИ НАПОМИНАНИЯ</b>\n"]
    for idx, r in enumerate(page_items):
        num_icon = NUMBER_EMOJIS[idx] if idx < len(NUMBER_EMOJIS) else f"{idx + 1}."
        due_local = to_local(r.due_at, user_tz)
        date_diff = (due_local.date() - now_local.date()).days
        clock_str = format_clock_time(due_local, time_format)

        if date_diff == 0:
            when_str = f"сегодня в {clock_str}"
        elif date_diff == 1:
            when_str = f"завтра в {clock_str}"
        elif date_diff == 2:
            when_str = f"послезавтра в {clock_str}"
        else:
            when_str = f"{due_local.strftime('%d.%m')} в {clock_str}"

        rec_badge = " 🔁" if r.is_recurring else ""
        lines.append(f"{num_icon} <b>{escape_html(r.text)}</b>{rec_badge}\n⏰ <i>{when_str}</i>\n")

    lines.append("<i>Нажмите на номер ниже для изменения или удаления:</i>")
    full_text = "\n".join(lines)

    reply_markup = get_reminders_list_keyboard(reminders, page=page, per_page=per_page, nav_target="list")
    await _send_or_edit(target, full_text, reply_markup)


async def show_today_reminders(
    target,
    user_id: int,
    user_tz: str,
    session: AsyncSession,
    page: int = 0,
    time_format: str = "24h",
):
    """Format and send today's reminders with selection buttons."""
    reminders = await crud.get_today_reminders_for_user(session, user_id, user_tz)

    if not reminders:
        msg_text = "📅 <b>На сегодня напоминаний нет!</b>\n\nОтличный повод отдохнуть или запланировать новое."
        await _send_or_edit(target, msg_text, get_main_menu_keyboard())
        return

    per_page = 5
    max_page = max(0, (len(reminders) - 1) // per_page)
    page = max(0, min(page, max_page))
    start_idx = page * per_page
    page_items = reminders[start_idx:start_idx + per_page]

    lines = ["📅 <b>НАПОМИНАНИЯ НА СЕГОДНЯ:</b>\n"]
    for idx, r in enumerate(page_items):
        num_icon = NUMBER_EMOJIS[idx] if idx < len(NUMBER_EMOJIS) else f"{idx + 1}."
        due_local = to_local(r.due_at, user_tz)
        time_str = format_clock_time(due_local, time_format)
        rec_badge = " 🔁" if r.is_recurring else ""
        lines.append(f"{num_icon} <b>{time_str}</b> — {escape_html(r.text)}{rec_badge}\n")

    lines.append("<i>Нажмите на номер ниже для управления:</i>")
    full_text = "\n".join(lines)

    reply_markup = get_reminders_list_keyboard(reminders, page=page, per_page=per_page, nav_target="today")
    await _send_or_edit(target, full_text, reply_markup)
