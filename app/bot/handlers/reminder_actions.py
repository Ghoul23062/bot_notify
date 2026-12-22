"""Callback query handlers for interactive buttons attached to reminder cards (localized uk/ru)."""

import logging
from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud
from app.db.models import User
from app.services.reminder_service import mark_reminder_completed, snooze_reminder
from app.utils.datetime_utils import (
    escape_html,
    format_localized_datetime,
    format_clock_time,
    format_countdown,
    utc_now,
    to_local,
)
from app.utils.i18n import t, normalize_lang
from app.bot.keyboards.inline import (
    get_snooze_options_keyboard,
    get_single_reminder_detail_keyboard,
    get_notification_actions_keyboard,
    get_open_menu_keyboard,
    get_main_menu_keyboard,
    get_back_to_menu_keyboard,
)
from app.bot.keyboards.callbacks import ReminderActionCallback
from app.bot.states import SnoozeStates, CreateReminderStates
from app.bot.handlers.recurring import format_rrule_description

logger = logging.getLogger(__name__)
router = Router()


@router.callback_query(ReminderActionCallback.filter(F.action == "view_detail"))
async def callback_view_detail(
    call: CallbackQuery,
    callback_data: ReminderActionCallback,
    user: User,
    user_tz: str,
    user_lang: str,
    session: AsyncSession,
):
    """Display dedicated detail control card for a SPECIFIC chosen reminder."""
    await call.answer()
    lang = normalize_lang(user_lang)
    reminder = await crud.get_reminder_by_id(session, callback_data.reminder_id)
    if not reminder or reminder.user_id != user.id:
        await call.message.edit_text(t("not_found", lang), reply_markup=get_main_menu_keyboard(lang))
        return

    time_fmt = user.settings.time_format if user.settings else "24h"
    now_local = to_local(utc_now(), user_tz)
    due_local = to_local(reminder.due_at, user_tz)
    formatted_dt = format_localized_datetime(due_local, now_local, time_format=time_fmt, lang=lang)
    clock_str = format_clock_time(due_local, time_fmt)
    cd = format_countdown(due_local, now_local, lang=lang)
    cd_line = f"\n⏳ <i>{cd}</i>" if cd else ""

    rec_info = (
        f"\n🔁 <i>{format_rrule_description(reminder.recurrence_rule, clock_str, lang=lang)}</i>"
        if reminder.is_recurring
        else ""
    )
    status_info = t("detail_paused", lang) if reminder.status == "PAUSED" else ""

    text = (
        f"{t('detail_title', lang)}\n\n"
        f"<b>{escape_html(reminder.text)}</b>\n"
        f"🗓 {formatted_dt}{cd_line}"
        f"{rec_info}{status_info}\n\n"
        f"{t('detail_choose', lang)}"
    )

    back_target = "recurring" if reminder.is_recurring else "list"
    reply_markup = get_single_reminder_detail_keyboard(
        reminder_id=reminder.id,
        is_recurring=reminder.is_recurring,
        is_paused=(reminder.status == "PAUSED"),
        back_target=back_target,
        lang=lang,
    )

    try:
        await call.message.edit_text(text, parse_mode="HTML", reply_markup=reply_markup)
    except TelegramBadRequest:
        pass


@router.callback_query(ReminderActionCallback.filter(F.action == "back_notif"))
async def callback_back_to_notification(
    call: CallbackQuery,
    callback_data: ReminderActionCallback,
    user: User,
    user_tz: str,
    user_lang: str,
    session: AsyncSession,
):
    """Restore notification card when user presses Back inside snooze menu."""
    await call.answer()
    lang = normalize_lang(user_lang)
    reminder = await crud.get_reminder_by_id(session, callback_data.reminder_id)
    if not reminder or reminder.user_id != user.id:
        await call.message.edit_text(t("not_found", lang), reply_markup=get_open_menu_keyboard(lang))
        return

    time_fmt = user.settings.time_format if user.settings else "24h"
    due_local = to_local(reminder.due_at, user_tz)
    time_str = format_clock_time(due_local, time_fmt)
    rec_part = f" • {t('recurring_tag', lang)}" if reminder.is_recurring else ""

    text_msg = (
        f"{t('notification_title', lang)}\n\n"
        f"📌 <b>{escape_html(reminder.text)}</b>\n"
        f"⏰ {time_str}{rec_part}"
    )
    try:
        await call.message.edit_text(
            text_msg,
            parse_mode="HTML",
            reply_markup=get_notification_actions_keyboard(reminder.id, lang=lang),
        )
    except TelegramBadRequest:
        pass


@router.callback_query(ReminderActionCallback.filter(F.action == "complete"))
async def callback_complete_reminder(
    call: CallbackQuery,
    callback_data: ReminderActionCallback,
    user: User,
    user_tz: str,
    user_lang: str,
    session: AsyncSession,
):
    """Mark reminder as completed while keeping card preserved in chat history."""
    lang = normalize_lang(user_lang)
    reminder = await crud.get_reminder_by_id(session, callback_data.reminder_id)
    if not reminder or reminder.user_id != user.id:
        await call.answer(t("not_found", lang))
        return

    await call.answer(t("done_toast", lang))
    time_fmt = user.settings.time_format if user.settings else "24h"
    updated = await mark_reminder_completed(session, reminder.id, user_tz)

    if updated and updated.status == "ACTIVE":
        now_local = to_local(utc_now(), user_tz)
        due_local = to_local(updated.due_at, user_tz)
        formatted_dt = format_localized_datetime(due_local, now_local, time_format=time_fmt, lang=lang)
        msg = t("done_recurring_card", lang, text=escape_html(reminder.text), when=formatted_dt)
    else:
        msg = t("done_once_card", lang, text=escape_html(reminder.text))

    try:
        await call.message.edit_text(msg, parse_mode="HTML", reply_markup=get_open_menu_keyboard(lang))
    except TelegramBadRequest:
        pass


