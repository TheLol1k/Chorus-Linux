#!/usr/bin/env python3
"""
ChorOS (Chorus Linux) — First Start Guide & Desktop Customizer (v5.0)
Saltator-grade fullscreen editorial onboarding & interactive desktop customizer:
- 60fps elastic spring-falling wordmark ("c h o r o s")
- Typewriter page headings with solid accent block cursor (█) + staggered row cascade
- Smooth 380ms Cairo wallpaper crossfade + live dominant pastel accent extraction
- 6-step flow: Welcome · Wallpapers · Bar & Dock · Interactive Desktop Widgets · Your Apps · Keys to Know
- Interactive drag-to-move & corner-handle scale/skew desktop clock + vinyl disc + audio wave customizer
- Safe --preview / --dry-run mode that NEVER modifies any file or setting on the host PC
"""
import argparse
import colorsys
import json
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
    ("choros-waves.jpg", "Neon Waves", "#8bddef"),
    ("choros-mountains.jpg", "Mountains", "#8bd5ef"),
    ("choros-synthwave.jpg", "Synthwave", "#ef9f8c"),
    ("choros-light.jpg", "Light Minimal", "#b8d4f0"),
]

STATE_DIR = Path.home() / ".local" / "state" / "choros"
DONE_FLAG = STATE_DIR / "welcome-done"
WIDGETS_CFG = Path.home() / ".config" / "choros" / "widgets.json"


def load_scaled_texture(path: Path | None, width: int, height: int) -> Gdk.Texture | None:
    if not path or not path.exists():
        return None
    try:
        from gi.repository import GdkPixbuf
        pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), width, height, True)
        return Gdk.Texture.new_for_pixbuf(pb)
    except Exception:
        try:
            return Gdk.Texture.new_from_filename(str(path))
        except Exception:
            return None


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
    if not path or not path.exists():
        return fallback
    try:
        from PIL import Image
        img = Image.open(path).convert("RGB").resize((48, 27))
        best_score = -1.0
        best_hsv = None
        for r, g, b in img.getdata():
            h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            score = s * (0.4 + 0.6 * v)
            if v > 0.14 and score > best_score:
                best_score = score
                best_hsv = (h, s, v)
        if not best_hsv or best_hsv[1] < 0.09:
            return fallback
        h, s, _ = best_hsv
        r, g, b = colorsys.hsv_to_rgb(h, min(0.44, max(0.24, s * 0.60)), 0.94)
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
    browser = "astra-browser"
    bf = Path("/etc/choros/browser")
    if bf.exists():
        browser = bf.read_text(errors="ignore").strip() or browser
    return {"browser_bin": browser}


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


# ── Live DE Adapters (NO-OP when dry_run=True!) ───────────────────────────────

def apply_wallpaper(de: str, path: Path, dry_run: bool) -> bool:
    if dry_run:
        return True
    p = str(path)
    if de == "hyprland":
        run_sync(["pkill", "-f", "choros-apply-hypr-wallpaper"])
        ok = False
        if cmd_exists("noctalia"):
            ok = run_sync(["noctalia", "msg", "wallpaper-set", p])
            run_bg(["noctalia", "msg", "greeter-sync"])
        if not ok and cmd_exists("swaybg"):
            run_sync(["pkill", "-x", "swaybg"])
            run_bg(["swaybg", "-i", p, "-m", "fill"])
            ok = True
        return ok
    if de == "kde":
        run_sync(["pkill", "-f", "choros-apply-kde-wallpaper"])
        return cmd_exists("plasma-apply-wallpaperimage") and run_sync(["plasma-apply-wallpaperimage", p])
    if de == "gnome" and cmd_exists("gsettings"):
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


def apply_color_mode(de: str, dark_mode: str, color_mode: str, dry_run: bool) -> bool:
    if dry_run:
        return True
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


def apply_bar_and_dock(de: str, st: dict, dry_run: bool) -> bool:
    if dry_run:
        return True
    if de == "hyprland" and cmd_exists("noctalia"):
        run_sync(["noctalia", "msg", "config-set", "bar.default.position", st["bar_pos"]])
        style = st["bar_style"]
        presets = {
            "strip":   [("margin_edge", "0"), ("margin_ends", "0"), ("radius", "0"), ("background_opacity", "0.92")],
            "islands": [("margin_edge", "8"), ("margin_ends", "12"), ("radius", "12"), ("background_opacity", "0.86")],
            "pills":   [("margin_edge", "10"), ("margin_ends", "18"), ("radius", "18"), ("background_opacity", "0.78")],
            "chips":   [("margin_edge", "6"), ("margin_ends", "10"), ("radius", "8"), ("background_opacity", "0.55")],
        }
        for k, v in presets.get(style, presets["strip"]):
            run_sync(["noctalia", "msg", "config-set", f"bar.default.{k}", v])
        return True
    if de == "kde" and cmd_exists("gdbus"):
        loc = st["bar_pos"]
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
        # Verified from Arch xfce4-panel default.xml: p=6 is Top, p=10 is Bottom
        p_pos = "p=6;x=0;y=0" if st["bar_pos"] == "top" else "p=10;x=0;y=0"
        run_sync(["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-1/position", "-n", "-t", "string", "-s", p_pos])
        run_sync(["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-1/size", "-n", "-t", "uint", "-s", str(int(st["panel_size"]))])
        run_sync(["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-1/leave-opacity", "-n", "-t", "uint", "-s", "100" if st["bar_style"] == "strip" else "82"])
        # Real Xfce bottom dock (panel-2): 0=always, 1=intelligent autohide, 2=always hide
        dock_beh = {"always": "0", "empty": "1", "none": "2"}.get(st.get("xfce_dock", "empty"), "1")
        run_sync(["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-2/autohide-behavior", "-n", "-t", "uint", "-s", dock_beh])
        if st["bar_pos"] == "bottom" and dock_beh != "2":
            run_sync(["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-2/position", "-n", "-t", "string", "-s", "p=6;x=0;y=0"])
        else:
            run_sync(["xfconf-query", "-c", "xfce4-panel", "-p", "/panels/panel-2/position", "-n", "-t", "string", "-s", "p=10;x=0;y=0"])
        return True
    return False


def apply_desktop_customizer(de: str, st: dict, dry_run: bool) -> None:
    if dry_run:
        return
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
            any_w = st["w_clock"] or st["w_cal"] or st["w_wave"] or st["w_stats"] or st["w_vinyl"]
            run_sync(["noctalia", "msg", "config-set", "desktop_widgets.enabled", "true" if any_w else "false"])

    # Native Wayland Layer.BOTTOM desktop widgets (Hyprland & KDE Plasma Wayland only)
    if de in ("hyprland", "kde"):
        any_w = bool(st["w_clock"] or st["w_cal"] or st["w_wave"] or st["w_stats"] or st["w_vinyl"])
        WIDGETS_CFG.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "enabled": any_w,
            "accent": st.get("accent", "#e6eaf2"),
            "w_clock": bool(st["w_clock"]),
            "w_cal": bool(st["w_cal"]),
            "w_vinyl": bool(st["w_vinyl"]),
            "w_wave": bool(st["w_wave"]),
            "w_stats": bool(st["w_stats"]),
            "clock_x": round(float(st["clock_x"]), 4),
            "clock_y": round(float(st["clock_y"]), 4),
            "clock_scale": round(float(st["clock_scale"]), 3),
            "clock_skew": round(float(st["clock_skew"]), 3),
            "vinyl_x": round(float(st["vinyl_x"]), 4),
            "vinyl_y": round(float(st["vinyl_y"]), 4),
        }
        WIDGETS_CFG.write_text(json.dumps(payload, indent=2) + "\n")
        if any_w and cmd_exists("choros-widgets"):
            if not run_sync(["pgrep", "-f", "choros-widgets"]):
                run_bg(["choros-widgets"])


def open_de_settings(de: str, target: str = "main", dry_run: bool = False) -> None:
    if dry_run:
        return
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


# ── 60fps Elastic Spring-Falling Wordmark ("c h o r o s" — exact 00:00!) ──────

