"""Localized inline keyboard builders for modern Ukrainian & Russian bot UX."""

import os
from typing import Sequence, Optional
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.config import settings

from app.bot.keyboards.callbacks import (
    NavigationCallback,
    ReminderConfirmCallback,
    ReminderActionCallback,
    ClarifyTimeCallback,
    SettingsCallback,
)
from app.db.models import Reminder, UserSettings
from app.utils.datetime_utils import (
    TIMEZONE_PRESETS,
    TIMEZONE_PRESETS_UK,
    get_timezone_short_label,
)
from app.utils.i18n import t, normalize_lang

NUMBER_EMOJIS = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]


def resolve_webapp_url() -> Optional[str]:
    """Return HTTPS Mini App URL if public base URL is configured."""
    base = (
        settings.webhook_url
        or os.environ.get("WEBHOOK_URL")
        or os.environ.get("RENDER_EXTERNAL_URL")
        or ""
    ).strip().rstrip("/")
    if base.startswith("https://"):
        return f"{base}/app"
    return None


def get_webapp_launch_keyboard(webapp_url: str, lang: str = "uk") -> InlineKeyboardMarkup:
    """Build single-button WebApp launcher keyboard for /app command."""
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text=t("btn_webapp", lang), web_app=WebAppInfo(url=webapp_url)))
    builder.row(InlineKeyboardButton(text=t("btn_main_menu", lang), callback_data=NavigationCallback(target="main_menu").pack()))
    return builder.as_markup()


def get_main_menu_keyboard(lang: str = "uk") -> InlineKeyboardMarkup:
    """Build compact main menu inline keyboard with prominent WebApp button on top."""
    builder = InlineKeyboardBuilder()
    webapp_url = resolve_webapp_url()
    has_webapp = False
    if webapp_url:
        builder.add(InlineKeyboardButton(text=t("btn_webapp", lang), web_app=WebAppInfo(url=webapp_url)))
        has_webapp = True

    builder.button(text=t("btn_create", lang), callback_data=NavigationCallback(target="create"))
    builder.button(text=t("btn_list", lang), callback_data=NavigationCallback(target="list"))
    builder.button(text=t("btn_today", lang), callback_data=NavigationCallback(target="today"))
    builder.button(text=t("btn_recurring", lang), callback_data=NavigationCallback(target="recurring"))
    builder.button(text=t("btn_settings", lang), callback_data=NavigationCallback(target="settings"))
    builder.button(text=t("btn_help", lang), callback_data=NavigationCallback(target="help"))
    if has_webapp:
        builder.adjust(1, 2, 2, 2)
    else:
        builder.adjust(2, 2, 2)
    return builder.as_markup()


def get_created_reminder_keyboard(reminder_id: int, lang: str = "uk") -> InlineKeyboardMarkup:
    """
    Sleek inline controls shown right on a newly created reminder card:
    allows instant text/time edits or undo without overwriting the card when opening menu.
    """
    builder = InlineKeyboardBuilder()
    builder.button(text=t("btn_edit_text", lang), callback_data=ReminderActionCallback(action="edit_text", reminder_id=reminder_id))
    builder.button(text=t("btn_edit_time", lang), callback_data=ReminderActionCallback(action="reschedule", reminder_id=reminder_id))
    builder.button(text=t("btn_undo_delete", lang), callback_data=ReminderActionCallback(action="delete", reminder_id=reminder_id))
    builder.button(text=t("btn_open_menu", lang), callback_data=NavigationCallback(target="open_menu"))
    builder.adjust(3, 1)
    return builder.as_markup()


def get_open_menu_keyboard(lang: str = "uk") -> InlineKeyboardMarkup:
    """Single compact button that opens a fresh Main Menu message without erasing history cards."""
    builder = InlineKeyboardBuilder()
    builder.button(text=t("btn_open_menu", lang), callback_data=NavigationCallback(target="open_menu"))
    return builder.as_markup()


