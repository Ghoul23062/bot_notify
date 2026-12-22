"""Deterministic Ukrainian & Russian natural language parser for dates, times, intervals, and recurrences."""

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
    # Ukrainian
    "вранці": (9, 0, "ранок (09:00)"),
    "уранці": (9, 0, "ранок (09:00)"),
    "зранку": (9, 0, "ранок (09:00)"),
    "вдень": (14, 0, "день (14:00)"),
    "удень": (14, 0, "день (14:00)"),
    "опівдні": (12, 0, "опівдні (12:00)"),
    "ввечері": (19, 0, "вечір (19:00)"),
    "увечері": (19, 0, "вечір (19:00)"),
    "вечором": (19, 0, "вечір (19:00)"),
    "вночі": (22, 0, "ніч (22:00)"),
    "уночі": (22, 0, "ніч (22:00)"),
    # Russian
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
    r"\b(вранці|уранці|зранку|вдень|удень|опівдні|ввечері|увечері|вечором|вночі|уночі"
    r"|утром|утро|днем|днём|вечером|вечер|ночью|ночь)\b",
    flags=re.IGNORECASE,
)

WEEKDAYS_MAP = {
    # Monday
    "понеділок": 0, "понеділка": 0, "понеділкам": 0, "понеділках": 0,
    "понедельник": 0, "понедельникам": 0, "пн": 0,
    # Tuesday
    "вівторок": 1, "вівторка": 1, "вівторкам": 1, "вівторках": 1,
    "вторник": 1, "вторникам": 1, "вт": 1,
    # Wednesday
    "середу": 2, "середа": 2, "середи": 2, "середам": 2, "середах": 2,
    "среду": 2, "среда": 2, "средам": 2, "ср": 2,
    # Thursday
    "четвер": 3, "четверга": 3, "четвергам": 3, "четвергах": 3,
    "четверг": 3, "чт": 3,
    # Friday (apostrophes normalized to ')
    "п'ятницю": 4, "п'ятниця": 4, "п'ятниці": 4, "п'ятницях": 4, "п'ятницям": 4,
    "пятницю": 4, "пятниця": 4, "пятниці": 4,
    "пятницу": 4, "пятница": 4, "пятницам": 4, "пт": 4,
    # Saturday
    "суботу": 5, "субота": 5, "суботи": 5, "суботах": 5, "суботам": 5,
    "субботу": 5, "суббота": 5, "субботам": 5, "сб": 5,
    # Sunday
    "неділю": 6, "неділя": 6, "неділі": 6, "неділях": 6, "неділям": 6, "нд": 6,
    "воскресенье": 6, "воскресеньям": 6, "вс": 6,
}

SINGLE_WORD_WEEKLY_UK = {
    "щопонеділка": 0,
    "щовівторка": 1,
    "щосереди": 2,
    "щочетверга": 3,
    "щоп'ятниці": 4,
    "щопятниці": 4,
    "щосуботи": 5,
    "щонеділі": 6,
}

RRULE_DAY_CODES = {0: "MO", 1: "TU", 2: "WE", 3: "TH", 4: "FR", 5: "SA", 6: "SU"}

MONTH_MAP = {
    # Ukrainian
    "січня": 1, "січень": 1, "січні": 1,
    "лютого": 2, "лютий": 2, "лютому": 2,
    "березня": 3, "березень": 3, "березні": 3,
    "квітня": 4, "квітень": 4, "квітні": 4,
    "травня": 5, "травень": 5, "травні": 5,
    "червня": 6, "червень": 6, "червні": 6,
    "липня": 7, "липень": 7, "липні": 7,
    "серпня": 8, "серпень": 8, "серпні": 8,
    "вересня": 9, "вересень": 9, "вересні": 9,
    "жовтня": 10, "жовтень": 10, "жовтні": 10,
    "листопада": 11, "листопад": 11, "листопаді": 11,
    "грудня": 12, "грудень": 12, "грудні": 12,
    # Russian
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
    "декабря": 12, "декабрь": 12,
}

NON_TIME_FOLLOW_WORDS = (
    r"грн|грив|₴|\$|€|злотих|зл|руб|%|хв|хвилин|мин|минут|днів|дні|день|дней|дня|"
    r"числ|місяц|месяц|рок|год\s+тому|поверх|этаж|під'їзд|подъезд|км|м\b|кг|г\b|шт"
)


def _normalize_apostrophes(s: str) -> str:
    """Normalize Ukrainian typographic apostrophes to standard ASCII apostrophe without changing length."""
    return s.replace("’", "'").replace("ʼ", "'").replace("`", "'")