class SpringWordmarkCanvas(Gtk.DrawingArea):
    """Letters of 'choros' drop in individually with staggered spring bounce & rotation (auto-stops when settled)."""

    def __init__(self, text: str = "choros"):
        super().__init__()
        self._text = text
        self._rgb = [0.90, 0.92, 0.95]
        self._elapsed = 0.0
        self._tick_id = 0
        self.set_size_request(460, 108)
        self.set_halign(Gtk.Align.CENTER)
        self.set_draw_func(self._on_draw)
        self.replay()

    def replay(self) -> None:
        self._elapsed = 0.0
        if self._tick_id == 0:
            self._tick_id = self.add_tick_callback(self._on_tick)
        self.queue_draw()

    def set_accent(self, hx: str) -> None:
        self._rgb = list(hex_to_rgb01(hx))
        self.queue_draw()

    def _on_tick(self, _w, _c):
        self._elapsed += 0.016
        self.queue_draw()
        if self._elapsed >= 1.45:
            self._tick_id = 0
            return False
        return True

    def _on_draw(self, _a, cr, w, h):
        import cairo
        cr.select_font_face("JetBrainsMono Nerd Font", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cr.set_font_size(64)
        r, g, b = self._rgb
        n = len(self._text)
        spacing = 46.0
        start_x = (w - (n - 1) * spacing) / 2.0
        base_y = h * 0.72

        for i, ch in enumerate(self._text):
            t_local = self._elapsed - i * 0.065
            if t_local <= 0.0:
                continue
            if t_local >= 1.0:
                progress, alpha, tilt = 1.0, 1.0, 0.0
            else:
                damp = math.exp(-7.5 * t_local)
                progress = 1.0 - damp * math.cos(13.5 * t_local)
                alpha = min(1.0, t_local / 0.12)
                tilt = ((-1) ** i) * 0.26 * damp * math.cos(10.5 * t_local)

            ext = cr.text_extents(ch)
            cx = start_x + i * spacing
            cy = base_y - 88.0 * (1.0 - progress)

            cr.save()
            cr.translate(cx, cy - ext.height * 0.35)
            cr.rotate(tilt)
            cr.set_source_rgba(r, g, b, alpha)
            cr.move_to(-ext.width / 2.0, ext.height * 0.35)
            cr.show_text(ch)
            cr.restore()


# ── Pure GPU Fullscreen Wallpaper Crossfade (0% CPU at idle!) ─────────────────

class GPUCrossfadeBackdrop(Gtk.Overlay):
    """Hardware-accelerated dual Gtk.Picture crossfade + GPU CSS vignette scrim."""

    def __init__(self):
        super().__init__()
        self.set_hexpand(True)
        self.set_vexpand(True)
        self.set_can_target(False)

        self._pic_a = Gtk.Picture()
        self._pic_a.set_content_fit(Gtk.ContentFit.COVER)
        self._pic_a.set_can_shrink(True)

        self._pic_b = Gtk.Picture()
        self._pic_b.set_content_fit(Gtk.ContentFit.COVER)
        self._pic_b.set_can_shrink(True)
        self._pic_b.set_opacity(0.0)

        self._scrim = Gtk.Box()
        self._scrim.add_css_class("gpu-scrim")
        self._scrim.set_hexpand(True)
        self._scrim.set_vexpand(True)

        self.set_child(self._pic_a)
        self.add_overlay(self._pic_b)
        self.add_overlay(self._scrim)

        self._front_is_a = True
        self._current_path: str | None = None
        self._anim = None
        self._tex_cache: dict[str, Gdk.Texture] = {}

    def _get_tex(self, sp: str) -> Gdk.Texture | None:
        tex = self._tex_cache.get(sp)
        if tex is None:
            try:
                tex = Gdk.Texture.new_from_filename(sp)
                self._tex_cache[sp] = tex
            except Exception:
                return None
        return tex

    def set_wallpaper_path(self, path: Path | None, animate: bool = True) -> None:
        if not path or not path.exists():
            return
        sp = str(path)
        if sp == self._current_path:
            return
        tex = self._get_tex(sp)
        if tex is None:
            return
        first = self._current_path is None
        self._current_path = sp

        if first or not animate:
            self._pic_a.set_paintable(tex)
            self._pic_a.set_opacity(1.0)
            self._pic_b.set_opacity(0.0)
            self._front_is_a = True
            return

        if self._front_is_a:
            self._pic_b.set_paintable(tex)
            self._pic_b.set_opacity(0.0)
            target = Adw.CallbackAnimationTarget.new(lambda v: self._pic_b.set_opacity(v))
            anim = Adw.TimedAnimation.new(self._pic_b, 0.0, 1.0, 280, target)
            anim.set_easing(Adw.Easing.EASE_OUT_CUBIC)
            self._front_is_a = False
        else:
            self._pic_a.set_paintable(tex)
            self._pic_a.set_opacity(1.0)
            target = Adw.CallbackAnimationTarget.new(lambda v: self._pic_b.set_opacity(1.0 - v))
            anim = Adw.TimedAnimation.new(self._pic_b, 0.0, 1.0, 280, target)
            anim.set_easing(Adw.Easing.EASE_OUT_CUBIC)
            self._front_is_a = True
        self._anim = anim
        anim.play()


# ── Interactive Bar & Dock + Drag/Resize/Skew Desktop Widgets Canvas ──────────

class InteractiveDesktopCanvas(Gtk.DrawingArea):
    """
    mode='bar': On-demand Bar & Dock preview (0% CPU when idle — only redraws on click!).
    mode='widgets': Interactive Desktop Widget Customizer (only ticks while step 3 is active!).
    """

    def __init__(self, mode: str, get_state_fn, on_commit_fn=None):
        super().__init__()
        self._mode = mode
        self._get_state = get_state_fn
        self._on_commit = on_commit_fn
        self._phase = 0.0
        self._drag_target = None
        self._drag_start = (0.0, 0.0)
        self._orig_vals = ()
        self._tick_id = 0

        self.set_hexpand(True)
        self.set_vexpand(True)
        self.set_draw_func(self._on_draw)

        if mode == "widgets":
            drag = Gtk.GestureDrag()
            drag.connect("drag-begin", self._on_drag_begin)
            drag.connect("drag-update", self._on_drag_update)
            drag.connect("drag-end", self._on_drag_end)
            self.add_controller(drag)

    def set_animating(self, active: bool) -> None:
        if self._mode != "widgets":
            return
        if active and self._tick_id == 0:
            self._tick_id = GLib.timeout_add(33, self._on_tick_30fps)
        elif not active and self._tick_id != 0:
            GLib.source_remove(self._tick_id)
            self._tick_id = 0

    def _on_tick_30fps(self):
        self._phase += 0.065
        self.queue_draw()
        return True

    def _on_drag_begin(self, _g, x, y):
        w, h = max(1, self.get_width()), max(1, self.get_height())
        st = self._get_state()
        cx = st["clock_x"] * w
        cy = st["clock_y"] * h
        vx = st["vinyl_x"] * w
        vy = st["vinyl_y"] * h
        # Check bottom-right transform handle of the giant clock first (just like 00:35-00:38!)
        hx = cx + 62 * st["clock_scale"]
        hy = cy + 52 * st["clock_scale"]
        if st["w_clock"] and math.hypot(x - hx, y - hy) < 22:
            self._drag_target = "clock_transform"
            self._orig_vals = (st["clock_scale"], st["clock_skew"])
        elif st["w_clock"] and abs(x - cx) < 68 * st["clock_scale"] and abs(y - cy) < 58 * st["clock_scale"]:
            self._drag_target = "clock_move"
            self._orig_vals = (st["clock_x"], st["clock_y"])
        elif st["w_vinyl"] and math.hypot(x - vx, y - vy) < 42:
            self._drag_target = "vinyl_move"
            self._orig_vals = (st["vinyl_x"], st["vinyl_y"])
        else:
            self._drag_target = None
        self._drag_start = (x, y)

    def _on_drag_update(self, _g, dx, dy):
        if not self._drag_target:
            return
        w, h = max(1, self.get_width()), max(1, self.get_height())
        st = self._get_state()
        if self._drag_target == "clock_move":
            ox, oy = self._orig_vals
            st["clock_x"] = max(0.18, min(0.84, ox + dx / w))
            st["clock_y"] = max(0.20, min(0.80, oy + dy / h))
        elif self._drag_target == "clock_transform":
            oscl, oskw = self._orig_vals
            st["clock_scale"] = max(0.65, min(1.55, oscl + dy / 140.0))
            st["clock_skew"] = max(-0.42, min(0.42, oskw + dx / 180.0))
        elif self._drag_target == "vinyl_move":
            ox, oy = self._orig_vals
            st["vinyl_x"] = max(0.10, min(0.90, ox + dx / w))
            st["vinyl_y"] = max(0.16, min(0.84, oy + dy / h))
        self.queue_draw()

    def _on_drag_end(self, _g, _dx, _dy):
        was = self._drag_target is not None
        self._drag_target = None
        if was and self._on_commit:
            self._on_commit()

    def _rrect(self, cr, x, y, w, h, r):
        r = max(0.0, min(r, w / 2.0, h / 2.0))
        cr.new_sub_path()
        cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
        cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
        cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
        cr.close_path()

    def _on_draw(self, _a, cr, w, h):
        if w <= 10 or h <= 10:
            return
        st = self._get_state()
        ar, ag, ab = hex_to_rgb01(st["accent"])
        if self._mode == "bar":
            self._draw_bar(cr, w, h, st, ar, ag, ab)
        else:
            self._draw_widgets(cr, w, h, st, ar, ag, ab)

    def _draw_bar(self, cr, w, h, st, ar, ag, ab):
        import cairo
        de = st["de"]
        pos = "top" if de == "gnome" else st["bar_pos"]
        style = "strip" if de == "gnome" else st["bar_style"]
        xfce_dock = st.get("xfce_dock", "empty") if de == "xfce" else "none"

        bar_t = 18
        pad_l, pad_r, pad_t, pad_b = 14, 14, 14, 14
        if pos == "top":
            pad_t = 30; bx, by, bw, bh = 0, 0, w, bar_t
        elif pos == "bottom":
            pad_b = 30; bx, by, bw, bh = 0, h - bar_t, w, bar_t
        elif pos == "left":
            pad_l = 30; bx, by, bw, bh = 0, 0, bar_t, h
        else:
            pad_r = 30; bx, by, bw, bh = w - bar_t, 0, bar_t, h

        if xfce_dock != "none":
            pad_b = max(pad_b, 34)

        if style == "strip":
            cr.set_source_rgba(ar, ag, ab, 0.90 if de != "gnome" else 0.22)
            cr.rectangle(bx, by, bw, bh); cr.fill()
            if de == "gnome":
                cr.set_source_rgba(0.05, 0.06, 0.09, 0.85)
                cr.rectangle(bx, by, bw, bh); cr.fill()
                cr.select_font_face("JetBrainsMono Nerd Font", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
                cr.set_font_size(8.5)
                cr.set_source_rgba(ar, ag, ab, 0.95)
                cr.move_to(10, 12); cr.show_text("Activities")
                clk = datetime.now().strftime("%a %d %b  %H:%M") if st["clock_extra"] else datetime.now().strftime("%H:%M")
                ext = cr.text_extents(clk)
                cr.move_to((w - ext.width) / 2.0, 12); cr.show_text(clk)
                rt = "Wi-Fi  94%  ⏻" if st["clock_extra"] else "Wi-Fi  ⏻"
                rext = cr.text_extents(rt)
                cr.move_to(w - rext.width - 10, 12); cr.show_text(rt)
        elif style == "islands":
            cr.set_source_rgba(ar, ag, ab, 0.90)
            if pos in ("top", "bottom"):
                iy = by + 4 if pos == "top" else by - 4
                self._rrect(cr, 10, iy, w * 0.24, bar_t - 3, 4); cr.fill()
                self._rrect(cr, w * 0.40, iy, w * 0.20, bar_t - 3, 4); cr.fill()
                self._rrect(cr, w * 0.74, iy, w * 0.24 - 10, bar_t - 3, 4); cr.fill()
            else:
                ix = bx + 4 if pos == "left" else bx - 4
                self._rrect(cr, ix, 10, bar_t - 3, h * 0.26, 4); cr.fill()
                self._rrect(cr, ix, h * 0.40, bar_t - 3, h * 0.20, 4); cr.fill()
                self._rrect(cr, ix, h * 0.72, bar_t - 3, h * 0.24 - 10, 4); cr.fill()
        elif style == "pills":
            cr.set_source_rgba(ar, ag, ab, 0.90)
            if pos in ("top", "bottom"):
                iy = by + 5 if pos == "top" else by - 5
                self._rrect(cr, 18, iy, w - 36, bar_t - 3, 8); cr.fill()
            else:
                ix = bx + 5 if pos == "left" else bx - 5
                self._rrect(cr, ix, 18, bar_t - 3, h - 36, 8); cr.fill()
        else:  # chips
            cr.set_source_rgba(ar, ag, ab, 0.80)
            if pos in ("top", "bottom"):
                iy = by + 4 if pos == "top" else by - 4
                for frac, cw in ((0.03, 30), (0.13, 44), (0.43, 56), (0.80, 38), (0.91, 24)):
                    self._rrect(cr, w * frac, iy, cw, bar_t - 4, 3); cr.fill()
            else:
                ix = bx + 4 if pos == "left" else bx - 4
                for frac in (0.06, 0.22, 0.46, 0.74, 0.88):
                    self._rrect(cr, ix, h * frac, bar_t - 4, 22, 3); cr.fill()

        gap = max(8, int(st["gaps"] * 0.6))
        rnd = min(14, int(st["rounding"] * 0.7))
        avail_w, avail_h = w - pad_l - pad_r, h - pad_t - pad_b
        win_w = (avail_w - gap) / 2.0
        for idx in range(2):
            wx = pad_l + idx * (win_w + gap)
            wy = pad_t
            cr.set_source_rgba(0.05, 0.06, 0.08, 0.84)
            self._rrect(cr, wx, wy, win_w, avail_h, rnd); cr.fill()
            cr.set_line_width(1.2)
            cr.set_source_rgba(ar, ag, ab, 0.60 if idx == 0 else 0.22)
            self._rrect(cr, wx, wy, win_w, avail_h, rnd); cr.stroke()
            # Show live GNOME window titlebar buttons (left / right / close-only)
            if de == "gnome":
                wb = st["win_btns"]
                dots = [0] if wb == "minimal" else [0, 1, 2]
                for di in dots:
                    dx = (wx + 14 + di * 11) if wb == "left" else (wx + win_w - 14 - di * 11)
                    cr.set_source_rgba(ar, ag, ab, 0.90 if di == 0 else 0.45)
                    cr.arc(dx, wy + 12, 3.3, 0, math.tau); cr.fill()
            cr.set_source_rgba(1, 1, 1, 0.22)
            for li, lw in enumerate((0.50, 0.72, 0.36)):
                cr.rectangle(wx + 12, wy + 24 + li * 10, (win_w - 24) * lw, 2.5); cr.fill()

        # Real Xfce bottom dock (panel-2) preview
        if xfce_dock != "none":
            cr.set_source_rgba(ar, ag, ab, 0.92 if xfce_dock == "always" else 0.56)
            sz, sp, cnt = 16, 6, 5
            tot = cnt * sz + (cnt - 1) * sp
            sx = (w - tot) / 2.0
            sy = (h - sz - 6) if pos != "bottom" else (h - sz - bar_t - 6)
            for i in range(cnt):
                self._rrect(cr, sx + i * (sz + sp), sy, sz, sz, 3); cr.fill()

    def _draw_widgets(self, cr, w, h, st, ar, ag, ab):
        import cairo
        now = datetime.now()
        cr.set_source_rgba(0.03, 0.04, 0.06, 0.24)
        cr.rectangle(0, 0, w, h); cr.fill()

        # 1. Bottom live audio wave visualizer (00:32-00:42!)
        if st["w_wave"]:
            cr.set_source_rgba(ar, ag, ab, 0.30)
            cr.move_to(0, h)
            steps = 68
            for i in range(steps + 1):
                x = (i / steps) * w
                amp = 18 + 11 * math.sin(i * 0.22 + self._phase) + 7 * math.cos(i * 0.45 - self._phase * 1.4)
                cr.line_to(x, h - 8 - max(4, amp))
            cr.line_to(w, h); cr.close_path(); cr.fill()

        # 2. Mini top-left clock + calendar grid (00:32!)
        if st["w_cal"]:
            cr.set_source_rgba(1, 1, 1, 0.94)
            cr.select_font_face("JetBrainsMono Nerd Font", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(17)
            cr.move_to(16, 28); cr.show_text(now.strftime("%H:%M"))
            cr.set_font_size(8)
            cr.set_source_rgba(ar, ag, ab, 0.85)
            cr.move_to(16, 40); cr.show_text(now.strftime("%A, %d %B").upper())
            for r_i in range(4):
                for c_i in range(7):
                    dx, dy = 16 + c_i * 14, 58 + r_i * 11
                    if r_i == 2 and c_i == 5:
                        cr.set_source_rgba(ar, ag, ab, 0.94)
                        cr.rectangle(dx - 2, dy - 7, 11, 9); cr.fill()
                        cr.set_source_rgba(0.05, 0.06, 0.08, 1.0)
                    else:
                        cr.set_source_rgba(1, 1, 1, 0.65)
                    cr.move_to(dx, dy); cr.show_text(f"{r_i * 7 + c_i + 1:02d}")

        # 3. Spinning Media / Vinyl Ring widget (draggable — 00:32-00:42!)
        if st["w_vinyl"]:
            vx, vy = st["vinyl_x"] * w, st["vinyl_y"] * h
            cr.save()
            cr.translate(vx, vy)
            cr.set_source_rgba(0.07, 0.08, 0.11, 0.86)
            cr.arc(0, 0, 34, 0, math.tau); cr.fill()
            cr.set_line_width(3.0)
            cr.set_source_rgba(ar, ag, ab, 0.90)
            cr.arc(0, 0, 34, self._phase * 0.7, self._phase * 0.7 + 4.1); cr.stroke()
            # Spinning inner grooves
            cr.rotate(self._phase * 0.6)
            cr.set_line_width(1.2)
            cr.set_source_rgba(1, 1, 1, 0.25)
            for rr in (24, 18, 12):
                cr.arc(0, 0, rr, 0.2, 2.6); cr.stroke()
            cr.set_source_rgba(ar, ag, ab, 0.95)
            cr.arc(0, 0, 5, 0, math.tau); cr.fill()
            cr.restore()

        # 4. Giant Interactive Tall Stylized Clock with live drag & skew/scale handle (00:34-00:39!)
        if st["w_clock"]:
            cx, cy = st["clock_x"] * w, st["clock_y"] * h
            scl, skw = st["clock_scale"], st["clock_skew"]
            cr.save()
            cr.translate(cx, cy)
            # Apply user skew + tall editorial stretch
            m = cairo.Matrix(0.72 * scl, 0.0, skw, 1.48 * scl, 0.0, 0.0)
            cr.transform(m)
            cr.select_font_face("JetBrainsMono Nerd Font", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(58)
            txt = now.strftime("%H:%M")
            ext = cr.text_extents(txt)
            cr.set_source_rgba(ar, ag, ab, 0.96)
            cr.move_to(-ext.width / 2.0, ext.height / 2.0)
            cr.show_text(txt)
            cr.restore()

            # Transform bounding box & draggable corner handle (like 00:35-00:38!)
            bw, bh = 62 * scl, 52 * scl
            cr.save()
            cr.set_line_width(1.1)
            cr.set_dash([4.0, 3.0])
            cr.set_source_rgba(ar, ag, ab, 0.85 if self._drag_target else 0.42)
            cr.rectangle(cx - bw, cy - bh, bw * 2, bh * 2)
            cr.stroke()
            cr.set_dash([])
            # Bottom-right scale/skew handle square
            cr.set_source_rgba(ar, ag, ab, 0.96)
            cr.rectangle(cx + bw - 5, cy + bh - 5, 10, 10)
            cr.fill()
            cr.restore()

        # 5. Bottom-left system stats bars + Bottom-right mini glass weather/terminal card
        if st["w_stats"]:
            cr.set_font_size(8)
            for idx, (lbl, frac) in enumerate([("CPU", 0.34), ("RAM", 0.56), ("GPU", 0.22)]):
                sy = h - 46 + idx * 13
                cr.set_source_rgba(1, 1, 1, 0.78)
                cr.move_to(16, sy); cr.show_text(lbl)
                cr.set_source_rgba(1, 1, 1, 0.16)
                cr.rectangle(44, sy - 6, 76, 5); cr.fill()
                cr.set_source_rgba(ar, ag, ab, 0.94)
                cr.rectangle(44, sy - 6, 76 * frac, 5); cr.fill()

        # Mini glass window card showing live rounding & Alacritty opacity
        rnd = min(14, int(st["rounding"] * 0.7))
        tw, th = 122, 62
        tx, ty = w - tw - 14, h - th - 14
        cr.set_source_rgba(0.05, 0.06, 0.09, st["alac_op"])
        self._rrect(cr, tx, ty, tw, th, rnd); cr.fill()
        cr.set_line_width(1.2)
        cr.set_source_rgba(ar, ag, ab, 0.76)
        self._rrect(cr, tx, ty, tw, th, rnd); cr.stroke()
        cr.set_source_rgba(ar, ag, ab, 0.94)
        cr.set_font_size(8.5)
        cr.move_to(tx + 9, ty + 18); cr.show_text("ChorOS · glass")
        cr.set_source_rgba(1, 1, 1, 0.72)
        cr.move_to(tx + 9, ty + 34); cr.show_text(f"round {st['rounding']}px · gap {st['gaps']}")
        cr.move_to(tx + 9, ty + 49); cr.show_text(f"blur {st['blur']} · term {int(st['alac_op'] * 100)}%")


# ── Translations ──────────────────────────────────────────────────────────────

I18N = {
    "ru": {
        "app_title": "ChorOS — Первый запуск",
        "welcome_sub": "пара быстрых вопросов — и рабочий стол готов.",
        "skip": "пропустить",
        "lets_go": "поехали",
        "back": "назад",
        "next": "далее",
        "done": "готово",
        "preview_badge": "режим превью · твой ПК не изменяется",
        "wp_title": "Выбери обои",
        "wp_sub": "цвета всей системы и приложений подстроятся под них.",
        "wp_custom": "+ свой файл...",
        "mode_dark": "тёмная",
        "mode_light": "светлая",
        "col_mono": "монохром",
        "col_two": "два цвета",
        "col_full": "как есть",
        "bar_title": "Настройка панели",
        "the_bar": "Панель",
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
        "arrange_mon": "настроить мониторы...",
        "panel_height": "Высота панели",
        "win_btns": "Кнопки окон",
        "wb_right": "справа",
        "wb_min": "только ✕",
        "wb_left": "слева (macOS)",
        "clock_info": "Дата и заряд в баре",
        "desk_title": "Рабочий стол и виджеты",
        "desk_sub": "перетаскивай часы и диск мышкой, тяни угол часов для наклона и размера.",
        "widgets_lbl": "Виджеты",
        "w_clock": "часы",
        "w_cal": "календарь",
        "w_vinyl": "плеер-диск",
        "w_wave": "волна",
        "w_stats": "статы",
        "edit_widgets": "открыть редактор виджетов...",
        "rounding_lbl": "Скругления",
        "gaps_lbl": "Отступы",
        "blur_lbl": "Блюр",
        "blur_off": "выкл",
        "blur_soft": "мягкий",
        "blur_glass": "стекло",
        "blur_max": "макс",
        "alac_lbl": "Alacritty",
        "apps_title": "Твои приложения",
        "apps_sub": "что открывать при клике по ссылке, папке или горячей клавише.",
        "cat_browser": "Браузер",
        "cat_term": "Терминал",
        "cat_files": "Файлы",
        "cat_editor": "Текст",
        "cat_media": "Медиа",
        "keys_title": "Клавиши, которые стоит знать",
        "keys_sub": "Mod — это клавиша Windows. Всё здесь можно поменять в настройках.",
        "open_settings": "открыть настройки",
        "open_update": "обновить систему",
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
        "preview_badge": "preview mode · your PC is untouched",
        "wp_title": "Pick a wallpaper",
        "wp_sub": "the colors of everything, apps too, come from it.",
        "wp_custom": "+ custom file...",
        "mode_dark": "dark",
        "mode_light": "light",
        "col_mono": "monochrome",
        "col_two": "two colors",
        "col_full": "as it is",
        "bar_title": "The bar",
        "the_bar": "Panel layout",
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
        "arrange_mon": "arrange the monitors...",
        "panel_height": "Panel height",
        "win_btns": "Window buttons",
        "wb_right": "right",
        "wb_min": "close only",
        "wb_left": "left (macOS)",
        "clock_info": "Date & battery in bar",
        "desk_title": "Desktop & widgets",
        "desk_sub": "drag the clock or disc directly, pull the clock corner handle to scale & skew.",
        "widgets_lbl": "Widgets",
        "w_clock": "clock",
        "w_cal": "calendar",
        "w_vinyl": "media disc",
        "w_wave": "wave",
        "w_stats": "stats",
        "edit_widgets": "open live widget editor...",
        "rounding_lbl": "Rounding",
        "gaps_lbl": "Gaps",
        "blur_lbl": "Blur",
        "blur_off": "off",
        "blur_soft": "soft",
        "blur_glass": "glass",
        "blur_max": "max",
        "alac_lbl": "Alacritty",
        "apps_title": "Your apps",
        "apps_sub": "what opens when you click a link or a folder, or press the key.",
        "cat_browser": "Browser",
        "cat_term": "Terminal",
        "cat_files": "File manager",
        "cat_editor": "Text files",
        "cat_media": "Media",
        "keys_title": "Keys to know",
        "keys_sub": "Mod is the key with the Windows logo. everything here can be changed in the settings.",
        "open_settings": "open the settings",
        "open_update": "update choros",
        "show_next": "show on next login",
    },
}


def build_dynamic_css(accent: str) -> str:
    r, g, b = hex_to_rgb01(accent)
    ri, gi, bi = int(r * 255), int(g * 255), int(b * 255)
    return f"""
window, window.background, window.csd {{
    background-color: #080a0e;
    color: #eef1f5;
    font-family: "JetBrainsMono Nerd Font", "JetBrains Mono", "Inter", monospace;
}}
scrolledwindow, viewport, stack, overlay {{
    background-color: transparent;
    background-image: none;
}}
.gpu-scrim {{
    background-color: rgba(7, 9, 13, 0.44);
    background-image: radial-gradient(ellipse at 50% 45%, rgba(7, 9, 13, 0.16) 0%, rgba(4, 6, 9, 0.76) 100%);
}}
.seg-btn {{
    background-color: rgba(255, 255, 255, 0.16);
    border: none;
    border-radius: 0px;
    min-height: 3px;
    padding: 0px;
    transition: background-color 260ms ease;
}}
.seg-btn:hover {{ background-color: rgba({ri}, {gi}, {bi}, 0.55); }}
.seg-btn.active {{ background-color: {accent}; }}

.preview-pill {{
    background-color: rgba(14, 16, 20, 0.68);
    border: 1px solid rgba({ri}, {gi}, {bi}, 0.45);
    border-radius: 2px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 600;
    color: {accent};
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
    color: rgba(240, 243, 248, 0.80);
}}
.lbl-sec {{
    font-size: 12px;
    font-weight: 600;
    color: rgba(240, 243, 248, 0.72);
}}

.s-btn {{
    background-color: rgba(14, 16, 20, 0.62);
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 2px;
    padding: 10px 18px;
    font-size: 13px;
    font-weight: 600;
    color: rgba(240, 243, 248, 0.88);
    transition: all 180ms cubic-bezier(0.16, 1, 0.3, 1);
}}
.s-btn:hover {{
    background-color: rgba(28, 32, 40, 0.78);
    border-color: rgba({ri}, {gi}, {bi}, 0.72);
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
    padding: 6px 13px;
    font-size: 12px;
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
    background-color: rgba(14, 16, 20, 0.50);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 2px;
    padding: 8px 16px;
    font-size: 12.5px;
    font-weight: 600;
    color: rgba(240, 243, 248, 0.72);
    transition: all 180ms ease;
}}
.s-ghost:hover {{
    background-color: rgba(28, 32, 40, 0.76);
    color: #ffffff;
    border-color: rgba(255, 255, 255, 0.28);
}}

.s-primary {{
    background-color: {accent};
    border: 1px solid {accent};
    border-radius: 2px;
    padding: 8px 22px;
    font-size: 13px;
    font-weight: 800;
    color: #0b0d11;
    transition: all 180ms ease;
}}
.s-primary:hover {{ opacity: 0.90; }}

.wp-tile {{
    background-color: rgba(12, 14, 18, 0.56);
    border: 2px solid rgba(255, 255, 255, 0.14);
    border-radius: 2px;
    padding: 0px;
    transition: all 200ms cubic-bezier(0.16, 1, 0.3, 1);
}}
.wp-tile:hover {{ border-color: rgba({ri}, {gi}, {bi}, 0.76); }}
.wp-tile.selected {{
    border: 2.5px solid {accent};
    box-shadow: 0 0 24px rgba({ri}, {gi}, {bi}, 0.36);
}}
.wp-tile-label {{
    background-image: linear-gradient(180deg, rgba(0,0,0,0) 35%, rgba(0,0,0,0.84) 100%);
    padding: 6px 9px;
    font-size: 11px;
    font-weight: 700;
    color: #ffffff;
}}

.preview-frame {{
    border: 1.5px solid rgba({ri}, {gi}, {bi}, 0.76);
    border-radius: 2px;
    box-shadow: 0 16px 44px rgba(0, 0, 0, 0.56);
}}

.k-row {{
    background-color: transparent;
    border: none;
    border-radius: 2px;
    padding: 6px 10px;
    transition: background-color 160ms ease, opacity 240ms ease;
}}
.k-row:hover {{ background-color: rgba(255, 255, 255, 0.06); }}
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
.k-row.hit .k-desc {{ color: {accent}; }}
"""


class ChorosSaltatorV5Window(Adw.ApplicationWindow):
    def __init__(self, app: Adw.Application, de: str, lang: str, start_step: int = 0, windowed: bool = False, dry_run: bool = False):
        super().__init__(application=app)
        self.de = de
        self.lang = lang
        self.dry_run = dry_run
        self.has_widgets_step = de in ("hyprland", "kde")
        self.step_ids = ["welcome", "wallpaper", "bar", "desktop", "keys"] if self.has_widgets_step else ["welcome", "wallpaper", "bar", "keys"]
        self.sys_info = get_sys_info()
        self.step = max(0, min(len(self.step_ids) - 1, start_step))
        self.selected_wp = "choros-dark.jpg"
        self.dark_mode = "dark"
        self.color_mode = "mono"
        self.accent = "#e6eaf2"
        self.hit_keys: set[str] = set()
        self._tw_timers: list[int] = []
        self._anims: list[object] = []

        self.state = {
            "de": de,
            "accent": self.accent,
            "bar_pos": "top" if de in ("hyprland", "gnome", "xfce") else "bottom",
            "bar_style": "strip",
            "xfce_dock": "empty",
            "panel_size": 42 if de == "kde" else 34,
            "win_btns": "right",
            "clock_extra": True,
            "w_clock": True,
            "w_cal": True,
            "w_vinyl": True,
            "w_wave": True,
            "w_stats": True,
            "clock_x": 0.56,
            "clock_y": 0.46,
            "clock_scale": 1.0,
            "clock_skew": -0.14,
            "vinyl_x": 0.16,
            "vinyl_y": 0.56,
            "rounding": 12,
            "gaps": 12,
            "blur": "glass",
            "alac_op": 0.75,
        }
        self._desktop_visited = False

        # Load previously saved widget layout if present (so Win+. preserves user's dragged setup)
        if self.has_widgets_step and not self.dry_run and WIDGETS_CFG.exists():
            try:
                saved = json.loads(WIDGETS_CFG.read_text(errors="ignore"))
                if isinstance(saved, dict):
                    for k in ("w_clock", "w_cal", "w_vinyl", "w_wave", "w_stats", "clock_x", "clock_y", "clock_scale", "clock_skew", "vinyl_x", "vinyl_y"):
                        if k in saved:
                            self.state[k] = saved[k]
            except Exception:
                pass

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

        self.root_overlay = Gtk.Overlay()
        self.backdrop = GPUCrossfadeBackdrop()
        self.backdrop.set_wallpaper_path(find_wallpaper(self.selected_wp), animate=False)
        self.root_overlay.set_child(self.backdrop)

        self.fg_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.root_overlay.add_overlay(self.fg_box)

        if self.dry_run:
            badge = Gtk.Label(label=self.t("preview_badge"))
            badge.add_css_class("preview-pill")
            badge.set_halign(Gtk.Align.END)
            badge.set_valign(Gtk.Align.START)
            badge.set_margin_top(18)
            badge.set_margin_end(24)
            self.root_overlay.add_overlay(badge)
            self._preview_badge = badge

        self.set_content(self.root_overlay)
        self.build_ui()

    def t(self, k: str) -> str:
        return I18N[self.lang][k]

    def _clear_timers(self) -> None:
        for tid in self._tw_timers:
            try:
                GLib.source_remove(tid)
            except Exception:
                pass
        self._tw_timers.clear()
        self._anims.clear()
        for wlist in getattr(self, "page_cascades", {}).values():
            for w in wlist:
                w.set_opacity(1.0)

    def _typewrite(self, label: Gtk.Label, full_text: str) -> None:
        """Saltator typewriter heading with solid block cursor (█)."""
        state = {"i": 0}
        label.set_label("█")

        def tick():
            state["i"] += 1
            if state["i"] <= len(full_text):
                label.set_label(full_text[: state["i"]] + "█")
                return True
            label.set_label(full_text)
            return False

        self._tw_timers.append(GLib.timeout_add(24, tick))

    def _cascade_fade(self, widgets: list[Gtk.Widget], delay_step: int = 38) -> None:
        for idx, w in enumerate(widgets):
            w.set_opacity(0.0)
            def reveal(widget=w):
                target = Adw.CallbackAnimationTarget.new(lambda v, ww=widget: ww.set_opacity(v))
                anim = Adw.TimedAnimation.new(widget, 0.0, 1.0, 220, target)
                anim.set_easing(Adw.Easing.EASE_OUT_CUBIC)
                self._anims.append(anim)
                anim.play()
                return False
            self._tw_timers.append(GLib.timeout_add(70 + idx * delay_step, reveal))

    def _apply_accent_css(self) -> None:
        self.state["accent"] = self.accent
        self._css_prov.load_from_string(build_dynamic_css(self.accent))
        if hasattr(self, "wordmark"):
            self.wordmark.set_accent(self.accent)
        if hasattr(self, "bar_canvas"):
            self.bar_canvas.queue_draw()
        if hasattr(self, "widgets_canvas"):
            self.widgets_canvas.queue_draw()
        if not self.dry_run and self.has_widgets_step and WIDGETS_CFG.exists():
            try:
                data = json.loads(WIDGETS_CFG.read_text(errors="ignore"))
                if isinstance(data, dict) and data.get("enabled"):
                    data["accent"] = self.accent
                    WIDGETS_CFG.write_text(json.dumps(data, indent=2) + "\n")
            except Exception:
                pass

    def _recompute_accent(self) -> None:
        if self.color_mode == "mono":
            self.accent = "#e8ecf4"
        else:
            meta_fb = next((fb for fn, _, fb in WALLPAPERS if fn == self.selected_wp), "#a9c5f2")
            self.accent = extract_accent_hex(find_wallpaper(self.selected_wp), fallback=meta_fb)
        self._apply_accent_css()

    def build_ui(self) -> None:
        self._clear_timers()
        ch = self.fg_box.get_first_child()
        while ch is not None:
            nxt = ch.get_next_sibling()
            self.fg_box.remove(ch)
            ch = nxt

        if hasattr(self, "_preview_badge"):
            self._preview_badge.set_label(self.t("preview_badge"))

        # ── Top thin horizontal progress segments (5 on Hyprland/KDE, 4 on GNOME/Xfce) ──
        top_wrap = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        top_wrap.set_halign(Gtk.Align.CENTER)
        top_wrap.set_margin_top(26)
        top_wrap.set_margin_bottom(10)
        self.seg_btns: list[Gtk.Button] = []
        for idx in range(len(self.step_ids)):
            sb = Gtk.Button()
            sb.add_css_class("seg-btn")
            sb.set_size_request(76, 3)
            sb.connect("clicked", lambda _, i=idx: self.go_step(i))
            top_wrap.append(sb)
            self.seg_btns.append(sb)
        self.fg_box.append(top_wrap)

        # ── Main animated stack ──
        self.stack = Gtk.Stack()
        self.stack.set_vexpand(True)
        self.stack.set_hexpand(True)
        self.stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        self.stack.set_transition_duration(240)

        self.page_titles: dict[str, tuple[Gtk.Label, str]] = {}
        self.page_cascades: dict[str, list[Gtk.Widget]] = {}

        self.stack.add_named(self.make_welcome_page(), "welcome")
        self.stack.add_named(self.make_wallpaper_page(), "wallpaper")
        self.stack.add_named(self.make_bar_page(), "bar")
        if self.has_widgets_step:
            self.stack.add_named(self.make_desktop_page(), "desktop")
        self.stack.add_named(self.make_keys_page(), "keys")
        self.fg_box.append(self.stack)

        # ── Floating bottom corners ──
        bot = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        bot.set_margin_start(44)
        bot.set_margin_end(44)
        bot.set_margin_bottom(28)
        bot.set_margin_top(8)

        self.bot_left_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        bot.append(self.bot_left_box)
        sp = Gtk.Box(); sp.set_hexpand(True); bot.append(sp)

        self.btn_back = Gtk.Button(label=self.t("back"))
        self.btn_back.add_css_class("s-ghost")
        self.btn_back.connect("clicked", lambda _: self.go_step(self.step - 1))
        bot.append(self.btn_back)

        self.btn_next = Gtk.Button(label=self.t("lets_go"))
        self.btn_next.add_css_class("s-primary")
        self.btn_next.connect("clicked", self.on_next)
        bot.append(self.btn_next)

        self.fg_box.append(bot)
        self.go_step(self.step, animate=True)

    def _rebuild_bot_left(self) -> None:
        ch = self.bot_left_box.get_first_child()
        while ch is not None:
            nxt = ch.get_next_sibling()
            self.bot_left_box.remove(ch)
            ch = nxt
        last_idx = len(self.step_ids) - 1
        if self.step < last_idx:
            b = Gtk.Button(label=self.t("skip"))
            b.add_css_class("s-ghost")
            b.connect("clicked", lambda _: self.finish_and_close())
            self.bot_left_box.append(b)
        else:
            b1 = Gtk.Button(label=self.t("open_settings"))
            b1.add_css_class("s-ghost")
            b1.connect("clicked", lambda _: open_de_settings(self.de, "main", self.dry_run))
            self.bot_left_box.append(b1)
            b2 = Gtk.Button(label=self.t("open_update"))
            b2.add_css_class("s-ghost")
            b2.connect("clicked", lambda _: None if self.dry_run else run_bg(["alacritty", "-e", "/usr/local/bin/choros-update", "--pause"]))
            self.bot_left_box.append(b2)

    def go_step(self, idx: int, animate: bool = True) -> None:
        last_idx = len(self.step_ids) - 1
        idx = max(0, min(last_idx, idx))
        prev_id = self.step_ids[self.step] if 0 <= self.step < len(self.step_ids) else ""
        if prev_id == "desktop" and self.has_widgets_step:
            apply_desktop_customizer(self.de, self.state, self.dry_run)
        self._clear_timers()
        self.step = idx
        page_id = self.step_ids[idx]
        if page_id == "desktop":
            self._desktop_visited = True
        self.stack.set_visible_child_name(page_id)
        if hasattr(self, "widgets_canvas"):
            self.widgets_canvas.set_animating(page_id == "desktop")
        if hasattr(self, "bar_canvas") and page_id == "bar":
            self.bar_canvas.queue_draw()

        for i, sb in enumerate(self.seg_btns):
            sb.remove_css_class("active")
            if i <= idx:
                sb.add_css_class("active")

        self.btn_back.set_visible(idx > 0)
        if idx == 0:
            self.btn_next.set_label(self.t("lets_go"))
            if hasattr(self, "wordmark") and animate:
                self.wordmark.replay()
        elif idx == last_idx:
            self.btn_next.set_label(self.t("done"))
        else:
            self.btn_next.set_label(self.t("next"))

        self._rebuild_bot_left()

        if animate and page_id in self.page_titles:
            lbl, txt = self.page_titles[page_id]
            self._typewrite(lbl, txt)
        if animate and page_id in self.page_cascades:
            self._cascade_fade(self.page_cascades[page_id])

    def on_next(self, _btn) -> None:
        if self.step < len(self.step_ids) - 1:
            self.go_step(self.step + 1)
        else:
            self.finish_and_close()

    def finish_and_close(self) -> None:
        self._clear_timers()
        if hasattr(self, "widgets_canvas"):
            self.widgets_canvas.set_animating(False)
        if self.has_widgets_step and self._desktop_visited:
            apply_desktop_customizer(self.de, self.state, self.dry_run)
        if not self.dry_run:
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

    # ── Step 0: Spring-Falling Wordmark + Language (exact 00:00–00:03) ────────
    def make_welcome_page(self) -> Gtk.Widget:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        box.set_valign(Gtk.Align.CENTER)
        box.set_halign(Gtk.Align.CENTER)

        self.wordmark = SpringWordmarkCanvas("choros")
        self.wordmark.set_accent(self.accent)
        box.append(self.wordmark)

        sub = Gtk.Label(label=self.t("welcome_sub"))
        sub.add_css_class("sub-t")
        box.append(sub)

        lang_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        lang_row.set_halign(Gtk.Align.CENTER)
        lang_row.set_margin_top(14)
        for code, lbl in (("en", "English"), ("ru", "Русский")):
            b = Gtk.Button(label=lbl)
            b.add_css_class("s-btn")
            b.set_size_request(196, 46)
            if self.lang == code:
                b.add_css_class("selected")
            b.connect("clicked", lambda _, c=code: self.set_lang(c))
            lang_row.append(b)
        box.append(lang_row)
        return box

    # ── Step 1: Pick a Wallpaper (exact 00:04–00:16) ──────────────────────────
    def make_wallpaper_page(self) -> Gtk.Widget:
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        outer.set_valign(Gtk.Align.CENTER)
        outer.set_halign(Gtk.Align.CENTER)
        outer.set_size_request(960, -1)

        h = Gtk.Label(label=self.t("wp_title"))
        h.add_css_class("page-h"); h.set_xalign(0)
        outer.append(h)
        self.page_titles["wallpaper"] = (h, self.t("wp_title"))

        sub = Gtk.Label(label=self.t("wp_sub"))
        sub.add_css_class("sub-t"); sub.set_xalign(0)
        outer.append(sub)

        grid = Gtk.Grid()
        grid.set_column_spacing(14); grid.set_row_spacing(14)
        grid.set_column_homogeneous(True)
        self.wp_tiles: dict[str, Gtk.Button] = {}
        cascade: list[Gtk.Widget] = [sub]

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
                pic = Gtk.Picture()
                try:
                    from gi.repository import GdkPixbuf
                    pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(p), 360, 202, True)
                    pic.set_paintable(Gdk.Texture.new_for_pixbuf(pb))
                except Exception:
                    pic.set_filename(str(p))
                pic.set_content_fit(Gtk.ContentFit.COVER)
                pic.set_can_shrink(True)
                ov.set_child(pic)
            lbl = Gtk.Label(label=title)
            lbl.add_css_class("wp-tile-label")
            lbl.set_xalign(0); lbl.set_valign(Gtk.Align.END); lbl.set_hexpand(True)
            ov.add_overlay(lbl)
            btn.set_child(ov)
            btn.connect("clicked", lambda _, f=fname: self.pick_wallpaper(f))
            self.wp_tiles[fname] = btn
            grid.attach(btn, i % 3, i // 3, 1, 1)
            cascade.append(btn)

        b_cust = Gtk.Button(label=self.t("wp_custom"))
        b_cust.add_css_class("wp-tile")
        b_cust.set_size_request(280, 152)
        b_cust.connect("clicked", self.open_custom_wallpaper_dialog)
        grid.attach(b_cust, 2, 1, 1, 1)
        cascade.append(b_cust)
        outer.append(grid)

        ctrl = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=24)
        ctrl.set_margin_top(6)
        mode_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.dm_btns: dict[str, Gtk.Button] = {}
        for mk, ml in (("dark", self.t("mode_dark")), ("light", self.t("mode_light"))):
            b = Gtk.Button(label=ml); b.add_css_class("s-btn-sm")
            if self.dark_mode == mk:
                b.add_css_class("selected")
            b.connect("clicked", lambda _, k=mk: self.pick_color_settings(dark=k))
            self.dm_btns[mk] = b
            mode_box.append(b)
        ctrl.append(mode_box)

        col_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.cm_btns: dict[str, Gtk.Button] = {}
        for ck, cl in (("mono", self.t("col_mono")), ("two", self.t("col_two")), ("full", self.t("col_full"))):
            b = Gtk.Button(label=cl); b.add_css_class("s-btn-sm")
            if self.color_mode == ck:
                b.add_css_class("selected")
            b.connect("clicked", lambda _, k=ck: self.pick_color_settings(cm=k))
            self.cm_btns[ck] = b
            col_box.append(b)
        ctrl.append(col_box)
        outer.append(ctrl)
        cascade.append(ctrl)
        self.page_cascades["wallpaper"] = cascade
        return outer

    def pick_wallpaper(self, fname_or_path: str) -> None:
        self.selected_wp = fname_or_path
        for f, b in self.wp_tiles.items():
            b.remove_css_class("selected")
            if f == fname_or_path:
                b.add_css_class("selected")
        p = find_wallpaper(fname_or_path)
        self.backdrop.set_wallpaper_path(p)
        scaled = load_scaled_texture(p, 520, 300)
        for attr in ("bar_bg_pic", "widgets_bg_pic"):
            w = getattr(self, attr, None)
            if w is not None and scaled is not None:
                w.set_paintable(scaled)
        if self.color_mode == "mono" and fname_or_path != "choros-dark.jpg":
            self.pick_color_settings(cm="two")
        else:
            self._recompute_accent()
        if p:
            apply_wallpaper(self.de, p, self.dry_run)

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
        apply_color_mode(self.de, self.dark_mode, self.color_mode, self.dry_run)

    def open_custom_wallpaper_dialog(self, _btn) -> None:
        dlg = Gtk.FileDialog()
        f = Gtk.FileFilter(); f.set_name("Images (JPG, PNG, WebP)")
        for pat in ("*.jpg", "*.jpeg", "*.png", "*.webp"):
            f.add_pattern(pat)
        store = Gio.ListStore.new(Gtk.FileFilter); store.append(f)
        dlg.set_filters(store)

        def on_done(d, res):
            try:
                gf = d.open_finish(res)
                if gf and gf.get_path():
                    self.pick_wallpaper(gf.get_path())
            except Exception:
                pass
        dlg.open(self, None, on_done)

    # ── Step 2: Bar and Dock (exact 00:17–00:24) ──────────────────────────────
    def make_bar_page(self) -> Gtk.Widget:
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        outer.set_valign(Gtk.Align.CENTER); outer.set_halign(Gtk.Align.CENTER)
        outer.set_size_request(980, -1)

        h = Gtk.Label(label=self.t("bar_title"))
        h.add_css_class("page-h"); h.set_xalign(0)
        outer.append(h)
        self.page_titles["bar"] = (h, self.t("bar_title"))

        split = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=36)
        split.set_valign(Gtk.Align.CENTER)

        pv_ov = Gtk.Overlay()
        pv_ov.add_css_class("preview-frame")
        pv_ov.set_overflow(Gtk.Overflow.HIDDEN)
        pv_ov.set_size_request(520, 300)
        pv_ov.set_hexpand(False); pv_ov.set_vexpand(False)
        pv_ov.set_halign(Gtk.Align.CENTER); pv_ov.set_valign(Gtk.Align.CENTER)
        self.bar_bg_pic = Gtk.Picture()
        self.bar_bg_pic.set_content_fit(Gtk.ContentFit.COVER); self.bar_bg_pic.set_can_shrink(True)
        self.bar_bg_pic.set_size_request(520, 300)
        tex = load_scaled_texture(find_wallpaper(self.selected_wp), 520, 300)
        if tex:
            self.bar_bg_pic.set_paintable(tex)
        pv_ov.set_child(self.bar_bg_pic)
        self.bar_canvas = InteractiveDesktopCanvas("bar", lambda: self.state)
        pv_ov.add_overlay(self.bar_canvas)
        split.append(pv_ov)

        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=13)
        right.set_valign(Gtk.Align.CENTER); right.set_hexpand(True)

        if self.de in ("hyprland", "kde", "xfce"):
            lb = Gtk.Label(label=self.t("the_bar")); lb.add_css_class("lbl-sec"); lb.set_xalign(0)
            right.append(lb)
            pos_opts = [("bottom", self.t("pos_bottom")), ("top", self.t("pos_top")), ("left", self.t("pos_left")), ("right", self.t("pos_right"))] if self.de in ("hyprland", "kde") else [("bottom", self.t("pos_bottom")), ("top", self.t("pos_top"))]
            right.append(self._make_toggle_group("bar_pos", pos_opts, self._on_bar_change))
            st_opts = [("strip", self.t("st_strip")), ("islands", self.t("st_islands")), ("pills", self.t("st_pills")), ("chips", self.t("st_chips"))] if self.de == "hyprland" else [("strip", self.t("st_strip")), ("pills", self.t("st_pills"))]
            right.append(self._make_toggle_group("bar_style", st_opts, self._on_bar_change))

        if self.de in ("kde", "xfce"):
            ls = Gtk.Label(label=self.t("panel_height")); ls.add_css_class("lbl-sec"); ls.set_xalign(0); ls.set_margin_top(6)
            right.append(ls)
            right.append(self._make_toggle_group("panel_size", [(36, "36px"), (42, "42px"), (50, "50px")] if self.de == "kde" else [(30, "30px"), (34, "34px"), (42, "42px")], self._on_bar_change))

        if self.de == "xfce":
            ld = Gtk.Label(label="Нижний док (panel-2)" if self.lang == "ru" else "Bottom dock (panel-2)")
            ld.add_css_class("lbl-sec"); ld.set_xalign(0); ld.set_margin_top(6)
            right.append(ld)
            right.append(self._make_toggle_group("xfce_dock", [("empty", self.t("dock_empty")), ("always", self.t("dock_always")), ("none", self.t("dock_none"))], self._on_bar_change))

        if self.de == "gnome":
            lwb = Gtk.Label(label=self.t("win_btns")); lwb.add_css_class("lbl-sec"); lwb.set_xalign(0)
            right.append(lwb)
            right.append(self._make_toggle_group("win_btns", [("right", self.t("wb_right")), ("minimal", self.t("wb_min")), ("left", self.t("wb_left"))], self._on_bar_change))
            lck = Gtk.Label(label=self.t("clock_info")); lck.add_css_class("lbl-sec"); lck.set_xalign(0); lck.set_margin_top(6)
            right.append(lck)
            right.append(self._make_toggle_group("clock_extra", [(True, "on"), (False, "off")], self._on_bar_change))

        b_mon = Gtk.Button(label=self.t("arrange_mon")); b_mon.add_css_class("s-ghost"); b_mon.set_halign(Gtk.Align.START); b_mon.set_margin_top(4)
        b_mon.connect("clicked", lambda _: open_de_settings(self.de, "monitors", self.dry_run))
        right.append(b_mon)

        split.append(right)
        outer.append(split)
        self.page_cascades["bar"] = [pv_ov, right]
        return outer

    def _on_bar_change(self) -> None:
        if hasattr(self, "bar_canvas"):
            self.bar_canvas.queue_draw()
        apply_bar_and_dock(self.de, self.state, self.dry_run)

    # ── Step 3: Interactive Drag/Resize/Skew Desktop Widgets (00:32–00:42!) ──
    def make_desktop_page(self) -> Gtk.Widget:
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        outer.set_valign(Gtk.Align.CENTER); outer.set_halign(Gtk.Align.CENTER)
        outer.set_size_request(990, -1)

        h = Gtk.Label(label=self.t("desk_title"))
        h.add_css_class("page-h"); h.set_xalign(0)
        outer.append(h)
        self.page_titles["desktop"] = (h, self.t("desk_title"))

        sub = Gtk.Label(label=self.t("desk_sub"))
        sub.add_css_class("sub-t"); sub.set_xalign(0)
        outer.append(sub)

        split = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=34)
        split.set_valign(Gtk.Align.CENTER)

        pv_ov = Gtk.Overlay()
        pv_ov.add_css_class("preview-frame")
        pv_ov.set_overflow(Gtk.Overflow.HIDDEN)
        pv_ov.set_size_request(520, 300)
        pv_ov.set_hexpand(False); pv_ov.set_vexpand(False)
        pv_ov.set_halign(Gtk.Align.CENTER); pv_ov.set_valign(Gtk.Align.CENTER)
        self.widgets_bg_pic = Gtk.Picture()
        self.widgets_bg_pic.set_content_fit(Gtk.ContentFit.COVER); self.widgets_bg_pic.set_can_shrink(True)
        self.widgets_bg_pic.set_size_request(520, 300)
        tex = load_scaled_texture(find_wallpaper(self.selected_wp), 520, 300)
        if tex:
            self.widgets_bg_pic.set_paintable(tex)
        pv_ov.set_child(self.widgets_bg_pic)
        self.widgets_canvas = InteractiveDesktopCanvas("widgets", lambda: self.state, on_commit_fn=self._on_desktop_change)
        pv_ov.add_overlay(self.widgets_canvas)
        split.append(pv_ov)

        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        right.set_valign(Gtk.Align.CENTER); right.set_hexpand(True)

        lw = Gtk.Label(label=self.t("widgets_lbl")); lw.add_css_class("lbl-sec"); lw.set_xalign(0)
        right.append(lw)
        w_grid = Gtk.FlowBox()
        w_grid.set_selection_mode(Gtk.SelectionMode.NONE)
        w_grid.set_max_children_per_line(3)
        w_grid.set_row_spacing(6); w_grid.set_column_spacing(6)
        for wk, wl in (("w_clock", self.t("w_clock")), ("w_cal", self.t("w_cal")), ("w_vinyl", self.t("w_vinyl")), ("w_wave", self.t("w_wave")), ("w_stats", self.t("w_stats"))):
            b = Gtk.Button(label=wl); b.add_css_class("s-btn-sm")
            if self.state[wk]:
                b.add_css_class("selected")
            def tog(btn, key=wk):
                self.state[key] = not self.state[key]
                btn.remove_css_class("selected")
                if self.state[key]:
                    btn.add_css_class("selected")
                self._on_desktop_change()
            b.connect("clicked", tog)
            w_grid.append(b)
        right.append(w_grid)

        if self.de == "hyprland":
            for title_k, st_k, opts in [
                ("rounding_lbl", "rounding", [(0, "0px"), (8, "8px"), (12, "12px"), (18, "18px")]),
                ("gaps_lbl", "gaps", [(0, "0px"), (6, "6px"), (12, "12px"), (18, "18px")]),
                ("blur_lbl", "blur", [("off", self.t("blur_off")), ("soft", self.t("blur_soft")), ("glass", self.t("blur_glass")), ("max", self.t("blur_max"))]),
            ]:
                l = Gtk.Label(label=self.t(title_k)); l.add_css_class("lbl-sec"); l.set_xalign(0)
                right.append(l)
                right.append(self._make_toggle_group(st_k, opts, self._on_desktop_change))

        la = Gtk.Label(label=self.t("alac_lbl")); la.add_css_class("lbl-sec"); la.set_xalign(0)
        right.append(la)
        right.append(self._make_toggle_group("alac_op", [(0.65, "65%"), (0.75, "75%"), (0.90, "90%"), (1.00, "100%")], self._on_desktop_change))

        b_ed = Gtk.Button(label=self.t("edit_widgets")); b_ed.add_css_class("s-ghost"); b_ed.set_halign(Gtk.Align.START); b_ed.set_margin_top(4)
        b_ed.connect("clicked", lambda _: open_de_settings(self.de, "widgets", self.dry_run))
        right.append(b_ed)

        split.append(right)
        outer.append(split)
        self.page_cascades["desktop"] = [sub, pv_ov, right]
        return outer

    def _on_desktop_change(self) -> None:
        if hasattr(self, "widgets_canvas"):
            self.widgets_canvas.queue_draw()
        if hasattr(self, "bar_canvas"):
            self.bar_canvas.queue_draw()
        apply_desktop_customizer(self.de, self.state, self.dry_run)

    # ── Keys to Know (exact 00:28–00:31!) ─────────────────────────────────────
    def get_shortcuts(self) -> list[tuple[str, list[str], str]]:
        ru = self.lang == "ru"
        items = [
            ("launcher", ["Mod"], "открыть приложения, поиск" if ru else "open apps, search"),
            ("term", ["Mod", "`"], "терминал Alacritty (и Mod + Enter)" if ru else "Alacritty terminal (also Mod + Enter)"),
            ("browser", ["Mod", "W"], "выбранный браузер ChorOS" if ru else "default ChorOS browser"),
            ("files", ["Mod", "E"], "файловый менеджер Dolphin" if ru else "Dolphin file manager"),
            ("close", ["Mod", "Q"], "закрыть окно (или Alt + F4)" if ru else "close window (or Alt + F4)"),
            ("custom", ["Mod", "."], "кастомизатор рабочего стола ChorOS" if ru else "ChorOS desktop customizer"),
            ("layout", ["Alt", "Shift"], "переключить раскладку клавиатуры" if ru else "switch keyboard layout"),
            ("shot", ["Print"], "скриншот области экрана" if ru else "screenshot region"),
        ]
        if self.de == "hyprland":
            items.insert(5, ("ws", ["Mod", "1..0"], "переключение 10 рабочих столов" if ru else "switch across 10 workspaces"))
        return items

    def make_keys_page(self) -> Gtk.Widget:
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        outer.set_valign(Gtk.Align.CENTER); outer.set_halign(Gtk.Align.CENTER)
        outer.set_size_request(780, -1)

        h = Gtk.Label(label=self.t("keys_title"))
        h.add_css_class("page-h"); h.set_xalign(0)
        outer.append(h)
        self.page_titles["keys"] = (h, self.t("keys_title"))

        sub = Gtk.Label(label=self.t("keys_sub"))
        sub.add_css_class("sub-t"); sub.set_xalign(0)
        outer.append(sub)

        list_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        list_box.set_margin_top(8)
        self.key_rows: dict[str, Gtk.Button] = {}
        cascade: list[Gtk.Widget] = [sub]

        for kid, caps, desc in self.get_shortcuts():
            btn = Gtk.Button(); btn.add_css_class("k-row")
            if kid in self.hit_keys:
                btn.add_css_class("hit")
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=20)
            caps_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
            caps_box.set_size_request(210, -1)
            for cap in caps:
                kl = Gtk.Label(label=cap); kl.add_css_class("k-cap")
                caps_box.append(kl)
            row.append(caps_box)
            dl = Gtk.Label(label=desc); dl.add_css_class("k-desc"); dl.set_xalign(0)
            row.append(dl)
            btn.set_child(row)
            btn.connect("clicked", lambda _, k=kid: self.mark_key(k))
            self.key_rows[kid] = btn
            list_box.append(btn)
            cascade.append(btn)

        outer.append(list_box)
        self.chk_show_next = Gtk.CheckButton(label=self.t("show_next"))
        self.chk_show_next.set_active(False); self.chk_show_next.set_margin_top(10)
        outer.append(self.chk_show_next)
        cascade.append(self.chk_show_next)
        self.page_cascades["keys"] = cascade
        return outer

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
            b = Gtk.Button(label=lbl); b.add_css_class("s-btn-sm")
            if self.state.get(state_key) == val:
                b.add_css_class("selected")
            b.connect("clicked", lambda _, v=val: on_pick(v))
            btns.append((val, b))
            row.append(b)
        return row

    def mark_key(self, kid: str) -> None:
        self.hit_keys.add(kid)
        if kid in self.key_rows:
            self.key_rows[kid].add_css_class("hit")

    def on_key_pressed(self, _ctrl, keyval, _keycode, _state) -> bool:
        if keyval == Gdk.KEY_Escape:
            self.finish_and_close()
            return True
        if self.step_ids[self.step] == "keys":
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
    def __init__(self, de: str, lang: str, start_step: int, windowed: bool, dry_run: bool):
        super().__init__(application_id="org.choros.Welcome", flags=Gio.ApplicationFlags.FLAGS_NONE)
        self.de = de
        self.lang = lang
        self.start_step = start_step
        self.windowed = windowed
        self.dry_run = dry_run

    def do_activate(self):
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        win = self.props.active_window
        if not win:
            win = ChorosSaltatorV5Window(self, self.de, self.lang, self.start_step, self.windowed, self.dry_run)
        win.present()


