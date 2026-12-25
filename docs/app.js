/* ── I18N ─────────────────────────────────────────────────────── */
const I18N = {
  ru: {
    nav_desktops: "Окружения",
    nav_browsers: "Браузеры",
    nav_wallpapers: "Обои",
    nav_specs: "Система",
    nav_authors: "Авторы",
    nav_download: "Скачать",
    hero_h1: ["Arch Linux", "без возни с конфигами."],
    hero_p: "ChorOS (Chorus Linux) соединяет ядро CachyOS, собственный установщик на PyQt6, загрузчик Limine и чистую монохромную среду для работы и игр.",
    btn_download: "Скачать Live ISO",
    m_ram: "Мин. ОЗУ для Live ISO",
    m_de: "Окружения в установщике",
    m_lang: "Языков интерфейса",
    m_ws: "Столов в Hyprland",
    h1_t: "Драйвера и игры сразу",
    h1_d: "Выбор NVIDIA (open-dkms + Wayland modeset), AMD (Vulkan RADV) или Intel прямо в установщике. Steam, GameMode, MangoHud, Discord, Telegram и Spotify — галочками.",
    h2_t: "Limine + Dual-boot Windows 11",
    h2_d: "Стилизованный загрузчик Limine автоматически находит Windows 11 на общем EFI-разделе и бережно сохраняет её загрузочные файлы.",
    h3_t: "Обновления без переустановки",
    h3_d: "При запуске система тихо проверяет релизы GitHub, показывает список изменений и обновляется командой <code>choros-update</code> — без принуждения и сброса данных.",
    de_h2: "Четыре окружения в установщике",
    de_p: "Каждое настроено в единой монохромной тёмно-серо-белой палитре с 2K-обоями ChorOS Dark и полупрозрачным Alacritty.",
    de_kde_s: "Схема ChorOSMono, Dolphin, KCalc, KolourPaint и Wayland.",
    de_hypr_s: "Тайлинг с оболочкой Noctalia Shell и 10 рабочими столами.",
    de_gnome_s: "Тёмный режим prefer-dark с монохромным акцентом slate.",
    de_xfce_s: "Лёгкий рабочий стол с монохромным GTK — летает даже на 2 ГБ ОЗУ.",
    de_not_choros: "Взято не с ChorOS",
    click_zoom: "Клик для полноэкранного просмотра · ← →",
    br_h2: "Браузер по умолчанию на выбор",
    br_p: "Выбранный при установке браузер сразу привязывается к системе и глобальной клавише <code>Win + W</code>.",
    br_astra_s: "Встроенный AdBlock и оптимизация ОЗУ от TheLol1k.",
    br_lite_s: "Облегчённая сборка с минимальным потреблением памяти.",
    br_floria_s: "Умные наборы вкладок для работы, учёбы и игр от BellienSystem.",
    br_ff_s: "Классический открытый браузер со всеми расширениями.",
    wp_h2: "5 фирменных обоев в 2K",
    wp_p: "Все обои в чётком разрешении 2560×1440 лежат в <code>/usr/share/backgrounds/choros/</code>. Примерьте на живом рабочем столе или скройте UI:",
    wp_hide_ui: "Скрыть UI",
    wp_show_ui: "Показать UI",
    wp_dl: "Скачать 2K ↓",
    wp_open: "Открыть ↗",
    sp_h2: "Требования и управление",
    sp_p: "Live ISO работает даже на 2 ГБ ОЗУ. Нажмите на любую комбинацию ниже, чтобы проверить, как реагирует система.",
    req_h3: "Системные требования",
    req_cpu: "Процессор",
    req_ram: "Оперативная память",
    req_ram_v: "от 2 ГБ (рек. 4–8 ГБ)",
    req_disk: "Постоянная память",
    req_disk_v: "от 15 ГБ (рек. 32+ ГБ SSD)",
    req_gpu: "Видеокарта",
    req_gpu_v: "мин. GTX 600+ / любой AMD Radeon · рек. GTX 900+ / RX 400+",
    req_boot: "Загрузка",
    req_net: "Интернет",
    req_net_v: "Нужен при установке",
    req_lang: "Языки установщика",
    kb_h3: "Глобальные клавиши (все 4 DE)",
    kb_try: "кликабельно",
    kb_w: "Выбранный браузер",
    kb_e: "Файловый менеджер Dolphin",
    kb_term: "Полупрозрачный Alacritty",
    kb_close: "Закрыть окно",
    kb_lang: "Переключение раскладки",
    kb_ws: "10 столов (Hyprland + Noctalia)",
    au_h2: "Создатели проекта",
    au_p: "Открытая разработка на GitHub. Без корпораций, телеметрии и лишних прослоек.",
    au_1: "Создатель ChorOS (Chorus Linux) и Astra Browser",
    au_2: "Создатель ChorOS (Chorus Linux) и Floria Browser",
    final_h2: "Готовы попробовать Chorus Linux?",
    copy_lbl: "копировать",
    copied_lbl: "скопировано ✓",
  },
  en: {
    nav_desktops: "Desktops",
    nav_browsers: "Browsers",
    nav_wallpapers: "Wallpapers",
    nav_specs: "System",
    nav_authors: "Authors",
    nav_download: "Download",
    hero_h1: ["Arch Linux", "without config headaches."],
    hero_p: "ChorOS (Chorus Linux) pairs the CachyOS kernel with a native PyQt6 installer, themed Limine bootloader, and a clean monochrome workspace for daily work and gaming.",
    btn_download: "Download Live ISO",
    m_ram: "Min RAM for Live ISO",
    m_de: "Desktops in installer",
    m_lang: "Installer languages",
    m_ws: "Hyprland workspaces",
    h1_t: "Drivers & gaming out of the box",
    h1_d: "Pick NVIDIA (open-dkms + Wayland modeset), AMD (Vulkan RADV), or Intel right in the installer. Optional Steam, GameMode, MangoHud, Discord, Telegram, and Spotify.",
    h2_t: "Limine + Windows 11 Dual-boot",
    h2_d: "Themed Limine bootloader automatically detects Windows 11 on your shared EFI partition without touching Windows boot files.",
    h3_t: "In-place OTA updates",
    h3_d: "Quietly checks GitHub releases on login, shows what changed, and updates everything via <code>choros-update</code> without wiping user data.",
    de_h2: "Four desktops in the installer",
    de_p: "Every desktop ships with our unified dark-gray & white monochrome theme, 2K ChorOS Dark wallpaper, and semi-transparent Alacritty.",
    de_kde_s: "ChorOSMono color scheme, Dolphin, KCalc, KolourPaint & Wayland.",
    de_hypr_s: "Wayland tiling with Noctalia Shell and 10 persistent workspaces.",
    de_gnome_s: "Prefer-dark mode with monochrome slate accent.",
    de_xfce_s: "Lightweight monochrome GTK desktop — flies even on 2 GB RAM.",
    de_not_choros: "Not captured from ChorOS",
    click_zoom: "Click for fullscreen · ← →",
    br_h2: "Choose your default browser",
    br_p: "Your chosen browser is automatically set as system default and bound to <code>Win + W</code>.",
    br_astra_s: "Built-in AdBlock and low RAM usage by TheLol1k.",
    br_lite_s: "Ultra-lightweight Luna edition for maximum speed.",
    br_floria_s: "Smart tab sets for work, study, and gaming by BellienSystem.",
    br_ff_s: "Classic open-source browser from Arch extra.",
    wp_h2: "5 official 2K wallpapers",
    wp_p: "All 2560×1440 wallpapers are included at <code>/usr/share/backgrounds/choros/</code>. Preview them live or hide the UI:",
    wp_hide_ui: "Hide UI",
    wp_show_ui: "Show UI",
    wp_dl: "Download 2K ↓",
    wp_open: "Open ↗",
    sp_h2: "Requirements & shortcuts",
    sp_p: "The Live ISO runs smoothly even on 2 GB RAM. Click any shortcut below to test the system response.",
    req_h3: "System requirements",
    req_cpu: "Processor",
    req_ram: "Memory (RAM)",
    req_ram_v: "2 GB min (4–8 GB rec.)",
    req_disk: "Storage",
    req_disk_v: "15 GB min (32+ GB SSD rec.)",
    req_gpu: "Graphics (GPU)",
    req_gpu_v: "min GTX 600+ / any AMD Radeon · rec. GTX 900+ / RX 400+",
    req_boot: "Firmware",
    req_net: "Internet",
    req_net_v: "Required during install",
    req_lang: "Installer languages",
    kb_h3: "Global keybindings (all 4 DEs)",
    kb_try: "interactive",
    kb_w: "Launch default browser",
    kb_e: "Open Dolphin",
    kb_term: "Semi-transparent Alacritty",
    kb_close: "Close active window",
    kb_lang: "Switch keyboard layout",
    kb_ws: "10 workspaces (Hyprland + Noctalia)",
    au_h2: "Project creators",
    au_p: "Openly developed on GitHub. No corporations, telemetry, or bloat.",
    au_1: "Creator of ChorOS (Chorus Linux) & Astra Browser",
    au_2: "Creator of ChorOS (Chorus Linux) & Floria Browser",
    final_h2: "Ready to try Chorus Linux?",
    copy_lbl: "copy",
    copied_lbl: "copied ✓",
  }
};

