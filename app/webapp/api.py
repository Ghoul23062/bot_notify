"""Authenticated JSON REST API and static asset handlers for the bot_notify Telegram Mini App."""

import os
import re
import gzip
import datetime
import logging
from pathlib import Path
from typing import Optional, Tuple, Dict, Any, List
from aiohttp import web
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db.database import AsyncSessionLocal, notify_scheduler_changed
from app.db import crud
from app.db.models import User, Reminder
from app.webapp.auth import validate_telegram_init_data
from app.utils.i18n import normalize_lang
from app.utils.datetime_utils import (
    utc_now,
    to_local,
    to_utc,
    format_clock_time,
    format_localized_datetime,
    format_countdown,
    format_timezone_display,
    get_timezone_short_label,
    format_utc_offset,
    resolve_timezone_input,
    TIMEZONE_PRESETS,
    TIMEZONE_PRESETS_UK,
)
from app.services.parser import parse_reminder_input
from app.services.parser.deterministic import parse_deterministic
from app.services.reminder_service import (
    create_new_reminder,
    mark_reminder_completed,
    snooze_reminder,
)
from app.services.user_service import set_user_timezone, set_user_quiet_hours
from app.bot.handlers.recurring import format_rrule_description

logger = logging.getLogger("app.webapp.api")

STATIC_DIR = Path(__file__).resolve().parent / "static"
VALID_WEEKDAY_CODES = ("MO", "TU", "WE", "TH", "FR", "SA", "SU")


async def _authenticate(request: web.Request, session: AsyncSession) -> Tuple[Optional[User], Optional[web.Response]]:
    """Verify X-Telegram-Init-Data header and return resolved DB User."""
    init_data = request.headers.get("X-Telegram-Init-Data") or request.query.get("init_data") or ""
    tg_user = validate_telegram_init_data(init_data, settings.bot_token)
    if not tg_user:
        return None, web.json_response({"ok": False, "error": "unauthorized"}, status=401)

    user = await crud.get_or_create_user(
        session=session,
        telegram_id=int(tg_user["id"]),
        username=tg_user.get("username"),
        first_name=tg_user.get("first_name"),
        default_tz=settings.default_timezone,
        default_lang=settings.default_language,
    )
    return user, None


def _serialize_reminder(
    reminder: Reminder,
    now_local: datetime.datetime,
    user_tz: str,
    time_fmt: str,
    lang: str,
) -> Dict[str, Any]:
    """Serialize ORM Reminder into rich localized JSON object for Mini App UI."""
    due_local = to_local(reminder.due_at, user_tz)
    clock_display = format_clock_time(due_local, time_fmt)
    is_live = reminder.status in ("ACTIVE", "SNOOZED")

    diff_sec = (due_local.replace(tzinfo=None) - now_local.replace(tzinfo=None)).total_seconds()
    rule = reminder.recurrence_rule or ""
    is_subdaily = bool(reminder.is_recurring and rule.startswith("INTERVAL;HOURS="))
    completed_today = False
    if reminder.completed_at:
        comp_local = to_local(reminder.completed_at, user_tz)
        if comp_local.date() == now_local.date():
            if reminder.status == "COMPLETED":
                completed_today = True
            elif reminder.is_recurring and (is_subdaily or due_local.date() > now_local.date()):
                completed_today = True

    rec_type = "none"
    rec_weekdays: List[str] = []
    rec_month_day = due_local.day
    rec_interval_hours = 2
    if reminder.is_recurring and rule:
        if rule == "DAILY":
            rec_type = "daily"
        elif rule == "WEEKLY;BYDAY=MO,TU,WE,TH,FR":
            rec_type = "workdays"
        elif rule == "WEEKLY;BYDAY=SA,SU":
            rec_type = "weekends"
        elif rule.startswith("WEEKLY;BYDAY="):
            rec_type = "weekly"
            rec_weekdays = [c for c in rule.split("=")[1].split(",") if c in VALID_WEEKDAY_CODES]
        elif rule.startswith("MONTHLY;BYMONTHDAY="):
            rec_type = "monthly"
            try:
                rec_month_day = int(rule.split("=")[1])
            except ValueError:
                pass
        elif rule.startswith("INTERVAL;HOURS="):
            rec_type = "interval_hours"
            try:
                rec_interval_hours = int(rule.split("=")[1])
            except ValueError:
                pass

    return {
        "id": reminder.id,
        "text": reminder.text,
        "status": reminder.status,
        "due_date": due_local.strftime("%Y-%m-%d"),
        "due_time_24": due_local.strftime("%H:%M"),
        "due_time_display": clock_display,
        "when_label": format_localized_datetime(due_local, now_local, time_format=time_fmt, lang=lang),
        "countdown": format_countdown(due_local, now_local, lang=lang) if is_live else "",
        "is_today": due_local.date() == now_local.date(),
        "is_urgent": bool(is_live and 0 <= diff_sec <= 3600),
        "is_overdue": bool(is_live and diff_sec < -60),
        "is_recurring": bool(reminder.is_recurring),
        "recurrence_rule": reminder.recurrence_rule,
        "recurrence_type": rec_type,
        "recurrence_weekdays": rec_weekdays,
        "recurrence_month_day": rec_month_day,
        "recurrence_interval_hours": rec_interval_hours,
        "recurrence_label": (
            format_rrule_description(rule, clock_display, lang=lang)
            if reminder.is_recurring
            else ""
        ),
        "completed_today": completed_today,
    }


