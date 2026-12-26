#!/usr/bin/env python3
"""
ChorOS (Chorus Linux) — First Start Guide & Adaptive Control Hub (v2.0 Glass Edition)
Native GTK4 + libadwaita translucent frosted-glass onboarding for Hyprland, KDE Plasma, GNOME, and Xfce.
"""
import argparse
import math
import os
import re
import shutil
import subprocess
import sys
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
    ("choros-dark.jpg", "ChorOS Dark", "Фирменный чёрный", "Signature dark"),
    ("choros-waves.jpg", "Neon Waves", "Неоновые волны", "Neon waves"),
    ("choros-mountains.jpg", "Mountains", "Минимализм гор", "Minimal mountains"),
    ("choros-synthwave.jpg", "Synthwave", "Ретро-волна", "Retro synthwave"),
    ("choros-light.jpg", "Light Minimal", "Светлый минимал", "Clean light"),
]

STATE_DIR = Path.home() / ".local" / "state" / "choros"
DONE_FLAG = STATE_DIR / "welcome-done"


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
        if cmd_exists("plasma-apply-wallpaperimage"):
            return run_sync(["plasma-apply-wallpaperimage", p])
        return False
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
                    xout = subprocess.check_output(["xrandr", "--query"], text=True)
                    for ln in xout.splitlines():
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
            target = "ChorOSMono" if scheme == "m3-monochrome" else "BreezeDark"
            run_sync(["plasma-apply-colorscheme", target])
        return True
    if de == "gnome":
        if cmd_exists("gsettings"):
            run_sync(["gsettings", "set", "org.gnome.desktop.interface", "color-scheme", "prefer-light" if mode == "light" else "prefer-dark"])
            run_sync(["gsettings", "set", "org.gnome.desktop.interface", "gtk-theme", "Adwaita" if mode == "light" else "Adwaita-dark"])
            accent_map = {
                "m3-monochrome": "slate",
                "m3-tonal-spot": "blue",
                "vibrant": "purple",
                "soft": "teal",
                "muted": "slate",
            }
            run_sync(["gsettings", "set", "org.gnome.desktop.interface", "accent-color", accent_map.get(scheme, "slate")])
            return True
        return False
    if de == "xfce":
        if cmd_exists("xfconf-query"):
            theme_name = "Adwaita" if mode == "light" else "Adwaita-dark"
            run_sync(["xfconf-query", "-c", "xsettings", "-p", "/Net/ThemeName", "-n", "-t", "string", "-s", theme_name])
            return True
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
        js = f"""
var ps = panels();
for (var i = 0; i < ps.length; i++) {{
  ps[i].location = "{loc}";
  ps[i].floating = {flt};
  ps[i].height = {int(size)};
}}
"""
        return run_sync([
            "gdbus", "call", "--session",
            "--dest", "org.kde.plasmashell",
            "--object-path", "/PlasmaShell",
            "--method", "org.kde.PlasmaShell.evaluateScript", js,
        ])

    if de == "gnome":
        if not cmd_exists("gsettings"):
            return False
        layouts = {
            "right": "appmenu:minimize,maximize,close",
            "minimal": "appmenu:close",
            "left": "close,minimize,maximize:appmenu",
        }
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


# ── Custom 60fps Cairo Harmonic Wave Background ───────────────────────────────