const DE_ORDER = ["kde", "hyprland", "gnome", "xfce"];
const DES = {
  kde:      { idx: "01 / 04", title: "KDE Plasma 6",        tag: "SDDM · Wayland",     descKey: "de_kde_s",   img: "assets/desktops/kde.png",      aura: "radial-gradient(ellipse at center, rgba(47, 168, 255, 0.18), transparent 68%)" },
  hyprland: { idx: "02 / 04", title: "Hyprland + Noctalia", tag: "Wayland · 10 WS",    descKey: "de_hypr_s",  img: "assets/desktops/hyprland.png", aura: "radial-gradient(ellipse at center, rgba(138, 92, 255, 0.2), transparent 68%)" },
  gnome:    { idx: "03 / 04", title: "GNOME",               tag: "GDM · Wayland",      descKey: "de_gnome_s", img: "assets/desktops/gnome.png",    aura: "radial-gradient(ellipse at center, rgba(148, 163, 184, 0.16), transparent 68%)" },
  xfce:     { idx: "04 / 04", title: "Xfce 4.20",           tag: "LightDM · 2 GB RAM", descKey: "de_xfce_s",  img: "assets/desktops/xfce.png",     aura: "radial-gradient(ellipse at center, rgba(0, 240, 208, 0.17), transparent 68%)" },
};