def get_confirmation_keyboard(lang: str = "uk") -> InlineKeyboardMarkup:
    """Legacy confirmation keyboard kept for compatibility."""
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ OK", callback_data=ReminderConfirmCallback(action="confirm"))
    builder.button(text=t("btn_edit_text", lang), callback_data=ReminderConfirmCallback(action="edit"))
    builder.button(text=t("btn_edit_time", lang), callback_data=ReminderConfirmCallback(action="edit_time"))
    builder.button(text=t("btn_cancel", lang), callback_data=ReminderConfirmCallback(action="cancel"))
    builder.adjust(1, 2, 1)
    return builder.as_markup()


def get_notification_actions_keyboard(reminder_id: int, lang: str = "uk") -> InlineKeyboardMarkup:
    """Build actions attached to a due reminder notification."""
    builder = InlineKeyboardBuilder()
    builder.button(text=t("btn_done", lang), callback_data=ReminderActionCallback(action="complete", reminder_id=reminder_id))
    builder.button(text=t("btn_snooze", lang), callback_data=ReminderActionCallback(action="snooze_menu", reminder_id=reminder_id))
    builder.button(text=t("btn_edit_text", lang), callback_data=ReminderActionCallback(action="edit_text", reminder_id=reminder_id))
    builder.button(text=t("btn_delete", lang), callback_data=ReminderActionCallback(action="delete", reminder_id=reminder_id))
    builder.adjust(2, 2)
    return builder.as_markup()


def get_snooze_options_keyboard(reminder_id: int, lang: str = "uk") -> InlineKeyboardMarkup:
    """Build quick snooze time choices with proper Back to notification button."""
    builder = InlineKeyboardBuilder()
    builder.button(text=t("snooze_10m", lang), callback_data=ReminderActionCallback(action="snooze", reminder_id=reminder_id, value="+10m"))
    builder.button(text=t("snooze_30m", lang), callback_data=ReminderActionCallback(action="snooze", reminder_id=reminder_id, value="+30m"))
    builder.button(text=t("snooze_1h", lang), callback_data=ReminderActionCallback(action="snooze", reminder_id=reminder_id, value="+1h"))
    builder.button(text=t("snooze_3h", lang), callback_data=ReminderActionCallback(action="snooze", reminder_id=reminder_id, value="+3h"))
    builder.button(text=t("snooze_tonight", lang), callback_data=ReminderActionCallback(action="snooze", reminder_id=reminder_id, value="tonight"))
    builder.button(text=t("snooze_tomorrow", lang), callback_data=ReminderActionCallback(action="snooze", reminder_id=reminder_id, value="tomorrow"))
    builder.button(text=t("snooze_custom", lang), callback_data=ReminderActionCallback(action="snooze", reminder_id=reminder_id, value="custom"))
    builder.button(text=t("btn_back_notif", lang), callback_data=ReminderActionCallback(action="back_notif", reminder_id=reminder_id))
    builder.adjust(3, 3, 1, 1)
    return builder.as_markup()


def get_clarification_keyboard(lang: str = "uk") -> InlineKeyboardMarkup:
    """Build quick time presets when time was ambiguous in user query."""
    builder = InlineKeyboardBuilder()
    builder.button(text=t("clarify_15m", lang), callback_data=ClarifyTimeCallback(preset="15m"))
    builder.button(text=t("clarify_1h", lang), callback_data=ClarifyTimeCallback(preset="1h"))
    builder.button(text=t("clarify_tonight", lang), callback_data=ClarifyTimeCallback(preset="tonight"))
    builder.button(text=t("clarify_tmr_9", lang), callback_data=ClarifyTimeCallback(preset="tmr_9am"))
    builder.button(text=t("clarify_custom", lang), callback_data=ClarifyTimeCallback(preset="custom"))
    builder.button(text=t("btn_cancel", lang), callback_data=ReminderConfirmCallback(action="cancel"))
    builder.adjust(2, 2, 1, 1)
    return builder.as_markup()


