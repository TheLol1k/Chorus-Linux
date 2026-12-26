#!/usr/bin/env python3
"""
ChorOS (Chorus Linux) — First Start Guide & Desktop Customizer (v4.0)
Fullscreen translucent editorial onboarding & live desktop customizer inspired by Saltator:
- Fullscreen edge-to-edge live wallpaper backdrop with subtle floating motes & dark glass scrim
- Real-time dominant accent color extraction from any selected wallpaper
- 5 crisp horizontal top progress segments
- Adaptive Bar & Dock Studio + Desktop Widgets & Compositor Customizer for Hyprland, KDE, GNOME & Xfce
- Minimal monospace Keys-to-Know editorial overlay with live keyboard highlight
"""
import argparse
import colorsys
import math
import os
import random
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
    ("choros-dark.jpg", "ChorOS Dark", "#e6eaf2"),
    ("choros-waves.jpg", "Neon Waves", "#86e8e0"),
    ("choros-mountains.jpg", "Mountains", "#a9c5f2"),
    ("choros-synthwave.jpg", "Synthwave", "#e3a6f5"),
    ("choros-light.jpg", "Light Minimal", "#ebe8e0"),
]

STATE_DIR = Path.home() / ".local" / "state" / "choros"
DONE_FLAG = STATE_DIR / "welcome-done"


def find_logo() -> Path | None:
    for p in LOGO_CANDIDATES:
        if p.exists():
            return p
    return None


def find_wallpaper(name_or_path: str) -> Path | None:
    cand = Path(name_or_path)
    if cand.is_absolute() and cand.exists():
        return cand
    for d in WALLPAPER_DIRS:
        p = d / name_or_path
        if p.exists():
            return p
    return None


def extract_accent_hex(path: Path | None, fallback: str = "#e6eaf2") -> str:
    """Extract a clean, luminous pastel accent color from a wallpaper image."""
    if not path or not path.exists():
        return fallback
    try:
        from PIL import Image
        img = Image.open(path).convert("RGB").resize((48, 27))
        pixels = list(img.getdata())
        best_score = -1.0
        best_hsv = None
        for r, g, b in pixels:
            h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            score = s * (0.4 + 0.6 * v)
            if v > 0.14 and score > best_score:
                best_score = score
                best_hsv = (h, s, v)
        if not best_hsv or best_hsv[1] < 0.09:
            return fallback
        h, s, _ = best_hsv
        # Soft pastel editorial tone like Saltator (high lightness, refined saturation)
        r, g, b = colorsys.hsv_to_rgb(h, min(0.42, max(0.24, s * 0.58)), 0.94)
        return f"#{int(r * 255):02x}{int(g * 255):02x}{int(b * 255):02x}"
    except Exception:
        return fallback


def hex_to_rgb01(hx: str) -> tuple[float, float, float]:
    hx = hx.lstrip("#")
    if len(hx) != 6:
        return (0.90, 0.92, 0.95)
    return (int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0)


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
    browser = "Astra Browser"
    bf = Path("/etc/choros/browser")
    if bf.exists():
        b = bf.read_text(errors="ignore").strip()
        browser = {"astra-browser": "Astra Browser", "astra-lite": "Astra Lite", "floria": "Floria Browser", "firefox": "Firefox"}.get(b, b or browser)
    version = "2.5.0"
    vf = Path("/etc/choros/version")
    if vf.exists():
        version = vf.read_text(errors="ignore").strip().lstrip("v") or version
    return {"browser": browser, "version": version}


def run_bg(cmd: list[str]) -> None:
    try:
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    except Exception:
        pass


def run_sync(cmd: list[str]) -> bool:
    try:
        return subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=8).returncode == 0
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
    if de == "xfce" and cmd_exists("xfconf-query"):
        try:
            props = subprocess.check_output(["xfconf-query", "-c", "xfce4-desktop", "-l"], text=True).splitlines()
            mons = {"monitor0", "monitorVirtual-1"}
            for ln in props:
                m = re.match(r"^/backdrop/screen0/(monitor[^/]+)/", ln)
                if m:
                    mons.add(m.group(1))
                if ln.endswith("last-image"):
                    run_sync(["xfconf-query", "-c", "xfce4-desktop", "-p", ln, "-s", p])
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


def apply_color_mode(de: str, dark_mode: str, color_mode: str) -> bool:
    """color_mode: 'mono' | 'two' | 'full'."""
    if de == "hyprland" and cmd_exists("noctalia"):
        scheme = {"mono": "m3-monochrome", "two": "m3-tonal-spot", "full": "vibrant"}.get(color_mode, "m3-monochrome")
        run_sync(["noctalia", "msg", "theme-mode-set", dark_mode])
        run_sync(["noctalia", "msg", "color-scheme-set", "wallpaper", scheme])
        run_bg(["noctalia", "msg", "greeter-sync"])
        return True
    if de == "kde":
        if dark_mode == "light":
            run_sync(["plasma-apply-lookandfeel", "-a", "org.kde.breeze.desktop"])
            run_sync(["plasma-apply-colorscheme", "BreezeLight"])
        else:
            run_sync(["plasma-apply-lookandfeel", "-a", "org.kde.breezedark.desktop"])
            run_sync(["plasma-apply-colorscheme", "ChorOSMono" if color_mode == "mono" else "BreezeDark"])
        return True
    if de == "gnome" and cmd_exists("gsettings"):
        run_sync(["gsettings", "set", "org.gnome.desktop.interface", "color-scheme", "prefer-light" if dark_mode == "light" else "prefer-dark"])
        run_sync(["gsettings", "set", "org.gnome.desktop.interface", "gtk-theme", "Adwaita" if dark_mode == "light" else "Adwaita-dark"])
        acc = {"mono": "slate", "two": "blue", "full": "purple"}.get(color_mode, "slate")
        run_sync(["gsettings", "set", "org.gnome.desktop.interface", "accent-color", acc])
        return True
    if de == "xfce" and cmd_exists("xfconf-query"):
        return run_sync(["xfconf-query", "-c", "xsettings", "-p", "/Net/ThemeName", "-n", "-t", "string", "-s", "Adwaita" if dark_mode == "light" else "Adwaita-dark"])
    return False


def apply_bar_and_dock(de: str, st: dict) -> bool:
    if de == "hyprland" and cmd_exists("noctalia"):
        run_sync(["noctalia", "msg", "config-set", "bar.default.position", st["bar_pos"]])
        style = st["bar_style"]
        if style == "strip":
            vals = [("margin_edge", "0"), ("margin_ends", "0"), ("radius", "0"), ("background_opacity", "0.92")]
        elif style == "islands":
            vals = [("margin_edge", "8"), ("margin_ends", "12"), ("radius", "12"), ("background_opacity", "0.86")]
        elif style == "pills":
            vals = [("margin_edge", "10"), ("margin_ends", "18"), ("radius", "18"), ("background_opacity", "0.78")]
        else:  # chips
            vals = [("margin_edge", "6"), ("margin_ends", "10"), ("radius", "8"), ("background_opacity", "0.55")]
        for k, v in vals:
            run_sync(["noctalia", "msg", "config-set", f"bar.default.{k}", v])

        dock_mode = st["dock_mode"]
        run_sync(["noctalia", "msg", "config-set", "dock.position", st["dock_pos"]])
        if dock_mode == "none":
            run_sync(["noctalia", "msg", "config-set", "dock.enabled", "false"])
            run_sync(["noctalia", "msg", "dock-hide"])
        elif dock_mode == "empty":
            run_sync(["noctalia", "msg", "config-set", "dock.enabled", "true"])
            run_sync(["noctalia", "msg", "config-set", "dock.smart_auto_hide", "true"])
            run_sync(["noctalia", "msg", "dock-show"])
        else:  # always
            run_sync(["noctalia", "msg", "config-set", "dock.enabled", "true"])
            run_sync(["noctalia", "msg", "config-set", "dock.smart_auto_hide", "false"])
            run_sync(["noctalia", "msg", "dock-show"])
        return True

    if de == "kde" and cmd_exists("gdbus"):
        loc = st["bar_pos"] if st["bar_pos"] in ("top", "bottom", "left", "right") else "bottom"
        flt = "false" if st["bar_style"] == "strip" else "true"
        js = f'var ps=panels();for(var i=0;i<ps.length;i++){{ps[i].location="{loc}";ps[i].floating={flt};ps[i].height={int(st["panel_size"])};}}'
        return run_sync(["gdbus", "call", "--session", "--dest", "org.kde.plasmashell", "--object-path", "/PlasmaShell", "--method", "org.kde.PlasmaShell.evaluateScript", js])

    if de == "gnome" and cmd_exists("gsettings"):
        layouts = {"right": "appmenu:minimize,maximize,close", "minimal": "appmenu:close", "left": "close,minimize,maximize:appmenu"}
        run_sync(["gsettings", "set", "org.gnome.desktop.wm.preferences", "button-layout", layouts.get(st["win_btns"], layouts["right"])])
        bval = "true" if st["clock_extra"] else "false"
        run_sync(["gsettings", "set", "org.gnome.desktop.interface", "clock-show-date", bval])
        run_sync(["gsettings", "set", "org.gnome.desktop.interface", "show-battery-percentage", bval])
        return True

    if de == "xfce" and cmd_exists("xfconf-query"):
        p_pos = "p=6;x=0;y=0" if st["bar_pos"] == "top" else "p=8;x=0;y=0"
        run_sync(["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-1/position", "-n", "-t", "string", "-s", p_pos])
        run_sync(["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-1/size", "-n", "-t", "uint", "-s", str(int(st["panel_size"]))])
        alpha = 100 if st["bar_style"] == "strip" else 82
        run_sync(["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-1/leave-opacity", "-n", "-t", "uint", "-s", str(alpha)])
        return True
    return False