const BRS = {
  astra:        { title: "Astra Browser",   img: "assets/browsers/astra-browser.png", url: "https://github.com/TheLol1k/Astra-Browser",       label: "github.com/TheLol1k/Astra-Browser ↗" },
  "astra-lite": { title: "Astra Lite",      img: "assets/browsers/astra-lite.png",    url: "https://github.com/TheLol1k/Astra-Browser",       label: "github.com/TheLol1k/Astra-Browser ↗" },
  floria:       { title: "Floria Browser",  img: "assets/browsers/floria.png",        url: "https://github.com/BellienSystem/Floria-Browser", label: "github.com/BellienSystem/Floria-Browser ↗" },
  firefox:      { title: "Mozilla Firefox", img: "assets/browsers/firefox.png?v=2",   url: "https://www.mozilla.org/firefox/",                label: "mozilla.org/firefox ↗" },
};

let lang = "ru";
let activeDe = "kde";

/* ── INTERACTIVE CHORUS ACOUSTIC WAVE CANVAS ──────────────────── */
(() => {
  const canvas = document.getElementById("chorus-canvas");
  if (!canvas || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const ctx = canvas.getContext("2d");
  let w = 0, h = 0, dpr = Math.min(window.devicePixelRatio || 1, 2);
  let mx = 0.5, my = 0.35, tx = 0.5, ty = 0.35;
  let scrollY = 0;

  function resize() {
    w = window.innerWidth;
    h = window.innerHeight;
    canvas.width = w * dpr;
    canvas.height = h * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  resize();
  window.addEventListener("resize", resize, { passive: true });
  window.addEventListener("pointermove", e => {
    tx = e.clientX / Math.max(w, 1);
    ty = e.clientY / Math.max(h, 1);
  }, { passive: true });
  window.addEventListener("scroll", () => { scrollY = window.scrollY; }, { passive: true });

  const waves = [
    { amp: 44, freq: 0.0022, speed: 0.00055, yBase: 0.24, width: 1.5, alpha: 0.22 },
    { amp: 32, freq: 0.0028, speed: 0.00042, yBase: 0.27, width: 1.0, alpha: 0.12 },
    { amp: 52, freq: 0.0018, speed: 0.00038, yBase: 0.78, width: 1.4, alpha: 0.16 },
    { amp: 28, freq: 0.0025, speed: 0.00062, yBase: 0.81, width: 0.9, alpha: 0.09 },
  ];

  function draw(t) {
    mx += (tx - mx) * 0.04;
    my += (ty - my) * 0.04;
    ctx.clearRect(0, 0, w, h);

    const grad = ctx.createLinearGradient(0, 0, w, 0);
    grad.addColorStop(0, "rgba(0, 240, 208, 0)");
    grad.addColorStop(0.28, "rgba(0, 240, 208, 0.9)");
    grad.addColorStop(0.62, "rgba(47, 168, 255, 0.85)");
    grad.addColorStop(0.85, "rgba(138, 92, 255, 0.85)");
    grad.addColorStop(1, "rgba(138, 92, 255, 0)");

    waves.forEach((wv, idx) => {
      ctx.beginPath();
      const baseY = h * wv.yBase - (scrollY * (0.04 + idx * 0.015)) % (h * 0.45);
      const pointerPull = (my - 0.5) * 45 * (idx % 2 === 0 ? 1 : -0.7);
      for (let x = 0; x <= w; x += 18) {
        const nx = x / w;
        const dist = Math.abs(nx - mx);
        const swell = Math.exp(-dist * dist * 10) * 26;
        const y = baseY
          + Math.sin(x * wv.freq + t * wv.speed + idx * 1.4) * (wv.amp + swell)
          + Math.cos(x * wv.freq * 0.5 - t * wv.speed * 0.8) * 14
          + pointerPull * Math.sin(nx * Math.PI);
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.strokeStyle = grad;
      ctx.globalAlpha = wv.alpha;
      ctx.lineWidth = wv.width;
      ctx.stroke();
    });
    ctx.globalAlpha = 1;
    requestAnimationFrame(draw);
  }
  requestAnimationFrame(draw);
})();

/* ── SCROLL PROGRESS + MORPHING HEADER + 3D STAGE + SCROLL-SPY ── */
const header = document.getElementById("site-header");
const progressBar = document.getElementById("scroll-progress");
const heroStage = document.getElementById("hero-stage");
const heroStageWrap = document.getElementById("hero-stage-wrap");
const navLinks = document.querySelectorAll("#main-nav a");
const trackedSections = Array.from(navLinks).map(a => document.getElementById(a.dataset.section)).filter(Boolean);

function onScroll() {
  const y = window.scrollY;
  header.classList.toggle("scrolled", y > 40);
  const max = Math.max(document.documentElement.scrollHeight - window.innerHeight, 1);
  progressBar.style.transform = `scaleX(${Math.min(y / max, 1)})`;

  if (heroStage && heroStageWrap && window.innerWidth > 900) {
    const rect = heroStageWrap.getBoundingClientRect();
    const progress = Math.max(0, Math.min(1, (window.innerHeight - rect.top) / (window.innerHeight * 0.78)));
    const rotX = (1 - progress) * 7.5;
    const scale = 0.965 + progress * 0.035;
    heroStage.style.transform = `rotateX(${rotX.toFixed(2)}deg) scale(${scale.toFixed(4)})`;
  }

  let currentId = "";
  for (const sec of trackedSections) {
    if (sec.getBoundingClientRect().top <= 220) currentId = sec.id;
  }
  navLinks.forEach(a => a.classList.toggle("active", a.dataset.section === currentId));
}
window.addEventListener("scroll", onScroll, { passive: true });
onScroll();

/* ── LIVE TYPING ALACRITTY WORKSPACES (1..4) ──────────────────── */
const WS_META = {
  "1": { cmd: "fastfetch",                 bar: "ChorOS · 7.3.9-1-chorus",      title: "alacritty — liveuser@choros-live" },
  "2": { cmd: "choros-update --check",     bar: "ChorOS · OTA Updater",         title: "alacritty — choros-update" },
  "3": { cmd: "cat /boot/limine.conf",     bar: "ChorOS · Limine Dual-boot",    title: "alacritty — /boot/limine.conf" },
  "4": { cmd: "cat ~/.config/hypr/hyprland.conf", bar: "ChorOS · Hyprland + Noctalia", title: "alacritty — hyprland.conf" },
};
let activeWs = "1";
let ffTimers = [];

function playWorkspace(wsId = activeWs) {
  activeWs = String(wsId);
  ffTimers.forEach(clearTimeout);
  ffTimers = [];

  const meta = WS_META[activeWs] || WS_META["1"];
  document.querySelectorAll("#hero-ws .ws-btn").forEach(b => b.classList.toggle("active", b.dataset.ws === activeWs));
  document.getElementById("hero-ws-title").textContent = meta.bar;
  document.getElementById("alacritty-title").textContent = meta.title;

  const cmdEl = document.getElementById("typed-cmd");
  const curEl = document.getElementById("cmd-cursor");
  const panes = document.querySelectorAll(".ws-pane");
  panes.forEach(p => {
    const isTarget = p.dataset.wsPane === activeWs;
    p.classList.toggle("active", isTarget);
    p.classList.remove("show");
    p.querySelectorAll(".ff-line").forEach(l => l.classList.remove("on"));
  });

  const activePane = document.querySelector(`.ws-pane[data-ws-pane="${activeWs}"]`);
  const lines = activePane ? activePane.querySelectorAll(".ff-line") : [];

  cmdEl.textContent = "";
  curEl.classList.remove("hidden");

  const cmd = meta.cmd;
  let i = 0;
  function typeNext() {
    if (i < cmd.length) {
      cmdEl.textContent += cmd[i++];
      ffTimers.push(setTimeout(typeNext, 34 + Math.random() * 26));
    } else {
      ffTimers.push(setTimeout(() => {
        curEl.classList.add("hidden");
        if (activePane) activePane.classList.add("show");
        lines.forEach((line, idx) => {
          ffTimers.push(setTimeout(() => line.classList.add("on"), idx * 34));
        });
      }, 150));
    }
  }
  ffTimers.push(setTimeout(typeNext, 220));
}

playWorkspace("1");
document.getElementById("replay-ff").addEventListener("click", () => playWorkspace(activeWs));
document.querySelectorAll("#hero-ws .ws-btn").forEach(btn => {
  btn.addEventListener("click", () => playWorkspace(btn.dataset.ws));
});

/* ── CURTAIN WIPE IMAGE TRANSITION (DIRECTIONAL + ZERO STALE) ── */
const wipeState = new WeakMap();
function wipeTo(stackId, src, alt, dir = 1) {
  const stack = document.getElementById(stackId);
  if (!stack) return;
  const current = stack.querySelector(".wipe-img.current");
  const incoming = stack.querySelector(".wipe-img.incoming");
  if (!current || !incoming) return;

  const state = wipeState.get(stack) || { seq: 0, timer: null, targetSrc: current.getAttribute("src") };
  if (state.targetSrc === src) return;

  if (state.timer) {
    clearTimeout(state.timer);
    state.timer = null;
    if (incoming.classList.contains("animating") && incoming.getAttribute("src")) {
      current.src = incoming.getAttribute("src");
      current.alt = incoming.alt;
    }
  }

  const mySeq = ++state.seq;
  state.targetSrc = src;
  wipeState.set(stack, state);

  incoming.onload = null;
  incoming.onerror = null;
  incoming.classList.remove("animating", "from-left");
  if (dir < 0) incoming.classList.add("from-left");
  incoming.setAttribute("aria-hidden", "false");

  const startAnim = () => {
    if ((wipeState.get(stack)?.seq) !== mySeq) return;
    void incoming.offsetWidth;
    incoming.classList.add("animating");
    state.timer = setTimeout(() => {
      if ((wipeState.get(stack)?.seq) !== mySeq) return;
      current.src = src;
      current.alt = alt;
      incoming.classList.remove("animating", "from-left");
      incoming.setAttribute("aria-hidden", "true");
      state.timer = null;
    }, 660);
  };

  incoming.onload = startAnim;
  incoming.src = src;
  incoming.alt = alt;
  if (incoming.complete && incoming.naturalWidth > 0) {
    incoming.onload = null;
    startAnim();
  }
}

/* ── DE FLIP PILL SWITCHER + AMBIENT AURA + ARROW KEYS ────────── */
const deTabs = document.getElementById("de-tabs");
const deIndicator = document.getElementById("de-indicator");
const deAura = document.getElementById("de-aura");

function positionDeIndicator(btn) {
  if (!btn || !deIndicator) return;
  deIndicator.style.width = `${btn.offsetWidth}px`;
  deIndicator.style.transform = `translateX(${btn.offsetLeft}px)`;
}

function selectDe(key, btn) {
  const prevIdx = DE_ORDER.indexOf(activeDe);
  const nextIdx = DE_ORDER.indexOf(key);
  const dir = nextIdx >= prevIdx ? 1 : -1;
  activeDe = key;
  const d = DES[key];
  deTabs.querySelectorAll(".pill-tab").forEach(b => {
    const on = b === btn;
    b.classList.toggle("active", on);
    b.setAttribute("aria-selected", on ? "true" : "false");
  });
  positionDeIndicator(btn);
  wipeTo("de-stack", d.img, d.title, dir);
  if (deAura) deAura.style.background = d.aura;
  document.getElementById("de-tag").textContent = d.tag;
  document.getElementById("de-desc").textContent = I18N[lang][d.descKey];
  document.getElementById("de-hud-idx").textContent = d.idx;
  document.getElementById("de-hud-title").textContent = d.title;
}

deTabs.querySelectorAll(".pill-tab").forEach(btn => {
  btn.addEventListener("click", () => selectDe(btn.dataset.de, btn));
});
window.addEventListener("load", () => positionDeIndicator(deTabs.querySelector(".pill-tab.active")));
window.addEventListener("resize", () => positionDeIndicator(deTabs.querySelector(".pill-tab.active")));
setTimeout(() => positionDeIndicator(deTabs.querySelector(".pill-tab.active")), 80);

document.addEventListener("keydown", e => {
  if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
  const sec = document.getElementById("desktops");
  if (!sec) return;
  const r = sec.getBoundingClientRect();
  if (r.top > window.innerHeight || r.bottom < 0) return;
  const idx = DE_ORDER.indexOf(activeDe);
  const next = DE_ORDER[(idx + (e.key === "ArrowRight" ? 1 : -1) + DE_ORDER.length) % DE_ORDER.length];
  const btn = deTabs.querySelector(`[data-de="${next}"]`);
  if (btn) selectDe(next, btn);
});

/* ── BROWSER SWITCHER ─────────────────────────────────────────── */
document.querySelectorAll("#br-list .br-row").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll("#br-list .br-row").forEach(b => b.classList.toggle("active", b === btn));
    const b = BRS[btn.dataset.br];
    wipeTo("br-stack", b.img, b.title);
    document.getElementById("br-hud-title").textContent = b.title;
    const link = document.getElementById("br-hud-link");
    link.href = b.url;
    link.textContent = b.label;
  });
});

