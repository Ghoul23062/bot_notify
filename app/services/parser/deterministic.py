"""Deterministic Russian natural language parser for dates, times, relative intervals, and recurrences."""

import re
import calendar
import datetime
from dataclasses import dataclass
from typing import Optional, List, Tuple, Union
from dateutil.relativedelta import relativedelta


@dataclass
class ParsedReminder:
    text: str
    target_datetime: Optional[datetime.datetime] = None
    is_recurring: bool = False
    recurrence_rule: Optional[str] = None
    recurrence_end_at: Optional[datetime.datetime] = None
    time_slot_used: Optional[str] = None
    confidence: float = 1.0
    clarification_needed: bool = False
    clarification_question: Optional[str] = None


# Default time slots for vague time words (matched ONLY on strict word boundaries!)
DEFAULT_TIME_SLOTS = {
    "утром": (9, 0, "утро (09:00)"),
    "утро": (9, 0, "утро (09:00)"),
    "днем": (14, 0, "день (14:00)"),
    "днём": (14, 0, "день (14:00)"),
    "вечером": (19, 0, "вечер (19:00)"),
    "вечер": (19, 0, "вечер (19:00)"),
    "ночью": (22, 0, "ночь (22:00)"),
    "ночь": (22, 0, "ночь (22:00)"),
}

TIME_SLOT_RE = re.compile(
    r"\b(утром|утро|днем|днём|вечером|вечер|ночью|ночь)\b",
    flags=re.IGNORECASE,
)

WEEKDAYS_MAP = {
    "понедельник": 0, "пн": 0, "понедельникам": 0,
    "вторник": 1, "вт": 1, "вторникам": 1,
    "среду": 2, "среда": 2, "ср": 2, "средам": 2,
    "четверг": 3, "чт": 3, "четвергам": 3,
    "пятницу": 4, "пятница": 4, "пт": 4, "пятницам": 4,
    "субботу": 5, "суббота": 5, "сб": 5, "субботам": 5,
    "воскресенье": 6, "вс": 6, "воскресеньям": 6
}

RRULE_DAY_CODES = {0: "MO", 1: "TU", 2: "WE", 3: "TH", 4: "FR", 5: "SA", 6: "SU"}

MONTH_MAP = {
    "января": 1, "январь": 1,
    "февраля": 2, "февраль": 2,
    "марта": 3, "март": 3,
    "апреля": 4, "апрель": 4,
    "мая": 5, "май": 5,
    "июня": 6, "июнь": 6,
    "июля": 7, "июль": 7,
    "августа": 8, "август": 8,
    "сентября": 9, "сентябрь": 9,
    "октября": 10, "октябрь": 10,
    "ноября": 11, "ноябрь": 11,
    "декабря": 12, "декабрь": 12
}


