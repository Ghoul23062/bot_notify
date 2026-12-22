"""Hybrid parser combining high-speed bilingual deterministic parser with optional AI fallback."""

import datetime
from app.services.parser.deterministic import parse_deterministic, ParsedReminder
from app.services.parser.ai_parser import parse_with_ai


async def parse_reminder_input(
    text: str,
    now_local: datetime.datetime,
    user_tz: str = "Europe/Kyiv",
    lang: str = "uk",
) -> ParsedReminder:
    """
    Parse natural language text (Ukrainian or Russian) into a structured ParsedReminder object.
    1. Runs fast deterministic parsing.
    2. Uses AI fallback if deterministic result is ambiguous and AI key is present.
    """
    det_res = parse_deterministic(text, now_local, lang=lang)

    if det_res.target_datetime is not None or det_res.is_recurring:
        return det_res

    ai_res = await parse_with_ai(text, now_local, user_tz, lang=lang)
    if ai_res and (ai_res.target_datetime or ai_res.is_recurring):
        return ai_res

    return det_res
