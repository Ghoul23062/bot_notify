"""Modern 1-step natural language & voice reminder creation, clarification, and context reschedule (uk/ru)."""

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
from app.db.models import User, Reminder
from app.utils.datetime_utils import (
    escape_html,
    utc_now,
    to_local,
    to_utc,
    format_localized_datetime,
    format_clock_time,
    format_countdown,
)
from app.utils.i18n import t, normalize_lang
from app.services.parser import parse_reminder_input
from app.services.parser.deterministic import ParsedReminder
from app.services.reminder_service import create_new_reminder, reschedule_last_context_reminder
from app.services.voice_service import download_voice_file, transcribe_voice
from app.bot.keyboards.inline import (
    get_created_reminder_keyboard,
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
    r"^(?:перенеси(?:ть|ти)?|відклади|відкласти|посунь|посунути|отложи(?:ть)?|сдвинь|сдвинуть)\s+(?:на\s+)?(.+)$",
    flags=re.IGNORECASE,
)


async def _parse_time_reply(
    text: str,
    now_local: datetime.datetime,
    user_tz: str,
    lang: str = "uk",
) -> ParsedReminder:
    """Parse a user reply specifying only time/date (e.g. 'завтра о 15:00', '18:30', '18', 'за годину')."""
    parsed = await parse_reminder_input(text, now_local, user_tz, lang=lang)
    if parsed.target_datetime:
        return parsed

    stripped = text.strip()
    if re.fullmatch(r"([0-1]?[0-9]|2[0-3])", stripped):
        return await parse_reminder_input(f"о {stripped}:00", now_local, user_tz, lang=lang)

    return await parse_reminder_input(f"о {stripped}", now_local, user_tz, lang=lang)


def _format_created_card_text(
    reminder: Reminder,
    target_dt_local: datetime.datetime,
    now_local: datetime.datetime,
    time_format: str = "24h",
    lang: str = "uk",
    time_slot_used: Optional[str] = None,
) -> str:
    """Build sleek created reminder card with formatted date, countdown, and recurrence info."""
    code = normalize_lang(lang)
    formatted_dt = format_localized_datetime(target_dt_local, now_local, time_format=time_format, lang=code)
    cd = format_countdown(target_dt_local, now_local, lang=code)
    cd_line = f"\n⏳ <i>{cd}</i>" if cd else ""
    slot_line = t("slot_info", code, slot=escape_html(time_slot_used)) if time_slot_used else ""

    if reminder.is_recurring:
        clock_str = format_clock_time(target_dt_local, time_format)
        rule_desc = format_rrule_description(reminder.recurrence_rule or "", clock_str, lang=code)
        rec_line = f"\n🔁 <i>{escape_html(rule_desc)}</i>"
    else:
        rec_line = ""

    return t(
        "created_card",
        code,
        text=escape_html(reminder.text),
        when=formatted_dt,
        countdown=cd_line,
        slot=slot_line,
        rec=rec_line,
    )


@router.message(Command("remind"))
async def cmd_remind(
    message: Message,
    state: FSMContext,
    user: User,
    user_tz: str,
    user_lang: str,
    session: AsyncSession,
):
    """Handle /remind text command."""
    lang = normalize_lang(user_lang)
    text = (message.text or "").partition(" ")[2].strip()
    if not text:
        await state.set_state(CreateReminderStates.waiting_for_text)
        await message.answer(t("create_prompt", lang), parse_mode="HTML", reply_markup=get_back_to_menu_keyboard(lang))
        return

    await process_reminder_text(message, text, state, user, user_tz, session, lang=lang)


