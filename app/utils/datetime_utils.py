"""Date and time utilities for timezone conversions, validation, bilingual formatting, and quiet hours."""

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

MONTH_NAMES_UK = {
    1: "січня", 2: "лютого", 3: "березня", 4: "квітня",
    5: "травня", 6: "червня", 7: "липня", 8: "серпня",
    9: "вересня", 10: "жовтня", 11: "листопада", 12: "грудня"
}

WEEKDAY_NAMES_RU = {
    0: "понедельник", 1: "вторник", 2: "среда", 3: "четверг",
    4: "пятница", 5: "суббота", 6: "воскресенье"
}

WEEKDAY_NAMES_UK = {
    0: "понеділок", 1: "вівторок", 2: "середа", 3: "четвер",
    4: "п'ятниця", 5: "субота", 6: "неділя"
}

# Popular country/region timezone presets shown as 1-click buttons in Settings
TIMEZONE_PRESETS_UK: List[Tuple[str, str]] = [
    ("🇺🇦 Україна (Київ)", "Europe/Kyiv"),
    ("🇵🇱 Польща (Варшава)", "Europe/Warsaw"),
    ("🇩🇪 Німеччина / Чехія", "Europe/Berlin"),
    ("🇬🇧 Британія (Лондон)", "Europe/London"),
    ("🇱🇹 Балтія (Вільнюс/Рига)", "Europe/Vilnius"),
    ("🇹🇷 Стамбул / Мінськ (UTC+3)", "Europe/Istanbul"),
    ("🇬🇪 Грузія (Тбілісі)", "Asia/Tbilisi"),
    ("🇰🇿 Казахстан (Алмати)", "Asia/Almaty"),
    ("🇺🇸 США Схід (Нью-Йорк)", "America/New_York"),
    ("🌐 UTC (Всесвітній)", "UTC"),
]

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

TIMEZONE_LABELS_UK = {tz_id: label for label, tz_id in TIMEZONE_PRESETS_UK}
TIMEZONE_LABELS_UK.update({
    "Europe/Kiev": "🇺🇦 Україна (Київ)",
    "Europe/Uzhgorod": "🇺🇦 Україна (Київ)",
    "Europe/Zaporozhye": "🇺🇦 Україна (Київ)",
    "Europe/Prague": "🇨🇿 Чехія (Прага)",
    "Europe/Vienna": "🇦🇹 Австрія (Відень)",
    "Europe/Paris": "🇫🇷 Франція (Париж)",
    "Europe/Rome": "🇮🇹 Італія (Рим)",
    "Europe/Madrid": "🇪🇸 Іспанія (Мадрид)",
    "Europe/Lisbon": "🇵🇹 Португалія (Лісабон)",
    "Europe/Riga": "🇱🇻 Латвія (Рига)",
    "Europe/Tallinn": "🇪🇪 Естонія (Таллінн)",
    "Europe/Chisinau": "🇲🇩 Молдова (Кишинів)",
    "Europe/Bucharest": "🇷🇴 Румунія (Бухарест)",
    "Europe/Minsk": "🇧🇾 Білорусь (Мінськ)",
    "Europe/Moscow": "🕐 UTC+3 (Москва/Мінськ)",
    "Asia/Dubai": "🇦🇪 ОАЕ (Дубай)",
    "Asia/Yerevan": "🇦🇲 Вірменія (Єреван)",
    "Asia/Baku": "🇦🇿 Азербайджан (Баку)",
    "Asia/Tashkent": "🇺🇿 Узбекистан (Ташкент)",
    "America/Los_Angeles": "🇺🇸 США Захід (Лос-Анджелес)",
    "America/Chicago": "🇺🇸 США Центр (Чикаго)",
    "America/Toronto": "🇨🇦 Канада (Торонто)",
})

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
    "Europe/Istanbul": "🇹🇷 Турция (Стамбул)",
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

