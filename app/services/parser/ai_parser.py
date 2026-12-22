"""Optional AI/LLM integration adapter for parsing complex Ukrainian & Russian queries."""

import json
import datetime
import logging
from typing import Optional
import httpx

from app.config import settings
from app.services.parser.deterministic import ParsedReminder

logger = logging.getLogger(__name__)


async def parse_with_ai(
    text: str,
    now_local: datetime.datetime,
    user_tz: str,
    lang: str = "uk",
) -> Optional[ParsedReminder]:
    """
    Query LLM API if AI_API_KEY is configured.
    Returns structured ParsedReminder or None if disabled/failed.
    """
    if not settings.ai_api_key:
        return None

    ui_lang_name = "Ukrainian" if lang != "ru" else "Russian"
    prompt = f"""
System: You are an expert natural language parser for a modern Telegram Reminder Bot supporting Ukrainian and Russian.
User local time: {now_local.isoformat()} (Timezone: {user_tz}).
Preferred UI language for clarification_question: {ui_lang_name}.
User input: "{text}"

Note: Keep reminder_text in the exact same language as the user's input. If the input has a trigger date/time AND an event date/time inside the message (e.g. "24 грудня в 20:00 що 25 числа зустріч на 10 ранку"), iso_datetime MUST be the trigger date/time (24 Dec 20:00), while the event details ("25 числа зустріч на 10 ранку") stay inside reminder_text!

Extract into strict JSON:
{{
    "reminder_text": "cleaned reminder text keeping event details",
    "iso_datetime": "YYYY-MM-DDTHH:MM:SS or null if trigger time is missing",
    "is_recurring": true/false,
    "recurrence_rule": "rrule string or null (DAILY, WEEKLY;BYDAY=MO, WEEKLY;BYDAY=MO,TU,WE,TH,FR, WEEKLY;BYDAY=SA,SU, MONTHLY;BYMONTHDAY=1, INTERVAL;HOURS=2, INTERVAL;DAYS=3)",
    "confidence": 0.0 to 1.0,
    "clarification_needed": true/false,
    "clarification_question": "short question in {ui_lang_name} if trigger time is missing, else null"
}}
Return ONLY valid JSON.
"""

    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            if settings.ai_provider == "openai":
                response = await client.post(
                    "https://api.openai.com/v1/chat/completions",
                    headers={"Authorization": f"Bearer {settings.ai_api_key}"},
                    json={
                        "model": "gpt-4o-mini",
                        "messages": [{"role": "user", "content": prompt}],
                        "response_format": {"type": "json_object"}
                    }
                )
                data = response.json()
                content = data["choices"][0]["message"]["content"]
            else:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite-preview:generateContent?key={settings.ai_api_key}"
                response = await client.post(
                    url,
                    json={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"responseMimeType": "application/json"}
                    }
                )
                data = response.json()
                content = data["candidates"][0]["content"]["parts"][0]["text"]

            parsed_json = json.loads(content)
            target_dt = None
            if parsed_json.get("iso_datetime"):
                target_dt = datetime.datetime.fromisoformat(parsed_json["iso_datetime"])

            return ParsedReminder(
                text=parsed_json.get("reminder_text", text),
                target_datetime=target_dt,
                is_recurring=parsed_json.get("is_recurring", False),
                recurrence_rule=parsed_json.get("recurrence_rule"),
                confidence=float(parsed_json.get("confidence", 0.9)),
                clarification_needed=parsed_json.get("clarification_needed", False),
                clarification_question=parsed_json.get("clarification_question")
            )
    except Exception as e:
        logger.warning(f"AI parser fallback triggered due to error: {e}")
        return None
