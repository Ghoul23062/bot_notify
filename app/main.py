"""Main application entrypoint initializing Bot, DB, Middlewares, Webhook/Polling, Healthcheck, and Scheduler."""

import os
import signal
import hashlib
import asyncio
import logging
from typing import Optional

import httpx
from aiogram import Bot, Dispatcher
from aiogram.types import MenuButtonWebApp, WebAppInfo
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

from app.config import settings
from app.utils.logging import setup_logging
from app.db import database as db_module
from app.db.database import init_db
from app.bot.middlewares.db_middleware import DbSessionMiddleware
from app.bot.middlewares.user_middleware import UserMiddleware
from app.bot.handlers import setup_routers
from app.services.scheduler_service import SchedulerService
from app.webapp.api import register_webapp_routes

logger = logging.getLogger("app.main")

WEBHOOK_PATH = "/webhook"


def resolve_external_url(explicit_url: Optional[str] = None) -> Optional[str]:
    """Return normalized public base URL if configured (e.g. Render RENDER_EXTERNAL_URL)."""
    raw = (
        explicit_url
        or settings.webhook_url
        or os.environ.get("WEBHOOK_URL")
        or os.environ.get("RENDER_EXTERNAL_URL")
        or ""
    ).strip().rstrip("/")
    return raw or None


def build_webhook_secret(bot_token: str, explicit_secret: Optional[str] = None) -> str:
    """Build a valid Telegram secret_token (1-256 chars, [A-Za-z0-9_-])."""
    if explicit_secret and explicit_secret.strip():
        return explicit_secret.strip()
    return hashlib.sha256(bot_token.encode("utf-8")).hexdigest()[:32]


async def handle_health_check(request: web.Request) -> web.Response:
    """Simple HTTP healthcheck endpoint for Render and uptime monitors."""
    db_mode = "fallback-sqlite" if db_module.using_fallback_db else "primary"
    return web.Response(text="OK", status=200, headers={"X-DB-Mode": db_mode})


async def keepalive_loop(health_url: str, interval_seconds: int) -> None:
    """Periodically ping public health endpoint to prevent idle container spin-down."""
    logger.info(f"Keep-alive pinger active: {health_url} every {interval_seconds}s")
    while True:
        await asyncio.sleep(interval_seconds)
        try:
            async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
                res = await client.get(
                    health_url,
                    headers={"User-Agent": "bot-notify-keepalive/1.0"}
                )
                logger.debug(f"Keep-alive ping {health_url} -> {res.status_code}")
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.warning(f"Keep-alive ping failed: {e}")


async def register_telegram_webhook(
    bot: Bot,
    dp: Dispatcher,
    webhook_url: str,
    secret_token: str,
) -> None:
    """Register Telegram webhook with retries and without dropping pending updates."""
    allowed_updates = dp.resolve_used_update_types()
    for attempt in range(1, 4):
        try:
            await bot.set_webhook(
                url=webhook_url,
                secret_token=secret_token,
                drop_pending_updates=False,
                allowed_updates=allowed_updates,
            )
            logger.info(f"Telegram webhook registered at {webhook_url}")
            return
        except Exception as e:
            logger.warning(f"Failed to set webhook (attempt {attempt}/3): {e}")
            if attempt < 3:
                await asyncio.sleep(2 * attempt)
    logger.error("Could not register Telegram webhook after 3 attempts.")


def create_web_app(
    dp: Optional[Dispatcher] = None,
    bot: Optional[Bot] = None,
    secret_token: Optional[str] = None,
    enable_webhook: bool = False,
) -> web.Application:
    """Create aiohttp web application with healthcheck, Mini App UI/API, and optional Telegram webhook."""
    app = web.Application()
    app.router.add_get("/", handle_health_check)
    app.router.add_get("/health", handle_health_check)
    register_webapp_routes(app)

    if enable_webhook and dp is not None and bot is not None:
        webhook_handler = SimpleRequestHandler(
            dispatcher=dp,
            bot=bot,
            secret_token=secret_token,
        )
        webhook_handler.register(app, path=WEBHOOK_PATH)
        setup_application(app, dp, bot=bot)

    return app


async def main():
    """Application async entrypoint."""
    setup_logging()
    logger.info("Initializing bot_notify application...")

    # Initialize Database tables if not existing
    await init_db()
    logger.info("Database initialized.")

    # Initialize Bot and Dispatcher
    bot = Bot(token=settings.bot_token)
    dp = Dispatcher(storage=MemoryStorage())

    # Register Middlewares
    dp.update.middleware(DbSessionMiddleware())
    dp.update.middleware(UserMiddleware())

    # Include Routers
    main_router = setup_routers()
    dp.include_router(main_router)

    external_url = resolve_external_url()
    use_webhook = bool(external_url)
    secret_token = build_webhook_secret(settings.bot_token, settings.webhook_secret)

    port = int(os.environ.get("PORT", 8080))
    app = create_web_app(
        dp=dp,
        bot=bot,
        secret_token=secret_token,
        enable_webhook=use_webhook,
    )

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    logger.info(f"HTTP server listening on port {port} (webhook={'ON' if use_webhook else 'OFF'})")

    # Initialize and start background scheduler service
    scheduler = SchedulerService(bot=bot)
    await scheduler.start()

    keepalive_task: Optional[asyncio.Task] = None

    try:
        if use_webhook:
            webhook_target = f"{external_url}{WEBHOOK_PATH}"
            await register_telegram_webhook(
                bot=bot,
                dp=dp,
                webhook_url=webhook_target,
                secret_token=secret_token,
            )
            if external_url.startswith("https://"):
                try:
                    await bot.set_chat_menu_button(
                        menu_button=MenuButtonWebApp(
                            text="📱 Додаток",
                            web_app=WebAppInfo(url=f"{external_url}/app"),
                        )
                    )
                    logger.info(f"Telegram WebApp MenuButton configured -> {external_url}/app")
                except Exception as e:
                    logger.warning(f"Failed to configure WebApp MenuButton: {e}")
            if settings.keepalive_interval > 0:
                keepalive_task = asyncio.create_task(
                    keepalive_loop(f"{external_url}/health", settings.keepalive_interval)
                )

            stop_event = asyncio.Event()
            loop = asyncio.get_running_loop()
            for sig in (signal.SIGINT, signal.SIGTERM):
                try:
                    loop.add_signal_handler(sig, stop_event.set)
                except NotImplementedError:
                    # Windows event loop does not implement add_signal_handler
                    pass

            logger.info("Running in Webhook mode. Waiting for incoming updates...")
            await stop_event.wait()
        else:
            # Local fallback: Long Polling without dropping pending messages
            await bot.delete_webhook(drop_pending_updates=False)
            logger.info("Starting Telegram Bot long polling loop...")
            await dp.start_polling(bot)
    finally:
        logger.info("Shutting down bot_notify application...")
        if keepalive_task is not None:
            keepalive_task.cancel()
            try:
                await keepalive_task
            except asyncio.CancelledError:
                pass
        await scheduler.stop()
        # NOTE: Do NOT call bot.delete_webhook() here so Telegram keeps waking Render via webhook!
        await runner.cleanup()
        try:
            await bot.session.close()
        except Exception:
            pass
        logger.info("Shutdown complete.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot execution interrupted by user.")
