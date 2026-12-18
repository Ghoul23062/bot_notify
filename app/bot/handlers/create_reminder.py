"""Handlers for natural language reminder creation, voice notes, confirmation, clarification, and context modifications."""

import re
import datetime
import logging
from typing import Optional
from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db import crud
from app.db.models import User
from app.utils.datetime_utils import (
    escape_html,
    utc_now,
    to_local,
    to_utc,
    format_russian_datetime,
)
from app.services.parser import parse_reminder_input
from app.services.parser.deterministic import ParsedReminder
from app.services.reminder_service import create_new_reminder, reschedule_last_context_reminder
from app.services.voice_service import download_voice_file, transcribe_voice
from app.bot.keyboards.inline import (
    get_confirmation_keyboard,
    get_clarification_keyboard,
    get_main_menu_keyboard,
    get_back_to_menu_keyboard,
)
from app.bot.keyboards.callbacks import ReminderConfirmCallback, ClarifyTimeCallback
from app.bot.states import CreateReminderStates, SnoozeStates
from app.bot.handlers.recurring import format_rrule_description

logger = logging.getLogger(__name__)
router = Router()

CONTEXT_RESCHEDULE_RE = re.compile(
    r"^(?:перенеси(?:ть)?|отложи(?:ть)?|сдвинь|сдвинуть)\s+(?:на\s+)?(.+)$",
    flags=re.IGNORECASE,
)


async def _parse_time_reply(text: str, now_local: datetime.datetime, user_tz: str) -> ParsedReminder:
    """Parse a user reply specifying only time/date (e.g. 'завтра в 15:00', '18:30', '18', 'через час')."""
    parsed = await parse_reminder_input(text, now_local, user_tz)
    if parsed.target_datetime:
        return parsed

    # Support bare hour like "18" or "9" without forcing today if that hour already passed
    stripped = text.strip()
    if re.fullmatch(r"([0-1]?[0-9]|2[0-3])", stripped):
        return await parse_reminder_input(f"в {stripped}:00", now_local, user_tz)

    return await parse_reminder_input(f"в {stripped}", now_local, user_tz)


@router.message(Command("remind"))
async def cmd_remind(message: Message, state: FSMContext, user: User, user_tz: str):
    """Handle /remind text command."""
    text = (message.text or "").partition(" ")[2].strip()
    if not text:
        await state.set_state(CreateReminderStates.waiting_for_text)
        await message.answer(
            "✍️ Напишите или наговорите голосовым 🎙, о чём и когда вам напомнить:",
            reply_markup=get_back_to_menu_keyboard(),
        )
        return

    await process_reminder_text(message, text, state, user, user_tz)


@router.message(F.voice | F.audio)
async def handle_voice_input(
    message: Message,
    bot: Bot,
    state: FSMContext,
    user: User,
    user_tz: str,
    session: AsyncSession,
):
    """Handle incoming Telegram voice notes and audio messages."""
    await bot.send_chat_action(message.chat.id, action="typing")
    file_id = message.voice.file_id if message.voice else message.audio.file_id

    try:
        audio_bytes = await download_voice_file(bot, file_id)
        transcribed_text = await transcribe_voice(audio_bytes)

        if not transcribed_text:
            if not (settings.ai_api_key or settings.groq_api_key):
                msg = (
                    "🎙 <b>Голосовое сообщение получено!</b>\n\n"
                    "Для включения распознавания голоса добавьте ключ <code>GROQ_API_KEY</code> или <code>AI_API_KEY</code> "
                    "в настройках Render (Environment Variables).\n\n"
                    "Вы также можете написать напоминание текстом!"
                )
            else:
                msg = "⚠️ Не удалось разобрать слова на аудио. Попробуйте записать ещё раз чётче или напишите текстом."
            await message.answer(msg, parse_mode="HTML", reply_markup=get_main_menu_keyboard())
            return

        await message.answer(f"🎙 <i>Распознано:</i> «<b>{escape_html(transcribed_text)}</b>»", parse_mode="HTML")

        # Route through full text handler so voice works in edit/clarification/snooze states too!
        await _process_user_text_with_state(message, transcribed_text, state, user, user_tz, session)

    except Exception as e:
        logger.error(f"Error handling voice message: {e}", exc_info=True)
        await message.answer("⚠️ Ошибка при обработке голосового сообщения. Попробуйте отправить текстом.")