def clean_reminder_text(text: str) -> str:
    """Strip prefix phrases like 'напомни', 'напомнить мне', 'не забудь'."""
    text = re.sub(
        r"^(напомни(ть)?|пожалуйста|не забудь(те)?|поставь напоминание|напоминалка)\s+(мне\s+)?",
        "",
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(r"\s+(напомни(ть)?|не забудь(те)?)$", "", text, flags=re.IGNORECASE)
    return text.strip()


def _safe_replace_day(base_dt: datetime.datetime, dom: int, hour: int, minute: int) -> datetime.datetime:
    """Replace day of month safely clamping to month's max day (e.g. 31 -> 28/29 in Feb, 30 in Apr)."""
    max_day = calendar.monthrange(base_dt.year, base_dt.month)[1]
    clamped_day = min(max(1, dom), max_day)
    return base_dt.replace(day=clamped_day, hour=hour, minute=minute, second=0, microsecond=0)


def _match_time_slot(text: str) -> Tuple[Optional[int], Optional[int], Optional[str], Optional[Tuple[int, int]]]:
    """Match vague time words strictly on word boundaries so 'вечеринка'/'утроить' don't match."""
    m = TIME_SLOT_RE.search(text)
    if not m:
        return None, None, None, None
    key = m.group(1).lower()
    sh, sm, label = DEFAULT_TIME_SLOTS[key]
    return sh, sm, label, (m.start(), m.end())


def parse_deterministic(text: str, now_local: datetime.datetime) -> ParsedReminder:
    """Main deterministic parsing function for Russian text queries."""
    original_input = text.strip()
    cleaned = clean_reminder_text(original_input)
    lower_text = cleaned.lower()

    # 1. Check for Recurring Rules first
    recurring_res = _try_parse_recurring(lower_text, now_local)
    if recurring_res:
        rem_text = _extract_rem_text(cleaned, recurring_res.get("matched_spans"))
        return ParsedReminder(
            text=rem_text or cleaned,
            target_datetime=recurring_res["target_datetime"],
            is_recurring=True,
            recurrence_rule=recurring_res["rrule"],
            time_slot_used=recurring_res.get("time_slot"),
        )

    # 2. Relative offset (e.g. "через 15 минут", "через час", "через полчаса", "через полтора часа")
    rel_res = _try_parse_relative(lower_text, now_local)
    if rel_res:
        rem_text = _extract_rem_text(cleaned, rel_res["matched_spans"])
        return ParsedReminder(
            text=rem_text or cleaned,
            target_datetime=rel_res["target_datetime"],
        )

    # 3. Absolute or relative date + time (e.g. "завтра позвонить маме в 15:00", "в понедельник в 19:30")
    dt_res = _try_parse_datetime(lower_text, now_local)
    if dt_res:
        rem_text = _extract_rem_text(cleaned, dt_res["matched_spans"])
        return ParsedReminder(
            text=rem_text or cleaned,
            target_datetime=dt_res["target_datetime"],
            time_slot_used=dt_res.get("time_slot"),
        )

    # No date/time found -> ask clarification
    return ParsedReminder(
        text=cleaned or original_input,
        target_datetime=None,
        confidence=0.3,
        clarification_needed=True,
        clarification_question="Когда напомнить?",
    )


def _extract_rem_text(
    full_text: str,
    matched_spans: Optional[Union[Tuple[int, int], List[Tuple[int, int]]]]
) -> str:
    """
    Remove one or more matched date/time substrings from user query safely,
    preserving reminder words located between separate date and time phrases.
    """
    if not matched_spans:
        return full_text.strip()

    if isinstance(matched_spans, tuple):
        spans = [matched_spans]
    else:
        spans = [s for s in matched_spans if s is not None]

    if not spans:
        return full_text.strip()

    # Expand each span backward to consume an immediately preceding time/date preposition ("в ", "во ", "на ", "к ", "около ")
    expanded: List[Tuple[int, int]] = []
    for start, end in spans:
        prefix = full_text[:start]
        m_prep = re.search(r"\b(в|во|на|к|около)\s+$", prefix, flags=re.IGNORECASE)
        if m_prep:
            start = m_prep.start()
        expanded.append((start, end))

    # Merge overlapping spans and excise them from right to left
    expanded.sort(key=lambda x: x[0])
    merged: List[List[int]] = []
    for s, e in expanded:
        if merged and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])

    result = full_text
    for s, e in reversed(merged):
        result = result[:s] + " " + result[e:]

    result = re.sub(r"\s+", " ", result).strip(" ,.-—")
    return result or full_text.strip()


def _extract_time(text: str) -> Tuple[Optional[int], Optional[int], Optional[Tuple[int, int]]]:
    """Extract HH:MM or 'в HH' or standalone hour after relative date word."""
    # Pattern 1: 15:00, 15-00, 15.00
    m = re.search(r"\b(в\s+)?([0-1]?[0-9]|2[0-3])[:.-]([0-5][0-9])\b", text)
    if m:
        return int(m.group(2)), int(m.group(3)), (m.start(), m.end())

    # Pattern 2: в 15, в 8 (hour after 'в' or 'во', optionally followed by 'часов'/'утра'/'вечера')
    m2 = re.search(
        r"\b(в|во)\s+([0-1]?[0-9]|2[0-3])(?:\s*(?:час(?:а|ов)?|ч\.?))?\b",
        text,
    )
    if m2:
        return int(m2.group(2)), 0, (m2.start(), m2.end())

    # Pattern 3: standalone hour after relative date word (e.g. "завтра 18", "сегодня 9")
    m3 = re.search(r"\b(сегодня|завтра|послезавтра)\s+([0-1]?[0-9]|2[0-3])\b", text)
    if m3:
        return int(m3.group(2)), 0, (m3.start(2), m3.end(2))

    return None, None, None


