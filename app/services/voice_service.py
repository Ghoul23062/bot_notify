"""Voice transcription service supporting Ukrainian & Russian via Gemini Audio, Groq Whisper, OpenAI, and Google Speech."""

import io
import os
import json
import base64
import logging
import tempfile
import subprocess
from typing import Optional
from aiogram import Bot
import httpx

from app.config import settings

logger = logging.getLogger(__name__)


async def download_voice_file(bot: Bot, file_id: str) -> bytes:
    """Download voice note bytes from Telegram servers."""
    file = await bot.get_file(file_id)
    stream = io.BytesIO()
    await bot.download_file(file.file_path, destination=stream)
    return stream.getvalue()


async def transcribe_voice(audio_bytes: bytes, lang: str = "uk") -> Optional[str]:
    """
    Transcribe audio bytes to Ukrainian or Russian text (preserving speaker's actual language).
    Order of priority:
      1. Groq Whisper (Whisper-large-v3, auto language / uk / ru)
      2. OpenAI Whisper
      3. Google Gemini Flash Lite (Multimodal Audio)
      4. Google Free Speech API fallback (uk-UA / ru-RU)
    """
    whisper_lang = "uk" if lang != "ru" else "ru"

    # 1. Try Groq Whisper (Whisper Large v3 — omit fixed language so it natively auto-detects Ukrainian or Russian!)
    groq_key = settings.groq_api_key or (settings.ai_api_key if settings.ai_provider == "groq" else None)
    if groq_key:
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                files = {"file": ("voice.ogg", audio_bytes, "audio/ogg")}
                data = {"model": "whisper-large-v3", "response_format": "json"}
                res = await client.post(
                    "https://api.groq.com/openai/v1/audio/transcriptions",
                    headers={"Authorization": f"Bearer {groq_key}"},
                    files=files,
                    data=data
                )
                if res.status_code == 200:
                    text = res.json().get("text", "").strip()
                    if text:
                        return text
                else:
                    logger.warning(f"Groq status {res.status_code}: {res.text}")
        except Exception as e:
            logger.warning(f"Groq whisper transcription error: {e}")

    # 2. Try OpenAI Whisper
    if settings.ai_api_key and settings.ai_provider == "openai":
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                files = {"file": ("voice.ogg", audio_bytes, "audio/ogg")}
                data = {"model": "whisper-1", "language": whisper_lang}
                res = await client.post(
                    "https://api.openai.com/v1/audio/transcriptions",
                    headers={"Authorization": f"Bearer {settings.ai_api_key}"},
                    files=files,
                    data=data
                )
                if res.status_code == 200:
                    text = res.json().get("text", "").strip()
                    if text:
                        return text
                else:
                    logger.warning(f"OpenAI status {res.status_code}: {res.text}")
        except Exception as e:
            logger.warning(f"OpenAI whisper transcription error: {e}")

    # 3. Try Gemini Multimodal Audio (preserves Ukrainian or Russian exactly as spoken)
    if settings.ai_api_key and settings.ai_provider in ["gemini", "default"]:
        try:
            b64_audio = base64.b64encode(audio_bytes).decode("utf-8")
            prompt = (
                "Точно розшифруй це голосове повідомлення (українською або російською мовою — "
                "саме тією мовою, якою говорить людина). "
                "Поверни ТІЛЬКИ розпізнаний текст без жодних пояснень і без лапок."
            )
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite-preview:generateContent?key={settings.ai_api_key}"

            async with httpx.AsyncClient(timeout=20.0) as client:
                payload = {
                    "contents": [{
                        "parts": [
                            {"text": prompt},
                            {"inlineData": {"mimeType": "audio/ogg", "data": b64_audio}}
                        ]
                    }]
                }
                res = await client.post(url, json=payload)
                if res.status_code == 200:
                    data = res.json()
                    candidates = data.get("candidates", [])
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts", [])
                        if parts:
                            text = parts[0].get("text", "").strip().strip("«»\"'")
                            if text:
                                return text
                else:
                    logger.warning(f"Gemini API error {res.status_code}: {res.text}")
        except Exception as e:
            logger.warning(f"Gemini audio transcription error: {e}", exc_info=True)

    # 4. Try Google Free Speech API fallback (try user's primary locale first, then secondary)
    locales = ["uk-UA", "ru-RU"] if lang != "ru" else ["ru-RU", "uk-UA"]
    for loc in locales:
        free_result = await _transcribe_google_free(audio_bytes, locale=loc)
        if free_result:
            return free_result

    return None


async def _transcribe_google_free(audio_bytes: bytes, locale: str = "uk-UA") -> Optional[str]:
    """Free Chromium Web Speech recognition fallback using ffmpeg if available."""
    ogg_path = None
    flac_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".ogg", delete=False) as ogg_f:
            ogg_f.write(audio_bytes)
            ogg_path = ogg_f.name

        flac_path = ogg_path.replace(".ogg", ".flac")

        proc = subprocess.run(
            ["ffmpeg", "-y", "-i", ogg_path, "-ar", "16000", "-ac", "1", flac_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=5
        )
        if proc.returncode == 0 and os.path.exists(flac_path):
            with open(flac_path, "rb") as f:
                flac_data = f.read()

            url = f"https://www.google.com/speech-api/v2/recognize?client=chromium&lang={locale}&maxresults=1"
            headers = {"Content-Type": "audio/x-flac; rate=16000"}
            async with httpx.AsyncClient(timeout=10.0) as client:
                res = await client.post(url, headers=headers, content=flac_data)
                if res.status_code == 200:
                    for line in res.text.strip().split("\n"):
                        if line:
                            data = json.loads(line)
                            result = data.get("result", [])
                            if result:
                                alt = result[0].get("alternative", [])
                                if alt:
                                    transcript = alt[0].get("transcript", "").strip()
                                    if transcript:
                                        return transcript
    except Exception as e:
        logger.debug(f"Google free speech fallback error: {e}")
    finally:
        if ogg_path and os.path.exists(ogg_path):
            try:
                os.remove(ogg_path)
            except OSError:
                pass
        if flac_path and os.path.exists(flac_path):
            try:
                os.remove(flac_path)
            except OSError:
                pass
    return None
