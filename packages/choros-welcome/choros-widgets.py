#!/usr/bin/env python3
"""
ChorOS (Chorus Linux) — Native Wayland Desktop Widgets Daemon (Hyprland & KDE Plasma Wayland)
Renders click-through desktop widgets on Layer.BOTTOM directly over the wallpaper:
- Giant stylized draggable/tiltable clock
- Live current-month calendar + date
- Real CPU / RAM / TEMP system stats bars
- Spinning media/vinyl disc (tracks MPRIS playback when available)
- Subtle animated accent wave along the bottom edge
Reads live config from ~/.config/choros/widgets.json and auto-reloads on change.
"""
import argparse
import calendar
import ctypes
import json
import math
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

# gtk4-layer-shell must be preloaded before libwayland-client in Python GI
try:
    ctypes.CDLL("libgtk4-layer-shell.so.0", mode=ctypes.RTLD_GLOBAL)
except OSError:
    try:
        ctypes.CDLL("libgtk4-layer-shell.so", mode=ctypes.RTLD_GLOBAL)
    except OSError:
        pass

import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
from gi.repository import Gdk, Gio, GLib, Gtk

try:
    gi.require_version("Gtk4LayerShell", "1.0")
    from gi.repository import Gtk4LayerShell as LayerShell
    HAS_LAYER_SHELL = True
except Exception:
    LayerShell = None
    HAS_LAYER_SHELL = False

CONFIG_PATH = Path.home() / ".config" / "choros" / "widgets.json"

DEFAULT_CONFIG = {
    "enabled": False,
    "accent": "#e6eaf2",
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
}


def hex_to_rgb01(hx: str) -> tuple[float, float, float]:
    hx = (hx or "#e6eaf2").lstrip("#")
    if len(hx) != 6:
        return (0.90, 0.92, 0.95)
    return (int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0)


def load_config() -> dict:
    cfg = dict(DEFAULT_CONFIG)
    if CONFIG_PATH.exists():
        try:
            data = json.loads(CONFIG_PATH.read_text(errors="ignore"))
            if isinstance(data, dict):
                cfg.update(data)
        except Exception:
            pass
    return cfg


def is_supported_wayland_session() -> bool:
    if not os.environ.get("WAYLAND_DISPLAY"):
        return False
    if os.environ.get("HYPRLAND_INSTANCE_SIGNATURE"):
        return True
    desk = " ".join([
        os.environ.get("XDG_CURRENT_DESKTOP", ""),
        os.environ.get("XDG_SESSION_DESKTOP", ""),
        os.environ.get("DESKTOP_SESSION", ""),
    ]).lower()
    return ("hypr" in desk) or ("kde" in desk) or ("plasma" in desk)


class LiveMetrics:
    """Lightweight /proc + /sys + optional MPRIS reader (0 external deps)."""

    def __init__(self):
        self._prev_cpu = None
        self.cpu = 0.05
        self.ram = 0.25
        self.temp = 40
        self.playing = False
        self.track = ""
        self.refresh()

    def refresh(self) -> None:
        # CPU %
        try:
            parts = Path("/proc/stat").read_text().splitlines()[0].split()[1:]
            vals = [int(x) for x in parts[:8]]
            idle = vals[3] + vals[4]
            total = sum(vals)
            if self._prev_cpu is not None:
                dt = total - self._prev_cpu[0]
                di = idle - self._prev_cpu[1]
                if dt > 0:
                    self.cpu = max(0.0, min(1.0, (dt - di) / dt))
            self._prev_cpu = (total, idle)
        except Exception:
            pass

        # RAM %
        try:
            mem = {}
            for line in Path("/proc/meminfo").read_text().splitlines():
                k = line.split(":")[0]
                if k in ("MemTotal", "MemAvailable"):
                    mem[k] = int(line.split()[1])
            if mem.get("MemTotal", 0) > 0:
                self.ram = max(0.0, min(1.0, 1.0 - mem.get("MemAvailable", 0) / mem["MemTotal"]))
        except Exception:
            pass

        # CPU Temp
        try:
            for tz in sorted(Path("/sys/class/thermal").glob("thermal_zone*/temp")):
                v = int(tz.read_text().strip())
                if 10000 < v < 120000:
                    self.temp = v // 1000
                    break
        except Exception:
            pass

        # Optional MPRIS playback state
        if shutil.which("playerctl"):
            try:
                st = subprocess.check_output(["playerctl", "status"], stderr=subprocess.DEVNULL, text=True, timeout=0.6).strip()
                self.playing = (st.lower() == "playing")
                if self.playing:
                    t = subprocess.check_output(["playerctl", "metadata", "--format", "{{title}}"], stderr=subprocess.DEVNULL, text=True, timeout=0.6).strip()
                    self.track = t[:28]
                else:
                    self.track = ""
            except Exception:
                self.playing = False
                self.track = ""


