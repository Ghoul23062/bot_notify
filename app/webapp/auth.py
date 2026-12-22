"""Telegram Mini App (WebApp) initData cryptographic signature validation."""

import hmac
import json
import time
import hashlib
from typing import Optional, Dict, Any
from urllib.parse import parse_qsl


def validate_telegram_init_data(
    init_data: str,
    bot_token: str,
    max_age_seconds: int = 86400,
) -> Optional[Dict[str, Any]]:
    """
    Validate Telegram.WebApp.initData using official HMAC-SHA256 algorithm.
    Returns parsed user dictionary {"id": int, "first_name": ..., "username": ..., "language_code": ...}
    if valid, or None if invalid/expired.
    """
    if not init_data or not bot_token:
        return None

    try:
        pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    except Exception:
        return None

    received_hash = pairs.pop("hash", None)
    if not received_hash:
        return None

    # Verify auth_date freshness if max_age_seconds > 0
    auth_date_str = pairs.get("auth_date")
    if not auth_date_str or not auth_date_str.isdigit():
        return None

    auth_date = int(auth_date_str)
    if max_age_seconds > 0:
        now_ts = int(time.time())
        if now_ts - auth_date > max_age_seconds or auth_date > now_ts + 300:
            return None

    # Construct data-check-string sorted alphabetically by key
    data_check_string = "\n".join(f"{k}={pairs[k]}" for k in sorted(pairs.keys()))

    secret_key = hmac.new(
        key=b"WebAppData",
        msg=bot_token.encode("utf-8"),
        digestmod=hashlib.sha256,
    ).digest()

    calculated_hash = hmac.new(
        key=secret_key,
        msg=data_check_string.encode("utf-8"),
        digestmod=hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(calculated_hash, received_hash):
        return None

    user_raw = pairs.get("user")
    if not user_raw:
        return None

    try:
        user_obj = json.loads(user_raw)
        if not isinstance(user_obj, dict) or "id" not in user_obj:
            return None
        return user_obj
    except Exception:
        return None
