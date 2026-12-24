"""End-to-end tests for Telegram Mini App cryptographic auth, static SPA serving, and REST API."""

import hmac
import json
import time
import hashlib
from urllib.parse import urlencode
import pytest
from aiohttp.test_utils import TestClient, TestServer
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.config import settings
from app.db.database import Base
from app.main import create_web_app
from app.webapp.auth import validate_telegram_init_data


def _make_signed_init_data(
    bot_token: str,
    user_id: int = 777001,
    first_name: str = "Назар",
    auth_date: int | None = None,
) -> str:
    """Build valid Telegram.WebApp.initData signed with official HMAC-SHA256 algorithm."""
    ts = str(auth_date if auth_date is not None else int(time.time()))
    user_json = json.dumps(
        {"id": user_id, "first_name": first_name, "username": "nazar_test", "language_code": "uk"},
        separators=(",", ":"),
        ensure_ascii=False,
    )
    params = {
        "auth_date": ts,
        "query_id": "AAHdF6IQAAAAAN0XohDhrOrc",
        "user": user_json,
    }
    data_check_string = "\n".join(f"{k}={params[k]}" for k in sorted(params.keys()))
    secret_key = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    sig = hmac.new(secret_key, data_check_string.encode("utf-8"), hashlib.sha256).hexdigest()
    params["hash"] = sig
    return urlencode(params)


def test_telegram_init_data_signature_and_expiry():
    token = "123456:TEST_SECRET_BOT_TOKEN"
    valid = _make_signed_init_data(token, user_id=42, first_name="Назар")
    parsed = validate_telegram_init_data(valid, token)
    assert parsed is not None
    assert parsed["id"] == 42
    assert parsed["first_name"] == "Назар"

    # Wrong bot token must fail
    assert validate_telegram_init_data(valid, "999999:WRONG_TOKEN") is None

    # Tampered payload must fail
    tampered = valid.replace("42", "43")
    assert validate_telegram_init_data(tampered, token) is None

    # Expired auth_date (>24h ago) must fail
    expired = _make_signed_init_data(token, user_id=42, auth_date=int(time.time()) - 90000)
    assert validate_telegram_init_data(expired, token, max_age_seconds=86400) is None


