/* Interactive Telegram Mini App Logic for bot_notify (Bilingual uk / ru) */

(() => {
  const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
  const initData = tg ? tg.initData || "" : "";

  const UI_STRINGS = {
    uk: {
      sub: "Розумний планер",
      hi: (n) => `Привіт, ${n} 👋`,
      heroTitle: "План на сьогодні",
      heroNoTasks: "На сьогодні задач немає — відпочивайте ✨",
      heroAllClear: "Усі задачі на сьогодні виконано! 🎉",
      heroRemaining: (n) => `Залишилось на сьогодні: ${n}`,
      kpiToday: "залишилось",
      kpiDone: "виконано",
      kpiActive: "усього",
      smartPh: "Напишіть: «24 грудня о 20:00 зустріч»…",
      previewFound: (w, cd, rec) => `✨ ${w}${cd ? ` • ${cd}` : ""}${rec ? ` • 🔁 ${rec}` : ""}`,
      calendar: "Календар (14 днів)",
      clearDate: "Усі дати",
      allDatesPill: "Усі",
      weekdaysShort: ["Нд", "Пн", "Вт", "Ср", "Чт", "Пт", "Сб"],
      weekdaysMoFirst: ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Нд"],
      tabAll: "Усі",
      tabToday: "Сьогодні",
      tabRecurring: "Регулярні",
      tabCompleted: "Виконані",
      searchPh: "Пошук нагадувань…",
      navTasks: "Задачі",
      navSettings: "Налаштування",
      emptyTitle: "Поки що порожньо",
      emptySub: "Створіть нагадування у рядку вище або натисніть «+»",
      emptyAddBtn: "➕ Створити нагадування",
      snooze10: "💤 +10 хв",
      snooze1h: "+1 год",
      snoozeTmr: "Завтра",
      editBtn: "✏️ Змінити",
      pauseBtn: "⏸ Пауза",
      resumeBtn: "▶️ Увімк.",
      pausedTag: "⏸ На паузі",
      snoozedTag: "💤 Відкладено",
      overdueTag: "⚡ Прострочено",
      doneTodayTag: "✅ Виконано сьогодні",
      newTitle: "Нове нагадування",
      editTitle: "Редагувати нагадування",
      lblText: "Про що нагадати?",
      textPh: "Наприклад: Випити вітаміни…",
      presetTonight: "Сьогодні 19:00",
      presetTmr9: "Завтра 09:00",
      lblDate: "Дата",
      lblTime: "Час",
      lblRec: "Повторення",
      recNone: "Одноразово",
      recDaily: "Щодня",
      recWorkdays: "По буднях",
      recWeekends: "Вихідні",
      recWeekly: "Дні тижня",
      recMonthly: "Щомісяця",
      recHours: "Кожні N год",
      lblMonthDay: "Число місяця (1–31):",
      lblHours: "Інтервал у годинах:",
      saveNew: "Створити нагадування",
      saveEdit: "Зберегти зміни",
      setLang: "🌐 Мова інтерфейсу",
      setTz: "🌍 Часовий пояс",
      setTzCur: (d, c) => `Активний: ${d} • Зараз ${c}`,
      customTzPh: "Місто або пояс (Тернопіль, Краків, UTC+2)…",
      setQuiet: "🌙 Тихі години",
      setQuietSub: "Нічний режим доставки сповіщень",
      qFrom: "Початок",
      qTo: "Кінець",
      qSilent: "🔕 Без звуку",
      qDelay: "🌅 На ранок",
      setNotif: "🔔 Сповіщення в Telegram",
      setNotifSub: "Надсилати пуш-нагадування від бота",
      setFmt: "🕐 Формат часу",
      toastCreated: "✅ Нагадування створено!",
      toastSaved: "✅ Зміни збережено!",
      toastDone: "🎉 Виконано!",
      toastRestored: "↩️ Повернуто в активні",
      toastSnoozed: "💤 Відкладено!",
      toastDeleted: "🗑 Видалено",
      toastSettings: "⚙️ Налаштування оновлено",
      toastTzErr: "⚠️ Часовий пояс не розпізнано",
    },
    ru: {
      sub: "Умный планер",
      hi: (n) => `Привет, ${n} 👋`,
      heroTitle: "План на сегодня",
      heroNoTasks: "На сегодня задач нет — отдыхайте ✨",
      heroAllClear: "Все задачи на сегодня выполнены! 🎉",
      heroRemaining: (n) => `Осталось на сегодня: ${n}`,
      kpiToday: "осталось",
      kpiDone: "выполнено",
      kpiActive: "всего",
      smartPh: "Напишите: «24 декабря в 20:00 встреча»…",
      previewFound: (w, cd, rec) => `✨ ${w}${cd ? ` • ${cd}` : ""}${rec ? ` • 🔁 ${rec}` : ""}`,
      calendar: "Календарь (14 дней)",
      clearDate: "Все даты",
      allDatesPill: "Все",
      weekdaysShort: ["Вс", "Пн", "Вт", "Ср", "Чт", "Пт", "Сб"],
      weekdaysMoFirst: ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"],
      tabAll: "Все",
      tabToday: "Сегодня",
      tabRecurring: "Регулярные",
      tabCompleted: "Выполненные",
      searchPh: "Поиск напоминаний…",
      navTasks: "Задачи",
      navSettings: "Настройки",
      emptyTitle: "Пока пусто",
      emptySub: "Создайте напоминание в строке выше или нажмите «+»",
      emptyAddBtn: "➕ Создать напоминание",
      snooze10: "💤 +10 мин",
      snooze1h: "+1 час",
      snoozeTmr: "Завтра",
      editBtn: "✏️ Изменить",
      pauseBtn: "⏸ Пауза",
      resumeBtn: "▶️ Вкл.",
      pausedTag: "⏸ На паузе",
      snoozedTag: "💤 Отложено",
      overdueTag: "⚡ Просрочено",
      doneTodayTag: "✅ Выполнено сегодня",
      newTitle: "Новое напоминание",
      editTitle: "Редактировать напоминание",
      lblText: "О чём напомнить?",
      textPh: "Например: Выпить витамины…",
      presetTonight: "Сегодня 19:00",
      presetTmr9: "Завтра 09:00",
      lblDate: "Дата",
      lblTime: "Время",
      lblRec: "Повторение",
      recNone: "Разово",
      recDaily: "Каждый день",
      recWorkdays: "По будням",
      recWeekends: "Выходные",
      recWeekly: "Дни недели",
      recMonthly: "Ежемесячно",
      recHours: "Каждые N ч",
      lblMonthDay: "Число месяца (1–31):",
      lblHours: "Интервал в часах:",
      saveNew: "Создать напоминание",
      saveEdit: "Сохранить изменения",
      setLang: "🌐 Язык интерфейса",
      setTz: "🌍 Часовой пояс",
      setTzCur: (d, c) => `Активный: ${d} • Сейчас ${c}`,
      customTzPh: "Город или пояс (Киев, Варшава, UTC+2)…",
      setQuiet: "🌙 Тихие часы",
      setQuietSub: "Ночной режим доставки уведомлений",
      qFrom: "Начало",
      qTo: "Конец",
      qSilent: "🔕 Без звука",
      qDelay: "🌅 На утро",
      setNotif: "🔔 Уведомления в Telegram",
      setNotifSub: "Присылать пуш-напоминания от бота",
      setFmt: "🕐 Формат времени",
      toastCreated: "✅ Напоминание создано!",
      toastSaved: "✅ Изменения сохранены!",
      toastDone: "🎉 Выполнено!",
      toastRestored: "↩️ Возвращено в активные",
      toastSnoozed: "💤 Отложено!",
      toastDeleted: "🗑 Удалено",
      toastSettings: "⚙️ Настройки обновлены",
      toastTzErr: "⚠️ Часовой пояс не распознан",
    },
  };

  // App State
  let appState = null;
  let activeTab = "all"; // 'all' | 'today' | 'recurring' | 'completed'
  let selectedDateFilter = null; // 'YYYY-MM-DD' or null
  let searchQuery = "";
  let expandedCardId = null;
  let editingReminderId = null;
  let selectedRecType = "none";
  let selectedWeekdays = new Set(["MO"]);
  let previewTimer = null;
  let toastTimer = null;

  const $ = (id) => document.getElementById(id);

  function haptic(kind = "light") {
    try {
      if (!tg || !tg.HapticFeedback) return;
      if (kind === "success" || kind === "error" || kind === "warning") {
        tg.HapticFeedback.notificationOccurred(kind);
      } else if (kind === "select") {
        tg.HapticFeedback.selectionChanged();
      } else {
        tg.HapticFeedback.impactOccurred(kind);
      }
    } catch (_) {}
  }

  function L() {
    const code = appState && appState.settings && appState.settings.language === "ru" ? "ru" : "uk";
    return UI_STRINGS[code];
  }

  function showToast(msg) {
    const el = $("toast");
    el.textContent = msg;
    el.classList.remove("hidden");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.add("hidden"), 2300);
  }

  function applyTelegramTheme() {
    if (tg) {
      tg.ready();
      tg.expand();
      const scheme = tg.colorScheme === "light" ? "light" : "dark";
      document.documentElement.setAttribute("data-theme", scheme);
      try {
        tg.setHeaderColor(scheme === "light" ? "#f2f5fb" : "#0b0e17");
        tg.setBackgroundColor(scheme === "light" ? "#f2f5fb" : "#0b0e17");
      } catch (_) {}
    } else {
      const prefersLight = window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches;
      document.documentElement.setAttribute("data-theme", prefersLight ? "light" : "dark");
    }
  }

  async function apiCall(path, method = "GET", body = null) {
    const opts = {
      method,
      headers: {
        "X-Telegram-Init-Data": initData,
      },
    };
    if (body !== null) {
      opts.headers["Content-Type"] = "application/json";
      opts.body = JSON.stringify(body);
    }
    const res = await fetch(path, opts);
    const data = await res.json().catch(() => ({ ok: false }));
    if (!res.ok || !data.ok) {
      throw new Error(data.error || `HTTP ${res.status}`);
    }
    return data;
  }

  // --- Rendering ---

  function renderAll() {
    if (!appState) return;
    const s = L();
    const st = appState.stats;
    const cfg = appState.settings;
    const clk = appState.clock;

    // Header (compact city pill so it never wraps onto 2 lines)
    $("greetingSub").textContent = s.sub;
    $("greetingTitle").textContent = s.hi(appState.user.first_name);
    $("tzPillLabel").textContent = cfg.timezone_short.replace(/\s*\([^)]*\)/, "");
    $("tzPillClock").textContent = clk.now_time_display;

    // Progress Ring (0% when no tasks today; 100% only when today's tasks > 0 and all done)
    const totalToday = st.today_total_count;
    const doneToday = st.completed_today_count;
    const pct = totalToday === 0 ? 0 : Math.min(100, Math.round((doneToday / totalToday) * 100));
    const circumference = 194.78;
    const offset = circumference - (pct / 100) * circumference;
    $("progressArc").style.strokeDashoffset = String(offset);
    $("ringPercent").textContent = `${pct}%`;

    $("heroHeadline").textContent = s.heroTitle;
    if (totalToday === 0) {
      $("heroSubtitle").textContent = s.heroNoTasks;
    } else if (st.today_remaining_count === 0) {
      $("heroSubtitle").textContent = s.heroAllClear;
    } else {
      $("heroSubtitle").textContent = s.heroRemaining(st.today_remaining_count);
    }

    $("kpiToday").textContent = String(st.today_remaining_count);
    $("kpiTodayLbl").textContent = s.kpiToday;
    $("kpiDone").textContent = String(st.completed_today_count);
    $("kpiDoneLbl").textContent = s.kpiDone;
    $("kpiActive").textContent = String(st.active_count);
    $("kpiActiveLbl").textContent = s.kpiActive;

    // Smart Bar & Tabs & Nav labels
    $("smartInput").placeholder = s.smartPh;
    $("calendarTitle").textContent = s.calendar;
    $("clearDateFilterBtn").textContent = s.clearDate;
    $("clearDateFilterBtn").classList.toggle("hidden", !selectedDateFilter);

    $("tabAllLbl").textContent = s.tabAll;
    $("tabTodayLbl").textContent = s.tabToday;
    $("tabRecurringLbl").textContent = s.tabRecurring;
    $("tabCompletedLbl").textContent = s.tabCompleted;

    $("badgeAll").textContent = String(st.active_count);
    $("badgeToday").textContent = String(st.today_remaining_count);
    $("badgeRecurring").textContent = String(st.recurring_count);
    $("badgeCompleted").textContent = String(st.completed_recent_count);

    document.querySelectorAll(".tab-chip").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.tab === activeTab);
    });

    $("searchInput").placeholder = s.searchPh;
    $("navTasksLbl").textContent = s.navTasks;
    $("navSettingsLbl").textContent = s.navSettings;

    // Sheet static labels
    $("lblRemText").textContent = s.lblText;
    $("remTextInput").placeholder = s.textPh;
    $("presetTonight").textContent = s.presetTonight;
    $("presetTmr9").textContent = s.presetTmr9;
    $("lblRemDate").textContent = s.lblDate;
    $("lblRemTime").textContent = s.lblTime;
    $("lblRecurrence").textContent = s.lblRec;
    $("recNone").textContent = s.recNone;
    $("recDaily").textContent = s.recDaily;
    $("recWorkdays").textContent = s.recWorkdays;
    $("recWeekends").textContent = s.recWeekends;
    $("recWeekly").textContent = s.recWeekly;
    $("recMonthly").textContent = s.recMonthly;
    $("recHours").textContent = s.recHours;
    $("lblMonthDay").textContent = s.lblMonthDay;
    $("lblIntervalHours").textContent = s.lblHours;

    const wdBtns = document.querySelectorAll("#weekdayPicker .wd-btn");
    wdBtns.forEach((b, i) => {
      b.textContent = s.weekdaysMoFirst[i];
    });

    renderDateStrip();
    renderRemindersList();
    renderSettings();
  }

  function renderDateStrip() {
    const s = L();
    const strip = $("dateStrip");
    strip.replaceChildren();

    const dateCounts = new Map();
    for (const r of appState.reminders) {
      if (r.status === "ACTIVE" || r.status === "SNOOZED") {
        dateCounts.set(r.due_date, (dateCounts.get(r.due_date) || 0) + 1);
      }
    }

    // "All" pill
    const allPill = document.createElement("button");
    allPill.type = "button";
    allPill.className = `date-pill${selectedDateFilter === null ? " active" : ""}`;
    const allWd = document.createElement("span");
    allWd.className = "dp-wd";
    allWd.textContent = "📅";
    const allNum = document.createElement("span");
    allNum.className = "dp-num";
    allNum.textContent = s.allDatesPill;
    const allDot = document.createElement("span");
    allDot.className = "dp-dot";
    allPill.append(allWd, allNum, allDot);
    allPill.addEventListener("click", () => {
      haptic("select");
      selectedDateFilter = null;
      renderAll();
    });
    strip.appendChild(allPill);

    const [y, m, d] = appState.clock.now_date.split("-").map(Number);
    const baseDate = new Date(y, m - 1, d);

    for (let i = 0; i < 14; i++) {
      const cur = new Date(baseDate);
      cur.setDate(baseDate.getDate() + i);
      const iso = `${cur.getFullYear()}-${String(cur.getMonth() + 1).padStart(2, "0")}-${String(cur.getDate()).padStart(2, "0")}`;
      const count = dateCounts.get(iso) || 0;

      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `date-pill${count > 0 ? " has-items" : ""}${selectedDateFilter === iso ? " active" : ""}`;

      const wdSpan = document.createElement("span");
      wdSpan.className = "dp-wd";
      wdSpan.textContent = s.weekdaysShort[cur.getDay()];

      const numSpan = document.createElement("span");
      numSpan.className = "dp-num";
      numSpan.textContent = String(cur.getDate());

      const dotSpan = document.createElement("span");
      dotSpan.className = "dp-dot";

      btn.append(wdSpan, numSpan, dotSpan);
      btn.addEventListener("click", () => {
        haptic("select");
        selectedDateFilter = selectedDateFilter === iso ? null : iso;
        if (selectedDateFilter && activeTab === "completed") {
          activeTab = "all";
        }
        renderAll();
      });
      strip.appendChild(btn);
    }
  }

  function getFilteredReminders() {
    let source;
    if (activeTab === "completed") {
      const recDoneToday = appState.reminders.filter((r) => r.completed_today);
      source = [...recDoneToday, ...appState.completed_reminders];
    } else {
      source = appState.reminders;
    }

    if (activeTab === "today") {
      source = source.filter((r) => r.is_today && (r.status === "ACTIVE" || r.status === "SNOOZED"));
    } else if (activeTab === "recurring") {
      source = source.filter((r) => r.is_recurring);
    } else if (activeTab === "all") {
      source = source.filter((r) => r.status !== "COMPLETED");
    }

    if (selectedDateFilter && activeTab !== "completed") {
      source = source.filter((r) => r.due_date === selectedDateFilter);
    }

    if (searchQuery) {
      const q = searchQuery.toLowerCase();
      source = source.filter((r) => r.text.toLowerCase().includes(q));
    }

    return source;
  }

  function renderRemindersList() {
    const s = L();
    const container = $("remindersList");
    container.replaceChildren();

    const items = getFilteredReminders();
    if (items.length === 0) {
      const box = document.createElement("div");
      box.className = "empty-box";
      const em = document.createElement("div");
      em.className = "empty-emoji";
      em.textContent = activeTab === "completed" ? "🏆" : "✨";
      const h3 = document.createElement("h3");
      h3.textContent = s.emptyTitle;
      const p = document.createElement("p");
      p.textContent = s.emptySub;
      const addBtn = document.createElement("button");
      addBtn.type = "button";
      addBtn.className = "btn-primary";
      addBtn.textContent = s.emptyAddBtn;
      addBtn.addEventListener("click", () => openEditor(null));
      box.append(em, h3, p, addBtn);
      container.appendChild(box);
      return;
    }

    for (const r of items) {
      const isOneTimeCompleted = r.status === "COMPLETED";
      const isChecked = isOneTimeCompleted || Boolean(r.completed_today);
      const isPaused = r.status === "PAUSED";
      const card = document.createElement("div");
      card.className = [
        "rem-card",
        isOneTimeCompleted ? "is-completed" : "",
        isPaused ? "is-paused" : "",
        r.is_urgent && !isChecked ? "is-urgent" : "",
      ]
        .filter(Boolean)
        .join(" ");

      const mainRow = document.createElement("div");
      mainRow.className = "rem-main-row";

      // Check Button (toggles complete / undo for both one-time and recurring tasks!)
      const checkBtn = document.createElement("button");
      checkBtn.type = "button";
      checkBtn.className = `check-btn${isChecked ? " checked" : ""}`;
      checkBtn.innerHTML = `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>`;
      checkBtn.addEventListener("click", async (e) => {
        e.stopPropagation();
        haptic("success");
        checkBtn.classList.toggle("checked");
        try {
          const res = await apiCall(`/api/reminders/${r.id}/complete`, "POST");
          appState = res.state;
          showToast(isChecked ? L().toastRestored : L().toastDone);
          renderAll();
        } catch (_) {}
      });

      // Body
      const body = document.createElement("div");
      body.className = "rem-body";
      body.addEventListener("click", () => {
        haptic("select");
        expandedCardId = expandedCardId === r.id ? null : r.id;
        renderRemindersList();
      });

      const title = document.createElement("p");
      title.className = "rem-title";
      title.textContent = r.text;

      const meta = document.createElement("div");
      meta.className = "rem-meta";

      const whenSpan = document.createElement("span");
      whenSpan.textContent = `🗓 ${r.when_label}`;
      meta.appendChild(whenSpan);

      if (r.completed_today && r.is_recurring) {
        const donePill = document.createElement("span");
        donePill.className = "meta-pill recurring";
        donePill.textContent = s.doneTodayTag;
        meta.appendChild(donePill);
      } else if (r.countdown && !isOneTimeCompleted && !isPaused) {
        const cdPill = document.createElement("span");
        cdPill.className = `meta-pill ${r.is_urgent ? "urgent" : "countdown"}`;
        cdPill.textContent = `⏳ ${r.countdown}`;
        meta.appendChild(cdPill);
      } else if (r.is_overdue && !isOneTimeCompleted) {
        const ovPill = document.createElement("span");
        ovPill.className = "meta-pill overdue";
        ovPill.textContent = s.overdueTag;
        meta.appendChild(ovPill);
      }

      if (r.is_recurring) {
        const recPill = document.createElement("span");
        recPill.className = "meta-pill recurring";
        recPill.textContent = `🔁 ${r.recurrence_label}`;
        meta.appendChild(recPill);
      }

      if (isPaused) {
        const pPill = document.createElement("span");
        pPill.className = "meta-pill urgent";
        pPill.textContent = s.pausedTag;
        meta.appendChild(pPill);
      } else if (r.status === "SNOOZED") {
        const snPill = document.createElement("span");
        snPill.className = "meta-pill";
        snPill.textContent = s.snoozedTag;
        meta.appendChild(snPill);
      }

      body.append(title, meta);
      mainRow.append(checkBtn, body);
      card.appendChild(mainRow);

      // Action bar (always shown on expanded card, or compactly on tap)
      if (expandedCardId === r.id) {
        const actBar = document.createElement("div");
        actBar.className = "rem-actions-bar";

        const snoozeGrp = document.createElement("div");
        snoozeGrp.className = "snooze-mini-group";

        if (!isOneTimeCompleted) {
          for (const [lbl, preset] of [
            [s.snooze10, "+10m"],
            [s.snooze1h, "+1h"],
            [s.snoozeTmr, "tomorrow"],
          ]) {
            const sb = document.createElement("button");
            sb.type = "button";
            sb.className = "mini-btn";
            sb.textContent = lbl;
            sb.addEventListener("click", async () => {
              haptic("light");
              const res = await apiCall(`/api/reminders/${r.id}/snooze`, "POST", { preset });
              appState = res.state;
              showToast(L().toastSnoozed);
              renderAll();
            });
            snoozeGrp.appendChild(sb);
          }
        }

        const manageGrp = document.createElement("div");
        manageGrp.className = "manage-mini-group";

        if (!isOneTimeCompleted) {
          const editBtn = document.createElement("button");
          editBtn.type = "button";
          editBtn.className = "mini-btn";
          editBtn.textContent = s.editBtn;
          editBtn.addEventListener("click", () => openEditor(r));
          manageGrp.appendChild(editBtn);
        }

        if (r.is_recurring && !isOneTimeCompleted) {
          const pauseBtn = document.createElement("button");
          pauseBtn.type = "button";
          pauseBtn.className = "mini-btn";
          pauseBtn.textContent = isPaused ? s.resumeBtn : s.pauseBtn;
          pauseBtn.addEventListener("click", async () => {
            haptic("light");
            const res = await apiCall(`/api/reminders/${r.id}`, "PATCH", { toggle_pause: true });
            appState = res.state;
            renderAll();
          });
          manageGrp.appendChild(pauseBtn);
        }

        const delBtn = document.createElement("button");
        delBtn.type = "button";
        delBtn.className = "mini-btn danger";
        delBtn.textContent = "🗑";
        delBtn.addEventListener("click", async () => {
          haptic("warning");
          const res = await apiCall(`/api/reminders/${r.id}`, "DELETE");
          appState = res.state;
          showToast(L().toastDeleted);
          renderAll();
        });
        manageGrp.appendChild(delBtn);

        actBar.append(snoozeGrp, manageGrp);
        card.appendChild(actBar);
      }

      container.appendChild(card);
    }
  }

  function renderSettings() {
    const s = L();
    const cfg = appState.settings;
    const clk = appState.clock;

    $("setLangHeading").textContent = s.setLang;
    $("langUkBtn").classList.toggle("active", cfg.language === "uk");
    $("langRuBtn").classList.toggle("active", cfg.language === "ru");

    $("setTzHeading").textContent = s.setTz;
    $("setTzCurrent").textContent = s.setTzCur(cfg.timezone_display, clk.now_time_display);
    $("customTzInput").placeholder = s.customTzPh;

    const tzGrid = $("tzGrid");
    tzGrid.replaceChildren();
    for (const item of appState.timezone_presets) {
      const b = document.createElement("button");
      b.type = "button";
      const isAct = cfg.timezone === item.id;
      b.className = `tz-choice-btn${isAct ? " active" : ""}`;
      b.textContent = isAct ? `✅ ${item.label}` : item.label;
      b.addEventListener("click", () => updateSettings({ timezone: item.id }));
      tzGrid.appendChild(b);
    }

    $("setQuietHeading").textContent = s.setQuiet;
    $("setQuietSub").textContent = s.setQuietSub;
    $("quietToggle").checked = cfg.quiet_hours_enabled;
    $("quietConfigBox").classList.toggle("hidden", !cfg.quiet_hours_enabled);
    $("quietFromLbl").textContent = s.qFrom;
    $("quietToLbl").textContent = s.qTo;
    $("quietStartInput").value = cfg.quiet_start;
    $("quietEndInput").value = cfg.quiet_end;
    $("qModeSilent").textContent = s.qSilent;
    $("qModeDelay").textContent = s.qDelay;
    $("qModeSilent").classList.toggle("active", cfg.quiet_action !== "delay");
    $("qModeDelay").classList.toggle("active", cfg.quiet_action === "delay");

    $("setNotifHeading").textContent = s.setNotif;
    $("setNotifSub").textContent = s.setNotifSub;
    $("notifToggle").checked = cfg.notifications_enabled;

    $("setFmtHeading").textContent = s.setFmt;
    $("fmt24Btn").classList.toggle("active", cfg.time_format === "24h");
    $("fmt12Btn").classList.toggle("active", cfg.time_format === "12h");
  }

  async function updateSettings(patch) {
    haptic("light");
    try {
      const res = await apiCall("/api/settings", "PATCH", patch);
      appState = res.state;
      showToast(L().toastSettings);
      renderAll();
    } catch (err) {
      haptic("error");
      showToast(L().toastTzErr);
    }
  }

  // --- Bottom Sheet Creator / Editor ---

  function syncRecurrenceSubPickers() {
    document.querySelectorAll("#recTypeGroup .rec-chip").forEach((b) => {
      b.classList.toggle("active", b.dataset.rec === selectedRecType);
    });
    $("weekdayPicker").classList.toggle("hidden", selectedRecType !== "weekly");
    $("monthlyPicker").classList.toggle("hidden", selectedRecType !== "monthly");
    $("hoursPicker").classList.toggle("hidden", selectedRecType !== "interval_hours");

    document.querySelectorAll("#weekdayPicker .wd-btn").forEach((b) => {
      b.classList.toggle("active", selectedWeekdays.has(b.dataset.day));
    });
  }

  function addMinutesToCurrentClock(offsetMin) {
    const [y, m, d] = appState.clock.now_date.split("-").map(Number);
    const [hh, mm] = appState.clock.now_time_24.split(":").map(Number);
    const dt = new Date(y, m - 1, d, hh, mm + offsetMin);
    const isoDate = `${dt.getFullYear()}-${String(dt.getMonth() + 1).padStart(2, "0")}-${String(dt.getDate()).padStart(2, "0")}`;
    const isoTime = `${String(dt.getHours()).padStart(2, "0")}:${String(dt.getMinutes()).padStart(2, "0")}`;
    return { isoDate, isoTime };
  }

  function openEditor(reminder = null) {
    haptic("medium");
    const s = L();
    editingReminderId = reminder ? reminder.id : null;

    $("sheetTitle").textContent = reminder ? s.editTitle : s.newTitle;
    $("saveReminderBtn").textContent = reminder ? s.saveEdit : s.saveNew;
    $("templateChips").classList.toggle("hidden", Boolean(reminder));

    if (reminder) {
      $("remTextInput").value = reminder.text;
      $("remDateInput").value = reminder.due_date;
      $("remTimeInput").value = reminder.due_time_24;
      selectedRecType = reminder.recurrence_type || "none";
      selectedWeekdays = new Set(
        reminder.recurrence_weekdays && reminder.recurrence_weekdays.length
          ? reminder.recurrence_weekdays
          : ["MO"]
      );
      $("monthDayInput").value = String(reminder.recurrence_month_day || 1);
      $("intervalHoursInput").value = String(reminder.recurrence_interval_hours || 2);
    } else {
      $("remTextInput").value = "";
      const def = addMinutesToCurrentClock(60);
      $("remDateInput").value = selectedDateFilter || def.isoDate;
      $("remTimeInput").value = def.isoTime;
      selectedRecType = "none";
      selectedWeekdays = new Set(["MO"]);
      $("monthDayInput").value = String(Number(($("remDateInput").value || "2026-01-01").split("-")[2]) || 1);
      $("intervalHoursInput").value = "2";
    }

    syncRecurrenceSubPickers();
    const dlg = $("editorDialog");
    if (typeof dlg.showModal === "function") {
      dlg.showModal();
    } else {
      dlg.setAttribute("open", "");
    }
  }

  function closeEditor() {
    const dlg = $("editorDialog");
    if (typeof dlg.close === "function" && dlg.open) {
      dlg.close();
    } else {
      dlg.removeAttribute("open");
    }
  }

  function switchMainView(viewName) {
    haptic("select");
    const isTasks = viewName === "tasks";
    $("tasksView").classList.toggle("hidden", !isTasks);
    $("settingsView").classList.toggle("hidden", isTasks);
    $("navTasksBtn").classList.toggle("active", isTasks);
    $("navSettingsBtn").classList.toggle("active", !isTasks);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  // --- Event Listeners ---

  function bindEvents() {
    // Navigation
    $("navTasksBtn").addEventListener("click", () => switchMainView("tasks"));
    $("navSettingsBtn").addEventListener("click", () => switchMainView("settings"));
    $("tzPillBtn").addEventListener("click", () => switchMainView("settings"));
    $("openCreateBtn").addEventListener("click", () => openEditor(null));

    $("clearDateFilterBtn").addEventListener("click", () => {
      selectedDateFilter = null;
      renderAll();
    });

    // Tabs
    document.querySelectorAll(".tab-chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        haptic("select");
        activeTab = btn.dataset.tab;
        renderAll();
      });
    });

    // Search
    $("searchInput").addEventListener("input", (e) => {
      searchQuery = e.target.value.trim();
      renderRemindersList();
    });

    // Smart Natural Language Input + Live Preview
    $("smartInput").addEventListener("input", (e) => {
      const val = e.target.value.trim();
      clearTimeout(previewTimer);
      if (!val) {
        $("smartPreview").classList.add("hidden");
        return;
      }
      previewTimer = setTimeout(async () => {
        try {
          const res = await apiCall("/api/parse-preview", "POST", { text: val });
          const box = $("smartPreview");
          if (res.found) {
            box.textContent = L().previewFound(res.when_label, res.countdown, res.recurrence_label);
            box.classList.remove("hidden");
          } else {
            box.classList.add("hidden");
          }
        } catch (_) {}
      }, 170);
    });

    $("smartForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const input = $("smartInput");
      const val = input.value.trim();
      if (!val) return;
      haptic("success");
      input.disabled = true;
      try {
        const res = await apiCall("/api/reminders", "POST", { smart_text: val });
        appState = res.state;
        expandedCardId = res.created_id;
        input.value = "";
        $("smartPreview").classList.add("hidden");
        selectedDateFilter = null;
        if (activeTab === "completed") activeTab = "all";
        showToast(L().toastCreated);
        renderAll();
      } catch (_) {
        haptic("error");
      } finally {
        input.disabled = false;
      }
    });

    // Bottom Sheet controls
    $("closeSheetBtn").addEventListener("click", closeEditor);
    $("editorDialog").addEventListener("click", (e) => {
      if (e.target === $("editorDialog")) closeEditor();
    });

    document.querySelectorAll("#templateChips .tpl-chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        haptic("select");
        $("remTextInput").value = chip.dataset.tpl;
        $("remTextInput").focus();
      });
    });

    document.querySelectorAll("#quickPresetsRow .preset-pill").forEach((pill) => {
      pill.addEventListener("click", () => {
        haptic("select");
        if (pill.dataset.offsetMin) {
          const { isoDate, isoTime } = addMinutesToCurrentClock(Number(pill.dataset.offsetMin));
          $("remDateInput").value = isoDate;
          $("remTimeInput").value = isoTime;
        } else if (pill.dataset.slot === "tonight") {
          $("remDateInput").value = appState.clock.now_date;
          $("remTimeInput").value = "19:00";
        } else if (pill.dataset.slot === "tmr9") {
          const [y, m, d] = appState.clock.now_date.split("-").map(Number);
          const tmr = new Date(y, m - 1, d + 1);
          $("remDateInput").value = `${tmr.getFullYear()}-${String(tmr.getMonth() + 1).padStart(2, "0")}-${String(tmr.getDate()).padStart(2, "0")}`;
          $("remTimeInput").value = "09:00";
        }
      });
    });

    document.querySelectorAll("#recTypeGroup .rec-chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        haptic("select");
        selectedRecType = chip.dataset.rec;
        syncRecurrenceSubPickers();
      });
    });

    document.querySelectorAll("#weekdayPicker .wd-btn").forEach((wb) => {
      wb.addEventListener("click", () => {
        haptic("select");
        const code = wb.dataset.day;
        if (selectedWeekdays.has(code) && selectedWeekdays.size > 1) {
          selectedWeekdays.delete(code);
        } else {
          selectedWeekdays.add(code);
        }
        syncRecurrenceSubPickers();
      });
    });

    $("editorForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const text = $("remTextInput").value.trim();
      if (!text) return;

      const payload = {
        text,
        date: $("remDateInput").value,
        time: $("remTimeInput").value,
        recurrence_type: selectedRecType,
        weekdays: Array.from(selectedWeekdays),
        month_day: Number($("monthDayInput").value || 1),
        interval_hours: Number($("intervalHoursInput").value || 2),
      };

      haptic("success");
      try {
        if (editingReminderId) {
          const res = await apiCall(`/api/reminders/${editingReminderId}`, "PATCH", payload);
          appState = res.state;
          showToast(L().toastSaved);
        } else {
          const res = await apiCall("/api/reminders", "POST", payload);
          appState = res.state;
          expandedCardId = res.created_id;
          showToast(L().toastCreated);
        }
        closeEditor();
        renderAll();
      } catch (_) {
        haptic("error");
      }
    });

    // Settings Controls
    $("langUkBtn").addEventListener("click", () => updateSettings({ language: "uk" }));
    $("langRuBtn").addEventListener("click", () => updateSettings({ language: "ru" }));

    $("customTzForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const val = $("customTzInput").value.trim();
      if (!val) return;
      await updateSettings({ timezone: val });
      $("customTzInput").value = "";
    });

    $("quietToggle").addEventListener("change", (e) => {
      updateSettings({ quiet_hours_enabled: e.target.checked });
    });
    $("quietStartInput").addEventListener("change", (e) => {
      updateSettings({ quiet_start: e.target.value, quiet_hours_enabled: true });
    });
    $("quietEndInput").addEventListener("change", (e) => {
      updateSettings({ quiet_end: e.target.value, quiet_hours_enabled: true });
    });
    $("qModeSilent").addEventListener("click", () => {
      updateSettings({ quiet_action: "silent", quiet_hours_enabled: true });
    });
    $("qModeDelay").addEventListener("click", () => {
      updateSettings({ quiet_action: "delay", quiet_hours_enabled: true });
    });
    $("notifToggle").addEventListener("change", (e) => {
      updateSettings({ notifications_enabled: e.target.checked });
    });
    $("fmt24Btn").addEventListener("click", () => updateSettings({ time_format: "24h" }));
    $("fmt12Btn").addEventListener("click", () => updateSettings({ time_format: "12h" }));
  }

  // --- Bootstrap ---

  function tickLiveClock() {
    if (!appState || !appState.settings) return;
    try {
      const tz = appState.settings.timezone || "Europe/Kyiv";
      const hour12 = appState.settings.time_format === "12h";
      const fmt = new Intl.DateTimeFormat("en-GB", {
        timeZone: tz,
        hour: "2-digit",
        minute: "2-digit",
        hour12,
      });
      const str = fmt.format(new Date()).toUpperCase();
      $("tzPillClock").textContent = str;
    } catch (_) {}
  }

  async function init() {
    applyTelegramTheme();
    bindEvents();

    if (!initData) {
      $("splash").classList.add("hidden");
      $("externalGuard").classList.remove("hidden");
      return;
    }

    try {
      const res = await apiCall("/api/bootstrap");
      appState = res.state;
      $("splash").classList.add("hidden");
      $("appShell").classList.remove("hidden");
      renderAll();
      setInterval(tickLiveClock, 15000);
    } catch (_) {
      $("splash").classList.add("hidden");
      $("externalGuard").classList.remove("hidden");
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