@router.message(F.voice | F.audio)
async def handle_voice_input(
    message: Message,
    bot: Bot,
    state: FSMContext,
    user: User,
    user_tz: str,
    user_lang: str,
    session: AsyncSession,
):
    """Handle incoming Telegram voice notes and audio messages in Ukrainian & Russian."""
    lang = normalize_lang(user_lang)
    await bot.send_chat_action(message.chat.id, action="typing")
    file_id = message.voice.file_id if message.voice else message.audio.file_id

    try:
        audio_bytes = await download_voice_file(bot, file_id)
        transcribed_text = await transcribe_voice(audio_bytes, lang=lang)

        if not transcribed_text:
            msg = t("voice_no_key", lang) if not (settings.ai_api_key or settings.groq_api_key) else t("voice_failed", lang)
            await message.answer(msg, parse_mode="HTML", reply_markup=get_main_menu_keyboard(lang))
            return

        await message.answer(t("voice_recognized", lang, text=escape_html(transcribed_text)), parse_mode="HTML")
        await _process_user_text_with_state(message, transcribed_text, state, user, user_tz, session, lang=lang)

    except Exception as e:
        logger.error(f"Error handling voice message: {e}", exc_info=True)
        await message.answer(t("voice_error", lang))


@router.message(F.text & ~F.text.startswith("/"))
async def handle_freeform_text(
    message: Message,
    state: FSMContext,
    user: User,
    user_tz: str,
    user_lang: str,
    session: AsyncSession,
):
    """Handle freeform natural language text input and active FSM states."""
    text = (message.text or "").strip()
    if not text:
        return
    await _process_user_text_with_state(message, text, state, user, user_tz, session, lang=normalize_lang(user_lang))


