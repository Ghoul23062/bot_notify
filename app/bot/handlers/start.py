"""Main handlers for /start, /help, /cancel commands and menu navigation."""

from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext

from app.db.models import User
from app.utils.datetime_utils import (
    escape_html,
    utc_now,
    to_local,
    format_clock_time,
    format_timezone_display,
)
from app.bot.keyboards.inline import get_main_menu_keyboard, get_back_to_menu_keyboard
from app.bot.keyboards.callbacks import NavigationCallback
from app.bot.states import CreateReminderStates

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, user: User):
    """Handle /start command with greeting, active timezone info, and main menu."""
    await state.clear()
    name = escape_html(user.first_name or "друг")
    tz_str = user.settings.timezone if user.settings else "Europe/Moscow"
    time_fmt = user.settings.time_format if user.settings else "24h"
    now_local = to_local(utc_now(), tz_str)
    local_clock = format_clock_time(now_local, time_fmt)
    tz_display = format_timezone_display(tz_str)

    greeting = (
        f"👋 <b>Привет, {name}!</b>\n\n"
        f"Я твой умный персональный помощник для напоминаний (текстом и голосом 🎙).\n\n"
        f"🌍 <b>Часовой пояс:</b> {tz_display} • сейчас <b>{local_clock}</b>\n"
        f"<i>(изменить на Украинское, Польское и др. — в ⚙️ Настройки или /timezone)</i>\n\n"
        f"💡 <b>Примеры:</b>\n"
        f"• <i>«завтра в 15:00 позвонить маме»</i>\n"
        f"• <i>«через 30 минут выключить духовку»</i>\n"
        f"• <i>«каждый день в 20:00 принимать витамины»</i>\n"
        f"• <i>«каждую пятницу в 18:30 проверить отчёт»</i>\n\n"
        f"Воспользуйся кнопками ниже или просто напиши / наговори задачу:"
    )
    await message.answer(greeting, parse_mode="HTML", reply_markup=get_main_menu_keyboard())


@router.message(Command("help"))
async def cmd_help(message: Message):
    """Handle /help command with detailed usage examples."""
    help_text = (
        "❓ <b>СПРАВКА И ПРИМЕРЫ</b>\n\n"
        "Бот понимает естественную речь текстом и <b>голосовыми сообщениями</b> 🎙!\n\n"
        "<b>Примеры разовых напоминаний:</b>\n"
        "• «через 15 минут» / «через час»\n"
        "• «завтра в 8:30 купить хлеб»\n"
        "• «послезавтра в 14:00 встреча»\n"
        "• «в понедельник в 19:30 спортзал»\n"
        "• «16 августа в 10:00 забрать заказ»\n\n"
        "<b>Примеры повторяющихся напоминаний:</b>\n"
        "• «каждый день в 09:00 зарядка»\n"
        "• «по будням в 8:30 вставать»\n"
        "• «каждую субботу в 12:00 уборка»\n"
        "• «каждое 1 число месяца в 10:00 оплатить интернет»\n"
        "• «каждые 2 часа пить воду»\n\n"
        "<b>Контекстные действия:</b>\n"
        "• Напишите <i>«перенеси на завтра»</i> или <i>«отложи на 19:00»</i> для сдвига последнего напоминания.\n\n"
        "<b>Основные команды:</b>\n"
        "/start — Главное меню\n"
        "/timezone — Быстрый выбор часового пояса (Украина, Польша и др.)\n"
        "/list — Мои активные напоминания\n"
        "/today — Напоминания на сегодня\n"
        "/repeat — Повторяющиеся задачи\n"
        "/settings — Настройки часового пояса и тихих часов\n"
        "/cancel — Отменить текущий ввод"
    )
    await message.answer(help_text, parse_mode="HTML", reply_markup=get_back_to_menu_keyboard())


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    """Cancel current FSM input."""
    await state.clear()
    await message.answer("❌ Действие отменено.", reply_markup=get_main_menu_keyboard())


@router.callback_query(NavigationCallback.filter(F.target == "none"))
async def nav_noop(call: CallbackQuery):
    """Acknowledge non-interactive pagination indicator taps."""
    await call.answer()


@router.callback_query(NavigationCallback.filter(F.target == "main_menu"))
async def nav_main_menu(call: CallbackQuery, state: FSMContext, user: User):
    """Return to main menu via callback instantly acknowledging callback query."""
    await call.answer()
    await state.clear()
    name = escape_html(user.first_name or "друг")
    text = f"🏠 <b>Главное меню</b>\n\nЧем могу помочь, {name}?"
    try:
        await call.message.edit_text(text, parse_mode="HTML", reply_markup=get_main_menu_keyboard())
    except TelegramBadRequest:
        pass


@router.callback_query(NavigationCallback.filter(F.target == "help"))
async def nav_help(call: CallbackQuery):
    """Show help screen via callback instantly acknowledging callback query."""
    await call.answer()
    help_text = (
        "❓ <b>СПРАВКА</b>\n\n"
        "Отправьте текст или 🎙 голосовое сообщение, например:\n"
        "• <i>«завтра в 10:00 позвонить врачу»</i>\n"
        "• <i>«через час выключить плиту»</i>\n"
        "• <i>«по будням в 08:00 подъём»</i>\n\n"
        "Сменить время (Украинское, Польское и др.): <b>⚙️ Настройки → 🌍 Часовой пояс</b> или команда /timezone."
    )
    try:
        await call.message.edit_text(help_text, parse_mode="HTML", reply_markup=get_back_to_menu_keyboard())
    except TelegramBadRequest:
        pass


@router.callback_query(NavigationCallback.filter(F.target == "create"))
async def nav_create(call: CallbackQuery, state: FSMContext):
    """Prompt user to write a reminder text instantly acknowledging callback query."""
    await call.answer()
    await state.set_state(CreateReminderStates.waiting_for_text)
    msg = (
        "✍️ <b>Напишите или наговорите 🎙 напоминание</b>\n\n"
        "Например:\n"
        "<i>«Завтра в 15:00 позвонить маме»</i> или <i>«Через 20 минут проверить духовку»</i>"
    )
    try:
        await call.message.edit_text(msg, parse_mode="HTML", reply_markup=get_back_to_menu_keyboard())
    except TelegramBadRequest:
        pass
