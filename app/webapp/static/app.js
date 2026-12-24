/* Spatial Aurora Glass + 3D Animated Logic for bot_notify Mini App (Instant Cache + 0ms Optimistic UI) */

(() => {
  const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
  const initData = tg ? tg.initData || "" : "";
  const tgUserId = (tg && tg.initDataUnsafe && tg.initDataUnsafe.user && tg.initDataUnsafe.user.id) || "guest";
  const CACHE_KEY = `bot_notify_state_v3_${tgUserId}`;
  const PALETTE_KEY = "bot_notify_palette_v1";

  const PALETTE_ORDER = ["aurora", "obsidian", "sunset", "porcelain"];
  const PALETTES = {
    aurora: {
      header: "#050810", bg: "#050810", light: false,
      sparks: ["#22d3ee", "#34d399", "#f472b6", "#f8fafc"],
      c1: [34, 211, 238], c2: [52, 211, 153], c3: [244, 114, 182],
      edge: [224, 248, 255], ringBg: "rgba(148, 210, 235, 0.20)", isLight: false,
    },
    obsidian: {
      header: "#000000", bg: "#000000", light: false,
      sparks: ["#fbbf24", "#f59e0b", "#fb7185", "#fffbeb"],
      c1: [251, 191, 36], c2: [245, 158, 11], c3: [251, 113, 133],
      edge: [255, 246, 210], ringBg: "rgba(251, 191, 36, 0.20)", isLight: false,
    },
    sunset: {
      header: "#0f0714", bg: "#0f0714", light: false,
      sparks: ["#f472b6", "#fb923c", "#c084fc", "#fdf4ff"],
      c1: [244, 114, 182], c2: [251, 146, 60], c3: [192, 132, 252],
      edge: [255, 234, 252], ringBg: "rgba(244, 114, 182, 0.22)", isLight: false,
    },
    porcelain: {
      header: "#eef4f9", bg: "#eef4f9", light: true,
      sparks: ["#0284c7", "#059669", "#e11d48", "#fbbf24"],
      c1: [2, 132, 199], c2: [16, 185, 129], c3: [225, 29, 72],
      edge: [255, 255, 255], ringBg: "rgba(15, 23, 42, 0.14)", isLight: true,
    },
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
  let hero3d = null;
  let bg3d = null;
  let fx3d = null;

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

    if (hero3d) hero3d.setPalette(target);
    if (bg3d) bg3d.setPalette(target);
  }

  // =========================================================================
  // Real-Time Zero-Dependency 3D Spatial Engine (Hero Core, Backdrop, Confetti)
  // =========================================================================

  function mixRgb(a, b, t) {
    const k = Math.max(0, Math.min(1, t));
    return [
      Math.round(a[0] + (b[0] - a[0]) * k),
      Math.round(a[1] + (b[1] - a[1]) * k),
      Math.round(a[2] + (b[2] - a[2]) * k),
    ];
  }

  function rgbStr(c, alpha = 1) {
    return `rgba(${c[0]},${c[1]},${c[2]},${alpha})`;
  }

  function rot3D(x, y, z, rx, ry, rz = 0) {
    const cx = Math.cos(rx), sx = Math.sin(rx);
    const cy = Math.cos(ry), sy = Math.sin(ry);
    const cz = Math.cos(rz), sz = Math.sin(rz);

    const y1 = y * cx - z * sx;
    const z1 = y * sx + z * cx;
    const x2 = x * cy + z1 * sy;
    const z2 = -x * sy + z1 * cy;
    if (rz === 0) return [x2, y1, z2];
    const x3 = x2 * cz - y1 * sz;
    const y3 = x2 * sz + y1 * cz;
    return [x3, y3, z2];
  }

  function project3D(x, y, z, cx, cy, fov, camDist) {
    const denom = Math.max(0.25, camDist + z);
    const scale = fov / denom;
    return { sx: cx + x * scale, sy: cy + y * scale, scale, z };
  }

  function buildIcosahedron(radius = 1) {
    const phi = (1 + Math.sqrt(5)) / 2;
    const raw = [
      [-1, phi, 0], [1, phi, 0], [-1, -phi, 0], [1, -phi, 0],
      [0, -1, phi], [0, 1, phi], [0, -1, -phi], [0, 1, -phi],
      [phi, 0, -1], [phi, 0, 1], [-phi, 0, -1], [-phi, 0, 1],
    ];
    const verts = raw.map(([x, y, z]) => {
      const len = Math.hypot(x, y, z);
      return [(x / len) * radius, (y / len) * radius, (z / len) * radius];
    });
    const faces = [
      [0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11],
      [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
      [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9],
      [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1],
    ];
    return { verts, faces };
  }

  function buildOctahedron(radius = 1) {
    const verts = [
      [radius, 0, 0], [-radius, 0, 0],
      [0, radius, 0], [0, -radius, 0],
      [0, 0, radius], [0, 0, -radius],
    ];
    const faces = [
      [0, 2, 4], [4, 2, 1], [1, 2, 5], [5, 2, 0],
      [4, 3, 0], [1, 3, 4], [5, 3, 1], [0, 3, 5],
    ];
    return { verts, faces };
  }

  function createFx3DEngine(canvas) {
    if (!canvas) return null;
    const ctx = canvas.getContext("2d");
    if (!ctx) return null;

    let dpr = 1;
    let w = 0, h = 0;
    let particles = [];
    let rafId = 0;
    let lastTs = 0;

    function resize() {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      w = window.innerWidth;
      h = window.innerHeight;
      canvas.width = Math.max(1, Math.floor(w * dpr));
      canvas.height = Math.max(1, Math.floor(h * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function spawn(clientX, clientY, count = 16) {
      if (reducedMotion) return;
      if (!w || !h) resize();
      const pal = PALETTES[currentPalette] || PALETTES.aurora;
      const baseColors = [pal.c1, pal.c2, pal.c3, pal.edge];

      for (let i = 0; i < count; i++) {
        const angle = (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.5;
        const speed = 135 + Math.random() * 210;
        const col = baseColors[i % baseColors.length];
        particles.push({
          x: clientX,
          y: clientY,
          z: (Math.random() - 0.5) * 30,
          vx: Math.cos(angle) * speed,
          vy: Math.sin(angle) * speed - (95 + Math.random() * 110),
          vz: (Math.random() - 0.5) * 260,
          rx: Math.random() * Math.PI * 2,
          ry: Math.random() * Math.PI * 2,
          vrx: (Math.random() - 0.5) * 14,
          vry: (Math.random() - 0.5) * 14,
          size: 4.5 + Math.random() * 5.2,
          life: 0,
          maxLife: 0.72 + Math.random() * 0.36,
          col,
        });
      }

      if (!rafId) {
        lastTs = performance.now();
        rafId = requestAnimationFrame(frame);
      }
    }

    function frame(ts) {
      const dt = Math.min(0.05, Math.max(0.001, (ts - lastTs) / 1000));
      lastTs = ts;
      ctx.clearRect(0, 0, w, h);

      const alive = [];
      for (let i = 0; i < particles.length; i++) {
        const p = particles[i];
        p.life += dt;
        if (p.life >= p.maxLife) continue;

        p.vy += 430 * dt;
        p.vx *= 0.985;
        p.vz *= 0.985;
        p.x += p.vx * dt;
        p.y += p.vy * dt;
        p.z += p.vz * dt;
        p.rx += p.vrx * dt;
        p.ry += p.vry * dt;

        const t = p.life / p.maxLife;
        const alpha = (1 - t) * (1 - t);
        const persp = 420 / Math.max(120, 420 + p.z);
        const s = p.size * persp * (1 - t * 0.25);

        // Build 3D rotating crystal diamond quad
        const raw = [[0, -1.35, 0], [0.85, 0, 0.22], [0, 1.35, 0], [-0.85, 0, -0.22]];
        const pts = raw.map(([vx, vy, vz]) => {
          const [rx, ry, rz] = rot3D(vx * s, vy * s, vz * s, p.rx, p.ry, 0);
          return [p.x + rx, p.y + ry, rz];
        });

        const normalZ = Math.cos(p.rx) * Math.cos(p.ry);
        const spec = Math.max(0, Math.abs(normalZ));
        const faceCol = mixRgb(p.col, [255, 255, 255], spec * 0.55);

        ctx.beginPath();
        ctx.moveTo(pts[0][0], pts[0][1]);
        ctx.lineTo(pts[1][0], pts[1][1]);
        ctx.lineTo(pts[2][0], pts[2][1]);
        ctx.lineTo(pts[3][0], pts[3][1]);
        ctx.closePath();
        ctx.fillStyle = rgbStr(faceCol, alpha * 0.95);
        ctx.fill();
        ctx.strokeStyle = `rgba(255,255,255,${alpha * 0.65})`;
        ctx.lineWidth = 0.7;
        ctx.stroke();

        alive.push(p);
      }

      particles = alive;
      if (particles.length > 0) {
        rafId = requestAnimationFrame(frame);
      } else {
        rafId = 0;
        ctx.clearRect(0, 0, w, h);
      }
    }

    resize();
    window.addEventListener("resize", resize, { passive: true });
    return { spawn };
  }

  function createBg3DEngine(canvas) {
    if (!canvas) return null;
    const ctx = canvas.getContext("2d");
    if (!ctx) return null;

    const mesh = buildOctahedron(1);
    let pal = PALETTES[currentPalette] || PALETTES.aurora;
    let dpr = 1;
    let w = 0, h = 0;
    let rafId = 0;
    let lastTs = 0;
    let scrollTarget = 0;
    let scrollCur = 0;

    const shapes = Array.from({ length: 16 }, (_, i) => ({
      x: (Math.random() - 0.5) * 2.5,
      y: (Math.random() - 0.5) * 2.9,
      z: 0.6 + Math.random() * 2.4,
      size: 0.08 + Math.random() * 0.14,
      rx: Math.random() * Math.PI * 2,
      ry: Math.random() * Math.PI * 2,
      rz: Math.random() * Math.PI * 2,
      vrx: (Math.random() - 0.5) * 0.38,
      vry: (Math.random() - 0.5) * 0.45,
      bobAmp: 0.06 + Math.random() * 0.10,
      bobSpd: 0.35 + Math.random() * 0.55,
      phase: Math.random() * Math.PI * 2,
      kind: i % 3,
    }));

    function resize() {
      dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      w = window.innerWidth;
      h = window.innerHeight;
      canvas.width = Math.max(1, Math.floor(w * dpr));
      canvas.height = Math.max(1, Math.floor(h * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function drawFrame(timeSec) {
      ctx.clearRect(0, 0, w, h);
      const fov = Math.min(w, h) * 0.92;
      const cx = w * 0.5;
      const cy = h * 0.46;
      scrollCur += (scrollTarget - scrollCur) * 0.08;

      const sorted = shapes
        .map((s) => ({
          s,
          yOff: s.y + Math.sin(timeSec * s.bobSpd + s.phase) * s.bobAmp - (scrollCur * 0.00075) / (s.z * 0.65),
        }))
        .sort((a, b) => b.s.z - a.s.z);

      for (let i = 0; i < sorted.length; i++) {
        const { s, yOff } = sorted[i];
        const wrappedY = ((yOff + 1.9) % 3.8 + 3.8) % 3.8 - 1.9;
        const baseCol = s.kind === 0 ? pal.c1 : s.kind === 1 ? pal.c2 : pal.c3;
        const depthFade = Math.max(0.14, Math.min(0.68, 1.05 - s.z * 0.28));

        const tVerts = mesh.verts.map(([vx, vy, vz]) => {
          const [rx, ry, rz] = rot3D(vx * s.size, vy * s.size, vz * s.size, s.rx, s.ry, s.rz);
          return [s.x + rx, wrappedY + ry, s.z + rz];
        });

        const faces = mesh.faces
          .map((f) => {
            const v0 = tVerts[f[0]], v1 = tVerts[f[1]], v2 = tVerts[f[2]];
            const e1 = [v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2]];
            const e2 = [v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2]];
            const nx = e1[1] * e2[2] - e1[2] * e2[1];
            const ny = e1[2] * e2[0] - e1[0] * e2[2];
            const nz = e1[0] * e2[1] - e1[1] * e2[0];
            const nLen = Math.hypot(nx, ny, nz) || 1;
            const light = Math.max(0, (-0.35 * nx - 0.65 * ny - 0.65 * nz) / nLen);
            return {
              p0: project3D(v0[0], v0[1], v0[2], cx, cy, fov, 1.9),
              p1: project3D(v1[0], v1[1], v1[2], cx, cy, fov, 1.9),
              p2: project3D(v2[0], v2[1], v2[2], cx, cy, fov, 1.9),
              depth: (v0[2] + v1[2] + v2[2]) / 3,
              light,
              nz: nz / nLen,
            };
          })
          .sort((a, b) => b.depth - a.depth);

        for (let k = 0; k < faces.length; k++) {
          const fc = faces[k];
          if (fc.nz > 0.15) continue;
          const fillAlpha = depthFade * (pal.isLight ? 0.14 : 0.16) * (0.45 + fc.light * 0.9);
          const edgeAlpha = depthFade * (pal.isLight ? 0.24 : 0.28);
          ctx.beginPath();
          ctx.moveTo(fc.p0.sx, fc.p0.sy);
          ctx.lineTo(fc.p1.sx, fc.p1.sy);
          ctx.lineTo(fc.p2.sx, fc.p2.sy);
          ctx.closePath();
          ctx.fillStyle = rgbStr(mixRgb(baseCol, pal.edge, fc.light * 0.35), fillAlpha);
          ctx.fill();
          ctx.strokeStyle = rgbStr(baseCol, edgeAlpha);
          ctx.lineWidth = 0.8;
          ctx.stroke();
        }
      }
    }

    function loop(ts) {
      if (document.hidden) {
        rafId = 0;
        return;
      }
      const dt = Math.min(0.05, Math.max(0.001, (ts - lastTs) / 1000));
      lastTs = ts;
      for (let i = 0; i < shapes.length; i++) {
        shapes[i].rx += shapes[i].vrx * dt;
        shapes[i].ry += shapes[i].vry * dt;
      }
      drawFrame(ts / 1000);
      rafId = requestAnimationFrame(loop);
    }

    function start() {
      if (reducedMotion || rafId) return;
      lastTs = performance.now();
      rafId = requestAnimationFrame(loop);
    }

    resize();
    drawFrame(0);
    window.addEventListener("resize", () => { resize(); if (reducedMotion) drawFrame(0); }, { passive: true });
    window.addEventListener("scroll", () => { scrollTarget = window.scrollY || 0; }, { passive: true });
    document.addEventListener("visibilitychange", () => { if (!document.hidden) start(); });
    start();

    return {
      setPalette(name) {
        pal = PALETTES[name] || PALETTES.aurora;
        if (reducedMotion) drawFrame(0);
      },
    };
  }

  function createHero3DEngine(canvas) {
    if (!canvas) return null;
    const ctx = canvas.getContext("2d");
    if (!ctx) return null;

    const ico = buildIcosahedron(0.84);
    let pal = PALETTES[currentPalette] || PALETTES.aurora;
    let progress = 0;
    let progressTarget = 0;

    let rotX = 0.42;
    let rotY = 0.25;
    let velX = 0;
    let velY = 0.48;
    let dragging = false;
    let pointerId = null;
    let lastPx = 0, lastPy = 0;
    let downPx = 0, downPy = 0, downTime = 0;

    let pulseEnergy = 0;
    let shockwaves = [];
    let rafId = 0;
    let lastTs = 0;
    let size = 118;
    let dpr = 1;

    function resize() {
      const rect = canvas.getBoundingClientRect();
      size = rect.width || 118;
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.max(1, Math.round(size * dpr));
      canvas.height = Math.max(1, Math.round(size * dpr));
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function addRingSegments(drawList, cx, cy, fov, camDist, radius, segs, rRx, rRy, rRz, colorFn, widthBase) {
      let prevPt = null;
      for (let i = 0; i <= segs; i++) {
        const ang = (Math.PI * 2 * i) / segs - Math.PI / 2;
        const px = Math.cos(ang) * radius;
        const py = Math.sin(ang) * radius;
        const [rx, ry, rz] = rot3D(px, py, 0, rRx, rRy, rRz);
        const pt = project3D(rx, ry, rz, cx, cy, fov, camDist);
        if (prevPt) {
          const zAvg = (prevPt.z + pt.z) * 0.5;
          const style = colorFn((i - 0.5) / segs, zAvg);
          if (style) {
            drawList.push({
              z: zAvg,
              draw() {
                ctx.beginPath();
                ctx.moveTo(prevPt.sx, prevPt.sy);
                ctx.lineTo(pt.sx, pt.sy);
                ctx.strokeStyle = style.color;
                ctx.lineWidth = Math.max(0.8, widthBase * ((prevPt.scale + pt.scale) * 0.5 / (fov / camDist)));
                ctx.lineCap = "round";
                if (style.glow) {
                  ctx.shadowColor = style.glow;
                  ctx.shadowBlur = style.blur || 6;
                }
                ctx.stroke();
                ctx.shadowBlur = 0;
              },
            });
          }
        }
        prevPt = pt;
      }
    }

    function render(timeSec) {
      ctx.clearRect(0, 0, size, size);
      const cx = size * 0.5;
      const cy = size * 0.5;
      const fov = size * 1.48;
      const camDist = 3.85;

      // Soft ambient aura behind the 3D crystal
      const auraCol = progress > 0.98 ? pal.c2 : pal.c1;
      const auraR = size * (0.43 + pulseEnergy * 0.08);
      const aura = ctx.createRadialGradient(cx, cy, size * 0.05, cx, cy, auraR);
      aura.addColorStop(0, rgbStr(auraCol, pal.isLight ? 0.22 : 0.34 + pulseEnergy * 0.2));
      aura.addColorStop(0.55, rgbStr(pal.c3, pal.isLight ? 0.08 : 0.10));
      aura.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = aura;
      ctx.beginPath();
      ctx.arc(cx, cy, auraR, 0, Math.PI * 2);
      ctx.fill();

      const drawList = [];

      // 1. Transform 20-face crystal icosahedron
      const breathe = 1 + Math.sin(timeSec * 2.1) * 0.03 + pulseEnergy * 0.12;
      const tVerts = ico.verts.map(([x, y, z]) => {
        const [rx, ry, rz] = rot3D(x * breathe, y * breathe, z * breathe, rotX, rotY, timeSec * 0.14);
        return [rx, ry, rz];
      });
      const pVerts = tVerts.map(([x, y, z]) => project3D(x, y, z, cx, cy, fov, camDist));

      // Light vectors (key top-left-front, rim bottom-right-back)
      const lx = -0.45, ly = -0.62, lz = -0.64;
      const hx = -0.25, hy = -0.35, hz = -0.90;

      for (let i = 0; i < ico.faces.length; i++) {
        const [a, b, c] = ico.faces[i];
        const v0 = tVerts[a], v1 = tVerts[b], v2 = tVerts[c];
        const e1x = v1[0] - v0[0], e1y = v1[1] - v0[1], e1z = v1[2] - v0[2];
        const e2x = v2[0] - v0[0], e2y = v2[1] - v0[1], e2z = v2[2] - v0[2];
        let nx = e1y * e2z - e1z * e2y;
        let ny = e1z * e2x - e1x * e2z;
        let nz = e1x * e2y - e1y * e2x;
        const nLen = Math.hypot(nx, ny, nz) || 1;
        nx /= nLen; ny /= nLen; nz /= nLen;

        const zAvg = (v0[2] + v1[2] + v2[2]) / 3;
        const isFront = nz < 0;
        const p0 = pVerts[a], p1 = pVerts[b], p2 = pVerts[c];

        // Blinn-Phong diffuse + specular + rim
        const diff = Math.max(0, nx * lx + ny * ly + nz * lz);
        const spec = Math.pow(Math.max(0, nx * hx + ny * hy + nz * hz), 14);
        const rim = Math.pow(1 - Math.abs(nz), 2.2);
        const baseColor = mixRgb(pal.c1, pal.c2, progress * 0.85);
        const rimColor = mixRgb(pal.c3, baseColor, 0.35);

        const shaded = mixRgb(
          mixRgb(baseColor, rimColor, rim * 0.55),
          pal.edge,
          Math.min(1, spec * 0.92 + diff * 0.28 + pulseEnergy * 0.22)
        );
        const alpha = isFront
          ? (pal.isLight ? 0.52 + diff * 0.32 : 0.44 + diff * 0.38 + spec * 0.16)
          : (pal.isLight ? 0.12 : 0.15);

        drawList.push({
          z: zAvg,
          draw() {
            ctx.beginPath();
            ctx.moveTo(p0.sx, p0.sy);
            ctx.lineTo(p1.sx, p1.sy);
            ctx.lineTo(p2.sx, p2.sy);
            ctx.closePath();
            ctx.fillStyle = rgbStr(shaded, Math.min(0.95, alpha));
            ctx.fill();
            if (isFront) {
              ctx.strokeStyle = rgbStr(pal.edge, pal.isLight ? 0.52 : 0.38 + spec * 0.45);
              ctx.lineWidth = 0.85;
              ctx.stroke();
            }
          },
        });
      }

      // 2. Inner Glowing Energy Core Sphere at (0,0,0)
      drawList.push({
        z: 0,
        draw() {
          const coreR = size * (0.115 + progress * 0.03 + Math.sin(timeSec * 3.4) * 0.012 + pulseEnergy * 0.04);
          const cg = ctx.createRadialGradient(cx - coreR * 0.28, cy - coreR * 0.28, coreR * 0.1, cx, cy, coreR);
          cg.addColorStop(0, "rgba(255,255,255,0.95)");
          cg.addColorStop(0.45, rgbStr(mixRgb(pal.c1, pal.c2, progress), 0.82));
          cg.addColorStop(1, rgbStr(pal.c3, 0));
          ctx.fillStyle = cg;
          ctx.beginPath();
          ctx.arc(cx, cy, coreR, 0, Math.PI * 2);
          ctx.fill();
        },
      });

      // 3. Back/Front Z-sorted Gyroscopic Orbital Ring 1
      addRingSegments(
        drawList, cx, cy, fov, camDist,
        1.14, 28,
        1.12 + Math.sin(timeSec * 0.55) * 0.14, -0.35 + timeSec * 0.35, 0.22,
        (_u, z) => ({
          color: rgbStr(z < 0 ? pal.c1 : pal.c3, z < 0 ? 0.80 : 0.28),
          glow: z < 0 ? rgbStr(pal.c1, 0.65) : null,
          blur: 5,
        }),
        1.8
      );

      // 4. Back/Front Z-sorted Gyroscopic Orbital Ring 2
      addRingSegments(
        drawList, cx, cy, fov, camDist,
        1.27, 28,
        -0.96, 0.62 - timeSec * 0.28, -0.45,
        (_u, z) => ({
          color: rgbStr(z < 0 ? pal.c3 : pal.c2, z < 0 ? 0.68 : 0.22),
          glow: z < 0 ? rgbStr(pal.c3, 0.55) : null,
          blur: 4,
        }),
        1.35
      );

      // 5. Volumetric 3D Progress Halo (fills 0% -> 100%)
      addRingSegments(
        drawList, cx, cy, fov, camDist,
        1.42, 36,
        0.34 + rotX * 0.22, rotY * 0.24, 0,
        (u, z) => {
          const active = u <= progress;
          if (!active) {
            return { color: pal.ringBg, glow: null };
          }
          const col = mixRgb(pal.c1, pal.c2, u);
          return {
            color: rgbStr(col, z < 0 ? 0.98 : 0.72),
            glow: rgbStr(col, 0.8),
            blur: 8,
          };
        },
        4.2
      );

      // Hot spark at progress ring tip when 0 < progress < 1
      if (progress > 0.015 && progress < 0.995) {
        const ang = Math.PI * 2 * progress - Math.PI / 2;
        const [tx, ty, tz] = rot3D(
          Math.cos(ang) * 1.42, Math.sin(ang) * 1.42, 0,
          0.34 + rotX * 0.22, rotY * 0.24, 0
        );
        const tp = project3D(tx, ty, tz, cx, cy, fov, camDist);
        drawList.push({
          z: tz - 0.02,
          draw() {
            ctx.beginPath();
            ctx.arc(tp.sx, tp.sy, 4.2, 0, Math.PI * 2);
            ctx.fillStyle = "#ffffff";
            ctx.shadowColor = rgbStr(pal.c2, 1);
            ctx.shadowBlur = 12;
            ctx.fill();
            ctx.shadowBlur = 0;
          },
        });
      }

      // 6. 3 Orbiting 3D Glossy Satellite Spheres
      const sats = [
        { r: 1.14, a: timeSec * 1.35, rRx: 1.12 + Math.sin(timeSec * 0.55) * 0.14, rRy: -0.35 + timeSec * 0.35, rRz: 0.22, rad: 3.8, col: pal.c1 },
        { r: 1.27, a: -timeSec * 1.05 + 2.1, rRx: -0.96, rRy: 0.62 - timeSec * 0.28, rRz: -0.45, rad: 3.1, col: pal.c3 },
        { r: 1.04, a: timeSec * 0.85 + 4.2, rRx: 0.55, rRy: 1.1 + timeSec * 0.4, rRz: 0.65, rad: 2.9, col: pal.c2 },
      ];
      for (const st of sats) {
        const [sx, sy, sz] = rot3D(Math.cos(st.a) * st.r, Math.sin(st.a) * st.r, 0, st.rRx, st.rRy, st.rRz);
        const sp = project3D(sx, sy, sz, cx, cy, fov, camDist);
        const rad = st.rad * (sp.scale / (fov / camDist));
        drawList.push({
          z: sz,
          draw() {
            const sg = ctx.createRadialGradient(sp.sx - rad * 0.3, sp.sy - rad * 0.35, rad * 0.1, sp.sx, sp.sy, rad);
            sg.addColorStop(0, "#ffffff");
            sg.addColorStop(0.5, rgbStr(st.col, 0.96));
            sg.addColorStop(1, rgbStr(mixRgb(st.col, [0, 0, 0], 0.45), 0.9));
            ctx.beginPath();
            ctx.arc(sp.sx, sp.sy, rad, 0, Math.PI * 2);
            ctx.fillStyle = sg;
            ctx.shadowColor = rgbStr(st.col, 0.85);
            ctx.shadowBlur = sz < 0 ? 9 : 4;
            ctx.fill();
            ctx.shadowBlur = 0;
          },
        });
      }

      // Depth-sort back to front and paint!
      drawList.sort((a, b) => b.z - a.z);
      for (let i = 0; i < drawList.length; i++) {
        drawList[i].draw();
      }

      // Expanding 3D Shockwave Rings
      for (let i = shockwaves.length - 1; i >= 0; i--) {
        const sw = shockwaves[i];
        const alpha = Math.max(0, 1 - sw.t);
        const r = size * (0.24 + sw.t * 0.48);
        ctx.save();
        ctx.translate(cx, cy);
        ctx.scale(1, 0.56);
        ctx.beginPath();
        ctx.arc(0, 0, r, 0, Math.PI * 2);
        ctx.strokeStyle = rgbStr(sw.col, alpha * 0.9);
        ctx.lineWidth = Math.max(0.8, 3.2 * (1 - sw.t));
        ctx.stroke();
        ctx.restore();
      }
    }

    function loop(ts) {
      if (document.hidden) {
        rafId = 0;
        return;
      }
      const dt = Math.min(0.05, Math.max(0.001, (ts - lastTs) / 1000));
      lastTs = ts;

      progress += (progressTarget - progress) * Math.min(1, dt * 6.5);
      pulseEnergy *= Math.pow(0.08, dt);

      if (!dragging) {
        rotY += velY * dt;
        rotX += velX * dt;
        const baseVelY = 0.52 + pulseEnergy * 1.4;
        velY += (baseVelY - velY) * Math.min(1, dt * 2.2);
        velX *= Math.pow(0.22, dt);
        rotX += (0.42 - rotX) * Math.min(1, dt * 0.9);
      }

      for (let i = shockwaves.length - 1; i >= 0; i--) {
        shockwaves[i].t += dt * 1.85;
        if (shockwaves[i].t >= 1) shockwaves.splice(i, 1);
      }

      render(ts / 1000);
      rafId = requestAnimationFrame(loop);
    }

    function start() {
      if (reducedMotion || rafId) return;
      lastTs = performance.now();
      rafId = requestAnimationFrame(loop);
    }

    function pulse(strong = false) {
      pulseEnergy = Math.min(1.4, pulseEnergy + (strong ? 1.15 : 0.65));
      velY += strong ? 6.2 : 2.6;
      shockwaves.push({ t: 0, col: strong ? pal.c2 : pal.c1 });
      if (reducedMotion) render(0);
    }

    function celebrate() {
      pulse(true);
      shockwaves.push({ t: -0.14, col: pal.c3 });
      const rect = canvas.getBoundingClientRect();
      if (fx3d) fx3d.spawn(rect.left + rect.width / 2, rect.top + rect.height / 2, 26);
    }

    // Finger & mouse drag-to-spin physics
    canvas.addEventListener("pointerdown", (e) => {
      e.stopPropagation();
      dragging = true;
      pointerId = e.pointerId;
      lastPx = downPx = e.clientX;
      lastPy = downPy = e.clientY;
      downTime = performance.now();
      velX = 0;
      velY = 0;
      try { canvas.setPointerCapture(e.pointerId); } catch (_) {}
    });

    canvas.addEventListener("pointermove", (e) => {
      if (!dragging || e.pointerId !== pointerId) return;
      e.stopPropagation();
      const dx = e.clientX - lastPx;
      const dy = e.clientY - lastPy;
      lastPx = e.clientX;
      lastPy = e.clientY;
      rotY += dx * 0.018;
      rotX += dy * 0.018;
      velY = dx * 0.55;
      velX = dy * 0.55;
      if (reducedMotion) render(0);
    });

    function endDrag(e) {
      if (!dragging || e.pointerId !== pointerId) return;
      dragging = false;
      pointerId = null;
      const dist = Math.hypot(e.clientX - downPx, e.clientY - downPy);
      if (performance.now() - downTime < 230 && dist < 9) {
        haptic("medium");
        pulse(false);
        const rect = canvas.getBoundingClientRect();
        if (fx3d) fx3d.spawn(rect.left + rect.width / 2, rect.top + rect.height / 2, 12);
      }
    }

    canvas.addEventListener("pointerup", endDrag);
    canvas.addEventListener("pointercancel", endDrag);

    resize();
    render(0);
    window.addEventListener("resize", () => { resize(); if (reducedMotion) render(0); }, { passive: true });
    document.addEventListener("visibilitychange", () => { if (!document.hidden) start(); });
    start();

    return {
      setProgress(p) {
        progressTarget = Math.max(0, Math.min(1, p));
        if (reducedMotion) {
          progress = progressTarget;
          render(0);
        }
      },
      setPalette(name) {
        pal = PALETTES[name] || PALETTES.aurora;
        if (reducedMotion) render(0);
      },
      pulse,
      celebrate,
    };
  }

  // --- 3D Tumbling Crystal Confetti Burst ---
  function spawnSparkleBurst(clientX, clientY, count = 14) {
    if (reducedMotion || !fx3d) return;
    fx3d.spawn(clientX, clientY, count);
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

    const isHeroCanvas = (target) => target && (target.id === "hero3dCanvas" || (target.closest && target.closest(".hero-3d-viewport")));

    card.addEventListener("pointermove", (e) => {
      if (isHeroCanvas(e.target)) return;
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
        if (isHeroCanvas(e.target)) return;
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
        if (isHeroCanvas(e.target)) return;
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
    const arcEl = $("progressArc");
    if (arcEl) {
      const circumference = 194.78;
      arcEl.style.strokeDashoffset = String(circumference - (pct / 100) * circumference);
    }
    $("ringPercent").textContent = `${pct}%`;
    if (hero3d) hero3d.setProgress(pct / 100);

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
          spawnSparkleBurst(cx, cy, 14);
          if (hero3d) hero3d.pulse(false);
        }

        const wasRemainingOne = appState.stats.today_remaining_count === 1 && r.is_today && completing;
        showToast(wasRemainingOne ? L().toastAllDone : completing ? L().toastDone : L().toastRestored);

        if (wasRemainingOne) {
          setTimeout(() => {
            if (hero3d) hero3d.celebrate();
          }, 120);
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
    fx3d = createFx3DEngine($("fx3dCanvas"));
    bg3d = createBg3DEngine($("bg3dCanvas"));
    hero3d = createHero3DEngine($("hero3dCanvas"));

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
      if (hero3d) hero3d.setPalette(currentPalette);
    }

    try {
      const res = await apiCall("/api/bootstrap");
      if (pendingMutations === 0) {
        appState = res.state;
        saveStateCache(appState);
        $("splash").classList.add("hidden");
        $("appShell").classList.remove("hidden");
        renderAll();
        if (hero3d) {
          // Ensure canvas re-measures once appShell becomes visible
          requestAnimationFrame(() => window.dispatchEvent(new Event("resize")));
        }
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