def apply_desktop_customizer(de: str, st: dict) -> None:
    """Apply compositor rounding, gaps, blur, Alacritty glass & desktop widgets live."""
    # 1. Alacritty opacity (universal across all 4 DEs)
    op = st["alac_op"]
    acfg = Path.home() / ".config" / "alacritty" / "alacritty.toml"
    acfg.parent.mkdir(parents=True, exist_ok=True)
    if acfg.exists():
        txt = acfg.read_text(errors="ignore")
        if re.search(r"^\s*opacity\s*=", txt, re.M):
            txt = re.sub(r"^(\s*opacity\s*=\s*)[0-9.]+", rf"\g<1>{op:.2f}", txt, count=1, flags=re.M)
        else:
            txt = f"[window]\nopacity = {op:.2f}\n\n" + txt
        acfg.write_text(txt)
    else:
        acfg.write_text(f"[window]\nopacity = {op:.2f}\nblur = true\n")

    # 2. Hyprland live keywords + persist in hyprland.lua
    if de == "hyprland":
        rnd = int(st["rounding"])
        gap = int(st["gaps"])
        blur_lvl = st["blur"]
        blur_on = blur_lvl != "off"
        blur_sz, blur_pass = {"off": (0, 1), "soft": (5, 2), "glass": (8, 3), "max": (12, 4)}.get(blur_lvl, (8, 3))
        if cmd_exists("hyprctl"):
            run_sync(["hyprctl", "keyword", "decoration:rounding", str(rnd)])
            run_sync(["hyprctl", "keyword", "general:gaps_in", str(max(0, gap // 2))])
            run_sync(["hyprctl", "keyword", "general:gaps_out", str(gap)])
            run_sync(["hyprctl", "keyword", "decoration:blur:enabled", "true" if blur_on else "false"])
            if blur_on:
                run_sync(["hyprctl", "keyword", "decoration:blur:size", str(blur_sz)])
                run_sync(["hyprctl", "keyword", "decoration:blur:passes", str(blur_pass)])
        hlua = Path.home() / ".config" / "hypr" / "hyprland.lua"
        if hlua.exists():
            try:
                txt = hlua.read_text(errors="ignore")
                txt = re.sub(r"^([ \t]+rounding\s*=\s*)\d+", rf"\g<1>{rnd}", txt, count=1, flags=re.M)
                txt = re.sub(r"^([ \t]+gaps_in\s*=\s*)\d+", rf"\g<1>{max(0, gap // 2)}", txt, count=1, flags=re.M)
                txt = re.sub(r"^([ \t]+gaps_out\s*=\s*)\d+", rf"\g<1>{gap}", txt, count=1, flags=re.M)

                def _patch_blur(m):
                    blk = m.group(0)
                    blk = re.sub(r"(enabled\s*=\s*)(true|false)", rf"\g<1>{'true' if blur_on else 'false'}", blk, count=1)
                    blk = re.sub(r"(\bsize\s*=\s*)\d+", rf"\g<1>{blur_sz}", blk, count=1)
                    blk = re.sub(r"(\bpasses\s*=\s*)\d+", rf"\g<1>{blur_pass}", blk, count=1)
                    return blk

                txt = re.sub(r"blur\s*=\s*\{[^}]*\}", _patch_blur, txt, count=1, flags=re.S)
                hlua.write_text(txt)
            except Exception:
                pass
        if cmd_exists("noctalia"):
            any_w = st["w_clock"] or st["w_cal"] or st["w_wave"] or st["w_stats"]
            run_sync(["noctalia", "msg", "config-set", "desktop_widgets.enabled", "true" if any_w else "false"])
            run_sync(["noctalia", "msg", "desktop-widgets-show" if any_w else "desktop-widgets-hide"])


def open_de_settings(de: str, target: str = "main") -> None:
    if de == "hyprland" and cmd_exists("noctalia"):
        if target == "widgets":
            run_bg(["noctalia", "msg", "desktop-widgets-edit"])
        elif target == "monitors":
            run_bg(["noctalia", "msg", "settings-open", "display"])
        else:
            run_bg(["noctalia", "msg", "settings-open"])
    elif de == "kde" and cmd_exists("systemsettings"):
        run_bg(["systemsettings"])
    elif de == "gnome" and cmd_exists("gnome-control-center"):
        run_bg(["gnome-control-center"])
    elif de == "xfce" and cmd_exists("xfce4-settings-manager"):
        run_bg(["xfce4-settings-manager"])
    elif cmd_exists("alacritty"):
        run_bg(["alacritty"])


# ── Custom 60fps Floating Motes Overlay (Subtle Saltator Atmosphere) ──────────

class FloatingMotesCanvas(Gtk.DrawingArea):
    def __init__(self):
        super().__init__()
        self._rgb = [0.90, 0.92, 0.95]
        self._target_rgb = [0.90, 0.92, 0.95]
        rng = random.Random(42)
        self._motes = [
            [rng.random(), rng.random(), rng.uniform(1.0, 2.3), rng.uniform(0.00018, 0.00045), rng.uniform(0, math.tau)]
            for _ in range(28)
        ]
        self._t = 0.0
        self.set_hexpand(True)
        self.set_vexpand(True)
        self.set_can_target(False)
        self.set_draw_func(self._on_draw)
        self.add_tick_callback(self._on_tick)

    def set_accent(self, hx: str) -> None:
        self._target_rgb = list(hex_to_rgb01(hx))

    def _on_tick(self, _w, _c):
        self._t += 0.016
        for i in range(3):
            self._rgb[i] += (self._target_rgb[i] - self._rgb[i]) * 0.08
        for m in self._motes:
            m[1] -= m[3]
            if m[1] < -0.04:
                m[1] = 1.04
        self.queue_draw()
        return True

    def _on_draw(self, _a, cr, w, h):
        if w <= 0 or h <= 0:
            return
        r, g, b = self._rgb
        for mx, my, rad, _spd, ph in self._motes:
            x = (mx + math.sin(self._t * 0.6 + ph) * 0.012) * w
            y = my * h
            alpha = 0.16 + 0.16 * (0.5 + 0.5 * math.sin(self._t * 1.4 + ph))
            cr.set_source_rgba(r, g, b, alpha)
            cr.arc(x, y, rad, 0, math.tau)
            cr.fill()


# ── Custom 16:9 Live Preview Canvas (Bar & Dock + Desktop Widgets) ───────────

class DesktopMockupCanvas(Gtk.DrawingArea):
    """Crisp live Cairo mockup drawn directly over the chosen 2K wallpaper."""

    def __init__(self, mode: str, get_state_fn):
        super().__init__()
        self._mode = mode  # "bar" or "widgets"
        self._get_state = get_state_fn
        self._phase = 0.0
        self.set_hexpand(True)
        self.set_vexpand(True)
        self.set_draw_func(self._on_draw)
        self.add_tick_callback(self._on_tick)

    def _on_tick(self, _w, _c):
        if self._mode == "widgets":
            self._phase += 0.04
            self.queue_draw()
        return True

    def _rrect(self, cr, x, y, w, h, r):
        r = max(0.0, min(r, w / 2.0, h / 2.0))
        cr.new_sub_path()
        cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
        cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
        cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
        cr.close_path()

    def _on_draw(self, _a, cr, w, h):
        import cairo
        if w <= 10 or h <= 10:
            return
        st = self._get_state()
        ar, ag, ab = hex_to_rgb01(st["accent"])

        if self._mode == "bar":
            self._draw_bar_scene(cr, w, h, st, ar, ag, ab)
        else:
            self._draw_widgets_scene(cr, w, h, st, ar, ag, ab)

    def _draw_bar_scene(self, cr, w, h, st, ar, ag, ab):
        pos = st["bar_pos"]
        style = st["bar_style"]
        dock_pos = st["dock_pos"]
        dock_mode = st["dock_mode"]
        de = st["de"]

        bar_t = 16
        pad_l, pad_r, pad_t, pad_b = 14, 14, 14, 14

        # Draw bar
        if pos == "top":
            pad_t = 28
            bx, by, bw, bh = 0, 0, w, bar_t
        elif pos == "bottom":
            pad_b = 28
            bx, by, bw, bh = 0, h - bar_t, w, bar_t
        elif pos == "left":
            pad_l = 28
            bx, by, bw, bh = 0, 0, bar_t, h
        else:
            pad_r = 28
            bx, by, bw, bh = w - bar_t, 0, bar_t, h

        if style == "strip":
            cr.set_source_rgba(ar, ag, ab, 0.90)
            cr.rectangle(bx, by, bw, bh)
            cr.fill()
        elif style == "islands":
            cr.set_source_rgba(ar, ag, ab, 0.88)
            if pos in ("top", "bottom"):
                iy = by + 4 if pos == "top" else by - 4
                self._rrect(cr, 10, iy, w * 0.24, bar_t - 2, 4); cr.fill()
                self._rrect(cr, w * 0.40, iy, w * 0.20, bar_t - 2, 4); cr.fill()
                self._rrect(cr, w * 0.74, iy, w * 0.24 - 10, bar_t - 2, 4); cr.fill()
            else:
                ix = bx + 4 if pos == "left" else bx - 4
                self._rrect(cr, ix, 10, bar_t - 2, h * 0.26, 4); cr.fill()
                self._rrect(cr, ix, h * 0.40, bar_t - 2, h * 0.20, 4); cr.fill()
                self._rrect(cr, ix, h * 0.72, bar_t - 2, h * 0.24 - 10, 4); cr.fill()
        elif style == "pills":
            cr.set_source_rgba(ar, ag, ab, 0.88)
            if pos in ("top", "bottom"):
                iy = by + 5 if pos == "top" else by - 5
                self._rrect(cr, 18, iy, w - 36, bar_t - 2, 7); cr.fill()
            else:
                ix = bx + 5 if pos == "left" else bx - 5
                self._rrect(cr, ix, 18, bar_t - 2, h - 36, 7); cr.fill()
        else:  # chips
            cr.set_source_rgba(ar, ag, ab, 0.76)
            if pos in ("top", "bottom"):
                iy = by + 4 if pos == "top" else by - 4
                for frac, cw in ((0.03, 32), (0.14, 42), (0.44, 52), (0.80, 36), (0.91, 22)):
                    self._rrect(cr, w * frac, iy, cw, bar_t - 3, 3); cr.fill()
            else:
                ix = bx + 4 if pos == "left" else bx - 4
                for frac in (0.06, 0.22, 0.46, 0.74, 0.88):
                    self._rrect(cr, ix, h * frac, bar_t - 3, 22, 3); cr.fill()

        # Draw Dock (for Hyprland)
        if de == "hyprland" and dock_mode != "none":
            if dock_pos == "bottom":
                pad_b = max(pad_b, 32)
            elif dock_pos == "top":
                pad_t = max(pad_t, 32)
            elif dock_pos == "left":
                pad_l = max(pad_l, 32)
            else:
                pad_r = max(pad_r, 32)

        # Draw 2 dark tiled windows (just like Saltator screenshot!)
        gap = max(6, int(st["gaps"] * 0.6))
        rnd = min(14, int(st["rounding"] * 0.7))
        avail_w = w - pad_l - pad_r
        avail_h = h - pad_t - pad_b
        if dock_mode != "empty" or True:
            win_w = (avail_w - gap) / 2.0
            for idx in range(2):
                wx = pad_l + idx * (win_w + gap)
                wy = pad_t
                cr.set_source_rgba(0.05, 0.06, 0.08, 0.82)
                self._rrect(cr, wx, wy, win_w, avail_h, rnd)
                cr.fill()
                cr.set_line_width(1.2)
                cr.set_source_rgba(ar, ag, ab, 0.55 if idx == 0 else 0.20)
                self._rrect(cr, wx, wy, win_w, avail_h, rnd)
                cr.stroke()
                # Subtle mock terminal lines inside each window
                cr.set_source_rgba(1, 1, 1, 0.22)
                for li, lw in enumerate((0.52, 0.74, 0.38)):
                    cr.rectangle(wx + 12, wy + 14 + li * 9, (win_w - 24) * lw, 2.5)
                    cr.fill()

        # Draw dock squares on top
        if de == "hyprland" and dock_mode != "none":
            alpha = 0.92 if dock_mode == "always" else 0.62
            cr.set_source_rgba(ar, ag, ab, alpha)
            sz, sp = 16, 6
            count = 5
            total = count * sz + (count - 1) * sp
            if dock_pos in ("bottom", "top"):
                sx = (w - total) / 2.0
                sy = (h - sz - 6) if dock_pos == "bottom" else 6
                if dock_pos == pos:
                    sy = (h - sz - bar_t - 6) if dock_pos == "bottom" else (bar_t + 6)
                for i in range(count):
                    self._rrect(cr, sx + i * (sz + sp), sy, sz, sz, 3)
                    cr.fill()
            else:
                sy = (h - total) / 2.0
                sx = 6 if dock_pos == "left" else (w - sz - 6)
                if dock_pos == pos:
                    sx = (bar_t + 6) if dock_pos == "left" else (w - sz - bar_t - 6)
                for i in range(count):
                    self._rrect(cr, sx, sy + i * (sz + sp), sz, sz, 3)
                    cr.fill()

    def _draw_widgets_scene(self, cr, w, h, st, ar, ag, ab):
        import cairo
        now = datetime.now()
        # Subtle scrim so widgets pop cleanly
        cr.set_source_rgba(0.03, 0.04, 0.06, 0.28)
        cr.rectangle(0, 0, w, h)
        cr.fill()

        # 1. Giant tall stylized editorial desktop clock (inspired by Photo 6!)
        if st["w_clock"]:
            cr.save()
            cr.set_source_rgba(ar, ag, ab, 0.94)
            cr.select_font_face("JetBrainsMono Nerd Font", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(64)
            txt = now.strftime("%H:%M")
            ext = cr.text_extents(txt)
            cr.translate(w * 0.50, h * 0.50)
            cr.scale(0.68, 1.42)
            cr.move_to(-ext.width / 2.0, ext.height / 2.0)
            cr.show_text(txt)
            cr.restore()

            # Top-left small crisp clock & date
            cr.set_source_rgba(1, 1, 1, 0.92)
            cr.select_font_face("JetBrainsMono Nerd Font", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(18)
            cr.move_to(18, 30)
            cr.show_text(now.strftime("%H:%M"))
            cr.set_font_size(8.5)
            cr.set_source_rgba(ar, ag, ab, 0.80)
            cr.move_to(18, 43)
            cr.show_text(now.strftime("%A, %d %B").upper())

        # 2. Mini calendar grid (left side)
        if st["w_cal"]:
            cr.set_font_size(8)
            for row in range(4):
                for col in range(7):
                    dx = 18 + col * 14
                    dy = 62 + row * 12
                    is_today = (row == 2 and col == 5)
                    if is_today:
                        cr.set_source_rgba(ar, ag, ab, 0.92)
                        cr.rectangle(dx - 2, dy - 7, 11, 10)
                        cr.fill()
                        cr.set_source_rgba(0.05, 0.06, 0.08, 1.0)
                    else:
                        cr.set_source_rgba(1, 1, 1, 0.62)
                    cr.move_to(dx, dy)
                    cr.show_text(f"{row * 7 + col + 1:02d}")

        # 3. Bottom translucent audio/cava wave visualizer (just like Photo 6!)
        if st["w_wave"]:
            cr.set_source_rgba(ar, ag, ab, 0.28)
            cr.move_to(0, h)
            steps = 64
            for i in range(steps + 1):
                x = (i / steps) * w
                amp = 16 + 10 * math.sin(i * 0.22 + self._phase) + 6 * math.cos(i * 0.47 - self._phase * 1.3)
                y = h - 10 - max(4, amp)
                cr.line_to(x, y)
            cr.line_to(w, h)
            cr.close_path()
            cr.fill()

        # 4. System stats bars (bottom-left) + glass window preview (right)
        if st["w_stats"]:
            labels = [("CPU", 0.34), ("RAM", 0.56), ("GPU", 0.22)]
            cr.set_font_size(8)
            for idx, (lbl, frac) in enumerate(labels):
                sy = h - 52 + idx * 13
                cr.set_source_rgba(1, 1, 1, 0.72)
                cr.move_to(18, sy)
                cr.show_text(lbl)
                cr.set_source_rgba(1, 1, 1, 0.16)
                cr.rectangle(46, sy - 6, 78, 5)
                cr.fill()
                cr.set_source_rgba(ar, ag, ab, 0.92)
                cr.rectangle(46, sy - 6, 78 * frac, 5)
                cr.fill()

        # Small floating translucent terminal showing live rounding + alacritty opacity
        rnd = min(14, int(st["rounding"] * 0.7))
        tw, th = 128, 72
        tx, ty = w - tw - 16, h - th - 16
        cr.set_source_rgba(0.05, 0.06, 0.09, st["alac_op"])
        self._rrect(cr, tx, ty, tw, th, rnd)
        cr.fill()
        cr.set_line_width(1.2)
        cr.set_source_rgba(ar, ag, ab, 0.75)
        self._rrect(cr, tx, ty, tw, th, rnd)
        cr.stroke()
        cr.set_source_rgba(ar, ag, ab, 0.90)
        cr.set_font_size(8.5)
        cr.move_to(tx + 10, ty + 20)
        cr.show_text("$ fastfetch")
        cr.set_source_rgba(1, 1, 1, 0.65)
        cr.move_to(tx + 10, ty + 35)
        cr.show_text(f"rounding: {st['rounding']}px")
        cr.move_to(tx + 10, ty + 49)
        cr.show_text(f"gaps: {st['gaps']}px · {st['blur']}")
        cr.move_to(tx + 10, ty + 62)
        cr.show_text(f"term: {int(st['alac_op'] * 100)}%")


# ── Translations ──────────────────────────────────────────────────────────────

I18N = {
    "ru": {
        "app_title": "ChorOS — Первый запуск",
        "welcome_sub": "пара быстрых выборов — и твой рабочий стол готов.",
        "skip": "пропустить",
        "lets_go": "поехали",
        "back": "назад",
        "next": "далее",
        "done": "готово",
        "wp_title": "Выбери обои",
        "wp_sub": "цвета всей системы и приложений подстроятся под них.",
        "wp_custom": "+ свой файл...",
        "mode_dark": "тёмная",
        "mode_light": "светлая",
        "col_mono": "монохром",
        "col_two": "два цвета",
        "col_full": "как есть",
        "bar_title": "Панель и док",
        "the_bar": "Панель",
        "the_dock": "Док для любимых приложений",
        "pos_bottom": "снизу",
        "pos_top": "сверху",
        "pos_left": "слева",
        "pos_right": "справа",
        "st_strip": "полоса",
        "st_islands": "островки",
        "st_pills": "пилюли",
        "st_chips": "чипы",
        "dock_empty": "на пустом экране",
        "dock_always": "всегда",
        "dock_none": "без дока",
        "arrange_mon": "настроить мониторы и параметры...",
        "panel_height": "Высота панели",
        "win_btns": "Кнопки окон",
        "wb_right": "справа",
        "wb_min": "только ✕",
        "wb_left": "слева (macOS)",
        "clock_info": "Дата и заряд в баре",
        "desk_title": "Рабочий стол и стиль",
        "desk_sub": "настрой виджеты, скругления окон, отступы, блюр и стекло терминала.",
        "widgets_lbl": "Виджеты на рабочем столе",
        "w_clock": "часы",
        "w_cal": "календарь",
        "w_wave": "волна",
        "w_stats": "монитор ПК",
        "edit_widgets": "редактор виджетов рабочего стола...",
        "rounding_lbl": "Скругления окон",
        "gaps_lbl": "Отступы (gaps)",
        "blur_lbl": "Размытие стекла (blur)",
        "blur_off": "выкл",
        "blur_soft": "мягкий",
        "blur_glass": "стекло",
        "blur_max": "макс",
        "alac_lbl": "Прозрачность Alacritty",
        "keys_title": "Клавиши, которые стоит знать",
        "keys_sub": "Mod — это клавиша Windows. Всё здесь можно поменять в настройках.",
        "open_settings": "открыть настройки",
        "open_update": "обновить систему",
        "open_zapret": "запустить zapret",
        "show_next": "показывать при следующем входе",
    },
    "en": {
        "app_title": "ChorOS — First Start",
        "welcome_sub": "a few quick choices and your desktop is ready.",
        "skip": "skip",
        "lets_go": "let's go",
        "back": "back",
        "next": "next",
        "done": "done",
        "wp_title": "Pick a wallpaper",
        "wp_sub": "the colors of everything, apps too, come from it.",
        "wp_custom": "+ custom file...",
        "mode_dark": "dark",
        "mode_light": "light",
        "col_mono": "monochrome",
        "col_two": "two colors",
        "col_full": "as it is",
        "bar_title": "Bar and dock",
        "the_bar": "The bar",
        "the_dock": "The dock, for your favorite apps",
        "pos_bottom": "bottom",
        "pos_top": "top",
        "pos_left": "left",
        "pos_right": "right",
        "st_strip": "strip",
        "st_islands": "islands",
        "st_pills": "pills",
        "st_chips": "chips",
        "dock_empty": "on an empty screen",
        "dock_always": "always",
        "dock_none": "no dock",
        "arrange_mon": "arrange monitors & settings...",
        "panel_height": "Panel height",
        "win_btns": "Window buttons",
        "wb_right": "right",
        "wb_min": "close only",
        "wb_left": "left (macOS)",
        "clock_info": "Date & battery in bar",
        "desk_title": "Desktop & style",
        "desk_sub": "tune desktop widgets, window rounding, gaps, glass blur, and terminal opacity.",
        "widgets_lbl": "Desktop widgets",
        "w_clock": "clock",
        "w_cal": "calendar",
        "w_wave": "visualizer",
        "w_stats": "sys stats",
        "edit_widgets": "open desktop widget editor...",
        "rounding_lbl": "Window rounding",
        "gaps_lbl": "Window gaps",
        "blur_lbl": "Glass blur",
        "blur_off": "off",
        "blur_soft": "soft",
        "blur_glass": "glass",
        "blur_max": "max",
        "alac_lbl": "Alacritty opacity",
        "keys_title": "Keys to know",
        "keys_sub": "Mod is the key with the Windows logo. everything here can be changed in the settings.",
        "open_settings": "open the settings",
        "open_update": "update choros",
        "open_zapret": "launch zapret",
        "show_next": "show on next login",
    },
}


def build_dynamic_css(accent: str) -> str:
    r, g, b = hex_to_rgb01(accent)
    ri, gi, bi = int(r * 255), int(g * 255), int(b * 255)
    return f"""
window, window.background, window.csd {{
    background-color: #090b0f;
    color: #eef1f5;
    font-family: "JetBrainsMono Nerd Font", "JetBrains Mono", "Inter", monospace;
}}

scrolledwindow, viewport, stack, overlay {{
    background-color: transparent;
    background-image: none;
}}

.scrim-layer {{
    background-color: rgba(8, 10, 14, 0.56);
    background-image: radial-gradient(ellipse at 50% 42%, rgba(8, 10, 14, 0.24) 0%, rgba(5, 7, 10, 0.78) 100%);
}}

/* Top 5-segment ultra-thin progress line (exact Saltator style) */
.seg-btn {{
    background-color: rgba(255, 255, 255, 0.16);
    border: none;
    border-radius: 0px;
    min-height: 3px;
    padding: 0px;
    transition: background-color 260ms ease;
}}
.seg-btn:hover {{
    background-color: rgba({ri}, {gi}, {bi}, 0.55);
}}
.seg-btn.active {{
    background-color: {accent};
}}

/* Typography */
.wordmark {{
    font-size: 62px;
    font-weight: 700;
    letter-spacing: 3px;
    color: {accent};
    transition: color 260ms ease;
}}
.page-h {{
    font-size: 32px;
    font-weight: 700;
    letter-spacing: 0.4px;
    color: {accent};
    transition: color 260ms ease;
}}
.sub-t {{
    font-size: 13.5px;
    color: rgba(240, 243, 248, 0.78);
}}
.lbl-sec {{
    font-size: 12.5px;
    font-weight: 600;
    color: rgba(240, 243, 248, 0.72);
}}

/* Crisp Saltator rectangular flat-glass buttons */
.s-btn {{
    background-color: rgba(14, 16, 20, 0.62);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 2px;
    padding: 10px 18px;
    font-size: 13px;
    font-weight: 600;
    color: rgba(240, 243, 248, 0.86);
    transition: all 180ms cubic-bezier(0.16, 1, 0.3, 1);
}}
.s-btn:hover {{
    background-color: rgba(28, 32, 40, 0.76);
    border-color: rgba({ri}, {gi}, {bi}, 0.65);
    color: #ffffff;
}}
.s-btn.selected {{
    background-color: {accent};
    border: 1px solid {accent};
    color: #0b0d11;
    font-weight: 800;
}}

.s-btn-sm {{
    background-color: rgba(14, 16, 20, 0.62);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 2px;
    padding: 7px 14px;
    font-size: 12.5px;
    font-weight: 600;
    color: rgba(240, 243, 248, 0.84);
    transition: all 180ms ease;
}}
.s-btn-sm:hover {{
    background-color: rgba(30, 34, 42, 0.78);
    border-color: rgba({ri}, {gi}, {bi}, 0.70);
    color: #ffffff;
}}
.s-btn-sm.selected {{
    background-color: {accent};
    border: 1px solid {accent};
    color: #0b0d11;
    font-weight: 800;
}}

.s-ghost {{
    background-color: rgba(14, 16, 20, 0.48);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 2px;
    padding: 9px 18px;
    font-size: 12.5px;
    font-weight: 600;
    color: rgba(240, 243, 248, 0.68);
    transition: all 180ms ease;
}}
.s-ghost:hover {{
    background-color: rgba(28, 32, 40, 0.72);
    color: #ffffff;
    border-color: rgba(255, 255, 255, 0.24);
}}

.s-primary {{
    background-color: {accent};
    border: 1px solid {accent};
    border-radius: 2px;
    padding: 9px 24px;
    font-size: 13px;
    font-weight: 800;
    color: #0b0d11;
    transition: all 180ms ease;
}}
.s-primary:hover {{
    opacity: 0.90;
}}

/* Wallpaper Grid Tiles */
.wp-tile {{
    background-color: rgba(12, 14, 18, 0.56);
    border: 2px solid rgba(255, 255, 255, 0.14);
    border-radius: 3px;
    padding: 0px;
    transition: all 200ms cubic-bezier(0.16, 1, 0.3, 1);
}}
.wp-tile:hover {{
    border-color: rgba({ri}, {gi}, {bi}, 0.72);
}}
.wp-tile.selected {{
    border: 2.5px solid {accent};
    box-shadow: 0 0 22px rgba({ri}, {gi}, {bi}, 0.35);
}}
.wp-tile-label {{
    background-image: linear-gradient(180deg, rgba(0,0,0,0) 35%, rgba(0,0,0,0.82) 100%);
    padding: 6px 9px;
    font-size: 11px;
    font-weight: 700;
    color: #ffffff;
}}

/* Framed Live Desktop Preview (Bar Studio & Widgets Customizer) */
.preview-frame {{
    border: 1.5px solid rgba({ri}, {gi}, {bi}, 0.72);
    border-radius: 2px;
    box-shadow: 0 14px 40px rgba(0, 0, 0, 0.55);
}}

/* Editorial Saltator Keys-to-Know rows */
.k-row {{
    background-color: transparent;
    border: none;
    border-radius: 2px;
    padding: 6px 10px;
    transition: background-color 160ms ease;
}}
.k-row:hover {{
    background-color: rgba(255, 255, 255, 0.06);
}}
.k-cap {{
    background-color: rgba(14, 16, 20, 0.68);
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-bottom: 2px solid rgba(255, 255, 255, 0.42);
    border-radius: 2px;
    padding: 4px 11px;
    font-size: 13px;
    font-weight: 700;
    color: #f4f6fa;
}}
.k-row.hit .k-cap {{
    background-color: {accent};
    border-color: {accent};
    color: #0b0d11;
}}
.k-desc {{
    font-size: 13.5px;
    color: rgba(240, 243, 248, 0.84);
}}
.k-row.hit .k-desc {{
    color: {accent};
}}
"""


class ChorosSaltatorWindow(Adw.ApplicationWindow):
    def __init__(self, app: Adw.Application, de: str, lang: str, start_step: int = 0, windowed: bool = False):
        super().__init__(application=app)
        self.de = de
        self.lang = lang
        self.sys_info = get_sys_info()
        self.step = max(0, min(4, start_step))
        self.selected_wp = "choros-dark.jpg"
        self.dark_mode = "dark"
        self.color_mode = "mono"
        self.accent = "#e6eaf2"
        self.hit_keys: set[str] = set()
        self.state = {
            "de": de,
            "accent": self.accent,
            "bar_pos": "top" if de in ("hyprland", "gnome") else "bottom",
            "bar_style": "strip",
            "dock_pos": "bottom",
            "dock_mode": "empty",
            "panel_size": 42 if de == "kde" else 34,
            "win_btns": "right",
            "clock_extra": True,
            "w_clock": True,
            "w_cal": True,
            "w_wave": True,
            "w_stats": True,
            "rounding": 12,
            "gaps": 12,
            "blur": "glass",
            "alac_op": 0.75,
        }

        self.set_title(self.t("app_title"))
        self.set_default_size(1280, 760)
        if not windowed:
            self.fullscreen()

        self._css_prov = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), self._css_prov, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        self._apply_accent_css()

        key_ctrl = Gtk.EventControllerKey()
        key_ctrl.connect("key-pressed", self.on_key_pressed)
        self.add_controller(key_ctrl)

        # Full-bleed live wallpaper background + subtle floating motes + dark glass scrim
        self.root_overlay = Gtk.Overlay()
        self.bg_pic = Gtk.Picture()
        self.bg_pic.set_content_fit(Gtk.ContentFit.COVER)
        self.bg_pic.set_can_shrink(True)
        self.root_overlay.set_child(self.bg_pic)

        self.motes = FloatingMotesCanvas()
        self.root_overlay.add_overlay(self.motes)

        self.scrim = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.scrim.add_css_class("scrim-layer")
        self.root_overlay.add_overlay(self.scrim)

        self.set_content(self.root_overlay)
        self._refresh_bg_picture()
        self.build_ui()

    def t(self, k: str) -> str:
        return I18N[self.lang][k]

    def _apply_accent_css(self) -> None:
        self.state["accent"] = self.accent
        self._css_prov.load_from_string(build_dynamic_css(self.accent))
        if hasattr(self, "motes"):
            self.motes.set_accent(self.accent)
        for attr in ("bar_canvas", "widgets_canvas"):
            w = getattr(self, attr, None)
            if w is not None:
                w.queue_draw()

    def _refresh_bg_picture(self) -> None:
        p = find_wallpaper(self.selected_wp)
        if p:
            self.bg_pic.set_filename(str(p))
            for attr in ("bar_bg_pic", "widgets_bg_pic"):
                w = getattr(self, attr, None)
                if w is not None:
                    w.set_filename(str(p))

    def _recompute_accent(self) -> None:
        if self.color_mode == "mono":
            self.accent = "#e8ecf4"
        else:
            meta_fb = next((fb for fn, _, fb in WALLPAPERS if fn == self.selected_wp), "#a9c5f2")
            self.accent = extract_accent_hex(find_wallpaper(self.selected_wp), fallback=meta_fb)
        self._apply_accent_css()

    def build_ui(self) -> None:
        ch = self.scrim.get_first_child()
        while ch is not None:
            nxt = ch.get_next_sibling()
            self.scrim.remove(ch)
            ch = nxt

        # ── Top 5-segment horizontal progress line ──
        top_wrap = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        top_wrap.set_halign(Gtk.Align.CENTER)
        top_wrap.set_margin_top(28)
        top_wrap.set_margin_bottom(12)
        self.seg_btns: list[Gtk.Button] = []
        for idx in range(5):
            sb = Gtk.Button()
            sb.add_css_class("seg-btn")
            sb.set_size_request(76, 3)
            sb.connect("clicked", lambda _, i=idx: self.go_step(i))
            top_wrap.append(sb)
            self.seg_btns.append(sb)
        self.scrim.append(top_wrap)

        # ── Center animated Stack ──
        self.stack = Gtk.Stack()
        self.stack.set_vexpand(True)
        self.stack.set_hexpand(True)
        self.stack.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.stack.set_transition_duration(320)

        self.stack.add_named(self.make_welcome_page(), "p0")
        self.stack.add_named(self.make_wallpaper_page(), "p1")
        self.stack.add_named(self.make_bar_page(), "p2")
        self.stack.add_named(self.make_desktop_page(), "p3")
        self.stack.add_named(self.make_keys_page(), "p4")
        self.scrim.append(self.stack)

        # ── Minimal floating bottom navigation (exact Saltator corners!) ──
        bot = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        bot.set_margin_start(44)
        bot.set_margin_end(44)
        bot.set_margin_bottom(30)
        bot.set_margin_top(10)

        self.bot_left_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        bot.append(self.bot_left_box)

        sp = Gtk.Box()
        sp.set_hexpand(True)
        bot.append(sp)

        self.btn_back = Gtk.Button(label=self.t("back"))
        self.btn_back.add_css_class("s-ghost")
        self.btn_back.connect("clicked", lambda _: self.go_step(self.step - 1))
        bot.append(self.btn_back)

        self.btn_next = Gtk.Button(label=self.t("lets_go"))
        self.btn_next.add_css_class("s-primary")
        self.btn_next.connect("clicked", self.on_next)
        bot.append(self.btn_next)

        self.scrim.append(bot)
        self.go_step(self.step, animate=False)

    def _rebuild_bot_left(self) -> None:
        ch = self.bot_left_box.get_first_child()
        while ch is not None:
            nxt = ch.get_next_sibling()
            self.bot_left_box.remove(ch)
            ch = nxt

        if self.step < 4:
            b = Gtk.Button(label=self.t("skip"))
            b.add_css_class("s-ghost")
            b.connect("clicked", lambda _: self.finish_and_close())
            self.bot_left_box.append(b)
        else:
            b_set = Gtk.Button(label=self.t("open_settings"))
            b_set.add_css_class("s-ghost")
            b_set.connect("clicked", lambda _: open_de_settings(self.de))
            self.bot_left_box.append(b_set)

            b_upd = Gtk.Button(label=self.t("open_update"))
            b_upd.add_css_class("s-ghost")
            b_upd.connect("clicked", lambda _: run_bg(["alacritty", "-e", "/usr/local/bin/choros-update", "--pause"]))
            self.bot_left_box.append(b_upd)

            if Path("/opt/zapret-discord-youtube-linux/service.sh").exists():
                b_zap = Gtk.Button(label=self.t("open_zapret"))
                b_zap.add_css_class("s-ghost")
                b_zap.connect("clicked", lambda _: run_bg(["alacritty", "--working-directory", "/opt/zapret-discord-youtube-linux", "-e", "bash", "-c", './service.sh; echo ""; read -r -p "Enter..."']))
                self.bot_left_box.append(b_zap)

    def go_step(self, idx: int, animate: bool = True) -> None:
        idx = max(0, min(4, idx))
        self.stack.set_transition_duration(320 if animate else 0)
        self.step = idx
        self.stack.set_visible_child_name(f"p{idx}")

        for i, sb in enumerate(self.seg_btns):
            sb.remove_css_class("active")
            if i <= idx:
                sb.add_css_class("active")

        self.btn_back.set_visible(idx > 0)
        if idx == 0:
            self.btn_next.set_label(self.t("lets_go"))
        elif idx == 4:
            self.btn_next.set_label(self.t("done"))
        else:
            self.btn_next.set_label(self.t("next"))
        self._rebuild_bot_left()

    def on_next(self, _btn) -> None:
        if self.step < 4:
            self.go_step(self.step + 1)
        else:
            self.finish_and_close()

    def finish_and_close(self) -> None:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        chk = getattr(self, "chk_show_next", None)
        if chk and chk.get_active():
            if DONE_FLAG.exists():
                DONE_FLAG.unlink()
        else:
            DONE_FLAG.write_text("done\n")
        self.close()

    def set_lang(self, lang: str) -> None:
        if lang == self.lang:
            return
        self.lang = lang
        self.set_title(self.t("app_title"))
        self.build_ui()

    # ── Step 0: Exact Saltator Centered Welcome ───────────────────────────────
    def make_welcome_page(self) -> Gtk.Widget:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        box.set_valign(Gtk.Align.CENTER)
        box.set_halign(Gtk.Align.CENTER)

        logo_path = find_logo()
        if logo_path:
            img = Gtk.Image.new_from_file(str(logo_path))
            img.set_pixel_size(64)
            img.set_halign(Gtk.Align.CENTER)
            box.append(img)

        wm = Gtk.Label(label="choros")
        wm.add_css_class("wordmark")
        box.append(wm)

        sub = Gtk.Label(label=self.t("welcome_sub"))
        sub.add_css_class("sub-t")
        box.append(sub)

        lang_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        lang_row.set_halign(Gtk.Align.CENTER)
        lang_row.set_margin_top(12)
        for code, lbl in (("ru", "Русский"), ("en", "English")):
            b = Gtk.Button(label=lbl)
            b.add_css_class("s-btn")
            b.set_size_request(196, 46)
            if self.lang == code:
                b.add_css_class("selected")
            b.connect("clicked", lambda _, c=code: self.set_lang(c))
            lang_row.append(b)
        box.append(lang_row)

        return box

    # ── Step 1: Pick a Wallpaper (Live Background + Live Color Extraction!) ───
    def make_wallpaper_page(self) -> Gtk.Widget:
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        outer.set_valign(Gtk.Align.CENTER)
        outer.set_halign(Gtk.Align.CENTER)
        outer.set_size_request(940, -1)

        h = Gtk.Label(label=self.t("wp_title"))
        h.add_css_class("page-h")
        h.set_xalign(0)
        outer.append(h)

        sub = Gtk.Label(label=self.t("wp_sub"))
        sub.add_css_class("sub-t")
        sub.set_xalign(0)
        outer.append(sub)

        grid = Gtk.Grid()
        grid.set_column_spacing(14)
        grid.set_row_spacing(14)
        grid.set_column_homogeneous(True)
        self.wp_tiles: dict[str, Gtk.Button] = {}

        for i, (fname, title, _fb) in enumerate(WALLPAPERS):
            btn = Gtk.Button()
            btn.add_css_class("wp-tile")
            if fname == self.selected_wp:
                btn.add_css_class("selected")

            ov = Gtk.Overlay()
            ov.set_overflow(Gtk.Overflow.HIDDEN)
            ov.set_size_request(280, 152)
            p = find_wallpaper(fname)
            if p:
                pic = Gtk.Picture.new_for_filename(str(p))
                pic.set_content_fit(Gtk.ContentFit.COVER)
                pic.set_can_shrink(True)
                ov.set_child(pic)
            lbl = Gtk.Label(label=title)
            lbl.add_css_class("wp-tile-label")
            lbl.set_xalign(0)
            lbl.set_valign(Gtk.Align.END)
            lbl.set_hexpand(True)
            ov.add_overlay(lbl)
            btn.set_child(ov)
            btn.connect("clicked", lambda _, f=fname: self.pick_wallpaper(f))
            self.wp_tiles[fname] = btn
            grid.attach(btn, i % 3, i // 3, 1, 1)

        # 6th tile: Pick custom wallpaper file
        b_cust = Gtk.Button(label=self.t("wp_custom"))
        b_cust.add_css_class("wp-tile")
        b_cust.set_size_request(280, 152)
        b_cust.connect("clicked", self.open_custom_wallpaper_dialog)
        grid.attach(b_cust, 2, 1, 1, 1)
        outer.append(grid)

        # Controls row directly below grid (just like Saltator!)
        ctrl = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=24)
        ctrl.set_margin_top(6)

        mode_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.dm_btns: dict[str, Gtk.Button] = {}
        for mk, ml in (("dark", self.t("mode_dark")), ("light", self.t("mode_light"))):
            b = Gtk.Button(label=ml)
            b.add_css_class("s-btn-sm")
            if self.dark_mode == mk:
                b.add_css_class("selected")
            b.connect("clicked", lambda _, k=mk: self.pick_color_settings(dark=k))
            self.dm_btns[mk] = b
            mode_box.append(b)
        ctrl.append(mode_box)

        col_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.cm_btns: dict[str, Gtk.Button] = {}
        for ck, cl in (("mono", self.t("col_mono")), ("two", self.t("col_two")), ("full", self.t("col_full"))):
            b = Gtk.Button(label=cl)
            b.add_css_class("s-btn-sm")
            if self.color_mode == ck:
                b.add_css_class("selected")
            b.connect("clicked", lambda _, k=ck: self.pick_color_settings(cm=k))
            self.cm_btns[ck] = b
            col_box.append(b)
        ctrl.append(col_box)
        outer.append(ctrl)

        return outer

    def pick_wallpaper(self, fname_or_path: str) -> None:
        self.selected_wp = fname_or_path
        for f, b in self.wp_tiles.items():
            b.remove_css_class("selected")
            if f == fname_or_path:
                b.add_css_class("selected")
        self._refresh_bg_picture()
        # Automatically switch from monochrome if user picks a colorful wallpaper? Respect user's color_mode, or extract live!
        if self.color_mode == "mono" and fname_or_path != "choros-dark.jpg":
            self.pick_color_settings(cm="two")
        else:
            self._recompute_accent()
        p = find_wallpaper(fname_or_path)
        if p:
            apply_wallpaper(self.de, p)

    def pick_color_settings(self, dark: str | None = None, cm: str | None = None) -> None:
        if dark:
            self.dark_mode = dark
            for k, b in self.dm_btns.items():
                b.remove_css_class("selected")
                if k == dark:
                    b.add_css_class("selected")
        if cm:
            self.color_mode = cm
            for k, b in self.cm_btns.items():
                b.remove_css_class("selected")
                if k == cm:
                    b.add_css_class("selected")
        self._recompute_accent()
        apply_color_mode(self.de, self.dark_mode, self.color_mode)

    def open_custom_wallpaper_dialog(self, _btn) -> None:
        dlg = Gtk.FileDialog()
        f = Gtk.FileFilter()
        f.set_name("Images (JPG, PNG, WebP)")
        for pat in ("*.jpg", "*.jpeg", "*.png", "*.webp"):
            f.add_pattern(pat)
        store = Gio.ListStore.new(Gtk.FileFilter)
        store.append(f)
        dlg.set_filters(store)

        def on_done(d, res):
            try:
                gfile = d.open_finish(res)
                if gfile and gfile.get_path():
                    self.pick_wallpaper(gfile.get_path())
            except Exception:
                pass

        dlg.open(self, None, on_done)

    # ── Step 2: Bar and Dock Studio (Exact Photo 4 Split-Screen!) ─────────────
    def make_bar_page(self) -> Gtk.Widget:
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=22)
        outer.set_valign(Gtk.Align.CENTER)
        outer.set_halign(Gtk.Align.CENTER)
        outer.set_size_request(980, -1)

        h = Gtk.Label(label=self.t("bar_title"))
        h.add_css_class("page-h")
        h.set_xalign(0)
        outer.append(h)

        split = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=36)
        split.set_valign(Gtk.Align.CENTER)

        # Left: 16:9 Live Framed Desktop Preview
        pv_ov = Gtk.Overlay()
        pv_ov.add_css_class("preview-frame")
        pv_ov.set_overflow(Gtk.Overflow.HIDDEN)
        pv_ov.set_size_request(470, 275)

        self.bar_bg_pic = Gtk.Picture()
        self.bar_bg_pic.set_content_fit(Gtk.ContentFit.COVER)
        self.bar_bg_pic.set_can_shrink(True)
        p = find_wallpaper(self.selected_wp)
        if p:
            self.bar_bg_pic.set_filename(str(p))
        pv_ov.set_child(self.bar_bg_pic)

        self.bar_canvas = DesktopMockupCanvas("bar", lambda: self.state)
        pv_ov.add_overlay(self.bar_canvas)
        split.append(pv_ov)

        # Right: Clean Saltator-style controls
        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        right.set_valign(Gtk.Align.CENTER)
        right.set_hexpand(True)

        if self.de in ("hyprland", "kde", "xfce"):
            lbl_bar = Gtk.Label(label=self.t("the_bar"))
            lbl_bar.add_css_class("lbl-sec")
            lbl_bar.set_xalign(0)
            right.append(lbl_bar)

            pos_opts = (
                [("bottom", self.t("pos_bottom")), ("top", self.t("pos_top")), ("left", self.t("pos_left")), ("right", self.t("pos_right"))]
                if self.de in ("hyprland", "kde")
                else [("bottom", self.t("pos_bottom")), ("top", self.t("pos_top"))]
            )
            right.append(self._make_toggle_group("bar_pos", pos_opts, self._on_bar_change))

            st_opts = (
                [("strip", self.t("st_strip")), ("islands", self.t("st_islands")), ("pills", self.t("st_pills")), ("chips", self.t("st_chips"))]
                if self.de == "hyprland"
                else [("strip", self.t("st_strip")), ("pills", self.t("st_pills"))]
            )
            right.append(self._make_toggle_group("bar_style", st_opts, self._on_bar_change))

        if self.de == "hyprland":
            lbl_dock = Gtk.Label(label=self.t("the_dock"))
            lbl_dock.add_css_class("lbl-sec")
            lbl_dock.set_xalign(0)
            lbl_dock.set_margin_top(6)
            right.append(lbl_dock)

            right.append(self._make_toggle_group(
                "dock_pos",
                [("bottom", self.t("pos_bottom")), ("top", self.t("pos_top")), ("left", self.t("pos_left")), ("right", self.t("pos_right"))],
                self._on_bar_change,
            ))
            right.append(self._make_toggle_group(
                "dock_mode",
                [("empty", self.t("dock_empty")), ("always", self.t("dock_always")), ("none", self.t("dock_none"))],
                self._on_bar_change,
            ))

        if self.de in ("kde", "xfce"):
            lbl_sz = Gtk.Label(label=self.t("panel_height"))
            lbl_sz.add_css_class("lbl-sec")
            lbl_sz.set_xalign(0)
            lbl_sz.set_margin_top(6)
            right.append(lbl_sz)
            szs = [(36, "36px"), (42, "42px"), (50, "50px")] if self.de == "kde" else [(30, "30px"), (34, "34px"), (42, "42px")]
            right.append(self._make_toggle_group("panel_size", szs, self._on_bar_change))

        if self.de == "gnome":
            lbl_wb = Gtk.Label(label=self.t("win_btns"))
            lbl_wb.add_css_class("lbl-sec")
            lbl_wb.set_xalign(0)
            right.append(lbl_wb)
            right.append(self._make_toggle_group("win_btns", [("right", self.t("wb_right")), ("minimal", self.t("wb_min")), ("left", self.t("wb_left"))], self._on_bar_change))
            lbl_ck = Gtk.Label(label=self.t("clock_info"))
            lbl_ck.add_css_class("lbl-sec")
            lbl_ck.set_xalign(0)
            lbl_ck.set_margin_top(6)
            right.append(lbl_ck)
            right.append(self._make_toggle_group("clock_extra", [(True, "on"), (False, "off")], self._on_bar_change))

        b_mon = Gtk.Button(label=self.t("arrange_mon"))
        b_mon.add_css_class("s-ghost")
        b_mon.set_halign(Gtk.Align.START)
        b_mon.set_margin_top(6)
        b_mon.connect("clicked", lambda _: open_de_settings(self.de, "monitors"))
        right.append(b_mon)

        split.append(right)
        outer.append(split)
        return outer

    def _on_bar_change(self) -> None:
        if hasattr(self, "bar_canvas"):
            self.bar_canvas.queue_draw()
        apply_bar_and_dock(self.de, self.state)

    # ── Step 3: Desktop Widgets & Compositor Customizer (Photo 6!) ────────────
    def make_desktop_page(self) -> Gtk.Widget:
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        outer.set_valign(Gtk.Align.CENTER)
        outer.set_halign(Gtk.Align.CENTER)
        outer.set_size_request(980, -1)

        h = Gtk.Label(label=self.t("desk_title"))
        h.add_css_class("page-h")
        h.set_xalign(0)
        outer.append(h)

        sub = Gtk.Label(label=self.t("desk_sub"))
        sub.add_css_class("sub-t")
        sub.set_xalign(0)
        outer.append(sub)

        split = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=36)
        split.set_valign(Gtk.Align.CENTER)

        # Left: Live Animated Desktop Widgets + Glass Window Canvas
        pv_ov = Gtk.Overlay()
        pv_ov.add_css_class("preview-frame")
        pv_ov.set_overflow(Gtk.Overflow.HIDDEN)
        pv_ov.set_size_request(470, 275)

        self.widgets_bg_pic = Gtk.Picture()
        self.widgets_bg_pic.set_content_fit(Gtk.ContentFit.COVER)
        self.widgets_bg_pic.set_can_shrink(True)
        p = find_wallpaper(self.selected_wp)
        if p:
            self.widgets_bg_pic.set_filename(str(p))
        pv_ov.set_child(self.widgets_bg_pic)

        self.widgets_canvas = DesktopMockupCanvas("widgets", lambda: self.state)
        pv_ov.add_overlay(self.widgets_canvas)
        split.append(pv_ov)

        # Right: Widgets + Rounding + Gaps + Blur + Alacritty controls
        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=11)
        right.set_valign(Gtk.Align.CENTER)
        right.set_hexpand(True)

        # Desktop widgets toggles
        lw = Gtk.Label(label=self.t("widgets_lbl"))
        lw.add_css_class("lbl-sec")
        lw.set_xalign(0)
        right.append(lw)

        w_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        for wk, wl in (("w_clock", self.t("w_clock")), ("w_cal", self.t("w_cal")), ("w_wave", self.t("w_wave")), ("w_stats", self.t("w_stats"))):
            b = Gtk.Button(label=wl)
            b.add_css_class("s-btn-sm")
            if self.state[wk]:
                b.add_css_class("selected")

            def toggle_w(btn, key=wk):
                self.state[key] = not self.state[key]
                btn.remove_css_class("selected")
                if self.state[key]:
                    btn.add_css_class("selected")
                self._on_desktop_change()

            b.connect("clicked", toggle_w)
            w_row.append(b)
        right.append(w_row)

        if self.de == "hyprland":
            lr = Gtk.Label(label=self.t("rounding_lbl"))
            lr.add_css_class("lbl-sec"); lr.set_xalign(0)
            right.append(lr)
            right.append(self._make_toggle_group("rounding", [(0, "0px"), (8, "8px"), (12, "12px"), (18, "18px")], self._on_desktop_change))

            lg = Gtk.Label(label=self.t("gaps_lbl"))
            lg.add_css_class("lbl-sec"); lg.set_xalign(0)
            right.append(lg)
            right.append(self._make_toggle_group("gaps", [(0, "0px"), (6, "6px"), (12, "12px"), (18, "18px")], self._on_desktop_change))

            lb = Gtk.Label(label=self.t("blur_lbl"))
            lb.add_css_class("lbl-sec"); lb.set_xalign(0)
            right.append(lb)
            right.append(self._make_toggle_group("blur", [("off", self.t("blur_off")), ("soft", self.t("blur_soft")), ("glass", self.t("blur_glass")), ("max", self.t("blur_max"))], self._on_desktop_change))

        la = Gtk.Label(label=self.t("alac_lbl"))
        la.add_css_class("lbl-sec"); la.set_xalign(0)
        right.append(la)
        right.append(self._make_toggle_group("alac_op", [(0.65, "65%"), (0.75, "75%"), (0.90, "90%"), (1.00, "100%")], self._on_desktop_change))

        b_ed = Gtk.Button(label=self.t("edit_widgets"))
        b_ed.add_css_class("s-ghost")
        b_ed.set_halign(Gtk.Align.START)
        b_ed.set_margin_top(4)
        b_ed.connect("clicked", lambda _: open_de_settings(self.de, "widgets"))
        right.append(b_ed)

        split.append(right)
        outer.append(split)
        return outer

    def _on_desktop_change(self) -> None:
        if hasattr(self, "widgets_canvas"):
            self.widgets_canvas.queue_draw()
        if hasattr(self, "bar_canvas"):
            self.bar_canvas.queue_draw()
        apply_desktop_customizer(self.de, self.state)

    def _make_toggle_group(self, state_key: str, options: list, callback) -> Gtk.Box:
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        btns: list[tuple[object, Gtk.Button]] = []

        def on_pick(val):
            self.state[state_key] = val
            for v, b in btns:
                b.remove_css_class("selected")
                if v == val:
                    b.add_css_class("selected")
            callback()

        for val, lbl in options:
            b = Gtk.Button(label=lbl)
            b.add_css_class("s-btn-sm")
            if self.state.get(state_key) == val:
                b.add_css_class("selected")
            b.connect("clicked", lambda _, v=val: on_pick(v))
            btns.append((val, b))
            row.append(b)
        return row

    # ── Step 4: Editorial Keys to Know (Exact Photo 5!) ───────────────────────
    def get_shortcuts(self) -> list[tuple[str, list[str], str]]:
        ru = self.lang == "ru"
        items = [
            ("launcher", ["Mod"], "открыть приложения, поиск" if ru else "open apps, search"),
            ("term", ["Mod", "`"], "терминал Alacritty (также Mod + Enter)" if ru else "Alacritty terminal (also Mod + Enter)"),
            ("browser", ["Mod", "W"], f"открыть {self.sys_info['browser']}" if ru else f"launch {self.sys_info['browser']}"),
            ("files", ["Mod", "E"], "файловый менеджер Dolphin" if ru else "Dolphin file manager"),
            ("close", ["Mod", "Q"], "закрыть окно (или Alt + F4)" if ru else "close window (or Alt + F4)"),
            ("custom", ["Mod", "."], "кастомизатор рабочего стола ChorOS" if ru else "ChorOS desktop customizer"),
            ("layout", ["Alt", "Shift"], "переключить раскладку клавиатуры" if ru else "switch keyboard layout"),
            ("shot", ["Print"], "скриншот области экрана" if ru else "region screenshot"),
        ]
        if self.de == "hyprland":
            items.insert(5, ("ws", ["Mod", "1..0"], "10 рабочих столов" if ru else "switch across 10 workspaces"))
        return items

    def make_keys_page(self) -> Gtk.Widget:
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        outer.set_valign(Gtk.Align.CENTER)
        outer.set_halign(Gtk.Align.CENTER)
        outer.set_size_request(780, -1)

        h = Gtk.Label(label=self.t("keys_title"))
        h.add_css_class("page-h")
        h.set_xalign(0)
        outer.append(h)

        sub = Gtk.Label(label=self.t("keys_sub"))
        sub.add_css_class("sub-t")
        sub.set_xalign(0)
        outer.append(sub)

        list_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        list_box.set_margin_top(10)
        self.key_rows: dict[str, Gtk.Button] = {}

        for kid, caps, desc in self.get_shortcuts():
            btn = Gtk.Button()
            btn.add_css_class("k-row")
            if kid in self.hit_keys:
                btn.add_css_class("hit")

            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=20)
            caps_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
            caps_box.set_size_request(210, -1)
            for cap in caps:
                kl = Gtk.Label(label=cap)
                kl.add_css_class("k-cap")
                caps_box.append(kl)
            row.append(caps_box)

            dl = Gtk.Label(label=desc)
            dl.add_css_class("k-desc")
            dl.set_xalign(0)
            row.append(dl)

            btn.set_child(row)
            btn.connect("clicked", lambda _, k=kid: self.mark_key(k))
            self.key_rows[kid] = btn
            list_box.append(btn)

        outer.append(list_box)

        self.chk_show_next = Gtk.CheckButton(label=self.t("show_next"))
        self.chk_show_next.set_active(False)
        self.chk_show_next.set_margin_top(12)
        outer.append(self.chk_show_next)
        return outer

    def mark_key(self, kid: str) -> None:
        self.hit_keys.add(kid)
        if kid in self.key_rows:
            self.key_rows[kid].add_css_class("hit")

    def on_key_pressed(self, _ctrl, keyval, _keycode, _state) -> bool:
        if keyval == Gdk.KEY_Escape:
            self.finish_and_close()
            return True
        if self.step == 4:
            kn = (Gdk.keyval_name(keyval) or "").lower()
            mapping = {
                "super_l": "launcher", "super_r": "launcher",
                "grave": "term", "return": "term",
                "w": "browser", "e": "files", "q": "close",
                "period": "custom", "print": "shot",
            }
            if kn in mapping:
                self.mark_key(mapping[kn])
            elif kn in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0"):
                self.mark_key("ws")
        return False