def get_reminders_list_keyboard(
    reminders: Sequence[Reminder],
    page: int = 0,
    per_page: int = 5,
    nav_target: str = "list",
    lang: str = "uk",
) -> InlineKeyboardMarkup:
    """Build compact horizontal selection grid allowing user to choose WHICH reminder to manage."""
    builder = InlineKeyboardBuilder()

    start_idx = page * per_page
    page_reminders = reminders[start_idx:start_idx + per_page]

    for idx, r in enumerate(page_reminders):
        icon = NUMBER_EMOJIS[idx] if idx < len(NUMBER_EMOJIS) else f"[{idx + 1}]"
        builder.button(
            text=f"{icon}",
            callback_data=ReminderActionCallback(action="view_detail", reminder_id=r.id),
        )

    if page_reminders:
        builder.adjust(len(page_reminders))

    total_pages = (len(reminders) + per_page - 1) // per_page
    if total_pages > 1:
        pag_builder = InlineKeyboardBuilder()
        pag_count = 0
        if page > 0:
            pag_builder.button(text=t("btn_prev", lang), callback_data=NavigationCallback(target=nav_target, page=page - 1))
            pag_count += 1
        pag_builder.button(
            text=t("page_fmt", lang, cur=page + 1, total=total_pages),
            callback_data=NavigationCallback(target="none"),
        )
        pag_count += 1
        if page < total_pages - 1:
            pag_builder.button(text=t("btn_next", lang), callback_data=NavigationCallback(target=nav_target, page=page + 1))
            pag_count += 1
        pag_builder.adjust(pag_count)
        builder.attach(pag_builder)

    footer_builder = InlineKeyboardBuilder()
    footer_builder.button(text=t("btn_create", lang), callback_data=NavigationCallback(target="create"))
    footer_builder.button(text=t("btn_main_menu", lang), callback_data=NavigationCallback(target="main_menu"))
    footer_builder.adjust(2)
    builder.attach(footer_builder)

    return builder.as_markup()


def get_single_reminder_detail_keyboard(
    reminder_id: int,
    is_recurring: bool = False,
    is_paused: bool = False,
    back_target: str = "list",
    lang: str = "uk",
) -> InlineKeyboardMarkup:
    """Build management card for a SPECIFIC selected reminder."""
    builder = InlineKeyboardBuilder()
    builder.button(text=t("btn_edit_text", lang), callback_data=ReminderActionCallback(action="edit_text", reminder_id=reminder_id))
    builder.button(text=t("btn_edit_time", lang), callback_data=ReminderActionCallback(action="reschedule", reminder_id=reminder_id))

    if is_recurring:
        toggle_text = t("btn_resume", lang) if is_paused else t("btn_pause", lang)
        builder.button(text=toggle_text, callback_data=ReminderActionCallback(action="toggle_pause", reminder_id=reminder_id))
        builder.button(text=t("btn_delete", lang), callback_data=ReminderActionCallback(action="delete", reminder_id=reminder_id))
        builder.button(text=t("btn_back_list", lang), callback_data=NavigationCallback(target=back_target))
        builder.adjust(2, 2, 1)
    else:
        builder.button(text=t("btn_done", lang), callback_data=ReminderActionCallback(action="complete", reminder_id=reminder_id))
        builder.button(text=t("btn_delete", lang), callback_data=ReminderActionCallback(action="delete", reminder_id=reminder_id))
        builder.button(text=t("btn_back_list", lang), callback_data=NavigationCallback(target=back_target))
        builder.adjust(2, 2, 1)

    return builder.as_markup()


