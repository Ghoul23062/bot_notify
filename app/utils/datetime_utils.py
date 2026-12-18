"""Date and time utilities for timezone conversions, validation, formatting, and quiet hours."""

import html
import re
import datetime
import zoneinfo
from typing import Optional, List, Tuple
from dateutil import tz


MONTH_NAMES_RU = {
    1: "января", 2: "февраля", 3: "марта", 4: "апреля",
    5: "мая", 6: "июня", 7: "июля", 8: "августа",
    9: "сентября", 10: "октября", 11: "ноября", 12: "декабря"
}

WEEKDAY_NAMES_RU = {
    0: "понедельник", 1: "вторник", 2: "среда", 3: "четверг",
    4: "пятница", 5: "суббота", 6: "воскресенье"
}

# Popular country/region timezone presets shown as 1-click buttons in Settings
TIMEZONE_PRESETS: List[Tuple[str, str]] = [
    ("🇺🇦 Украинское (Киев)", "Europe/Kyiv"),
    ("🇵🇱 Польское (Варшава)", "Europe/Warsaw"),
    ("🇩🇪 Германия / Чехия", "Europe/Berlin"),
    ("🇬🇧 Британское (Лондон)", "Europe/London"),
    ("🇱🇹 Балтия (Вильнюс/Рига)", "Europe/Vilnius"),
    ("🇧🇾 Минск / 🇷🇺 Москва", "Europe/Moscow"),
    ("🇬🇪 Грузия (Тбилиси)", "Asia/Tbilisi"),
    ("🇰🇿 Казахстан (Алматы)", "Asia/Almaty"),
    ("🇺🇸 США Восток (Нью-Йорк)", "America/New_York"),
    ("🌐 UTC (Всемирное)", "UTC"),
]

TIMEZONE_LABELS = {tz_id: label for label, tz_id in TIMEZONE_PRESETS}
TIMEZONE_LABELS.update({
    "Europe/Kiev": "🇺🇦 Украинское (Киев)",
    "Europe/Uzhgorod": "🇺🇦 Украинское (Киев)",
    "Europe/Zaporozhye": "🇺🇦 Украинское (Киев)",
    "Europe/Prague": "🇨🇿 Чешское (Прага)",
    "Europe/Vienna": "🇦🇹 Австрия (Вена)",
    "Europe/Paris": "🇫🇷 Франция (Париж)",
    "Europe/Rome": "🇮🇹 Италия (Рим)",
    "Europe/Madrid": "🇪🇸 Испания (Мадрид)",
    "Europe/Lisbon": "🇵🇹 Португалия (Лиссабон)",
    "Europe/Riga": "🇱🇻 Латвия (Рига)",
    "Europe/Tallinn": "🇪🇪 Эстония (Таллин)",
    "Europe/Chisinau": "🇲🇩 Молдова (Кишинёв)",
    "Europe/Bucharest": "🇷🇴 Румыния (Бухарест)",
    "Europe/Minsk": "🇧🇾 Беларусь (Минск)",
    "Asia/Dubai": "🇦🇪 ОАЭ (Дубай)",
    "Asia/Yerevan": "🇦🇲 Армения (Ереван)",
    "Asia/Baku": "🇦🇿 Азербайджан (Баку)",
    "Asia/Tashkent": "🇺🇿 Узбекистан (Ташкент)",
    "Asia/Yekaterinburg": "🕐 Екатеринбург",
    "Asia/Novosibirsk": "🕐 Новосибирск",
    "Asia/Krasnoyarsk": "🕐 Красноярск",
    "Asia/Vladivostok": "🕐 Владивосток",
    "Europe/Kaliningrad": "🕐 Калининград",
    "America/Los_Angeles": "🇺🇸 США Запад (Лос-Анджелес)",
    "America/Chicago": "🇺🇸 США Центр (Чикаго)",
    "America/Toronto": "🇨🇦 Канада (Торонто)",
})