def _try_parse_relative(text: str, now: datetime.datetime) -> Optional[dict]:
    """Parse relative expressions: через X минут/часов/дней/недель, через полчаса, через полтора часа, через час/минуту."""
    m_half = re.search(r"\bчерез\s+полчаса\b", text)
    if m_half:
        return {
            "target_datetime": now + datetime.timedelta(minutes=30),
            "matched_spans": [(m_half.start(), m_half.end())],
        }

    m_one_half = re.search(r"\bчерез\s+полтора\s+часа\b", text)
    if m_one_half:
        return {
            "target_datetime": now + datetime.timedelta(minutes=90),
            "matched_spans": [(m_one_half.start(), m_one_half.end())],
        }

    # Numeric: "через 15 минут", "через 2 часа"
    m = re.search(
        r"\bчерез\s+(\d+)\s*(мин|минут|минуты|минуту|час|часа|часов|дней|дня|день|недель|неделю|недели)\b",
        text,
    )
    if m:
        num = int(m.group(1))
        unit = m.group(2)
        target = now
        if unit.startswith("мин"):
            target += datetime.timedelta(minutes=num)
        elif unit.startswith("час"):
            target += datetime.timedelta(hours=num)
        elif unit.startswith("дн") or unit.startswith("ден"):
            target += datetime.timedelta(days=num)
        elif unit.startswith("недел"):
            target += datetime.timedelta(weeks=num)
        return {
            "target_datetime": target,
            "matched_spans": [(m.start(), m.end())],
        }

    # Implicit 1 unit: "через минуту", "через час", "через день", "через неделю"
    m_single = re.search(r"\bчерез\s+(минуту|час|день|сутки|неделю)\b", text)
    if m_single:
        unit = m_single.group(1)
        target = now
        if unit == "минуту":
            target += datetime.timedelta(minutes=1)
        elif unit == "час":
            target += datetime.timedelta(hours=1)
        elif unit in ("день", "сутки"):
            target += datetime.timedelta(days=1)
        elif unit == "неделю":
            target += datetime.timedelta(weeks=1)
        return {
            "target_datetime": target,
            "matched_spans": [(m_single.start(), m_single.end())],
        }

    return None


