"""Settings handlers for country/city timezone picker, quiet hours, time format, and preferences."""

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud
from app.db.models import User
from app.services.user_service import set_user_timezone, set_user_quiet_hours
from app.utils.datetime_utils import (
    utc_now,
    to_local,
    format_clock_time,
    format_timezone_display,
    resolve_timezone_input,
    TIMEZONE_LABELS,
)
from app.bot.keyboards.inline import (
    get_settings_keyboard,
    get_timezone_picker_keyboard,
    get_quiet_hours_keyboard,
    get_back_to_menu_keyboard,
)
from app.bot.keyboards.callbacks import NavigationCallback, SettingsCallback
from app.bot.states import SettingsStates

router = Router()


async def safe_edit_or_answer(target, text: str, reply_markup=None):
    """Send or edit message safely, ignoring 'message is not modified' errors."""
    if isinstance(target, Message):
        await target.answer(text, parse_mode="HTML", reply_markup=reply_markup)
    else:
        try:
            await target.message.edit_text(text, parse_mode="HTML", reply_markup=reply_markup)
        except TelegramBadRequest as e:
            if "message is not modified" not in str(e).lower():
                raise


@router.message(Command("settings"))
async def cmd_settings(message: Message, state: FSMContext, user: User):
    """Handle /settings command."""
    await state.clear()
    await show_settings_screen(message, user)


@router.message(Command("timezone", "tz"))
async def cmd_timezone(message: Message, state: FSMContext, user: User):
    """Handle /timezone or /tz command directly opening country timezone picker."""
    await state.clear()
    await show_timezone_picker(message, user)


@router.callback_query(NavigationCallback.filter(F.target == "settings"))
async def nav_settings(call: CallbackQuery, state: FSMContext, user: User):
    """Show settings main screen via callback immediately answering query."""
    await call.answer()
    await state.clear()
    await show_settings_screen(call, user)


async def show_settings_screen(target, user: User):
    """Render settings card with inline buttons and current local time preview."""
    s = user.settings
    now_local = to_local(utc_now(), s.timezone)
    local_clock = format_clock_time(now_local, s.time_format)
    tz_display = format_timezone_display(s.timezone)

    if s.quiet_hours_enabled:
        mode_str = "отложить до утра" if s.quiet_action == "delay" else "без звука"
        quiet_info = f"{s.quiet_start}–{s.quiet_end} ({mode_str})"
    else:
        quiet_info = "Выключено"

    text = (
        f"⚙️ <b>НАСТРОЙКИ</b>\n\n"
        f"🌍 <b>Часовой пояс:</b> {tz_display}\n"
        f"🕐 <b>Ваше время сейчас:</b> {local_clock}\n"
        f"🌙 <b>Тихие часы:</b> {quiet_info}\n"
        f"⏱ <b>Формат времени:</b> {s.time_format}\n"
        f"🔔 <b>Уведомления:</b> {'Включены' if s.notifications_enabled else 'Выключены'}\n"
        f"📅 <b>Первый день недели:</b> {'Понедельник' if s.first_day_of_week == 0 else 'Воскресенье'}\n\n"
        f"<i>Выберите пункт для изменения:</i>"
    )
    await safe_edit_or_answer(target, text, reply_markup=get_settings_keyboard(s))


async def show_timezone_picker(target, user: User):
    """Render country/region timezone picker with live clock preview."""
    s = user.settings
    now_local = to_local(utc_now(), s.timezone)
    local_clock = format_clock_time(now_local, s.time_format)
    tz_display = format_timezone_display(s.timezone)

    text = (
        f"🌍 <b>ВЫБОР ЧАСОВОГО ПОЯСА</b>\n\n"
        f"Текущий пояс: <b>{tz_display}</b>\n"
        f"🕐 Местное время: <b>{local_clock}</b>\n\n"
        f"Выберите ваше время кнопкой ниже (Украинское, Польское и др.) "
        f"или нажмите «Ввести другой город»:"
    )
    await safe_edit_or_answer(target, text, reply_markup=get_timezone_picker_keyboard(s.timezone))


@router.callback_query(SettingsCallback.filter(F.action == "tz"))
async def callback_tz_menu(call: CallbackQuery, state: FSMContext, user: User):
    """Open interactive country/city timezone picker."""
    await call.answer()
    await state.clear()
    await show_timezone_picker(call, user)