@router.message(F.text & ~F.text.startswith("/"))
async def handle_freeform_text(
    message: Message,
    state: FSMContext,
    user: User,
    user_tz: str,
    session: AsyncSession,
):
    """Handle freeform natural language text input and active FSM states."""
    text = (message.text or "").strip()
    if not text:
        return
    await _process_user_text_with_state(message, text, state, user, user_tz, session)


async def _process_user_text_with_state(
    message: Message,
    text: str,
    state: FSMContext,
    user: User,
    user_tz: str,
    session: AsyncSession,
):
    """Shared state-aware text router for both typed text and transcribed voice notes."""
    current_state = await state.get_state()
    time_fmt = user.settings.time_format if user.settings else "24h"

    # 1. State: Editing text of an existing reminder or creation draft
    if current_state == CreateReminderStates.waiting_for_edit_text.state:
        data = await state.get_data()
        edit_reminder_id = data.get("edit_reminder_id")

        if edit_reminder_id:
            updated_rem = await crud.update_reminder_text(session, edit_reminder_id, text)
            await state.clear()
            if updated_rem and updated_rem.user_id == user.id:
                await message.answer(
                    f"✅ <b>Текст напоминания изменён!</b>\n\n📌 <b>{escape_html(updated_rem.text)}</b>",
                    parse_mode="HTML",
                    reply_markup=get_main_menu_keyboard(),
                )
            else:
                await message.answer("⚠️ Напоминание не найдено.", reply_markup=get_main_menu_keyboard())
            return
        else:
            data["text"] = text
            await state.set_state(CreateReminderStates.waiting_for_confirmation)
            await state.update_data(data)
            await show_confirmation_screen(message, data, user_tz, time_format=time_fmt)
            return

    # 2. State: Clarifying missing time for a draft reminder ("Когда напомнить?")
    if current_state == CreateReminderStates.waiting_for_time_clarification.state:
        data = await state.get_data()
        saved_text = data.get("text")
        now_local = to_local(utc_now(), user_tz)
        parsed = await _parse_time_reply(text, now_local, user_tz)

        if parsed.target_datetime and saved_text:
            draft_data = {
                "text": saved_text,
                "target_dt_local": parsed.target_datetime.isoformat(),
                "is_recurring": parsed.is_recurring,
                "recurrence_rule": parsed.recurrence_rule,
                "time_slot_used": parsed.time_slot_used,
            }
            await state.set_state(CreateReminderStates.waiting_for_confirmation)
            await state.set_data(draft_data)
            await show_confirmation_screen(message, draft_data, user_tz, time_format=time_fmt)
            return
        else:
            await message.answer(
                "⚠️ Не удалось распознать время. Напишите, например: <i>«завтра в 15:00»</i>, <i>«через 30 минут»</i> или выберите кнопку выше.",
                parse_mode="HTML",
            )
            return

    # 3. State: Editing/rescheduling time of an existing reminder or creation draft
    if current_state == CreateReminderStates.waiting_for_edit_time.state:
        now_local = to_local(utc_now(), user_tz)
        parsed = await _parse_time_reply(text, now_local, user_tz)

        if parsed.target_datetime:
            data = await state.get_data()
            edit_reminder_id = data.get("edit_reminder_id")

            if edit_reminder_id:
                existing = await crud.get_reminder_by_id(session, edit_reminder_id)
                await state.clear()
                if existing and existing.user_id == user.id:
                    new_due_utc = to_utc(parsed.target_datetime, user_tz)
                    keep_status = "PAUSED" if existing.status == "PAUSED" else "ACTIVE"
                    updated_rem = await crud.update_reminder_due_at(
                        session, edit_reminder_id, new_due_utc, status=keep_status
                    )
                    formatted_dt = format_russian_datetime(parsed.target_datetime, now_local, time_format=time_fmt)
                    await message.answer(
                        f"⏰ Время напоминания <b>«{escape_html(updated_rem.text)}»</b> перенесено на <b>{formatted_dt}</b>.",
                        parse_mode="HTML",
                        reply_markup=get_main_menu_keyboard(),
                    )
                else:
                    await message.answer("⚠️ Напоминание не найдено.", reply_markup=get_main_menu_keyboard())
                return
            else:
                data["target_dt_local"] = parsed.target_datetime.isoformat()
                data["time_slot_used"] = parsed.time_slot_used
                if parsed.is_recurring:
                    data["is_recurring"] = True
                    data["recurrence_rule"] = parsed.recurrence_rule
                await state.set_state(CreateReminderStates.waiting_for_confirmation)
                await state.update_data(data)
                await show_confirmation_screen(message, data, user_tz, time_format=time_fmt)
                return
        else:
            await message.answer(
                "⚠️ Не удалось распознать дату и время. Попробуйте написать, например: <i>«Завтра в 15:00»</i> или <i>«через 30 минут»</i>",
                parse_mode="HTML",
            )
            return

    # 4. State: Custom Snooze input
    if current_state == SnoozeStates.waiting_for_custom_snooze_time.state:
        now_local = to_local(utc_now(), user_tz)
        parsed = await _parse_time_reply(text, now_local, user_tz)

        if parsed.target_datetime:
            data = await state.get_data()
            snooze_reminder_id = data.get("snooze_reminder_id")
            existing = await crud.get_reminder_by_id(session, snooze_reminder_id) if snooze_reminder_id else None
            await state.clear()
            if existing and existing.user_id == user.id:
                new_due_utc = to_utc(parsed.target_datetime, user_tz)
                updated_rem = await crud.update_reminder_due_at(
                    session, snooze_reminder_id, new_due_utc, status="SNOOZED"
                )
                formatted_dt = format_russian_datetime(parsed.target_datetime, now_local, time_format=time_fmt)
                await message.answer(
                    f"⏰ <b>Отложено!</b>\n\n📌 <b>{escape_html(updated_rem.text)}</b>\nНапомню: {formatted_dt}.",
                    parse_mode="HTML",
                    reply_markup=get_main_menu_keyboard(),
                )
            else:
                await message.answer("⚠️ Напоминание не найдено.", reply_markup=get_main_menu_keyboard())
            return
        else:
            await message.answer(
                "⚠️ Не удалось распознать время. Попробуйте написать: <i>«через 45 минут»</i> или <i>«завтра в 10:00»</i>",
                parse_mode="HTML",
            )
            return

    # 5. Context phrases like "перенеси на завтра", "отложи на 18:00", "перенести на пятницу"
    m_ctx = CONTEXT_RESCHEDULE_RE.match(text)
    if m_ctx:
        now_local = to_local(utc_now(), user_tz)
        time_part = m_ctx.group(1).strip()
        parsed_context = await _parse_time_reply(time_part, now_local, user_tz)
        if not parsed_context.target_datetime:
            parsed_context = await _parse_time_reply(f"через {time_part}", now_local, user_tz)

        if parsed_context.target_datetime:
            last_rem = await crud.get_last_context_reminder(session, user.id)
            if not last_rem:
                await message.answer("⚠️ У вас нет активных напоминаний для переноса.", reply_markup=get_main_menu_keyboard())
                return

            target_dt = parsed_context.target_datetime
            # If user only named a day ("перенеси на завтра") without an explicit time, preserve original reminder's clock time
            if parsed_context.time_slot_used == "утро по умолчанию (09:00)":
                orig_local = to_local(last_rem.due_at, user_tz)
                target_dt = target_dt.replace(hour=orig_local.hour, minute=orig_local.minute)

            updated = await reschedule_last_context_reminder(session, user.id, user_tz, target_dt)
            if updated:
                formatted_dt = format_russian_datetime(target_dt, now_local, time_format=time_fmt)
                await message.answer(
                    f"⏰ Перенёс ваше последнее напоминание (<b>{escape_html(updated.text)}</b>) на <b>{formatted_dt}</b>.",
                    parse_mode="HTML",
                    reply_markup=get_main_menu_keyboard(),
                )
                return

    # 6. Default flow: parse text as new reminder
    await process_reminder_text(message, text, state, user, user_tz)


