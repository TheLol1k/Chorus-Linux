#!/usr/bin/env python3
"""
ChorOS (Chorus Linux) — First Start Guide v3.0 (Glass Monolith Edition)
Ultra-clean translucent frosted-glass GTK4 + libadwaita onboarding with:
- Real compositor transparency & Hyprland Kawase blur
- 60fps Cairo cursor spotlight + harmonic acoustic ribbons + rotating emblem aura
- Left VisionOS-style glass rail + smooth spring/cubic transitions
- Full-bleed 2K wallpaper cinema stage + filmstrip
- Live 2K-backed Alacritty glass preview & interactive DE-adaptive Bar Studio
- Backlit 3D mechanical keycap trainer with live key readout
"""
import argparse
import math
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("Gdk", "4.0")
from gi.repository import Adw, Gdk, Gio, GLib, Gtk

WALLPAPER_DIRS = [
    Path("/usr/share/backgrounds/choros"),
    Path(__file__).resolve().parent.parent.parent / "assets" / "wallpapers",
]

LOGO_CANDIDATES = [
    Path("/usr/share/pixmaps/choros-logo-white.svg"),
    Path("/usr/share/pixmaps/choros-logo.svg"),
    Path(__file__).resolve().parent.parent.parent / "assets" / "choros-logo-white.svg",
]

WALLPAPERS = [
    ("choros-dark.jpg", "ChorOS Dark", "Фирменный чёрный 2K", "Signature dark 2K"),
    ("choros-waves.jpg", "Neon Waves", "Неоновые волны 2K", "Neon waves 2K"),
    ("choros-mountains.jpg", "Mountains", "Минимализм гор 2K", "Minimal mountains 2K"),
    ("choros-synthwave.jpg", "Synthwave", "Ретро-волна 2K", "Retro synthwave 2K"),
    ("choros-light.jpg", "Light Minimal", "Светлый минимал 2K", "Clean light 2K"),
]

STATE_DIR = Path.home() / ".local" / "state" / "choros"
DONE_FLAG = STATE_DIR / "welcome-done"

SCHEME_RGB = {
    "m3-monochrome": (0.95, 0.96, 1.00),
    "m3-tonal-spot": (0.28, 0.78, 0.98),
    "vibrant":       (0.72, 0.42, 0.98),
    "soft":          (0.22, 0.86, 0.76),
    "muted":         (0.62, 0.70, 0.82),
}


def find_logo() -> Path | None:
    for p in LOGO_CANDIDATES:
        if p.exists():
            return p
    return None


def find_wallpaper(filename: str) -> Path | None:
    for d in WALLPAPER_DIRS:
        p = d / filename
        if p.exists():
            return p
    return None


def detect_de(override: str | None = None) -> str:
    if override in ("hyprland", "kde", "gnome", "xfce"):
        return override
    if os.environ.get("HYPRLAND_INSTANCE_SIGNATURE"):
        return "hyprland"
    joined = " ".join([
        os.environ.get("XDG_CURRENT_DESKTOP", ""),
        os.environ.get("XDG_SESSION_DESKTOP", ""),
        os.environ.get("DESKTOP_SESSION", ""),
    ]).lower()
    if "hypr" in joined:
        return "hyprland"
    if "kde" in joined or "plasma" in joined:
        return "kde"
    if "gnome" in joined:
        return "gnome"
    if "xfce" in joined:
        return "xfce"
    return "hyprland"


def detect_lang() -> str:
    lang = (os.environ.get("LC_ALL") or os.environ.get("LANG") or "ru").lower()
    return "ru" if lang.startswith(("ru", "uk", "be", "kk")) else "en"


def get_sys_info() -> dict:
    kernel = "chorus"
    try:
        kernel = subprocess.check_output(["uname", "-r"], text=True).strip()
    except Exception:
        pass
    version = "v2.5.0"
    vf = Path("/etc/choros/version")
    if vf.exists():
        version = vf.read_text(errors="ignore").strip() or version
    browser = "Astra Browser"
    bf = Path("/etc/choros/browser")
    if bf.exists():
        b = bf.read_text(errors="ignore").strip()
        bmap = {
            "astra-browser": "Astra Browser",
            "astra-lite": "Astra Lite",
            "floria": "Floria Browser",
            "firefox": "Mozilla Firefox",
        }
        browser = bmap.get(b, b or browser)
    return {"kernel": kernel, "version": version, "browser": browser}


def run_bg(cmd: list[str]) -> None:
    try:
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    except Exception:
        pass


def run_sync(cmd: list[str]) -> bool:
    try:
        res = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=8)
        return res.returncode == 0
    except Exception:
        return False


def cmd_exists(name: str) -> bool:
    return shutil.which(name) is not None


# ── Live DE Adapters ──────────────────────────────────────────────────────────

def apply_wallpaper(de: str, path: Path) -> bool:
    p = str(path)
    if de == "hyprland":
        ok = False
        if cmd_exists("noctalia"):
            ok = run_sync(["noctalia", "msg", "wallpaper-set", p])
            run_bg(["noctalia", "msg", "greeter-sync"])
        if cmd_exists("swaybg"):
            run_sync(["pkill", "-x", "swaybg"])
            run_bg(["swaybg", "-i", p, "-m", "fill"])
            ok = True
        return ok
    if de == "kde":
        return cmd_exists("plasma-apply-wallpaperimage") and run_sync(["plasma-apply-wallpaperimage", p])
    if de == "gnome":
        if cmd_exists("gsettings"):
            uri = f"file://{p}"
            run_sync(["gsettings", "set", "org.gnome.desktop.background", "picture-uri", uri])
            run_sync(["gsettings", "set", "org.gnome.desktop.background", "picture-uri-dark", uri])
            run_sync(["gsettings", "set", "org.gnome.desktop.screensaver", "picture-uri", uri])
            return True
        return False
    if de == "xfce":
        if cmd_exists("xfconf-query"):
            try:
                props = subprocess.check_output(["xfconf-query", "-c", "xfce4-desktop", "-l"], text=True).splitlines()
                mons = set(["monitor0", "monitorVirtual-1"])
                for line in props:
                    m = re.match(r"^/backdrop/screen0/(monitor[^/]+)/", line)
                    if m:
                        mons.add(m.group(1))
                    if line.endswith("last-image"):
                        run_sync(["xfconf-query", "-c", "xfce4-desktop", "-p", line, "-s", p])
                if cmd_exists("xrandr"):
                    for ln in subprocess.check_output(["xrandr", "--query"], text=True).splitlines():
                        if " connected" in ln:
                            mons.add("monitor" + ln.split()[0])
                for mon in mons:
                    for ws in ("workspace0", "workspace1", "workspace2", "workspace3"):
                        run_sync(["xfconf-query", "-c", "xfce4-desktop", "-p", f"/backdrop/screen0/{mon}/{ws}/last-image", "-n", "-t", "string", "-s", p])
                        run_sync(["xfconf-query", "-c", "xfce4-desktop", "-p", f"/backdrop/screen0/{mon}/{ws}/image-style", "-n", "-t", "int", "-s", "5"])
                return True
            except Exception:
                return False
    return False


def apply_theme(de: str, mode: str, scheme: str) -> bool:
    if de == "hyprland":
        if cmd_exists("noctalia"):
            run_sync(["noctalia", "msg", "theme-mode-set", mode])
            run_sync(["noctalia", "msg", "color-scheme-set", "wallpaper", scheme])
            run_bg(["noctalia", "msg", "greeter-sync"])
            return True
        return False
    if de == "kde":
        if mode == "light":
            run_sync(["plasma-apply-lookandfeel", "-a", "org.kde.breeze.desktop"])
            run_sync(["plasma-apply-colorscheme", "BreezeLight"])
        else:
            run_sync(["plasma-apply-lookandfeel", "-a", "org.kde.breezedark.desktop"])
            run_sync(["plasma-apply-colorscheme", "ChorOSMono" if scheme == "m3-monochrome" else "BreezeDark"])
        return True
    if de == "gnome":
        if cmd_exists("gsettings"):
            run_sync(["gsettings", "set", "org.gnome.desktop.interface", "color-scheme", "prefer-light" if mode == "light" else "prefer-dark"])
            run_sync(["gsettings", "set", "org.gnome.desktop.interface", "gtk-theme", "Adwaita" if mode == "light" else "Adwaita-dark"])
            accent_map = {"m3-monochrome": "slate", "m3-tonal-spot": "blue", "vibrant": "purple", "soft": "teal", "muted": "slate"}
            run_sync(["gsettings", "set", "org.gnome.desktop.interface", "accent-color", accent_map.get(scheme, "slate")])
            return True
        return False
    if de == "xfce":
        if cmd_exists("xfconf-query"):
            return run_sync(["xfconf-query", "-c", "xsettings", "-p", "/Net/ThemeName", "-n", "-t", "string", "-s", "Adwaita" if mode == "light" else "Adwaita-dark"])
    return False


def apply_alacritty_opacity(opacity: float) -> bool:
    cfg = Path.home() / ".config" / "alacritty" / "alacritty.toml"
    cfg.parent.mkdir(parents=True, exist_ok=True)
    if cfg.exists():
        txt = cfg.read_text(errors="ignore")
        if re.search(r"^\s*opacity\s*=", txt, re.M):
            txt = re.sub(r"^(\s*opacity\s*=\s*)[0-9.]+", rf"\g<1>{opacity:.2f}", txt, count=1, flags=re.M)
        else:
            txt = f"[window]\nopacity = {opacity:.2f}\n\n" + txt
        cfg.write_text(txt)
    else:
        cfg.write_text(f"[window]\nopacity = {opacity:.2f}\nblur = true\n")
    return True


def apply_bar_settings(de: str, state: dict) -> bool:
    pos = state.get("pos", "top")
    style = state.get("style", "full")
    opacity = state.get("opacity", 0.92)
    dock = state.get("dock", False)
    size = state.get("size", 36)
    win_btns = state.get("win_btns", "right")
    clock_extra = state.get("clock_extra", True)

    if de == "hyprland":
        if not cmd_exists("noctalia"):
            return False
        run_sync(["noctalia", "msg", "config-set", "bar.default.position", pos])
        if style == "pill":
            run_sync(["noctalia", "msg", "config-set", "bar.default.margin_edge", "8"])
            run_sync(["noctalia", "msg", "config-set", "bar.default.margin_ends", "14"])
            run_sync(["noctalia", "msg", "config-set", "bar.default.radius", "14"])
        else:
            run_sync(["noctalia", "msg", "config-set", "bar.default.margin_edge", "0"])
            run_sync(["noctalia", "msg", "config-set", "bar.default.margin_ends", "0"])
            run_sync(["noctalia", "msg", "config-set", "bar.default.radius", "0"])
        run_sync(["noctalia", "msg", "config-set", "bar.default.background_opacity", f"{opacity:.2f}"])
        run_sync(["noctalia", "msg", "dock-show" if dock else "dock-hide"])
        return True

    if de == "kde":
        if not cmd_exists("gdbus"):
            return False
        loc = "top" if pos == "top" else "bottom"
        flt = "true" if style == "pill" else "false"
        js = f'var ps=panels();for(var i=0;i<ps.length;i++){{ps[i].location="{loc}";ps[i].floating={flt};ps[i].height={int(size)};}}'
        return run_sync(["gdbus", "call", "--session", "--dest", "org.kde.plasmashell", "--object-path", "/PlasmaShell", "--method", "org.kde.PlasmaShell.evaluateScript", js])

    if de == "gnome":
        if not cmd_exists("gsettings"):
            return False
        layouts = {"right": "appmenu:minimize,maximize,close", "minimal": "appmenu:close", "left": "close,minimize,maximize:appmenu"}
        run_sync(["gsettings", "set", "org.gnome.desktop.wm.preferences", "button-layout", layouts.get(win_btns, layouts["right"])])
        bval = "true" if clock_extra else "false"
        run_sync(["gsettings", "set", "org.gnome.desktop.interface", "clock-show-date", bval])
        run_sync(["gsettings", "set", "org.gnome.desktop.interface", "clock-show-weekday", bval])
        run_sync(["gsettings", "set", "org.gnome.desktop.interface", "show-battery-percentage", bval])
        return True

    if de == "xfce":
        if not cmd_exists("xfconf-query"):
            return False
        run_sync(["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-1/size", "-n", "-t", "uint", "-s", str(int(size))])
        alpha = int(round(opacity * 100))
        run_sync(["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-1/enter-opacity", "-n", "-t", "uint", "-s", "100"])
        run_sync(["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-1/leave-opacity", "-n", "-t", "uint", "-s", str(alpha)])
        p_pos = "p=6;x=0;y=0" if pos == "top" else "p=8;x=0;y=0"
        run_sync(["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-1/position", "-n", "-t", "string", "-s", p_pos])
        return True
    return False