# Natural language aliases (countries, adjectives, cities) -> canonical IANA timezone
TIMEZONE_ALIASES = {
    # Ukraine
    "украина": "Europe/Kyiv",
    "украинское": "Europe/Kyiv",
    "украинское время": "Europe/Kyiv",
    "по украине": "Europe/Kyiv",
    "киев": "Europe/Kyiv",
    "киевское": "Europe/Kyiv",
    "київ": "Europe/Kyiv",
    "україна": "Europe/Kyiv",
    "львов": "Europe/Kyiv",
    "львів": "Europe/Kyiv",
    "одесса": "Europe/Kyiv",
    "одеса": "Europe/Kyiv",
    "харьков": "Europe/Kyiv",
    "харків": "Europe/Kyiv",
    "днепр": "Europe/Kyiv",
    "дніпро": "Europe/Kyiv",
    "europe/kiev": "Europe/Kyiv",
    # Poland
    "польша": "Europe/Warsaw",
    "польское": "Europe/Warsaw",
    "польское время": "Europe/Warsaw",
    "по польше": "Europe/Warsaw",
    "варшава": "Europe/Warsaw",
    "краков": "Europe/Warsaw",
    "вроцлав": "Europe/Warsaw",
    "гданьск": "Europe/Warsaw",
    "познань": "Europe/Warsaw",
    "poland": "Europe/Warsaw",
    "warsaw": "Europe/Warsaw",
    # Central & Western Europe
    "германия": "Europe/Berlin",
    "немецкое": "Europe/Berlin",
    "немецкое время": "Europe/Berlin",
    "берлин": "Europe/Berlin",
    "мюнхен": "Europe/Berlin",
    "франкфурт": "Europe/Berlin",
    "чехия": "Europe/Prague",
    "чешское": "Europe/Prague",
    "прага": "Europe/Prague",
    "австрия": "Europe/Vienna",
    "вена": "Europe/Vienna",
    "франция": "Europe/Paris",
    "париж": "Europe/Paris",
    "италия": "Europe/Rome",
    "рим": "Europe/Rome",
    "милан": "Europe/Rome",
    "испания": "Europe/Madrid",
    "мадрид": "Europe/Madrid",
    "барселона": "Europe/Madrid",
    "нидерланды": "Europe/Amsterdam",
    "амстердам": "Europe/Amsterdam",
    # UK & Portugal
    "великобритания": "Europe/London",
    "англия": "Europe/London",
    "британское": "Europe/London",
    "британское время": "Europe/London",
    "лондон": "Europe/London",
    "португалия": "Europe/Lisbon",
    "лиссабон": "Europe/Lisbon",
    # Baltics, Moldova, Romania, Bulgaria
    "литва": "Europe/Vilnius",
    "литовское": "Europe/Vilnius",
    "вильнюс": "Europe/Vilnius",
    "латвия": "Europe/Riga",
    "латвийское": "Europe/Riga",
    "рига": "Europe/Riga",
    "эстония": "Europe/Tallinn",
    "эстонское": "Europe/Tallinn",
    "таллин": "Europe/Tallinn",
    "молдова": "Europe/Chisinau",
    "кишинев": "Europe/Chisinau",
    "кишинёв": "Europe/Chisinau",
    "румыния": "Europe/Bucharest",
    "бухарест": "Europe/Bucharest",
    "болгария": "Europe/Sofia",
    "софия": "Europe/Sofia",
    # Belarus, Turkey, Russia
    "беларусь": "Europe/Minsk",
    "белорусское": "Europe/Minsk",
    "минск": "Europe/Minsk",
    "турция": "Europe/Istanbul",
    "стамбул": "Europe/Istanbul",
    "москва": "Europe/Moscow",
    "московское": "Europe/Moscow",
    "московское время": "Europe/Moscow",
    "мск": "Europe/Moscow",
    "питер": "Europe/Moscow",
    "санкт-петербург": "Europe/Moscow",
    "калининград": "Europe/Kaliningrad",
    "екатеринбург": "Asia/Yekaterinburg",
    "новосибирск": "Asia/Novosibirsk",
    "красноярск": "Asia/Krasnoyarsk",
    "владивосток": "Asia/Vladivostok",
    # Caucasus, UAE, Central Asia, Israel
    "грузия": "Asia/Tbilisi",
    "грузинское": "Asia/Tbilisi",
    "тбилиси": "Asia/Tbilisi",
    "армения": "Asia/Yerevan",
    "ереван": "Asia/Yerevan",
    "азербайджан": "Asia/Baku",
    "баку": "Asia/Baku",
    "дубай": "Asia/Dubai",
    "оаэ": "Asia/Dubai",
    "израиль": "Asia/Jerusalem",
    "тель-авив": "Asia/Jerusalem",
    "казахстан": "Asia/Almaty",
    "алматы": "Asia/Almaty",
    "астана": "Asia/Almaty",
    "узбекистан": "Asia/Tashkent",
    "ташкент": "Asia/Tashkent",
    # North America
    "сша": "America/New_York",
    "нью-йорк": "America/New_York",
    "майами": "America/New_York",
    "чикаго": "America/Chicago",
    "лос-анджелес": "America/Los_Angeles",
    "калифорния": "America/Los_Angeles",
    "канада": "America/Toronto",
    "торонто": "America/Toronto",
    "ванкувер": "America/Vancouver",
    "utc": "UTC",
    "gmt": "UTC",
}