class HarmonicWaveCanvas(Gtk.DrawingArea):
    """Subtle monochrome harmonic waves inspired by Chorus Linux brand acoustics."""

    def __init__(self):
        super().__init__()
        self._phase = 0.0
        self.set_hexpand(True)
        self.set_vexpand(True)
        self.set_can_target(False)
        self.set_draw_func(self._on_draw)
        self.add_tick_callback(self._on_tick)

    def _on_tick(self, _widget, _clock):
        self._phase += 0.016
        self.queue_draw()
        return True

    def _on_draw(self, _area, cr, width, height):
        if width <= 0 or height <= 0:
            return
        # Subtle radial top spotlight
        cr.save()
        waves = [
            (0.08, 22.0, 0.0085, 1.0, 0.52, 1.6),
            (0.055, 15.0, 0.0125, -1.4, 0.58, 1.2),
            (0.04, 28.0, 0.0062, 0.7, 0.45, 1.0),
        ]
        for alpha, amp, freq, speed, y_ratio, lw in waves:
            cr.set_source_rgba(0.95, 0.96, 1.0, alpha)
            cr.set_line_width(lw)
            y0 = height * y_ratio
            step = max(6, width // 90)
            for x in range(0, width + step, step):
                env = math.sin((x / max(1, width)) * math.pi)
                y = y0 + math.sin(x * freq + self._phase * speed) * amp * env
                if x == 0:
                    cr.move_to(x, y)
                else:
                    cr.line_to(x, y)
            cr.stroke()
        cr.restore()


# ── Translations ──────────────────────────────────────────────────────────────

I18N = {
    "ru": {
        "app_title": "Гид по ChorOS",
        "steps": ["Старт", "Обои", "Тема", "Панель", "Клавиши", "Готово"],
        "back": "← Назад",
        "next": "Далее →",
        "start_btn": "Настроить систему →",
        "finish_btn": "Готово",
        "welcome_kicker": "ПЕРВЫЙ ЗАПУСК · CHORUS LINUX",
        "welcome_h": "Добро пожаловать в ChorOS",
        "welcome_sub": "Сделаем систему идеально под тебя: выберем 2K-обои, тему, стиль панели и разберёмся с клавишами за минуту.",
        "de_detected": "Окружение",
        "browser_lbl": "Браузер",
        "kernel_lbl": "Ядро",
        "wp_title": "Галерея обоев 2K",
        "wp_sub": "Кликни по любой карточке — обои сменятся прямо сейчас (а в Hyprland синхронизируются с экраном входа).",
        "wp_applied": "Обои применены:",
        "wp_active": "✓ Активны",
        "theme_title": "Тема и атмосфера",
        "theme_sub": "Переключай тёмный/светлый режим, цветовую палитру и прозрачность стекла в терминале Alacritty.",
        "mode_lbl": "Режим интерфейса",
        "mode_dark": "Тёмная",
        "mode_light": "Светлая",
        "scheme_lbl": "Цветовая палитра",
        "term_lbl": "Прозрачность Alacritty",
        "bar_title": "Студия панели",
        "bar_sub_hyprland": "Настрой бар и док Noctalia в реальном времени — превью и настоящий бар обновляются сразу.",
        "bar_sub_kde": "Настрой расположение, плавающий стиль и высоту панели KDE Plasma 6.",
        "bar_sub_gnome": "Настрой кнопки окон и индикаторы в верхнем баре GNOME.",
        "bar_sub_xfce": "Настрой положение, высоту и прозрачность панели Xfce 4.20.",
        "pos_lbl": "Положение",
        "pos_top": "Сверху",
        "pos_bottom": "Снизу",
        "style_lbl": "Стиль",
        "style_full": "Сплошной",
        "style_pill": "Парящая пилюля",
        "opacity_lbl": "Стекло / Фон",
        "op_glass": "Стекло 68%",
        "op_brand": "ChorOS 92%",
        "op_solid": "Плотный 100%",
        "dock_lbl": "Док Noctalia",
        "dock_on": "Показать",
        "dock_off": "Скрыть",
        "size_lbl": "Высота",
        "win_btns_lbl": "Кнопки окон",
        "wb_right": "Справа",
        "wb_min": "Только ✕",
        "wb_left": "Слева (macOS)",
        "clock_lbl": "Дата и заряд в баре",
        "open_adv": "Полные настройки окружения",
        "keys_title": "Клавиши, которые стоит знать",
        "keys_sub": "Нажми нужную клавишу на клавиатуре или кликни по плитке — она отметится галочкой.",
        "keys_progress": "Проверено",
        "done_title": "ChorOS настроен и готов",
        "done_sub": "Этот гид всегда доступен из меню приложений или по сочетанию Win + F1.",
        "act_settings": "Системные настройки",
        "act_settings_d": "Тонкая настройка окружения",
        "act_update": "Обновить ChorOS",
        "act_update_d": "Пакеты, ядро и драйверы (choros-update)",
        "act_zapret": "Запустить Zapret",
        "act_zapret_d": "Обход Discord и YouTube (service.sh)",
        "act_unlocker": "Открыть AI-Unlocker",
        "act_unlocker_d": "Настройка Antigravity",
        "act_tg": "Telegram @chorusos",
        "act_tg_d": "Новости, апдейты и чат",
        "act_gh": "GitHub Chorus-Linux",
        "act_gh_d": "Исходники и релизы",
        "show_next": "Открывать гид при следующем входе",
        "applied_toast": "Применено ✓",
    },
    "en": {
        "app_title": "ChorOS Guide",
        "steps": ["Start", "Wallpapers", "Theme", "Bar", "Keys", "Ready"],
        "back": "← Back",
        "next": "Next →",
        "start_btn": "Start setup →",
        "finish_btn": "Done",
        "welcome_kicker": "FIRST START · CHORUS LINUX",
        "welcome_h": "Welcome to ChorOS",
        "welcome_sub": "Dial in your 2K wallpaper, theme palette, live desktop bar, and core shortcuts in under a minute.",
        "de_detected": "Desktop",
        "browser_lbl": "Browser",
        "kernel_lbl": "Kernel",
        "wp_title": "2K Wallpaper Gallery",
        "wp_sub": "Click any card to apply it live on your desktop (and sync to Noctalia Greeter on Hyprland).",
        "wp_applied": "Wallpaper set:",
        "wp_active": "✓ Active",
        "theme_title": "Theme & Atmosphere",
        "theme_sub": "Switch dark/light mode, color scheme, and frosted glass opacity in Alacritty.",
        "mode_lbl": "Appearance",
        "mode_dark": "Dark",
        "mode_light": "Light",
        "scheme_lbl": "Color palette",
        "term_lbl": "Alacritty opacity",
        "bar_title": "Bar Studio",
        "bar_sub_hyprland": "Customize your Noctalia bar & dock live — both the preview and your real bar update instantly.",
        "bar_sub_kde": "Customize KDE Plasma 6 panel placement, floating mode, and height.",
        "bar_sub_gnome": "Customize GNOME window buttons and top bar indicators.",
        "bar_sub_xfce": "Customize Xfce 4.20 panel placement, height, and glass opacity.",
        "pos_lbl": "Position",
        "pos_top": "Top",
        "pos_bottom": "Bottom",
        "style_lbl": "Style",
        "style_full": "Full-Width",
        "style_pill": "Floating Pill",
        "opacity_lbl": "Glass / Opacity",
        "op_glass": "Glass 68%",
        "op_brand": "ChorOS 92%",
        "op_solid": "Solid 100%",
        "dock_lbl": "Noctalia Dock",
        "dock_on": "Show",
        "dock_off": "Hide",
        "size_lbl": "Height",
        "win_btns_lbl": "Window buttons",
        "wb_right": "Right",
        "wb_min": "Close only",
        "wb_left": "Left (macOS)",
        "clock_lbl": "Date & battery % in bar",
        "open_adv": "Open full desktop settings",
        "keys_title": "Keys to know",
        "keys_sub": "Press keys right now or click any tile to check it off.",
        "keys_progress": "Checked",
        "done_title": "ChorOS is ready to roll",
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
        "act_tg_d": "News, releases & community",
        "act_gh": "GitHub Chorus-Linux",
        "act_gh_d": "Source code & releases",
        "show_next": "Show this guide on next login",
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
    background-color: rgba(9, 11, 16, 0.48);
    background-image: none;
    color: #f3f4f6;
    font-family: "Inter", "Noto Sans", sans-serif;
}

scrolledwindow, viewport, stack, overlay {
    background-color: transparent;
    background-image: none;
}

.welcome-shell {
    background-color: rgba(12, 14, 20, 0.24);
    background-image: radial-gradient(ellipse at 50% 0%, rgba(255, 255, 255, 0.09) 0%, rgba(255, 255, 255, 0.0) 64%);
}

.topbar {
    background-color: rgba(255, 255, 255, 0.03);
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    padding: 12px 20px;
}

.brand-title {
    font-size: 14px;
    font-weight: 800;
    letter-spacing: 0.4px;
    color: #ffffff;
}

.de-badge {
    background-color: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 999px;
    padding: 4px 12px;
    font-size: 11px;
    font-weight: 600;
    color: #e5e7eb;
}

.stepper-capsule {
    background-color: rgba(0, 0, 0, 0.28);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 999px;
    padding: 3px;
}

.step-pill {
    background-color: transparent;
    border: none;
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 12px;
    font-weight: 600;
    color: rgba(229, 231, 235, 0.55);
    transition: all 240ms cubic-bezier(0.16, 1, 0.3, 1);
}
.step-pill:hover {
    color: #ffffff;
    background-color: rgba(255, 255, 255, 0.07);
}
.step-pill.active {
    background-color: rgba(255, 255, 255, 0.94);
    color: #090b10;
    box-shadow: 0 2px 14px rgba(255, 255, 255, 0.22);
}
.step-pill.visited {
    color: rgba(243, 244, 246, 0.85);
}

.icon-pill-btn {
    background-color: rgba(255, 255, 255, 0.07);
    border: 1px solid rgba(255, 255, 255, 0.13);
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 11px;
    font-weight: 700;
    color: #f3f4f6;
    transition: all 200ms cubic-bezier(0.16, 1, 0.3, 1);
}
.icon-pill-btn:hover {
    background-color: rgba(255, 255, 255, 0.18);
    border-color: rgba(255, 255, 255, 0.28);
}

.kicker {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2.0px;
    color: rgba(229, 231, 235, 0.65);
}
.hero-title {
    font-size: 36px;
    font-weight: 800;
    letter-spacing: -0.9px;
    color: #ffffff;
}
.page-title {
    font-size: 25px;
    font-weight: 800;
    letter-spacing: -0.5px;
    color: #ffffff;
}
.page-sub {
    font-size: 13.5px;
    color: rgba(229, 231, 235, 0.72);
}
.section-lbl {
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 1.3px;
    color: rgba(229, 231, 235, 0.58);
}

/* Frosted glass tiles */
.glass-panel {
    background-color: rgba(255, 255, 255, 0.055);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 18px;
    padding: 16px 18px;
    transition: all 240ms cubic-bezier(0.16, 1, 0.3, 1);
}

.hero-logo-box {
    background-color: rgba(255, 255, 255, 0.07);
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 24px;
    padding: 18px;
    box-shadow: 0 12px 36px rgba(0, 0, 0, 0.32);
}

.choice-btn {
    background-color: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.11);
    border-radius: 14px;
    padding: 11px 14px;
    color: rgba(243, 244, 246, 0.85);
    font-weight: 600;
    transition: all 220ms cubic-bezier(0.16, 1, 0.3, 1);
}
.choice-btn:hover {
    background-color: rgba(255, 255, 255, 0.11);
    border-color: rgba(255, 255, 255, 0.28);
    color: #ffffff;
}
.choice-btn.selected {
    background-color: rgba(255, 255, 255, 0.16);
    border: 1.5px solid rgba(255, 255, 255, 0.92);
    color: #ffffff;
    box-shadow: 0 4px 20px rgba(255, 255, 255, 0.12);
}

/* Edge-to-edge rounded 2K wallpaper cards */
.wp-btn {
    background-color: rgba(255, 255, 255, 0.04);
    border: 2px solid rgba(255, 255, 255, 0.12);
    border-radius: 18px;
    padding: 0px;
    transition: all 240ms cubic-bezier(0.16, 1, 0.3, 1);
}
.wp-btn:hover {
    border-color: rgba(255, 255, 255, 0.45);
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.38);
}
.wp-btn.selected {
    border: 2.5px solid #ffffff;
    box-shadow: 0 8px 30px rgba(255, 255, 255, 0.18);
}
.wp-clip {
    border-radius: 16px;
}
.wp-scrim {
    background-image: linear-gradient(180deg, rgba(0, 0, 0, 0.0) 0%, rgba(0, 0, 0, 0.18) 45%, rgba(6, 8, 12, 0.86) 100%);
    padding: 12px 14px;
}
.wp-tag {
    background-color: rgba(0, 0, 0, 0.56);
    border: 1px solid rgba(255, 255, 255, 0.22);
    border-radius: 999px;
    padding: 2px 9px;
    font-size: 10px;
    font-weight: 800;
    color: #ffffff;
}
.wp-tag.active-tag {
    background-color: #ffffff;
    color: #090b10;
    border-color: #ffffff;
}
.wp-name {
    font-size: 13.5px;
    font-weight: 700;
    color: #ffffff;
}
.wp-desc {
    font-size: 11.5px;
    color: rgba(229, 231, 235, 0.72);
}

