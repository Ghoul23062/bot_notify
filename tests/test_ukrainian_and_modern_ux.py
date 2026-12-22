"""Comprehensive tests for Ukrainian NLP parsing, compound 'що' clauses, date formatting, and modern 1-step UX."""

import datetime
import pytest
from unittest.mock import AsyncMock, MagicMock
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.base import StorageKey
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud
from app.db.models import User
from app.services.parser.deterministic import parse_deterministic
from app.utils.datetime_utils import (
    format_localized_datetime,
    format_countdown,
    resolve_timezone_input,
)
from app.bot.keyboards.inline import get_main_menu_keyboard
from app.bot.handlers.create_reminder import _process_user_text_with_state


@pytest.fixture
def dec_now():
    # Tuesday, 22 December 2026, 10:19
    return datetime.datetime(2026, 12, 22, 10, 19, 0)


def test_real_screenshot_compound_ukrainian_sentence(dec_now):
    """Exact phrase from user's screenshot: '24 грудня в 20:00 що 25 числа на збаразьку29а на 10 ранку'."""
    res = parse_deterministic(
        "24 грудня в 20:00 що 25 числа на збаразьку29а на 10 ранку",
        dec_now,
        lang="uk",
    )
    assert res.target_datetime == datetime.datetime(2026, 12, 24, 20, 0)
    assert res.text == "25 числа на збаразьку29а на 10 ранку"
    assert res.is_recurring is False


def test_ukrainian_prepositions_dayparts_and_apostrophes(dec_now):
    # 'о 15:00'
    r1 = parse_deterministic("нагадай завтра о 15:00 зателефонувати мамі", dec_now)
    assert r1.target_datetime == datetime.datetime(2026, 12, 23, 15, 0)
    assert r1.text == "зателефонувати мамі"

    # 'об 11:30'
    r2 = parse_deterministic("післязавтра об 11:30 стоматолог", dec_now)
    assert r2.target_datetime == datetime.datetime(2026, 12, 24, 11, 30)
    assert r2.text == "стоматолог"

    # Typographic apostrophe + 'о 7 вечора' -> 19:00!
    r3 = parse_deterministic("у п’ятницю о 7 вечора тренування", dec_now)
    assert r3.target_datetime == datetime.datetime(2026, 12, 25, 19, 0)
    assert r3.text == "тренування"

    # '25 числа на 10 ранку'
    r4 = parse_deterministic("25 числа на 10 ранку на збаразьку 29а", dec_now)
    assert r4.target_datetime == datetime.datetime(2026, 12, 25, 10, 0)
    assert "збаразьку 29а" in r4.text


def test_ukrainian_relative_intervals(dec_now):
    r1 = parse_deterministic("через 20 хвилин вимкнути духовку", dec_now)
    assert r1.target_datetime == datetime.datetime(2026, 12, 22, 10, 39)
    assert r1.text == "вимкнути духовку"

    r2 = parse_deterministic("нагадай за півгодини перевірити пошту", dec_now)
    assert r2.target_datetime == datetime.datetime(2026, 12, 22, 10, 49)

    r3 = parse_deterministic("через півтори години зустріч", dec_now)
    assert r3.target_datetime == datetime.datetime(2026, 12, 22, 11, 49)

    r4 = parse_deterministic("за годину вийти з дому", dec_now)
    assert r4.target_datetime == datetime.datetime(2026, 12, 22, 11, 19)


def test_ukrainian_recurring_patterns(dec_now):
    r_daily = parse_deterministic("щодня о 21:00 випити вітаміни", dec_now)
    assert r_daily.is_recurring is True
    assert r_daily.recurrence_rule == "DAILY"
    assert r_daily.target_datetime == datetime.datetime(2026, 12, 22, 21, 0)
    assert r_daily.text == "випити вітаміни"

    r_work = parse_deterministic("по буднях о 08:30 ранкова кава", dec_now)
    assert r_work.is_recurring is True
    assert r_work.recurrence_rule == "WEEKLY;BYDAY=MO,TU,WE,TH,FR"
    assert r_work.target_datetime == datetime.datetime(2026, 12, 23, 8, 30)

    r_sat = parse_deterministic("щосуботи о 12:00 прибирання", dec_now)
    assert r_sat.is_recurring is True
    assert r_sat.recurrence_rule == "WEEKLY;BYDAY=SA"
    assert r_sat.target_datetime == datetime.datetime(2026, 12, 26, 12, 0)

    r_wknd = parse_deterministic("на вихідних о 10:00 пробіжка", dec_now)
    assert r_wknd.is_recurring is True
    assert r_wknd.recurrence_rule == "WEEKLY;BYDAY=SA,SU"

    r_month = parse_deterministic("щомісяця 1 числа о 10:00 оплатити інтернет", dec_now)
    assert r_month.is_recurring is True
    assert r_month.recurrence_rule == "MONTHLY;BYMONTHDAY=1"
    assert r_month.target_datetime == datetime.datetime(2027, 1, 1, 10, 0)

    r_hrs = parse_deterministic("кожні 2 години пити воду", dec_now)
    assert r_hrs.is_recurring is True
    assert r_hrs.recurrence_rule == "INTERVAL;HOURS=2"