async def _process_user_text_with_state(
    message: Message,
    text: str,
    state: FSMContext,
    user: User,
    user_tz: str,
    session: AsyncSession,
    lang: str = "uk",
):
    """Shared state-aware text router for both typed text and transcribed voice notes."""
    code = normalize_lang(lang)
    current_state = await state.get_state()
    time_fmt = user.settings.time_format if user.settings else "24h"

    # 1. State: Editing text of an existing reminder
    if current_state == CreateReminderStates.waiting_for_edit_text.state:
        data = await state.get_data()
        edit_reminder_id = data.get("edit_reminder_id")
        await state.clear()

        if edit_reminder_id:
            existing = await crud.get_reminder_by_id(session, edit_reminder_id)
            if existing and existing.user_id == user.id:
                updated_rem = await crud.update_reminder_text(session, edit_reminder_id, text)
                now_local = to_local(utc_now(), user_tz)
                due_local = to_local(updated_rem.due_at, user_tz)
                when_str = format_localized_datetime(due_local, now_local, time_format=time_fmt, lang=code)
                await message.answer(
                    t("edit_text_done", code, text=escape_html(updated_rem.text), when=when_str),
                    parse_mode="HTML",
                    reply_markup=get_created_reminder_keyboard(updated_rem.id, lang=code),
                )
            else:
                await message.answer(t("not_found", code), reply_markup=get_main_menu_keyboard(code))
            return

    # 2. State: Clarifying missing time for a draft reminder ("Коли нагадати?") -> Instant create!
    if current_state == CreateReminderStates.waiting_for_time_clarification.state:
        data = await state.get_data()
        saved_text = data.get("text")
        now_local = to_local(utc_now(), user_tz)
        parsed = await _parse_time_reply(text, now_local, user_tz, lang=code)

        if parsed.target_datetime and saved_text:
            await state.clear()
            reminder = await create_new_reminder(
                session=session,
                user=user,
                text=saved_text,
                target_dt_local=parsed.target_datetime,
                is_recurring=parsed.is_recurring,
                recurrence_rule=parsed.recurrence_rule,
            )
            card = _format_created_card_text(
                reminder=reminder,
                target_dt_local=parsed.target_datetime,
                now_local=now_local,
                time_format=time_fmt,
                lang=code,
                time_slot_used=parsed.time_slot_used,
            )
            await message.answer(card, parse_mode="HTML", reply_markup=get_created_reminder_keyboard(reminder.id, lang=code))
            return
        else:
            await message.answer(t("time_parse_failed", code), parse_mode="HTML")
            return

    # 3. State: Editing/rescheduling time of an existing reminder
    if current_state == CreateReminderStates.waiting_for_edit_time.state:
        now_local = to_local(utc_now(), user_tz)
        parsed = await _parse_time_reply(text, now_local, user_tz, lang=code)

        if parsed.target_datetime:
            data = await state.get_data()
            edit_reminder_id = data.get("edit_reminder_id")
            await state.clear()

            if edit_reminder_id:
                existing = await crud.get_reminder_by_id(session, edit_reminder_id)
                if existing and existing.user_id == user.id:
                    new_due_utc = to_utc(parsed.target_datetime, user_tz)
                    keep_status = "PAUSED" if existing.status == "PAUSED" else "ACTIVE"
                    updated_rem = await crud.update_reminder_due_at(
                        session, edit_reminder_id, new_due_utc, status=keep_status
                    )
                    formatted_dt = format_localized_datetime(parsed.target_datetime, now_local, time_format=time_fmt, lang=code)
                    cd = format_countdown(parsed.target_datetime, now_local, lang=code)
                    cd_line = f"\n⏳ <i>{cd}</i>" if cd else ""
                    await message.answer(
                        t("edit_time_done", code, text=escape_html(updated_rem.text), when=formatted_dt, countdown=cd_line),
                        parse_mode="HTML",
                        reply_markup=get_created_reminder_keyboard(updated_rem.id, lang=code),
                    )
                else:
                    await message.answer(t("not_found", code), reply_markup=get_main_menu_keyboard(code))
                return
        else:
            await message.answer(t("time_parse_failed", code), parse_mode="HTML")
            return

    # 4. State: Custom Snooze input
    if current_state == SnoozeStates.waiting_for_custom_snooze_time.state:
        now_local = to_local(utc_now(), user_tz)
        parsed = await _parse_time_reply(text, now_local, user_tz, lang=code)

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
                formatted_dt = format_localized_datetime(parsed.target_datetime, now_local, time_format=time_fmt, lang=code)
                cd = format_countdown(parsed.target_datetime, now_local, lang=code)
                cd_line = f"\n⏳ <i>{cd}</i>" if cd else ""
                await message.answer(
                    t("snooze_done_card", code, text=escape_html(updated_rem.text), when=formatted_dt, countdown=cd_line),
                    parse_mode="HTML",
                    reply_markup=get_created_reminder_keyboard(updated_rem.id, lang=code),
                )
            else:
                await message.answer(t("not_found", code), reply_markup=get_main_menu_keyboard(code))
            return
        else:
            await message.answer(t("time_parse_failed", code), parse_mode="HTML")
            return

    # 5. Context phrases: "перенеси на завтра", "відклади на 19:00", "отложи на 18:00"
    m_ctx = CONTEXT_RESCHEDULE_RE.match(text)
    if m_ctx:
        now_local = to_local(utc_now(), user_tz)
        time_part = m_ctx.group(1).strip()
        parsed_context = await _parse_time_reply(time_part, now_local, user_tz, lang=code)
        if not parsed_context.target_datetime:
            parsed_context = await _parse_time_reply(f"через {time_part}", now_local, user_tz, lang=code)

        if parsed_context.target_datetime:
            last_rem = await crud.get_last_context_reminder(session, user.id)
            if not last_rem:
                await message.answer(t("context_none", code), reply_markup=get_main_menu_keyboard(code))
                return

            target_dt = parsed_context.target_datetime
            if parsed_context.time_slot_used == "09:00":
                orig_local = to_local(last_rem.due_at, user_tz)
                target_dt = target_dt.replace(hour=orig_local.hour, minute=orig_local.minute)

            updated = await reschedule_last_context_reminder(session, user.id, user_tz, target_dt)
            if updated:
                await state.clear()
                formatted_dt = format_localized_datetime(target_dt, now_local, time_format=time_fmt, lang=code)
                await message.answer(
                    t("context_moved", code, text=escape_html(updated.text), when=formatted_dt),
                    parse_mode="HTML",
                    reply_markup=get_created_reminder_keyboard(updated.id, lang=code),
                )
                return

    # 6. Default flow: parse text and create reminder immediately in 1 step!
    await process_reminder_text(message, text, state, user, user_tz, session, lang=code)