/* Swatch palette strip inside theme cards */
.swatch-pill {
    border-radius: 6px;
    min-width: 14px;
    min-height: 24px;
    border: 1px solid rgba(255, 255, 255, 0.18);
}

/* Mini live frosted Alacritty preview */
.mini-alacritty {
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 14px;
    padding: 12px 16px;
    font-family: "JetBrainsMono Nerd Font", "JetBrains Mono", monospace;
    font-size: 11.5px;
    transition: background-color 240ms ease;
}
.mini-alacritty.op-65 { background-color: rgba(10, 12, 16, 0.42); }
.mini-alacritty.op-75 { background-color: rgba(10, 12, 16, 0.60); }
.mini-alacritty.op-90 { background-color: rgba(10, 12, 16, 0.82); }
.mini-alacritty.op-100 { background-color: rgba(10, 12, 16, 0.98); }

/* Live 2K-wallpaper Bar Studio screen */
.studio-screen {
    border: 1.5px solid rgba(255, 255, 255, 0.18);
    border-radius: 18px;
    min-height: 182px;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.36);
}
.mini-bar {
    background-color: rgba(14, 16, 22, 0.86);
    border-bottom: 1px solid rgba(255, 255, 255, 0.12);
    padding: 6px 12px;
    transition: all 260ms cubic-bezier(0.16, 1, 0.3, 1);
}
.mini-bar.pill {
    margin: 9px 16px;
    border-radius: 999px;
    border: 1px solid rgba(255, 255, 255, 0.22);
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.32);
}
.mini-bar.glass {
    background-color: rgba(18, 22, 30, 0.48);
}
.mini-bar.solid {
    background-color: rgba(12, 13, 18, 0.98);
}
.mini-chip {
    background-color: rgba(255, 255, 255, 0.12);
    border-radius: 999px;
    padding: 2px 8px;
    font-size: 10px;
    font-weight: 700;
    color: #f3f4f6;
}
.mini-ws-active {
    background-color: #ffffff;
    border-radius: 999px;
    min-width: 20px;
    min-height: 6px;
}
.mini-ws {
    background-color: rgba(255, 255, 255, 0.30);
    border-radius: 999px;
    min-width: 6px;
    min-height: 6px;
}
.mini-window {
    background-color: rgba(12, 14, 20, 0.62);
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 12px;
    padding: 10px 14px;
}
.mini-dock {
    background-color: rgba(14, 16, 22, 0.62);
    border: 1px solid rgba(255, 255, 255, 0.20);
    border-radius: 14px;
    padding: 5px 12px;
    margin-bottom: 8px;
}
.mini-dock-dot {
    background-color: rgba(255, 255, 255, 0.84);
    border-radius: 5px;
    min-width: 14px;
    min-height: 14px;
}

