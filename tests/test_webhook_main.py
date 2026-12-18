"""Unit tests for Webhook mode, healthcheck server, and keep-alive helpers in app.main."""

import pytest
from unittest.mock import AsyncMock, MagicMock
from aiohttp.test_utils import TestClient, TestServer
from aiogram import Dispatcher

from app.main import (
    WEBHOOK_PATH,
    resolve_external_url,
    build_webhook_secret,
    register_telegram_webhook,
    create_web_app,
)


def test_resolve_external_url_strips_trailing_slash(monkeypatch):
    monkeypatch.setattr("app.main.settings.webhook_url", None)
    monkeypatch.setenv("RENDER_EXTERNAL_URL", "https://bot-notify-fkgy.onrender.com/")
    assert resolve_external_url() == "https://bot-notify-fkgy.onrender.com"


def test_resolve_external_url_returns_none_when_empty(monkeypatch):
    monkeypatch.setattr("app.main.settings.webhook_url", None)
    monkeypatch.delenv("WEBHOOK_URL", raising=False)
    monkeypatch.delenv("RENDER_EXTERNAL_URL", raising=False)
    assert resolve_external_url() is None


def test_build_webhook_secret_deterministic_and_overridable():
    secret = build_webhook_secret("12345:ABCDEF")
    assert len(secret) == 32
    assert secret.isalnum()
    assert build_webhook_secret("12345:ABCDEF", "custom_secret-1") == "custom_secret-1"


@pytest.mark.asyncio
async def test_register_telegram_webhook_preserves_pending_updates():
    bot = MagicMock()
    bot.set_webhook = AsyncMock(side_effect=[RuntimeError("temp error"), True])
    dp = Dispatcher()

    await register_telegram_webhook(
        bot=bot,
        dp=dp,
        webhook_url="https://bot-notify-fkgy.onrender.com/webhook",
        secret_token="secret123",
    )

    assert bot.set_webhook.await_count == 2
    _, kwargs = bot.set_webhook.await_args
    assert kwargs["url"] == "https://bot-notify-fkgy.onrender.com/webhook"
    assert kwargs["secret_token"] == "secret123"
    assert kwargs["drop_pending_updates"] is False


@pytest.mark.asyncio
async def test_web_app_health_and_webhook_secret_check():
    bot = MagicMock()
    bot.session = MagicMock()
    bot.session.close = AsyncMock()
    dp = Dispatcher()

    app = create_web_app(
        dp=dp,
        bot=bot,
        secret_token="my_secret_token",
        enable_webhook=True,
    )

    async with TestClient(TestServer(app)) as client:
        resp_health = await client.get("/health")
        assert resp_health.status == 200
        assert await resp_health.text() == "OK"

        # Unauthorized webhook call without secret header must be rejected (401)
        resp_unauth = await client.post(WEBHOOK_PATH, json={"update_id": 1})
        assert resp_unauth.status == 401