/* ── INTERACTIVE 2K WALLPAPER STUDIO ──────────────────────────── */
let activeWp = "assets/wallpapers/choros-dark.jpg?v=3";
const wpDesktop = document.getElementById("wp-desktop");
const wpToggleUi = document.getElementById("wp-toggle-ui");
const wpDlBtn = document.getElementById("wp-dl-btn");

document.querySelectorAll("#wp-strip .wp-thumb").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll("#wp-strip .wp-thumb").forEach(b => b.classList.toggle("active", b === btn));
    activeWp = btn.dataset.wp;
    wipeTo("wp-stack", activeWp, btn.dataset.name);
    document.getElementById("wp-active-file").textContent = btn.dataset.file;
    wpDlBtn.href = activeWp;
    wpDlBtn.download = btn.dataset.file;
  });
});

wpToggleUi.addEventListener("click", () => {
  const hidden = wpDesktop.classList.toggle("ui-hidden");
  wpToggleUi.textContent = hidden ? I18N[lang].wp_show_ui : I18N[lang].wp_hide_ui;
});

function updateClocks() {
  const t = new Date().toTimeString().slice(0, 5);
  document.querySelectorAll(".hero-clock").forEach(el => { el.textContent = t; });
}
updateClocks();
setInterval(updateClocks, 15000);