def clean_reminder_text(text: str) -> str:
    """Strip prefix phrases in Ukrainian and Russian like 'нагадай мені', 'напомни', 'не забудь'."""
    norm = _normalize_apostrophes(text.strip())
    norm = re.sub(
        r"^(?:будь\s+ласка\s+|пожалуйста\s+)?"
        r"(?:нагадай(?:те)?|нагадати|нагадування|постав\s+нагадування|"
        r"напомни(?:ть)?|не\s+забудь(?:те)?|поставь\s+напоминание|напоминалка)"
        r"\s+(?:мені\s+|мне\s+)?",
        "",
        norm,
        flags=re.IGNORECASE,
    )
    norm = re.sub(
        r"\s+(?:нагадай(?:те)?|нагадати|напомни(?:ть)?|не\s+забудь(?:те)?)$",
        "",
        norm,
        flags=re.IGNORECASE,
    )
    return norm.strip()


def _safe_replace_day(base_dt: datetime.datetime, dom: int, hour: int, minute: int) -> datetime.datetime:
    """Replace day of month safely clamping to month's max day."""
    max_day = calendar.monthrange(base_dt.year, base_dt.month)[1]
    clamped_day = min(max(1, dom), max_day)
    return base_dt.replace(day=clamped_day, hour=hour, minute=minute, second=0, microsecond=0)


def _apply_daypart_modifier(hour: int, modifier: Optional[str]) -> int:
    """Adjust 12-hour spoken expressions like '7 вечора' -> 19, '2 дня' -> 14, '10 ранку' -> 10."""
    if not modifier:
        return hour
    mod = modifier.lower()
    if mod in ("вечора", "вечера", "дня"):
        if 1 <= hour <= 11:
            return hour + 12
    elif mod in ("ранку", "утра"):
        if hour == 12:
            return 0
    elif mod in ("ночі", "ночи"):
        if hour == 12:
            return 0
        if 8 <= hour <= 11:
            return hour + 12
    return hour


def _match_time_slot(text: str) -> Tuple[Optional[int], Optional[int], Optional[str], Optional[Tuple[int, int]]]:
    """Match vague time words strictly on word boundaries."""
    m = TIME_SLOT_RE.search(text)
    if not m:
        return None, None, None, None
    key = m.group(1).lower()
    sh, sm, label = DEFAULT_TIME_SLOTS[key]
    return sh, sm, label, (m.start(), m.end())


def _parse_segment(lower_text: str, now_local: datetime.datetime) -> Tuple[Optional[str], Optional[dict]]:
    """Try recurring, relative, and datetime parsers on a lowercase segment."""
    rec = _try_parse_recurring(lower_text, now_local)
    if rec:
        return "recurring", rec
    rel = _try_parse_relative(lower_text, now_local)
    if rel:
        return "relative", rel
    dt = _try_parse_datetime(lower_text, now_local)
    if dt:
        return "datetime", dt
    return None, None


