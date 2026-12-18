"""Callback query handlers for interactive buttons attached to reminder cards."""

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
    format_russian_datetime,
    format_clock_time,
    utc_now,
    to_local,
)
from app.bot.keyboards.inline import (
    get_snooze_options_keyboard,
    get_single_reminder_detail_keyboard,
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
    session: AsyncSession,
):
    """Display dedicated detail control card for a SPECIFIC chosen reminder."""
    await call.answer()
    reminder = await crud.get_reminder_by_id(session, callback_data.reminder_id)
    if not reminder or reminder.user_id != user.id:
        await call.message.edit_text("⚠️ Напоминание не найдено.", reply_markup=get_main_menu_keyboard())
        return

    time_fmt = user.settings.time_format if user.settings else "24h"
    now_local = to_local(utc_now(), user_tz)
    due_local = to_local(reminder.due_at, user_tz)
    formatted_dt = format_russian_datetime(due_local, now_local, time_format=time_fmt)
    clock_str = format_clock_time(due_local, time_fmt)

    rec_info = f"\n🔁 <i>{format_rrule_description(reminder.recurrence_rule, clock_str)}</i>" if reminder.is_recurring else ""
    status_info = "\n⏸ <i>Статус: Приостановлено</i>" if reminder.status == "PAUSED" else ""

    text = (
        f"📌 <b>НАПОМИНАНИЕ</b>\n\n"
        f"<b>{escape_html(reminder.text)}</b>\n"
        f"⏰ {formatted_dt}"
        f"{rec_info}{status_info}\n\n"
        f"<i>Выберите действие ниже:</i>"
    )

    back_target = "recurring" if reminder.is_recurring else "list"
    reply_markup = get_single_reminder_detail_keyboard(
        reminder_id=reminder.id,
        is_recurring=reminder.is_recurring,
        is_paused=(reminder.status == "PAUSED"),
        back_target=back_target,
    )

    try:
        await call.message.edit_text(text, parse_mode="HTML", reply_markup=reply_markup)
    except TelegramBadRequest:
        pass


@router.callback_query(ReminderActionCallback.filter(F.action == "complete"))
async def callback_complete_reminder(
    call: CallbackQuery,
    callback_data: ReminderActionCallback,
    user: User,
    user_tz: str,
    session: AsyncSession,
):
    """Mark reminder as completed (or schedule next occurrence if recurring)."""
    reminder = await crud.get_reminder_by_id(session, callback_data.reminder_id)
    if not reminder or reminder.user_id != user.id:
        await call.answer("⚠️ Напоминание не найдено.")
        return

    await call.answer("Выполнено! 🎉")
    time_fmt = user.settings.time_format if user.settings else "24h"
    updated = await mark_reminder_completed(session, reminder.id, user_tz)

    if updated and updated.status == "ACTIVE":
        now_local = to_local(utc_now(), user_tz)
        due_local = to_local(updated.due_at, user_tz)
        formatted_dt = format_russian_datetime(due_local, now_local, time_format=time_fmt)
        msg = (
            f"✅ <b>Выполнено!</b>\n\n"
            f"📌 <b>{escape_html(reminder.text)}</b>\n"
            f"🔁 Следующее напоминание: <b>{formatted_dt}</b>."
        )
    else:
        msg = f"✅ <b>Отлично! Напоминание выполнено:</b>\n<s>{escape_html(reminder.text)}</s>"

    try:
        await call.message.edit_text(msg, parse_mode="HTML", reply_markup=get_main_menu_keyboard())
    except TelegramBadRequest:
        pass


@router.callback_query(ReminderActionCallback.filter(F.action == "snooze_menu"))
async def callback_snooze_menu(
    call: CallbackQuery,
    callback_data: ReminderActionCallback,
    user: User,
    session: AsyncSession,
):
    """Display quick snooze choices immediately."""
    await call.answer()
    reminder = await crud.get_reminder_by_id(session, callback_data.reminder_id)
    if not reminder or reminder.user_id != user.id:
        await call.message.edit_text("⚠️ Напоминание не найдено.", reply_markup=get_main_menu_keyboard())
        return

    text = f"⏰ <b>На сколько отложить напоминание?</b>\n\n📌 <b>{escape_html(reminder.text)}</b>"
    reply_markup = get_snooze_options_keyboard(reminder.id)
    try:
        await call.message.edit_text(text, parse_mode="HTML", reply_markup=reply_markup)
    except TelegramBadRequest:
        pass