async def process_reminder_text(message: Message, text: str, state: FSMContext, user: User, user_tz: str):
    """Parse text and either show confirmation or ask for clarification."""
    now_local = to_local(utc_now(), user_tz)
    time_fmt = user.settings.time_format if user.settings else "24h"
    parsed = await parse_reminder_input(text, now_local, user_tz)

    if parsed.target_datetime:
        draft_data = {
            "text": parsed.text,
            "target_dt_local": parsed.target_datetime.isoformat(),
            "is_recurring": parsed.is_recurring,
            "recurrence_rule": parsed.recurrence_rule,
            "time_slot_used": parsed.time_slot_used,
        }
        await state.set_state(CreateReminderStates.waiting_for_confirmation)
        await state.set_data(draft_data)
        await show_confirmation_screen(message, draft_data, user_tz, time_format=time_fmt)
    else:
        await state.set_state(CreateReminderStates.waiting_for_time_clarification)
        await state.set_data({"text": parsed.text})
        question = escape_html(parsed.clarification_question or "Когда напомнить?")
        msg = (
            f"❓ <b>{question}</b>\n\n"
            f"Напоминание: <b>{escape_html(parsed.text)}</b>\n\n"
            f"Выберите вариант ниже или напишите время в ответ:"
        )
        await message.answer(msg, parse_mode="HTML", reply_markup=get_clarification_keyboard())


