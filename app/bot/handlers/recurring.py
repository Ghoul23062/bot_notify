"""Handlers for recurring reminders (/repeat) and pause/resume lifecycle controls (localized uk/ru)."""

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.exceptions import TelegramBadRequest
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud
from app.db.models import User
from app.utils.datetime_utils import escape_html, to_local, format_clock_time
from app.utils.i18n import t, normalize_lang
from app.bot.keyboards.inline import (
    get_reminders_list_keyboard,
    get_main_menu_keyboard,
    NUMBER_EMOJIS
)
from app.bot.keyboards.callbacks import NavigationCallback, ReminderActionCallback

router = Router()

DAY_CODE_UK = {
    "MO": "Пн",
    "TU": "Вт",
    "WE": "Ср",
    "TH": "Чт",
    "FR": "Пт",
    "SA": "Сб",
    "SU": "Нд",
}

DAY_CODE_RU = {
    "MO": "Пн",
    "TU": "Вт",
    "WE": "Ср",
    "TH": "Чт",
    "FR": "Пт",
    "SA": "Сб",
    "SU": "Вс",
}


@router.message(Command("repeat"))
async def cmd_repeat(message: Message, user: User, user_tz: str, user_lang: str, session: AsyncSession):
    """Handle /repeat command."""
    time_fmt = user.settings.time_format if user.settings else "24h"
    await show_recurring_reminders(message, user.id, user_tz, session, page=0, time_format=time_fmt, lang=user_lang)


@router.callback_query(NavigationCallback.filter(F.target == "recurring"))
async def nav_recurring(
    call: CallbackQuery,
    callback_data: NavigationCallback,
    user: User,
    user_tz: str,
    user_lang: str,
    session: AsyncSession,
):
    """Show recurring reminders via callback navigation immediately answering query."""
    await call.answer()
    time_fmt = user.settings.time_format if user.settings else "24h"
    await show_recurring_reminders(call, user.id, user_tz, session, page=callback_data.page, time_format=time_fmt, lang=user_lang)


async def show_recurring_reminders(
    target,
    user_id: int,
    user_tz: str,
    session: AsyncSession,
    page: int = 0,
    time_format: str = "24h",
    lang: str = "uk",
):
    """Format and display list of recurring reminders with selection buttons."""
    code = normalize_lang(lang)
    reminders = await crud.get_recurring_reminders_for_user(session, user_id)

    if not reminders:
        msg_text = t("recurring_empty", code)
        if isinstance(target, Message):
            await target.answer(msg_text, parse_mode="HTML", reply_markup=get_main_menu_keyboard(code))
        else:
            try:
                await target.message.edit_text(msg_text, parse_mode="HTML", reply_markup=get_main_menu_keyboard(code))
            except TelegramBadRequest:
                pass
        return

    per_page = 5
    max_page = max(0, (len(reminders) - 1) // per_page)
    page = max(0, min(page, max_page))
    start_idx = page * per_page
    page_items = reminders[start_idx:start_idx + per_page]

    lines = [t("recurring_title", code, total=len(reminders))]

    for idx, r in enumerate(page_items):
        num_icon = NUMBER_EMOJIS[idx] if idx < len(NUMBER_EMOJIS) else f"{idx + 1}."
        due_local = to_local(r.due_at, user_tz)
        time_str = format_clock_time(due_local, time_format)
        status_tag = t("paused_badge", code) if r.status == "PAUSED" else ""
        rule_desc = format_rrule_description(r.recurrence_rule, time_str, lang=code)

        lines.append(f"{num_icon} <b>{escape_html(r.text)}</b>{status_tag}\n🔁 <i>{rule_desc}</i>\n")

    lines.append(t("list_footer", code))
    full_text = "\n".join(lines)

    reply_markup = get_reminders_list_keyboard(reminders, page=page, per_page=per_page, nav_target="recurring", lang=code)

    if isinstance(target, Message):
        await target.answer(full_text, parse_mode="HTML", reply_markup=reply_markup)
    else:
        try:
            await target.message.edit_text(full_text, parse_mode="HTML", reply_markup=reply_markup)
        except TelegramBadRequest:
            pass


def format_rrule_description(rule: str, time_str: str, lang: str = "uk") -> str:
    """Format raw rrule string into natural Ukrainian or Russian description."""
    is_uk = (normalize_lang(lang) == "uk")
    prep = ("об" if time_str.startswith("11") else "о") if is_uk else "в"
    day_map = DAY_CODE_UK if is_uk else DAY_CODE_RU

    if not rule:
        return f"Повтор {prep} {time_str}"
    if rule == "DAILY":
        return f"Щодня {prep} {time_str}" if is_uk else f"Каждый день в {time_str}"
    if rule == "WEEKLY;BYDAY=MO,TU,WE,TH,FR":
        return f"По буднях {prep} {time_str}" if is_uk else f"По будням в {time_str}"
    if rule == "WEEKLY;BYDAY=SA,SU":
        return f"На вихідних {prep} {time_str}" if is_uk else f"По выходным в {time_str}"
    if rule.startswith("WEEKLY;BYDAY="):
        codes = [c.strip() for c in rule.split("=")[1].split(",") if c.strip()]
        days_lbl = ", ".join(day_map.get(c, c) for c in codes)
        return f"Щотижня ({days_lbl}) {prep} {time_str}" if is_uk else f"Каждую неделю ({days_lbl}) в {time_str}"
    if rule.startswith("MONTHLY;BYMONTHDAY="):
        dom = rule.split("=")[1]
        return f"Щомісяця {dom} числа {prep} {time_str}" if is_uk else f"Каждое {dom} число в {time_str}"
    if rule.startswith("INTERVAL;HOURS="):
        hrs = rule.split("=")[1]
        return f"Кожні {hrs} год." if is_uk else f"Каждые {hrs} ч."
    if rule.startswith("INTERVAL;DAYS="):
        days = rule.split("=")[1]
        return f"Кожні {days} дн. {prep} {time_str}" if is_uk else f"Каждые {days} дн. в {time_str}"
    return f"Повтор ({rule}) {prep} {time_str}"


@router.callback_query(ReminderActionCallback.filter(F.action == "toggle_pause"))
async def callback_toggle_pause(
    call: CallbackQuery,
    callback_data: ReminderActionCallback,
    user: User,
    user_tz: str,
    user_lang: str,
    session: AsyncSession,
):
    """Pause or resume a recurring reminder."""
    reminder = await crud.get_reminder_by_id(session, callback_data.reminder_id)
    if not reminder or reminder.user_id != user.id:
        await call.answer(t("not_found", user_lang))
        return

    new_status = "ACTIVE" if reminder.status == "PAUSED" else "PAUSED"
    await crud.update_reminder_status(session, reminder.id, new_status)
    await call.answer(t("resumed_toast", user_lang) if new_status == "ACTIVE" else t("paused_toast", user_lang))
    time_fmt = user.settings.time_format if user.settings else "24h"
    await show_recurring_reminders(call, reminder.user_id, user_tz, session, time_format=time_fmt, lang=user_lang)