def escape_html(text: Optional[str]) -> str:
    """Safely escape user-supplied text for Telegram HTML parse_mode."""
    return html.escape(text or "", quote=False)


def is_valid_timezone(tz_str: str) -> bool:
    """Strictly verify whether tz_str is a valid IANA timezone identifier."""
    if not tz_str or not isinstance(tz_str, str):
        return False
    cleaned = tz_str.strip()
    if not cleaned:
        return False
    try:
        zoneinfo.ZoneInfo(cleaned)
        return True
    except Exception:
        return False


def resolve_timezone_input(raw_input: str) -> Optional[str]:
    """
    Resolve user text input (country, adjective, city, UTC offset, or IANA name)
    to a validated IANA timezone string, or return None if unrecognized.
    """
    if not raw_input or not isinstance(raw_input, str):
        return None
    cleaned = raw_input.strip()
    if not cleaned:
        return None

    lower = re.sub(r"\s+", " ", cleaned.lower())
    if lower in TIMEZONE_ALIASES:
        candidate = TIMEZONE_ALIASES[lower]
        if is_valid_timezone(candidate):
            return candidate
        # Fallback for older tzdata where Europe/Kyiv is named Europe/Kiev
        if candidate == "Europe/Kyiv" and is_valid_timezone("Europe/Kiev"):
            return "Europe/Kiev"

    # Support "UTC+2", "GMT+3", "+2", "-5"
    m_offset = re.match(r"^(?:utc|gmt)?\s*([+-])\s*(\d{1,2})(?::00)?$", lower)
    if m_offset:
        sign, hours_str = m_offset.group(1), m_offset.group(2)
        hours = int(hours_str)
        if hours == 0:
            return "UTC"
        if 1 <= hours <= 14:
            # Note: POSIX Etc/GMT inverted sign convention: UTC+2 == Etc/GMT-2
            etc_sign = "-" if sign == "+" else "+"
            etc_name = f"Etc/GMT{etc_sign}{hours}"
            if is_valid_timezone(etc_name):
                return etc_name

    # Check direct IANA name (case-preserving first, then Title/Case normalization)
    if is_valid_timezone(cleaned):
        return cleaned

    normalized_iana = "/".join(
        "_".join(w.capitalize() for w in part.split("_"))
        for part in cleaned.replace(" ", "_").split("/")
    )
    if is_valid_timezone(normalized_iana):
        return normalized_iana

    return None


def get_tz(tz_str: str) -> datetime.tzinfo:
    """Get zoneinfo tzinfo object, safely falling back to UTC if invalid."""
    if not tz_str:
        return datetime.timezone.utc
    try:
        return zoneinfo.ZoneInfo(tz_str)
    except Exception:
        if tz_str == "Europe/Kyiv":
            try:
                return zoneinfo.ZoneInfo("Europe/Kiev")
            except Exception:
                pass
        try:
            return tz.gettz(tz_str) or datetime.timezone.utc
        except Exception:
            return datetime.timezone.utc


