/* Spatial Aurora Glass + 3D Animated Logic for bot_notify Mini App (Instant Cache + 0ms Optimistic UI) */

(() => {
  const tg = window.Telegram && window.Telegram.WebApp ? window.Telegram.WebApp : null;
  const initData = tg ? tg.initData || "" : "";
  const tgUserId = (tg && tg.initDataUnsafe && tg.initDataUnsafe.user && tg.initDataUnsafe.user.id) || "guest";
  const CACHE_KEY = `bot_notify_state_v3_${tgUserId}`;
  const PALETTE_KEY = "bot_notify_palette_v2";

  const PALETTE_ORDER = ["horology", "ivory", "platinum", "champagne"];
  const PALETTES = {
    horology: {
      header: "#060608", bg: "#060608", light: false,
      sparks: ["#d4af37", "#f3dc96", "#ffffff", "#8f6d1b"],
      gold: [212, 175, 55], goldLight: [247, 228, 168], goldDark: [122, 92, 22],
      dial: [16, 16, 20], dialInner: [28, 26, 31], ivory: [251, 248, 240],
      hand: [245, 241, 232], caseDark: [22, 21, 25],
      c1: [212, 175, 55], c2: [243, 220, 150], c3: [255, 255, 255], edge: [255, 248, 226],
      ringBg: "rgba(255, 248, 226, 0.16)", isLight: false,
    },
    ivory: {
      header: "#f7f5f0", bg: "#f7f5f0", light: true,
      sparks: ["#b88c22", "#d9b24c", "#18181b", "#ffffff"],
      gold: [184, 140, 34], goldLight: [232, 198, 108], goldDark: [112, 82, 16],
      dial: [252, 250, 245], dialInner: [238, 232, 218], ivory: [20, 20, 24],
      hand: [22, 22, 26], caseDark: [226, 219, 205],
      c1: [184, 140, 34], c2: [217, 178, 76], c3: [24, 24, 27], edge: [255, 255, 255],
      ringBg: "rgba(17, 17, 20, 0.13)", isLight: true,
    },
    platinum: {
      header: "#050507", bg: "#050507", light: false,
      sparks: ["#ffffff", "#e5e7eb", "#d6b48c", "#71717a"],
      gold: [214, 180, 140], goldLight: [248, 246, 242], goldDark: [120, 114, 108],
      dial: [14, 14, 17], dialInner: [26, 26, 31], ivory: [255, 255, 255],
      hand: [255, 255, 255], caseDark: [24, 24, 28],
      c1: [229, 231, 235], c2: [214, 180, 140], c3: [255, 255, 255], edge: [255, 255, 255],
      ringBg: "rgba(255, 255, 255, 0.15)", isLight: false,
    },
    champagne: {
      header: "#0c0a08", bg: "#0c0a08", light: false,
      sparks: ["#e0b94f", "#f7e4a8", "#ffffff", "#9c7219"],
      gold: [224, 185, 79], goldLight: [252, 238, 190], goldDark: [130, 96, 20],
      dial: [22, 17, 12], dialInner: [38, 29, 20], ivory: [255, 251, 240],
      hand: [252, 245, 224], caseDark: [32, 25, 18],
      c1: [224, 185, 79], c2: [247, 228, 168], c3: [255, 255, 255], edge: [255, 246, 214],
      ringBg: "rgba(247, 228, 168, 0.16)", isLight: false,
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
      setPalette: "🎨 Стиль годинника",
      palNames: { horology: "Noir & Gold", ivory: "Ivory & Gold", platinum: "Onyx & Silver", champagne: "24K Velvet" },
      watchHint: "Прокрутіть або поверніть 3D ↻",
      watchDisassemble: "⚙️ Розібрати",
      watchAssemble: "⌚ Зібрати",
      toastTheme: (name) => `✨ Стиль: ${name}`,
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
      setPalette: "🎨 Стиль часов",
      palNames: { horology: "Noir & Gold", ivory: "Ivory & Gold", platinum: "Onyx & Silver", champagne: "24K Velvet" },
      watchHint: "Прокрутите или крутите 3D ↻",
      watchDisassemble: "⚙️ Разобрать",
      watchAssemble: "⌚ Собрать",
      toastTheme: (name) => `✨ Стиль: ${name}`,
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
  let currentPalette = "horology";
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
  let watch3d = null;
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
    if (tg && tg.colorScheme === "light") return "ivory";
    if (!tg && window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches) {
      return "ivory";
    }
    return "horology";
  }

  function applyPalette(name, persist = true) {
    const target = PALETTES[name] ? name : "horology";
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

    if (watch3d) watch3d.setPalette(target);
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

    let pal = PALETTES[currentPalette] || PALETTES.horology;
    let dpr = 1;
    let w = 0, h = 0;
    let rafId = 0;
    let lastTs = 0;
    let scrollTarget = 0;
    let scrollCur = 0;

    // Subtle floating gold horology micro-rings & ivory crystal specks
    const items = Array.from({ length: 22 }, (_, i) => ({
      x: (Math.random() - 0.5) * 2.4,
      y: (Math.random() - 0.5) * 3.0,
      z: 0.7 + Math.random() * 2.4,
      size: i < 9 ? (0.055 + Math.random() * 0.065) : (0.012 + Math.random() * 0.016),
      isRing: i < 9,
      rx: Math.random() * Math.PI * 2,
      ry: Math.random() * Math.PI * 2,
      vrx: (Math.random() - 0.5) * 0.34,
      vry: (Math.random() - 0.5) * 0.42,
      bobAmp: 0.04 + Math.random() * 0.08,
      bobSpd: 0.28 + Math.random() * 0.42,
      phase: Math.random() * Math.PI * 2,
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
      const fov = Math.min(w, h) * 0.9;
      const cx = w * 0.5;
      const cy = h * 0.46;
      scrollCur += (scrollTarget - scrollCur) * 0.08;

      for (let i = 0; i < items.length; i++) {
        const it = items[i];
        const rawY = it.y + Math.sin(timeSec * it.bobSpd + it.phase) * it.bobAmp - (scrollCur * 0.00075) / (it.z * 0.7);
        const y = ((rawY + 1.9) % 3.8 + 3.8) % 3.8 - 1.9;
        const fade = Math.max(0.12, Math.min(0.58, 1.0 - it.z * 0.28));

        if (it.isRing) {
          const segs = 18;
          ctx.beginPath();
          for (let s = 0; s <= segs; s++) {
            const a = (Math.PI * 2 * s) / segs;
            const [rx, ry, rz] = rot3D(Math.cos(a) * it.size, Math.sin(a) * it.size, 0, it.rx, it.ry, 0);
            const pt = project3D(it.x + rx, y + ry, it.z + rz, cx, cy, fov, 1.9);
            if (s === 0) ctx.moveTo(pt.sx, pt.sy);
            else ctx.lineTo(pt.sx, pt.sy);
          }
          ctx.strokeStyle = rgbStr(pal.gold, fade * (pal.isLight ? 0.32 : 0.30));
          ctx.lineWidth = 0.9;
          ctx.stroke();
        } else {
          const pt = project3D(it.x, y, it.z, cx, cy, fov, 1.9);
          const rad = Math.max(1.1, it.size * pt.scale);
          ctx.beginPath();
          ctx.arc(pt.sx, pt.sy, rad, 0, Math.PI * 2);
          const col = i % 2 === 0 ? pal.goldLight : pal.ivory;
          ctx.fillStyle = rgbStr(col, fade * (pal.isLight ? 0.28 : 0.45));
          ctx.fill();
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
      for (let i = 0; i < items.length; i++) {
        items[i].rx += items[i].vrx * dt;
        items[i].ry += items[i].vry * dt;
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
        pal = PALETTES[name] || PALETTES.horology;
        if (reducedMotion) drawFrame(0);
      },
    };
  }

  // =========================================================================
  // 7-Layer Real-Time 3D Mechanical Watch Assembly Engine (Scroll + Drag + Auto)
  // =========================================================================
  function createWatch3DEngine(canvas) {
    if (!canvas) return null;
    const ctx = canvas.getContext("2d");
    if (!ctx) return null;

    let pal = PALETTES[currentPalette] || PALETTES.horology;
    let activeTz = "Europe/Kyiv";
    let progress = 0;
    let progressTarget = 0;

    // Assembly / Explode state: 1.0 = exploded floating parts, 0.0 = locked inside watch case
    let explodeCur = reducedMotion ? 0.0 : 1.0;
    let entranceActive = !reducedMotion;
    let entranceTimer = 0;
    let manualExplode = false;
    let scrollYCur = 0;

    // 3D Camera Orbit
    let rotX = reducedMotion ? 0.22 : 0.62;
    let rotY = reducedMotion ? -0.18 : -0.48;
    let dragOffX = 0;
    let dragOffY = 0;
    let velX = 0;
    let velY = 0;
    let dragging = false;
    let pointerId = null;
    let lastPx = 0, lastPy = 0;
    let downPx = 0, downPy = 0, downTime = 0;

    let pulseEnergy = 0;
    let w = 320, h = 178, dpr = 1;
    let rafId = 0;
    let lastTs = 0;
    let cachedClock = { h: 12, m: 0, s: 0, fetchedAt: 0 };

    function getLiveTimeParts() {
      const nowMs = Date.now();
      if (nowMs - cachedClock.fetchedAt > 900) {
        try {
          const parts = new Intl.DateTimeFormat("en-GB", {
            timeZone: activeTz,
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
            hour12: false,
          }).formatToParts(new Date(nowMs));
          const map = {};
          for (const pt of parts) map[pt.type] = Number(pt.value);
          cachedClock = {
            h: (map.hour || 0) % 24,
            m: map.minute || 0,
            s: map.second || 0,
            fetchedAt: nowMs,
          };
        } catch (_) {
          const d = new Date(nowMs);
          cachedClock = { h: d.getHours(), m: d.getMinutes(), s: d.getSeconds(), fetchedAt: nowMs };
        }
      }
      const subSec = (nowMs % 1000) / 1000;
      return {
        h: cachedClock.h,
        m: cachedClock.m,
        s: cachedClock.s + subSec,
      };
    }

    function resize() {
      const rect = canvas.getBoundingClientRect();
      w = Math.max(200, rect.width || 320);
      h = Math.max(150, rect.height || 178);
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function wp(x, y, z, cx, cy, fov, camDist) {
      const [rx, ry, rz] = rot3D(x, y, z, rotX, rotY, 0);
      return project3D(rx, ry, rz, cx, cy, fov, camDist);
    }

    function drawPoly(pts, fill, stroke = null, lw = 1) {
      if (!pts.length) return;
      ctx.beginPath();
      ctx.moveTo(pts[0].sx, pts[0].sy);
      for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i].sx, pts[i].sy);
      ctx.closePath();
      if (fill) {
        ctx.fillStyle = fill;
        ctx.fill();
      }
      if (stroke) {
        ctx.strokeStyle = stroke;
        ctx.lineWidth = lw;
        ctx.stroke();
      }
    }

    function circlePts(ox, oy, oz, r, segs, cx, cy, fov, camDist) {
      const pts = [];
      for (let i = 0; i < segs; i++) {
        const a = (Math.PI * 2 * i) / segs;
        pts.push(wp(ox + Math.cos(a) * r, oy + Math.sin(a) * r, oz, cx, cy, fov, camDist));
      }
      return pts;
    }

    function drawExtrudedDisc(ox, oy, oz, r, thick, segs, fillTop, fillSide, strokeTop, cx, cy, fov, camDist) {
      const back = circlePts(ox, oy, oz - thick, r, segs, cx, cy, fov, camDist);
      const front = circlePts(ox, oy, oz, r, segs, cx, cy, fov, camDist);
      // Side rim wall
      for (let i = 0; i < segs; i++) {
        const n = (i + 1) % segs;
        drawPoly([back[i], back[n], front[n], front[i]], fillSide, null, 0);
      }
      drawPoly(front, fillTop, strokeTop, 1.0);
    }

    function draw3DGear(gx, gy, gz, outerR, innerR, teeth, spinAng, metalLight, metalMid, metalDark, cx, cy, fov, camDist) {
      const pts = [];
      const steps = teeth * 4;
      for (let i = 0; i < steps; i++) {
        const phase = i % 4;
        const a = spinAng + (Math.PI * 2 * i) / steps;
        const r = (phase === 1 || phase === 2) ? outerR : innerR;
        pts.push(wp(gx + Math.cos(a) * r, gy + Math.sin(a) * r, gz, cx, cy, fov, camDist));
      }
      // Subtle 3D thickness back shadow
      const backPts = [];
      for (let i = 0; i < steps; i++) {
        const phase = i % 4;
        const a = spinAng + (Math.PI * 2 * i) / steps;
        const r = (phase === 1 || phase === 2) ? outerR : innerR;
        backPts.push(wp(gx + Math.cos(a) * r, gy + Math.sin(a) * r, gz - 0.045, cx, cy, fov, camDist));
      }
      drawPoly(backPts, rgbStr(metalDark, 0.85), null, 0);

      const center = wp(gx, gy, gz, cx, cy, fov, camDist);
      const grad = ctx.createRadialGradient(
        center.sx - outerR * 12, center.sy - outerR * 12, 1,
        center.sx, center.sy, outerR * center.scale * 1.15
      );
      grad.addColorStop(0, rgbStr(metalLight, 0.98));
      grad.addColorStop(0.55, rgbStr(metalMid, 0.95));
      grad.addColorStop(1, rgbStr(metalDark, 0.95));
      drawPoly(pts, grad, rgbStr(metalLight, 0.65), 0.7);

      // Hollow cutout ring + 4 watchmaker spokes
      const holePts = circlePts(gx, gy, gz + 0.004, innerR * 0.68, 20, cx, cy, fov, camDist);
      drawPoly(holePts, rgbStr(pal.dial, 0.72), rgbStr(metalDark, 0.75), 0.65);

      for (let s = 0; s < 4; s++) {
        const a = spinAng + (Math.PI * s) / 2;
        const p1 = wp(gx + Math.cos(a) * innerR * 0.22, gy + Math.sin(a) * innerR * 0.22, gz + 0.006, cx, cy, fov, camDist);
        const p2 = wp(gx + Math.cos(a) * innerR * 0.70, gy + Math.sin(a) * innerR * 0.70, gz + 0.006, cx, cy, fov, camDist);
        ctx.beginPath();
        ctx.moveTo(p1.sx, p1.sy);
        ctx.lineTo(p2.sx, p2.sy);
        ctx.strokeStyle = rgbStr(metalLight, 0.92);
        ctx.lineWidth = Math.max(1.5, innerR * 5.2);
        ctx.lineCap = "round";
        ctx.stroke();
      }

      // Center pinion + jewel bearing
      const hubPts = circlePts(gx, gy, gz + 0.01, innerR * 0.25, 14, cx, cy, fov, camDist);
      drawPoly(hubPts, rgbStr(metalLight, 1), rgbStr(metalDark, 0.8), 0.6);
      const jewelPts = circlePts(gx, gy, gz + 0.014, innerR * 0.11, 10, cx, cy, fov, camDist);
      drawPoly(jewelPts, rgbStr(pal.goldLight, 0.95), null, 0);
    }

    function drawHand(angle, length, tail, width, z, color, edgeColor, cx, cy, fov, camDist) {
      const ca = Math.cos(angle), sa = Math.sin(angle);
      const nx = -sa, ny = ca;
      const tip = wp(ca * length, sa * length, z, cx, cy, fov, camDist);
      const left = wp(nx * width, ny * width, z, cx, cy, fov, camDist);
      const right = wp(-nx * width, -ny * width, z, cx, cy, fov, camDist);
      const back = wp(-ca * tail, -sa * tail, z, cx, cy, fov, camDist);
      drawPoly([back, left, tip, right], color, edgeColor, 0.7);
    }

    function render(timeSec) {
      ctx.clearRect(0, 0, w, h);
      const cx = w * 0.5;
      const cy = h * 0.50;
      const fov = Math.min(w * 0.95, h * 1.92);
      const camDist = 3.55;
      const e = explodeCur;

      // Ground studio contact shadow
      const shCenter = wp(0, 0.12, -1.25 * e - 0.16, cx, cy, fov, camDist);
      const shR = 1.02 * shCenter.scale;
      const sg = ctx.createRadialGradient(shCenter.sx, shCenter.sy, shR * 0.1, shCenter.sx, shCenter.sy, shR * 1.25);
      sg.addColorStop(0, pal.isLight ? "rgba(17,17,20,0.18)" : "rgba(0,0,0,0.68)");
      sg.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = sg;
      ctx.beginPath();
      ctx.ellipse(shCenter.sx, shCenter.sy, shR * 1.2, shR * 0.85, 0, 0, Math.PI * 2);
      ctx.fill();

      // Golden CAD axial alignment guide rails when exploded!
      if (e > 0.06) {
        ctx.save();
        ctx.setLineDash([3, 4]);
        ctx.strokeStyle = rgbStr(pal.gold, Math.min(0.45, e * 0.52));
        ctx.lineWidth = 0.85;
        const rails = [[0, 0], [0.95, 0], [-0.95, 0], [0, 0.95], [0, -0.95]];
        for (const [rx, ry] of rails) {
          const pA = wp(rx, ry, -1.22 * e, cx, cy, fov, camDist);
          const pB = wp(rx, ry, 1.12 * e, cx, cy, fov, camDist);
          ctx.beginPath();
          ctx.moveTo(pA.sx, pA.sy);
          ctx.lineTo(pB.sx, pB.sy);
          ctx.stroke();
        }
        ctx.restore();
      }

      // Dynamic Back-to-Front Z-Order of the 7 watch layers
      const zCase = -1.22 * e;
      const zG1 = -0.82 * e;
      const zG2 = -0.60 * e;
      const zG3 = -0.42 * e;
      const zDial = -0.10 * e;
      const zHands = 0.28 * e;
      const zBezel = 0.68 * e;
      const zCrystal = 1.12 * e;

      const t = getLiveTimeParts();
      const secAng = ((t.s / 60) * Math.PI * 2) - Math.PI / 2;
      const minAng = (((t.m + t.s / 60) / 60) * Math.PI * 2) - Math.PI / 2;
      const hrAng = ((((t.h % 12) + t.m / 60) / 12) * Math.PI * 2) - Math.PI / 2;

      const layers = [
        // LAYER 1: Caseback & Sculpted Gold Lugs
        {
          z: wp(0, 0, zCase, cx, cy, fov, camDist).z,
          draw() {
            const lugSpread = 0.18 * e;
            const lugW = 0.16;
            const lugs = [
              [[-0.46, -0.82 - lugSpread], [-0.30, -0.82 - lugSpread], [-0.28, -1.22 - lugSpread], [-0.44, -1.22 - lugSpread]],
              [[0.30, -0.82 - lugSpread], [0.46, -0.82 - lugSpread], [0.44, -1.22 - lugSpread], [0.28, -1.22 - lugSpread]],
              [[-0.44, 1.22 + lugSpread], [-0.28, 1.22 + lugSpread], [-0.30, 0.82 + lugSpread], [-0.46, 0.82 + lugSpread]],
              [[0.28, 1.22 + lugSpread], [0.44, 1.22 + lugSpread], [0.46, 0.82 + lugSpread], [0.30, 0.82 + lugSpread]],
            ];
            for (const lg of lugs) {
              const pts = lg.map(([lx, ly]) => wp(lx, ly, zCase - 0.02, cx, cy, fov, camDist));
              drawPoly(pts, rgbStr(pal.gold, 0.92), rgbStr(pal.goldLight, 0.72), 0.75);
              void lugW;
            }
            const cCenter = wp(0, 0, zCase, cx, cy, fov, camDist);
            const cGrad = ctx.createRadialGradient(
              cCenter.sx - 26, cCenter.sy - 26, 4,
              cCenter.sx, cCenter.sy, cCenter.scale * 1.15
            );
            cGrad.addColorStop(0, rgbStr(pal.goldLight, 0.96));
            cGrad.addColorStop(0.28, rgbStr(pal.gold, 0.95));
            cGrad.addColorStop(0.75, rgbStr(pal.caseDark, 0.98));
            cGrad.addColorStop(1, rgbStr(pal.goldDark, 0.98));
            drawExtrudedDisc(
              0, 0, zCase, 1.02, 0.11, 36,
              cGrad, rgbStr(pal.goldDark, 0.95), rgbStr(pal.goldLight, 0.55),
              cx, cy, fov, camDist
            );
          },
        },
        // LAYER 2A: Large Gold Mainspring Gear (flies in from left-top)
        {
          z: wp(-0.24 - 0.34 * e, -0.14 - 0.16 * e, zG1, cx, cy, fov, camDist).z,
          draw() {
            draw3DGear(
              -0.24 - 0.34 * e, -0.14 - 0.16 * e, zG1,
              0.44, 0.37, 16, timeSec * 0.55,
              pal.goldLight, pal.gold, pal.goldDark,
              cx, cy, fov, camDist
            );
          },
        },
        // LAYER 2B: Platinum/Ivory Escapement Gear (flies in from right-top)
        {
          z: wp(0.32 + 0.30 * e, -0.12 - 0.14 * e, zG2, cx, cy, fov, camDist).z,
          draw() {
            draw3DGear(
              0.32 + 0.30 * e, -0.12 - 0.14 * e, zG2,
              0.31, 0.25, 12, -timeSec * 0.92 + 0.2,
              pal.ivory, pal.goldLight, pal.goldDark,
              cx, cy, fov, camDist
            );
          },
        },
        // LAYER 2C: Tourbillon Gold Balance Wheel (visible through open-heart window even assembled!)
        {
          z: wp(0, 0.33 + 0.18 * e, zG3, cx, cy, fov, camDist).z,
          draw() {
            draw3DGear(
              0, 0.33 + 0.18 * e, zG3,
              0.27, 0.22, 14, timeSec * 2.1 + pulseEnergy * 2.5,
              pal.goldLight, pal.gold, pal.goldDark,
              cx, cy, fov, camDist
            );
          },
        },
        // LAYER 3: Open-Heart Sunburst Dial + 60 Ticks + 12 Raised Gold Batons
        {
          z: wp(0, 0, zDial, cx, cy, fov, camDist).z,
          draw() {
            const dCenter = wp(0, 0, zDial, cx, cy, fov, camDist);
            const dg = ctx.createRadialGradient(
              dCenter.sx - 18, dCenter.sy - 20, 4,
              dCenter.sx, dCenter.sy, dCenter.scale * 0.95
            );
            dg.addColorStop(0, rgbStr(pal.dialInner, 0.96));
            dg.addColorStop(1, rgbStr(pal.dial, 0.96));
            const dialPts = circlePts(0, 0, zDial, 0.90, 40, cx, cy, fov, camDist);
            drawPoly(dialPts, dg, rgbStr(pal.gold, 0.55), 0.9);

            // Open-heart tourbillon aperture window at 6 o'clock (reveals spinning gold gear)
            const ohPts = circlePts(0, 0.33, zDial + 0.008, 0.24, 24, cx, cy, fov, camDist);
            drawPoly(ohPts, rgbStr(pal.caseDark, pal.isLight ? 0.22 : 0.72), rgbStr(pal.goldLight, 0.92), 1.35);
            // Mini tourbillon gear peek inside window when assembled
            if (e < 0.35) {
              draw3DGear(
                0, 0.33, zDial + 0.012,
                0.20, 0.16, 12, timeSec * 2.2 + pulseEnergy * 2.5,
                pal.goldLight, pal.gold, pal.goldDark,
                cx, cy, fov, camDist
              );
            }

            // 60 precision minute ticks
            for (let m = 0; m < 60; m++) {
              if (m % 5 === 0) continue;
              const a = (Math.PI * 2 * m) / 60;
              const p1 = wp(Math.cos(a) * 0.80, Math.sin(a) * 0.80, zDial + 0.012, cx, cy, fov, camDist);
              const p2 = wp(Math.cos(a) * 0.85, Math.sin(a) * 0.85, zDial + 0.012, cx, cy, fov, camDist);
              ctx.beginPath();
              ctx.moveTo(p1.sx, p1.sy);
              ctx.lineTo(p2.sx, p2.sy);
              ctx.strokeStyle = rgbStr(pal.ivory, 0.36);
              ctx.lineWidth = 0.75;
              ctx.stroke();
            }

            // 12 Raised 3D Gold Hour Batons (fan out slightly on explode!)
            const bSpread = 0.15 * e;
            for (let hh = 0; hh < 12; hh++) {
              const a = (Math.PI * 2 * hh) / 12 - Math.PI / 2;
              const isCard = hh % 3 === 0;
              const rIn = (isCard ? 0.66 : 0.71) + bSpread;
              const rOut = 0.85 + bSpread;
              const p1 = wp(Math.cos(a) * rIn, Math.sin(a) * rIn, zDial + 0.025 + 0.04 * e, cx, cy, fov, camDist);
              const p2 = wp(Math.cos(a) * rOut, Math.sin(a) * rOut, zDial + 0.025 + 0.04 * e, cx, cy, fov, camDist);
              ctx.beginPath();
              ctx.moveTo(p1.sx, p1.sy);
              ctx.lineTo(p2.sx, p2.sy);
              ctx.strokeStyle = rgbStr(isCard ? pal.goldLight : pal.gold, 0.98);
              ctx.lineWidth = isCard ? 2.8 : 1.7;
              ctx.lineCap = "round";
              ctx.stroke();
            }
          },
        },
        // LAYER 4: Real-Time Timezone Dauphine Watch Hands
        {
          z: wp(0, 0, zHands, cx, cy, fov, camDist).z,
          draw() {
            // Hour hand (champagne gold)
            drawHand(hrAng, 0.48, 0.10, 0.042, zHands, rgbStr(pal.gold, 0.98), rgbStr(pal.goldLight, 0.8), cx, cy, fov, camDist);
            // Minute hand (ivory white)
            drawHand(minAng, 0.70, 0.12, 0.032, zHands + 0.08 * e + 0.015, rgbStr(pal.hand, 0.98), rgbStr(pal.goldLight, 0.65), cx, cy, fov, camDist);
            // Sweeping 24K seconds needle
            drawHand(secAng, 0.79, 0.20, 0.012, zHands + 0.16 * e + 0.03, rgbStr(pal.goldLight, 1), null, cx, cy, fov, camDist);
            // Center pinion cap
            const pinPts = circlePts(0, 0, zHands + 0.18 * e + 0.038, 0.058, 16, cx, cy, fov, camDist);
            drawPoly(pinPts, rgbStr(pal.goldLight, 1), rgbStr(pal.goldDark, 0.9), 0.8);
          },
        },
        // LAYER 5: Fluted 3D Gold Bezel + Sliding Winding Crown + Luminous Progress Arc
        {
          z: wp(0, 0, zBezel, cx, cy, fov, camDist).z,
          draw() {
            // Sliding 3D winding crown flying in at 3 o'clock!
            const crownX = 1.07 + 0.68 * e;
            const crPts = [
              wp(crownX - 0.09, -0.11, zBezel - 0.05, cx, cy, fov, camDist),
              wp(crownX + 0.10, -0.11, zBezel - 0.05, cx, cy, fov, camDist),
              wp(crownX + 0.10, 0.11, zBezel - 0.05, cx, cy, fov, camDist),
              wp(crownX - 0.09, 0.11, zBezel - 0.05, cx, cy, fov, camDist),
            ];
            drawPoly(crPts, rgbStr(pal.gold, 0.98), rgbStr(pal.goldLight, 0.9), 0.8);
            for (let g = -0.07; g <= 0.071; g += 0.035) {
              const g1 = wp(crownX - 0.08, g, zBezel - 0.04, cx, cy, fov, camDist);
              const g2 = wp(crownX + 0.09, g, zBezel - 0.04, cx, cy, fov, camDist);
              ctx.beginPath();
              ctx.moveTo(g1.sx, g1.sy);
              ctx.lineTo(g2.sx, g2.sy);
              ctx.strokeStyle = rgbStr(pal.goldDark, 0.72);
              ctx.lineWidth = 0.8;
              ctx.stroke();
            }

            // Outer fluted gold bezel ring
            const segs = 48;
            ctx.beginPath();
            for (let i = 0; i <= segs; i++) {
              const a = (Math.PI * 2 * i) / segs;
              const p = wp(Math.cos(a) * 0.97, Math.sin(a) * 0.97, zBezel, cx, cy, fov, camDist);
              if (i === 0) ctx.moveTo(p.sx, p.sy);
              else ctx.lineTo(p.sx, p.sy);
            }
            ctx.strokeStyle = rgbStr(pal.gold, 0.92);
            ctx.lineWidth = Math.max(4.5, 0.105 * fov / camDist);
            ctx.stroke();

            // Inner chamfered gold specular rim
            ctx.beginPath();
            for (let i = 0; i <= segs; i++) {
              const a = (Math.PI * 2 * i) / segs;
              const p = wp(Math.cos(a) * 0.91, Math.sin(a) * 0.91, zBezel + 0.015, cx, cy, fov, camDist);
              if (i === 0) ctx.moveTo(p.sx, p.sy);
              else ctx.lineTo(p.sx, p.sy);
            }
            ctx.strokeStyle = rgbStr(pal.goldLight, 0.85);
            ctx.lineWidth = 1.1;
            ctx.stroke();

            // Subtle progress track around bezel
            const progR = 1.10;
            ctx.beginPath();
            for (let i = 0; i <= 40; i++) {
              const a = (Math.PI * 2 * i) / 40 - Math.PI / 2;
              const p = wp(Math.cos(a) * progR, Math.sin(a) * progR, zBezel + 0.05, cx, cy, fov, camDist);
              if (i === 0) ctx.moveTo(p.sx, p.sy);
              else ctx.lineTo(p.sx, p.sy);
            }
            ctx.strokeStyle = pal.ringBg;
            ctx.lineWidth = 2.6;
            ctx.stroke();

            // Active luminous gold/ivory progress arc
            if (progress > 0.01) {
              const arcSegs = Math.max(2, Math.round(44 * progress));
              ctx.beginPath();
              for (let i = 0; i <= arcSegs; i++) {
                const u = (i / arcSegs) * progress;
                const a = Math.PI * 2 * u - Math.PI / 2;
                const p = wp(Math.cos(a) * progR, Math.sin(a) * progR, zBezel + 0.055, cx, cy, fov, camDist);
                if (i === 0) ctx.moveTo(p.sx, p.sy);
                else ctx.lineTo(p.sx, p.sy);
              }
              ctx.strokeStyle = rgbStr(pal.goldLight, 0.98);
              ctx.lineWidth = 3.2;
              ctx.lineCap = "round";
              ctx.shadowColor = rgbStr(pal.gold, 0.9);
              ctx.shadowBlur = 9;
              ctx.stroke();
              ctx.shadowBlur = 0;

              // Diamond tip spark
              const ta = Math.PI * 2 * progress - Math.PI / 2;
              const tp = wp(Math.cos(ta) * progR, Math.sin(ta) * progR, zBezel + 0.06, cx, cy, fov, camDist);
              ctx.beginPath();
              ctx.arc(tp.sx, tp.sy, 3.6, 0, Math.PI * 2);
              ctx.fillStyle = "#ffffff";
              ctx.shadowColor = rgbStr(pal.goldLight, 1);
              ctx.shadowBlur = 10;
              ctx.fill();
              ctx.shadowBlur = 0;
            }
          },
        },
        // LAYER 6: Domed Sapphire Crystal Lens + Diagonal Glare
        {
          z: wp(0, 0, zCrystal, cx, cy, fov, camDist).z,
          draw() {
            const gPts = circlePts(0, 0, zCrystal, 0.90, 36, cx, cy, fov, camDist);
            const gc = wp(0, 0, zCrystal, cx, cy, fov, camDist);
            const gg = ctx.createLinearGradient(gc.sx - 55, gc.sy - 55, gc.sx + 55, gc.sy + 55);
            gg.addColorStop(0, "rgba(255,255,255,0.22)");
            gg.addColorStop(0.32, "rgba(255,255,255,0.04)");
            gg.addColorStop(0.55, "rgba(255,255,255,0.14)");
            gg.addColorStop(1, "rgba(255,255,255,0.0)");
            drawPoly(gPts, gg, rgbStr(pal.ivory, 0.28 + 0.25 * e), 0.95);
          },
        },
      ];

      // Sort back-to-front by real 3D depth so orbiting behind the watch flips layers properly!
      layers.sort((a, b) => b.z - a.z);
      for (let i = 0; i < layers.length; i++) {
        layers[i].draw();
      }
    }

    function loop(ts) {
      if (document.hidden) {
        rafId = 0;
        return;
      }
      const dt = Math.min(0.05, Math.max(0.001, (ts - lastTs) / 1000));
      lastTs = ts;

      progress += (progressTarget - progress) * Math.min(1, dt * 6);
      pulseEnergy *= Math.pow(0.10, dt);

      // Entrance auto-assembly (~0.25s pause exploded, then glide smoothly into locked watch!)
      if (entranceActive) {
        entranceTimer += dt;
        if (entranceTimer > 1.85) {
          entranceActive = false;
        }
      }

      const scrollExplode = Math.max(0, Math.min(1, scrollYCur / 165));
      const targetExplode = Math.max(
        entranceActive && entranceTimer < 0.35 ? 1.0 : 0.0,
        manualExplode ? 1.0 : 0.0,
        scrollExplode
      );
      explodeCur += (targetExplode - explodeCur) * Math.min(1, dt * 5.2);

      if (!dragging) {
        // Gentle inertia damping back toward scroll/assembly showcase camera angle
        dragOffX += velX * dt;
        dragOffY += velY * dt;
        velX *= Math.pow(0.12, dt);
        velY *= Math.pow(0.12, dt);
        dragOffX *= Math.pow(0.28, dt);
        dragOffY *= Math.pow(0.28, dt);
      }

      const baseRotX = 0.14 + explodeCur * 0.56 + Math.sin(ts * 0.0007) * 0.04;
      const baseRotY = -0.10 - explodeCur * 0.44 + Math.cos(ts * 0.00055) * 0.08;
      rotX += (baseRotX + dragOffX - rotX) * Math.min(1, dt * 6.5);
      rotY += (baseRotY + dragOffY - rotY) * Math.min(1, dt * 6.5);

      render(ts / 1000);
      rafId = requestAnimationFrame(loop);
    }

    function start() {
      if (reducedMotion || rafId) return;
      lastTs = performance.now();
      rafId = requestAnimationFrame(loop);
    }

    function updateExplodeBtnUI() {
      const btn = $("watchExplodeBtn");
      if (!btn) return;
      const s = L();
      btn.textContent = manualExplode ? s.watchAssemble : s.watchDisassemble;
      btn.classList.toggle("active", manualExplode);
    }

    function toggleExplode() {
      manualExplode = !manualExplode;
      entranceActive = false;
      updateExplodeBtnUI();
      if (reducedMotion) {
        explodeCur = manualExplode ? 1.0 : 0.0;
        rotX = manualExplode ? 0.64 : 0.20;
        rotY = manualExplode ? -0.48 : -0.14;
        render(0);
      }
    }

    function pulse(strong = false) {
      pulseEnergy = Math.min(1.5, pulseEnergy + (strong ? 1.2 : 0.7));
      if (reducedMotion) render(0);
    }

    function celebrate() {
      pulse(true);
      const rect = canvas.getBoundingClientRect();
      if (fx3d) fx3d.spawn(rect.left + rect.width / 2, rect.top + rect.height / 2, 28);
    }

    // Drag-to-orbit 3D watch freely with finger or mouse
    canvas.addEventListener("pointerdown", (e) => {
      e.stopPropagation();
      dragging = true;
      entranceActive = false;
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
      dragOffY = Math.max(-1.45, Math.min(1.45, dragOffY + dx * 0.012));
      dragOffX = Math.max(-0.85, Math.min(0.85, dragOffX + dy * 0.010));
      velY = dx * 0.22;
      velX = dy * 0.18;
      if (reducedMotion) {
        rotX = 0.22 + dragOffX;
        rotY = -0.18 + dragOffY;
        render(0);
      }
    });

    function endDrag(e) {
      if (!dragging || e.pointerId !== pointerId) return;
      dragging = false;
      pointerId = null;
      const dist = Math.hypot(e.clientX - downPx, e.clientY - downPy);
      if (performance.now() - downTime < 240 && dist < 10) {
        haptic("medium");
        toggleExplode();
        pulse(false);
      }
    }

    canvas.addEventListener("pointerup", endDrag);
    canvas.addEventListener("pointercancel", endDrag);

    window.addEventListener("scroll", () => {
      scrollYCur = window.scrollY || 0;
      if (scrollYCur > 12) entranceActive = false;
    }, { passive: true });
    window.addEventListener("resize", () => { resize(); if (reducedMotion) render(0); }, { passive: true });
    document.addEventListener("visibilitychange", () => { if (!document.hidden) start(); });

    resize();
    render(0);
    updateExplodeBtnUI();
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
        pal = PALETTES[name] || PALETTES.horology;
        if (reducedMotion) render(0);
      },
      setTimezone(tz) {
        if (tz && tz !== activeTz) {
          activeTz = tz;
          cachedClock.fetchedAt = 0;
        }
      },
      syncLabels: updateExplodeBtnUI,
      toggleExplode,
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

    const isHeroCanvas = (target) => target && (target.id === "watch3dCanvas" || (target.closest && target.closest(".watch-stage")));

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
    $("ringPercent").textContent = `${pct}%`;
    const fillEl = $("heroProgressFill");
    if (fillEl) fillEl.style.width = `${pct}%`;
    const watchHintEl = $("watchHint");
    if (watchHintEl) watchHintEl.textContent = s.watchHint;
    if (watch3d) {
      watch3d.setTimezone(cfg.timezone || "Europe/Kyiv");
      watch3d.setProgress(pct / 100);
      watch3d.syncLabels();
    }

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
          if (watch3d) watch3d.pulse(false);
        }

        const wasRemainingOne = appState.stats.today_remaining_count === 1 && r.is_today && completing;
        showToast(wasRemainingOne ? L().toastAllDone : completing ? L().toastDone : L().toastRestored);

        if (wasRemainingOne) {
          setTimeout(() => {
            if (watch3d) watch3d.celebrate();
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
    $("palNameHorology").textContent = s.palNames.horology;
    $("palNameIvory").textContent = s.palNames.ivory;
    $("palNamePlatinum").textContent = s.palNames.platinum;
    $("palNameChampagne").textContent = s.palNames.champagne;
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

    const explodeBtn = $("watchExplodeBtn");
    if (explodeBtn) {
      explodeBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        haptic("medium");
        if (watch3d) watch3d.toggleExplode();
      });
    }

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
    watch3d = createWatch3DEngine($("watch3dCanvas"));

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
      if (watch3d) {
        watch3d.setPalette(currentPalette);
        requestAnimationFrame(() => window.dispatchEvent(new Event("resize")));
      }
    }

    try {
      const res = await apiCall("/api/bootstrap");
      if (pendingMutations === 0) {
        appState = res.state;
        saveStateCache(appState);
        $("splash").classList.add("hidden");
        $("appShell").classList.remove("hidden");
        renderAll();
        if (watch3d) {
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