/* ── SUBTLE WEIGHTED 3D TILT + MAGNETIC BUTTONS ───────────────── */
if (window.matchMedia("(pointer: fine)").matches) {
  document.querySelectorAll(".tilt-frame").forEach(frame => {
    frame.addEventListener("pointermove", e => {
      const r = frame.getBoundingClientRect();
      const px = (e.clientX - r.left) / r.width - 0.5;
      const py = (e.clientY - r.top) / r.height - 0.5;
      frame.style.transform = `perspective(1200px) rotateX(${(-py * 3).toFixed(2)}deg) rotateY(${(px * 3).toFixed(2)}deg)`;
    });
    frame.addEventListener("pointerleave", () => {
      frame.style.transform = "perspective(1200px) rotateX(0deg) rotateY(0deg)";
    });
  });

  document.querySelectorAll(".magnetic").forEach(btn => {
    btn.addEventListener("pointermove", e => {
      const r = btn.getBoundingClientRect();
      const x = (e.clientX - r.left - r.width / 2) * 0.14;
      const y = (e.clientY - r.top - r.height / 2) * 0.18;
      btn.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
    });
    btn.addEventListener("pointerleave", () => {
      btn.style.transform = "translate(0, 0)";
    });
  });
}

/* ── INTERACTIVE KEYBINDINGS OSD ──────────────────────────────── */
let osdTimer = null;
const osd = document.getElementById("osd-toast");
const osdText = document.getElementById("osd-text");