class ChorosWelcomeApp(Adw.Application):
    def __init__(self, de: str, lang: str, start_step: int, windowed: bool):
        super().__init__(application_id="org.choros.Welcome", flags=Gio.ApplicationFlags.FLAGS_NONE)
        self.de = de
        self.lang = lang
        self.start_step = start_step
        self.windowed = windowed

    def do_activate(self):
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        win = self.props.active_window
        if not win:
            win = ChorosSaltatorWindow(self, self.de, self.lang, self.start_step, self.windowed)
        win.present()


def main():
    parser = argparse.ArgumentParser(description="ChorOS First Start Guide & Desktop Customizer")
    parser.add_argument("--autostart", action="store_true", help="Exit silently if already completed or on Live ISO")
    parser.add_argument("--customizer", action="store_true", help="Open directly on Wallpaper/Bar/Desktop customizer")
    parser.add_argument("--windowed", action="store_true", help="Run windowed instead of fullscreen")
    parser.add_argument("--de", choices=["hyprland", "kde", "gnome", "xfce"], default=None)
    parser.add_argument("--lang", choices=["ru", "en"], default=None)
    args, unknown = parser.parse_known_args()

    if args.autostart:
        if os.environ.get("USER") == "liveuser" or DONE_FLAG.exists():
            return 0

    de = detect_de(args.de)
    lang = args.lang or detect_lang()
    start_step = 1 if args.customizer else 0
    app = ChorosWelcomeApp(de=de, lang=lang, start_step=start_step, windowed=args.windowed)
    return app.run([sys.argv[0]] + unknown)


if __name__ == "__main__":
    sys.exit(main())