@router.callback_query(ReminderActionCallback.filter(F.action == "snooze"))
async def callback_snooze_execute(
    call: CallbackQuery,
    callback_data: ReminderActionCallback,
    state: FSMContext,
    user: User,
    user_tz: str,
    session: AsyncSession,
):
    """Execute snooze preset or prompt custom input."""
    reminder_id = callback_data.reminder_id
    preset = callback_data.value

    reminder = await crud.get_reminder_by_id(session, reminder_id)
    if not reminder or reminder.user_id != user.id:
        await call.answer("⚠️ Напоминание не найдено.")
        return

    if preset == "custom":
        await call.answer()
        await state.set_state(SnoozeStates.waiting_for_custom_snooze_time)
        await state.update_data({"snooze_reminder_id": reminder_id})
        await call.message.edit_text(
            "✍️ Укажите, через сколько или на когда отложить (например: <i>«через 45 минут»</i> или <i>«завтра в 10:00»</i>):",
            parse_mode="HTML",
            reply_markup=get_back_to_menu_keyboard(),
        )
        return

    await call.answer("Отложено!")
    time_fmt = user.settings.time_format if user.settings else "24h"
    res = await snooze_reminder(session, reminder_id, preset, user_tz)
    if res:
        updated, new_due_local = res
        now_local = to_local(utc_now(), user_tz)
        formatted_dt = format_russian_datetime(new_due_local, now_local, time_format=time_fmt)
        try:
            await call.message.edit_text(
                f"⏰ <b>Отложено!</b>\n\n📌 <b>{escape_html(updated.text)}</b>\nНапомню: {formatted_dt}.",
                parse_mode="HTML",
                reply_markup=get_main_menu_keyboard(),
            )
        except TelegramBadRequest:
            pass


@router.callback_query(ReminderActionCallback.filter(F.action == "delete"))
async def callback_delete_reminder(
    call: CallbackQuery,
    callback_data: ReminderActionCallback,
    user: User,
    session: AsyncSession,
):
    """Delete reminder from database."""
    reminder = await crud.get_reminder_by_id(session, callback_data.reminder_id)
    if not reminder or reminder.user_id != user.id:
        await call.answer("⚠️ Уже удалено.")
        try:
            await call.message.edit_text("🗑 <b>Напоминание удалено.</b>", parse_mode="HTML", reply_markup=get_main_menu_keyboard())
        except TelegramBadRequest:
            pass
        return

    await call.answer("Удалено!")
    await crud.delete_reminder(session, reminder.id)
    try:
        await call.message.edit_text(
            f"🗑 <b>Напоминание удалено:</b>\n<s>{escape_html(reminder.text)}</s>",
            parse_mode="HTML",
            reply_markup=get_main_menu_keyboard(),
        )
    except TelegramBadRequest:
        pass


@router.callback_query(ReminderActionCallback.filter(F.action == "edit_text"))
async def callback_edit_reminder_text(
    call: CallbackQuery,
    callback_data: ReminderActionCallback,
    state: FSMContext,
    user: User,
    session: AsyncSession,
):
    """Prompt user for updated text of existing reminder."""
    await call.answer()
    reminder = await crud.get_reminder_by_id(session, callback_data.reminder_id)
    if not reminder or reminder.user_id != user.id:
        await call.message.edit_text("⚠️ Напоминание не найдено.", reply_markup=get_main_menu_keyboard())
        return

    await state.set_state(CreateReminderStates.waiting_for_edit_text)
    await state.set_data({"edit_reminder_id": reminder.id})
    await call.message.edit_text(
        f"✏️ <b>Текущий текст:</b> {escape_html(reminder.text)}\n\nВведите новый текст для напоминания:",
        parse_mode="HTML",
        reply_markup=get_back_to_menu_keyboard(),
    )


@router.callback_query(ReminderActionCallback.filter(F.action == "reschedule"))
async def callback_reschedule_reminder(
    call: CallbackQuery,
    callback_data: ReminderActionCallback,
    state: FSMContext,
    user: User,
    session: AsyncSession,
):
    """Prompt user for new date/time of existing reminder."""
    await call.answer()
    reminder = await crud.get_reminder_by_id(session, callback_data.reminder_id)
    if not reminder or reminder.user_id != user.id:
        await call.message.edit_text("⚠️ Напоминание не найдено.", reply_markup=get_main_menu_keyboard())
        return

    await state.set_state(CreateReminderStates.waiting_for_edit_time)
    await state.set_data({"edit_reminder_id": reminder.id})
    await call.message.edit_text(
        f"⏰ <b>Перенос напоминания:</b> {escape_html(reminder.text)}\n\n"
        f"Напишите новое время (например: <i>«завтра в 19:00»</i>, <i>«через 2 часа»</i> или <i>«10:30»</i>):",
        parse_mode="HTML",
        reply_markup=get_back_to_menu_keyboard(),
    )