def _build_recurrence_from_payload(
    payload: Dict[str, Any],
    fallback_dt: datetime.datetime,
) -> Tuple[bool, Optional[str]]:
    """Build (is_recurring, recurrence_rule) from structured visual picker fields."""
    rec_type = (payload.get("recurrence_type") or "none").strip().lower()
    if rec_type == "none" or not rec_type:
        if payload.get("is_recurring") and payload.get("recurrence_rule"):
            return True, str(payload["recurrence_rule"])
        return False, None

    if rec_type == "daily":
        return True, "DAILY"
    if rec_type == "workdays":
        return True, "WEEKLY;BYDAY=MO,TU,WE,TH,FR"
    if rec_type == "weekends":
        return True, "WEEKLY;BYDAY=SA,SU"
    if rec_type == "weekly":
        raw_days = payload.get("weekdays") or []
        valid_days = [d for d in raw_days if d in VALID_WEEKDAY_CODES]
        if not valid_days:
            valid_days = [VALID_WEEKDAY_CODES[fallback_dt.weekday()]]
        return True, f"WEEKLY;BYDAY={','.join(valid_days)}"
    if rec_type == "monthly":
        try:
            dom = max(1, min(31, int(payload.get("month_day") or fallback_dt.day)))
        except (TypeError, ValueError):
            dom = fallback_dt.day
        return True, f"MONTHLY;BYMONTHDAY={dom}"
    if rec_type == "interval_hours":
        try:
            hrs = max(1, min(72, int(payload.get("interval_hours") or 2)))
        except (TypeError, ValueError):
            hrs = 2
        return True, f"INTERVAL;HOURS={hrs}"

    return False, None