function showOsd(msg) {
  osdText.textContent = msg;
  osd.classList.add("show");
  clearTimeout(osdTimer);
  osdTimer = setTimeout(() => osd.classList.remove("show"), 2200);
}

document.querySelectorAll(".kb-row").forEach(row => {
  row.addEventListener("click", () => {
    showOsd(lang === "ru" ? row.dataset.osd : row.dataset.osdEn);
  });
});

/* ── COPY CHOROS-UPDATE COMMAND ───────────────────────────────── */
document.getElementById("copy-update-cmd").addEventListener("click", () => {
  navigator.clipboard?.writeText("choros-update").catch(() => {});
  const badge = document.getElementById("copy-badge");
  badge.textContent = I18N[lang].copied_lbl;
  showOsd("Copied: choros-update");
  setTimeout(() => { badge.textContent = I18N[lang].copy_lbl; }, 1800);
});

/* ── LANGUAGE SWITCHER ────────────────────────────────────────── */
const langSwitch = document.getElementById("lang-switch");
document.querySelectorAll("#lang-switch .lang-opt").forEach(btn => {
  btn.addEventListener("click", () => {
    const next = btn.dataset.lang;
    if (next === lang) return;
    lang = next;
    document.documentElement.lang = lang;
    langSwitch.classList.toggle("en", lang === "en");
    document.querySelectorAll("#lang-switch .lang-opt").forEach(b => b.classList.toggle("active", b === btn));

    document.querySelectorAll("[data-i18n]").forEach(el => {
      const k = el.dataset.i18n;
      if (I18N[lang][k]) el.innerHTML = I18N[lang][k];
    });

    const h1 = document.getElementById("hero-title");
    const lines = I18N[lang].hero_h1;
    h1.innerHTML = lines.map((line, i) =>
      `<span class="mask-wrap"><span class="mask-line ${i === 1 ? "hero-accent-line" : ""}" style="--d:${i * 70}ms">${line}</span></span>`
    ).join("");

    document.getElementById("de-desc").textContent = I18N[lang][DES[activeDe].descKey];
    wpToggleUi.textContent = wpDesktop.classList.contains("ui-hidden") ? I18N[lang].wp_show_ui : I18N[lang].wp_hide_ui;
    positionDeIndicator(deTabs.querySelector(".pill-tab.active"));
  });
});