@router.callback_query(ReminderActionCallback.filter(F.action == "snooze_menu"))
async def callback_snooze_menu(
    call: CallbackQuery,
    callback_data: ReminderActionCallback,
    user: User,
    user_lang: str,
    session: AsyncSession,
):
    """Display quick snooze choices immediately."""
    await call.answer()
    lang = normalize_lang(user_lang)
    reminder = await crud.get_reminder_by_id(session, callback_data.reminder_id)
    if not reminder or reminder.user_id != user.id:
        await call.message.edit_text(t("not_found", lang), reply_markup=get_open_menu_keyboard(lang))
        return

    text = t("snooze_title", lang, text=escape_html(reminder.text))
    try:
        await call.message.edit_text(
            text,
            parse_mode="HTML",
            reply_markup=get_snooze_options_keyboard(reminder.id, lang=lang),
        )
    except TelegramBadRequest:
        pass


@router.callback_query(ReminderActionCallback.filter(F.action == "snooze"))
async def callback_snooze_execute(
    call: CallbackQuery,
    callback_data: ReminderActionCallback,
    state: FSMContext,
    user: User,
    user_tz: str,
    user_lang: str,
    session: AsyncSession,
):
    """Execute snooze preset or prompt custom input."""
    lang = normalize_lang(user_lang)
    reminder_id = callback_data.reminder_id
    preset = callback_data.value

    reminder = await crud.get_reminder_by_id(session, reminder_id)
    if not reminder or reminder.user_id != user.id:
        await call.answer(t("not_found", lang))
        return

    if preset == "custom":
        await call.answer()
        await state.set_state(SnoozeStates.waiting_for_custom_snooze_time)
        await state.update_data({"snooze_reminder_id": reminder_id})
        await call.message.edit_text(
            t("snooze_custom_prompt", lang),
            parse_mode="HTML",
            reply_markup=get_back_to_menu_keyboard(lang),
        )
        return

    await call.answer(t("snooze_toast", lang))
    time_fmt = user.settings.time_format if user.settings else "24h"
    res = await snooze_reminder(session, reminder_id, preset, user_tz)
    if res:
        updated, new_due_local = res
        now_local = to_local(utc_now(), user_tz)
        formatted_dt = format_localized_datetime(new_due_local, now_local, time_format=time_fmt, lang=lang)
        cd = format_countdown(new_due_local, now_local, lang=lang)
        cd_line = f"\n⏳ <i>{cd}</i>" if cd else ""
        try:
            await call.message.edit_text(
                t("snooze_done_card", lang, text=escape_html(updated.text), when=formatted_dt, countdown=cd_line),
                parse_mode="HTML",
                reply_markup=get_created_reminder_keyboard(updated.id, lang=lang),
            )
        except TelegramBadRequest:
            pass


@router.callback_query(ReminderActionCallback.filter(F.action == "delete"))
async def callback_delete_reminder(
    call: CallbackQuery,
    callback_data: ReminderActionCallback,
    user: User,
    user_lang: str,
    session: AsyncSession,
):
    """Delete reminder from database while keeping clean history card."""
    lang = normalize_lang(user_lang)
    reminder = await crud.get_reminder_by_id(session, callback_data.reminder_id)
    if not reminder or reminder.user_id != user.id:
        await call.answer(t("not_found", lang))
        return

    await call.answer(t("deleted_toast", lang))
    await crud.delete_reminder(session, reminder.id)
    try:
        await call.message.edit_text(
            t("deleted_card", lang, text=escape_html(reminder.text)),
            parse_mode="HTML",
            reply_markup=get_open_menu_keyboard(lang),
        )
    except TelegramBadRequest:
        pass


@router.callback_query(ReminderActionCallback.filter(F.action == "edit_text"))
async def callback_edit_reminder_text(
    call: CallbackQuery,
    callback_data: ReminderActionCallback,
    state: FSMContext,
    user: User,
    user_lang: str,
    session: AsyncSession,
):
    """Prompt user for updated text of existing reminder."""
    await call.answer()
    lang = normalize_lang(user_lang)
    reminder = await crud.get_reminder_by_id(session, callback_data.reminder_id)
    if not reminder or reminder.user_id != user.id:
        await call.message.edit_text(t("not_found", lang), reply_markup=get_open_menu_keyboard(lang))
        return

    await state.set_state(CreateReminderStates.waiting_for_edit_text)
    await state.set_data({"edit_reminder_id": reminder.id})
    await call.message.edit_text(
        t("edit_text_prompt", lang, text=escape_html(reminder.text)),
        parse_mode="HTML",
        reply_markup=get_back_to_menu_keyboard(lang),
    )


@router.callback_query(ReminderActionCallback.filter(F.action == "reschedule"))
async def callback_reschedule_reminder(
    call: CallbackQuery,
    callback_data: ReminderActionCallback,
    state: FSMContext,
    user: User,
    user_lang: str,
    session: AsyncSession,
):
    """Prompt user for new date/time of existing reminder."""
    await call.answer()
    lang = normalize_lang(user_lang)
    reminder = await crud.get_reminder_by_id(session, callback_data.reminder_id)
    if not reminder or reminder.user_id != user.id:
        await call.message.edit_text(t("not_found", lang), reply_markup=get_open_menu_keyboard(lang))
        return

    await state.set_state(CreateReminderStates.waiting_for_edit_time)
    await state.set_data({"edit_reminder_id": reminder.id})
    await call.message.edit_text(
        t("edit_time_prompt", lang, text=escape_html(reminder.text)),
        parse_mode="HTML",
        reply_markup=get_back_to_menu_keyboard(lang),
    )