def test_numeric_date_not_confused_with_time_and_currency_safe(dec_now):
    # "23.12" without preposition must be parsed as December 23rd, NOT 23:12!
    r_date = parse_deterministic("23.12 купити подарунок", dec_now)
    assert r_date.target_datetime == datetime.datetime(2026, 12, 23, 9, 0)
    assert r_date.text == "купити подарунок"

    # "купити яблук на 15 грн" must NOT treat "на 15" as 15:00!
    r_curr = parse_deterministic("купити яблук на 15 грн", dec_now, lang="uk")
    assert r_curr.target_datetime is None
    assert r_curr.clarification_needed is True
    assert r_curr.clarification_question == "Коли нагадати?"


def test_ukrainian_date_and_countdown_formatting(dec_now):
    dt_11 = datetime.datetime(2026, 12, 22, 11, 0)
    dt_20 = datetime.datetime(2026, 12, 24, 20, 0)

    assert format_localized_datetime(dt_11, dec_now, lang="uk") == "сьогодні об 11:00"
    assert format_localized_datetime(dt_20, dec_now, lang="uk") == "післязавтра, 24 грудня, о 20:00"
    assert format_countdown(dt_11, dec_now, lang="uk") == "через 41 хв"
    assert format_countdown(dt_20, dec_now, lang="uk") == "через 2 дн. 9 год"


def test_ukrainian_cities_and_compact_mobile_buttons():
    assert resolve_timezone_input("Тернопіль") in ("Europe/Kyiv", "Europe/Kiev")
    assert resolve_timezone_input("Івано-Франківськ") in ("Europe/Kyiv", "Europe/Kiev")
    assert resolve_timezone_input("Краків") == "Europe/Warsaw"
    assert resolve_timezone_input("український час") in ("Europe/Kyiv", "Europe/Kiev")
    assert resolve_timezone_input("польський час") == "Europe/Warsaw"

    for lang in ("uk", "ru"):
        kb = get_main_menu_keyboard(lang=lang)
        for row in kb.inline_keyboard:
            for btn in row:
                # Ensure no button exceeds mobile width (~16 chars)
                assert len(btn.text) <= 16, f"Button too long on mobile: {btn.text}"


@pytest.mark.asyncio
async def test_instant_one_step_creation_and_ukrainian_context_move(
    test_db_session: AsyncSession,
    test_user: User,
):
    storage = MemoryStorage()
    state = FSMContext(
        storage=storage,
        key=StorageKey(bot_id=1, chat_id=200, user_id=test_user.telegram_id),
    )
    msg = MagicMock()
    msg.answer = AsyncMock()

    # 1. Send message -> should create reminder immediately in 1 step!
    await _process_user_text_with_state(
        message=msg,
        text="завтра о 16:30 забрати посилку",
        state=state,
        user=test_user,
        user_tz="Europe/Kyiv",
        session=test_db_session,
        lang="uk",
    )

    reminders = await crud.get_active_reminders_for_user(test_db_session, test_user.id)
    assert len(reminders) == 1
    assert reminders[0].text == "забрати посилку"

    # 2. Send Ukrainian context shift: "відклади на післязавтра" -> preserves 16:30!
    await _process_user_text_with_state(
        message=msg,
        text="відклади на післязавтра",
        state=state,
        user=test_user,
        user_tz="Europe/Kyiv",
        session=test_db_session,
        lang="uk",
    )

    updated = await crud.get_reminder_by_id(test_db_session, reminders[0].id)
    assert updated is not None
    assert msg.answer.await_count == 2