/* ── LIGHTBOX ─────────────────────────────────────────────────── */
const lb = document.getElementById("lightbox");
const lbImg = document.getElementById("lb-img");
function openLb(src) {
  lbImg.src = src;
  lb.classList.add("open");
  lb.setAttribute("aria-hidden", "false");
}
const closeLb = () => {
  lb.classList.remove("open");
  lb.setAttribute("aria-hidden", "true");
};

document.querySelectorAll(".zoomable").forEach(img => {
  img.addEventListener("click", () => openLb(img.src));
});
document.getElementById("wp-expand-btn").addEventListener("click", () => openLb(activeWp));
document.getElementById("lb-close").addEventListener("click", closeLb);
lb.addEventListener("click", e => { if (e.target === lb) closeLb(); });
document.addEventListener("keydown", e => { if (e.key === "Escape") closeLb(); });

/* ── SCROLL REVEAL + METRIC COUNT-UP + POINTER SPOTLIGHT ──────── */
const io = new IntersectionObserver(entries => {
  entries.forEach(e => {
    if (e.isIntersecting) {
      e.target.classList.add("visible");
      io.unobserve(e.target);
    }
  });
}, { threshold: 0.12 });
document.querySelectorAll(".reveal-up").forEach(el => io.observe(el));

const metricEls = document.querySelectorAll(".metric-val[data-count]");
const metricIo = new IntersectionObserver(entries => {
  entries.forEach(e => {
    if (!e.isIntersecting) return;
    const el = e.target;
    const target = Number(el.dataset.count);
    const suffix = el.dataset.suffix || "";
    const start = performance.now();
    const dur = 750;
    function tick(now) {
      const p = Math.min((now - start) / dur, 1);
      const eased = 1 - Math.pow(1 - p, 3);
      el.textContent = `${Math.round(target * eased)}${suffix}`;
      if (p < 1) requestAnimationFrame(tick);
      else el.textContent = `${target}${suffix}`;
    }
    requestAnimationFrame(tick);
    metricIo.unobserve(el);
  });
}, { threshold: 0.4 });
metricEls.forEach(el => metricIo.observe(el));

document.querySelectorAll(".manifesto-row, .author-entry").forEach(el => {
  el.addEventListener("pointermove", e => {
    const r = el.getBoundingClientRect();
    el.style.setProperty("--mx", `${e.clientX - r.left}px`);
    el.style.setProperty("--my", `${e.clientY - r.top}px`);
  });
});

/* ── LIVE GITHUB LATEST RELEASE ───────────────────────────────── */
fetch("https://api.github.com/repos/TheLol1k/Chorus-Linux/releases/latest")
  .then(r => r.ok ? r.json() : null)
  .then(data => {
    if (!data || !data.tag_name) return;
    document.getElementById("release-ver").textContent = data.tag_name;
    const iso = (data.assets || []).find(a => a.name.endsWith(".iso"));
    if (iso) {
      const gb = (iso.size / (1024 ** 3)).toFixed(2);
      ["hero-dl-btn", "nav-dl", "final-dl-btn"].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.href = iso.browser_download_url;
      });
      document.getElementById("hero-dl-meta").textContent = `${gb} GB`;
      document.getElementById("final-dl-meta").textContent = `${gb} GB`;
      document.getElementById("meta-size").textContent = `${gb} GB ISO`;
    }
  })
  .catch(() => {});
