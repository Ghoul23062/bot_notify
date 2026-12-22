"""Bilingual localization (Ukrainian default 'uk' + Russian 'ru') and modern UI text helpers."""

from typing import Dict

SUPPORTED_LANGUAGES = ("uk", "ru")

STRINGS: Dict[str, Dict[str, str]] = {
    "uk": {
        # Main Menu Buttons (compact for mobile screens — never truncates!)
        "btn_create": "➕ Створити",
        "btn_list": "📋 Нагадування",
        "btn_today": "📅 Сьогодні",
        "btn_recurring": "🔁 Регулярні",
        "btn_settings": "⚙️ Налаштування",
        "btn_help": "❓ Довідка",
        "btn_main_menu": "🏠 Головне меню",
        "btn_open_menu": "🏠 Меню",
        "btn_back_list": "⬅️ До списку",
        "btn_back_settings": "⬅️ До налаштувань",
        "btn_back_notif": "⬅️ Назад",
        "btn_cancel": "❌ Скасувати",
        "btn_prev": "⬅️",
        "btn_next": "➡️",
        "page_fmt": "{cur}/{total}",
        # Reminder Card Buttons
        "btn_edit_text": "✏️ Текст",
        "btn_edit_time": "⏰ Час",
        "btn_delete": "🗑 Видалити",
        "btn_undo_delete": "🗑 Скасувати",
        "btn_done": "✅ Виконано",
        "btn_snooze": "💤 Відкласти",
        "btn_pause": "⏸ Пауза",
        "btn_resume": "▶️ Увімкнути",
        # Snooze & Clarification Buttons
        "snooze_10m": "+10 хв",
        "snooze_30m": "+30 хв",
        "snooze_1h": "+1 год",
        "snooze_3h": "+3 год",
        "snooze_tonight": "Сьогодні 19:00",
        "snooze_tomorrow": "Завтра 09:00",
        "snooze_custom": "✍️ Інший час",
        "clarify_15m": "⏱ +15 хв",
        "clarify_1h": "⏱ +1 год",
        "clarify_tonight": "🌙 Сьогодні 19:00",
        "clarify_tmr_9": "🌅 Завтра 09:00",
        "clarify_custom": "✍️ Вказати свій час",
        # Settings Buttons
        "btn_tz": "🌍 Часовий пояс: {tz}",
        "btn_quiet": "🌙 Тихі години ({status})",
        "btn_time_fmt": "🕐 Формат ({fmt})",
        "btn_notif": "🔔 Сповіщення ({status})",
        "btn_first_day": "📅 Тиждень з: {day}",
        "btn_lang": "🌐 Мова: 🇺🇦 Українська",
        "btn_tz_custom": "✍️ Ввести інше місто / пояс",
        "btn_quiet_off": "🔴 Вимкнути тихі години",
        "btn_quiet_on": "🟢 Увімкнути тихі години",
        "btn_quiet_silent": "🔕 Без звуку",
        "btn_quiet_delay": "🌅 Відкласти на ранок",
        "on_short": "Увімк",
        "off_short": "Вимк",
        "mon_short": "Пн",
        "sun_short": "Нд",
        "mon_full": "Понеділок",
        "sun_full": "Неділя",
        "friend": "друже",
        # Screens
        "start_greeting": (
            "👋 <b>Привіт, {name}!</b>\n\n"
            "Я твій сучасний асистент нагадувань — розумію природну мову <b>текстом і голосом</b> 🎙.\n\n"
            "🌍 <b>Часовий пояс:</b> {tz_display} • <b>{clock}</b>\n"
            "📊 <b>Активних:</b> {active_count} • <b>На сьогодні:</b> {today_count}\n\n"
            "💡 <b>Просто напиши мені в чат:</b>\n"
            "• <i>«24 грудня о 20:00 що 25 числа зустріч о 10 ранку»</i>\n"
            "• <i>«через 20 хвилин вимкнути духовку»</i>\n"
            "• <i>«щодня о 21:00 випити вітаміни»</i>\n"
            "• <i>«по буднях о 08:30 підйом»</i>"
        ),
        "main_menu_title": (
            "🏠 <b>Головне меню</b>\n\n"
            "🕐 Зараз: <b>{clock}</b> ({tz_short})\n"
            "📊 Активних нагадувань: <b>{active_count}</b> (сьогодні: <b>{today_count}</b>)\n\n"
            "<i>Напишіть або наговоріть 🎙 задачу прямо в чат, або оберіть розділ:</i>"
        ),
        "create_prompt": (
            "✍️ <b>Нове нагадування</b>\n\n"
            "Просто напишіть або наговоріть 🎙 звичайною мовою, наприклад:\n"
            "• <i>«Завтра о 15:00 зателефонувати мамі»</i>\n"
            "• <i>«Через півгодини перевірити духовку»</i>\n"
            "• <i>«25 грудня о 10:00 привітати друзів»</i>\n"
            "• <i>«Щодня о 21:00 випити вітаміни»</i>"
        ),
        "help_full": (
            "❓ <b>ДОВІДКА ТА ПРИКЛАДИ</b>\n\n"
            "Бот миттєво створює нагадування з тексту або <b>голосових повідомлень</b> 🎙 (українською та російською).\n\n"
            "<b>Одноразові нагадування:</b>\n"
            "• <i>«через 15 хвилин»</i> / <i>«за годину»</i>\n"
            "• <i>«завтра о 08:30 купити каву»</i>\n"
            "• <i>«у п'ятницю о 19:00 тренування»</i>\n"
            "• <i>«24 грудня о 20:00 підготувати документи»</i>\n"
            "• <i>«25 числа о 10 ранку на Збаразьку 29а»</i>\n\n"
            "<b>Регулярні нагадування:</b>\n"
            "• <i>«щодня о 21:00 випити вітаміни»</i>\n"
            "• <i>«по буднях о 08:30 ранкова кава»</i>\n"
            "• <i>«щосуботи о 12:00 прибирання»</i>\n"
            "• <i>«щомісяця 1 числа о 10:00 оплатити інтернет»</i>\n"
            "• <i>«кожні 2 години пити воду»</i>\n\n"
            "<b>Швидке перенесення:</b>\n"
            "• Напишіть <i>«перенеси на завтра»</i> або <i>«відклади на 19:00»</i>, щоб зсунути останнє нагадування.\n\n"
            "<b>Команди:</b>\n"
            "/start — Головне меню\n"
            "/list — Усі активні нагадування\n"
            "/today — План на сьогодні\n"
            "/repeat — Регулярні задачі\n"
            "/timezone — Змінити часовий пояс\n"
            "/lang — Змінити мову (🇺🇦 / 🇷🇺)\n"
            "/settings — Налаштування"
        ),
        "action_cancelled": "❌ Дію скасовано.",
        "created_card": (
            "✅ <b>Нагадування створено!</b>\n\n"
            "📌 <b>{text}</b>\n"
            "🗓 {when}{countdown}{slot}{rec}"
        ),
        "clarify_question_default": "Коли нагадати?",
        "clarify_card": (
            "❓ <b>{question}</b>\n\n"
            "📌 <b>{text}</b>\n\n"
            "<i>Оберіть швидкий варіант або напишіть час у відповідь:</i>"
        ),
        "clarify_custom_prompt": (
            "✍️ Напишіть час для нагадування «<b>{text}</b>»\n"
            "<i>(наприклад: «завтра о 18:00» або «через 40 хвилин»):</i>"
        ),
        "voice_recognized": "🎙 <i>Розпізнано:</i> «<b>{text}</b>»",
        "voice_failed": "⚠️ Не вдалося розібрати слова на аудіо. Спробуйте записати ще раз чіткіше або напишіть текстом.",
        "voice_no_key": (
            "🎙 <b>Голосове повідомлення отримано!</b>\n\n"
            "Щоб увімкнути розпізнавання голосу, додайте <code>AI_API_KEY</code> або <code>GROQ_API_KEY</code> у налаштуваннях сервера."
        ),
        "voice_error": "⚠️ Помилка під час обробки голосового повідомлення. Спробуйте написати текстом.",
        "edit_text_prompt": "✏️ <b>Поточний текст:</b> {text}\n\nНапишіть новий текст нагадування:",
        "edit_text_done": "✅ <b>Текст оновлено!</b>\n\n📌 <b>{text}</b>\n🗓 {when}",
        "edit_time_prompt": (
            "⏰ <b>Зміна часу:</b> {text}\n\n"
            "Напишіть нову дату або час <i>(наприклад: «завтра о 19:00», «через 2 години» або «10:30»)</i>:"
        ),
        "edit_time_done": "⏰ <b>Час оновлено!</b>\n\n📌 <b>{text}</b>\n🗓 {when}{countdown}",
        "time_parse_failed": "⚠️ Не вдалося розпізнати час. Спробуйте написати, наприклад: <i>«завтра о 15:00»</i> або <i>«через 30 хвилин»</i>.",
        "not_found": "⚠️ Нагадування не знайдено або вже видалено.",
        "context_none": "⚠️ У вас немає активних нагадувань для перенесення.",
        "context_moved": "⏰ Переніс останнє нагадування:\n\n📌 <b>{text}</b>\n🗓 <b>{when}</b>",
        "notification_title": "🔔 <b>НАГАДУВАННЯ</b>",
        "recurring_tag": "🔁 <i>Регулярне</i>",
        "slot_info": "\nℹ️ <i>Час за замовчуванням: {slot}</i>",
        "done_toast": "Виконано! 🎉",
        "done_recurring_card": (
            "✅ <b>Виконано!</b>\n\n"
            "📌 <b>{text}</b>\n"
            "🔁 Наступне: <b>{when}</b>"
        ),
        "done_once_card": "✅ <b>Виконано:</b>\n<s>{text}</s>",
        "snooze_title": "💤 <b>На скільки відкласти?</b>\n\n📌 <b>{text}</b>",
        "snooze_custom_prompt": "✍️ Напишіть, на коли відкласти <i>(наприклад: «через 45 хвилин» або «завтра о 10:00»)</i>:",
        "snooze_toast": "Відкладено!",
        "snooze_done_card": "💤 <b>Відкладено!</b>\n\n📌 <b>{text}</b>\n🗓 Нагадаю: <b>{when}</b>{countdown}",
        "deleted_toast": "Видалено!",
        "deleted_card": "🗑 <b>Нагадування видалено:</b>\n<s>{text}</s>",
        "detail_title": "📌 <b>НАГАДУВАННЯ</b>",
        "detail_paused": "\n⏸ <i>Статус: Призупинено</i>",
        "detail_choose": "<i>Оберіть дію:</i>",
        "list_empty": "📋 <b>Активних нагадувань поки немає.</b>\n\nПросто напишіть або наговоріть 🎙 у чат будь-яку задачу!",
        "list_title": "📋 <b>МОЇ НАГАДУВАННЯ ({total})</b>\n",
        "list_footer": "<i>Натисніть на номер для зміни або видалення:</i>",
        "today_empty": "📅 <b>На сьогодні нагадувань немає!</b>\n\nЧудовий час відпочити або запланувати щось нове.",
        "today_title": "📅 <b>СЬОГОДНІ ({total})</b>\n",
        "recurring_empty": "🔁 <b>Регулярних нагадувань поки немає.</b>\n\nПриклад:\n<i>«Щодня о 21:00 випити вітаміни»</i>",
        "recurring_title": "🔁 <b>РЕГУЛЯРНІ НАГАДУВАННЯ ({total})</b>\n",
        "paused_badge": " <i>[⏸ пауза]</i>",
        "resumed_toast": "▶️ Відновлено!",
        "paused_toast": "⏸ Призупинено!",
        # Settings screens
        "settings_card": (
            "⚙️ <b>НАЛАШТУВАННЯ</b>\n\n"
            "🌐 <b>Мова:</b> 🇺🇦 Українська\n"
            "🌍 <b>Часовий пояс:</b> {tz_display}\n"
            "🕐 <b>Ваш час зараз:</b> {clock}\n"
            "🌙 <b>Тихі години:</b> {quiet_info}\n"
            "⏱ <b>Формат часу:</b> {fmt}\n"
            "🔔 <b>Сповіщення:</b> {notif_info}\n"
            "📅 <b>Перший день тижня:</b> {first_day}\n\n"
            "<i>Оберіть параметр для зміни:</i>"
        ),
        "quiet_disabled": "Вимкнено",
        "quiet_mode_delay_short": "відкласти на ранок",
        "quiet_mode_silent_short": "без звуку",
        "notif_on": "Увімкнені",
        "notif_off": "Вимкнені",
        "tz_picker_card": (
            "🌍 <b>ЧАСОВИЙ ПОЯС</b>\n\n"
            "Поточний пояс: <b>{tz_display}</b>\n"
            "🕐 Місцевий час: <b>{clock}</b>\n\n"
            "<i>Оберіть країну/місто кнопкою або натисніть «Ввести інше місто»:</i>"
        ),
        "tz_custom_prompt": (
            "✍️ <b>Введіть країну, місто або часовий пояс:</b>\n\n"
            "Приклади:\n"
            "• <code>Український</code> / <code>Київ</code> / <code>Львів</code> / <code>Тернопіль</code>\n"
            "• <code>Польський</code> / <code>Варшава</code> / <code>Краків</code>\n"
            "• <code>Берлін</code> / <code>Прага</code> / <code>Лондон</code> / <code>Вільнюс</code>\n"
            "• <code>UTC+2</code> / <code>UTC+1</code> / <code>Europe/Kyiv</code>"
        ),
        "tz_text_only": "⚠️ Будь ласка, надішліть назву міста або країни текстом.",
        "tz_updated": "✅ Часовий пояс встановлено: <b>{tz_display}</b>\n🕐 Місцевий час: <b>{clock}</b>",
        "tz_invalid": (
            "⚠️ Не вдалося розпізнати часовий пояс.\n"
            "Спробуйте написати місто або країну: <code>Київ</code>, <code>Варшава</code>, "
            "<code>Берлін</code>, <code>UTC+2</code> або оберіть кнопкою в /timezone."
        ),
        "quiet_screen": (
            "🌙 <b>ТИХІ ГОДИНИ</b>\n\n"
            "Статус: <b>{status}</b>\n"
            "Період: <b>{range}</b>\n"
            "Режим: <b>{mode}</b>\n\n"
            "<i>Налаштуйте поведінку нічних сповіщень:</i>"
        ),
        "quiet_status_on": "🟢 Увімкнені",
        "quiet_status_off": "🔴 Вимкнені",
        "quiet_mode_delay_long": "🌅 Відкладати сповіщення до ранку",
        "quiet_mode_silent_long": "🔕 Надсилати вчасно, але без звуку",
        "lang_switched_toast": "🇺🇦 Мову змінено на українську!",
    },
    "ru": {
        # Main Menu Buttons (compact for mobile screens)
        "btn_create": "➕ Создать",
        "btn_list": "📋 Напоминания",
        "btn_today": "📅 Сегодня",
        "btn_recurring": "🔁 Регулярные",
        "btn_settings": "⚙️ Настройки",
        "btn_help": "❓ Помощь",
        "btn_main_menu": "🏠 Главное меню",
        "btn_open_menu": "🏠 Меню",
        "btn_back_list": "⬅️ К списку",
        "btn_back_settings": "⬅️ К настройкам",
        "btn_back_notif": "⬅️ Назад",
        "btn_cancel": "❌ Отмена",
        "btn_prev": "⬅️",
        "btn_next": "➡️",
        "page_fmt": "{cur}/{total}",
        # Reminder Card Buttons
        "btn_edit_text": "✏️ Текст",
        "btn_edit_time": "⏰ Время",
        "btn_delete": "🗑 Удалить",
        "btn_undo_delete": "🗑 Отменить",
        "btn_done": "✅ Выполнено",
        "btn_snooze": "💤 Отложить",
        "btn_pause": "⏸ Пауза",
        "btn_resume": "▶️ Включить",
        # Snooze & Clarification Buttons
        "snooze_10m": "+10 мин",
        "snooze_30m": "+30 мин",
        "snooze_1h": "+1 час",
        "snooze_3h": "+3 часа",
        "snooze_tonight": "Сегодня 19:00",
        "snooze_tomorrow": "Завтра 09:00",
        "snooze_custom": "✍️ Другое время",
        "clarify_15m": "⏱ +15 мин",
        "clarify_1h": "⏱ +1 час",
        "clarify_tonight": "🌙 Сегодня 19:00",
        "clarify_tmr_9": "🌅 Завтра 09:00",
        "clarify_custom": "✍️ Указать своё время",
        # Settings Buttons
        "btn_tz": "🌍 Часовой пояс: {tz}",
        "btn_quiet": "🌙 Тихие часы ({status})",
        "btn_time_fmt": "🕐 Формат ({fmt})",
        "btn_notif": "🔔 Уведомления ({status})",
        "btn_first_day": "📅 Неделя с: {day}",
        "btn_lang": "🌐 Язык: 🇷🇺 Русский",
        "btn_tz_custom": "✍️ Ввести другой город / пояс",
        "btn_quiet_off": "🔴 Выключить тихие часы",
        "btn_quiet_on": "🟢 Включить тихие часы",
        "btn_quiet_silent": "🔕 Без звука",
        "btn_quiet_delay": "🌅 Отложить до утра",
        "on_short": "Вкл",
        "off_short": "Выкл",
        "mon_short": "Пн",
        "sun_short": "Вс",
        "mon_full": "Понедельник",
        "sun_full": "Воскресенье",
        "friend": "друг",
        # Screens
        "start_greeting": (
            "👋 <b>Привет, {name}!</b>\n\n"
            "Я твой современный ассистент напоминаний — понимаю естественную речь <b>текстом и голосом</b> 🎙.\n\n"
            "🌍 <b>Часовой пояс:</b> {tz_display} • <b>{clock}</b>\n"
            "📊 <b>Активных:</b> {active_count} • <b>На сегодня:</b> {today_count}\n\n"
            "💡 <b>Просто напиши мне в чат:</b>\n"
            "• <i>«24 декабря в 20:00 что 25 числа встреча в 10 утра»</i>\n"
            "• <i>«через 20 минут выключить духовку»</i>\n"
            "• <i>«каждый день в 21:00 пить витамины»</i>\n"
            "• <i>«по будням в 08:30 подъём»</i>"
        ),
        "main_menu_title": (
            "🏠 <b>Главное меню</b>\n\n"
            "🕐 Сейчас: <b>{clock}</b> ({tz_short})\n"
            "📊 Активных напоминаний: <b>{active_count}</b> (сегодня: <b>{today_count}</b>)\n\n"
            "<i>Напишите или наговорите 🎙 задачу прямо в чат, или выберите раздел:</i>"
        ),
        "create_prompt": (
            "✍️ <b>Новое напоминание</b>\n\n"
            "Просто напишите или наговорите 🎙 обычным языком, например:\n"
            "• <i>«Завтра в 15:00 позвонить маме»</i>\n"
            "• <i>«Через полчаса проверить духовку»</i>\n"
            "• <i>«25 декабря в 10:00 поздравить друзей»</i>\n"
            "• <i>«Каждый день в 21:00 пить витамины»</i>"
        ),
        "help_full": (
            "❓ <b>СПРАВКА И ПРИМЕРЫ</b>\n\n"
            "Бот мгновенно создаёт напоминания из текста или <b>голосовых сообщений</b> 🎙 (на украинском и русском).\n\n"
            "<b>Разовые напоминания:</b>\n"
            "• <i>«через 15 минут»</i> / <i>«через час»</i>\n"
            "• <i>«завтра в 08:30 купить кофе»</i>\n"
            "• <i>«в пятницу в 19:00 тренировка»</i>\n"
            "• <i>«24 декабря в 20:00 подготовить документы»</i>\n\n"
            "<b>Регулярные напоминания:</b>\n"
            "• <i>«каждый день в 21:00 пить витамины»</i>\n"
            "• <i>«по будням в 08:30 утренний кофе»</i>\n"
            "• <i>«каждую субботу в 12:00 уборка»</i>\n"
            "• <i>«каждое 1 число в 10:00 оплатить интернет»</i>\n"
            "• <i>«каждые 2 часа пить воду»</i>\n\n"
            "<b>Быстрый перенос:</b>\n"
            "• Напишите <i>«перенеси на завтра»</i> или <i>«отложи на 19:00»</i>, чтобы сдвинуть последнее напоминание.\n\n"
            "<b>Команди:</b>\n"
            "/start — Главное меню\n"
            "/list — Все активные напоминания\n"
            "/today — План на сегодня\n"
            "/repeat — Регулярные задачи\n"
            "/timezone — Сменить часовой пояс\n"
            "/lang — Сменить язык (🇺🇦 / 🇷🇺)\n"
            "/settings — Настройки"
        ),
        "action_cancelled": "❌ Действие отменено.",
        "created_card": (
            "✅ <b>Напоминание создано!</b>\n\n"
            "📌 <b>{text}</b>\n"
            "🗓 {when}{countdown}{slot}{rec}"
        ),
        "clarify_question_default": "Когда напомнить?",
        "clarify_card": (
            "❓ <b>{question}</b>\n\n"
            "📌 <b>{text}</b>\n\n"
            "<i>Выберите быстрый вариант или напишите время в ответ:</i>"
        ),
        "clarify_custom_prompt": (
            "✍️ Напишите время для напоминания «<b>{text}</b>»\n"
            "<i>(например: «завтра в 18:00» или «через 40 минут»):</i>"
        ),
        "voice_recognized": "🎙 <i>Распознано:</i> «<b>{text}</b>»",
        "voice_failed": "⚠️ Не удалось разобрать слова на аудио. Попробуйте записать ещё раз чётче или напишите текстом.",
        "voice_no_key": (
            "🎙 <b>Голосовое сообщение получено!</b>\n\n"
            "Для включения распознавания голоса добавьте <code>AI_API_KEY</code> или <code>GROQ_API_KEY</code> в настройках сервера."
        ),
        "voice_error": "⚠️ Ошибка при обработке голосового сообщения. Попробуйте написать текстом.",
        "edit_text_prompt": "✏️ <b>Текущий текст:</b> {text}\n\nНапишите новый текст напоминания:",
        "edit_text_done": "✅ <b>Текст обновлён!</b>\n\n📌 <b>{text}</b>\n🗓 {when}",
        "edit_time_prompt": (
            "⏰ <b>Изменение времени:</b> {text}\n\n"
            "Напишите новую дату или время <i>(например: «завтра в 19:00», «через 2 часа» или «10:30»)</i>:"
        ),
        "edit_time_done": "⏰ <b>Время обновлено!</b>\n\n📌 <b>{text}</b>\n🗓 {when}{countdown}",
        "time_parse_failed": "⚠️ Не удалось распознать время. Попробуйте написать, например: <i>«завтра в 15:00»</i> или <i>«через 30 минут»</i>.",
        "not_found": "⚠️ Напоминание не найдено или уже удалено.",
        "context_none": "⚠️ У вас нет активных напоминаний для переноса.",
        "context_moved": "⏰ Перенёс последнее напоминание:\n\n📌 <b>{text}</b>\n🗓 <b>{when}</b>",
        "notification_title": "🔔 <b>НАПОМИНАНИЕ</b>",
        "recurring_tag": "🔁 <i>Регулярное</i>",
        "slot_info": "\nℹ️ <i>Время по умолчанию: {slot}</i>",
        "done_toast": "Выполнено! 🎉",
        "done_recurring_card": (
            "✅ <b>Выполнено!</b>\n\n"
            "📌 <b>{text}</b>\n"
            "🔁 Следующее: <b>{when}</b>"
        ),
        "done_once_card": "✅ <b>Выполнено:</b>\n<s>{text}</s>",
        "snooze_title": "💤 <b>На сколько отложить?</b>\n\n📌 <b>{text}</b>",
        "snooze_custom_prompt": "✍️ Напишите, на когда отложить <i>(например: «через 45 минут» или «завтра в 10:00»)</i>:",
        "snooze_toast": "Отложено!",
        "snooze_done_card": "💤 <b>Отложено!</b>\n\n📌 <b>{text}</b>\n🗓 Напомню: <b>{when}</b>{countdown}",
        "deleted_toast": "Удалено!",
        "deleted_card": "🗑 <b>Напоминание удалено:</b>\n<s>{text}</s>",
        "detail_title": "📌 <b>НАПОМИНАНИЕ</b>",
        "detail_paused": "\n⏸ <i>Статус: Приостановлено</i>",
        "detail_choose": "<i>Выберите действие:</i>",
        "list_empty": "📋 <b>Активных напоминаний пока нет.</b>\n\nПросто напишите или наговорите 🎙 в чат любую задачу!",
        "list_title": "📋 <b>МОИ НАПОМИНАНИЯ ({total})</b>\n",
        "list_footer": "<i>Нажмите на номер для изменения или удаления:</i>",
        "today_empty": "📅 <b>На сегодня напоминаний нет!</b>\n\nОтличный повод отдохнуть или запланировать новое.",
        "today_title": "📅 <b>СЕГОДНЯ ({total})</b>\n",
        "recurring_empty": "🔁 <b>Регулярных напоминаний пока нет.</b>\n\nПример:\n<i>«Каждый день в 21:00 пить витамины»</i>",
        "recurring_title": "🔁 <b>РЕГУЛЯРНЫЕ НАПОМИНАНИЯ ({total})</b>\n",
        "paused_badge": " <i>[⏸ пауза]</i>",
        "resumed_toast": "▶️ Возобновлено!",
        "paused_toast": "⏸ Приостановлено!",
        # Settings screens
        "settings_card": (
            "⚙️ <b>НАСТРОЙКИ</b>\n\n"
            "🌐 <b>Язык:</b> 🇷🇺 Русский\n"
            "🌍 <b>Часовой пояс:</b> {tz_display}\n"
            "🕐 <b>Ваше время сейчас:</b> {clock}\n"
            "🌙 <b>Тихие часы:</b> {quiet_info}\n"
            "⏱ <b>Формат времени:</b> {fmt}\n"
            "🔔 <b>Уведомления:</b> {notif_info}\n"
            "📅 <b>Первый день недели:</b> {first_day}\n\n"
            "<i>Выберите параметр для изменения:</i>"
        ),
        "quiet_disabled": "Выключено",
        "quiet_mode_delay_short": "отложить до утра",
        "quiet_mode_silent_short": "без звука",
        "notif_on": "Включены",
        "notif_off": "Выключены",
        "tz_picker_card": (
            "🌍 <b>ЧАСОВОЙ ПОЯС</b>\n\n"
            "Текущий пояс: <b>{tz_display}</b>\n"
            "🕐 Местное время: <b>{clock}</b>\n\n"
            "<i>Выберите страну/город кнопкой или нажмите «Ввести другой город»:</i>"
        ),
        "tz_custom_prompt": (
            "✍️ <b>Введите страну, город или часовой пояс:</b>\n\n"
            "Примеры:\n"
            "• <code>Украинское</code> / <code>Киев</code> / <code>Львов</code>\n"
            "• <code>Польское</code> / <code>Варшава</code> / <code>Краков</code>\n"
            "• <code>Берлин</code> / <code>Прага</code> / <code>Лондон</code> / <code>Вильнюс</code>\n"
            "• <code>UTC+2</code> / <code>UTC+1</code> / <code>Europe/Kyiv</code>"
        ),
        "tz_text_only": "⚠️ Пожалуйста, отправьте название города или страны текстом.",
        "tz_updated": "✅ Часовой пояс установлен: <b>{tz_display}</b>\n🕐 Местное время: <b>{clock}</b>",
        "tz_invalid": (
            "⚠️ Не удалось распознать часовой пояс.\n"
            "Попробуйте написать город или страну: <code>Киев</code>, <code>Варшава</code>, "
            "<code>Берлин</code>, <code>UTC+2</code> или выберите кнопкой в /timezone."
        ),
        "quiet_screen": (
            "🌙 <b>ТИХИЕ ЧАСЫ</b>\n\n"
            "Статус: <b>{status}</b>\n"
            "Период: <b>{range}</b>\n"
            "Режим: <b>{mode}</b>\n\n"
            "<i>Настройте поведение ночных уведомлений:</i>"
        ),
        "quiet_status_on": "🟢 Включены",
        "quiet_status_off": "🔴 Выключены",
        "quiet_mode_delay_long": "🌅 Откладывать уведомления до утра",
        "quiet_mode_silent_long": "🔕 Доставлять вовремя, но без звука",
        "lang_switched_toast": "🇷🇺 Язык изменён на русский!",
    },
}


def normalize_lang(lang: str | None) -> str:
    """Normalize language code to 'uk' or 'ru', defaulting to 'uk'."""
    if lang and lang.lower().startswith("ru"):
        return "ru"
    return "uk"


def t(key: str, lang: str | None = "uk", **kwargs) -> str:
    """Translate string key into 'uk' or 'ru' and format placeholders."""
    code = normalize_lang(lang)
    template = STRINGS.get(code, STRINGS["uk"]).get(key) or STRINGS["uk"].get(key, key)
    if kwargs:
        return template.format(**kwargs)
    return template