@pytest.mark.asyncio
async def test_webapp_static_and_full_rest_api_flow(monkeypatch):
    # Isolate Mini App API onto an in-memory SQLite engine
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    test_session_maker = async_sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr("app.webapp.api.AsyncSessionLocal", test_session_maker)

    app = create_web_app()
    init_header = {"X-Telegram-Init-Data": _make_signed_init_data(settings.bot_token)}

    async with TestClient(TestServer(app)) as client:
        # 1. Static files serve properly
        r_html = await client.get("/app")
        assert r_html.status == 200
        html_text = await r_html.text()
        assert "telegram-web-app.js" in html_text
        assert "editorDialog" in html_text

        r_css = await client.get("/app/styles.css")
        assert r_css.status == 200

        r_js = await client.get("/app/app.js")
        assert r_js.status == 200

        # 2. Unauthorized API request is rejected with 401
        r_unauth = await client.get("/api/bootstrap")
        assert r_unauth.status == 401

        # 3. Authenticated bootstrap creates user with Ukrainian & Europe/Kyiv defaults
        r_boot = await client.get("/api/bootstrap", headers=init_header)
        assert r_boot.status == 200
        boot = await r_boot.json()
        assert boot["ok"] is True
        assert boot["state"]["settings"]["language"] == "uk"
        assert boot["state"]["stats"]["active_count"] == 0

        # 4. Live NLP parse preview works in Ukrainian
        r_prev = await client.post(
            "/api/parse-preview",
            headers=init_header,
            json={"text": "щодня о 21:00 випити вітаміни"},
        )
        assert r_prev.status == 200
        prev = await r_prev.json()
        assert prev["found"] is True
        assert prev["is_recurring"] is True
        assert prev["clean_text"] == "випити вітаміни"

        # 5. Create via smart NLP input
        r_create_smart = await client.post(
            "/api/reminders",
            headers=init_header,
            json={"smart_text": "завтра о 15:00 зателефонувати мамі"},
        )
        assert r_create_smart.status == 200
        cs_data = await r_create_smart.json()
        rem1_id = cs_data["created_id"]
        assert cs_data["state"]["stats"]["active_count"] == 1

        # 6. Create via visual structured picker (weekly multi-day)
        r_create_vis = await client.post(
            "/api/reminders",
            headers=init_header,
            json={
                "text": "🏋️ Тренування",
                "date": "2027-01-10",
                "time": "18:30",
                "recurrence_type": "weekly",
                "weekdays": ["MO", "WE", "FR"],
            },
        )
        assert r_create_vis.status == 200
        cv_data = await r_create_vis.json()
        rem2_id = cv_data["created_id"]
        assert cv_data["state"]["stats"]["recurring_count"] == 1

        # 7. Edit & pause recurring reminder
        r_patch = await client.patch(
            f"/api/reminders/{rem2_id}",
            headers=init_header,
            json={"text": "🏋️ Спортзал", "toggle_pause": True},
        )
        assert r_patch.status == 200
        patched_items = (await r_patch.json())["state"]["reminders"]
        rem2_obj = next(x for x in patched_items if x["id"] == rem2_id)
        assert rem2_obj["text"] == "🏋️ Спортзал"
        assert rem2_obj["status"] == "PAUSED"

        # 8. Snooze & Complete & Restore one-time reminder
        r_snz = await client.post(
            f"/api/reminders/{rem1_id}/snooze",
            headers=init_header,
            json={"preset": "+10m"},
        )
        assert r_snz.status == 200

        r_comp = await client.post(f"/api/reminders/{rem1_id}/complete", headers=init_header)
        assert r_comp.status == 200
        comp_state = (await r_comp.json())["state"]
        assert comp_state["stats"]["completed_today_count"] == 1

        # Restore back to active
        r_rest = await client.post(f"/api/reminders/{rem1_id}/complete", headers=init_header)
        assert r_rest.status == 200
        assert (await r_rest.json())["state"]["stats"]["completed_recent_count"] == 0

        # 9. Update settings (Polish timezone + quiet hours + switch language)
        r_set = await client.patch(
            "/api/settings",
            headers=init_header,
            json={
                "timezone": "Варшава",
                "quiet_hours_enabled": True,
                "quiet_start": "22:30",
                "quiet_end": "07:30",
                "quiet_action": "delay",
                "language": "ru",
            },
        )
        assert r_set.status == 200
        new_cfg = (await r_set.json())["state"]["settings"]
        assert new_cfg["timezone"] == "Europe/Warsaw"
        assert new_cfg["language"] == "ru"
        assert new_cfg["quiet_action"] == "delay"

        # 10. Delete reminder
        r_del = await client.delete(f"/api/reminders/{rem1_id}", headers=init_header)
        assert r_del.status == 200

    await engine.dispose()


