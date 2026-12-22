"""Main handlers for /start, /help, /cancel commands and modern dashboard menu navigation."""

from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud
from app.db.models import User
from app.utils.datetime_utils import (
    escape_html,
    utc_now,
    to_local,
    format_clock_time,
    format_timezone_display,
    get_timezone_short_label,
)
from app.utils.i18n import t, normalize_lang
from app.bot.keyboards.inline import (
    get_main_menu_keyboard,
    get_back_to_menu_keyboard,
    get_webapp_launch_keyboard,
    resolve_webapp_url,
)
from app.bot.keyboards.callbacks import NavigationCallback
from app.bot.states import CreateReminderStates

router = Router()


async def _get_dashboard_counts(session: AsyncSession, user_id: int, user_tz: str) -> tuple[int, int]:
    """Return (active_count, today_count) for modern dashboard display."""
    active = await crud.get_active_reminders_for_user(session, user_id, limit=200)
    today = await crud.get_today_reminders_for_user(session, user_id, user_tz)
    return len(active), len(today)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, user: User, user_lang: str, session: AsyncSession):
    """Handle /start command with modern dashboard greeting, timezone clock, and reminder counts."""
    await state.clear()
    lang = normalize_lang(user_lang)
    name = escape_html(user.first_name or t("friend", lang))
    tz_str = user.settings.timezone if user.settings else "Europe/Kyiv"
    time_fmt = user.settings.time_format if user.settings else "24h"
    now_local = to_local(utc_now(), tz_str)
    local_clock = format_clock_time(now_local, time_fmt)
    tz_display = format_timezone_display(tz_str, lang=lang)
    active_count, today_count = await _get_dashboard_counts(session, user.id, tz_str)

    greeting = t(
        "start_greeting",
        lang,
        name=name,
        tz_display=tz_display,
        clock=local_clock,
        active_count=active_count,
        today_count=today_count,
    )
    await message.answer(greeting, parse_mode="HTML", reply_markup=get_main_menu_keyboard(lang))


@router.message(Command("app", "webapp"))
async def cmd_open_webapp(message: Message, user_lang: str):
    """Handle /app command sending interactive Telegram Mini App launcher card."""
    lang = normalize_lang(user_lang)
    webapp_url = resolve_webapp_url() or "https://bot-notify-fkgy.onrender.com/app"
    await message.answer(
        t("app_launch_card", lang),
        parse_mode="HTML",
        reply_markup=get_webapp_launch_keyboard(webapp_url, lang=lang),
    )


@router.message(Command("help"))
async def cmd_help(message: Message, user_lang: str):
    """Handle /help command with detailed usage examples."""
    lang = normalize_lang(user_lang)
    await message.answer(t("help_full", lang), parse_mode="HTML", reply_markup=get_back_to_menu_keyboard(lang))


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext, user_lang: str):
    """Cancel current FSM input."""
    lang = normalize_lang(user_lang)
    await state.clear()
    await message.answer(t("action_cancelled", lang), reply_markup=get_main_menu_keyboard(lang))


@router.callback_query(NavigationCallback.filter(F.target == "none"))
async def nav_noop(call: CallbackQuery):
    """Acknowledge non-interactive pagination indicator taps."""
    await call.answer()


@router.callback_query(NavigationCallback.filter(F.target == "main_menu"))
async def nav_main_menu(call: CallbackQuery, state: FSMContext, user: User, user_lang: str, session: AsyncSession):
    """Edit current menu screen into Main Menu dashboard."""
    await call.answer()
    await state.clear()
    lang = normalize_lang(user_lang)
    tz_str = user.settings.timezone if user.settings else "Europe/Kyiv"
    time_fmt = user.settings.time_format if user.settings else "24h"
    now_local = to_local(utc_now(), tz_str)
    clock = format_clock_time(now_local, time_fmt)
    tz_short = get_timezone_short_label(tz_str, lang=lang)
    active_count, today_count = await _get_dashboard_counts(session, user.id, tz_str)

    text = t(
        "main_menu_title",
        lang,
        clock=clock,
        tz_short=tz_short,
        active_count=active_count,
        today_count=today_count,
    )
    try:
        await call.message.edit_text(text, parse_mode="HTML", reply_markup=get_main_menu_keyboard(lang))
    except TelegramBadRequest:
        pass


@router.callback_query(NavigationCallback.filter(F.target == "open_menu"))
async def nav_open_fresh_menu(call: CallbackQuery, state: FSMContext, user: User, user_lang: str, session: AsyncSession):
    """
    Send a brand-new Main Menu message WITHOUT overwriting the completed/created reminder card above!
    Keeps chat history clean and readable.
    """
    await call.answer()
    await state.clear()
    lang = normalize_lang(user_lang)
    tz_str = user.settings.timezone if user.settings else "Europe/Kyiv"
    time_fmt = user.settings.time_format if user.settings else "24h"
    now_local = to_local(utc_now(), tz_str)
    clock = format_clock_time(now_local, time_fmt)
    tz_short = get_timezone_short_label(tz_str, lang=lang)
    active_count, today_count = await _get_dashboard_counts(session, user.id, tz_str)

    text = t(
        "main_menu_title",
        lang,
        clock=clock,
        tz_short=tz_short,
        active_count=active_count,
        today_count=today_count,
    )
    await call.message.answer(text, parse_mode="HTML", reply_markup=get_main_menu_keyboard(lang))


@router.callback_query(NavigationCallback.filter(F.target == "help"))
async def nav_help(call: CallbackQuery, user_lang: str):
    """Show help screen via callback instantly acknowledging callback query."""
    await call.answer()
    lang = normalize_lang(user_lang)
    try:
        await call.message.edit_text(t("help_full", lang), parse_mode="HTML", reply_markup=get_back_to_menu_keyboard(lang))
    except TelegramBadRequest:
        pass


@router.callback_query(NavigationCallback.filter(F.target == "create"))
async def nav_create(call: CallbackQuery, state: FSMContext, user_lang: str):
    """Prompt user to write or speak a reminder."""
    await call.answer()
    lang = normalize_lang(user_lang)
    await state.set_state(CreateReminderStates.waiting_for_text)
    try:
        await call.message.edit_text(
            t("create_prompt", lang),
            parse_mode="HTML",
            reply_markup=get_back_to_menu_keyboard(lang),
        )
    except TelegramBadRequest:
        pass
