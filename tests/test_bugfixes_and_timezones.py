"""Tests for country/city timezone picker, strict timezone validation, and audited bug fixes."""

import datetime
import pytest
from unittest.mock import AsyncMock, MagicMock
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.base import StorageKey
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud
from app.db.models import User
from app.utils.datetime_utils import (
    resolve_timezone_input,
    is_valid_timezone,
    to_utc,
    escape_html,
)
from app.services.user_service import set_user_timezone, set_user_quiet_hours
from app.services.reminder_service import create_new_reminder
from app.services.scheduler_service import SchedulerService
from app.services.parser.deterministic import parse_deterministic
from app.bot.keyboards.inline import get_timezone_picker_keyboard, get_quiet_hours_keyboard
from app.bot.states import CreateReminderStates
from app.bot.handlers.create_reminder import _process_user_text_with_state
from app.bot.handlers import reminder_actions  # Ensure clean import with no missing symbols


def test_resolve_country_and_city_timezones():
    assert resolve_timezone_input("украинское") in ("Europe/Kyiv", "Europe/Kiev")
    assert resolve_timezone_input("Украина") in ("Europe/Kyiv", "Europe/Kiev")
    assert resolve_timezone_input("Київ") in ("Europe/Kyiv", "Europe/Kiev")
    assert resolve_timezone_input("Львов") in ("Europe/Kyiv", "Europe/Kiev")
    assert resolve_timezone_input("польское") == "Europe/Warsaw"
    assert resolve_timezone_input("Польское время") == "Europe/Warsaw"
    assert resolve_timezone_input("Варшава") == "Europe/Warsaw"
    assert resolve_timezone_input("Краков") == "Europe/Warsaw"
    assert resolve_timezone_input("немецкое") == "Europe/Berlin"
    assert resolve_timezone_input("Прага") == "Europe/Prague"
    assert resolve_timezone_input("UTC+2") == "Etc/GMT-2"
    assert resolve_timezone_input("абракадабра123") is None
    assert is_valid_timezone("абракадабра123") is False


@pytest.mark.asyncio
async def test_set_user_timezone_rejects_invalid_and_saves_canonical(
    test_db_session: AsyncSession,
    test_user: User,
):
    ok_invalid = await set_user_timezone(test_db_session, test_user.id, "несуществующий_пояс")
    assert ok_invalid is False

    ok_pl = await set_user_timezone(test_db_session, test_user.id, "польское")
    assert ok_pl is True

    refreshed = await crud.get_user_by_telegram_id(test_db_session, test_user.telegram_id)
    assert refreshed.settings.timezone == "Europe/Warsaw"


def test_timezone_and_quiet_keyboards_callback_data_valid():
    tz_kb = get_timezone_picker_keyboard("Europe/Warsaw", lang="ru")
    buttons = [btn for row in tz_kb.inline_keyboard for btn in row]
    assert any("✅ 🇵🇱 Польское" in b.text for b in buttons)
    for b in buttons:
        assert len(b.callback_data.encode("utf-8")) <= 64

    tz_kb_uk = get_timezone_picker_keyboard("Europe/Kyiv", lang="uk")
    buttons_uk = [btn for row in tz_kb_uk.inline_keyboard for btn in row]
    assert any("✅ 🇺🇦 Україна" in b.text for b in buttons_uk)
    for b in buttons_uk:
        assert len(b.callback_data.encode("utf-8")) <= 64

    mock_settings = MagicMock(
        language="uk",
        quiet_hours_enabled=True,
        quiet_action="delay",
        quiet_start="23:00",
        quiet_end="07:00",
    )
    qh_kb = get_quiet_hours_keyboard(mock_settings)
    for row in qh_kb.inline_keyboard:
        for b in row:
            assert len(b.callback_data.encode("utf-8")) <= 64


def test_parser_word_boundary_no_false_positive_vecherinka():
    now = datetime.datetime(2026, 12, 19, 12, 0, 0)
    res1 = parse_deterministic("купить торт на вечеринку", now)
    assert res1.target_datetime is None
    assert res1.clarification_needed is True

    res2 = parse_deterministic("утроить продажи", now)
    assert res2.target_datetime is None
    assert res2.clarification_needed is True