async def build_bootstrap_state(session: AsyncSession, user: User) -> Dict[str, Any]:
    """Assemble full Mini App state payload for instant single-request rendering."""
    s = user.settings
    user_tz = s.timezone if s else settings.default_timezone
    lang = normalize_lang(s.language if s else settings.default_language)
    time_fmt = s.time_format if s else "24h"
    now_local = to_local(utc_now(), user_tz)

    manageable = await crud.get_all_manageable_reminders_for_user(session, user.id, limit=150)
    completed_list = await crud.get_recent_completed_reminders_for_user(session, user.id, limit=25)

    serialized_active = [
        _serialize_reminder(r, now_local, user_tz, time_fmt, lang)
        for r in manageable
    ]
    serialized_completed = [
        _serialize_reminder(r, now_local, user_tz, time_fmt, lang)
        for r in completed_list
    ]

    active_live = [r for r in serialized_active if r["status"] in ("ACTIVE", "SNOOZED")]
    today_live = [r for r in active_live if r["is_today"]]
    recurring_items = [r for r in serialized_active if r["is_recurring"]]

    # Count tasks completed today (one-time completed today + recurring completed today)
    recurring_done_today = [r for r in serialized_active if r["completed_today"]]
    completed_today_count = sum(1 for r in serialized_completed if r["completed_today"]) + len(recurring_done_today)
    completed_tab_total = len(serialized_completed) + len(recurring_done_today)

    presets_source = TIMEZONE_PRESETS_UK if lang == "uk" else TIMEZONE_PRESETS
    norm_tz = "Europe/Kyiv" if user_tz == "Europe/Kiev" else user_tz

    return {
        "user": {
            "id": user.id,
            "telegram_id": user.telegram_id,
            "first_name": user.first_name or ("друже" if lang == "uk" else "друг"),
            "username": user.username,
        },
        "settings": {
            "language": lang,
            "timezone": norm_tz,
            "timezone_short": get_timezone_short_label(norm_tz, lang=lang),
            "timezone_display": format_timezone_display(norm_tz, lang=lang),
            "utc_offset": format_utc_offset(norm_tz),
            "time_format": time_fmt,
            "first_day_of_week": s.first_day_of_week if s else 0,
            "quiet_hours_enabled": bool(s.quiet_hours_enabled) if s else False,
            "quiet_start": (s.quiet_start or "23:00") if s else "23:00",
            "quiet_end": (s.quiet_end or "07:00") if s else "07:00",
            "quiet_action": (s.quiet_action or "silent") if s else "silent",
            "notifications_enabled": bool(s.notifications_enabled) if s else True,
        },
        "clock": {
            "now_date": now_local.strftime("%Y-%m-%d"),
            "now_time_24": now_local.strftime("%H:%M"),
            "now_time_display": format_clock_time(now_local, time_fmt),
        },
        "stats": {
            "active_count": len(active_live),
            "today_remaining_count": len(today_live),
            "completed_today_count": completed_today_count,
            "today_total_count": len(today_live) + completed_today_count,
            "recurring_count": len(recurring_items),
            "completed_recent_count": completed_tab_total,
        },
        "reminders": serialized_active,
        "completed_reminders": serialized_completed,
        "timezone_presets": [
            {"label": lbl, "id": tz_id}
            for lbl, tz_id in presets_source
        ],
    }


# --- Static SPA File Handlers (Inlined Single-Trip Bundle + Gzip) ---

_BUNDLE_CACHE: Dict[str, Any] = {"mtime": 0.0, "html": "", "gzip": b""}


def _get_inlined_webapp_bundle() -> Tuple[str, bytes]:
    """Build single-request HTML with inlined CSS & JS and pre-compressed Gzip bytes."""
    idx_file = STATIC_DIR / "index.html"
    css_file = STATIC_DIR / "styles.css"
    js_file = STATIC_DIR / "app.js"

    mtime = max(
        idx_file.stat().st_mtime,
        css_file.stat().st_mtime,
        js_file.stat().st_mtime,
    )
    if _BUNDLE_CACHE["html"] and _BUNDLE_CACHE["mtime"] == mtime:
        return _BUNDLE_CACHE["html"], _BUNDLE_CACHE["gzip"]

    html_raw = idx_file.read_text(encoding="utf-8")
    css_raw = css_file.read_text(encoding="utf-8")
    js_raw = js_file.read_text(encoding="utf-8")

    # Inline CSS and JS via regex (using lambda so backslashes in CSS/JS aren't treated as backreferences)
    html_raw = re.sub(
        r'<link\s+rel="stylesheet"\s+href="/app/styles\.css(?:\?[^"]*)?"\s*/?>',
        lambda _: f"<style>\n{css_raw}\n</style>",
        html_raw,
        count=1,
    )
    html_raw = re.sub(
        r'<script\s+src="/app/app\.js(?:\?[^"]*)?"></script>',
        lambda _: f"<script>\n{js_raw}\n</script>",
        html_raw,
        count=1,
    )

    gz_bytes = gzip.compress(html_raw.encode("utf-8"), compresslevel=6)
    _BUNDLE_CACHE["mtime"] = mtime
    _BUNDLE_CACHE["html"] = html_raw
    _BUNDLE_CACHE["gzip"] = gz_bytes
    return html_raw, gz_bytes