@pytest.mark.asyncio
async def test_daily_recurring_check_and_uncheck_progress_math(monkeypatch):
    """
    Exact reproduction of user's iPhone scenario:
    1 daily recurring reminder due later today (23:55) + 1 future one-time reminder (in 2 days).
    - Initial: today_remaining=1, completed_today=0, today_total=1 (0%)
    - Check daily reminder: advances to tomorrow, today_remaining=0, completed_today=1, today_total=1 (100%, NOT 50%!)
    - Uncheck daily reminder: restores to today 23:55, today_remaining=1, completed_today=0, today_total=1 (back to 0%!)
    """
    import datetime as dt_mod
    from app.utils.datetime_utils import utc_now, to_local

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    test_session_maker = async_sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr("app.webapp.api.AsyncSessionLocal", test_session_maker)

    app = create_web_app()
    init_header = {"X-Telegram-Init-Data": _make_signed_init_data(settings.bot_token, user_id=888111)}

    now_kyiv = to_local(utc_now(), "Europe/Kyiv")
    today_str = now_kyiv.strftime("%Y-%m-%d")
    after_tmr_str = (now_kyiv + dt_mod.timedelta(days=2)).strftime("%Y-%m-%d")

    async with TestClient(TestServer(app)) as client:
        # Create daily recurring due at 23:59 today
        r1 = await client.post(
            "/api/reminders",
            headers=init_header,
            json={
                "text": "випити вітаміни",
                "date": today_str,
                "time": "23:59",
                "recurrence_type": "daily",
            },
        )
        vit_id = (await r1.json())["created_id"]

        # Create future one-time reminder in 2 days
        r2 = await client.post(
            "/api/reminders",
            headers=init_header,
            json={
                "text": "25 числа на збаразьку29а на 10 ранку",
                "date": after_tmr_str,
                "time": "20:00",
                "recurrence_type": "none",
            },
        )
        st_initial = (await r2.json())["state"]["stats"]
        assert st_initial["active_count"] == 2
        assert st_initial["today_remaining_count"] == 1
        assert st_initial["completed_today_count"] == 0
        assert st_initial["today_total_count"] == 1

        # Tap checkbox to COMPLETE daily reminder early today -> must become 0 remaining / 1 done (100%, NOT 50%!)
        r_check = await client.post(f"/api/reminders/{vit_id}/complete", headers=init_header)
        state_checked = (await r_check.json())["state"]
        st_checked = state_checked["stats"]
        assert st_checked["today_remaining_count"] == 0
        assert st_checked["completed_today_count"] == 1
        assert st_checked["today_total_count"] == 1
        vit_card = next(x for x in state_checked["reminders"] if x["id"] == vit_id)
        assert vit_card["completed_today"] is True

        # Tap checkbox AGAIN to UNCHECK / UNDO -> must drop back to 1 remaining / 0 done (0%!)
        r_uncheck = await client.post(f"/api/reminders/{vit_id}/complete", headers=init_header)
        state_unchecked = (await r_uncheck.json())["state"]
        st_unchecked = state_unchecked["stats"]
        assert st_unchecked["today_remaining_count"] == 1
        assert st_unchecked["completed_today_count"] == 0
        assert st_unchecked["today_total_count"] == 1
        vit_card_after = next(x for x in state_unchecked["reminders"] if x["id"] == vit_id)
        assert vit_card_after["completed_today"] is False
        assert vit_card_after["due_date"] == today_str

    await engine.dispose()


@pytest.mark.asyncio
async def test_inlined_gzip_bundle_and_smart_ai_gatekeeper(monkeypatch):
    import datetime as dt_mod
    from unittest.mock import AsyncMock
    from app.services.parser.hybrid import parse_reminder_input, might_contain_unparsed_time

    # 1. Plain task without numbers/temporal cues must NOT call Gemini AI (0 network latency!)
    mock_ai = AsyncMock(return_value=None)
    monkeypatch.setattr("app.services.parser.hybrid.parse_with_ai", mock_ai)

    assert might_contain_unparsed_time("купити молоко і каву") is False
    res_plain = await parse_reminder_input("купити молоко і каву", dt_mod.datetime(2026, 12, 22, 12, 0))
    assert res_plain.clarification_needed is True
    mock_ai.assert_not_awaited()

    # Complex temporal hint not matched deterministically DOES call AI fallback
    assert might_contain_unparsed_time("наступного четверга після обіду звіт") is True
    await parse_reminder_input("наступного четверга після обіду звіт", dt_mod.datetime(2026, 12, 22, 12, 0))
    mock_ai.assert_awaited_once()

    # 2. Verify /app serves inlined CSS + JS in 1 single compact gzipped response with 3D redesign layers
    import gzip as gzip_mod
    from app.webapp.api import _get_inlined_webapp_bundle

    app = create_web_app()
    async with TestClient(TestServer(app)) as client:
        resp = await client.get("/app", headers={"Accept-Encoding": "gzip"})
        assert resp.status == 200
        assert resp.headers.get("Content-Encoding") == "gzip"
        _, wire_gzip = _get_inlined_webapp_bundle()
        assert len(wire_gzip) < 45000, f"Gzipped bundle too large: {len(wire_gzip)} bytes"
        text = await resp.text()
        assert "<style>" in text
        assert "runOptimistic" in text
        assert "ambient-stage" in text
        assert "studio-glow" in text
        assert "bg3dCanvas" in text
        assert "watch3dCanvas" in text
        assert "fx3dCanvas" in text
        assert "createWatch3DEngine" in text
        assert "makeMetallicConic" in text
        assert "watchExplodeBtn" in text
        assert "horology" in text
        assert "heroCard" in text
        assert "hero-plate" in text
        assert "applyPalette" in text
        assert "spawnSparkleBurst" in text
        assert '<link rel="stylesheet"' not in text
        assert '<script src="/app/app.js' not in text