@router.callback_query(SettingsCallback.filter(F.action == "tz_set"))
async def callback_tz_select_preset(
    call: CallbackQuery,
    callback_data: SettingsCallback,
    state: FSMContext,
    user: User,
    session: AsyncSession,
):
    """Apply selected preset timezone in 1 click."""
    tz_id = callback_data.value or "Europe/Kyiv"
    resolved = resolve_timezone_input(tz_id)
    if not resolved or not await set_user_timezone(session, user.id, resolved):
        await call.answer("⚠️ Не удалось установить часовой пояс.", show_alert=True)
        return

    await state.clear()
    user.settings.timezone = resolved
    short_label = TIMEZONE_LABELS.get(resolved, resolved)
    await call.answer(f"✅ Установлено: {short_label}")
    await show_timezone_picker(call, user)


@router.callback_query(SettingsCallback.filter(F.action == "tz_custom"))
async def callback_tz_custom_prompt(call: CallbackQuery, state: FSMContext):
    """Prompt user to type any city, country, or UTC offset."""
    await call.answer()
    await state.set_state(SettingsStates.waiting_for_timezone_input)
    text = (
        "✍️ <b>Введите страну, город или часовой пояс:</b>\n\n"
        "Примеры:\n"
        "• <code>Украинское</code> / <code>Киев</code> / <code>Львов</code>\n"
        "• <code>Польское</code> / <code>Варшава</code> / <code>Краков</code>\n"
        "• <code>Берлин</code> / <code>Прага</code> / <code>Лондон</code> / <code>Вильнюс</code>\n"
        "• <code>UTC+2</code> / <code>UTC+1</code> / <code>Europe/Warsaw</code>"
    )
    await safe_edit_or_answer(call, text, reply_markup=get_back_to_menu_keyboard())


@router.message(SettingsStates.waiting_for_timezone_input)
async def process_tz_input(message: Message, state: FSMContext, user: User, session: AsyncSession):
    """Validate and update user timezone from natural text input."""
    if not message.text:
        await message.answer("⚠️ Пожалуйста, отправьте название города или страны текстом.")
        return

    resolved = resolve_timezone_input(message.text)
    if resolved and await set_user_timezone(session, user.id, resolved):
        await state.clear()
        user.settings.timezone = resolved
        tz_display = format_timezone_display(resolved)
        now_local = to_local(utc_now(), resolved)
        local_clock = format_clock_time(now_local, user.settings.time_format)
        await message.answer(
            f"✅ Часовой пояс установлен: <b>{tz_display}</b>\n🕐 Местное время: <b>{local_clock}</b>",
            parse_mode="HTML",
        )
        await show_settings_screen(message, user)
    else:
        await message.answer(
            "⚠️ Не удалось распознать часовой пояс.\n"
            "Попробуйте написать город или страну, например: <code>Киев</code>, <code>Варшава</code>, "
            "<code>Берлин</code>, <code>UTC+2</code> или выберите кнопкой в /timezone.",
            parse_mode="HTML",
        )


async def show_quiet_hours_screen(target, user: User):
    """Render quiet hours configuration submenu."""
    s = user.settings
    status_str = "🟢 Включены" if s.quiet_hours_enabled else "🔴 Выключены"
    action_str = (
        "🌅 Откладывать уведомления до конца тихих часов"
        if s.quiet_action == "delay"
        else "🔕 Доставлять вовремя, но без звука"
    )
    text = (
        f"🌙 <b>ТИХИЕ ЧАСЫ</b>\n\n"
        f"Статус: <b>{status_str}</b>\n"
        f"Период: <b>{s.quiet_start or '23:00'}–{s.quiet_end or '07:00'}</b>\n"
        f"Режим: <b>{action_str}</b>\n\n"
        f"<i>Настройте удобный режим ночных уведомлений:</i>"
    )
    await safe_edit_or_answer(target, text, reply_markup=get_quiet_hours_keyboard(s))


@router.callback_query(SettingsCallback.filter(F.action == "quiet"))
async def callback_quiet_hours_menu(call: CallbackQuery, user: User):
    """Open quiet hours submenu."""
    await call.answer()
    await show_quiet_hours_screen(call, user)