async def handle_webapp_index(request: web.Request) -> web.Response:
    """Serve the single-bundle Telegram Mini App HTML (gzipped when supported)."""
    html_str, gz_bytes = _get_inlined_webapp_bundle()
    accept_enc = request.headers.get("Accept-Encoding", "")
    headers = {
        "Cache-Control": "no-cache, must-revalidate",
        "Vary": "Accept-Encoding",
    }
    if "gzip" in accept_enc:
        headers["Content-Encoding"] = "gzip"
        return web.Response(
            body=gz_bytes,
            content_type="text/html",
            charset="utf-8",
            headers=headers,
        )
    return web.Response(
        text=html_str,
        content_type="text/html",
        charset="utf-8",
        headers=headers,
    )


async def handle_webapp_asset(request: web.Request) -> web.Response:
    """Serve CSS/JS assets from app/webapp/static safely."""
    filename = request.match_info.get("filename", "")
    if filename not in ("styles.css", "app.js"):
        raise web.HTTPNotFound()
    asset_path = STATIC_DIR / filename
    if not asset_path.exists():
        raise web.HTTPNotFound()
    return web.FileResponse(
        path=asset_path,
        headers={"Cache-Control": "no-cache, must-revalidate"},
    )


# --- Authenticated JSON API Handlers ---

async def api_bootstrap(request: web.Request) -> web.Response:
    """GET /api/bootstrap -> initial app state."""
    async with AsyncSessionLocal() as session:
        user, err = await _authenticate(request, session)
        if err:
            return err
        state = await build_bootstrap_state(session, user)
        return web.json_response({"ok": True, "state": state})


async def api_parse_preview(request: web.Request) -> web.Response:
    """POST /api/parse-preview -> zero-DB <1ms deterministic NLP preview while typing."""
    init_data = request.headers.get("X-Telegram-Init-Data") or request.query.get("init_data") or ""
    if not validate_telegram_init_data(init_data, settings.bot_token):
        return web.json_response({"ok": False, "error": "unauthorized"}, status=401)

    try:
        body = await request.json()
    except Exception:
        return web.json_response({"ok": False, "error": "invalid_json"}, status=400)

    raw_text = (body.get("text") or "").strip()
    if not raw_text:
        return web.json_response({"ok": True, "found": False})

    user_tz = resolve_timezone_input(str(body.get("timezone") or "")) or settings.default_timezone
    lang = normalize_lang(str(body.get("language") or settings.default_language))
    time_fmt = "12h" if body.get("time_format") == "12h" else "24h"
    now_local = to_local(utc_now(), user_tz)

    parsed = parse_deterministic(raw_text, now_local, lang=lang)
    if not parsed.target_datetime:
        return web.json_response({
            "ok": True,
            "found": False,
            "clean_text": parsed.text,
        })

    dt = parsed.target_datetime
    clock_str = format_clock_time(dt, time_fmt)
    return web.json_response({
        "ok": True,
        "found": True,
        "clean_text": parsed.text,
        "due_date": dt.strftime("%Y-%m-%d"),
        "due_time_24": dt.strftime("%H:%M"),
        "when_label": format_localized_datetime(dt, now_local, time_format=time_fmt, lang=lang),
        "countdown": format_countdown(dt, now_local, lang=lang),
        "is_recurring": parsed.is_recurring,
        "recurrence_label": (
            format_rrule_description(parsed.recurrence_rule or "", clock_str, lang=lang)
            if parsed.is_recurring
            else ""
        ),
    })