def _try_parse_recurring(text: str, now: datetime.datetime) -> Optional[dict]:
    """Parse recurring expressions: каждый день, по будням, каждую пятницу, каждые 2 часа, etc."""
    time_slot = None
    extra_spans: List[Tuple[int, int]] = []
    h, m, time_span = _extract_time(text)
    if time_span:
        extra_spans.append(time_span)

    if h is None:
        sh, sm, slot_label, slot_span = _match_time_slot(text)
        if sh is not None:
            h, m = sh, sm
            time_slot = slot_label
            if slot_span:
                extra_spans.append(slot_span)

    if h is None:
        if "каждый вечер" in text:
            h, m = 19, 0
        else:
            h, m = 9, 0

    # 1. "каждые X часа / 3 дня"
    m_int = re.search(r"\bкаждые\s+(\d+)\s*(час|часа|часов|дней|дня|день)\b", text)
    if m_int:
        val = max(1, int(m_int.group(1)))
        unit = m_int.group(2)
        if unit.startswith("час"):
            rrule = f"INTERVAL;HOURS={val}"
            target = now + datetime.timedelta(hours=val)
        else:
            rrule = f"INTERVAL;DAYS={val}"
            target = now.replace(hour=h, minute=m, second=0, microsecond=0)
            if target <= now:
                target += datetime.timedelta(days=val)
        return {
            "rrule": rrule,
            "target_datetime": target,
            "time_slot": time_slot,
            "matched_spans": [(m_int.start(), m_int.end()), *extra_spans],
        }

    # 2. "каждый будний день", "по будням", "каждый рабочий день"
    m_workdays = re.search(
        r"\b(каждый\s+будний\s+день|по\s+будням|каждый\s+рабочий\s+день|по\s+рабочим\s+дням)\b",
        text,
    )
    if m_workdays:
        rrule = "WEEKLY;BYDAY=MO,TU,WE,TH,FR"
        target = now.replace(hour=h, minute=m, second=0, microsecond=0)
        while target.weekday() >= 5 or target <= now:
            target += datetime.timedelta(days=1)
        return {
            "rrule": rrule,
            "target_datetime": target,
            "time_slot": time_slot,
            "matched_spans": [(m_workdays.start(), m_workdays.end()), *extra_spans],
        }

    # 2b. "по выходным", "каждые выходные"
    m_weekends = re.search(r"\b(по\s+выходным|каждые\s+выходные)\b", text)
    if m_weekends:
        rrule = "WEEKLY;BYDAY=SA,SU"
        target = now.replace(hour=h, minute=m, second=0, microsecond=0)
        while target.weekday() < 5 or target <= now:
            target += datetime.timedelta(days=1)
        return {
            "rrule": rrule,
            "target_datetime": target,
            "time_slot": time_slot,
            "matched_spans": [(m_weekends.start(), m_weekends.end()), *extra_spans],
        }

    # 3. "каждый день", "ежедневно", "каждое утро", "каждый вечер"
    m_daily = re.search(r"\b(каждый\s+день|ежедневно|каждое\s+утро|каждый\s+вечер)\b", text)
    if m_daily:
        target = now.replace(hour=h, minute=m, second=0, microsecond=0)
        if target <= now:
            target += datetime.timedelta(days=1)
        return {
            "rrule": "DAILY",
            "target_datetime": target,
            "time_slot": time_slot,
            "matched_spans": [(m_daily.start(), m_daily.end()), *extra_spans],
        }

    # 4. "каждую субботу", "каждый понедельник", "по понедельникам"
    found_days: List[int] = []
    day_spans: List[Tuple[int, int]] = []
    for m_wd in re.finditer(r"\b(каждую|каждый|каждое|по)\s+([а-яё]+)\b", text):
        day_word = m_wd.group(2)
        if day_word in WEEKDAYS_MAP:
            found_days.append(WEEKDAYS_MAP[day_word])
            day_spans.append((m_wd.start(), m_wd.end()))
    if found_days:
        day_codes = ",".join(RRULE_DAY_CODES[d] for d in sorted(set(found_days)))
        rrule = f"WEEKLY;BYDAY={day_codes}"
        target = now.replace(hour=h, minute=m, second=0, microsecond=0)
        while target.weekday() not in found_days or target <= now:
            target += datetime.timedelta(days=1)
        return {
            "rrule": rrule,
            "target_datetime": target,
            "time_slot": time_slot,
            "matched_spans": [*day_spans, *extra_spans],
        }

    # 5. "каждое 1 число месяца", "каждый месяц 15 числа"
    m_monthly = re.search(
        r"\bкаждое\s+(\d{1,2})\s+число(?:\s+месяца)?\b|\bкаждый\s+месяц\s+(\d{1,2})\s+числа\b",
        text,
    )
    if m_monthly:
        dom = int(m_monthly.group(1) or m_monthly.group(2))
        if 1 <= dom <= 31:
            rrule = f"MONTHLY;BYMONTHDAY={dom}"
            target = _safe_replace_day(now, dom, h, m)
            if target <= now:
                next_month_base = now.replace(day=1) + relativedelta(months=1)
                target = _safe_replace_day(next_month_base, dom, h, m)
            return {
                "rrule": rrule,
                "target_datetime": target,
                "time_slot": time_slot,
                "matched_spans": [(m_monthly.start(), m_monthly.end()), *extra_spans],
            }

    return None


