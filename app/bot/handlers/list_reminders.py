"""Handlers for viewing active reminders list (/list) and today's schedule (/today) in uk/ru."""

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.exceptions import TelegramBadRequest
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud
from app.db.models import User
from app.utils.datetime_utils import (
    escape_html,
    utc_now,
    to_local,
    format_clock_time,
    format_localized_datetime,
    format_countdown,
)
from app.utils.i18n import t, normalize_lang
from app.bot.keyboards.inline import (
    get_reminders_list_keyboard,
    get_main_menu_keyboard,
    NUMBER_EMOJIS,
)
from app.bot.keyboards.callbacks import NavigationCallback

router = Router()


@router.message(Command("list"))
async def cmd_list(message: Message, user: User, user_tz: str, user_lang: str, session: AsyncSession):
    """Handle /list command."""
    time_fmt = user.settings.time_format if user.settings else "24h"
    await show_reminders_list(message, user.id, user_tz, session, page=0, time_format=time_fmt, lang=user_lang)


@router.message(Command("today"))
async def cmd_today(message: Message, user: User, user_tz: str, user_lang: str, session: AsyncSession):
    """Handle /today command."""
    time_fmt = user.settings.time_format if user.settings else "24h"
    await show_today_reminders(message, user.id, user_tz, session, page=0, time_format=time_fmt, lang=user_lang)


@router.callback_query(NavigationCallback.filter(F.target == "list"))
async def nav_list(
    call: CallbackQuery,
    callback_data: NavigationCallback,
    user: User,
    user_tz: str,
    user_lang: str,
    session: AsyncSession,
):
    """Show active reminders via callback navigation immediately answering query."""
    await call.answer()
    time_fmt = user.settings.time_format if user.settings else "24h"
    await show_reminders_list(call, user.id, user_tz, session, page=callback_data.page, time_format=time_fmt, lang=user_lang)


@router.callback_query(NavigationCallback.filter(F.target == "today"))
async def nav_today(
    call: CallbackQuery,
    callback_data: NavigationCallback,
    user: User,
    user_tz: str,
    user_lang: str,
    session: AsyncSession,
):
    """Show today's reminders via callback navigation immediately answering query."""
    await call.answer()
    time_fmt = user.settings.time_format if user.settings else "24h"
    await show_today_reminders(call, user.id, user_tz, session, page=callback_data.page, time_format=time_fmt, lang=user_lang)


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
    lang: str = "uk",
):
    """Format and send active reminders list with countdowns and numbered selection buttons."""
    code = normalize_lang(lang)
    reminders = await crud.get_active_reminders_for_user(session, user_id)

    if not reminders:
        await _send_or_edit(target, t("list_empty", code), get_main_menu_keyboard(code))
        return

    per_page = 5
    max_page = max(0, (len(reminders) - 1) // per_page)
    page = max(0, min(page, max_page))
    start_idx = page * per_page
    page_items = reminders[start_idx:start_idx + per_page]

    now_local = to_local(utc_now(), user_tz)

    lines = [t("list_title", code, total=len(reminders))]
    for idx, r in enumerate(page_items):
        num_icon = NUMBER_EMOJIS[idx] if idx < len(NUMBER_EMOJIS) else f"{idx + 1}."
        due_local = to_local(r.due_at, user_tz)
        when_str = format_localized_datetime(due_local, now_local, time_format=time_format, lang=code)
        cd = format_countdown(due_local, now_local, lang=code)
        cd_part = f" • <i>{cd}</i>" if cd else ""
        rec_badge = " 🔁" if r.is_recurring else ""

        lines.append(f"{num_icon} <b>{escape_html(r.text)}</b>{rec_badge}\n🗓 {when_str}{cd_part}\n")

    lines.append(t("list_footer", code))
    full_text = "\n".join(lines)

    reply_markup = get_reminders_list_keyboard(reminders, page=page, per_page=per_page, nav_target="list", lang=code)
    await _send_or_edit(target, full_text, reply_markup)


async def show_today_reminders(
    target,
    user_id: int,
    user_tz: str,
    session: AsyncSession,
    page: int = 0,
    time_format: str = "24h",
    lang: str = "uk",
):
    """Format and send today's reminders with countdowns and selection buttons."""
    code = normalize_lang(lang)
    reminders = await crud.get_today_reminders_for_user(session, user_id, user_tz)

    if not reminders:
        await _send_or_edit(target, t("today_empty", code), get_main_menu_keyboard(code))
        return

    per_page = 5
    max_page = max(0, (len(reminders) - 1) // per_page)
    page = max(0, min(page, max_page))
    start_idx = page * per_page
    page_items = reminders[start_idx:start_idx + per_page]

    now_local = to_local(utc_now(), user_tz)
    lines = [t("today_title", code, total=len(reminders))]
    for idx, r in enumerate(page_items):
        num_icon = NUMBER_EMOJIS[idx] if idx < len(NUMBER_EMOJIS) else f"{idx + 1}."
        due_local = to_local(r.due_at, user_tz)
        time_str = format_clock_time(due_local, time_format)
        cd = format_countdown(due_local, now_local, lang=code)
        cd_part = f" <i>({cd})</i>" if cd else ""
        rec_badge = " 🔁" if r.is_recurring else ""
        lines.append(f"{num_icon} <b>{time_str}</b>{cd_part} — {escape_html(r.text)}{rec_badge}\n")

    lines.append(t("list_footer", code))
    full_text = "\n".join(lines)

    reply_markup = get_reminders_list_keyboard(reminders, page=page, per_page=per_page, nav_target="today", lang=code)
    await _send_or_edit(target, full_text, reply_markup)