def parse_deterministic(text: str, now_local: datetime.datetime, lang: str = "uk") -> ParsedReminder:
    """
    Main deterministic parsing function supporting both Ukrainian and Russian queries.
    Handles compound sentences with 'що ...' / 'что ...' so dates inside the reminder body aren't confused with trigger date.
    """
    original_input = text.strip()
    cleaned = clean_reminder_text(original_input)
    lower_text = cleaned.lower()

    # Check if there is a subordinate clause separator ('що' / 'что') with a trigger header before it
    kind = None
    res = None
    m_clause = re.search(r"\b(що|что)\b", lower_text)
    if m_clause and m_clause.start() > 0:
        header_lower = lower_text[:m_clause.start()]
        kind, res = _parse_segment(header_lower, now_local)

    # Otherwise parse the full string
    if not res:
        kind, res = _parse_segment(lower_text, now_local)

    if res:
        spans = res.get("matched_spans")
        rem_text = _extract_rem_text(cleaned, spans)
        # Strip leading subordinate conjunction 'що ' / 'что ' if trigger words before it were excised
        rem_text = re.sub(r"^(?:про\s+те\s+)?(?:що|что)\s+", "", rem_text, flags=re.IGNORECASE).strip()
        final_text = rem_text or cleaned or original_input

        if kind == "recurring":
            return ParsedReminder(
                text=final_text,
                target_datetime=res["target_datetime"],
                is_recurring=True,
                recurrence_rule=res["rrule"],
                time_slot_used=res.get("time_slot"),
            )
        return ParsedReminder(
            text=final_text,
            target_datetime=res["target_datetime"],
            time_slot_used=res.get("time_slot"),
        )

    question = "Коли нагадати?" if lang != "ru" else "Когда напомнить?"
    stripped_body = re.sub(r"^(?:що|что)\s+", "", cleaned, flags=re.IGNORECASE).strip()
    return ParsedReminder(
        text=stripped_body or original_input,
        target_datetime=None,
        confidence=0.3,
        clarification_needed=True,
        clarification_question=question,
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

    expanded: List[Tuple[int, int]] = []
    for start, end in spans:
        prefix = full_text[:start]
        m_prep = re.search(r"\b(в|во|у|о|об|на|к|до|около|близько)\s+$", prefix, flags=re.IGNORECASE)
        if m_prep:
            start = m_prep.start()
        expanded.append((start, end))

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
    """Extract HH:MM or 'о/об/в/на HH (ранку/вечора)' or standalone hour after relative date word."""
    # Pattern 1a: Explicit colon HH:MM (always time, e.g. "20:00", "о 09:30", "в 15:00")
    m_colon = re.search(
        r"(?:\b(в|во|у|о|об|на)\s+)?\b([0-1]?[0-9]|2[0-3]):([0-5][0-9])"
        r"(?:\s*(ранку|утра|дня|вечора|вечера|ночі|ночи))?\b",
        text,
    )
    if m_colon:
        h = _apply_daypart_modifier(int(m_colon.group(2)), m_colon.group(4))
        return h, int(m_colon.group(3)), (m_colon.start(), m_colon.end())

    # Pattern 1b: Preposition + HH.MM or HH-MM (e.g. "о 15.30", "в 15-00" — requires preposition so "25.12" stays a date!)
    m_dot_time = re.search(
        r"\b(в|во|у|о|об|на)\s+([0-1]?[0-9]|2[0-3])[.-]([0-5][0-9])"
        r"(?:\s*(ранку|утра|дня|вечора|вечера|ночі|ночи))?\b",
        text,
    )
    if m_dot_time:
        h = _apply_daypart_modifier(int(m_dot_time.group(2)), m_dot_time.group(4))
        return h, int(m_dot_time.group(3)), (m_dot_time.start(), m_dot_time.end())

    # Pattern 2a: 'о / об / в / во' + hour (not followed by month name or non-time unit)
    for m2 in re.finditer(
        r"\b(в|во|о|об)\s+([0-1]?[0-9]|2[0-3])"
        r"(?:\s*(?:годин[иу]?|год\.?|час(?:а|ов)?|ч\.?))?"
        r"(?:\s*(ранку|утра|дня|вечора|вечера|ночі|ночи))?\b",
        text,
    ):
        after = text[m2.end():].lstrip()
        first_after = re.match(r"^([а-яіїєґёa-z$€₴%]+)", after)
        if first_after:
            w = first_after.group(1)
            if w in MONTH_MAP or re.match(f"^({NON_TIME_FOLLOW_WORDS})", after):
                continue
        h = _apply_daypart_modifier(int(m2.group(2)), m2.group(3))
        return h, 0, (m2.start(), m2.end())

    # Pattern 2b: 'на / у' + hour WITH explicit time word ('на 10 ранку', 'на 10 годину', 'у 8 вечора')
    m2b = re.search(
        r"\b(на|у)\s+([0-1]?[0-9]|2[0-3])\s*"
        r"(?:(годин[иу]?|год\.?|час(?:а|ов)?)\s*)?(ранку|утра|дня|вечора|вечера|ночі|ночи|годин[иу]|годину)\b",
        text,
    )
    if m2b:
        daypart = m2b.group(4) if m2b.group(4) in ("ранку", "утра", "дня", "вечора", "вечера", "ночі", "ночи") else None
        h = _apply_daypart_modifier(int(m2b.group(2)), daypart)
        return h, 0, (m2b.start(), m2b.end())

    # Pattern 3: standalone hour after relative date word (e.g. "завтра 18", "сьогодні 9")
    m3 = re.search(
        r"\b(сьогодні|сегодня|завтра|післязавтра|послезавтра)\s+([0-1]?[0-9]|2[0-3])"
        r"(?:\s*(ранку|утра|дня|вечора|вечера|ночі|ночи))?\b",
        text,
    )
    if m3:
        h = _apply_daypart_modifier(int(m3.group(2)), m3.group(3))
        return h, 0, (m3.start(2), m3.end())

    return None, None, None


def _try_parse_relative(text: str, now: datetime.datetime) -> Optional[dict]:
    """Parse relative expressions in Ukrainian & Russian: через/за X хвилин/годин/днів/тижнів, півгодини, півтори години."""
    m_half = re.search(r"\b(?:через|за)\s+(?:пів\s*години|полчаса)\b", text)
    if m_half:
        return {
            "target_datetime": now + datetime.timedelta(minutes=30),
            "matched_spans": [(m_half.start(), m_half.end())],
        }

    m_one_half = re.search(r"\b(?:через|за)\s+(?:півтори\s+години|полтора\s+часа)\b", text)
    if m_one_half:
        return {
            "target_datetime": now + datetime.timedelta(minutes=90),
            "matched_spans": [(m_one_half.start(), m_one_half.end())],
        }

    m = re.search(
        r"\b(?:через|за)\s+(\d+)\s*"
        r"(хвилин[уи]?|хв\.?|мин|минут[ыу]?|"
        r"годин[уи]?|год\.?|час|часа|часов|"
        r"днів|дні|день|дней|дня|діб|добу|"
        r"тижнів|тижні|тиждень|недель|неделю|недели)\b",
        text,
    )
    if m:
        num = int(m.group(1))
        unit = m.group(2)
        target = now
        if unit.startswith(("хв", "мин")):
            target += datetime.timedelta(minutes=num)
        elif unit.startswith(("год", "час")):
            target += datetime.timedelta(hours=num)
        elif unit.startswith(("дн", "ден", "діб", "доб")):
            target += datetime.timedelta(days=num)
        elif unit.startswith(("тиж", "недел")):
            target += datetime.timedelta(weeks=num)
        return {
            "target_datetime": target,
            "matched_spans": [(m.start(), m.end())],
        }

    m_single = re.search(
        r"\b(?:через|за)\s+(хвилину|минуту|годину|час|день|добу|сутки|тиждень|неделю)\b",
        text,
    )
    if m_single:
        unit = m_single.group(1)
        target = now
        if unit in ("хвилину", "минуту"):
            target += datetime.timedelta(minutes=1)
        elif unit in ("годину", "час"):
            target += datetime.timedelta(hours=1)
        elif unit in ("день", "добу", "сутки"):
            target += datetime.timedelta(days=1)
        elif unit in ("тиждень", "неделю"):
            target += datetime.timedelta(weeks=1)
        return {
            "target_datetime": target,
            "matched_spans": [(m_single.start(), m_single.end())],
        }

    return None


def _try_parse_recurring(text: str, now: datetime.datetime) -> Optional[dict]:
    """Parse recurring expressions in Ukrainian & Russian."""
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
        if any(w in text for w in ("щовечора", "кожного вечора", "каждый вечер")):
            h, m = 19, 0
        else:
            h, m = 9, 0

    # 1. "кожні X годин / днів" / "каждые X часа / дня"
    m_int = re.search(
        r"\b(?:кожні|каждые)\s+(\d+)\s*(годин[иу]?|год\.?|час|часа|часов|днів|дні|день|дней|дня)\b",
        text,
    )
    if m_int:
        val = max(1, int(m_int.group(1)))
        unit = m_int.group(2)
        if unit.startswith(("год", "час")):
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

    # 2. Workdays: "по буднях", "у будні", "кожен будній день", "по будням", "каждый будний день"
    m_workdays = re.search(
        r"\b(по\s+буднях|у\s+будні|в\s+будні|кожен\s+будній\s+день|по\s+робочих\s+днях|"
        r"каждый\s+будний\s+день|по\s+будням|каждый\s+рабочий\s+день|по\s+рабочим\s+дням)\b",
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

    # 2b. Weekends: "на вихідних", "по вихідних", "щовихідних", "по выходным"
    m_weekends = re.search(
        r"\b(на\s+вихідних|по\s+вихідних|щовихідних|кожні\s+вихідні|по\s+выходным|каждые\s+выходные)\b",
        text,
    )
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

    # 3. Daily: "щодня", "кожен день", "кожного дня", "щоранку", "щовечора", "каждый день", "ежедневно"
    m_daily = re.search(
        r"\b(щодня|щоденно|кожен\s+день|кожного\s+дня|щоранку|кожного\s+ранку|щовечора|кожного\s+вечора|"
        r"каждый\s+день|ежедневно|каждое\s+утро|каждый\s+вечер)\b",
        text,
    )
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

    # 4. Weekly specific weekdays: "щоп'ятниці", "щосуботи", "кожну п'ятницю", "каждую субботу", "по понеділках"
    found_days: List[int] = []
    day_spans: List[Tuple[int, int]] = []

    for m_sw in re.finditer(
        r"\b(щопонеділка|щовівторка|щосереди|щочетверга|щоп'ятниці|щопятниці|щосуботи|щонеділі)\b",
        text,
    ):
        w_key = m_sw.group(1)
        if w_key in SINGLE_WORD_WEEKLY_UK:
            found_days.append(SINGLE_WORD_WEEKLY_UK[w_key])
            day_spans.append((m_sw.start(), m_sw.end()))

    for m_wd in re.finditer(
        r"\b(кожну|кожен|кожної|кожного|каждую|каждый|каждое|по|що)\s+([а-яіїєґё']+)\b",
        text,
    ):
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

    # 5. Monthly: "кожне 1 число", "щомісяця 15 числа", "каждое 1 число месяца"
    m_monthly = re.search(
        r"\b(?:кожне|кожного|каждое)\s+(\d{1,2})(?:-?(?:го|е|є))?\s+числ[оа](?:\s+(?:місяця|месяца))?\b"
        r"|\b(?:щомісяця|кожен\s+місяць|каждый\s+месяц)\s+(\d{1,2})(?:-?(?:го|е|є))?\s+числ[оа]\b",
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
    """Parse absolute/relative dates with or without specific time in Ukrainian & Russian."""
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

    # "сьогодні" / "сегодня"
    m_today = re.search(r"\b(сьогодні|сегодня)\b", text)
    if m_today:
        target_date = now.date()
        spans.append((m_today.start(), m_today.end()))

    # "завтра"
    m_tmr = re.search(r"\bзавтра\b", text)
    if m_tmr and not target_date:
        target_date = now.date() + datetime.timedelta(days=1)
        spans.append((m_tmr.start(), m_tmr.end()))

    # "післязавтра" / "послезавтра"
    m_dat = re.search(r"\b(післязавтра|послезавтра)\b", text)
    if m_dat and not target_date:
        target_date = now.date() + datetime.timedelta(days=2)
        spans.append((m_dat.start(), m_dat.end()))

    # Specific weekday: "у понеділок", "в п'ятницю", "в понедельник", "в сб"
    if not target_date:
        m_wd = re.search(
            r"\b(в|во|у|на)\s+(понеділок|понедельник|пн|вівторок|вторник|вт|середу|среду|ср|"
            r"четвер|четверг|чт|п'ятницю|пятницю|пятницу|пт|суботу|субботу|сб|неділю|воскресенье|нд|вс)\b"
            r"|\b(понеділок|понедельник|вівторок|вторник|середу|среду|четвер|четверг|"
            r"п'ятницю|пятницю|пятницу|суботу|субботу|неділю|воскресенье)\b",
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

    # Explicit day + month: "24 грудня", "15 січня", "16 августа"
    if not target_date:
        for m_dm in re.finditer(r"\b(\d{1,2})(?:-?(?:го|е|є))?\s+([а-яіїєґё]+)\b", text):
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

    # Explicit DD.MM or DD.MM.YYYY date: "25.12 о 14:00"
    if not target_date:
        m_num_date = re.search(r"\b(\d{1,2})\.(\d{1,2})(?:\.(\d{4}))?\b", text)
        if m_num_date:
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

    # One-time day of month without month name: "25 числа о 10:00"
    if not target_date:
        m_dom = re.search(r"\b(\d{1,2})(?:-?(?:го|е|є))?\s+числа\b", text)
        if m_dom:
            dom = int(m_dom.group(1))
            if 1 <= dom <= 31:
                cand_dt = _safe_replace_day(now, dom, h if h is not None else 9, m if m is not None else 0)
                if cand_dt.date() < now.date() or (cand_dt.date() == now.date() and cand_dt <= now):
                    next_m = now.replace(day=1) + relativedelta(months=1)
                    cand_dt = _safe_replace_day(next_m, dom, h if h is not None else 9, m if m is not None else 0)
                target_date = cand_dt.date()
                spans.append((m_dom.start(), m_dom.end()))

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
            evening_dt = datetime.datetime.combine(target_date, datetime.time(19, 0))
            if evening_dt > now:
                return {
                    "target_datetime": evening_dt,
                    "time_slot": "19:00",
                    "matched_spans": spans,
                }
            return {
                "target_datetime": now + datetime.timedelta(hours=1),
                "time_slot": "+1 год",
                "matched_spans": spans,
            }
        return {
            "target_datetime": default_dt,
            "time_slot": "09:00",
            "matched_spans": spans,
        }

    return None