def format_utc_offset(tz_str: str, ref_utc: Optional[datetime.datetime] = None) -> str:
    """Return current UTC offset string like 'UTC+02:00' for the given timezone."""
    now_u = ref_utc or utc_now()
    local_dt = to_local(now_u, tz_str)
    offset = local_dt.utcoffset()
    if offset is None:
        return "UTC+00:00"
    total_minutes = int(offset.total_seconds() // 60)
    sign = "+" if total_minutes >= 0 else "-"
    total_minutes = abs(total_minutes)
    hh, mm = divmod(total_minutes, 60)
    return f"UTC{sign}{hh:02d}:{mm:02d}"


def format_timezone_display(tz_str: str) -> str:
    """Return human-friendly timezone label with live UTC offset."""
    label = TIMEZONE_LABELS.get(tz_str, tz_str)
    offset_str = format_utc_offset(tz_str)
    if tz_str == "UTC":
        return "🌐 UTC (Всемирное время)"
    return f"{label} ({offset_str})"


def utc_now() -> datetime.datetime:
    """Get current UTC datetime (naive in UTC representation for DB simplicity)."""
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


def to_utc(dt: datetime.datetime, tz_str: str) -> datetime.datetime:
    """
    Convert a timezone-naive or tz-aware local datetime into a naive UTC datetime.
    If dt is naive, assumes it is in timezone `tz_str`.
    """
    user_tz = get_tz(tz_str)
    if dt.tzinfo is None:
        localized = dt.replace(tzinfo=user_tz)
    else:
        localized = dt.astimezone(user_tz)
    utc_dt = localized.astimezone(datetime.timezone.utc)
    return utc_dt.replace(tzinfo=None)


def to_local(utc_dt: datetime.datetime, tz_str: str) -> datetime.datetime:
    """Convert a naive UTC datetime into a localized datetime for timezone `tz_str`."""
    if utc_dt.tzinfo is None:
        utc_aware = utc_dt.replace(tzinfo=datetime.timezone.utc)
    else:
        utc_aware = utc_dt.astimezone(datetime.timezone.utc)
    user_tz = get_tz(tz_str)
    return utc_aware.astimezone(user_tz)


def format_clock_time(dt_local: datetime.datetime, time_format: str = "24h") -> str:
    """Format hours and minutes according to user preference ('24h' or '12h')."""
    if time_format == "12h":
        return dt_local.strftime("%I:%M %p")
    return dt_local.strftime("%H:%M")


def format_russian_datetime(
    dt_local: datetime.datetime,
    now_local: Optional[datetime.datetime] = None,
    time_format: str = "24h",
) -> str:
    """
    Format local datetime into a user-friendly Russian string.
    Examples:
      - "сегодня в 15:00"
      - "завтра, 16 августа, в 10:00"
      - "понедельник, 18 августа, в 09:30"
    """
    if now_local is None:
        if dt_local.tzinfo is not None:
            now_local = datetime.datetime.now(dt_local.tzinfo)
        else:
            now_local = datetime.datetime.now()

    date_diff = (dt_local.date() - now_local.date()).days
    time_str = format_clock_time(dt_local, time_format)
    day_month = f"{dt_local.day} {MONTH_NAMES_RU.get(dt_local.month, '')}"

    if date_diff == 0:
        return f"сегодня в {time_str}"
    elif date_diff == 1:
        return f"завтра, {day_month}, в {time_str}"
    elif date_diff == 2:
        return f"послезавтра, {day_month}, в {time_str}"
    elif 0 < date_diff < 7:
        weekday = WEEKDAY_NAMES_RU.get(dt_local.weekday(), "")
        return f"{weekday}, {day_month}, в {time_str}"
    else:
        return f"{day_month} {dt_local.year} г. в {time_str}"


def is_in_quiet_hours(
    dt_local: datetime.datetime,
    quiet_start: Optional[str],
    quiet_end: Optional[str]
) -> bool:
    """
    Check if a given local datetime falls inside quiet hours.
    quiet_start and quiet_end are formatted as "HH:MM" (e.g., "23:00" and "07:00").
    """
    if not quiet_start or not quiet_end:
        return False
    try:
        sh, sm = map(int, quiet_start.split(":"))
        eh, em = map(int, quiet_end.split(":"))
    except ValueError:
        return False

    current_minutes = dt_local.hour * 60 + dt_local.minute
    start_minutes = sh * 60 + sm
    end_minutes = eh * 60 + em

    if start_minutes < end_minutes:
        return start_minutes <= current_minutes < end_minutes
    else:  # Overnight range, e.g. 23:00 to 07:00
        return current_minutes >= start_minutes or current_minutes < end_minutes


def adjust_for_quiet_hours(
    dt_local: datetime.datetime,
    quiet_end: str
) -> datetime.datetime:
    """
    If a notification falls in quiet hours, shift it to quiet_end time on the same or next day.
    """
    try:
        eh, em = map(int, quiet_end.split(":"))
    except ValueError:
        return dt_local

    adjusted = dt_local.replace(hour=eh, minute=em, second=0, microsecond=0)
    if adjusted <= dt_local:
        adjusted += datetime.timedelta(days=1)
    return adjusted