async def show_confirmation_screen(
    target_msg,
    draft_data: dict,
    user_tz: str,
    time_format: str = "24h",
):
    """Format and send the reminder confirmation card."""
    now_local = to_local(utc_now(), user_tz)
    target_dt_local = datetime.datetime.fromisoformat(draft_data["target_dt_local"])
    formatted_dt = format_russian_datetime(target_dt_local, now_local, time_format=time_format)

    slot_info = (
        f"\nℹ️ <i>Выбрано время: {escape_html(draft_data['time_slot_used'])}</i>"
        if draft_data.get("time_slot_used")
        else ""
    )
    if draft_data.get("is_recurring"):
        rule_desc = format_rrule_description(
            draft_data.get("recurrence_rule") or "",
            target_dt_local.strftime("%H:%M"),
        )
        rec_info = f"\n🔁 <i>{escape_html(rule_desc)}</i>"
    else:
        rec_info = ""

    text = (
        f"🔔 <b>Напомню {formatted_dt}:</b>\n\n"
        f"📌 <b>{escape_html(draft_data['text'])}</b>"
        f"{slot_info}{rec_info}\n\n"
        f"Всё верно?"
    )

    if isinstance(target_msg, Message):
        await target_msg.answer(text, parse_mode="HTML", reply_markup=get_confirmation_keyboard())
    elif isinstance(target_msg, CallbackQuery):
        try:
            await target_msg.message.edit_text(text, parse_mode="HTML", reply_markup=get_confirmation_keyboard())
        except TelegramBadRequest:
            pass


@router.callback_query(ReminderConfirmCallback.filter(F.action == "confirm"))
async def callback_confirm_create(
    call: CallbackQuery,
    state: FSMContext,
    user: User,
    user_tz: str,
    session: AsyncSession,
):
    """Save confirmed reminder draft to DB."""
    data = await state.get_data()
    if not data or "text" not in data or "target_dt_local" not in data:
        await call.answer("⚠️ Сессия истекла. Создайте напоминание заново.", show_alert=True)
        await state.clear()
        return

    await call.answer("Создано! ✅")
    target_dt_local = datetime.datetime.fromisoformat(data["target_dt_local"])
    reminder = await create_new_reminder(
        session=session,
        user=user,
        text=data["text"],
        target_dt_local=target_dt_local,
        is_recurring=data.get("is_recurring", False),
        recurrence_rule=data.get("recurrence_rule"),
    )

    await state.clear()
    time_fmt = user.settings.time_format if user.settings else "24h"
    now_local = to_local(utc_now(), user_tz)
    formatted_dt = format_russian_datetime(target_dt_local, now_local, time_format=time_fmt)
    rec_line = "\n🔁 <i>Повторяющееся напоминание</i>" if reminder.is_recurring else ""

    success_msg = (
        f"✅ <b>Напоминание создано!</b>\n\n"
        f"📌 <b>{escape_html(reminder.text)}</b>\n"
        f"⏰ {formatted_dt}{rec_line}"
    )
    try:
        await call.message.edit_text(success_msg, parse_mode="HTML", reply_markup=get_main_menu_keyboard())
    except TelegramBadRequest:
        pass