def _try_parse_datetime(text: str, now: datetime.datetime) -> Optional[dict]:
    """Parse absolute/relative dates with or without specific time."""
    time_slot = None
    spans: List[Tuple[int, int]] = []

    h, m, time_span = _extract_time(text)
    if time_span:
        spans.append(time_span)

    if h is None:
        sh, sm, slot_label, slot_span = _match_time_slot(text)
        if sh is not None:
            h, m = sh, sm
            time_slot = slot_label
            if slot_span:
                spans.append(slot_span)

    target_date = None

    # "сегодня"
    m_today = re.search(r"\bсегодня\b", text)
    if m_today:
        target_date = now.date()
        spans.append((m_today.start(), m_today.end()))

    # "завтра"
    m_tmr = re.search(r"\bзавтра\b", text)
    if m_tmr and not target_date:
        target_date = now.date() + datetime.timedelta(days=1)
        spans.append((m_tmr.start(), m_tmr.end()))

    # "послезавтра"
    m_dat = re.search(r"\bпослезавтра\b", text)
    if m_dat and not target_date:
        target_date = now.date() + datetime.timedelta(days=2)
        spans.append((m_dat.start(), m_dat.end()))

    # Specific weekday: "в понедельник", "в пятницу", "в сб"
    if not target_date:
        m_wd = re.search(
            r"\b(в|во)\s+(понедельник|пн|вторник|вт|среду|ср|четверг|чт|пятницу|пт|субботу|сб|воскресенье|вс)\b"
            r"|\b(понедельник|вторник|среду|четверг|пятницу|субботу|воскресенье)\b",
            text,
        )
        if m_wd:
            day_word = m_wd.group(2) or m_wd.group(3)
            target_w = WEEKDAYS_MAP.get(day_word)
            if target_w is not None:
                days_ahead = target_w - now.weekday()
                if days_ahead <= 0:
                    days_ahead += 7
                target_date = now.date() + datetime.timedelta(days=days_ahead)
                spans.append((m_wd.start(), m_wd.end()))

    # Explicit day + month: "16 августа", "15 мая"
    if not target_date:
        for m_dm in re.finditer(r"\b(\d{1,2})\s+([а-яё]+)\b", text):
            day_num = int(m_dm.group(1))
            month_word = m_dm.group(2)
            month_num = MONTH_MAP.get(month_word)
            if month_num:
                year = now.year
                try:
                    candidate = datetime.date(year, month_num, day_num)
                    if candidate < now.date():
                        candidate = datetime.date(year + 1, month_num, day_num)
                    target_date = candidate
                    spans.append((m_dm.start(), m_dm.end()))
                    break
                except ValueError:
                    pass

    # Explicit DD.MM or DD.MM.YYYY date: "25.12 в 14:00"
    if not target_date:
        m_num_date = re.search(r"\b(\d{1,2})\.(\d{1,2})(?:\.(\d{4}))?\b", text)
        if m_num_date:
            # Avoid colliding with HH.MM time if m_num_date overlaps time_span
            if not time_span or (m_num_date.end() <= time_span[0] or m_num_date.start() >= time_span[1]):
                d_val = int(m_num_date.group(1))
                m_val = int(m_num_date.group(2))
                y_val = int(m_num_date.group(3)) if m_num_date.group(3) else now.year
                try:
                    candidate = datetime.date(y_val, m_val, d_val)
                    if not m_num_date.group(3) and candidate < now.date():
                        candidate = datetime.date(y_val + 1, m_val, d_val)
                    target_date = candidate
                    spans.append((m_num_date.start(), m_num_date.end()))
                except ValueError:
                    pass

    if not target_date and h is not None:
        target_date = now.date()
        candidate_dt = datetime.datetime.combine(target_date, datetime.time(h, m))
        if candidate_dt <= now:
            target_date += datetime.timedelta(days=1)

    if target_date and h is not None:
        final_dt = datetime.datetime.combine(target_date, datetime.time(h, m))
        return {
            "target_datetime": final_dt,
            "time_slot": time_slot,
            "matched_spans": spans,
        }
    elif target_date and h is None:
        default_dt = datetime.datetime.combine(target_date, datetime.time(9, 0))
        if target_date == now.date() and default_dt <= now:
            # "сегодня" without hour when 09:00 already passed -> default to +1 hour rounded or 19:00
            evening_dt = datetime.datetime.combine(target_date, datetime.time(19, 0))
            if evening_dt > now:
                return {
                    "target_datetime": evening_dt,
                    "time_slot": "вечер по умолчанию (19:00)",
                    "matched_spans": spans,
                }
            return {
                "target_datetime": now + datetime.timedelta(hours=1),
                "time_slot": "через 1 час",
                "matched_spans": spans,
            }
        return {
            "target_datetime": default_dt,
            "time_slot": "утро по умолчанию (09:00)",
            "matched_spans": spans,
        }

    return None