/* Sculpted 3D glass keycaps */
.key-card {
    background-color: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 14px;
    padding: 12px 14px;
    transition: all 220ms cubic-bezier(0.16, 1, 0.3, 1);
}
.key-card:hover {
    background-color: rgba(255, 255, 255, 0.10);
    border-color: rgba(255, 255, 255, 0.26);
}
.key-card.checked {
    background-color: rgba(255, 255, 255, 0.14);
    border-color: rgba(255, 255, 255, 0.85);
    box-shadow: 0 4px 18px rgba(255, 255, 255, 0.10);
}
.keycap {
    background-image: linear-gradient(180deg, rgba(255, 255, 255, 0.15) 0%, rgba(255, 255, 255, 0.05) 100%);
    border: 1px solid rgba(255, 255, 255, 0.26);
    border-bottom: 3px solid rgba(255, 255, 255, 0.34);
    border-radius: 8px;
    padding: 3px 10px;
    font-family: "JetBrainsMono Nerd Font", "JetBrains Mono", monospace;
    font-size: 12px;
    font-weight: 700;
    color: #ffffff;
}
.key-desc {
    font-size: 12.5px;
    color: rgba(243, 244, 246, 0.88);
}

.action-card {
    background-color: rgba(255, 255, 255, 0.055);
    border: 1px solid rgba(255, 255, 255, 0.11);
    border-radius: 16px;
    padding: 15px 16px;
    transition: all 220ms cubic-bezier(0.16, 1, 0.3, 1);
}
.action-card:hover {
    background-color: rgba(255, 255, 255, 0.12);
    border-color: rgba(255, 255, 255, 0.32);
}

.footerbar {
    background-color: rgba(255, 255, 255, 0.03);
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    padding: 12px 22px;
}

progressbar trough {
    background-color: rgba(255, 255, 255, 0.10);
    border-radius: 999px;
    min-height: 5px;
}
progressbar progress {
    background-color: #ffffff;
    border-radius: 999px;
    min-height: 5px;
}

.primary-btn {
    background-color: #ffffff;
    color: #090b10;
    border-radius: 999px;
    padding: 9px 24px;
    font-size: 13px;
    font-weight: 800;
    border: none;
    box-shadow: 0 4px 20px rgba(255, 255, 255, 0.18);
    transition: all 200ms cubic-bezier(0.16, 1, 0.3, 1);
}
.primary-btn:hover {
    background-color: #e5e7eb;
    box-shadow: 0 6px 26px rgba(255, 255, 255, 0.28);
}

.secondary-btn {
    background-color: rgba(255, 255, 255, 0.07);
    color: #f3f4f6;
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 999px;
    padding: 9px 18px;
    font-size: 13px;
    font-weight: 600;
    transition: all 200ms cubic-bezier(0.16, 1, 0.3, 1);
}
.secondary-btn:hover {
    background-color: rgba(255, 255, 255, 0.15);
    border-color: rgba(255, 255, 255, 0.30);
}