@router.callback_query(ReminderConfirmCallback.filter(F.action == "edit"))
async def callback_edit_draft_text(call: CallbackQuery, state: FSMContext):
    """Prompt user to edit text of the draft."""
    await call.answer()
    await state.set_state(CreateReminderStates.waiting_for_edit_text)
    await call.message.edit_text(
        "✏️ Напишите новый текст для напоминания:",
        reply_markup=get_back_to_menu_keyboard(),
    )


@router.callback_query(ReminderConfirmCallback.filter(F.action == "edit_time"))
async def callback_edit_draft_time(call: CallbackQuery, state: FSMContext):
    """Prompt user to edit date/time of the draft."""
    await call.answer()
    await state.set_state(CreateReminderStates.waiting_for_edit_time)
    await call.message.edit_text(
        "⏰ Напишите новое время (например: <i>«завтра в 18:00»</i> или <i>«через 30 минут»</i>):",
        parse_mode="HTML",
        reply_markup=get_back_to_menu_keyboard(),
    )


@router.callback_query(ReminderConfirmCallback.filter(F.action == "cancel"))
async def callback_cancel_draft(call: CallbackQuery, state: FSMContext):
    """Cancel creation draft."""
    await call.answer()
    await state.clear()
    try:
        await call.message.edit_text("❌ Действие отменено.", reply_markup=get_main_menu_keyboard())
    except TelegramBadRequest:
        pass


@router.callback_query(ClarifyTimeCallback.filter())
async def callback_clarify_time(
    call: CallbackQuery,
    callback_data: ClarifyTimeCallback,
    state: FSMContext,
    user: User,
    user_tz: str,
):
    """Handle preset time buttons from clarification screen."""
    await call.answer()
    data = await state.get_data()
    if "text" not in data:
        data["text"] = "Напоминание"

    now_local = to_local(utc_now(), user_tz)
    time_fmt = user.settings.time_format if user.settings else "24h"

    preset = callback_data.preset
    target_dt_local: Optional[datetime.datetime] = None

    if preset == "15m":
        target_dt_local = now_local + datetime.timedelta(minutes=15)
    elif preset == "1h":
        target_dt_local = now_local + datetime.timedelta(hours=1)
    elif preset == "tonight":
        target_dt_local = now_local.replace(hour=19, minute=0, second=0, microsecond=0)
        if target_dt_local <= now_local:
            target_dt_local += datetime.timedelta(days=1)
    elif preset == "tmr_9am":
        target_dt_local = (now_local + datetime.timedelta(days=1)).replace(hour=9, minute=0, second=0, microsecond=0)
    elif preset == "custom":
        await state.set_state(CreateReminderStates.waiting_for_time_clarification)
        await call.message.edit_text(
            f"✍️ Напишите время для напоминания «<b>{escape_html(data['text'])}</b>»\n"
            f"(например: <i>«завтра в 18:00»</i> или <i>«через 40 минут»</i>):",
            parse_mode="HTML",
            reply_markup=get_back_to_menu_keyboard(),
        )
        return

    if target_dt_local:
        data["target_dt_local"] = target_dt_local.isoformat()
        data["is_recurring"] = False
        data["recurrence_rule"] = None
        await state.set_state(CreateReminderStates.waiting_for_confirmation)
        await state.update_data(data)
        await show_confirmation_screen(call, data, user_tz, time_format=time_fmt)