def main():
    parser = argparse.ArgumentParser(description="ChorOS First Start Guide & Desktop Customizer")
    parser.add_argument("--autostart", action="store_true", help="Exit silently if already completed or on Live ISO")
    parser.add_argument("--customizer", action="store_true", help="Jump directly to Wallpaper/Bar/Desktop customizer")
    parser.add_argument("--windowed", action="store_true", help="Run windowed instead of fullscreen")
    parser.add_argument("--preview", "--dry-run", dest="dry_run", action="store_true", help="Safe preview mode: never modify any host files or settings")
    parser.add_argument("--de", choices=["hyprland", "kde", "gnome", "xfce"], default=None)
    parser.add_argument("--lang", choices=["ru", "en"], default=None)
    args, unknown = parser.parse_known_args()

    # Safety default: if run directly from source repo (not installed /usr/bin), default to safe preview unless --apply is passed!
    is_dev_script = "/scratch/choros/" in str(Path(__file__).resolve())
    dry_run = args.dry_run or is_dev_script

    if args.autostart and not dry_run:
        if os.environ.get("USER") == "liveuser" or Path("/run/archiso").exists() or DONE_FLAG.exists():
            return 0
        # Brief grace wait so first-login wallpaper scripts finish cleanly before onboarding opens
        import time
        for _ in range(8):
            if not (run_sync(["pgrep", "-f", "choros-apply-kde-wallpaper"]) or run_sync(["pgrep", "-f", "choros-apply-hypr-wallpaper"])):
                break
            time.sleep(0.5)

    de = detect_de(args.de)
    lang = args.lang or detect_lang()
    start_step = 1 if args.customizer else 0
    app = ChorosWelcomeApp(de=de, lang=lang, start_step=start_step, windowed=args.windowed, dry_run=dry_run)
    return app.run([sys.argv[0]] + unknown)


if __name__ == "__main__":
    sys.exit(main())