async def api_create_reminder(request: web.Request) -> web.Response:
    """POST /api/reminders -> create reminder via Smart NLP text OR Visual Picker."""
    async with AsyncSessionLocal() as session:
        user, err = await _authenticate(request, session)
        if err:
            return err

        try:
            body = await request.json()
        except Exception:
            return web.json_response({"ok": False, "error": "invalid_json"}, status=400)

        s = user.settings
        user_tz = s.timezone if s else settings.default_timezone
        lang = normalize_lang(s.language if s else settings.default_language)
        now_local = to_local(utc_now(), user_tz)

        smart_text = (body.get("smart_text") or "").strip()
        if smart_text:
            parsed = await parse_reminder_input(smart_text, now_local, user_tz, lang=lang)
            target_dt = parsed.target_datetime
            if not target_dt:
                # Default smart bar entries without explicit time to +1 hour
                target_dt = (now_local + datetime.timedelta(hours=1)).replace(second=0, microsecond=0)
            rem = await create_new_reminder(
                session=session,
                user=user,
                text=parsed.text or smart_text,
                target_dt_local=target_dt,
                is_recurring=parsed.is_recurring,
                recurrence_rule=parsed.recurrence_rule,
            )
            state = await build_bootstrap_state(session, user)
            return web.json_response({"ok": True, "created_id": rem.id, "state": state})

        # Structured visual picker mode
        text = (body.get("text") or "").strip()
        if not text:
            return web.json_response({"ok": False, "error": "empty_text"}, status=400)

        date_str = (body.get("date") or now_local.strftime("%Y-%m-%d")).strip()
        time_str = (body.get("time") or "09:00").strip()
        try:
            d_obj = datetime.date.fromisoformat(date_str)
            hh, mm = map(int, time_str.split(":")[:2])
            target_dt = datetime.datetime.combine(d_obj, datetime.time(hh, mm))
        except Exception:
            return web.json_response({"ok": False, "error": "invalid_datetime"}, status=400)

        is_rec, rrule = _build_recurrence_from_payload(body, target_dt)
        rem = await create_new_reminder(
            session=session,
            user=user,
            text=text,
            target_dt_local=target_dt,
            is_recurring=is_rec,
            recurrence_rule=rrule,
        )
        state = await build_bootstrap_state(session, user)
        return web.json_response({"ok": True, "created_id": rem.id, "state": state})


async def api_update_reminder(request: web.Request) -> web.Response:
    """PATCH /api/reminders/{id} -> update text, date/time, recurrence, or pause status."""
    async with AsyncSessionLocal() as session:
        user, err = await _authenticate(request, session)
        if err:
            return err

        try:
            rem_id = int(request.match_info["id"])
            body = await request.json()
        except Exception:
            return web.json_response({"ok": False, "error": "invalid_request"}, status=400)

        reminder = await crud.get_reminder_by_id(session, rem_id)
        if not reminder or reminder.user_id != user.id:
            return web.json_response({"ok": False, "error": "not_found"}, status=404)

        user_tz = user.settings.timezone if user.settings else settings.default_timezone

        if "text" in body and str(body["text"]).strip():
            reminder.text = str(body["text"]).strip()

        if "date" in body and "time" in body:
            try:
                d_obj = datetime.date.fromisoformat(str(body["date"]).strip())
                hh, mm = map(int, str(body["time"]).strip().split(":")[:2])
                new_local = datetime.datetime.combine(d_obj, datetime.time(hh, mm))
                reminder.due_at = to_utc(new_local, user_tz)
                if reminder.status == "SNOOZED":
                    reminder.status = "ACTIVE"
            except Exception:
                return web.json_response({"ok": False, "error": "invalid_datetime"}, status=400)

        if "recurrence_type" in body:
            ref_local = to_local(reminder.due_at, user_tz)
            is_rec, rrule = _build_recurrence_from_payload(body, ref_local)
            reminder.is_recurring = is_rec
            reminder.recurrence_rule = rrule
            if not is_rec and reminder.status == "PAUSED":
                reminder.status = "ACTIVE"

        if "toggle_pause" in body and body["toggle_pause"] and reminder.is_recurring:
            reminder.status = "ACTIVE" if reminder.status == "PAUSED" else "PAUSED"
        elif "status" in body and body["status"] in ("ACTIVE", "PAUSED"):
            reminder.status = body["status"]

        reminder.updated_at = utc_now()
        await session.commit()
        notify_scheduler_changed()

        state = await build_bootstrap_state(session, user)
        return web.json_response({"ok": True, "state": state})