def open_de_settings(de: str) -> None:
    if de == "hyprland" and cmd_exists("noctalia"):
        run_bg(["noctalia", "msg", "settings-open"])
    elif de == "kde" and cmd_exists("systemsettings"):
        run_bg(["systemsettings"])
    elif de == "gnome" and cmd_exists("gnome-control-center"):
        run_bg(["gnome-control-center"])
    elif de == "xfce" and cmd_exists("xfce4-settings-manager"):
        run_bg(["xfce4-settings-manager"])
    elif cmd_exists("alacritty"):
        run_bg(["alacritty"])


# ── 60fps Interactive Cairo Glass, Cursor Spotlight & Harmonic Ribbons ────────

class AmbientGlassCanvas(Gtk.DrawingArea):
    """Live 60fps Cairo layer: smooth cursor spotlight, color-morphing aura & Chorus waves."""

    def __init__(self):
        super().__init__()
        self._phase = 0.0
        self._mx = 0.5
        self._my = 0.35
        self._tmx = 0.5
        self._tmy = 0.35
        self._rgb = [0.95, 0.96, 1.00]
        self._target_rgb = [0.95, 0.96, 1.00]
        self.set_hexpand(True)
        self.set_vexpand(True)
        self.set_can_target(False)
        self.set_draw_func(self._on_draw)
        self.add_tick_callback(self._on_tick)

    def set_cursor_norm(self, nx: float, ny: float) -> None:
        self._tmx = max(0.0, min(1.0, nx))
        self._tmy = max(0.0, min(1.0, ny))

    def set_accent_rgb(self, rgb: tuple[float, float, float]) -> None:
        self._target_rgb = list(rgb)

    def _on_tick(self, _widget, _clock):
        self._phase += 0.015
        self._mx += (self._tmx - self._mx) * 0.08
        self._my += (self._tmy - self._my) * 0.08
        for i in range(3):
            self._rgb[i] += (self._target_rgb[i] - self._rgb[i]) * 0.06
        self.queue_draw()
        return True

    def _on_draw(self, _area, cr, w, h):
        if w <= 0 or h <= 0:
            return
        r, g, b = self._rgb

        # 1. Soft breathing top-right ambient aurora
        import cairo
        ax = w * (0.78 + 0.05 * math.sin(self._phase * 0.5))
        ay = h * (0.14 + 0.04 * math.cos(self._phase * 0.4))
        pat = cairo.RadialGradient(ax, ay, 10, ax, ay, max(w, h) * 0.55)
        pat.add_color_stop_rgba(0.0, r, g, b, 0.14)
        pat.add_color_stop_rgba(0.45, r, g, b, 0.045)
        pat.add_color_stop_rgba(1.0, r, g, b, 0.0)
        cr.set_source(pat)
        cr.rectangle(0, 0, w, h)
        cr.fill()

        # 2. Silky cursor-tracking glass spotlight
        cx, cy = self._mx * w, self._my * h
        spot = cairo.RadialGradient(cx, cy, 4, cx, cy, 290)
        spot.add_color_stop_rgba(0.0, r, g, b, 0.11)
        spot.add_color_stop_rgba(0.5, r, g, b, 0.03)
        spot.add_color_stop_rgba(1.0, r, g, b, 0.0)
        cr.set_source(spot)
        cr.rectangle(0, 0, w, h)
        cr.fill()

        # 3. Delicate Chorus acoustic harmonic ribbons
        waves = [
            (0.11, 24.0, 0.0075, 1.0, 0.68, 1.5),
            (0.07, 16.0, 0.0115, -1.3, 0.73, 1.1),
            (0.05, 32.0, 0.0052, 0.65, 0.63, 0.9),
        ]
        for alpha, amp, freq, speed, yr, lw in waves:
            cr.set_source_rgba(r, g, b, alpha)
            cr.set_line_width(lw)
            y0 = h * yr
            step = max(8, w // 96)
            for x in range(0, w + step, step):
                env = math.sin((x / max(1, w)) * math.pi)
                y = y0 + math.sin(x * freq + self._phase * speed) * amp * env
                if x == 0:
                    cr.move_to(x, y)
                else:
                    cr.line_to(x, y)
            cr.stroke()


class EmblemOrbitCanvas(Gtk.DrawingArea):
    """Animated concentric precision halo spinning gently behind the ChorOS emblem."""

    def __init__(self):
        super().__init__()
        self._t = 0.0
        self.set_size_request(132, 132)
        self.set_can_target(False)
        self.set_draw_func(self._on_draw)
        self.add_tick_callback(self._on_tick)

    def _on_tick(self, _w, _c):
        self._t += 0.018
        self.queue_draw()
        return True

    def _on_draw(self, _a, cr, w, h):
        import cairo
        cx, cy = w / 2.0, h / 2.0
        # Soft inner halo
        glow = cairo.RadialGradient(cx, cy, 8, cx, cy, w * 0.50)
        glow.add_color_stop_rgba(0.0, 1.0, 1.0, 1.0, 0.16)
        glow.add_color_stop_rgba(0.65, 1.0, 1.0, 1.0, 0.04)
        glow.add_color_stop_rgba(1.0, 1.0, 1.0, 1.0, 0.0)
        cr.set_source(glow)
        cr.arc(cx, cy, w * 0.50, 0, math.tau)
        cr.fill()

        # Subtle static outer ring
        cr.set_line_width(1.1)
        cr.set_source_rgba(1.0, 1.0, 1.0, 0.14)
        cr.arc(cx, cy, 56, 0, math.tau)
        cr.stroke()

        # Rotating precision specular arc
        cr.set_line_width(2.0)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_source_rgba(1.0, 1.0, 1.0, 0.72)
        cr.arc(cx, cy, 56, self._t, self._t + 1.15)
        cr.stroke()

        # Counter-rotating inner dashed arc
        cr.set_line_width(1.2)
        cr.set_source_rgba(1.0, 1.0, 1.0, 0.34)
        cr.arc(cx, cy, 45, -self._t * 1.4, -self._t * 1.4 + 1.6)
        cr.stroke()


# ── Translations ──────────────────────────────────────────────────────────────

I18N = {
    "ru": {
        "app_title": "ChorOS — Первый запуск",
        "steps": [
            ("01", "Старт", "Обзор системы"),
            ("02", "Обои 2K", "5 фирменных"),
            ("03", "Атмосфера", "Тема и стекло"),
            ("04", "Панель", "Живая студия"),
            ("05", "Клавиши", "Шпаргалка"),
            ("06", "Готово", "Быстрый старт"),
        ],
        "back": "← Назад",
        "next": "Далее →",
        "start_btn": "Настроить ChorOS →",
        "finish_btn": "Начать работу ✓",
        "welcome_kicker": "CHORUS LINUX · ПЕРВЫЙ ЗАПУСК",
        "welcome_h": "Сделано чисто.\nРаботает сразу.",
        "welcome_sub": "За минуту выберем 2K-обои, цветовую атмосферу, настроим панель под твоё окружение и проверим главные хоткеи.",
        "de_detected": "ОКРУЖЕНИЕ",
        "browser_lbl": "БРАУЗЕР",
        "kernel_lbl": "ЯДРО",
        "wp_title": "Фирменные обои 2K",
        "wp_sub": "Выбери фон на плёнке снизу — обои применятся мгновенно (а в Hyprland синхронизируются с экраном входа).",
        "wp_applied": "Установлены обои:",
        "wp_active": "✓ Установлены",
        "theme_title": "Тема и атмосфера",
        "theme_sub": "Подстрой светлый/тёмный режим, палитру акцентов и прозрачность стекла в Alacritty.",
        "mode_lbl": "РЕЖИМ",
        "mode_dark": "Тёмная",
        "mode_light": "Светлая",
        "scheme_lbl": "ПАЛИТРА",
        "term_lbl": "СТЕКЛО ALACRITTY",
        "bar_title": "Студия панели",
        "bar_sub_hyprland": "Настрой верхний/нижний бар Noctalia, плавающий стиль, стекло и док в реальном времени.",
        "bar_sub_kde": "Настрой положение, плавающий стиль и высоту панели KDE Plasma 6.",
        "bar_sub_gnome": "Настрой кнопки заголовка окон и индикаторы верхнего бара GNOME.",
        "bar_sub_xfce": "Настрой положение, высоту и прозрачность панели Xfce 4.20.",
        "pos_lbl": "ПОЛОЖЕНИЕ",
        "pos_top": "Сверху",
        "pos_bottom": "Снизу",
        "style_lbl": "СТИЛЬ БАРА",
        "style_full": "Сплошной",
        "style_pill": "Пилюля",
        "opacity_lbl": "ПРОЗРАЧНОСТЬ",
        "op_glass": "Стекло 68%",
        "op_brand": "ChorOS 92%",
        "op_solid": "Плотный",
        "dock_lbl": "ДОК NOCTALIA",
        "dock_on": "Показать",
        "dock_off": "Скрыть",
        "size_lbl": "ВЫСОТА",
        "win_btns_lbl": "КНОПКИ ОКОН",
        "wb_right": "Справа",
        "wb_min": "Только ✕",
        "wb_left": "Слева (macOS)",
        "clock_lbl": "ДАТА И ЗАРЯД В БАРЕ",
        "open_adv": "Полные настройки",
        "keys_title": "Клавиши, которые стоит знать",
        "keys_sub": "Нажми клавишу на клавиатуре или кликни по плитке — она засветится галочкой.",
        "keys_progress": "Изучено",
        "keys_live_wait": "Нажми любую клавишу...",
        "keys_live_hit": "Нажато:",
        "done_title": "ChorOS настроен под тебя",
        "done_sub": "Вернуться в этот гид можно в любой момент из меню приложений или нажав Win + F1.",
        "act_settings": "Системные настройки",
        "act_settings_d": "Тонкая настройка окружения",
        "act_update": "Обновить ChorOS",
        "act_update_d": "Безопасное обновление (choros-update)",
        "act_zapret": "Запустить Zapret",
        "act_zapret_d": "Обход Discord и YouTube (service.sh)",
        "act_unlocker": "Открыть AI-Unlocker",
        "act_unlocker_d": "Настройка Antigravity",
        "act_tg": "Telegram @chorusos",
        "act_tg_d": "Релизы, фичи и сообщество",
        "act_gh": "GitHub Chorus-Linux",
        "act_gh_d": "Код и баг-репорты",
        "show_next": "Показывать гид при следующем входе",
        "glass_lbl": "Стекло",
        "applied_toast": "Применено ✓",
    },
    "en": {
        "app_title": "ChorOS — First Start",
        "steps": [
            ("01", "Start", "Overview"),
            ("02", "Wallpapers", "5 × 2K picks"),
            ("03", "Atmosphere", "Theme & glass"),
            ("04", "Bar Studio", "Live layout"),
            ("05", "Keys", "Shortcuts"),
            ("06", "Ready", "Quick launch"),
        ],
        "back": "← Back",
        "next": "Next →",
        "start_btn": "Customize ChorOS →",
        "finish_btn": "Start using ChorOS ✓",
        "welcome_kicker": "CHORUS LINUX · FIRST START",
        "welcome_h": "Built clean.\nReady instantly.",
        "welcome_sub": "Pick your 2K wallpaper, tune the glass atmosphere, customize your desktop bar, and test essential keys in one minute.",
        "de_detected": "DESKTOP",
        "browser_lbl": "BROWSER",
        "kernel_lbl": "KERNEL",
        "wp_title": "Official 2K Wallpapers",
        "wp_sub": "Pick a backdrop from the filmstrip below — applies immediately (and syncs to Noctalia Greeter on Hyprland).",
        "wp_applied": "Wallpaper set:",
        "wp_active": "✓ Active",
        "theme_title": "Theme & Atmosphere",
        "theme_sub": "Switch dark/light mode, accent palette, and frosted glass opacity in Alacritty.",
        "mode_lbl": "MODE",
        "mode_dark": "Dark",
        "mode_light": "Light",
        "scheme_lbl": "PALETTE",
        "term_lbl": "ALACRITTY GLASS",
        "bar_title": "Bar Studio",
        "bar_sub_hyprland": "Customize your Noctalia bar position, floating pill style, glass opacity, and dock live.",
        "bar_sub_kde": "Customize KDE Plasma 6 panel placement, floating style, and height.",
        "bar_sub_gnome": "Customize GNOME window buttons and top bar indicators.",
        "bar_sub_xfce": "Customize Xfce 4.20 panel placement, height, and opacity.",
        "pos_lbl": "POSITION",
        "pos_top": "Top",
        "pos_bottom": "Bottom",
        "style_lbl": "BAR STYLE",
        "style_full": "Full-Width",
        "style_pill": "Floating Pill",
        "opacity_lbl": "OPACITY",
        "op_glass": "Glass 68%",
        "op_brand": "ChorOS 92%",
        "op_solid": "Solid",
        "dock_lbl": "NOCTALIA DOCK",
        "dock_on": "Show",
        "dock_off": "Hide",
        "size_lbl": "HEIGHT",
        "win_btns_lbl": "WINDOW BUTTONS",
        "wb_right": "Right",
        "wb_min": "Close only",
        "wb_left": "Left (macOS)",
        "clock_lbl": "DATE & BATTERY IN BAR",
        "open_adv": "Full Settings",
        "keys_title": "Keys to know",
        "keys_sub": "Press a key on your keyboard or click any tile to light it up.",
        "keys_progress": "Checked",
        "keys_live_wait": "Press any key...",
        "keys_live_hit": "Pressed:",
        "done_title": "ChorOS is tailored for you",
        "done_sub": "Reopen this guide anytime from the app menu or by pressing Win + F1.",
        "act_settings": "System Settings",
        "act_settings_d": "Full desktop preferences",
        "act_update": "Update ChorOS",
        "act_update_d": "Rolling update via choros-update",
        "act_zapret": "Launch Zapret",
        "act_zapret_d": "Discord & YouTube bypass (service.sh)",
        "act_unlocker": "Open AI-Unlocker",
        "act_unlocker_d": "Setup Antigravity",
        "act_tg": "Telegram @chorusos",
        "act_tg_d": "News, releases & chat",
        "act_gh": "GitHub Chorus-Linux",
        "act_gh_d": "Source & issues",
        "show_next": "Show this guide on next login",
        "glass_lbl": "Glass",
        "applied_toast": "Applied ✓",
    },
}

DE_LABELS = {
    "hyprland": "Hyprland + Noctalia",
    "kde": "KDE Plasma 6",
    "gnome": "GNOME",
    "xfce": "Xfce 4.20",
}

CSS = """
window, window.background, window.csd {
    background-color: rgba(8, 10, 15, 0.42);
    background-image: none;
    color: #f4f6fa;
    font-family: "Inter", "Noto Sans", sans-serif;
    transition: background-color 280ms ease;
}

window.glass-ultra, window.background.glass-ultra {
    background-color: rgba(8, 10, 15, 0.28);
}
window.glass-smoked, window.background.glass-smoked {
    background-color: rgba(8, 10, 15, 0.66);
}

scrolledwindow, viewport, stack, overlay {
    background-color: transparent;
    background-image: none;
}

.monolith-frame {
    border: 1px solid rgba(255, 255, 255, 0.14);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.18);
}

/* ── Left VisionOS-style Glass Sidebar Rail ── */
.glass-rail {
    background-color: rgba(6, 8, 12, 0.34);
    border-right: 1px solid rgba(255, 255, 255, 0.08);
    padding: 18px 14px 16px 14px;
}

.rail-brand {
    font-size: 16px;
    font-weight: 800;
    letter-spacing: -0.2px;
    color: #ffffff;
}
.rail-sub {
    font-size: 10.5px;
    font-weight: 600;
    letter-spacing: 0.6px;
    color: rgba(255, 255, 255, 0.50);
}

.rail-step {
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 14px;
    padding: 10px 12px;
    transition: all 240ms cubic-bezier(0.16, 1, 0.3, 1);
}
.rail-step:hover {
    background-color: rgba(255, 255, 255, 0.06);
    border-color: rgba(255, 255, 255, 0.08);
}
.rail-step.active {
    background-color: rgba(255, 255, 255, 0.13);
    border: 1px solid rgba(255, 255, 255, 0.28);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.22), 0 6px 20px rgba(0, 0, 0, 0.22);
}

.rail-num {
    font-family: "JetBrainsMono Nerd Font", "JetBrains Mono", monospace;
    font-size: 10.5px;
    font-weight: 800;
    color: rgba(255, 255, 255, 0.40);
    background-color: rgba(255, 255, 255, 0.06);
    border-radius: 8px;
    padding: 3px 6px;
}
.rail-step.active .rail-num {
    background-color: #ffffff;
    color: #080a0f;
}
.rail-step.visited .rail-num {
    color: rgba(255, 255, 255, 0.85);
}

.rail-title {
    font-size: 13px;
    font-weight: 700;
    color: rgba(244, 246, 250, 0.68);
}
.rail-step.active .rail-title {
    color: #ffffff;
}
.rail-desc {
    font-size: 10.5px;
    color: rgba(244, 246, 250, 0.42);
}
.rail-step.active .rail-desc {
    color: rgba(244, 246, 250, 0.72);
}

/* ── Top micro-controls on right stage ── */
.stage-top {
    padding: 14px 24px 6px 24px;
}

.pill-chip {
    background-color: rgba(255, 255, 255, 0.07);
    border: 1px solid rgba(255, 255, 255, 0.13);
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 11px;
    font-weight: 700;
    color: rgba(244, 246, 250, 0.88);
    transition: all 200ms cubic-bezier(0.16, 1, 0.3, 1);
}
.pill-chip:hover {
    background-color: rgba(255, 255, 255, 0.16);
    border-color: rgba(255, 255, 255, 0.30);
    color: #ffffff;
}

.close-dot {
    background-color: rgba(255, 255, 255, 0.07);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 999px;
    min-width: 30px;
    min-height: 30px;
    font-size: 12px;
    font-weight: 700;
    color: rgba(255, 255, 255, 0.80);
    transition: all 180ms ease;
}
.close-dot:hover {
    background-color: rgba(239, 68, 68, 0.72);
    border-color: rgba(248, 113, 113, 0.85);
    color: #ffffff;
}

/* ── Editorial Typography ── */
.kicker {
    font-size: 10.5px;
    font-weight: 800;
    letter-spacing: 2.2px;
    color: rgba(255, 255, 255, 0.54);
}
.hero-title {
    font-size: 40px;
    font-weight: 800;
    letter-spacing: -1.2px;
    color: #ffffff;
}
.page-title {
    font-size: 27px;
    font-weight: 800;
    letter-spacing: -0.6px;
    color: #ffffff;
}
.page-sub {
    font-size: 13.5px;
    color: rgba(244, 246, 250, 0.68);
}
.section-lbl {
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.5px;
    color: rgba(255, 255, 255, 0.50);
}

/* ── Frosted Bento Cards ── */
.bento-card {
    background-color: rgba(255, 255, 255, 0.055);
    border: 1px solid rgba(255, 255, 255, 0.11);
    border-radius: 18px;
    padding: 14px 16px;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.12);
    transition: all 240ms cubic-bezier(0.16, 1, 0.3, 1);
}

.choice-btn {
    background-color: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 14px;
    padding: 11px 14px;
    color: rgba(244, 246, 250, 0.82);
    font-weight: 600;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.09);
    transition: all 220ms cubic-bezier(0.16, 1, 0.3, 1);
}
.choice-btn:hover {
    background-color: rgba(255, 255, 255, 0.11);
    border-color: rgba(255, 255, 255, 0.28);
    color: #ffffff;
}
.choice-btn.selected {
    background-color: rgba(255, 255, 255, 0.17);
    border: 1.5px solid rgba(255, 255, 255, 0.94);
    color: #ffffff;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.30), 0 6px 24px rgba(255, 255, 255, 0.12);
}

/* ── Cinema 2K Wallpaper Stage + Filmstrip ── */
.wp-hero-stage {
    border: 1.5px solid rgba(255, 255, 255, 0.20);
    border-radius: 20px;
    min-height: 236px;
    box-shadow: 0 18px 48px rgba(0, 0, 0, 0.44);
}
.wp-hero-scrim {
    background-image: linear-gradient(180deg, rgba(0, 0, 0, 0.05) 0%, rgba(0, 0, 0, 0.0) 42%, rgba(6, 8, 12, 0.86) 100%);
    padding: 18px 20px;
}
.wp-hero-name {
    font-size: 22px;
    font-weight: 800;
    letter-spacing: -0.4px;
    color: #ffffff;
}

.wp-thumb-btn {
    background-color: transparent;
    border: 2px solid rgba(255, 255, 255, 0.14);
    border-radius: 14px;
    padding: 0px;
    transition: all 220ms cubic-bezier(0.16, 1, 0.3, 1);
}
.wp-thumb-btn:hover {
    border-color: rgba(255, 255, 255, 0.50);
}
.wp-thumb-btn.selected {
    border: 2.5px solid #ffffff;
    box-shadow: 0 6px 22px rgba(255, 255, 255, 0.22);
}
.wp-thumb-clip {
    border-radius: 12px;
}
.wp-thumb-scrim {
    background-image: linear-gradient(180deg, rgba(0, 0, 0, 0.0) 35%, rgba(0, 0, 0, 0.82) 100%);
    padding: 6px 8px;
}

.wp-tag {
    background-color: rgba(0, 0, 0, 0.56);
    border: 1px solid rgba(255, 255, 255, 0.24);
    border-radius: 999px;
    padding: 3px 10px;
    font-size: 10.5px;
    font-weight: 800;
    color: #ffffff;
}
.wp-tag.active-tag {
    background-color: #ffffff;
    color: #080a0f;
    border-color: #ffffff;
}
.wp-name {
    font-size: 13px;
    font-weight: 700;
    color: #ffffff;
}
.wp-desc {
    font-size: 11px;
    color: rgba(244, 246, 250, 0.66);
}

/* ── Theme Swatch & Live 2K-Backed Alacritty Sandbox ── */
.swatch-pill {
    border-radius: 6px;
    min-width: 13px;
    min-height: 22px;
    border: 1px solid rgba(255, 255, 255, 0.22);
}

.alac-stage {
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 16px;
    min-height: 116px;
}
.alac-win {
    border: 1px solid rgba(255, 255, 255, 0.22);
    border-radius: 12px;
    padding: 10px 14px;
    margin: 12px 18px;
    font-family: "JetBrainsMono Nerd Font", "JetBrains Mono", monospace;
    font-size: 11.5px;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.42);
    transition: background-color 240ms ease;
}
.alac-win.op-65 { background-color: rgba(11, 13, 18, 0.46); }
.alac-win.op-75 { background-color: rgba(11, 13, 18, 0.65); }
.alac-win.op-90 { background-color: rgba(11, 13, 18, 0.86); }
.alac-win.op-100 { background-color: rgba(11, 13, 18, 0.99); }

/* ── Bar Studio 16:9 Live Screen ── */
.studio-screen {
    border: 1.5px solid rgba(255, 255, 255, 0.20);
    border-radius: 20px;
    min-height: 214px;
    box-shadow: 0 18px 44px rgba(0, 0, 0, 0.45);
}
.mini-bar {
    background-color: rgba(12, 14, 20, 0.84);
    border-bottom: 1px solid rgba(255, 255, 255, 0.12);
    padding: 7px 14px;
    transition: all 260ms cubic-bezier(0.16, 1, 0.3, 1);
}
.mini-bar.pill {
    margin: 10px 16px;
    border-radius: 999px;
    border: 1px solid rgba(255, 255, 255, 0.24);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.38);
}
.mini-bar.glass { background-color: rgba(16, 20, 28, 0.46); }
.mini-bar.solid { background-color: rgba(10, 11, 16, 0.98); }

.mini-chip {
    background-color: rgba(255, 255, 255, 0.13);
    border-radius: 999px;
    padding: 2px 8px;
    font-size: 10px;
    font-weight: 700;
    color: #f4f6fa;
}
.mini-ws-active {
    background-color: #ffffff;
    border-radius: 999px;
    min-width: 22px;
    min-height: 6px;
}
.mini-ws {
    background-color: rgba(255, 255, 255, 0.30);
    border-radius: 999px;
    min-width: 6px;
    min-height: 6px;
}
.mini-window {
    background-color: rgba(10, 12, 18, 0.62);
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 13px;
    padding: 11px 15px;
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.38);
}
.mini-dock {
    background-color: rgba(12, 14, 20, 0.58);
    border: 1px solid rgba(255, 255, 255, 0.22);
    border-radius: 15px;
    padding: 6px 14px;
    margin-bottom: 10px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.34);
}
.mini-dock-dot {
    background-color: rgba(255, 255, 255, 0.88);
    border-radius: 5px;
    min-width: 15px;
    min-height: 15px;
}

/* ── 3D Backlit Mechanical Keycaps ── */
.key-card {
    background-color: rgba(255, 255, 255, 0.048);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 15px;
    padding: 11px 14px;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.08);
    transition: all 220ms cubic-bezier(0.16, 1, 0.3, 1);
}
.key-card:hover {
    background-color: rgba(255, 255, 255, 0.10);
    border-color: rgba(255, 255, 255, 0.28);
}
.key-card.checked {
    background-color: rgba(255, 255, 255, 0.15);
    border-color: rgba(255, 255, 255, 0.90);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.30), 0 4px 20px rgba(255, 255, 255, 0.14);
}
.keycap {
    background-image: linear-gradient(180deg, rgba(255, 255, 255, 0.18) 0%, rgba(255, 255, 255, 0.05) 100%);
    border: 1px solid rgba(255, 255, 255, 0.28);
    border-bottom: 3px solid rgba(255, 255, 255, 0.38);
    border-radius: 8px;
    padding: 3px 10px;
    font-family: "JetBrainsMono Nerd Font", "JetBrains Mono", monospace;
    font-size: 11.5px;
    font-weight: 800;
    color: #ffffff;
}
.key-desc {
    font-size: 12px;
    color: rgba(244, 246, 250, 0.88);
}

.action-card {
    background-color: rgba(255, 255, 255, 0.055);
    border: 1px solid rgba(255, 255, 255, 0.11);
    border-radius: 16px;
    padding: 14px 16px;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.10);
    transition: all 220ms cubic-bezier(0.16, 1, 0.3, 1);
}
.action-card:hover {
    background-color: rgba(255, 255, 255, 0.13);
    border-color: rgba(255, 255, 255, 0.34);
}

/* ── Floating Footer ── */
.stage-footer {
    padding: 10px 26px 18px 26px;
}

progressbar trough {
    background-color: rgba(255, 255, 255, 0.10);
    border-radius: 999px;
    min-height: 4px;
}
progressbar progress {
    background-color: #ffffff;
    border-radius: 999px;
    min-height: 4px;
}

.primary-btn {
    background-color: #ffffff;
    color: #080a0f;
    border-radius: 999px;
    padding: 10px 26px;
    font-size: 13px;
    font-weight: 800;
    border: none;
    box-shadow: 0 6px 24px rgba(255, 255, 255, 0.24);
    transition: all 200ms cubic-bezier(0.16, 1, 0.3, 1);
}
.primary-btn:hover {
    background-color: #e8ecf4;
    box-shadow: 0 8px 30px rgba(255, 255, 255, 0.34);
}

.secondary-btn {
    background-color: rgba(255, 255, 255, 0.07);
    color: #f4f6fa;
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 999px;
    padding: 9px 18px;
    font-size: 12.5px;
    font-weight: 600;
    transition: all 200ms cubic-bezier(0.16, 1, 0.3, 1);
}
.secondary-btn:hover {
    background-color: rgba(255, 255, 255, 0.16);
    border-color: rgba(255, 255, 255, 0.32);
}

.toast-pill {
    background-color: rgba(255, 255, 255, 0.96);
    color: #080a0f;
    border-radius: 999px;
    padding: 6px 18px;
    font-size: 12px;
    font-weight: 800;
    box-shadow: 0 10px 32px rgba(0, 0, 0, 0.45);
}
"""


class ChorosWelcomeWindow(Adw.ApplicationWindow):
    def __init__(self, app: Adw.Application, de: str, lang: str):
        super().__init__(application=app)
        self.de = de
        self.lang = lang
        self.sys_info = get_sys_info()
        self.step = 0
        self.visited = {0}
        self.selected_wp = "choros-dark.jpg"
        self.theme_mode = "dark"
        self.theme_scheme = "m3-monochrome"
        self.alacritty_opacity = 0.75
        self.glass_level = 1  # 0=ultra(28%), 1=frosted(42%), 2=smoked(66%)
        self.bar_state = {
            "pos": "top" if de in ("hyprland", "gnome") else "bottom",
            "style": "full",
            "opacity": 0.92,
            "dock": False,
            "size": 44 if de == "kde" else 36,
            "win_btns": "right",
            "clock_extra": True,
        }
        self.checked_keys: set[str] = set()
        self.toast_timer_id = None
        self._prog_anim = None

        self.set_default_size(1060, 690)
        self.set_size_request(900, 620)
        self.set_title(self.t("app_title"))

        provider = Gtk.CssProvider()
        provider.load_from_string(CSS)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        # Keyboard & pointer tracking for live spotlight + key trainer
        key_ctrl = Gtk.EventControllerKey()
        key_ctrl.connect("key-pressed", self.on_key_pressed)
        self.add_controller(key_ctrl)

        motion_ctrl = Gtk.EventControllerMotion()
        motion_ctrl.connect("motion", self._on_pointer_move)
        self.add_controller(motion_ctrl)

        self.shell_overlay = Gtk.Overlay()
        self.shell_overlay.add_css_class("monolith-frame")
        self.ambient = AmbientGlassCanvas()
        self.shell_overlay.set_child(self.ambient)

        self.main_split = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.shell_overlay.add_overlay(self.main_split)

        self.toast_lbl = Gtk.Label(label=self.t("applied_toast"))
        self.toast_lbl.add_css_class("toast-pill")
        self.toast_lbl.set_halign(Gtk.Align.CENTER)
        self.toast_lbl.set_valign(Gtk.Align.END)
        self.toast_lbl.set_margin_bottom(22)
        self.toast_lbl.set_visible(False)
        self.shell_overlay.add_overlay(self.toast_lbl)

        self.set_content(self.shell_overlay)
        self.build_ui()

    def t(self, key: str):
        return I18N[self.lang][key]

    def _on_pointer_move(self, _ctrl, x: float, y: float) -> None:
        w = max(1, self.get_width())
        h = max(1, self.get_height())
        self.ambient.set_cursor_norm(x / w, y / h)

    def cycle_glass(self, _btn) -> None:
        self.glass_level = (self.glass_level + 1) % 3
        self.remove_css_class("glass-ultra")
        self.remove_css_class("glass-smoked")
        labels = ["Ultra 28%", "Frosted 42%", "Smoked 66%"]
        if self.glass_level == 0:
            self.add_css_class("glass-ultra")
        elif self.glass_level == 2:
            self.add_css_class("glass-smoked")
        self.show_toast(f"{self.t('glass_lbl')}: {labels[self.glass_level]}")

    def build_ui(self) -> None:
        child = self.main_split.get_first_child()
        while child is not None:
            nxt = child.get_next_sibling()
            self.main_split.remove(child)
            child = nxt

        # ── Left Glass Rail ──
        rail_handle = Gtk.WindowHandle()
        rail = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        rail.add_css_class("glass-rail")
        rail.set_size_request(218, -1)
        rail_handle.set_child(rail)

        brand_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        brand_row.set_margin_bottom(14)
        brand_row.set_margin_start(4)
        logo_path = find_logo()
        if logo_path:
            pic = Gtk.Picture.new_for_filename(str(logo_path))
            pic.set_size_request(28, 28)
            pic.set_can_shrink(True)
            brand_row.append(pic)
        b_txt = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        l_b = Gtk.Label(label="ChorOS")
        l_b.add_css_class("rail-brand")
        l_b.set_xalign(0)
        l_s = Gtk.Label(label=self.sys_info["version"])
        l_s.add_css_class("rail-sub")
        l_s.set_xalign(0)
        b_txt.append(l_b)
        b_txt.append(l_s)
        brand_row.append(b_txt)
        rail.append(brand_row)

        self.rail_btns: list[Gtk.Button] = []
        for idx, (num, title, subtitle) in enumerate(self.t("steps")):
            btn = Gtk.Button()
            btn.add_css_class("rail-step")
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
            ln = Gtk.Label(label=num)
            ln.add_css_class("rail-num")
            ln.set_valign(Gtk.Align.CENTER)
            row.append(ln)
            tc = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
            lt = Gtk.Label(label=title)
            lt.add_css_class("rail-title")
            lt.set_xalign(0)
            ld = Gtk.Label(label=subtitle)
            ld.add_css_class("rail-desc")
            ld.set_xalign(0)
            tc.append(lt)
            tc.append(ld)
            row.append(tc)
            btn.set_child(row)
            btn.connect("clicked", lambda _, i=idx: self.go_step(i))
            rail.append(btn)
            self.rail_btns.append(btn)

        sp = Gtk.Box()
        sp.set_vexpand(True)
        rail.append(sp)

        # Bottom rail utilities (Glass opacity + Language)
        util_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        glass_btn = Gtk.Button(label="◈ " + self.t("glass_lbl"))
        glass_btn.add_css_class("pill-chip")
        glass_btn.set_hexpand(True)
        glass_btn.connect("clicked", self.cycle_glass)
        util_row.append(glass_btn)

        lang_btn = Gtk.Button(label="RU/EN")
        lang_btn.add_css_class("pill-chip")
        lang_btn.connect("clicked", self.toggle_lang)
        util_row.append(lang_btn)
        rail.append(util_row)

        self.main_split.append(rail_handle)

        # ── Right Stage Column ──
        stage = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        stage.set_hexpand(True)
        stage.set_vexpand(True)

        # Draggable top micro-bar (DE pill + close button)
        top_handle = Gtk.WindowHandle()
        top_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        top_row.add_css_class("stage-top")
        top_handle.set_child(top_row)

        de_pill = Gtk.Label(label=f"●  {DE_LABELS.get(self.de, self.de)}")
        de_pill.add_css_class("pill-chip")
        top_row.append(de_pill)

        sp_t = Gtk.Box()
        sp_t.set_hexpand(True)
        top_row.append(sp_t)

        close_btn = Gtk.Button(label="✕")
        close_btn.add_css_class("close-dot")
        close_btn.connect("clicked", lambda _: self.finish_and_close())
        top_row.append(close_btn)
        stage.append(top_handle)

        # Animated page stack
        self.stack = Gtk.Stack()
        self.stack.set_vexpand(True)
        self.stack.set_hexpand(True)
        self.stack.set_transition_type(Gtk.StackTransitionType.SLIDE_UP_DOWN)
        self.stack.set_transition_duration(360)

        self.stack.add_named(self.make_welcome_page(), "p0")
        self.stack.add_named(self.make_wallpapers_page(), "p1")
        self.stack.add_named(self.make_theme_page(), "p2")
        self.stack.add_named(self.make_bar_page(), "p3")
        self.stack.add_named(self.make_keys_page(), "p4")
        self.stack.add_named(self.make_done_page(), "p5")
        stage.append(self.stack)

        # Floating translucent footer
        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        footer.add_css_class("stage-footer")

        self.btn_back = Gtk.Button(label=self.t("back"))
        self.btn_back.add_css_class("secondary-btn")
        self.btn_back.connect("clicked", lambda _: self.go_step(self.step - 1))
        footer.append(self.btn_back)

        self.progress_bar = Gtk.ProgressBar()
        self.progress_bar.set_hexpand(True)
        self.progress_bar.set_valign(Gtk.Align.CENTER)
        footer.append(self.progress_bar)

        self.btn_next = Gtk.Button(label=self.t("start_btn"))
        self.btn_next.add_css_class("primary-btn")
        self.btn_next.connect("clicked", self.on_next_clicked)
        footer.append(self.btn_next)
        stage.append(footer)

        self.main_split.append(stage)
        self.go_step(self.step, animate=False)

    def show_toast(self, text: str | None = None) -> None:
        self.toast_lbl.set_label(text or self.t("applied_toast"))
        self.toast_lbl.set_visible(True)
        if self.toast_timer_id is not None:
            GLib.source_remove(self.toast_timer_id)
        self.toast_timer_id = GLib.timeout_add(1650, self._hide_toast)

    def _hide_toast(self) -> bool:
        self.toast_lbl.set_visible(False)
        self.toast_timer_id = None
        return False

    def toggle_lang(self, _btn) -> None:
        self.lang = "en" if self.lang == "ru" else "ru"
        self.set_title(self.t("app_title"))
        self.build_ui()

    def _animate_progress(self, target_val: float, animate: bool) -> None:
        if not animate:
            self.progress_bar.set_fraction(target_val)
            return
        start_val = self.progress_bar.get_fraction()
        target = Adw.CallbackAnimationTarget.new(lambda v: self.progress_bar.set_fraction(v))
        anim = Adw.TimedAnimation.new(self.progress_bar, start_val, target_val, 360, target)
        anim.set_easing(Adw.Easing.EASE_OUT_CUBIC)
        self._prog_anim = anim
        anim.play()

    def go_step(self, idx: int, animate: bool = True) -> None:
        idx = max(0, min(5, idx))
        self.stack.set_transition_duration(360 if animate else 0)
        self.step = idx
        self.visited.add(idx)
        self.stack.set_visible_child_name(f"p{idx}")

        for i, btn in enumerate(self.rail_btns):
            btn.remove_css_class("active")
            btn.remove_css_class("visited")
            if i == idx:
                btn.add_css_class("active")
            elif i in self.visited:
                btn.add_css_class("visited")

        self.btn_back.set_visible(idx > 0)
        if idx == 0:
            self.btn_next.set_label(self.t("start_btn"))
        elif idx == 5:
            self.btn_next.set_label(self.t("finish_btn"))
        else:
            self.btn_next.set_label(self.t("next"))

        self._animate_progress((idx + 1) / 6.0, animate)

    def on_next_clicked(self, _btn) -> None:
        if self.step < 5:
            self.go_step(self.step + 1)
        else:
            self.finish_and_close()

    def finish_and_close(self) -> None:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        show_again = getattr(self, "chk_show_next", None)
        if show_again and show_again.get_active():
            if DONE_FLAG.exists():
                DONE_FLAG.unlink()
        else:
            DONE_FLAG.write_text("done\n")
        self.close()

    # ── Page 0: Cinematic Orbital Welcome ─────────────────────────────────────
    def make_welcome_page(self) -> Gtk.Widget:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        box.set_margin_top(18)
        box.set_margin_bottom(14)
        box.set_margin_start(32)
        box.set_margin_end(32)
        box.set_valign(Gtk.Align.CENTER)

        hero = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=28)
        hero.set_valign(Gtk.Align.CENTER)

        # Orbiting halo + ChorOS emblem
        emblem_ov = Gtk.Overlay()
        emblem_ov.set_size_request(132, 132)
        emblem_ov.set_halign(Gtk.Align.CENTER)
        emblem_ov.set_valign(Gtk.Align.CENTER)
        emblem_ov.set_child(EmblemOrbitCanvas())
        logo_path = find_logo()
        if logo_path:
            pic = Gtk.Picture.new_for_filename(str(logo_path))
            pic.set_size_request(68, 68)
            pic.set_halign(Gtk.Align.CENTER)
            pic.set_valign(Gtk.Align.CENTER)
            emblem_ov.add_overlay(pic)
        hero.append(emblem_ov)

        txt = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        txt.set_valign(Gtk.Align.CENTER)
        k = Gtk.Label(label=f"{self.t('welcome_kicker')} · {self.sys_info['version']}")
        k.add_css_class("kicker")
        k.set_xalign(0)
        txt.append(k)

        title = Gtk.Label(label=self.t("welcome_h"))
        title.add_css_class("hero-title")
        title.set_xalign(0)
        txt.append(title)

        sub = Gtk.Label(label=self.t("welcome_sub"))
        sub.add_css_class("page-sub")
        sub.set_wrap(True)
        sub.set_xalign(0)
        txt.append(sub)
        hero.append(txt)
        box.append(hero)

        # System telemetry glass bento strip
        grid = Gtk.Grid()
        grid.set_column_spacing(12)
        grid.set_column_homogeneous(True)
        for col, (lbl, val) in enumerate([
            (self.t("de_detected"), DE_LABELS.get(self.de, self.de)),
            (self.t("browser_lbl"), self.sys_info["browser"]),
            (self.t("kernel_lbl"), self.sys_info["kernel"]),
        ]):
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
            card.add_css_class("bento-card")
            lk = Gtk.Label(label=lbl)
            lk.add_css_class("section-lbl")
            lk.set_xalign(0)
            lv = Gtk.Label(label=val)
            lv.add_css_class("wp-name")
            lv.set_xalign(0)
            lv.set_ellipsize(3)
            card.append(lk)
            card.append(lv)
            grid.attach(card, col, 0, 1, 1)
        box.append(grid)

        # 2x2 Quick Jump Bento Deck
        bento = Gtk.Grid()
        bento.set_column_spacing(12)
        bento.set_row_spacing(12)
        bento.set_column_homogeneous(True)
        feats = (
            [("🖼", "Обои ChorOS 2K", "5 фирменных в 2560×1440", 1),
             ("🎨", "Тема и стекло", "M3 Monochrome + Alacritty", 2),
             ("◫", "Студия панели", f"Живая настройка {DE_LABELS[self.de]}", 3),
             ("⌨", "Тренажёр клавиш", "Главные хоткеи системы", 4)]
            if self.lang == "ru"
            else [("🖼", "2K Wallpapers", "5 curated 2560×1440 backdrops", 1),
                  ("🎨", "Theme & Glass", "M3 Monochrome + Alacritty", 2),
                  ("◫", "Bar Studio", f"Live {DE_LABELS[self.de]} layout", 3),
                  ("⌨", "Key Trainer", "Interactive shortcut deck", 4)]
        )
        for idx, (ico, h_txt, d_txt, step_idx) in enumerate(feats):
            b = Gtk.Button()
            b.add_css_class("choice-btn")
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            il = Gtk.Label(label=ico)
            il.set_size_request(28, 28)
            row.append(il)
            tc = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            l1 = Gtk.Label(label=h_txt)
            l1.add_css_class("wp-name")
            l1.set_xalign(0)
            l2 = Gtk.Label(label=d_txt)
            l2.add_css_class("wp-desc")
            l2.set_xalign(0)
            tc.append(l1)
            tc.append(l2)
            row.append(tc)
            b.set_child(row)
            b.connect("clicked", lambda _, s=step_idx: self.go_step(s))
            bento.attach(b, idx % 2, idx // 2, 1, 1)
        box.append(bento)
        return box

    # ── Page 1: Cinema 2K Wallpaper Stage + Filmstrip ─────────────────────────
    def make_wallpapers_page(self) -> Gtk.Widget:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        box.set_margin_top(10)
        box.set_margin_bottom(10)
        box.set_margin_start(28)
        box.set_margin_end(28)

        h = Gtk.Label(label=self.t("wp_title"))
        h.add_css_class("page-title")
        h.set_xalign(0)
        box.append(h)

        sub = Gtk.Label(label=self.t("wp_sub"))
        sub.add_css_class("page-sub")
        sub.set_xalign(0)
        sub.set_wrap(True)
        box.append(sub)

        # Giant cinema stage preview
        self.wp_hero = Gtk.Overlay()
        self.wp_hero.add_css_class("wp-hero-stage")
        self.wp_hero.set_overflow(Gtk.Overflow.HIDDEN)
        self.wp_hero.set_vexpand(True)
        box.append(self.wp_hero)

        # 5-card glass filmstrip
        strip = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        strip.set_homogeneous(True)
        self.wp_btns: dict[str, Gtk.Button] = {}

        for fname, title, _dru, _den in WALLPAPERS:
            btn = Gtk.Button()
            btn.add_css_class("wp-thumb-btn")
            if fname == self.selected_wp:
                btn.add_css_class("selected")

            clip = Gtk.Overlay()
            clip.add_css_class("wp-thumb-clip")
            clip.set_overflow(Gtk.Overflow.HIDDEN)
            clip.set_size_request(120, 82)

            wp_path = find_wallpaper(fname)
            if wp_path:
                pic = Gtk.Picture.new_for_filename(str(wp_path))
                pic.set_content_fit(Gtk.ContentFit.COVER)
                pic.set_can_shrink(True)
                clip.set_child(pic)

            scrim = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            scrim.add_css_class("wp-thumb-scrim")
            scrim.set_valign(Gtk.Align.END)
            ln = Gtk.Label(label=title)
            ln.add_css_class("wp-name")
            ln.set_xalign(0)
            ln.set_ellipsize(3)
            scrim.append(ln)
            clip.add_overlay(scrim)

            btn.set_child(clip)
            btn.connect("clicked", lambda _, f=fname, n=title: self.select_wallpaper(f, n))
            self.wp_btns[fname] = btn
            strip.append(btn)

        box.append(strip)
        self.refresh_wp_hero()
        return box

    def refresh_wp_hero(self) -> None:
        if hasattr(self, "_wp_hero_fg") and self._wp_hero_fg is not None:
            self.wp_hero.remove_overlay(self._wp_hero_fg)
            self._wp_hero_fg = None
        if hasattr(self, "_wp_hero_badge") and self._wp_hero_badge is not None:
            self.wp_hero.remove_overlay(self._wp_hero_badge)
            self._wp_hero_badge = None

        meta = next((w for w in WALLPAPERS if w[0] == self.selected_wp), WALLPAPERS[0])
        wp_path = find_wallpaper(meta[0])
        if wp_path:
            pic = Gtk.Picture.new_for_filename(str(wp_path))
            pic.set_content_fit(Gtk.ContentFit.COVER)
            pic.set_can_shrink(True)
            self.wp_hero.set_child(pic)

        badge = Gtk.Label(label=f"{self.t('wp_active')}  ·  2560 × 1440")
        badge.add_css_class("wp-tag")
        badge.add_css_class("active-tag")
        badge.set_halign(Gtk.Align.END)
        badge.set_valign(Gtk.Align.START)
        badge.set_margin_top(14)
        badge.set_margin_end(14)
        self.wp_hero.add_overlay(badge)
        self._wp_hero_badge = badge

        scrim = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        scrim.add_css_class("wp-hero-scrim")
        scrim.set_valign(Gtk.Align.END)
        scrim.set_hexpand(True)
        lt = Gtk.Label(label=meta[1])
        lt.add_css_class("wp-hero-name")
        lt.set_xalign(0)
        ld = Gtk.Label(label=meta[2] if self.lang == "ru" else meta[3])
        ld.add_css_class("page-sub")
        ld.set_xalign(0)
        scrim.append(lt)
        scrim.append(ld)
        self.wp_hero.add_overlay(scrim)
        self._wp_hero_fg = scrim

    def select_wallpaper(self, fname: str, title: str) -> None:
        self.selected_wp = fname
        for f, b in self.wp_btns.items():
            b.remove_css_class("selected")
            if f == fname:
                b.add_css_class("selected")
        self.refresh_wp_hero()
        if hasattr(self, "preview_container"):
            self.refresh_bar_preview()
        if hasattr(self, "alac_bg_pic"):
            self.refresh_alac_bg()
        wp_path = find_wallpaper(fname)
        if wp_path:
            apply_wallpaper(self.de, wp_path)
            self.show_toast(f"{self.t('wp_applied')} {title} ✓")

    # ── Page 2: Atmosphere Lab + 2K-Backed Frosted Alacritty Sandbox ──────────
    def make_theme_page(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=13)
        box.set_margin_top(10)
        box.set_margin_bottom(12)
        box.set_margin_start(28)
        box.set_margin_end(28)

        h = Gtk.Label(label=self.t("theme_title"))
        h.add_css_class("page-title")
        h.set_xalign(0)
        box.append(h)

        sub = Gtk.Label(label=self.t("theme_sub"))
        sub.add_css_class("page-sub")
        sub.set_xalign(0)
        sub.set_wrap(True)
        box.append(sub)

        m_lbl = Gtk.Label(label=self.t("mode_lbl"))
        m_lbl.add_css_class("section-lbl")
        m_lbl.set_xalign(0)
        box.append(m_lbl)

        mode_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        mode_row.set_homogeneous(True)
        self.mode_btns: dict[str, Gtk.Button] = {}
        for m_key, ico, m_txt in (("dark", "☾", self.t("mode_dark")), ("light", "☀", self.t("mode_light"))):
            b = Gtk.Button(label=f"{ico}   {m_txt}")
            b.add_css_class("choice-btn")
            if self.theme_mode == m_key:
                b.add_css_class("selected")
            b.connect("clicked", lambda _, k=m_key: self.select_theme(mode=k))
            self.mode_btns[m_key] = b
            mode_row.append(b)
        box.append(mode_row)

        s_lbl = Gtk.Label(label=self.t("scheme_lbl"))
        s_lbl.add_css_class("section-lbl")
        s_lbl.set_xalign(0)
        box.append(s_lbl)

        s_grid = Gtk.Grid()
        s_grid.set_column_spacing(10)
        s_grid.set_row_spacing(10)
        s_grid.set_column_homogeneous(True)
        self.scheme_btns: dict[str, Gtk.Button] = {}

        for i, (sk, sname, sdesc, swatches) in enumerate(self.get_de_schemes()):
            b = Gtk.Button()
            b.add_css_class("choice-btn")
            if self.theme_scheme == sk:
                b.add_css_class("selected")
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
            sw_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=3)
            sw_box.set_valign(Gtk.Align.CENTER)
            for col in swatches:
                d = Gtk.Box()
                d.add_css_class("swatch-pill")
                cp = Gtk.CssProvider()
                cp.load_from_string(f"box {{ background-color: {col}; }}")
                d.get_style_context().add_provider(cp, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
                sw_box.append(d)
            row.append(sw_box)

            tc = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=1)
            l1 = Gtk.Label(label=sname)
            l1.add_css_class("wp-name")
            l1.set_xalign(0)
            l2 = Gtk.Label(label=sdesc)
            l2.add_css_class("wp-desc")
            l2.set_xalign(0)
            tc.append(l1)
            tc.append(l2)
            row.append(tc)
            b.set_child(row)
            b.connect("clicked", lambda _, k=sk: self.select_theme(scheme=k))
            self.scheme_btns[sk] = b
            s_grid.attach(b, i % 3, i // 3, 1, 1)
        box.append(s_grid)

        o_lbl = Gtk.Label(label=self.t("term_lbl"))
        o_lbl.add_css_class("section-lbl")
        o_lbl.set_xalign(0)
        box.append(o_lbl)

        op_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        op_row.set_homogeneous(True)
        self.alac_btns: dict[float, Gtk.Button] = {}
        for val, lbl in [
            (0.65, "65% · " + ("Стекло" if self.lang == "ru" else "Glass")),
            (0.75, "75% · ChorOS"),
            (0.90, "90% · " + ("Мягко" if self.lang == "ru" else "Soft")),
            (1.00, "100% · " + ("Плотно" if self.lang == "ru" else "Solid")),
        ]:
            b = Gtk.Button(label=lbl)
            b.add_css_class("choice-btn")
            if abs(self.alacritty_opacity - val) < 0.01:
                b.add_css_class("selected")
            b.connect("clicked", lambda _, v=val: self.select_alacritty_opacity(v))
            self.alac_btns[val] = b
            op_row.append(b)
        box.append(op_row)

        # Live Alacritty glass window floating over actual 2K ChorOS wallpaper!
        self.alac_stage = Gtk.Overlay()
        self.alac_stage.add_css_class("alac-stage")
        self.alac_stage.set_overflow(Gtk.Overflow.HIDDEN)
        self.alac_bg_pic = Gtk.Picture()
        self.alac_bg_pic.set_content_fit(Gtk.ContentFit.COVER)
        self.alac_bg_pic.set_size_request(-1, 116)
        self.alac_bg_pic.set_can_shrink(True)
        self.alac_stage.set_child(self.alac_bg_pic)
        self.refresh_alac_bg()

        self.alac_win = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        self.alac_win.add_css_class("alac-win")
        self._apply_alac_preview_class()
        l1 = Gtk.Label(label=f"choros@{self.de} ~ $ fastfetch")
        l1.set_xalign(0)
        l2 = Gtk.Label(label=f"OS      › ChorOS (Chorus Linux) {self.sys_info['version']}")
        l2.add_css_class("wp-desc")
        l2.set_xalign(0)
        l3 = Gtk.Label(label=f"Kernel  › {self.sys_info['kernel']}   ·   DE › {DE_LABELS[self.de]}")
        l3.add_css_class("wp-desc")
        l3.set_xalign(0)
        self.alac_win.append(l1)
        self.alac_win.append(l2)
        self.alac_win.append(l3)
        self.alac_stage.add_overlay(self.alac_win)
        box.append(self.alac_stage)

        scroll.set_child(box)
        return scroll

    def refresh_alac_bg(self) -> None:
        wp = find_wallpaper(self.selected_wp)
        if wp and hasattr(self, "alac_bg_pic"):
            self.alac_bg_pic.set_filename(str(wp))

    def _apply_alac_preview_class(self) -> None:
        for cls in ("op-65", "op-75", "op-90", "op-100"):
            self.alac_win.remove_css_class(cls)
        self.alac_win.add_css_class({0.65: "op-65", 0.75: "op-75", 0.90: "op-90", 1.00: "op-100"}.get(self.alacritty_opacity, "op-75"))

    def get_de_schemes(self) -> list[tuple[str, str, str, tuple[str, str, str]]]:
        ru = self.lang == "ru"
        if self.de == "hyprland":
            return [
                ("m3-monochrome", "M3 Monochrome", "Фирменный" if ru else "Signature", ("#131313", "#737373", "#ffffff")),
                ("m3-tonal-spot", "Tonal Spot", "Из обоев" if ru else "From wallpaper", ("#0f1c2e", "#38bdf8", "#e0f2fe")),
                ("vibrant", "Vibrant", "Яркие акценты" if ru else "Bold accents", ("#1d1030", "#a855f7", "#f3e8ff")),
                ("soft", "Soft", "Пастель" if ru else "Soft pastel", ("#0f2422", "#2dd4bf", "#ccfbf1")),
                ("muted", "Muted", "Спокойная" if ru else "Calm muted", ("#161b26", "#64748b", "#cbd5e1")),
            ]
        if self.de == "kde":
            return [
                ("m3-monochrome", "ChorOS Mono", "Тёмно-серый и белый" if ru else "Dark gray & white", ("#121316", "#52525b", "#f5f5f5")),
                ("m3-tonal-spot", "Breeze Classic", "Синий Plasma" if ru else "Classic Plasma", ("#1b1e20", "#3daee9", "#eff0f1")),
            ]
        if self.de == "gnome":
            return [
                ("m3-monochrome", "Slate Mono", "Монохром ChorOS" if ru else "ChorOS slate", ("#141518", "#6b7280", "#f3f4f6")),
                ("m3-tonal-spot", "Ocean Blue", "Синий" if ru else "Blue accent", ("#131924", "#3584e4", "#dbeafe")),
                ("vibrant", "Violet", "Фиолетовый" if ru else "Purple accent", ("#1c1324", "#9141ac", "#f3e8ff")),
                ("soft", "Teal", "Бирюзовый" if ru else "Teal accent", ("#111f21", "#2190a4", "#cffafe")),
            ]
        return [("m3-monochrome", "Adwaita Mono", "Чистый монохром" if ru else "Clean mono", ("#141518", "#52525b", "#f3f4f6"))]

    def select_theme(self, mode: str | None = None, scheme: str | None = None) -> None:
        if mode:
            self.theme_mode = mode
            for k, b in self.mode_btns.items():
                b.remove_css_class("selected")
                if k == mode:
                    b.add_css_class("selected")
        if scheme:
            self.theme_scheme = scheme
            self.ambient.set_accent_rgb(SCHEME_RGB.get(scheme, (0.95, 0.96, 1.0)))
            for k, b in self.scheme_btns.items():
                b.remove_css_class("selected")
                if k == scheme:
                    b.add_css_class("selected")
        apply_theme(self.de, self.theme_mode, self.theme_scheme)
        self.show_toast()

    def select_alacritty_opacity(self, val: float) -> None:
        self.alacritty_opacity = val
        for k, b in self.alac_btns.items():
            b.remove_css_class("selected")
            if abs(k - val) < 0.01:
                b.add_css_class("selected")
        self._apply_alac_preview_class()
        apply_alacritty_opacity(val)
        self.show_toast(f"Alacritty: {int(val * 100)}% ✓")

    # ── Page 3: Real-Wallpaper Live Bar Studio ────────────────────────────────
    def make_bar_page(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=13)
        box.set_margin_top(10)
        box.set_margin_bottom(12)
        box.set_margin_start(28)
        box.set_margin_end(28)

        hdr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        h = Gtk.Label(label=f"{self.t('bar_title')} · {DE_LABELS[self.de]}")
        h.add_css_class("page-title")
        h.set_xalign(0)
        h.set_hexpand(True)
        hdr.append(h)

        adv = Gtk.Button(label="⚙  " + self.t("open_adv"))
        adv.add_css_class("pill-chip")
        adv.set_valign(Gtk.Align.CENTER)
        adv.connect("clicked", lambda _: open_de_settings(self.de))
        hdr.append(adv)
        box.append(hdr)

        sub = Gtk.Label(label=self.t(f"bar_sub_{self.de}"))
        sub.add_css_class("page-sub")
        sub.set_xalign(0)
        sub.set_wrap(True)
        box.append(sub)

        self.preview_container = Gtk.Overlay()
        self.preview_container.add_css_class("studio-screen")
        self.preview_container.set_overflow(Gtk.Overflow.HIDDEN)
        box.append(self.preview_container)
        self.refresh_bar_preview()

        controls = Gtk.Grid()
        controls.set_column_spacing(12)
        controls.set_row_spacing(12)
        controls.set_column_homogeneous(True)
        c_idx = 0

        def add_ctrl(title, options, key):
            nonlocal c_idx
            col_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            self._add_choice_row(col_box, title, options, key)
            controls.attach(col_box, c_idx % 2, c_idx // 2, 1, 1)
            c_idx += 1

        if self.de in ("hyprland", "kde", "xfce"):
            add_ctrl(self.t("pos_lbl"), [("top", "⬆  " + self.t("pos_top")), ("bottom", "⬇  " + self.t("pos_bottom"))], "pos")
        if self.de in ("hyprland", "kde"):
            add_ctrl(self.t("style_lbl"), [("full", "▬  " + self.t("style_full")), ("pill", "◯  " + self.t("style_pill"))], "style")
        if self.de in ("hyprland", "xfce"):
            add_ctrl(self.t("opacity_lbl"), [(0.68, self.t("op_glass")), (0.92, self.t("op_brand")), (1.0, self.t("op_solid"))], "opacity")
        if self.de == "hyprland":
            add_ctrl(self.t("dock_lbl"), [(False, self.t("dock_off")), (True, self.t("dock_on"))], "dock")
        if self.de in ("kde", "xfce"):
            sizes = [(36, "36px"), (44, "44px"), (52, "52px")] if self.de == "kde" else [(30, "30px"), (36, "36px"), (44, "44px")]
            add_ctrl(self.t("size_lbl"), sizes, "size")
        if self.de == "gnome":
            add_ctrl(self.t("win_btns_lbl"), [("right", self.t("wb_right")), ("minimal", self.t("wb_min")), ("left", self.t("wb_left"))], "win_btns")
            add_ctrl(self.t("clock_lbl"), [(True, "✓  On"), (False, "✕  Min")], "clock_extra")

        box.append(controls)
        scroll.set_child(box)
        return scroll

    def _add_choice_row(self, parent: Gtk.Box, title: str, options: list, state_key: str) -> None:
        lbl = Gtk.Label(label=title)
        lbl.add_css_class("section-lbl")
        lbl.set_xalign(0)
        parent.append(lbl)

        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=7)
        row.set_homogeneous(True)
        group_btns: list[tuple[object, Gtk.Button]] = []

        def on_pick(val):
            self.bar_state[state_key] = val
            for v, b in group_btns:
                b.remove_css_class("selected")
                if v == val:
                    b.add_css_class("selected")
            self.refresh_bar_preview()
            apply_bar_settings(self.de, self.bar_state)
            self.show_toast()

        for val, text in options:
            b = Gtk.Button(label=text)
            b.add_css_class("choice-btn")
            if self.bar_state.get(state_key) == val:
                b.add_css_class("selected")
            b.connect("clicked", lambda _, v=val: on_pick(v))
            group_btns.append((val, b))
            row.append(b)
        parent.append(row)

    def refresh_bar_preview(self) -> None:
        if hasattr(self, "_studio_fg") and self._studio_fg is not None:
            self.preview_container.remove_overlay(self._studio_fg)
            self._studio_fg = None

        wp_path = find_wallpaper(self.selected_wp)
        if wp_path:
            bg = Gtk.Picture.new_for_filename(str(wp_path))
            bg.set_content_fit(Gtk.ContentFit.COVER)
            bg.set_size_request(-1, 214)
            bg.set_can_shrink(True)
            self.preview_container.set_child(bg)

        fg = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        fg.set_hexpand(True)
        fg.set_vexpand(True)
        self._studio_fg = fg

        bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=7)
        bar.add_css_class("mini-bar")
        if self.bar_state["style"] == "pill":
            bar.add_css_class("pill")
        if self.bar_state["opacity"] <= 0.72:
            bar.add_css_class("glass")
        elif self.bar_state["opacity"] >= 0.99:
            bar.add_css_class("solid")

        now_hm = datetime.now().strftime("%H:%M")
        logo_path = find_logo()

        if self.de == "hyprland":
            c_s = Gtk.Label(label="⌕")
            c_s.add_css_class("mini-chip")
            bar.append(c_s)
            if logo_path:
                lp = Gtk.Picture.new_for_filename(str(logo_path))
                lp.set_size_request(15, 15)
                lp.set_can_shrink(True)
                bar.append(lp)
            for txt in (now_hm, "CPU 3%", "RAM 2.1G", "TEMP 37°"):
                c = Gtk.Label(label=txt)
                c.add_css_class("mini-chip")
                bar.append(c)
        elif self.de == "kde":
            if logo_path:
                lp = Gtk.Picture.new_for_filename(str(logo_path))
                lp.set_size_request(15, 15)
                bar.append(lp)
            for txt in ("ChorOS", "Dolphin", "Alacritty", self.sys_info["browser"]):
                c = Gtk.Label(label=txt)
                c.add_css_class("mini-chip")
                bar.append(c)
        elif self.de == "gnome":
            c = Gtk.Label(label="● Activities")
            c.add_css_class("mini-chip")
            bar.append(c)
        else:
            for txt in ("◎ Apps", "Alacritty", "Files"):
                c = Gtk.Label(label=txt)
                c.add_css_class("mini-chip")
                bar.append(c)

        sp1 = Gtk.Box(); sp1.set_hexpand(True); bar.append(sp1)

        if self.de == "hyprland":
            ws_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
            ws_box.set_valign(Gtk.Align.CENTER)
            for i in range(5):
                d = Gtk.Box()
                d.add_css_class("mini-ws-active" if i == 0 else "mini-ws")
                ws_box.append(d)
            bar.append(ws_box)
        elif self.de == "gnome":
            clk = f"Sun 27 Dec  {now_hm}" if self.bar_state["clock_extra"] else now_hm
            c = Gtk.Label(label=clk)
            c.add_css_class("mini-chip")
            bar.append(c)

        sp2 = Gtk.Box(); sp2.set_hexpand(True); bar.append(sp2)

        right_txt = "Wi-Fi · Vol · ⏻" if self.de != "gnome" else ("Wi-Fi · 94% · ⏻" if self.bar_state["clock_extra"] else "Wi-Fi · ⏻")
        rt = Gtk.Label(label=right_txt)
        rt.add_css_class("mini-chip")
        bar.append(rt)

        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        body.set_vexpand(True)
        body.set_valign(Gtk.Align.CENTER)
        body.set_halign(Gtk.Align.CENTER)

        win_mock = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        win_mock.add_css_class("mini-window")
        win_mock.set_size_request(330, 74)
        w_hdr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        btns_str = "● ● ●" if self.bar_state["win_btns"] != "minimal" else "✕"
        if self.de == "gnome" and self.bar_state["win_btns"] == "left":
            w_hdr.append(Gtk.Label(label=btns_str))
            s = Gtk.Box(); s.set_hexpand(True); w_hdr.append(s)
            w_hdr.append(Gtk.Label(label="Alacritty"))
        else:
            w_hdr.append(Gtk.Label(label="Alacritty — choros"))
            s = Gtk.Box(); s.set_hexpand(True); w_hdr.append(s)
            w_hdr.append(Gtk.Label(label=btns_str if self.de == "gnome" else "—  □  ✕"))
        win_mock.append(w_hdr)
        w_body = Gtk.Label(label=f"ChorOS {self.sys_info['version']} · {DE_LABELS[self.de]} · {self.sys_info['kernel']}")
        w_body.add_css_class("wp-desc")
        w_body.set_xalign(0)
        win_mock.append(w_body)
        body.append(win_mock)

        dock_w = None
        if self.de == "hyprland" and self.bar_state["dock"]:
            dock_w = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
            dock_w.add_css_class("mini-dock")
            dock_w.set_halign(Gtk.Align.CENTER)
            for _ in range(5):
                dot = Gtk.Box()
                dot.add_css_class("mini-dock-dot")
                dock_w.append(dot)

        if self.bar_state["pos"] == "top":
            fg.append(bar)
            fg.append(body)
            if dock_w:
                fg.append(dock_w)
        else:
            fg.append(body)
            if dock_w:
                fg.append(dock_w)
            fg.append(bar)

        self.preview_container.add_overlay(fg)

    # ── Page 4: Interactive Keycap Deck ───────────────────────────────────────
    def get_de_shortcuts(self) -> list[tuple[str, list[str], str]]:
        ru = self.lang == "ru"
        common = [
            ("term", ["Win", "`"], "Терминал Alacritty (и Win + Enter)" if ru else "Alacritty terminal (also Win + Enter)"),
            ("browser", ["Win", "W"], f"Открыть {self.sys_info['browser']}" if ru else f"Launch {self.sys_info['browser']}"),
            ("files", ["Win", "E"], "Файловый менеджер Dolphin" if ru else "Dolphin File Manager"),
            ("close", ["Win", "Q"], "Закрыть окно (или Alt + F4)" if ru else "Close window (or Alt + F4)"),
            ("layout", ["Alt", "Shift"], "Переключить раскладку" if ru else "Switch keyboard layout"),
            ("guide", ["Win", "F1"], "Открыть этот гид снова" if ru else "Reopen this guide anytime"),
        ]
        if self.de == "hyprland":
            extra = [
                ("launcher", ["Win"], "Меню Noctalia (или Win + D)" if ru else "Noctalia launcher (or Win + D)"),
                ("ws", ["Win", "1..0"], "10 рабочих столов" if ru else "10 persistent workspaces"),
                ("float", ["Win", "V"], "Плавающее / плиточное окно" if ru else "Toggle floating window"),
                ("full", ["Win", "F"], "На весь экран" if ru else "Toggle fullscreen"),
                ("shot", ["Print"], "Скриншот области в буфер" if ru else "Region screenshot to clipboard"),
                ("drag", ["Win", "ЛКМ" if ru else "LMB"], "Перетаскивать окно мышью" if ru else "Drag window with mouse"),
            ]
            return extra[:2] + common[:4] + extra[2:] + common[4:]
        if self.de == "kde":
            return [("launcher", ["Win"], "Меню «Пуск» ChorOS" if ru else "ChorOS Start menu")] + common + [("shot", ["Print"], "Скриншот (Spectacle)" if ru else "Screenshot (Spectacle)")]
        if self.de == "gnome":
            return [("launcher", ["Win"], "Обзор GNOME" if ru else "GNOME Activities")] + common + [("shot", ["Print"], "Скриншот / запись" if ru else "Screenshot / record")]
        return [("launcher", ["Alt", "F1"], "Меню Xfce" if ru else "Xfce Menu")] + common + [("shot", ["Print"], "Скриншот (Spectacle)" if ru else "Screenshot (Spectacle)")]

    def make_keys_page(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        box.set_margin_top(10)
        box.set_margin_bottom(12)
        box.set_margin_start(28)
        box.set_margin_end(28)

        hdr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        h = Gtk.Label(label=self.t("keys_title"))
        h.add_css_class("page-title")
        h.set_xalign(0)
        h.set_hexpand(True)
        hdr.append(h)

        self.lbl_live_key = Gtk.Label(label=self.t("keys_live_wait"))
        self.lbl_live_key.add_css_class("pill-chip")
        hdr.append(self.lbl_live_key)

        self.shortcuts = self.get_de_shortcuts()
        self.lbl_key_prog = Gtk.Label(label=f"{self.t('keys_progress')}: {len(self.checked_keys)}/{len(self.shortcuts)}")
        self.lbl_key_prog.add_css_class("pill-chip")
        hdr.append(self.lbl_key_prog)
        box.append(hdr)

        sub = Gtk.Label(label=self.t("keys_sub"))
        sub.add_css_class("page-sub")
        sub.set_xalign(0)
        sub.set_wrap(True)
        box.append(sub)

        grid = Gtk.Grid()
        grid.set_column_spacing(10)
        grid.set_row_spacing(10)
        grid.set_column_homogeneous(True)
        self.key_cards: dict[str, tuple[Gtk.Button, Gtk.Label]] = {}

        for i, (kid, caps, desc) in enumerate(self.shortcuts):
            btn = Gtk.Button()
            btn.add_css_class("key-card")
            if kid in self.checked_keys:
                btn.add_css_class("checked")

            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
            caps_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
            for idx_c, cap in enumerate(caps):
                if idx_c > 0:
                    plus = Gtk.Label(label="+")
                    plus.add_css_class("wp-desc")
                    caps_box.append(plus)
                k = Gtk.Label(label=cap)
                k.add_css_class("keycap")
                caps_box.append(k)
            row.append(caps_box)

            dl = Gtk.Label(label=desc)
            dl.add_css_class("key-desc")
            dl.set_xalign(0)
            dl.set_wrap(True)
            dl.set_hexpand(True)
            row.append(dl)

            chk = Gtk.Label(label="✓" if kid in self.checked_keys else "")
            chk.add_css_class("wp-name")
            row.append(chk)

            btn.set_child(row)
            btn.connect("clicked", lambda _, key_id=kid: self.mark_key(key_id))
            self.key_cards[kid] = (btn, chk)
            grid.attach(btn, i % 2, i // 2, 1, 1)

        box.append(grid)
        scroll.set_child(box)
        return scroll

    def mark_key(self, kid: str) -> None:
        if kid in self.checked_keys:
            return
        self.checked_keys.add(kid)
        if kid in self.key_cards:
            btn, chk = self.key_cards[kid]
            btn.add_css_class("checked")
            chk.set_label("✓")
        if hasattr(self, "lbl_key_prog"):
            self.lbl_key_prog.set_label(f"{self.t('keys_progress')}: {len(self.checked_keys)}/{len(self.shortcuts)}")

    def on_key_pressed(self, _ctrl, keyval, _keycode, state) -> bool:
        if keyval == Gdk.KEY_Right and (state & Gdk.ModifierType.ALT_MASK):
            self.go_step(self.step + 1)
            return True
        if keyval == Gdk.KEY_Left and (state & Gdk.ModifierType.ALT_MASK):
            self.go_step(self.step - 1)
            return True
        if self.step == 4:
            raw = Gdk.keyval_name(keyval) or ""
            keyname = raw.lower()
            if hasattr(self, "lbl_live_key") and raw:
                self.lbl_live_key.set_label(f"{self.t('keys_live_hit')} {raw}")
            if keyname in ("super_l", "super_r"):
                self.mark_key("launcher")
            elif keyname in ("grave", "return"):
                self.mark_key("term")
            elif keyname == "w":
                self.mark_key("browser")
            elif keyname == "e":
                self.mark_key("files")
            elif keyname == "q":
                self.mark_key("close")
            elif keyname == "v":
                self.mark_key("float")
            elif keyname == "f":
                self.mark_key("full")
            elif keyname == "print":
                self.mark_key("shot")
            elif keyname == "f1":
                self.mark_key("guide")
            elif keyname in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0"):
                self.mark_key("ws")
        return False

    # ── Page 5: Ready Command Deck ────────────────────────────────────────────
    def make_done_page(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        box.set_margin_top(14)
        box.set_margin_bottom(14)
        box.set_margin_start(28)
        box.set_margin_end(28)

        h = Gtk.Label(label=self.t("done_title"))
        h.add_css_class("page-title")
        h.set_xalign(0)
        box.append(h)

        sub = Gtk.Label(label=self.t("done_sub"))
        sub.add_css_class("page-sub")
        sub.set_xalign(0)
        sub.set_wrap(True)
        box.append(sub)

        actions: list[tuple[str, str, str, object]] = [
            ("⚙", self.t("act_settings"), self.t("act_settings_d"), lambda: open_de_settings(self.de)),
            ("↻", self.t("act_update"), self.t("act_update_d"), lambda: run_bg(["alacritty", "-e", "/usr/local/bin/choros-update", "--pause"])),
        ]

        if Path("/opt/zapret-discord-youtube-linux/service.sh").exists():
            actions.append((
                "⚡", self.t("act_zapret"), self.t("act_zapret_d"),
                lambda: run_bg(["alacritty", "--working-directory", "/opt/zapret-discord-youtube-linux", "-e", "bash", "-c", './service.sh; echo ""; read -r -p "Enter..."']),
            ))

        unlocker = Path.home() / ".local" / "share" / "ag-unlocker" / "launch.sh"
        if unlocker.exists():
            actions.append(("🔓", self.t("act_unlocker"), self.t("act_unlocker_d"), lambda p=str(unlocker): run_bg(["bash", p])))

        actions.extend([
            ("✈", self.t("act_tg"), self.t("act_tg_d"), lambda: run_bg(["/usr/local/bin/choros-open-browser", "https://t.me/chorusos"])),
            ("★", self.t("act_gh"), self.t("act_gh_d"), lambda: run_bg(["/usr/local/bin/choros-open-browser", "https://github.com/TheLol1k/Chorus-Linux"])),
        ])

        grid = Gtk.Grid()
        grid.set_column_spacing(12)
        grid.set_row_spacing(12)
        grid.set_column_homogeneous(True)

        for i, (ico, title, desc, fn) in enumerate(actions):
            btn = Gtk.Button()
            btn.add_css_class("action-card")
            inner = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            il = Gtk.Label(label=ico)
            il.set_size_request(30, 30)
            inner.append(il)
            tc = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            l1 = Gtk.Label(label=title)
            l1.add_css_class("wp-name")
            l1.set_xalign(0)
            l2 = Gtk.Label(label=desc)
            l2.add_css_class("wp-desc")
            l2.set_xalign(0)
            l2.set_wrap(True)
            tc.append(l1)
            tc.append(l2)
            inner.append(tc)
            btn.set_child(inner)
            btn.connect("clicked", lambda _, f=fn: f())
            grid.attach(btn, i % 2, i // 2, 1, 1)

        box.append(grid)

        self.chk_show_next = Gtk.CheckButton(label=self.t("show_next"))
        self.chk_show_next.set_active(False)
        self.chk_show_next.set_margin_top(6)
        box.append(self.chk_show_next)

        scroll.set_child(box)
        return scroll


class ChorosWelcomeApp(Adw.Application):
    def __init__(self, de: str, lang: str):
        super().__init__(application_id="org.choros.Welcome", flags=Gio.ApplicationFlags.FLAGS_NONE)
        self.de = de
        self.lang = lang

    def do_activate(self):
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        win = self.props.active_window
        if not win:
            win = ChorosWelcomeWindow(self, self.de, self.lang)
        win.present()


def main():
    parser = argparse.ArgumentParser(description="ChorOS First Start Guide")
    parser.add_argument("--autostart", action="store_true", help="Exit silently if already completed or on Live ISO")
    parser.add_argument("--de", choices=["hyprland", "kde", "gnome", "xfce"], default=None)
    parser.add_argument("--lang", choices=["ru", "en"], default=None)
    args, unknown = parser.parse_known_args()

    if args.autostart:
        if os.environ.get("USER") == "liveuser" or DONE_FLAG.exists():
            return 0

    de = detect_de(args.de)
    lang = args.lang or detect_lang()
    app = ChorosWelcomeApp(de=de, lang=lang)
    return app.run([sys.argv[0]] + unknown)


if __name__ == "__main__":
    sys.exit(main())