@router.callback_query(SettingsCallback.filter(F.action == "quiet_toggle"))
async def callback_quiet_toggle(call: CallbackQuery, user: User, session: AsyncSession):
    """Toggle quiet hours enabled/disabled."""
    s = user.settings
    new_enabled = not s.quiet_hours_enabled
    await set_user_quiet_hours(
        session,
        user.id,
        enabled=new_enabled,
        start=s.quiet_start or "23:00",
        end=s.quiet_end or "07:00",
        action=s.quiet_action or "silent",
    )
    s.quiet_hours_enabled = new_enabled
    await call.answer("Тихие часы включены!" if new_enabled else "Тихие часы выключены!")
    await show_quiet_hours_screen(call, user)


@router.callback_query(SettingsCallback.filter(F.action == "quiet_action"))
async def callback_quiet_action(
    call: CallbackQuery,
    callback_data: SettingsCallback,
    user: User,
    session: AsyncSession,
):
    """Switch quiet hours delivery mode between silent and delay."""
    s = user.settings
    new_action = callback_data.value if callback_data.value in ("silent", "delay") else "silent"
    await set_user_quiet_hours(
        session,
        user.id,
        enabled=True,
        start=s.quiet_start or "23:00",
        end=s.quiet_end or "07:00",
        action=new_action,
    )
    s.quiet_hours_enabled = True
    s.quiet_action = new_action
    await call.answer("Режим обновлён!")
    await show_quiet_hours_screen(call, user)


@router.callback_query(SettingsCallback.filter(F.action == "quiet_range"))
async def callback_quiet_range(
    call: CallbackQuery,
    callback_data: SettingsCallback,
    user: User,
    session: AsyncSession,
):
    """Set quiet hours time interval preset."""
    s = user.settings
    code = callback_data.value or "23_07"
    parts = code.split("_")
    start_str = f"{parts[0]}:00" if len(parts) == 2 else "23:00"
    end_str = f"{parts[1]}:00" if len(parts) == 2 else "07:00"

    await set_user_quiet_hours(
        session,
        user.id,
        enabled=True,
        start=start_str,
        end=end_str,
        action=s.quiet_action or "silent",
    )
    s.quiet_hours_enabled = True
    s.quiet_start = start_str
    s.quiet_end = end_str
    await call.answer(f"Установлено: {start_str}–{end_str}")
    await show_quiet_hours_screen(call, user)


@router.callback_query(SettingsCallback.filter(F.action == "time_fmt"))
async def callback_time_fmt_toggle(call: CallbackQuery, user: User, session: AsyncSession):
    """Toggle 24h / 12h time format."""
    new_fmt = "12h" if user.settings.time_format == "24h" else "24h"
    await crud.update_user_settings(session, user.id, time_format=new_fmt)
    user.settings.time_format = new_fmt
    await call.answer(f"Формат времени: {new_fmt}")
    await show_settings_screen(call, user)


@router.callback_query(SettingsCallback.filter(F.action == "notifications_toggle"))
async def callback_notifications_toggle(call: CallbackQuery, user: User, session: AsyncSession):
    """Toggle global notifications enabled/disabled."""
    new_val = not user.settings.notifications_enabled
    await crud.update_user_settings(session, user.id, notifications_enabled=new_val)
    user.settings.notifications_enabled = new_val
    status_str = "включены" if new_val else "выключены"
    await call.answer(f"Уведомления {status_str}!")
    await show_settings_screen(call, user)


@router.callback_query(SettingsCallback.filter(F.action == "first_day"))
async def callback_first_day_toggle(call: CallbackQuery, user: User, session: AsyncSession):
    """Toggle first day of week (Monday vs Sunday)."""
    new_fd = 6 if user.settings.first_day_of_week == 0 else 0
    await crud.update_user_settings(session, user.id, first_day_of_week=new_fd)
    user.settings.first_day_of_week = new_fd
    name = "Понедельник" if new_fd == 0 else "Воскресенье"
    await call.answer(f"Первый день недели: {name}")
    await show_settings_screen(call, user)


@router.callback_query(SettingsCallback.filter(F.action == "lang"))
async def callback_lang_info(call: CallbackQuery):
    """Answer language button tap cleanly."""
    await call.answer("Язык интерфейса: Русский (понимает также украинские названия городов)")
