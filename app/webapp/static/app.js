/* Spatial Aurora Glass + 3D Animated Logic for bot_notify Mini App (Instant Cache + 0ms Optimistic UI) */

(() => {
  const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
  const initData = tg ? tg.initData || "" : "";
  const tgUserId = (tg && tg.initDataUnsafe && tg.initDataUnsafe.user && tg.initDataUnsafe.user.id) || "guest";
  const CACHE_KEY = `bot_notify_state_v3_${tgUserId}`;
  const PALETTE_KEY = "bot_notify_palette_v1";

  const PALETTE_ORDER = ["aurora", "obsidian", "sunset", "porcelain"];
  const PALETTES = {
    aurora: { header: "#050810", bg: "#050810", light: false, sparks: ["#22d3ee", "#34d399", "#f472b6", "#f8fafc"] },
    obsidian: { header: "#000000", bg: "#000000", light: false, sparks: ["#fbbf24", "#f59e0b", "#fb7185", "#fffbeb"] },
    sunset: { header: "#0f0714", bg: "#0f0714", light: false, sparks: ["#f472b6", "#fb923c", "#c084fc", "#fdf4ff"] },
    porcelain: { header: "#eef4f9", bg: "#eef4f9", light: true, sparks: ["#0284c7", "#059669", "#e11d48", "#fbbf24"] },
  };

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
      setPalette: "🎨 Стиль та 3D-тема",
      palNames: { aurora: "Aurora", obsidian: "OLED Gold", sunset: "Velvet", porcelain: "Daylight" },
      toastTheme: (name) => `🎨 Тема: ${name}`,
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
      toastAllDone: "🏆 100% на сьогодні виконано!",
      toastRestored: "↩️ Повернуто в активні",
      toastSnoozed: "💤 Відкладено!",
      toastDeleted: "🗑 Видалено",
      toastSettings: "⚙️ Налаштування оновлено",
      toastTzErr: "⚠️ Часовий пояс не розпізнано",
      toastNetErr: "⚠️ Помилка з'єднання, спробуйте ще раз",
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
      setPalette: "🎨 Стиль и 3D-тема",
      palNames: { aurora: "Aurora", obsidian: "OLED Gold", sunset: "Velvet", porcelain: "Daylight" },
      toastTheme: (name) => `🎨 Тема: ${name}`,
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
      toastAllDone: "🏆 100% на сегодня выполнено!",
      toastRestored: "↩️ Возвращено в активные",
      toastSnoozed: "💤 Отложено!",
      toastDeleted: "🗑 Удалено",
      toastSettings: "⚙️ Настройки обновлены",
      toastTzErr: "⚠️ Часовой пояс не распознан",
      toastNetErr: "⚠️ Ошибка соединения, попробуйте ещё раз",
    },
  };

  // App State
  let appState = null;
  let currentPalette = "aurora";
  let activeTab = "all";
  let selectedDateFilter = null;
  let searchQuery = "";
  let expandedCardId = null;
  let editingReminderId = null;
  let selectedRecType = "none";
  let selectedWeekdays = new Set(["MO"]);
  let lastSmartPreview = null;
  let pendingMutations = 0;
  let shouldAnimateList = true;
  let isPointerTilting = false;
  let previewTimer = null;
  let toastTimer = null;

  const $ = (id) => document.getElementById(id);
  const reducedMotion = Boolean(
    window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );

  // --- Auto-Category Classifier ---
  const CATEGORY_RULES = [
    { id: "health", icon: "💊", re: /вітамін|витамин|таблет|лікар|врач|стоматолог|аналіз|анализ|спорт|трен|зал|біг|бег|вода|воду|здоров/i },
    { id: "finance", icon: "💳", re: /оплат|банк|підписк|подписк|рахунок|счет|грош|ден|кредит|інтернет|интернет|комунал|оренд|аренд|зарплат/i },
    { id: "meeting", icon: "📍", re: /подзвон|позвон|зателефон|дзвінок|звонок|зустріч|встреч|збаразьк|вул|ул\.|пошт|почт|посилк|посылк|літак|поїзд|поезд|прийом|приём|запис/i },
  ];

  function detectTaskCategory(text, isRecurring) {
    const t = text || "";
    for (const rule of CATEGORY_RULES) {
      if (rule.re.test(t)) return { id: rule.id, icon: rule.icon };
    }
    if (isRecurring) return { id: "habit", icon: "🔁" };
    return { id: "default", icon: "✦" };
  }

  // --- Palette Manager ---
  function loadSavedPalette() {
    try {
      const saved = localStorage.getItem(PALETTE_KEY);
      if (saved && PALETTES[saved]) return saved;
    } catch (_) {}
    if (tg && tg.colorScheme === "light") return "porcelain";
    if (!tg && window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches) {
      return "porcelain";
    }
    return "aurora";
  }

  function applyPalette(name, persist = true) {
    const target = PALETTES[name] ? name : "aurora";
    const meta = PALETTES[target];
    currentPalette = target;

    document.documentElement.setAttribute("data-palette", target);
    document.documentElement.setAttribute("data-theme", meta.light ? "light" : "dark");

    if (tg) {
      try {
        tg.setHeaderColor(meta.header);
        tg.setBackgroundColor(meta.bg);
      } catch (_) {}
    }

    if (persist) {
      try { localStorage.setItem(PALETTE_KEY, target); } catch (_) {}
    }

    document.querySelectorAll("#paletteGrid .palette-card").forEach((card) => {
      card.classList.toggle("active", card.dataset.palette === target);
    });
  }

  // --- 3D Particle Sparkle Burst ---
  function spawnSparkleBurst(clientX, clientY, count = 12) {
    if (reducedMotion) return;
    const layer = $("fxLayer");
    if (!layer) return;

    const paletteColors = (PALETTES[currentPalette] || PALETTES.aurora).sparks;
    for (let i = 0; i < count; i++) {
      const p = document.createElement("span");
      p.className = "fx-particle";
      const angle = (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.45;
      const dist = 34 + Math.random() * 54;
      const dx = Math.cos(angle) * dist;
      const dy = Math.sin(angle) * dist - 12;
      const rot = (Math.random() > 0.5 ? 1 : -1) * (160 + Math.random() * 200);
      const size = 5 + Math.random() * 5;

      p.style.left = `${clientX}px`;
      p.style.top = `${clientY}px`;
      p.style.width = `${size}px`;
      p.style.height = `${size}px`;
      p.style.borderRadius = i % 2 === 0 ? "50%" : "2px";
      p.style.background = paletteColors[i % paletteColors.length];
      p.style.boxShadow = `0 0 8px ${paletteColors[i % paletteColors.length]}`;
      p.style.setProperty("--dx", `${dx.toFixed(1)}px`);
      p.style.setProperty("--dy", `${dy.toFixed(1)}px`);
      p.style.setProperty("--rot", `${rot.toFixed(0)}deg`);
      layer.appendChild(p);
      setTimeout(() => p.remove(), 650);
    }
  }

  // --- Interactive 3D Hero Tilt (Pointer + Touch + Subtle Gyroscope) ---
  function setHeroTilt(rxDeg, ryDeg, mxPct = 50, myPct = 20) {
    const card = $("heroCard");
    if (!card) return;
    card.style.setProperty("--rx", `${rxDeg.toFixed(2)}deg`);
    card.style.setProperty("--ry", `${ryDeg.toFixed(2)}deg`);
    card.style.setProperty("--mx", `${mxPct.toFixed(1)}%`);
    card.style.setProperty("--my", `${myPct.toFixed(1)}%`);
  }

  function bindHero3DTilt() {
    const card = $("heroCard");
    if (!card || reducedMotion) return;

    const updateFromPoint = (clientX, clientY) => {
      const rect = card.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      const nx = Math.max(-0.5, Math.min(0.5, (clientX - rect.left) / rect.width - 0.5));
      const ny = Math.max(-0.5, Math.min(0.5, (clientY - rect.top) / rect.height - 0.5));
      card.classList.add("is-tilting");
      setHeroTilt(-ny * 16, nx * 18, (nx + 0.5) * 100, (ny + 0.5) * 100);
    };

    const resetTilt = () => {
      isPointerTilting = false;
      card.classList.remove("is-tilting");
      setHeroTilt(0, 0, 28, 18);
    };

    card.addEventListener("pointermove", (e) => {
      if (e.pointerType === "mouse" || e.buttons > 0 || e.pressure > 0) {
        isPointerTilting = true;
        updateFromPoint(e.clientX, e.clientY);
      }
    });
    card.addEventListener("pointerleave", resetTilt);
    card.addEventListener("pointerup", resetTilt);
    card.addEventListener("pointercancel", resetTilt);

    card.addEventListener(
      "touchstart",
      (e) => {
        if (!e.touches || !e.touches.length) return;
        isPointerTilting = true;
        const touch = e.touches[0];
        updateFromPoint(touch.clientX, touch.clientY);
      },
      { passive: true }
    );
    card.addEventListener(
      "touchmove",
      (e) => {
        if (!e.touches || !e.touches.length) return;
        isPointerTilting = true;
        const touch = e.touches[0];
        updateFromPoint(touch.clientX, touch.clientY);
      },
      { passive: true }
    );
    card.addEventListener("touchend", resetTilt, { passive: true });
    card.addEventListener("touchcancel", resetTilt, { passive: true });

    // Subtle device gyroscope tilt when tilting phone
    if (window.DeviceOrientationEvent) {
      window.addEventListener(
        "deviceorientation",
        (e) => {
          if (isPointerTilting || e.beta === null || e.gamma === null) return;
          card.classList.add("is-gyro");
          const rx = Math.max(-6, Math.min(6, (e.beta - 42) * 0.14));
          const ry = Math.max(-6, Math.min(6, e.gamma * 0.18));
          const mx = 50 + ry * 5;
          const my = 32 - rx * 4;
          setHeroTilt(rx, ry, mx, my);
        },
        { passive: true }
      );
    }
  }

  // --- Cache & Optimistic Sync ---
  function saveStateCache(st) {
    try {
      if (st) localStorage.setItem(CACHE_KEY, JSON.stringify(st));
    } catch (_) {}
  }

  function loadStateCache() {
    try {
      const raw = localStorage.getItem(CACHE_KEY);
      return raw ? JSON.parse(raw) : null;
    } catch (_) {
      return null;
    }
  }

  function cloneState(st) {
    return JSON.parse(JSON.stringify(st));
  }

  function recomputeStats() {
    if (!appState) return;
    const activeLive = appState.reminders.filter((r) => r.status === "ACTIVE" || r.status === "SNOOZED");
    const todayLive = activeLive.filter((r) => r.is_today);
    const recItems = appState.reminders.filter((r) => r.is_recurring);
    const recDoneToday = appState.reminders.filter((r) => r.completed_today);
    const oneTimeDoneToday = appState.completed_reminders.filter((r) => r.completed_today);
    const completedTodayCount = oneTimeDoneToday.length + recDoneToday.length;

    appState.stats = {
      active_count: activeLive.length,
      today_remaining_count: todayLive.length,
      completed_today_count: completedTodayCount,
      today_total_count: todayLive.length + completedTodayCount,
      recurring_count: recItems.length,
      completed_recent_count: appState.completed_reminders.length + recDoneToday.length,
    };
  }

  async function runOptimistic(optimisticMutator, apiAction, rollbackToast = null) {
    const snapshot = cloneState(appState);
    optimisticMutator();
    recomputeStats();
    renderAll();

    pendingMutations += 1;
    try {
      const res = await apiAction();
      if (res && res.state) {
        if (pendingMutations === 1) {
          appState = res.state;
          saveStateCache(appState);
          renderAll();
        } else {
          saveStateCache(res.state);
        }
      }
      return res;
    } catch (err) {
      appState = snapshot;
      saveStateCache(appState);
      renderAll();
      haptic("error");
      showToast(rollbackToast || L().toastNetErr);
      return null;
    } finally {
      pendingMutations = Math.max(0, pendingMutations - 1);
    }
  }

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
    toastTimer = setTimeout(() => el.classList.add("hidden"), 2100);
  }

  function applyTelegramTheme() {
    if (tg) {
      tg.ready();
      tg.expand();
    }
    applyPalette(loadSavedPalette(), false);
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

    $("greetingSub").textContent = s.sub;
    $("greetingTitle").textContent = s.hi(appState.user.first_name);
    $("tzPillLabel").textContent = (cfg.timezone_short || cfg.timezone).replace(/\s*\([^)]*\)/, "");
    $("tzPillClock").textContent = clk.now_time_display;
    tickLiveClock();

    const totalToday = st.today_total_count;
    const doneToday = st.completed_today_count;
    const pct = totalToday === 0 ? 0 : Math.min(100, Math.round((doneToday / totalToday) * 100));
    const circumference = 194.78;
    const offset = circumference - (pct / 100) * circumference;
    $("progressArc").style.strokeDashoffset = String(offset);
    $("ringPercent").textContent = `${pct}%`;

    const heroCard = $("heroCard");
    if (heroCard) {
      heroCard.classList.toggle("is-complete", totalToday > 0 && st.today_remaining_count === 0);
    }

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
      shouldAnimateList = true;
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
        shouldAnimateList = true;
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

  function optimisticToggleComplete(remId) {
    const todayIso = appState.clock.now_date;
    const activeIdx = appState.reminders.findIndex((x) => x.id === remId);

    if (activeIdx !== -1) {
      const item = appState.reminders[activeIdx];
      if (item.is_recurring) {
        if (item.completed_today) {
          item.completed_today = false;
          item.is_today = true;
          item.due_date = todayIso;
        } else {
          item.completed_today = true;
          item.is_today = false;
          const [y, m, d] = todayIso.split("-").map(Number);
          const tmr = new Date(y, m - 1, d + 1);
          item.due_date = `${tmr.getFullYear()}-${String(tmr.getMonth() + 1).padStart(2, "0")}-${String(tmr.getDate()).padStart(2, "0")}`;
        }
      } else {
        appState.reminders.splice(activeIdx, 1);
        item.status = "COMPLETED";
        item.completed_today = true;
        appState.completed_reminders.unshift(item);
      }
      return;
    }

    const compIdx = appState.completed_reminders.findIndex((x) => x.id === remId);
    if (compIdx !== -1) {
      const item = appState.completed_reminders.splice(compIdx, 1)[0];
      item.status = "ACTIVE";
      item.completed_today = false;
      item.is_today = item.due_date === todayIso;
      appState.reminders.unshift(item);
    }
  }

  function renderRemindersList() {
    const s = L();
    const container = $("remindersList");
    container.replaceChildren();

    const animateThisRender = shouldAnimateList;
    shouldAnimateList = false;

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

    items.forEach((r, idx) => {
      const isOneTimeCompleted = r.status === "COMPLETED";
      const isChecked = isOneTimeCompleted || Boolean(r.completed_today);
      const isPaused = r.status === "PAUSED";
      const isTemp = r.id < 0;
      const cat = detectTaskCategory(r.text, r.is_recurring);

      const card = document.createElement("div");
      card.dataset.cat = cat.id;
      card.className = [
        "rem-card",
        animateThisRender ? "anim-enter" : "",
        isOneTimeCompleted ? "is-completed" : "",
        isPaused ? "is-paused" : "",
        r.is_urgent && !isChecked ? "is-urgent" : "",
      ]
        .filter(Boolean)
        .join(" ");
      if (animateThisRender) {
        card.style.setProperty("--i", String(Math.min(idx, 8)));
      }

      const mainRow = document.createElement("div");
      mainRow.className = "rem-main-row";

      const checkBtn = document.createElement("button");
      checkBtn.type = "button";
      checkBtn.className = `check-btn${isChecked ? " checked" : ""}`;
      checkBtn.disabled = isTemp;
      checkBtn.innerHTML = `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>`;
      checkBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        if (isTemp) return;
        const rect = checkBtn.getBoundingClientRect();
        const cx = rect.left + rect.width / 2;
        const cy = rect.top + rect.height / 2;
        const completing = !isChecked;
        haptic("success");

        if (completing) {
          spawnSparkleBurst(cx, cy, 12);
        }

        const wasRemainingOne = appState.stats.today_remaining_count === 1 && r.is_today && completing;
        showToast(wasRemainingOne ? L().toastAllDone : completing ? L().toastDone : L().toastRestored);

        if (wasRemainingOne) {
          const arcEl = $("progressArc");
          if (arcEl) {
            const ar = arcEl.getBoundingClientRect();
            setTimeout(() => spawnSparkleBurst(ar.left + ar.width / 2, ar.top + ar.height / 2, 20), 120);
          }
        }

        runOptimistic(
          () => optimisticToggleComplete(r.id),
          () => apiCall(`/api/reminders/${r.id}/complete`, "POST")
        );
      });

      const body = document.createElement("div");
      body.className = "rem-body";
      body.addEventListener("click", () => {
        if (isTemp) return;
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

      if (r.is_recurring && r.recurrence_label) {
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

      const catBadge = document.createElement("span");
      catBadge.className = "cat-badge";
      catBadge.textContent = cat.icon;
      catBadge.setAttribute("aria-hidden", "true");

      body.append(title, meta);
      mainRow.append(checkBtn, body, catBadge);
      card.appendChild(mainRow);

      if (expandedCardId === r.id && !isTemp) {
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
            sb.addEventListener("click", () => {
              haptic("light");
              showToast(L().toastSnoozed);
              runOptimistic(
                () => {
                  const target = appState.reminders.find((x) => x.id === r.id);
                  if (target) {
                    target.status = "SNOOZED";
                    target.is_overdue = false;
                    if (preset === "tomorrow") target.is_today = false;
                  }
                },
                () => apiCall(`/api/reminders/${r.id}/snooze`, "POST", { preset })
              );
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
          pauseBtn.addEventListener("click", () => {
            haptic("light");
            runOptimistic(
              () => {
                const target = appState.reminders.find((x) => x.id === r.id);
                if (target) target.status = isPaused ? "ACTIVE" : "PAUSED";
              },
              () => apiCall(`/api/reminders/${r.id}`, "PATCH", { toggle_pause: true })
            );
          });
          manageGrp.appendChild(pauseBtn);
        }

        const delBtn = document.createElement("button");
        delBtn.type = "button";
        delBtn.className = "mini-btn danger";
        delBtn.textContent = "🗑";
        delBtn.addEventListener("click", () => {
          haptic("warning");
          showToast(L().toastDeleted);
          runOptimistic(
            () => {
              appState.reminders = appState.reminders.filter((x) => x.id !== r.id);
              appState.completed_reminders = appState.completed_reminders.filter((x) => x.id !== r.id);
            },
            () => apiCall(`/api/reminders/${r.id}`, "DELETE")
          );
        });
        manageGrp.appendChild(delBtn);

        actBar.append(snoozeGrp, manageGrp);
        card.appendChild(actBar);
      }

      container.appendChild(card);
    });
  }

  function renderSettings() {
    const s = L();
    const cfg = appState.settings;
    const clk = appState.clock;

    $("setPaletteHeading").textContent = s.setPalette;
    $("palNameAurora").textContent = s.palNames.aurora;
    $("palNameObsidian").textContent = s.palNames.obsidian;
    $("palNameSunset").textContent = s.palNames.sunset;
    $("palNamePorcelain").textContent = s.palNames.porcelain;
    document.querySelectorAll("#paletteGrid .palette-card").forEach((card) => {
      card.classList.toggle("active", card.dataset.palette === currentPalette);
    });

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
      b.addEventListener("click", () => updateSettings({ timezone: item.id, timezone_short: item.label }));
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

  function updateSettings(patch) {
    haptic("light");
    const serverPatch = { ...patch };
    delete serverPatch.timezone_short;

    runOptimistic(
      () => {
        Object.assign(appState.settings, patch);
      },
      async () => {
        const res = await apiCall("/api/settings", "PATCH", serverPatch);
        showToast(L().toastSettings);
        return res;
      },
      L().toastTzErr
    );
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
    if (isTasks) shouldAnimateList = true;
    $("tasksView").classList.toggle("hidden", !isTasks);
    $("settingsView").classList.toggle("hidden", isTasks);
    $("navTasksBtn").classList.toggle("active", isTasks);
    $("navSettingsBtn").classList.toggle("active", !isTasks);
    if (isTasks && appState) renderRemindersList();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  // --- Event Listeners ---

  function bindEvents() {
    $("navTasksBtn").addEventListener("click", () => switchMainView("tasks"));
    $("navSettingsBtn").addEventListener("click", () => switchMainView("settings"));
    $("tzPillBtn").addEventListener("click", () => switchMainView("settings"));
    $("openCreateBtn").addEventListener("click", () => openEditor(null));

    // Quick Palette Cycle Pill
    $("themeCycleBtn").addEventListener("click", (e) => {
      haptic("select");
      const nextIdx = (PALETTE_ORDER.indexOf(currentPalette) + 1) % PALETTE_ORDER.length;
      const nextPalette = PALETTE_ORDER[nextIdx];
      applyPalette(nextPalette, true);
      const rect = e.currentTarget.getBoundingClientRect();
      spawnSparkleBurst(rect.left + rect.width / 2, rect.top + rect.height / 2, 10);
      showToast(L().toastTheme(L().palNames[nextPalette] || nextPalette));
    });

    // Settings Palette Swatch Cards
    document.querySelectorAll("#paletteGrid .palette-card").forEach((card) => {
      card.addEventListener("click", () => {
        haptic("select");
        const pal = card.dataset.palette;
        applyPalette(pal, true);
        const rect = card.getBoundingClientRect();
        spawnSparkleBurst(rect.left + rect.width / 2, rect.top + rect.height / 2, 10);
        showToast(L().toastTheme(L().palNames[pal] || pal));
      });
    });

    $("clearDateFilterBtn").addEventListener("click", () => {
      selectedDateFilter = null;
      shouldAnimateList = true;
      renderAll();
    });

    document.querySelectorAll(".tab-chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        haptic("select");
        activeTab = btn.dataset.tab;
        shouldAnimateList = true;
        renderAll();
      });
    });

    $("searchInput").addEventListener("input", (e) => {
      searchQuery = e.target.value.trim();
      renderRemindersList();
    });

    // Zero-DB Live NLP Preview
    $("smartInput").addEventListener("input", (e) => {
      const val = e.target.value.trim();
      clearTimeout(previewTimer);
      if (!val) {
        lastSmartPreview = null;
        $("smartPreview").classList.add("hidden");
        return;
      }
      previewTimer = setTimeout(async () => {
        try {
          const cfg = (appState && appState.settings) || {};
          const res = await apiCall("/api/parse-preview", "POST", {
            text: val,
            timezone: cfg.timezone,
            language: cfg.language,
            time_format: cfg.time_format,
          });
          const box = $("smartPreview");
          if (res.found) {
            lastSmartPreview = res;
            box.textContent = L().previewFound(res.when_label, res.countdown, res.recurrence_label);
            box.classList.remove("hidden");
          } else {
            lastSmartPreview = null;
            box.classList.add("hidden");
          }
        } catch (_) {}
      }, 120);
    });

    // 0ms Optimistic Smart Creation
    $("smartForm").addEventListener("submit", (e) => {
      e.preventDefault();
      const input = $("smartInput");
      const val = input.value.trim();
      if (!val) return;
      haptic("success");

      const prevSnap = lastSmartPreview;
      lastSmartPreview = null;
      input.value = "";
      $("smartPreview").classList.add("hidden");
      selectedDateFilter = null;
      if (activeTab === "completed") activeTab = "all";
      showToast(L().toastCreated);

      const submitBtn = $("smartSubmitBtn");
      if (submitBtn) {
        const r = submitBtn.getBoundingClientRect();
        spawnSparkleBurst(r.left + r.width / 2, r.top + r.height / 2, 10);
      }

      const tempId = -Date.now();
      const todayIso = appState.clock.now_date;
      const defClock = addMinutesToCurrentClock(60);
      const dueDate = (prevSnap && prevSnap.due_date) || defClock.isoDate;
      const dueTime = (prevSnap && prevSnap.due_time_24) || defClock.isoTime;

      runOptimistic(
        () => {
          appState.reminders.unshift({
            id: tempId,
            text: (prevSnap && prevSnap.clean_text) || val,
            status: "ACTIVE",
            due_date: dueDate,
            due_time_24: dueTime,
            due_time_display: dueTime,
            when_label: (prevSnap && prevSnap.when_label) || `${dueDate} • ${dueTime}`,
            countdown: (prevSnap && prevSnap.countdown) || "",
            is_today: dueDate === todayIso,
            is_urgent: false,
            is_overdue: false,
            is_recurring: Boolean(prevSnap && prevSnap.is_recurring),
            recurrence_label: (prevSnap && prevSnap.recurrence_label) || "",
            completed_today: false,
          });
        },
        () => apiCall("/api/reminders", "POST", { smart_text: val })
      );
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

    // 0ms Instant Modal Close & Optimistic Save
    $("editorForm").addEventListener("submit", (e) => {
      e.preventDefault();
      const text = $("remTextInput").value.trim();
      if (!text) return;

      const dateVal = $("remDateInput").value;
      const timeVal = $("remTimeInput").value;
      const recTypeVal = selectedRecType;
      const editId = editingReminderId;

      const payload = {
        text,
        date: dateVal,
        time: timeVal,
        recurrence_type: recTypeVal,
        weekdays: Array.from(selectedWeekdays),
        month_day: Number($("monthDayInput").value || 1),
        interval_hours: Number($("intervalHoursInput").value || 2),
      };

      haptic("success");
      closeEditor();
      showToast(editId ? L().toastSaved : L().toastCreated);

      const todayIso = appState.clock.now_date;
      if (editId) {
        runOptimistic(
          () => {
            const target = appState.reminders.find((x) => x.id === editId);
            if (target) {
              target.text = text;
              target.due_date = dateVal;
              target.due_time_24 = timeVal;
              target.when_label = `${dateVal} • ${timeVal}`;
              target.is_today = dateVal === todayIso;
              target.is_recurring = recTypeVal !== "none";
            }
          },
          () => apiCall(`/api/reminders/${editId}`, "PATCH", payload)
        );
      } else {
        const tempId = -Date.now();
        runOptimistic(
          () => {
            appState.reminders.unshift({
              id: tempId,
              text,
              status: "ACTIVE",
              due_date: dateVal,
              due_time_24: timeVal,
              due_time_display: timeVal,
              when_label: `${dateVal} • ${timeVal}`,
              countdown: "",
              is_today: dateVal === todayIso,
              is_urgent: false,
              is_overdue: false,
              is_recurring: recTypeVal !== "none",
              recurrence_label: "",
              completed_today: false,
            });
          },
          () => apiCall("/api/reminders", "POST", payload)
        );
      }
    });

    // Settings Controls (0ms optimistic switches)
    $("langUkBtn").addEventListener("click", () => updateSettings({ language: "uk" }));
    $("langRuBtn").addEventListener("click", () => updateSettings({ language: "ru" }));

    $("customTzForm").addEventListener("submit", (e) => {
      e.preventDefault();
      const val = $("customTzInput").value.trim();
      if (!val) return;
      $("customTzInput").value = "";
      updateSettings({ timezone: val });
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

    bindHero3DTilt();
  }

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
      $("tzPillClock").textContent = fmt.format(new Date()).toUpperCase();
    } catch (_) {}
  }

  // --- Instant Cache Boot + Background Revalidation ---

  async function init() {
    applyTelegramTheme();
    bindEvents();

    if (!initData) {
      $("splash").classList.add("hidden");
      $("externalGuard").classList.remove("hidden");
      return;
    }

    const cached = loadStateCache();
    if (cached && cached.settings && cached.stats) {
      appState = cached;
      $("splash").classList.add("hidden");
      $("appShell").classList.remove("hidden");
      renderAll();
    }

    try {
      const res = await apiCall("/api/bootstrap");
      if (pendingMutations === 0) {
        appState = res.state;
        saveStateCache(appState);
        $("splash").classList.add("hidden");
        $("appShell").classList.remove("hidden");
        renderAll();
      }
      setInterval(tickLiveClock, 15000);
    } catch (_) {
      if (!appState) {
        $("splash").classList.add("hidden");
        $("externalGuard").classList.remove("hidden");
      }
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