async def process_reminder_text(
    message: Message,
    text: str,
    state: FSMContext,
    user: User,
    user_tz: str,
    session: AsyncSession,
    lang: str = "uk",
):
    """Parse text and either create immediately (1-step modern UX) or ask quick time clarification."""
    code = normalize_lang(lang)
    now_local = to_local(utc_now(), user_tz)
    time_fmt = user.settings.time_format if user.settings else "24h"
    parsed = await parse_reminder_input(text, now_local, user_tz, lang=code)

    if parsed.target_datetime:
        await state.clear()
        reminder = await create_new_reminder(
            session=session,
            user=user,
            text=parsed.text,
            target_dt_local=parsed.target_datetime,
            is_recurring=parsed.is_recurring,
            recurrence_rule=parsed.recurrence_rule,
        )
        card = _format_created_card_text(
            reminder=reminder,
            target_dt_local=parsed.target_datetime,
            now_local=now_local,
            time_format=time_fmt,
            lang=code,
            time_slot_used=parsed.time_slot_used,
        )
        await message.answer(
            card,
            parse_mode="HTML",
            reply_markup=get_created_reminder_keyboard(reminder.id, lang=code),
        )
    else:
        await state.set_state(CreateReminderStates.waiting_for_time_clarification)
        await state.set_data({"text": parsed.text})
        question = escape_html(parsed.clarification_question or t("clarify_question_default", code))
        msg = t("clarify_card", code, question=question, text=escape_html(parsed.text))
        await message.answer(msg, parse_mode="HTML", reply_markup=get_clarification_keyboard(code))


@router.callback_query(ReminderConfirmCallback.filter(F.action == "cancel"))
async def callback_cancel_draft(call: CallbackQuery, state: FSMContext, user_lang: str):
    """Cancel clarification/draft screen."""
    lang = normalize_lang(user_lang)
    await call.answer()
    await state.clear()
    try:
        await call.message.edit_text(t("action_cancelled", lang), reply_markup=get_main_menu_keyboard(lang))
    except TelegramBadRequest:
        pass


@router.callback_query(ClarifyTimeCallback.filter())
async def callback_clarify_time(
    call: CallbackQuery,
    callback_data: ClarifyTimeCallback,
    state: FSMContext,
    user: User,
    user_tz: str,
    user_lang: str,
    session: AsyncSession,
):
    """Handle preset time buttons from clarification screen -> create immediately in 1 tap!"""
    lang = normalize_lang(user_lang)
    await call.answer()
    data = await state.get_data()
    rem_text = data.get("text") or ("Нагадування" if lang == "uk" else "Напоминание")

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
            t("clarify_custom_prompt", lang, text=escape_html(rem_text)),
            parse_mode="HTML",
            reply_markup=get_back_to_menu_keyboard(lang),
        )
        return

    if target_dt_local:
        await state.clear()
        reminder = await create_new_reminder(
            session=session,
            user=user,
            text=rem_text,
            target_dt_local=target_dt_local,
            is_recurring=False,
            recurrence_rule=None,
        )
        card = _format_created_card_text(
            reminder=reminder,
            target_dt_local=target_dt_local,
            now_local=now_local,
            time_format=time_fmt,
            lang=lang,
        )
        try:
            await call.message.edit_text(
                card,
                parse_mode="HTML",
                reply_markup=get_created_reminder_keyboard(reminder.id, lang=lang),
            )
        except TelegramBadRequest:
            pass
