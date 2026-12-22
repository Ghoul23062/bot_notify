"""Middleware for resolving Telegram user into database User entity, timezone, and UI language."""

from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User as TelegramUser
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import crud
from app.config import settings
from app.utils.i18n import normalize_lang


class UserMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        event_user: TelegramUser = data.get("event_from_user")
        session: AsyncSession = data.get("session")

        if event_user and session:
            # Prefer Ukrainian unless Telegram client explicitly uses Russian and default_language is not uk
            user = await crud.get_or_create_user(
                session=session,
                telegram_id=event_user.id,
                username=event_user.username,
                first_name=event_user.first_name,
                default_tz=settings.default_timezone,
                default_lang=settings.default_language,
            )
            data["user"] = user
            data["user_tz"] = user.settings.timezone if (user and user.settings) else settings.default_timezone
            data["user_lang"] = normalize_lang(user.settings.language if (user and user.settings) else settings.default_language)

        return await handler(event, data)