def test_parser_split_date_and_time_preserves_middle_text():
    now = datetime.datetime(2026, 12, 19, 12, 0, 0)
    res = parse_deterministic("завтра позвонить маме в 15:00", now)
    assert res.target_datetime == datetime.datetime(2026, 12, 20, 15, 0)
    assert res.text == "позвонить маме"


def test_parser_monthly_day_31_in_february_does_not_crash():
    feb_now = datetime.datetime(2026, 2, 15, 10, 0, 0)
    res = parse_deterministic("каждое 31 число в 12:00 отчёт", feb_now)
    assert res.is_recurring is True
    assert res.recurrence_rule == "MONTHLY;BYMONTHDAY=31"
    assert res.target_datetime == datetime.datetime(2026, 2, 28, 12, 0)


def test_parser_implicit_single_unit_relative():
    now = datetime.datetime(2026, 12, 19, 12, 0, 0)
    res_hr = parse_deterministic("через час позвонить врачу", now)
    assert res_hr.target_datetime == datetime.datetime(2026, 12, 19, 13, 0)
    assert "позвонить врачу" in res_hr.text

    res_15h = parse_deterministic("через полтора часа выключить духовку", now)
    assert res_15h.target_datetime == datetime.datetime(2026, 12, 19, 13, 30)


@pytest.mark.asyncio
async def test_quiet_hours_delay_keeps_reminder_active(
    test_db_session: AsyncSession,
    test_user: User,
    mock_bot,
    monkeypatch,
):
    # Freeze utc_now inside notification_service & scheduler_service to 01:30 Moscow (22:30 UTC prev day)
    fixed_utc = to_utc(datetime.datetime(2026, 8, 15, 1, 30, 0), "Europe/Moscow")
    monkeypatch.setattr("app.services.notification_service.utc_now", lambda: fixed_utc)
    monkeypatch.setattr("app.services.scheduler_service.utc_now", lambda: fixed_utc)

    await set_user_quiet_hours(
        test_db_session,
        test_user.id,
        enabled=True,
        start="23:00",
        end="07:00",
        action="delay",
    )

    reminder = await create_new_reminder(
        session=test_db_session,
        user=test_user,
        text="Ночное уведомление <важно>",
        target_dt_local=datetime.datetime(2026, 8, 15, 1, 25, 0),
    )

    scheduler = SchedulerService(bot=mock_bot)
    await scheduler.process_due_reminders(session=test_db_session)

    # Should NOT send during night and MUST stay ACTIVE shifted to 07:00 local!
    mock_bot.send_message.assert_not_called()
    refreshed = await crud.get_reminder_by_id(test_db_session, reminder.id)
    assert refreshed.status == "ACTIVE"
    assert refreshed.due_at == to_utc(datetime.datetime(2026, 8, 15, 7, 0, 0), "Europe/Moscow")


@pytest.mark.asyncio
async def test_clarification_state_preserves_original_reminder_text(
    test_db_session: AsyncSession,
    test_user: User,
):
    storage = MemoryStorage()
    state = FSMContext(
        storage=storage,
        key=StorageKey(bot_id=1, chat_id=100, user_id=test_user.telegram_id),
    )
    await state.set_state(CreateReminderStates.waiting_for_time_clarification)
    await state.set_data({"text": "купити молоко і хліб"})

    msg = MagicMock()
    msg.answer = AsyncMock()

    await _process_user_text_with_state(
        message=msg,
        text="завтра о 15:00",
        state=state,
        user=test_user,
        user_tz="Europe/Kyiv",
        session=test_db_session,
        lang="uk",
    )

    # Modern 1-step UX: replying with time immediately saves reminder in DB and clears state!
    assert await state.get_state() is None
    active = await crud.get_active_reminders_for_user(test_db_session, test_user.id)
    assert len(active) == 1
    assert active[0].text == "купити молоко і хліб"