class WidgetsOverlayWindow(Gtk.ApplicationWindow):
    def __init__(self, app: Gtk.Application):
        super().__init__(application=app)
        self.cfg = load_config()
        self.cfg_mtime = CONFIG_PATH.stat().st_mtime if CONFIG_PATH.exists() else 0.0
        self.metrics = LiveMetrics()
        self._phase = 0.0
        self._anim_tid = 0

        self.set_decorated(False)
        self.set_title("ChorOS Desktop Widgets")

        css = Gtk.CssProvider()
        css.load_from_string("window, window.background { background-color: transparent; background-image: none; }")
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        # Anchor to Layer.BOTTOM via gtk4-layer-shell (Hyprland & KDE Plasma Wayland)
        if HAS_LAYER_SHELL and LayerShell.is_supported():
            LayerShell.init_for_window(self)
            LayerShell.set_namespace(self, "choros-widgets")
            LayerShell.set_layer(self, LayerShell.Layer.BOTTOM)
            LayerShell.set_keyboard_mode(self, LayerShell.KeyboardMode.NONE)
            LayerShell.set_exclusive_zone(self, -1)
            for edge in (LayerShell.Edge.TOP, LayerShell.Edge.BOTTOM, LayerShell.Edge.LEFT, LayerShell.Edge.RIGHT):
                LayerShell.set_anchor(self, edge, True)
        else:
            self.fullscreen()

        self.canvas = Gtk.DrawingArea()
        self.canvas.set_hexpand(True)
        self.canvas.set_vexpand(True)
        self.canvas.set_draw_func(self._on_draw)
        self.set_child(self.canvas)

        # Make the entire Wayland surface 100% click-through once mapped (including KWin Wayland)
        self.connect("realize", self._make_click_through)
        self.connect("map", lambda *_: GLib.idle_add(self._make_click_through))

        # Poll config & metrics every 1.2s; fast wave/vinyl tick only when animated widgets are on
        GLib.timeout_add(1200, self._poll_config_and_metrics)
        self._sync_anim_timer()

    def _make_click_through(self, *_args) -> None:
        try:
            import cairo
            surf = self.get_surface()
            if surf is not None:
                surf.set_input_region(cairo.Region())
        except Exception:
            pass

    def _sync_anim_timer(self) -> None:
        need_fast = bool(self.cfg.get("enabled")) and (self.cfg.get("w_wave") or self.cfg.get("w_vinyl"))
        if need_fast and self._anim_tid == 0:
            self._anim_tid = GLib.timeout_add(45, self._on_anim_tick)
        elif not need_fast and self._anim_tid != 0:
            GLib.source_remove(self._anim_tid)
            self._anim_tid = 0

    def _on_anim_tick(self) -> bool:
        self._phase += 0.055 if self.metrics.playing else 0.028
        self.canvas.queue_draw()
        return True

    def _poll_config_and_metrics(self) -> bool:
        if CONFIG_PATH.exists():
            mt = CONFIG_PATH.stat().st_mtime
            if mt != self.cfg_mtime:
                self.cfg_mtime = mt
                self.cfg = load_config()
                self._sync_anim_timer()
                if not self.cfg.get("enabled"):
                    self.close()
                    return False
        self.metrics.refresh()
        self.canvas.queue_draw()
        return True

    def _on_draw(self, _area, cr, w, h) -> None:
        import cairo
        if w <= 20 or h <= 20 or not self.cfg.get("enabled"):
            return
        st = self.cfg
        ar, ag, ab = hex_to_rgb01(st.get("accent", "#e6eaf2"))
        now = datetime.now()
        scale_ui = max(0.8, min(1.5, w / 1920.0))

        # 1. Bottom translucent animated accent wave
        if st.get("w_wave"):
            cr.set_source_rgba(ar, ag, ab, 0.22)
            cr.move_to(0, h)
            steps = 84
            base_amp = 42.0 * scale_ui if self.metrics.playing else 26.0 * scale_ui
            for i in range(steps + 1):
                x = (i / steps) * w
                amp = base_amp + (18.0 * scale_ui) * math.sin(i * 0.16 + self._phase) + (11.0 * scale_ui) * math.cos(i * 0.34 - self._phase * 1.25)
                cr.line_to(x, h - max(8.0, amp))
            cr.line_to(w, h)
            cr.close_path()
            cr.fill()

        # 2. Top-left crisp clock + real current-month calendar
        if st.get("w_cal"):
            ox, oy = 42 * scale_ui, 82 * scale_ui
            cr.select_font_face("JetBrainsMono Nerd Font", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(40 * scale_ui)
            cr.set_source_rgba(1, 1, 1, 0.94)
            cr.move_to(ox, oy)
            cr.show_text(now.strftime("%H:%M"))

            cr.set_font_size(12.5 * scale_ui)
            cr.set_source_rgba(ar, ag, ab, 0.86)
            cr.move_to(ox, oy + 22 * scale_ui)
            cr.show_text(now.strftime("%A, %d %B %Y").upper())

            cal = calendar.monthcalendar(now.year, now.month)
            cr.set_font_size(12.5 * scale_ui)
            cell_w, cell_h = 28 * scale_ui, 22 * scale_ui
            cal_y0 = oy + 54 * scale_ui
            for r_i, week in enumerate(cal):
                for c_i, day in enumerate(week):
                    if day == 0:
                        continue
                    dx = ox + c_i * cell_w
                    dy = cal_y0 + r_i * cell_h
                    if day == now.day:
                        cr.set_source_rgba(ar, ag, ab, 0.95)
                        cr.rectangle(dx - 4 * scale_ui, dy - 13 * scale_ui, 22 * scale_ui, 17 * scale_ui)
                        cr.fill()
                        cr.set_source_rgba(0.05, 0.06, 0.08, 1.0)
                    else:
                        cr.set_source_rgba(1, 1, 1, 0.68)
                    cr.move_to(dx, dy)
                    cr.show_text(f"{day:02d}")

        # 3. Spinning Media / Vinyl Disc
        if st.get("w_vinyl"):
            vx = float(st.get("vinyl_x", 0.16)) * w
            vy = float(st.get("vinyl_y", 0.56)) * h
            rad = 78 * scale_ui
            cr.save()
            cr.translate(vx, vy)
            cr.set_source_rgba(0.06, 0.07, 0.10, 0.78)
            cr.arc(0, 0, rad, 0, math.tau)
            cr.fill()
            cr.set_line_width(5.0 * scale_ui)
            cr.set_source_rgba(ar, ag, ab, 0.90)
            cr.arc(0, 0, rad, self._phase * 0.6, self._phase * 0.6 + 4.3)
            cr.stroke()
            cr.rotate(self._phase * 0.55)
            cr.set_line_width(1.6 * scale_ui)
            cr.set_source_rgba(1, 1, 1, 0.22)
            for rr in (rad * 0.72, rad * 0.54, rad * 0.36):
                cr.arc(0, 0, rr, 0.3, 2.7)
                cr.stroke()
            cr.set_source_rgba(ar, ag, ab, 0.95)
            cr.arc(0, 0, 11 * scale_ui, 0, math.tau)
            cr.fill()
            cr.restore()
            if self.metrics.track:
                cr.set_font_size(12 * scale_ui)
                cr.set_source_rgba(1, 1, 1, 0.82)
                ext = cr.text_extents(self.metrics.track)
                cr.move_to(vx - ext.width / 2.0, vy + rad + 22 * scale_ui)
                cr.show_text(self.metrics.track)

        # 4. Giant Stylized Tiltable Editorial Clock
        if st.get("w_clock"):
            cx = float(st.get("clock_x", 0.56)) * w
            cy = float(st.get("clock_y", 0.46)) * h
            scl = float(st.get("clock_scale", 1.0)) * scale_ui
            skw = float(st.get("clock_skew", -0.14))
            cr.save()
            cr.translate(cx, cy)
            mat = cairo.Matrix(0.72 * scl, 0.0, skw, 1.48 * scl, 0.0, 0.0)
            cr.transform(mat)
            cr.select_font_face("JetBrainsMono Nerd Font", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(165)
            txt = now.strftime("%H:%M")
            ext = cr.text_extents(txt)
            # Soft shadow for readability on bright wallpapers
            cr.set_source_rgba(0, 0, 0, 0.32)
            cr.move_to(-ext.width / 2.0 + 4, ext.height / 2.0 + 6)
            cr.show_text(txt)
            cr.set_source_rgba(ar, ag, ab, 0.94)
            cr.move_to(-ext.width / 2.0, ext.height / 2.0)
            cr.show_text(txt)
            cr.restore()

        # 5. Live System Stats Bars (bottom-left)
        if st.get("w_stats"):
            sx = 42 * scale_ui
            sy0 = h - 122 * scale_ui
            bar_w = 180 * scale_ui
            bar_h = 8 * scale_ui
            cr.select_font_face("JetBrainsMono Nerd Font", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cr.set_font_size(13 * scale_ui)
            rows = [
                ("CPU", self.metrics.cpu, f"{int(self.metrics.cpu * 100):02d}%"),
                ("RAM", self.metrics.ram, f"{int(self.metrics.ram * 100):02d}%"),
                ("TMP", min(1.0, self.metrics.temp / 95.0), f"{self.metrics.temp}°C"),
            ]
            for idx, (lbl, frac, val_s) in enumerate(rows):
                y = sy0 + idx * 28 * scale_ui
                cr.set_source_rgba(1, 1, 1, 0.80)
                cr.move_to(sx, y)
                cr.show_text(lbl)
                cr.set_source_rgba(1, 1, 1, 0.16)
                cr.rectangle(sx + 46 * scale_ui, y - 9 * scale_ui, bar_w, bar_h)
                cr.fill()
                cr.set_source_rgba(ar, ag, ab, 0.94)
                cr.rectangle(sx + 46 * scale_ui, y - 9 * scale_ui, bar_w * max(0.03, frac), bar_h)
                cr.fill()
                cr.set_source_rgba(1, 1, 1, 0.72)
                cr.move_to(sx + 54 * scale_ui + bar_w, y)
                cr.show_text(val_s)


class ChorosWidgetsApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="org.choros.Widgets", flags=Gio.ApplicationFlags.FLAGS_NONE)

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = WidgetsOverlayWindow(self)
        win.present()


def main() -> int:
    parser = argparse.ArgumentParser(description="ChorOS Native Wayland Desktop Widgets")
    parser.add_argument("--autostart", action="store_true", help="Only run if enabled in config and on Hyprland/KDE Wayland")
    args, unknown = parser.parse_known_args()

    if not is_supported_wayland_session():
        return 0
    cfg = load_config()
    if args.autostart and not cfg.get("enabled", False):
        return 0
    if not cfg.get("enabled", False):
        return 0

    app = ChorosWidgetsApp()
    return app.run([sys.argv[0]] + unknown)


if __name__ == "__main__":
    sys.exit(main())