# Natural language aliases (Ukrainian, Russian, English countries, adjectives, cities) -> IANA timezone
TIMEZONE_ALIASES = {
    # Ukraine (all major cities + UA/RU adjectives)
    "украина": "Europe/Kyiv",
    "україна": "Europe/Kyiv",
    "украинское": "Europe/Kyiv",
    "украинское время": "Europe/Kyiv",
    "український": "Europe/Kyiv",
    "українське": "Europe/Kyiv",
    "український час": "Europe/Kyiv",
    "по украине": "Europe/Kyiv",
    "за києвом": "Europe/Kyiv",
    "киев": "Europe/Kyiv",
    "киевское": "Europe/Kyiv",
    "київ": "Europe/Kyiv",
    "київський": "Europe/Kyiv",
    "київський час": "Europe/Kyiv",
    "львов": "Europe/Kyiv",
    "львів": "Europe/Kyiv",
    "тернопіль": "Europe/Kyiv",
    "тернополь": "Europe/Kyiv",
    "івано-франківськ": "Europe/Kyiv",
    "ивано-франковск": "Europe/Kyiv",
    "вінниця": "Europe/Kyiv",
    "винница": "Europe/Kyiv",
    "рівне": "Europe/Kyiv",
    "ровно": "Europe/Kyiv",
    "луцьк": "Europe/Kyiv",
    "луцк": "Europe/Kyiv",
    "чернівці": "Europe/Kyiv",
    "черновцы": "Europe/Kyiv",
    "ужгород": "Europe/Kyiv",
    "хмельницький": "Europe/Kyiv",
    "хмельницкий": "Europe/Kyiv",
    "житомир": "Europe/Kyiv",
    "полтава": "Europe/Kyiv",
    "черкаси": "Europe/Kyiv",
    "черкассы": "Europe/Kyiv",
    "чернігів": "Europe/Kyiv",
    "чернигов": "Europe/Kyiv",
    "суми": "Europe/Kyiv",
    "сумы": "Europe/Kyiv",
    "кропивницький": "Europe/Kyiv",
    "миколаїв": "Europe/Kyiv",
    "николаев": "Europe/Kyiv",
    "херсон": "Europe/Kyiv",
    "запоріжжя": "Europe/Kyiv",
    "запорожье": "Europe/Kyiv",
    "одесса": "Europe/Kyiv",
    "одеса": "Europe/Kyiv",
    "харьков": "Europe/Kyiv",
    "харків": "Europe/Kyiv",
    "днепр": "Europe/Kyiv",
    "дніпро": "Europe/Kyiv",
    "europe/kiev": "Europe/Kyiv",
    # Poland
    "польша": "Europe/Warsaw",
    "польща": "Europe/Warsaw",
    "польское": "Europe/Warsaw",
    "польское время": "Europe/Warsaw",
    "польський": "Europe/Warsaw",
    "польське": "Europe/Warsaw",
    "польський час": "Europe/Warsaw",
    "по польше": "Europe/Warsaw",
    "варшава": "Europe/Warsaw",
    "краков": "Europe/Warsaw",
    "краків": "Europe/Warsaw",
    "вроцлав": "Europe/Warsaw",
    "гданьск": "Europe/Warsaw",
    "гданськ": "Europe/Warsaw",
    "познань": "Europe/Warsaw",
    "люблін": "Europe/Warsaw",
    "жешув": "Europe/Warsaw",
    "лодзь": "Europe/Warsaw",
    "катовіце": "Europe/Warsaw",
    "poland": "Europe/Warsaw",
    "warsaw": "Europe/Warsaw",
    # Central & Western Europe
    "германия": "Europe/Berlin",
    "німеччина": "Europe/Berlin",
    "немецкое": "Europe/Berlin",
    "немецкое время": "Europe/Berlin",
    "німецький": "Europe/Berlin",
    "німецький час": "Europe/Berlin",
    "берлин": "Europe/Berlin",
    "берлін": "Europe/Berlin",
    "мюнхен": "Europe/Berlin",
    "франкфурт": "Europe/Berlin",
    "гамбург": "Europe/Berlin",
    "чехия": "Europe/Prague",
    "чехія": "Europe/Prague",
    "чешское": "Europe/Prague",
    "чеський": "Europe/Prague",
    "прага": "Europe/Prague",
    "словакія": "Europe/Bratislava",
    "братислава": "Europe/Bratislava",
    "австрия": "Europe/Vienna",
    "австрія": "Europe/Vienna",
    "вена": "Europe/Vienna",
    "відень": "Europe/Vienna",
    "франция": "Europe/Paris",
    "франція": "Europe/Paris",
    "париж": "Europe/Paris",
    "италия": "Europe/Rome",
    "італія": "Europe/Rome",
    "рим": "Europe/Rome",
    "милан": "Europe/Rome",
    "мілан": "Europe/Rome",
    "испания": "Europe/Madrid",
    "іспанія": "Europe/Madrid",
    "мадрид": "Europe/Madrid",
    "барселона": "Europe/Madrid",
    "нидерланды": "Europe/Amsterdam",
    "нідерланди": "Europe/Amsterdam",
    "амстердам": "Europe/Amsterdam",
    # UK & Portugal
    "великобритания": "Europe/London",
    "велика британія": "Europe/London",
    "британія": "Europe/London",
    "англия": "Europe/London",
    "англія": "Europe/London",
    "британское": "Europe/London",
    "британское время": "Europe/London",
    "британський": "Europe/London",
    "лондон": "Europe/London",
    "португалия": "Europe/Lisbon",
    "португалія": "Europe/Lisbon",
    "лиссабон": "Europe/Lisbon",
    "лісабон": "Europe/Lisbon",
    # Baltics, Moldova, Romania, Bulgaria
    "литва": "Europe/Vilnius",
    "литовское": "Europe/Vilnius",
    "литовський": "Europe/Vilnius",
    "вильнюс": "Europe/Vilnius",
    "вільнюс": "Europe/Vilnius",
    "латвия": "Europe/Riga",
    "латвія": "Europe/Riga",
    "латвийское": "Europe/Riga",
    "рига": "Europe/Riga",
    "эстония": "Europe/Tallinn",
    "естонія": "Europe/Tallinn",
    "эстонское": "Europe/Tallinn",
    "таллин": "Europe/Tallinn",
    "таллінн": "Europe/Tallinn",
    "молдова": "Europe/Chisinau",
    "кишинев": "Europe/Chisinau",
    "кишинёв": "Europe/Chisinau",
    "кишинів": "Europe/Chisinau",
    "румыния": "Europe/Bucharest",
    "румунія": "Europe/Bucharest",
    "бухарест": "Europe/Bucharest",
    "болгария": "Europe/Sofia",
    "болгарія": "Europe/Sofia",
    "софия": "Europe/Sofia",
    "софія": "Europe/Sofia",
    # Belarus, Turkey, Russia
    "беларусь": "Europe/Minsk",
    "білорусь": "Europe/Minsk",
    "белорусское": "Europe/Minsk",
    "минск": "Europe/Minsk",
    "мінськ": "Europe/Minsk",
    "турция": "Europe/Istanbul",
    "туреччина": "Europe/Istanbul",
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
    "грузія": "Asia/Tbilisi",
    "грузинское": "Asia/Tbilisi",
    "тбилиси": "Asia/Tbilisi",
    "тбілісі": "Asia/Tbilisi",
    "армения": "Asia/Yerevan",
    "вірменія": "Asia/Yerevan",
    "ереван": "Asia/Yerevan",
    "єреван": "Asia/Yerevan",
    "азербайджан": "Asia/Baku",
    "баку": "Asia/Baku",
    "дубай": "Asia/Dubai",
    "оаэ": "Asia/Dubai",
    "оае": "Asia/Dubai",
    "израиль": "Asia/Jerusalem",
    "ізраїль": "Asia/Jerusalem",
    "тель-авив": "Asia/Jerusalem",
    "тель-авів": "Asia/Jerusalem",
    "казахстан": "Asia/Almaty",
    "алматы": "Asia/Almaty",
    "алмати": "Asia/Almaty",
    "астана": "Asia/Almaty",
    "узбекистан": "Asia/Tashkent",
    "ташкент": "Asia/Tashkent",
    # North America
    "сша": "America/New_York",
    "нью-йорк": "America/New_York",
    "майами": "America/New_York",
    "маїамі": "America/New_York",
    "чикаго": "America/Chicago",
    "лос-анджелес": "America/Los_Angeles",
    "калифорния": "America/Los_Angeles",
    "каліфорнія": "America/Los_Angeles",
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
            etc_sign = "-" if sign == "+" else "+"
            etc_name = f"Etc/GMT{etc_sign}{hours}"
            if is_valid_timezone(etc_name):
                return etc_name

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


def get_timezone_short_label(tz_str: str, lang: str = "uk") -> str:
    """Return localized short timezone name without UTC offset."""
    labels = TIMEZONE_LABELS_UK if lang == "uk" else TIMEZONE_LABELS
    return labels.get(tz_str, tz_str)


def format_timezone_display(tz_str: str, lang: str = "uk") -> str:
    """Return human-friendly localized timezone label with live UTC offset."""
    label = get_timezone_short_label(tz_str, lang=lang)
    offset_str = format_utc_offset(tz_str)
    if tz_str == "UTC":
        return "🌐 UTC (Всесвітній час)" if lang == "uk" else "🌐 UTC (Всемирное время)"
    return f"{label} ({offset_str})"


def utc_now() -> datetime.datetime:
    """Get current UTC datetime (naive in UTC representation for DB simplicity)."""
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


def to_utc(dt: datetime.datetime, tz_str: str) -> datetime.datetime:
    """Convert a timezone-naive or tz-aware local datetime into a naive UTC datetime."""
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


def _uk_time_preposition(dt_local: datetime.datetime, time_format: str = "24h") -> str:
    """Return grammatically proper Ukrainian preposition 'об' (before 11) or 'о'."""
    hour = int(dt_local.strftime("%I")) if time_format == "12h" else dt_local.hour
    return "об" if hour == 11 else "о"


def format_localized_datetime(
    dt_local: datetime.datetime,
    now_local: Optional[datetime.datetime] = None,
    time_format: str = "24h",
    lang: str = "uk",
) -> str:
    """
    Format local datetime into a user-friendly Ukrainian ('uk') or Russian ('ru') string.
    """
    if lang == "ru":
        return format_russian_datetime(dt_local, now_local=now_local, time_format=time_format)

    if now_local is None:
        if dt_local.tzinfo is not None:
            now_local = datetime.datetime.now(dt_local.tzinfo)
        else:
            now_local = datetime.datetime.now()

    date_diff = (dt_local.date() - now_local.date()).days
    time_str = format_clock_time(dt_local, time_format)
    prep = _uk_time_preposition(dt_local, time_format)
    day_month = f"{dt_local.day} {MONTH_NAMES_UK.get(dt_local.month, '')}"

    if date_diff == 0:
        return f"сьогодні {prep} {time_str}"
    elif date_diff == 1:
        return f"завтра, {day_month}, {prep} {time_str}"
    elif date_diff == 2:
        return f"післязавтра, {day_month}, {prep} {time_str}"
    elif 0 < date_diff < 7:
        weekday = WEEKDAY_NAMES_UK.get(dt_local.weekday(), "")
        return f"{weekday}, {day_month}, {prep} {time_str}"
    else:
        return f"{day_month} {dt_local.year} р. {prep} {time_str}"


def format_russian_datetime(
    dt_local: datetime.datetime,
    now_local: Optional[datetime.datetime] = None,
    time_format: str = "24h",
) -> str:
    """Format local datetime into a user-friendly Russian string."""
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


def format_countdown(
    target_local: datetime.datetime,
    now_local: datetime.datetime,
    lang: str = "uk",
) -> str:
    """
    Format concise human countdown badge (e.g. 'через 25 хв', 'через 2 год 15 хв', 'через 2 дн. 9 год').
    Returns empty string if target_local <= now_local.
    """
    t_naive = target_local.replace(tzinfo=None)
    n_naive = now_local.replace(tzinfo=None)
    total_seconds = int((t_naive - n_naive).total_seconds())
    if total_seconds <= 0:
        return ""

    total_minutes = max(1, (total_seconds + 30) // 60)
    days, rem_minutes = divmod(total_minutes, 1440)
    hours, minutes = divmod(rem_minutes, 60)

    is_uk = (lang != "ru")
    d_lbl = "дн." if is_uk else "дн."
    h_lbl = "год" if is_uk else "ч"
    m_lbl = "хв" if is_uk else "мин"

    parts = []
    if days > 0:
        parts.append(f"{days} {d_lbl}")
        if hours > 0:
            parts.append(f"{hours} {h_lbl}")
    elif hours > 0:
        parts.append(f"{hours} {h_lbl}")
        if minutes > 0:
            parts.append(f"{minutes} {m_lbl}")
    else:
        parts.append(f"{minutes} {m_lbl}")

    return f"через {' '.join(parts)}"


def is_in_quiet_hours(
    dt_local: datetime.datetime,
    quiet_start: Optional[str],
    quiet_end: Optional[str]
) -> bool:
    """Check if a given local datetime falls inside quiet hours."""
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
    else:
        return current_minutes >= start_minutes or current_minutes < end_minutes


def adjust_for_quiet_hours(
    dt_local: datetime.datetime,
    quiet_end: str
) -> datetime.datetime:
    """If a notification falls in quiet hours, shift it to quiet_end time on the same or next day."""
    try:
        eh, em = map(int, quiet_end.split(":"))
    except ValueError:
        return dt_local

    adjusted = dt_local.replace(hour=eh, minute=em, second=0, microsecond=0)
    if adjusted <= dt_local:
        adjusted += datetime.timedelta(days=1)
    return adjusted