.toast-pill {
    background-color: rgba(255, 255, 255, 0.94);
    color: #090b10;
    border-radius: 999px;
    padding: 6px 16px;
    font-size: 12px;
    font-weight: 800;
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.40);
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

        self.set_default_size(1020, 680)
        self.set_size_request(860, 600)
        self.set_title(self.t("app_title"))

        provider = Gtk.CssProvider()
        provider.load_from_string(CSS)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        key_ctrl = Gtk.EventControllerKey()
        key_ctrl.connect("key-pressed", self.on_key_pressed)
        self.add_controller(key_ctrl)

        self.root_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.root_box.add_css_class("welcome-shell")
        self.set_content(self.root_box)

        self.build_ui()

    def t(self, key: str) -> str:
        return I18N[self.lang][key]

    def build_ui(self) -> None:
        child = self.root_box.get_first_child()
        while child is not None:
            nxt = child.get_next_sibling()
            self.root_box.remove(child)
            child = nxt

        # ── Translucent floating top bar ──
        header = Gtk.WindowHandle()
        topbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        topbar.add_css_class("topbar")
        header.set_child(topbar)

        logo_path = find_logo()
        if logo_path:
            pic = Gtk.Picture.new_for_filename(str(logo_path))
            pic.set_size_request(24, 24)
            pic.set_can_shrink(True)
            topbar.append(pic)

        brand = Gtk.Label(label="ChorOS")
        brand.add_css_class("brand-title")
        topbar.append(brand)

        de_badge = Gtk.Label(label=DE_LABELS.get(self.de, self.de))
        de_badge.add_css_class("de-badge")
        topbar.append(de_badge)

        sp_l = Gtk.Box()
        sp_l.set_hexpand(True)
        topbar.append(sp_l)

        capsule = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=2)
        capsule.add_css_class("stepper-capsule")
        self.step_btns: list[Gtk.Button] = []
        for idx, label in enumerate(self.t("steps")):
            btn = Gtk.Button(label=label)
            btn.add_css_class("step-pill")
            btn.connect("clicked", lambda _, i=idx: self.go_step(i))
            capsule.append(btn)
            self.step_btns.append(btn)
        topbar.append(capsule)

        sp_r = Gtk.Box()
        sp_r.set_hexpand(True)
        topbar.append(sp_r)

        lang_btn = Gtk.Button(label="RU / EN")
        lang_btn.add_css_class("icon-pill-btn")
        lang_btn.connect("clicked", self.toggle_lang)
        topbar.append(lang_btn)

        close_btn = Gtk.Button(label="✕")
        close_btn.add_css_class("icon-pill-btn")
        close_btn.connect("clicked", lambda _: self.finish_and_close())
        topbar.append(close_btn)

        self.root_box.append(header)

        # ── Animated main stack with ambient wave background ──
        main_overlay = Gtk.Overlay()
        main_overlay.set_vexpand(True)
        main_overlay.set_hexpand(True)

        self.wave_bg = HarmonicWaveCanvas()
        main_overlay.set_child(self.wave_bg)

        self.stack = Gtk.Stack()
        self.stack.set_vexpand(True)
        self.stack.set_hexpand(True)
        self.stack.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.stack.set_transition_duration(340)

        self.stack.add_named(self.make_welcome_page(), "p0")
        self.stack.add_named(self.make_wallpapers_page(), "p1")
        self.stack.add_named(self.make_theme_page(), "p2")
        self.stack.add_named(self.make_bar_page(), "p3")
        self.stack.add_named(self.make_keys_page(), "p4")
        self.stack.add_named(self.make_done_page(), "p5")
        main_overlay.add_overlay(self.stack)

        self.toast_lbl = Gtk.Label(label=self.t("applied_toast"))
        self.toast_lbl.add_css_class("toast-pill")
        self.toast_lbl.set_halign(Gtk.Align.CENTER)
        self.toast_lbl.set_valign(Gtk.Align.END)
        self.toast_lbl.set_margin_bottom(14)
        self.toast_lbl.set_visible(False)
        main_overlay.add_overlay(self.toast_lbl)
        self.root_box.append(main_overlay)

        # ── Translucent footer ──
        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        footer.add_css_class("footerbar")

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

        self.root_box.append(footer)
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
        anim = Adw.TimedAnimation.new(self.progress_bar, start_val, target_val, 340, target)
        anim.set_easing(Adw.Easing.EASE_OUT_CUBIC)
        self._prog_anim = anim
        anim.play()

    def go_step(self, idx: int, animate: bool = True) -> None:
        idx = max(0, min(5, idx))
        self.stack.set_transition_duration(340 if animate else 0)
        self.step = idx
        self.visited.add(idx)
        self.stack.set_visible_child_name(f"p{idx}")

        for i, btn in enumerate(self.step_btns):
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

    # ── Page 0: Welcome ───────────────────────────────────────────────────────
    def make_welcome_page(self) -> Gtk.Widget:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        box.set_margin_top(34)
        box.set_margin_bottom(24)
        box.set_margin_start(48)
        box.set_margin_end(48)
        box.set_valign(Gtk.Align.CENTER)

        hero = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=26)
        hero.set_valign(Gtk.Align.CENTER)

        logo_path = find_logo()
        if logo_path:
            logo_wrap = Gtk.Box()
            logo_wrap.add_css_class("hero-logo-box")
            logo_wrap.set_size_request(114, 114)
            logo_wrap.set_halign(Gtk.Align.CENTER)
            logo_wrap.set_valign(Gtk.Align.CENTER)
            pic = Gtk.Picture.new_for_filename(str(logo_path))
            pic.set_size_request(76, 76)
            pic.set_halign(Gtk.Align.CENTER)
            pic.set_valign(Gtk.Align.CENTER)
            logo_wrap.append(pic)
            hero.append(logo_wrap)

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

        # Glass info strip
        info_grid = Gtk.Grid()
        info_grid.set_column_spacing(12)
        info_grid.set_column_homogeneous(True)
        info_grid.set_margin_top(8)
        for col, (lbl, val) in enumerate([
            (self.t("de_detected"), DE_LABELS.get(self.de, self.de)),
            (self.t("browser_lbl"), self.sys_info["browser"]),
            (self.t("kernel_lbl"), self.sys_info["kernel"]),
        ]):
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
            card.add_css_class("glass-panel")
            lk = Gtk.Label(label=lbl.upper())
            lk.add_css_class("section-lbl")
            lk.set_xalign(0)
            lv = Gtk.Label(label=val)
            lv.add_css_class("wp-name")
            lv.set_xalign(0)
            lv.set_ellipsize(3)
            card.append(lk)
            card.append(lv)
            info_grid.attach(card, col, 0, 1, 1)
        box.append(info_grid)

        # Quick jump glass cards
        feat_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        feat_row.set_homogeneous(True)
        feats = (
            [("🖼", "Обои 2K", "5 фирменных"), ("🎨", "Темы", "Стекло и палитры"), ("◫", "Студия бара", DE_LABELS[self.de]), ("⌨", "Клавиши", "Интерактивный гид")]
            if self.lang == "ru"
            else [("🖼", "2K Wallpapers", "5 signature picks"), ("🎨", "Themes", "Glass & palettes"), ("◫", "Bar Studio", DE_LABELS[self.de]), ("⌨", "Shortcuts", "Interactive trainer")]
        )
        for idx, (ico, h_txt, d_txt) in enumerate(feats, start=1):
            b = Gtk.Button()
            b.add_css_class("choice-btn")
            inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
            l1 = Gtk.Label(label=f"{ico}  {h_txt}")
            l1.add_css_class("wp-name")
            l1.set_xalign(0)
            l2 = Gtk.Label(label=d_txt)
            l2.add_css_class("wp-desc")
            l2.set_xalign(0)
            inner.append(l1)
            inner.append(l2)
            b.set_child(inner)
            b.connect("clicked", lambda _, s=idx: self.go_step(s))
            feat_row.append(b)
        box.append(feat_row)
        return box

    # ── Page 1: Edge-to-Edge Rounded 2K Wallpaper Gallery ─────────────────────
    def make_wallpapers_page(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        box.set_margin_top(22)
        box.set_margin_bottom(22)
        box.set_margin_start(36)
        box.set_margin_end(36)

        h = Gtk.Label(label=self.t("wp_title"))
        h.add_css_class("page-title")
        h.set_xalign(0)
        box.append(h)

        sub = Gtk.Label(label=self.t("wp_sub"))
        sub.add_css_class("page-sub")
        sub.set_xalign(0)
        sub.set_wrap(True)
        box.append(sub)

        grid = Gtk.Grid()
        grid.set_column_spacing(14)
        grid.set_row_spacing(14)
        grid.set_column_homogeneous(True)
        self.wp_btns: dict[str, Gtk.Button] = {}
        self.wp_tags: dict[str, Gtk.Label] = {}

        for i, (fname, title, desc_ru, desc_en) in enumerate(WALLPAPERS):
            btn = Gtk.Button()
            btn.add_css_class("wp-btn")
            is_sel = fname == self.selected_wp
            if is_sel:
                btn.add_css_class("selected")

            clip = Gtk.Overlay()
            clip.add_css_class("wp-clip")
            clip.set_overflow(Gtk.Overflow.HIDDEN)
            clip.set_size_request(260, 162)

            wp_path = find_wallpaper(fname)
            if wp_path:
                pic = Gtk.Picture.new_for_filename(str(wp_path))
                pic.set_content_fit(Gtk.ContentFit.COVER)
                pic.set_can_shrink(True)
                clip.set_child(pic)

            # Top-right floating badge (2K or Active)
            tag = Gtk.Label(label=self.t("wp_active") if is_sel else "2K")
            tag.add_css_class("wp-tag")
            if is_sel:
                tag.add_css_class("active-tag")
            tag.set_halign(Gtk.Align.END)
            tag.set_valign(Gtk.Align.START)
            tag.set_margin_top(10)
            tag.set_margin_end(10)
            clip.add_overlay(tag)
            self.wp_tags[fname] = tag

            # Bottom gradient scrim with overlaid typography
            scrim = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            scrim.add_css_class("wp-scrim")
            scrim.set_valign(Gtk.Align.END)
            scrim.set_hexpand(True)
            ln = Gtk.Label(label=title)
            ln.add_css_class("wp-name")
            ln.set_xalign(0)
            ld = Gtk.Label(label=desc_ru if self.lang == "ru" else desc_en)
            ld.add_css_class("wp-desc")
            ld.set_xalign(0)
            scrim.append(ln)
            scrim.append(ld)
            clip.add_overlay(scrim)

            btn.set_child(clip)
            btn.connect("clicked", lambda _, f=fname, n=title: self.select_wallpaper(f, n))
            self.wp_btns[fname] = btn
            grid.attach(btn, i % 3, i // 3, 1, 1)

        box.append(grid)
        scroll.set_child(box)
        return scroll

    def select_wallpaper(self, fname: str, title: str) -> None:
        self.selected_wp = fname
        for f, b in self.wp_btns.items():
            b.remove_css_class("selected")
            tag = self.wp_tags[f]
            tag.remove_css_class("active-tag")
            if f == fname:
                b.add_css_class("selected")
                tag.add_css_class("active-tag")
                tag.set_label(self.t("wp_active"))
            else:
                tag.set_label("2K")
        if hasattr(self, "preview_container"):
            self.refresh_bar_preview()
        wp_path = find_wallpaper(fname)
        if wp_path:
            apply_wallpaper(self.de, wp_path)
            self.show_toast(f"{self.t('wp_applied')} {title} ✓")

    # ── Page 2: Themes & Live Frosted Alacritty Preview ───────────────────────
    def make_theme_page(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        box.set_margin_top(22)
        box.set_margin_bottom(22)
        box.set_margin_start(36)
        box.set_margin_end(36)

        h = Gtk.Label(label=self.t("theme_title"))
        h.add_css_class("page-title")
        h.set_xalign(0)
        box.append(h)

        sub = Gtk.Label(label=self.t("theme_sub"))
        sub.add_css_class("page-sub")
        sub.set_xalign(0)
        sub.set_wrap(True)
        box.append(sub)

        # Dark / Light mode
        m_lbl = Gtk.Label(label=self.t("mode_lbl").upper())
        m_lbl.add_css_class("section-lbl")
        m_lbl.set_xalign(0)
        box.append(m_lbl)

        mode_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        mode_row.set_homogeneous(True)
        self.mode_btns: dict[str, Gtk.Button] = {}
        for m_key, m_txt in (("dark", "☾  " + self.t("mode_dark")), ("light", "☀  " + self.t("mode_light"))):
            b = Gtk.Button(label=m_txt)
            b.add_css_class("choice-btn")
            if self.theme_mode == m_key:
                b.add_css_class("selected")
            b.connect("clicked", lambda _, k=m_key: self.select_theme(mode=k))
            self.mode_btns[m_key] = b
            mode_row.append(b)
        box.append(mode_row)

        # Palette cards with 3-swatch color strip
        s_lbl = Gtk.Label(label=self.t("scheme_lbl").upper())
        s_lbl.add_css_class("section-lbl")
        s_lbl.set_xalign(0)
        box.append(s_lbl)

        schemes = self.get_de_schemes()
        s_grid = Gtk.Grid()
        s_grid.set_column_spacing(10)
        s_grid.set_row_spacing(10)
        s_grid.set_column_homogeneous(True)
        self.scheme_btns: dict[str, Gtk.Button] = {}

        for i, (sk, sname, sdesc, swatches) in enumerate(schemes):
            b = Gtk.Button()
            b.add_css_class("choice-btn")
            if self.theme_scheme == sk:
                b.add_css_class("selected")
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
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

            tc = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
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

        # Alacritty opacity + live preview terminal
        o_lbl = Gtk.Label(label=self.t("term_lbl").upper())
        o_lbl.add_css_class("section-lbl")
        o_lbl.set_xalign(0)
        box.append(o_lbl)

        op_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        op_row.set_homogeneous(True)
        self.alac_btns: dict[float, Gtk.Button] = {}
        presets = [
            (0.65, "65% · " + ("Стекло" if self.lang == "ru" else "Glass")),
            (0.75, "75% · ChorOS"),
            (0.90, "90% · " + ("Лёгкая" if self.lang == "ru" else "Subtle")),
            (1.00, "100% · " + ("Плотный" if self.lang == "ru" else "Solid")),
        ]
        for val, lbl in presets:
            b = Gtk.Button(label=lbl)
            b.add_css_class("choice-btn")
            if abs(self.alacritty_opacity - val) < 0.01:
                b.add_css_class("selected")
            b.connect("clicked", lambda _, v=val: self.select_alacritty_opacity(v))
            self.alac_btns[val] = b
            op_row.append(b)
        box.append(op_row)

        self.alac_preview = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        self.alac_preview.add_css_class("mini-alacritty")
        self._apply_alac_preview_class()
        l_cmd = Gtk.Label(label=f"choros@{self.de} ~ $ fastfetch")
        l_cmd.set_xalign(0)
        l_out = Gtk.Label(label=f"OS: ChorOS ({self.sys_info['version']})  ·  Kernel: {self.sys_info['kernel']}  ·  DE: {DE_LABELS[self.de]}")
        l_out.add_css_class("wp-desc")
        l_out.set_xalign(0)
        self.alac_preview.append(l_cmd)
        self.alac_preview.append(l_out)
        box.append(self.alac_preview)

        scroll.set_child(box)
        return scroll

    def _apply_alac_preview_class(self) -> None:
        for cls in ("op-65", "op-75", "op-90", "op-100"):
            self.alac_preview.remove_css_class(cls)
        cls_map = {0.65: "op-65", 0.75: "op-75", 0.90: "op-90", 1.00: "op-100"}
        self.alac_preview.add_css_class(cls_map.get(self.alacritty_opacity, "op-75"))

    def get_de_schemes(self) -> list[tuple[str, str, str, tuple[str, str, str]]]:
        ru = self.lang == "ru"
        if self.de == "hyprland":
            return [
                ("m3-monochrome", "M3 Monochrome", "Фирменный монохром" if ru else "ChorOS signature", ("#131313", "#737373", "#ffffff")),
                ("m3-tonal-spot", "Tonal Spot", "Адаптивно к обоям" if ru else "Adaptive wallpaper", ("#101824", "#38bdf8", "#e0f2fe")),
                ("vibrant", "Vibrant", "Яркие акценты" if ru else "Bold colorful", ("#1a1026", "#a855f7", "#f3e8ff")),
                ("soft", "Soft", "Мягкая пастель" if ru else "Gentle pastel", ("#101f1e", "#2dd4bf", "#ccfbf1")),
                ("muted", "Muted", "Спокойные тона" if ru else "Calm muted", ("#161922", "#64748b", "#cbd5e1")),
            ]
        if self.de == "kde":
            return [
                ("m3-monochrome", "ChorOS Mono", "Тёмно-серый и белый" if ru else "Dark gray & white", ("#121316", "#52525b", "#f5f5f5")),
                ("m3-tonal-spot", "Breeze Classic", "Классический синий" if ru else "Classic Plasma blue", ("#1b1e20", "#3daee9", "#eff0f1")),
            ]
        if self.de == "gnome":
            return [
                ("m3-monochrome", "Slate Mono", "Монохром ChorOS" if ru else "ChorOS slate", ("#141518", "#6b7280", "#f3f4f6")),
                ("m3-tonal-spot", "Ocean Blue", "Синий акцент" if ru else "Blue accent", ("#131924", "#3584e4", "#dbeafe")),
                ("vibrant", "Violet", "Фиолетовый" if ru else "Purple accent", ("#1c1324", "#9141ac", "#f3e8ff")),
                ("soft", "Teal", "Бирюзовый" if ru else "Teal accent", ("#111f21", "#2190a4", "#cffafe")),
            ]
        return [
            ("m3-monochrome", "Adwaita Mono", "Чистый тёмный/светлый" if ru else "Clean monochrome", ("#141518", "#52525b", "#f3f4f6")),
        ]

    def select_theme(self, mode: str | None = None, scheme: str | None = None) -> None:
        if mode:
            self.theme_mode = mode
            for k, b in self.mode_btns.items():
                b.remove_css_class("selected")
                if k == mode:
                    b.add_css_class("selected")
        if scheme:
            self.theme_scheme = scheme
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

    # ── Page 3: Real-Wallpaper Interactive Bar Studio ─────────────────────────
    def make_bar_page(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        box.set_margin_top(20)
        box.set_margin_bottom(20)
        box.set_margin_start(36)
        box.set_margin_end(36)

        h = Gtk.Label(label=f"{self.t('bar_title')} · {DE_LABELS[self.de]}")
        h.add_css_class("page-title")
        h.set_xalign(0)
        box.append(h)

        sub = Gtk.Label(label=self.t(f"bar_sub_{self.de}"))
        sub.add_css_class("page-sub")
        sub.set_xalign(0)
        sub.set_wrap(True)
        box.append(sub)

        # Rounded 2K-wallpaper miniature desktop screen
        self.preview_container = Gtk.Overlay()
        self.preview_container.add_css_class("studio-screen")
        self.preview_container.set_overflow(Gtk.Overflow.HIDDEN)
        box.append(self.preview_container)
        self.refresh_bar_preview()

        controls = Gtk.Grid()
        controls.set_column_spacing(14)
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

        adv_btn = Gtk.Button(label="⚙  " + self.t("open_adv"))
        adv_btn.add_css_class("secondary-btn")
        adv_btn.set_halign(Gtk.Align.START)
        adv_btn.connect("clicked", lambda _: open_de_settings(self.de))
        box.append(adv_btn)

        scroll.set_child(box)
        return scroll

    def _add_choice_row(self, parent: Gtk.Box, title: str, options: list, state_key: str) -> None:
        lbl = Gtk.Label(label=title.upper())
        lbl.add_css_class("section-lbl")
        lbl.set_xalign(0)
        parent.append(lbl)

        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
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
        # Remove previous overlays
        if hasattr(self, "_studio_fg") and self._studio_fg is not None:
            self.preview_container.remove_overlay(self._studio_fg)
            self._studio_fg = None

        wp_path = find_wallpaper(self.selected_wp)
        if wp_path:
            bg = Gtk.Picture.new_for_filename(str(wp_path))
            bg.set_content_fit(Gtk.ContentFit.COVER)
            bg.set_size_request(-1, 182)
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

        if self.de == "hyprland":
            for txt in ("⌕", "◎", "14:09", "CPU 3%", "RAM 2.1G", "TEMP 37°"):
                c = Gtk.Label(label=txt)
                c.add_css_class("mini-chip")
                bar.append(c)
        elif self.de == "kde":
            for txt in ("◎ ChorOS", "Dolphin", "Alacritty", self.sys_info["browser"]):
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

        sp1 = Gtk.Box()
        sp1.set_hexpand(True)
        bar.append(sp1)

        if self.de == "hyprland":
            ws_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
            ws_box.set_valign(Gtk.Align.CENTER)
            for i in range(5):
                d = Gtk.Box()
                d.add_css_class("mini-ws-active" if i == 0 else "mini-ws")
                ws_box.append(d)
            bar.append(ws_box)
        elif self.de == "gnome":
            clk = "Sat 26 Dec  14:09" if self.bar_state["clock_extra"] else "14:09"
            c = Gtk.Label(label=clk)
            c.add_css_class("mini-chip")
            bar.append(c)

        sp2 = Gtk.Box()
        sp2.set_hexpand(True)
        bar.append(sp2)

        right_txt = "Wi-Fi · Vol · ⏻" if self.de != "gnome" else ("Wi-Fi · 92% · ⏻" if self.bar_state["clock_extra"] else "Wi-Fi · ⏻")
        rt = Gtk.Label(label=right_txt)
        rt.add_css_class("mini-chip")
        bar.append(rt)

        # Floating frosted mini window on desktop
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        body.set_vexpand(True)
        body.set_valign(Gtk.Align.CENTER)
        body.set_halign(Gtk.Align.CENTER)

        win_mock = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        win_mock.add_css_class("mini-window")
        win_mock.set_size_request(310, 68)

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
        w_body = Gtk.Label(label=f"ChorOS · {DE_LABELS[self.de]} · {self.sys_info['kernel']}")
        w_body.add_css_class("wp-desc")
        w_body.set_xalign(0)
        win_mock.append(w_body)
        body.append(win_mock)

        dock_w = None
        if self.de == "hyprland" and self.bar_state["dock"]:
            dock_w = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=9)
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

    # ── Page 4: Interactive Keycap Trainer ────────────────────────────────────
    def get_de_shortcuts(self) -> list[tuple[str, list[str], str]]:
        ru = self.lang == "ru"
        common = [
            ("term", ["Win", "`"], "Терминал Alacritty (также Win + Enter)" if ru else "Alacritty terminal (also Win + Enter)"),
            ("browser", ["Win", "W"], f"Открыть {self.sys_info['browser']}" if ru else f"Launch {self.sys_info['browser']}"),
            ("files", ["Win", "E"], "Файловый менеджер Dolphin" if ru else "Dolphin File Manager"),
            ("close", ["Win", "Q"], "Закрыть окно (или Alt + F4)" if ru else "Close window (or Alt + F4)"),
            ("layout", ["Alt", "Shift"], "Переключить раскладку" if ru else "Switch keyboard layout"),
            ("guide", ["Win", "F1"], "Открыть этот гид снова" if ru else "Reopen this guide anytime"),
        ]
        if self.de == "hyprland":
            extra = [
                ("launcher", ["Win"], "Меню приложений Noctalia (или Win + D)" if ru else "Noctalia app launcher (or Win + D)"),
                ("ws", ["Win", "1..0"], "10 рабочих столов" if ru else "10 persistent workspaces"),
                ("float", ["Win", "V"], "Плавающее / плиточное окно" if ru else "Toggle floating window"),
                ("full", ["Win", "F"], "На весь экран" if ru else "Toggle fullscreen"),
                ("shot", ["Print"], "Скриншот области в буфер" if ru else "Region screenshot to clipboard"),
                ("drag", ["Win", "ЛКМ" if ru else "LMB"], "Перетаскивать окно мышью" if ru else "Drag window with mouse"),
            ]
            return extra[:2] + common[:4] + extra[2:] + common[4:]
        if self.de == "kde":
            return [("launcher", ["Win"], "Меню «Пуск» ChorOS (Kickoff)" if ru else "ChorOS Start menu (Kickoff)")] + common + [
                ("shot", ["Print"], "Скриншот через Spectacle" if ru else "Screenshot with Spectacle"),
            ]
        if self.de == "gnome":
            return [("launcher", ["Win"], "Обзор GNOME (Activities)" if ru else "GNOME Activities Overview")] + common + [
                ("shot", ["Print"], "Скриншот / запись экрана" if ru else "Screenshot & Screencast"),
            ]
        return [("launcher", ["Alt", "F1"], "Меню приложений Xfce" if ru else "Xfce Application Menu")] + common + [
            ("shot", ["Print"], "Скриншот через Spectacle" if ru else "Screenshot with Spectacle"),
        ]

    def make_keys_page(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        box.set_margin_top(22)
        box.set_margin_bottom(22)
        box.set_margin_start(36)
        box.set_margin_end(36)

        hdr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        h = Gtk.Label(label=self.t("keys_title"))
        h.add_css_class("page-title")
        h.set_xalign(0)
        h.set_hexpand(True)
        hdr.append(h)

        self.shortcuts = self.get_de_shortcuts()
        self.lbl_key_prog = Gtk.Label(label=f"{self.t('keys_progress')}: {len(self.checked_keys)} / {len(self.shortcuts)}")
        self.lbl_key_prog.add_css_class("de-badge")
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
            caps_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=5)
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
            self.lbl_key_prog.set_label(f"{self.t('keys_progress')}: {len(self.checked_keys)} / {len(self.shortcuts)}")

    def on_key_pressed(self, _ctrl, keyval, _keycode, state) -> bool:
        if keyval == Gdk.KEY_Right and (state & Gdk.ModifierType.ALT_MASK):
            self.go_step(self.step + 1)
            return True
        if keyval == Gdk.KEY_Left and (state & Gdk.ModifierType.ALT_MASK):
            self.go_step(self.step - 1)
            return True
        if self.step == 4:
            keyname = (Gdk.keyval_name(keyval) or "").lower()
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

    # ── Page 5: Ready & Quick Launch Hub ──────────────────────────────────────
    def make_done_page(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        box.set_margin_top(26)
        box.set_margin_bottom(24)
        box.set_margin_start(36)
        box.set_margin_end(36)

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
            actions.append((
                "🔓", self.t("act_unlocker"), self.t("act_unlocker_d"),
                lambda p=str(unlocker): run_bg(["bash", p]),
            ))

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
