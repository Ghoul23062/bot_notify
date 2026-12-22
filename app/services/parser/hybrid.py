"""Hybrid parser combining <1ms deterministic parser with smartly gated AI fallback."""

import re
import datetime
from app.services.parser.deterministic import parse_deterministic, ParsedReminder
from app.services.parser.ai_parser import parse_with_ai

# Only invoke external LLM (~2s latency) when deterministic failed AND input actually contains digits or temporal hints
TEMPORAL_HINT_RE = re.compile(
    r"(\d|"
    r"\b(?:завтр|післязавтр|послезавтр|сьогодн|сегодн|"
    r"наступн|следующ|через|після|после|перед|до\s+кінц|до\s+конц|"
    r"обід|обед|опівн|полноч|полден|півгодин|полчас|"
    r"тижн|тиждень|недел|місяц|месяц|квартал|рік|року|год|"
    r"вихідн|выходн|будн|щоріч|ежегод|щомісяц|ежемесяч)\w*)",
    flags=re.IGNORECASE,
)


def might_contain_unparsed_time(text: str) -> bool:
    """Return True only if text has numbers or date/time cue words worth sending to LLM."""
    return bool(TEMPORAL_HINT_RE.search(text or ""))


async def parse_reminder_input(
    text: str,
    now_local: datetime.datetime,
    user_tz: str = "Europe/Kyiv",
    lang: str = "uk",
) -> ParsedReminder:
    """
    Parse natural language text (Ukrainian or Russian) into a structured ParsedReminder object.
    1. Runs <1ms deterministic parsing.
    2. Skips 2-3s LLM network call for plain task names with zero numbers/temporal cues (e.g. 'купити молоко').
    3. Uses AI fallback only for genuinely complex temporal expressions.
    """
    det_res = parse_deterministic(text, now_local, lang=lang)

    if det_res.target_datetime is not None or det_res.is_recurring:
        return det_res

    if not might_contain_unparsed_time(text):
        return det_res

    ai_res = await parse_with_ai(text, now_local, user_tz, lang=lang)
    if ai_res and (ai_res.target_datetime or ai_res.is_recurring):
        return ai_res

    return det_res