def get_settings_keyboard(settings: UserSettings, lang: str | None = None) -> InlineKeyboardMarkup:
    """Build localized settings screen inline keyboard with 1-click language switch."""
    code = normalize_lang(lang or getattr(settings, "language", "uk"))
    builder = InlineKeyboardBuilder()

    builder.button(text=t("btn_lang", code), callback_data=SettingsCallback(action="lang"))

    short_tz = get_timezone_short_label(settings.timezone, lang=code)
    builder.button(text=t("btn_tz", code, tz=short_tz), callback_data=SettingsCallback(action="tz"))

    quiet_status = f"{settings.quiet_start}–{settings.quiet_end}" if settings.quiet_hours_enabled else t("off_short", code)
    builder.button(text=t("btn_quiet", code, status=quiet_status), callback_data=SettingsCallback(action="quiet"))

    builder.button(text=t("btn_time_fmt", code, fmt=settings.time_format), callback_data=SettingsCallback(action="time_fmt"))

    notif_status = t("on_short", code) if settings.notifications_enabled else t("off_short", code)
    builder.button(text=t("btn_notif", code, status=notif_status), callback_data=SettingsCallback(action="notifications_toggle"))

    fd_str = t("mon_short", code) if settings.first_day_of_week == 0 else t("sun_short", code)
    builder.button(text=t("btn_first_day", code, day=fd_str), callback_data=SettingsCallback(action="first_day"))

    builder.button(text=t("btn_main_menu", code), callback_data=NavigationCallback(target="main_menu"))
    builder.adjust(1, 1, 1, 2, 1, 1)
    return builder.as_markup()


def get_timezone_picker_keyboard(current_tz: str, lang: str = "uk") -> InlineKeyboardMarkup:
    """Build interactive country/region timezone picker with active checkmark."""
    code = normalize_lang(lang)
    normalized_current = "Europe/Kyiv" if current_tz == "Europe/Kiev" else current_tz
    presets = TIMEZONE_PRESETS_UK if code == "uk" else TIMEZONE_PRESETS
    builder = InlineKeyboardBuilder()

    for label, tz_id in presets:
        is_selected = (normalized_current == tz_id)
        btn_text = f"✅ {label}" if is_selected else label
        builder.button(
            text=btn_text,
            callback_data=SettingsCallback(action="tz_set", value=tz_id),
        )

    builder.button(text=t("btn_tz_custom", code), callback_data=SettingsCallback(action="tz_custom"))
    builder.button(text=t("btn_back_settings", code), callback_data=NavigationCallback(target="settings"))
    builder.adjust(2, 2, 2, 2, 2, 1, 1)
    return builder.as_markup()


def get_quiet_hours_keyboard(settings: UserSettings, lang: str | None = None) -> InlineKeyboardMarkup:
    """Build submenu for configuring quiet hours and delivery behavior."""
    code = normalize_lang(lang or getattr(settings, "language", "uk"))
    builder = InlineKeyboardBuilder()

    toggle_label = t("btn_quiet_off", code) if settings.quiet_hours_enabled else t("btn_quiet_on", code)
    builder.button(text=toggle_label, callback_data=SettingsCallback(action="quiet_toggle"))

    is_delay = (settings.quiet_action == "delay")
    silent_mark = "✅ " if not is_delay else ""
    delay_mark = "✅ " if is_delay else ""
    builder.button(text=f"{silent_mark}{t('btn_quiet_silent', code)}", callback_data=SettingsCallback(action="quiet_action", value="silent"))
    builder.button(text=f"{delay_mark}{t('btn_quiet_delay', code)}", callback_data=SettingsCallback(action="quiet_action", value="delay"))

    current_range = f"{settings.quiet_start or '23:00'}-{settings.quiet_end or '07:00'}"
    for label, rng_code in [("23:00–07:00", "23_07"), ("22:00–08:00", "22_08"), ("00:00–08:00", "00_08")]:
        start_h, end_h = rng_code.split("_")
        match = (current_range == f"{start_h}:00-{end_h}:00")
        prefix = "✅ " if match else ""
        builder.button(text=f"{prefix}{label}", callback_data=SettingsCallback(action="quiet_range", value=rng_code))

    builder.button(text=t("btn_back_settings", code), callback_data=NavigationCallback(target="settings"))
    builder.adjust(1, 2, 3, 1)
    return builder.as_markup()


def get_back_to_menu_keyboard(lang: str = "uk") -> InlineKeyboardMarkup:
    """Simple back button."""
    builder = InlineKeyboardBuilder()
    builder.button(text=t("btn_main_menu", lang), callback_data=NavigationCallback(target="main_menu"))
    return builder.as_markup()