async def api_complete_reminder(request: web.Request) -> web.Response:
    """POST /api/reminders/{id}/complete -> complete active or restore completed reminder."""
    async with AsyncSessionLocal() as session:
        user, err = await _authenticate(request, session)
        if err:
            return err

        try:
            rem_id = int(request.match_info["id"])
        except ValueError:
            return web.json_response({"ok": False, "error": "invalid_id"}, status=400)

        reminder = await crud.get_reminder_by_id(session, rem_id)
        if not reminder or reminder.user_id != user.id:
            return web.json_response({"ok": False, "error": "not_found"}, status=404)

        user_tz = user.settings.timezone if user.settings else settings.default_timezone
        now_u = utc_now()
        now_local = to_local(now_u, user_tz)
        due_local = to_local(reminder.due_at, user_tz)
        is_subdaily = bool(reminder.is_recurring and (reminder.recurrence_rule or "").startswith("INTERVAL;HOURS="))
        rec_done_today = bool(
            reminder.is_recurring
            and reminder.completed_at
            and to_local(reminder.completed_at, user_tz).date() == now_local.date()
            and (is_subdaily or due_local.date() > now_local.date())
        )

        if reminder.status == "COMPLETED":
            # Restore completed one-time task to active (+1h if past due so it doesn't immediately fire)
            new_due = reminder.due_at if reminder.due_at > now_u else (now_u + datetime.timedelta(hours=1))
            reminder.due_at = new_due
            reminder.status = "ACTIVE"
            reminder.completed_at = None
            reminder.updated_at = now_u
            await session.commit()
            notify_scheduler_changed()
        elif rec_done_today:
            # Undo today's completion on a recurring task: clear completed_at and restore today's slot if still ahead
            today_slot_local = now_local.replace(
                hour=due_local.hour,
                minute=due_local.minute,
                second=0,
                microsecond=0,
            )
            if today_slot_local > now_local:
                reminder.due_at = to_utc(today_slot_local, user_tz)
            reminder.completed_at = None
            reminder.status = "ACTIVE"
            reminder.updated_at = now_u
            await session.commit()
            notify_scheduler_changed()
        else:
            await mark_reminder_completed(session, reminder.id, user_tz)

        state = await build_bootstrap_state(session, user)
        return web.json_response({"ok": True, "state": state})


async def api_snooze_reminder(request: web.Request) -> web.Response:
    """POST /api/reminders/{id}/snooze -> snooze by preset ('+10m', '+30m', '+1h', '+3h', 'tonight', 'tomorrow')."""
    async with AsyncSessionLocal() as session:
        user, err = await _authenticate(request, session)
        if err:
            return err

        try:
            rem_id = int(request.match_info["id"])
            body = await request.json()
        except Exception:
            return web.json_response({"ok": False, "error": "invalid_request"}, status=400)

        reminder = await crud.get_reminder_by_id(session, rem_id)
        if not reminder or reminder.user_id != user.id:
            return web.json_response({"ok": False, "error": "not_found"}, status=404)

        preset = str(body.get("preset") or "+15m")
        user_tz = user.settings.timezone if user.settings else settings.default_timezone
        await snooze_reminder(session, reminder.id, preset, user_tz)

        state = await build_bootstrap_state(session, user)
        return web.json_response({"ok": True, "state": state})


async def api_delete_reminder(request: web.Request) -> web.Response:
    """DELETE /api/reminders/{id} -> delete reminder."""
    async with AsyncSessionLocal() as session:
        user, err = await _authenticate(request, session)
        if err:
            return err

        try:
            rem_id = int(request.match_info["id"])
        except ValueError:
            return web.json_response({"ok": False, "error": "invalid_id"}, status=400)

        reminder = await crud.get_reminder_by_id(session, rem_id)
        if not reminder or reminder.user_id != user.id:
            return web.json_response({"ok": False, "error": "not_found"}, status=404)

        await crud.delete_reminder(session, reminder.id)
        state = await build_bootstrap_state(session, user)
        return web.json_response({"ok": True, "state": state})


async def api_update_settings(request: web.Request) -> web.Response:
    """PATCH /api/settings -> update language, timezone, quiet hours, format, or notifications."""
    async with AsyncSessionLocal() as session:
        user, err = await _authenticate(request, session)
        if err:
            return err

        try:
            body = await request.json()
        except Exception:
            return web.json_response({"ok": False, "error": "invalid_json"}, status=400)

        updates: Dict[str, Any] = {}

        if "timezone" in body and body["timezone"]:
            resolved_tz = resolve_timezone_input(str(body["timezone"]))
            if not resolved_tz or not await set_user_timezone(session, user.id, resolved_tz):
                return web.json_response({"ok": False, "error": "invalid_timezone"}, status=400)
            user.settings.timezone = resolved_tz

        if "language" in body and body["language"] in ("uk", "ru"):
            updates["language"] = body["language"]

        if "time_format" in body and body["time_format"] in ("24h", "12h"):
            updates["time_format"] = body["time_format"]

        if "notifications_enabled" in body:
            updates["notifications_enabled"] = bool(body["notifications_enabled"])

        if "first_day_of_week" in body and body["first_day_of_week"] in (0, 6):
            updates["first_day_of_week"] = int(body["first_day_of_week"])

        if updates:
            await crud.update_user_settings(session, user.id, **updates)
            for k, v in updates.items():
                setattr(user.settings, k, v)

        if any(k in body for k in ("quiet_hours_enabled", "quiet_start", "quiet_end", "quiet_action")):
            q_enabled = bool(body.get("quiet_hours_enabled", user.settings.quiet_hours_enabled))
            q_start = str(body.get("quiet_start") or user.settings.quiet_start or "23:00")
            q_end = str(body.get("quiet_end") or user.settings.quiet_end or "07:00")
            q_act = str(body.get("quiet_action") or user.settings.quiet_action or "silent")
            if q_act not in ("silent", "delay"):
                q_act = "silent"
            await set_user_quiet_hours(session, user.id, enabled=q_enabled, start=q_start, end=q_end, action=q_act)
            user.settings.quiet_hours_enabled = q_enabled
            user.settings.quiet_start = q_start
            user.settings.quiet_end = q_end
            user.settings.quiet_action = q_act

        state = await build_bootstrap_state(session, user)
        return web.json_response({"ok": True, "state": state})


def register_webapp_routes(app: web.Application) -> None:
    """Mount Mini App SPA pages, static assets, and JSON API routes onto aiohttp Application."""
    app.router.add_get("/app", handle_webapp_index)
    app.router.add_get("/app/", handle_webapp_index)
    app.router.add_get("/app/{filename}", handle_webapp_asset)

    app.router.add_get("/api/bootstrap", api_bootstrap)
    app.router.add_post("/api/parse-preview", api_parse_preview)
    app.router.add_post("/api/reminders", api_create_reminder)
    app.router.add_patch("/api/reminders/{id}", api_update_reminder)
    app.router.add_post("/api/reminders/{id}/complete", api_complete_reminder)
    app.router.add_post("/api/reminders/{id}/snooze", api_snooze_reminder)
    app.router.add_delete("/api/reminders/{id}", api_delete_reminder)
    app.router.add_patch("/api/settings", api_update_settings)
