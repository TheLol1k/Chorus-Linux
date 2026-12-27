#!/usr/bin/env python3
"""
ChorOS Store — Native GTK4 + libadwaita graphical pacman & AUR (yay) app store for ChorOS (Chorus Linux).
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import urllib.parse
import urllib.request
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gio, GLib, Gtk, Pango

APP_ID = "org.choros.Store"

SCRIPT_DIR = Path(__file__).resolve().parent
ICON_DIRS = [
    Path("/usr/share/choros/store/icons"),
    SCRIPT_DIR / "icons",
]
LOGO_PATHS = [
    Path("/usr/share/pixmaps/choros-logo-white.svg"),
    Path("/usr/share/pixmaps/choros-logo.svg"),
    SCRIPT_DIR.parent.parent / "assets" / "choros-logo-white.svg",
]
ASKPASS_PATHS = [
    Path("/usr/lib/choros-store/choros-askpass"),
    SCRIPT_DIR / "choros-askpass.py",
]


def detect_lang() -> str:
    for var in ("LC_ALL", "LC_MESSAGES", "LANG"):
        val = (os.environ.get(var) or "").lower()
        if val.startswith("ru"):
            return "ru"
        if val and val != "c" and val != "posix":
            return "en"
    return "en"


STRINGS = {
    "ru": {
        "app_name": "ChorOS Store",
        "search_placeholder": "Поиск приложений в Pacman и AUR...",
        "tab_explore": "Витрина",
        "tab_installed": "Установленные",
        "tab_updates": "Обновления",
        "hero_title": "Популярные приложения",
        "hero_sub": "Установка в один клик из официальных репозиториев Arch, CachyOS и AUR через yay.",
        "cat_all": "Все",
        "cat_games": "Игры",
        "cat_social": "Общение",
        "cat_vpn": "VPN и сеть",
        "cat_tools": "Инструменты",
        "install": "Установить",
        "remove": "Удалить",
        "open": "Открыть",
        "installed_badge": "Установлено",
        "searching": "Поиск в Pacman и AUR...",
        "search_results": "Результаты поиска",
        "no_results": "Ничего не найдено. Попробуйте другой запрос.",
        "installed_title": "Установленные пакеты",
        "installed_sub": "Приложения, установленные пользователем. Удаление очищает ненужные зависимости.",
        "updates_title": "Доступные обновления",
        "updates_sub": "Проверка пакетов системы (Pacman) и AUR через yay.",
        "update_all": "Обновить всё",
        "check_updates": "Проверить снова",
        "up_to_date": "Система полностью обновлена — новых пакетов нет.",
        "checking_updates": "Проверяем обновления...",
        "busy_install": "Установка {pkg}...",
        "busy_remove": "Удаление {pkg}...",
        "busy_update": "Обновление системы (Pacman + AUR)...",
        "done_install": "✓ {pkg} успешно установлен",
        "done_remove": "✓ {pkg} удалён",
        "done_update": "✓ Все пакеты обновлены",
        "err_op": "✗ Ошибка при выполнении операции (код {rc})",
        "show_log": "Лог",
        "hide_log": "Скрыть лог",
        "cancel": "Отмена",
        "preview_badge": "Превью · без изменений системы",
        "filter_installed": "Фильтр установленных...",
    },
    "en": {
        "app_name": "ChorOS Store",
        "search_placeholder": "Search apps in Pacman & AUR...",
        "tab_explore": "Explore",
        "tab_installed": "Installed",
        "tab_updates": "Updates",
        "hero_title": "Featured Apps",
        "hero_sub": "One-click installs from official Arch, CachyOS, ChorOS repos and AUR powered by yay.",
        "cat_all": "All",
        "cat_games": "Gaming",
        "cat_social": "Social & Media",
        "cat_vpn": "VPN & Net",
        "cat_tools": "Tools",
        "install": "Install",
        "remove": "Remove",
        "open": "Open",
        "installed_badge": "Installed",
        "searching": "Searching Pacman & AUR...",
        "search_results": "Search Results",
        "no_results": "No matching packages found. Try another query.",
        "installed_title": "Installed Packages",
        "installed_sub": "Explicitly installed apps. Removing cleans unused dependencies automatically.",
        "updates_title": "Available Updates",
        "updates_sub": "Checks both official Pacman repositories and AUR packages via yay.",
        "update_all": "Update All",
        "check_updates": "Check Again",
        "up_to_date": "Everything is up to date — no updates available.",
        "checking_updates": "Checking for updates...",
        "busy_install": "Installing {pkg}...",
        "busy_remove": "Removing {pkg}...",
        "busy_update": "Updating system (Pacman + AUR)...",
        "done_install": "✓ {pkg} installed successfully",
        "done_remove": "✓ {pkg} removed",
        "done_update": "✓ All packages updated",
        "err_op": "✗ Operation failed (exit code {rc})",
        "show_log": "Log",
        "hide_log": "Hide Log",
        "cancel": "Cancel",
        "preview_badge": "Preview · dry-run mode",
        "filter_installed": "Filter installed packages...",
    },
}

# Verified exact package names across Arch extra / multilib / AUR
FEATURED_APPS = [
    {
        "pkg": "discord",
        "name": "Discord",
        "icon": "discord",
        "repo": "Official",
        "cat": "social",
        "desc_ru": "Голосовой и текстовый мессенджер для общения и игр",
        "desc_en": "All-in-one voice, video and text chat for communities & gaming",
        "desktop": "discord.desktop",
    },
    {
        "pkg": "telegram-desktop",
        "name": "Telegram",
        "icon": "telegram",
        "repo": "Official",
        "cat": "social",
        "desc_ru": "Быстрый мессенджер с облачной синхронизацией и мини-приложениями",
        "desc_en": "Fast cloud messenger with channels, bots and mini apps",
        "desktop": "org.telegram.desktop.desktop",
    },
    {
        "pkg": "firefox",
        "name": "Firefox",
        "icon": "firefox",
        "repo": "Official",
        "cat": "social",
        "desc_ru": "Открытый и быстрый веб-браузер от Mozilla",
        "desc_en": "Fast, private and open-source web browser by Mozilla",
        "desktop": "firefox.desktop",
    },
    {
        "pkg": "steam",
        "name": "Steam",
        "icon": "steam",
        "repo": "Official",
        "cat": "games",
        "desc_ru": "Крупнейшая игровая платформа с поддержкой Proton для Windows-игр",
        "desc_en": "PC gaming platform with Proton support for Windows games",
        "desktop": "steam.desktop",
    },
    {
        "pkg": "spotify-launcher",
        "name": "Spotify",
        "icon": "spotify",
        "repo": "Official",
        "cat": "social",
        "desc_ru": "Стриминг музыки, плейлистов и подкастов",
        "desc_en": "Music, playlists and podcasts streaming client",
        "desktop": "spotify-launcher.desktop",
    },
    {
        "pkg": "prismlauncher",
        "name": "Prism Launcher",
        "icon": "prismlauncher",
        "repo": "Official",
        "cat": "games",
        "desc_ru": "Удобный лаунчер Minecraft с поддержкой модов, сборок и версий",
        "desc_en": "Custom Minecraft launcher with modpacks & multi-instance support",
        "desktop": "org.prismlauncher.PrismLauncher.desktop",
    },
    {
        "pkg": "hiddify-desktop-bin",
        "name": "Hiddify",
        "icon": "hiddify",
        "repo": "AUR",
        "cat": "vpn",
        "desc_ru": "Мультиплатформенный VPN/прокси-клиент на базе Sing-box и Xray",
        "desc_en": "Multi-platform auto-proxy & VPN client powered by Sing-box / Xray",
        "desktop": "hiddify.desktop",
    },
    {
        "pkg": "wine",
        "name": "Wine",
        "icon": "wine",
        "repo": "Official",
        "cat": "tools",
        "desc_ru": "Прослойка для запуска Windows-программ (.exe и .bat) на Linux",
        "desc_en": "Compatibility layer to run Windows (.exe / .bat) apps on Linux",
        "desktop": "",
    },
    {
        "pkg": "happ-desktop-bin",
        "name": "Happ",
        "icon": "happ",
        "repo": "AUR",
        "cat": "vpn",
        "desc_ru": "Современный GUI-клиент для Xray-core с режимом TUN и VPN",
        "desc_en": "Modern Xray-core GUI proxy client with TUN & VPN support",
        "desktop": "happ.desktop",
    },
    {
        "pkg": "portproton",
        "name": "PortProton",
        "icon": "portproton",
        "repo": "AUR",
        "cat": "games",
        "desc_ru": "Запуск Windows-игр и лаунчеров в один клик через Proton и Wine",
        "desc_en": "Run Windows games & launchers effortlessly with Proton & Wine",
        "desktop": "PortProton.desktop",
    },
    {
        "pkg": "bottles",
        "name": "Bottles",
        "icon": "bottles",
        "repo": "AUR",
        "cat": "tools",
        "desc_ru": "Удобный менеджер изолированных окружений Wine/Proton для софта и игр",
        "desc_en": "Manage isolated Wine & Proton environments for Windows apps",
        "desktop": "com.usebottles.bottles.desktop",
    },
]

FEATURED_BY_PKG = {a["pkg"]: a for a in FEATURED_APPS}

CSS = """
window {
    background-color: #090a0d;
    color: #f3f4f6;
    font-family: "Inter", "Roboto", "Noto Sans", sans-serif;
}

.topbar {
    background-color: rgba(14, 16, 21, 0.94);
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    padding: 12px 22px;
}

.brand-title {
    font-size: 16px;
    font-weight: 800;
    letter-spacing: -0.3px;
    color: #ffffff;
}

.brand-sub {
    font-size: 11px;
    font-family: "JetBrainsMono Nerd Font", monospace;
    color: rgba(255, 255, 255, 0.48);
}

.search-box {
    background-color: #13161e;
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 14px;
    padding: 4px 12px;
    min-height: 36px;
    color: #ffffff;
    font-size: 13.5px;
    transition: border-color 140ms ease, background-color 140ms ease;
}
.search-box:focus-within {
    background-color: #171b24;
    border-color: rgba(255, 255, 255, 0.55);
}

.nav-pill {
    background-color: transparent;
    color: rgba(255, 255, 255, 0.65);
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 7px 14px;
    font-size: 13px;
    font-weight: 600;
    transition: all 140ms ease;
}
.nav-pill:hover {
    background-color: rgba(255, 255, 255, 0.07);
    color: #ffffff;
}
.nav-pill.active {
    background-color: #ffffff;
    color: #090a0d;
    font-weight: 700;
}

.cat-pill {
    background-color: rgba(255, 255, 255, 0.04);
    color: rgba(255, 255, 255, 0.72);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 999px;
    padding: 6px 14px;
    font-size: 12.5px;
    font-weight: 600;
    transition: all 130ms ease;
}
.cat-pill:hover {
    background-color: rgba(255, 255, 255, 0.10);
    color: #ffffff;
}
.cat-pill.active {
    background-color: #f3f4f6;
    color: #0a0b0e;
    border-color: #f3f4f6;
    font-weight: 700;
}

.hero-card {
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.055) 0%, rgba(255, 255, 255, 0.015) 100%);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 18px;
    padding: 20px 24px;
}
.hero-title {
    font-size: 23px;
    font-weight: 800;
    letter-spacing: -0.4px;
    color: #ffffff;
}
.hero-sub {
    font-size: 13px;
    color: rgba(255, 255, 255, 0.62);
}

.app-card {
    background-color: #11141b;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    padding: 16px;
    transition: border-color 150ms ease, background-color 150ms ease;
}
.app-card:hover {
    background-color: #161a24;
    border-color: rgba(255, 255, 255, 0.22);
}

.icon-tile {
    background-color: #191d28;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    min-width: 58px;
    min-height: 58px;
}

.monogram-lbl {
    font-size: 20px;
    font-weight: 800;
    color: rgba(255, 255, 255, 0.85);
    font-family: "JetBrainsMono Nerd Font", monospace;
}

.app-title {
    font-size: 15px;
    font-weight: 700;
    color: #ffffff;
}

.app-desc {
    font-size: 12px;
    color: rgba(255, 255, 255, 0.58);
}

.app-pkg {
    font-size: 11px;
    font-family: "JetBrainsMono Nerd Font", monospace;
    color: rgba(255, 255, 255, 0.42);
}

.badge-official {
    background-color: rgba(255, 255, 255, 0.09);
    color: rgba(255, 255, 255, 0.84);
    border-radius: 6px;
    padding: 2px 7px;
    font-size: 10.5px;
    font-weight: 700;
    font-family: "JetBrainsMono Nerd Font", monospace;
}

.badge-aur {
    background-color: rgba(56, 189, 248, 0.14);
    color: #7dd3fc;
    border: 1px solid rgba(56, 189, 248, 0.22);
    border-radius: 6px;
    padding: 2px 7px;
    font-size: 10.5px;
    font-weight: 700;
    font-family: "JetBrainsMono Nerd Font", monospace;
}

.badge-installed {
    background-color: rgba(52, 211, 153, 0.14);
    color: #6ee7b7;
    border: 1px solid rgba(52, 211, 153, 0.24);
    border-radius: 6px;
    padding: 2px 7px;
    font-size: 10.5px;
    font-weight: 700;
}

.btn-install {
    background-color: #ffffff;
    color: #090a0d;
    border: none;
    border-radius: 10px;
    padding: 6px 16px;
    font-size: 12.5px;
    font-weight: 700;
    min-height: 30px;
    transition: background-color 120ms ease;
}
.btn-install:hover {
    background-color: #e2e8f0;
}
.btn-install:disabled {
    background-color: rgba(255, 255, 255, 0.14);
    color: rgba(255, 255, 255, 0.40);
}

.btn-remove {
    background-color: rgba(244, 63, 94, 0.14);
    color: #fda4af;
    border: 1px solid rgba(244, 63, 94, 0.28);
    border-radius: 10px;
    padding: 6px 14px;
    font-size: 12.5px;
    font-weight: 600;
    min-height: 30px;
}
.btn-remove:hover {
    background-color: rgba(244, 63, 94, 0.25);
    color: #ffffff;
}

.btn-secondary {
    background-color: rgba(255, 255, 255, 0.06);
    color: rgba(255, 255, 255, 0.88);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 10px;
    padding: 6px 14px;
    font-size: 12.5px;
    font-weight: 600;
    min-height: 30px;
}
.btn-secondary:hover {
    background-color: rgba(255, 255, 255, 0.13);
    color: #ffffff;
}

.list-row-card {
    background-color: #11141b;
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 14px;
    padding: 12px 16px;
}
.list-row-card:hover {
    background-color: #161a24;
    border-color: rgba(255, 255, 255, 0.16);
}

.op-drawer {
    background-color: #11141c;
    border-top: 1px solid rgba(255, 255, 255, 0.12);
    padding: 12px 22px;
}

.op-log {
    background-color: #08090c;
    color: #cbd5e1;
    font-family: "JetBrainsMono Nerd Font", monospace;
    font-size: 11.5px;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 8px;
}

.preview-pill {
    background-color: rgba(251, 191, 36, 0.15);
    color: #fde68a;
    border: 1px solid rgba(251, 191, 36, 0.30);
    border-radius: 8px;
    padding: 3px 9px;
    font-size: 11px;
    font-weight: 600;
}

flowboxchild {
    padding: 0;
    background: transparent;
}
flowboxchild:selected {
    background: transparent;
}
"""


def find_bundled_icon(icon_key: str) -> Path | None:
    if not icon_key:
        return None
    for d in ICON_DIRS:
        if not d.is_dir():
            continue
        for ext in (".svg", ".png"):
            p = d / f"{icon_key}{ext}"
            if p.is_file():
                return p
    return None


def build_desktop_icon_map() -> tuple[dict[str, str], dict[str, Path]]:
    """Map package/app short names -> Icon= name and .desktop path from /usr/share/applications."""
    icon_map: dict[str, str] = {}
    desktop_map: dict[str, Path] = {}
    app_dirs = [Path("/usr/share/applications"), Path.home() / ".local/share/applications"]
    for ad in app_dirs:
        if not ad.is_dir():
            continue
        for df in ad.glob("*.desktop"):
            try:
                txt = df.read_text(errors="ignore")
            except Exception:
                continue
            icon_val = ""
            exec_bin = ""
            for line in txt.splitlines():
                if line.startswith("Icon=") and not icon_val:
                    icon_val = line.split("=", 1)[1].strip()
                elif line.startswith("Exec=") and not exec_bin:
                    raw = line.split("=", 1)[1].strip().split()
                    if raw:
                        exec_bin = os.path.basename(raw[0].strip('"\''))
            stem = df.stem.lower()
            keys = {stem}
            if "." in stem:
                keys.add(stem.rsplit(".", 1)[-1])
            if exec_bin:
                keys.add(exec_bin.lower())
            for k in keys:
                if icon_val and k not in icon_map:
                    icon_map[k] = icon_val
                if k not in desktop_map:
                    desktop_map[k] = df
    return icon_map, desktop_map


def make_icon_widget(pkg: str, display_name: str, icon_key: str, icon_theme: Gtk.IconTheme, desktop_icons: dict[str, str], size: int = 38) -> Gtk.Widget:
    """Create a sleek rounded icon tile using bundled icon -> system icon theme -> monogram fallback."""
    tile = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
    tile.add_css_class("icon-tile")
    tile.set_halign(Gtk.Align.CENTER)
    tile.set_valign(Gtk.Align.CENTER)

    # 1. Bundled crisp official icon (SVG/PNG)
    bundled = find_bundled_icon(icon_key)
    if not bundled:
        base = re.sub(r"(-bin|-git|-desktop|-launcher|-next|-app)$", "", pkg.lower())
        bundled = find_bundled_icon(base)
    if bundled:
        img = Gtk.Image.new_from_file(str(bundled))
        img.set_pixel_size(size)
        img.set_halign(Gtk.Align.CENTER)
        img.set_valign(Gtk.Align.CENTER)
        img.set_vexpand(True)
        tile.append(img)
        return tile

    # 2. System IconTheme / .desktop Icon= lookup
    candidates = []
    p_low = pkg.lower()
    p_base = re.sub(r"(-bin|-git|-desktop|-launcher|-next|-app)$", "", p_low)
    for k in (icon_key.lower() if icon_key else "", p_low, p_base):
        if k and k in desktop_icons:
            candidates.append(desktop_icons[k])
    candidates.extend([p_low, p_base])

    for cand in candidates:
        if not cand:
            continue
        if os.path.isabs(cand) and os.path.isfile(cand):
            img = Gtk.Image.new_from_file(cand)
            img.set_pixel_size(size)
            img.set_halign(Gtk.Align.CENTER)
            img.set_valign(Gtk.Align.CENTER)
            img.set_vexpand(True)
            tile.append(img)
            return tile
        if icon_theme and icon_theme.has_icon(cand):
            img = Gtk.Image.new_from_icon_name(cand)
            img.set_pixel_size(size)
            img.set_halign(Gtk.Align.CENTER)
            img.set_valign(Gtk.Align.CENTER)
            img.set_vexpand(True)
            tile.append(img)
            return tile

    # 3. Clean monochrome monogram fallback (never shows broken missing-image icon)
    letters = "".join(w[0] for w in re.split(r"[\s\-_]+", display_name or pkg) if w)[:2].upper() or "A"
    lbl = Gtk.Label(label=letters)
    lbl.add_css_class("monogram-lbl")
    lbl.set_halign(Gtk.Align.CENTER)
    lbl.set_valign(Gtk.Align.CENTER)
    lbl.set_vexpand(True)
    tile.append(lbl)
    return tile


def query_installed_packages() -> dict[str, str]:
    """Return {pkgname: version} for all installed packages."""
    try:
        out = subprocess.check_output(["pacman", "-Q"], text=True, stderr=subprocess.DEVNULL)
        res = {}
        for line in out.splitlines():
            parts = line.split()
            if len(parts) >= 2:
                res[parts[0]] = parts[1]
        return res
    except Exception:
        return {}


def query_explicit_packages() -> list[tuple[str, str, str]]:
    """Return [(pkg, ver, desc)] for explicitly installed packages."""
    try:
        out = subprocess.check_output(["pacman", "-Qei"], text=True, stderr=subprocess.DEVNULL, env={**os.environ, "LC_ALL": "C"})
        items = []
        name = ver = desc = ""
        for line in out.splitlines():
            if line.startswith("Name            :"):
                if name:
                    items.append((name, ver, desc))
                name = line.split(":", 1)[1].strip()
                ver = desc = ""
            elif line.startswith("Version         :"):
                ver = line.split(":", 1)[1].strip()
            elif line.startswith("Description     :"):
                desc = line.split(":", 1)[1].strip()
        if name:
            items.append((name, ver, desc))
        return items
    except Exception:
        return []


def search_pacman_and_aur(query: str) -> list[dict]:
    """Search official pacman repos + AUR RPC v5 and rank cleanly."""
    q = query.strip()
    if not q:
        return []
    results = []
    seen = set()

    # 1. Featured apps matching query first
    ql = q.lower()
    for a in FEATURED_APPS:
        if ql in a["name"].lower() or ql in a["pkg"].lower() or ql in a["desc_ru"].lower() or ql in a["desc_en"].lower():
            results.append({
                "pkg": a["pkg"],
                "name": a["name"],
                "version": "",
                "repo": a["repo"],
                "desc": a["desc_ru"],
                "desc_en": a["desc_en"],
                "votes": None,
                "icon": a["icon"],
                "desktop": a.get("desktop", ""),
                "score": 1000,
            })
            seen.add(a["pkg"])

    # 2. Official pacman repos
    try:
        out = subprocess.check_output(
            ["pacman", "-Ss", q], text=True, stderr=subprocess.DEVNULL, env={**os.environ, "LC_ALL": "C"}
        )
        lines = out.splitlines()
        i = 0
        while i < len(lines):
            hdr = lines[i]
            if not hdr.startswith(" ") and "/" in hdr:
                parts = hdr.split()
                repo_pkg = parts[0]
                ver = parts[1] if len(parts) > 1 else ""
                repo, pkg = repo_pkg.split("/", 1)
                desc = lines[i + 1].strip() if (i + 1 < len(lines) and lines[i + 1].startswith(" ")) else ""
                if pkg not in seen:
                    exact = 500 if pkg.lower() == ql else (300 if pkg.lower().startswith(ql) else 100)
                    repo_label = "ChorOS" if repo == "choros" else ("CachyOS" if "cachyos" in repo else repo)
                    results.append({
                        "pkg": pkg,
                        "name": pkg,
                        "version": ver,
                        "repo": repo_label,
                        "desc": desc,
                        "desc_en": desc,
                        "votes": None,
                        "icon": "",
                        "desktop": "",
                        "score": exact + 150,
                    })
                    seen.add(pkg)
                i += 2
            else:
                i += 1
    except Exception:
        pass

    # 3. AUR RPC v5 search (sorted by exact match, -bin preference, popularity & votes)
    try:
        url = "https://aur.archlinux.org/rpc/v5/search/" + urllib.parse.quote(q)
        req = urllib.request.Request(url, headers={"User-Agent": "ChorOS-Store/1.0"})
        with urllib.request.urlopen(req, timeout=6) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="ignore"))
        aur_items = data.get("results", [])
        aur_items.sort(
            key=lambda x: (
                0 if x.get("Name", "").lower() == ql else (1 if x.get("Name", "").lower().startswith(ql) else 2),
                0 if x.get("Name", "").endswith("-bin") else 1,
                -float(x.get("Popularity") or 0.0),
                -int(x.get("NumVotes") or 0),
            )
        )
        for r in aur_items[:45]:
            pkg = r.get("Name", "")
            if not pkg or pkg in seen:
                continue
            votes = int(r.get("NumVotes") or 0)
            pop = float(r.get("Popularity") or 0.0)
            bonus = 240 if pkg.lower() == ql else (120 if pkg.lower().startswith(ql) else 0)
            if pkg.endswith("-bin"):
                bonus += 40
            results.append({
                "pkg": pkg,
                "name": pkg,
                "version": r.get("Version", ""),
                "repo": "AUR",
                "desc": r.get("Description") or "",
                "desc_en": r.get("Description") or "",
                "votes": votes,
                "icon": "",
                "desktop": "",
                "score": bonus + min(100, int(pop * 20)) + min(80, votes // 2),
            })
            seen.add(pkg)
    except Exception:
        pass

    results.sort(key=lambda x: -x.get("score", 0))
    return results[:60]


def check_available_updates() -> list[tuple[str, str, str, str]]:
    """Return [(pkg, old_ver, new_ver, source)] via yay -Qu / checkupdates."""
    updates = []
    seen = set()
    cmds = []
    if shutil.which("checkupdates"):
        cmds.append((["checkupdates"], "Official"))
    if shutil.which("yay"):
        cmds.append((["yay", "-Qua"], "AUR"))
        if not shutil.which("checkupdates"):
            cmds.append((["yay", "-Qu"], "Pacman / AUR"))
    for cmd, src in cmds:
        try:
            proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=20)
            for line in (proc.stdout or "").splitlines():
                m = re.match(r"^(\S+)\s+(\S+)\s+->\s+(\S+)", line.strip())
                if m and m.group(1) not in seen:
                    updates.append((m.group(1), m.group(2), m.group(3), src))
                    seen.add(m.group(1))
        except Exception:
            pass
    return updates


class ChorosStoreWindow(Adw.ApplicationWindow):
    def __init__(self, app: Adw.Application, lang: str, dry_run: bool):
        super().__init__(application=app)
        self.lang = lang
        self.dry_run = dry_run
        self.installed: dict[str, str] = {}
        self.desktop_icons, self.desktop_files = build_desktop_icon_map()
        self.icon_theme = Gtk.IconTheme.get_for_display(Gdk.Display.get_default())
        self.current_tab = "explore"
        self.current_cat = "all"
        self.active_proc: subprocess.Popen | None = None
        self.busy = False
        self._search_timer_id = 0
        self._search_seq = 0
        self._updates_list: list[tuple[str, str, str, str]] = []
        self._explicit_cache: list[tuple[str, str, str]] = []

        self.set_title(self.t("app_name"))
        self.set_default_size(1160, 760)
        self.set_size_request(860, 580)

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)

        # === TOP HEADER BAR WITH SEARCH ===
        topbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        topbar.add_css_class("topbar")

        # Brand
        brand = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        brand.set_valign(Gtk.Align.CENTER)
        for lp in LOGO_PATHS:
            if lp.is_file():
                logo_img = Gtk.Image.new_from_file(str(lp))
                logo_img.set_pixel_size(26)
                brand.append(logo_img)
                break
        btxt = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        bt1 = Gtk.Label(label="ChorOS Store", xalign=0)
        bt1.add_css_class("brand-title")
        bt2 = Gtk.Label(label="pacman · AUR (yay)", xalign=0)
        bt2.add_css_class("brand-sub")
        btxt.append(bt1)
        btxt.append(bt2)
        brand.append(btxt)
        topbar.append(brand)

        # Top Search Entry
        self.search_entry = Gtk.SearchEntry()
        self.search_entry.add_css_class("search-box")
        self.search_entry.set_placeholder_text(self.t("search_placeholder"))
        self.search_entry.set_hexpand(True)
        self.search_entry.set_valign(Gtk.Align.CENTER)
        self.search_entry.connect("search-changed", self.on_search_changed)
        topbar.append(self.search_entry)

        if self.dry_run:
            prev_lbl = Gtk.Label(label=self.t("preview_badge"))
            prev_lbl.add_css_class("preview-pill")
            prev_lbl.set_valign(Gtk.Align.CENTER)
            topbar.append(prev_lbl)

        # Navigation Tabs
        nav = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        nav.set_valign(Gtk.Align.CENTER)
        self.tab_btns: dict[str, Gtk.Button] = {}
        for tid, key in (("explore", "tab_explore"), ("installed", "tab_installed"), ("updates", "tab_updates")):
            b = Gtk.Button(label=self.t(key))
            b.add_css_class("nav-pill")
            b.connect("clicked", lambda _btn, t_id=tid: self.switch_tab(t_id))
            nav.append(b)
            self.tab_btns[tid] = b
        topbar.append(nav)
        root.append(topbar)

        # === MAIN CONTENT STACK ===
        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        self.stack.set_transition_duration(150)
        self.stack.set_vexpand(True)

        self.stack.add_named(self._build_explore_page(), "explore")
        self.stack.add_named(self._build_search_page(), "search")
        self.stack.add_named(self._build_installed_page(), "installed")
        self.stack.add_named(self._build_updates_page(), "updates")
        root.append(self.stack)

        # === BOTTOM OPERATION DRAWER (progress + live log) ===
        self.op_drawer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.op_drawer.add_css_class("op-drawer")
        self.op_drawer.set_visible(False)

        op_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.op_spinner = Gtk.Spinner()
        self.op_label = Gtk.Label(label="", xalign=0)
        self.op_label.set_hexpand(True)
        self.op_label.add_css_class("app-title")

        self.btn_toggle_log = Gtk.Button(label=self.t("show_log"))
        self.btn_toggle_log.add_css_class("btn-secondary")
        self.btn_toggle_log.connect("clicked", self.on_toggle_log)

        self.btn_cancel_op = Gtk.Button(label=self.t("cancel"))
        self.btn_cancel_op.add_css_class("btn-remove")
        self.btn_cancel_op.connect("clicked", self.on_cancel_op)

        self.btn_close_drawer = Gtk.Button(label="✕")
        self.btn_close_drawer.add_css_class("btn-secondary")
        self.btn_close_drawer.set_visible(False)
        self.btn_close_drawer.connect("clicked", lambda _b: self.op_drawer.set_visible(False))

        op_row.append(self.op_spinner)
        op_row.append(self.op_label)
        op_row.append(self.btn_toggle_log)
        op_row.append(self.btn_cancel_op)
        op_row.append(self.btn_close_drawer)
        self.op_drawer.append(op_row)

        self.op_progress = Gtk.ProgressBar()
        self.op_drawer.append(self.op_progress)

        self.log_scroll = Gtk.ScrolledWindow()
        self.log_scroll.set_min_content_height(155)
        self.log_scroll.set_max_content_height(210)
        self.log_scroll.set_visible(False)
        self.log_view = Gtk.TextView()
        self.log_view.set_editable(False)
        self.log_view.set_cursor_visible(False)
        self.log_view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.log_view.add_css_class("op-log")
        self.log_buf = self.log_view.get_buffer()
        self.log_scroll.set_child(self.log_view)
        self.op_drawer.append(self.log_scroll)

        root.append(self.op_drawer)
        self.set_content(root)

        self.refresh_installed_state()
        self.switch_tab("explore")
        # Background check for updates count
        threading.Thread(target=self._bg_check_updates, daemon=True).start()

    def t(self, key: str) -> str:
        return STRINGS.get(self.lang, STRINGS["en"])[key]

    def _build_explore_page(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        box.set_margin_top(22)
        box.set_margin_bottom(26)
        box.set_margin_start(26)
        box.set_margin_end(26)

        hero = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        hero.add_css_class("hero-card")
        ht = Gtk.Label(label=self.t("hero_title"), xalign=0)
        ht.add_css_class("hero-title")
        hs = Gtk.Label(label=self.t("hero_sub"), xalign=0, wrap=True)
        hs.add_css_class("hero-sub")
        hero.append(ht)
        hero.append(hs)

        # Category filter pills
        cat_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        cat_row.set_margin_top(10)
        self.cat_btns: dict[str, Gtk.Button] = {}
        for cid, key in (("all", "cat_all"), ("games", "cat_games"), ("social", "cat_social"), ("vpn", "cat_vpn"), ("tools", "cat_tools")):
            b = Gtk.Button(label=self.t(key))
            b.add_css_class("cat-pill")
            b.connect("clicked", lambda _btn, c=cid: self.set_category(c))
            cat_row.append(b)
            self.cat_btns[cid] = b
        hero.append(cat_row)
        box.append(hero)

        self.explore_flow = Gtk.FlowBox()
        self.explore_flow.set_selection_mode(Gtk.SelectionMode.NONE)
        self.explore_flow.set_homogeneous(True)
        self.explore_flow.set_min_children_per_line(2)
        self.explore_flow.set_max_children_per_line(3)
        self.explore_flow.set_column_spacing(14)
        self.explore_flow.set_row_spacing(14)
        box.append(self.explore_flow)

        scroll.set_child(box)
        return scroll

    def _build_search_page(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        box.set_margin_top(20)
        box.set_margin_bottom(24)
        box.set_margin_start(26)
        box.set_margin_end(26)

        hdr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.search_spinner = Gtk.Spinner()
        self.lbl_search_hdr = Gtk.Label(label=self.t("search_results"), xalign=0)
        self.lbl_search_hdr.add_css_class("hero-title")
        hdr.append(self.search_spinner)
        hdr.append(self.lbl_search_hdr)
        box.append(hdr)

        self.search_flow = Gtk.FlowBox()
        self.search_flow.set_selection_mode(Gtk.SelectionMode.NONE)
        self.search_flow.set_homogeneous(True)
        self.search_flow.set_min_children_per_line(2)
        self.search_flow.set_max_children_per_line(3)
        self.search_flow.set_column_spacing(14)
        self.search_flow.set_row_spacing(14)
        box.append(self.search_flow)

        self.lbl_no_results = Gtk.Label(label=self.t("no_results"))
        self.lbl_no_results.add_css_class("hero-sub")
        self.lbl_no_results.set_margin_top(30)
        self.lbl_no_results.set_visible(False)
        box.append(self.lbl_no_results)

        scroll.set_child(box)
        return scroll

    def _build_installed_page(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        box.set_margin_top(20)
        box.set_margin_bottom(24)
        box.set_margin_start(26)
        box.set_margin_end(26)

        hdr_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        ht_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        ht_box.set_hexpand(True)
        ht = Gtk.Label(label=self.t("installed_title"), xalign=0)
        ht.add_css_class("hero-title")
        hs = Gtk.Label(label=self.t("installed_sub"), xalign=0)
        hs.add_css_class("hero-sub")
        ht_box.append(ht)
        ht_box.append(hs)
        hdr_row.append(ht_box)

        self.inst_filter = Gtk.SearchEntry()
        self.inst_filter.add_css_class("search-box")
        self.inst_filter.set_placeholder_text(self.t("filter_installed"))
        self.inst_filter.set_size_request(260, -1)
        self.inst_filter.set_valign(Gtk.Align.CENTER)
        self.inst_filter.connect("search-changed", lambda _e: self._render_installed())
        hdr_row.append(self.inst_filter)
        box.append(hdr_row)

        self.installed_list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.append(self.installed_list)

        scroll.set_child(box)
        return scroll

    def _build_updates_page(self) -> Gtk.Widget:
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        box.set_margin_top(20)
        box.set_margin_bottom(24)
        box.set_margin_start(26)
        box.set_margin_end(26)

        hero = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
        hero.add_css_class("hero-card")
        left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        left.set_hexpand(True)
        ut = Gtk.Label(label=self.t("updates_title"), xalign=0)
        ut.add_css_class("hero-title")
        us = Gtk.Label(label=self.t("updates_sub"), xalign=0)
        us.add_css_class("hero-sub")
        left.append(ut)
        left.append(us)
        hero.append(left)

        self.btn_recheck_upd = Gtk.Button(label=self.t("check_updates"))
        self.btn_recheck_upd.add_css_class("btn-secondary")
        self.btn_recheck_upd.set_valign(Gtk.Align.CENTER)
        self.btn_recheck_upd.connect("clicked", lambda _b: self.refresh_updates())
        hero.append(self.btn_recheck_upd)

        self.btn_update_all = Gtk.Button(label=self.t("update_all"))
        self.btn_update_all.add_css_class("btn-install")
        self.btn_update_all.set_valign(Gtk.Align.CENTER)
        self.btn_update_all.connect("clicked", lambda _b: self.run_package_op("update", ""))
        hero.append(self.btn_update_all)
        box.append(hero)

        self.lbl_updates_status = Gtk.Label(label=self.t("checking_updates"), xalign=0)
        self.lbl_updates_status.add_css_class("hero-sub")
        box.append(self.lbl_updates_status)

        self.updates_list_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.append(self.updates_list_box)

        scroll.set_child(box)
        return scroll

    def _clear_container(self, container: Gtk.Widget):
        child = container.get_first_child()
        while child is not None:
            nxt = child.get_next_sibling()
            container.remove(child)
            child = nxt

    def _make_app_card(self, item: dict) -> Gtk.Widget:
        pkg = item["pkg"]
        name = item["name"]
        repo = item.get("repo", "Official")
        votes = item.get("votes")
        desc = item.get("desc") if self.lang == "ru" else item.get("desc_en", item.get("desc", ""))
        is_inst = pkg in self.installed

        card = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
        card.add_css_class("app-card")
        card.set_hexpand(True)

        # Left: app icon tile
        icon_w = make_icon_widget(pkg, name, item.get("icon", ""), self.icon_theme, self.desktop_icons, size=38)
        icon_w.set_valign(Gtk.Align.START)
        card.append(icon_w)

        # Right: title + badge + description + Install/Remove button underneath
        col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        col.set_hexpand(True)

        top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        lbl_name = Gtk.Label(label=name, xalign=0)
        lbl_name.add_css_class("app-title")
        lbl_name.set_ellipsize(Pango.EllipsizeMode.END)
        lbl_name.set_hexpand(True)
        top.append(lbl_name)

        badge_txt = f"AUR ★{votes}" if (repo == "AUR" and votes is not None) else repo
        badge = Gtk.Label(label=badge_txt)
        badge.add_css_class("badge-aur" if repo == "AUR" else "badge-official")
        top.append(badge)
        col.append(top)

        if desc:
            lbl_desc = Gtk.Label(label=desc, xalign=0, wrap=True)
            lbl_desc.add_css_class("app-desc")
            lbl_desc.set_lines(2)
            lbl_desc.set_ellipsize(Pango.EllipsizeMode.END)
            col.append(lbl_desc)

        if name.lower() != pkg.lower() or item.get("version"):
            sub_txt = pkg if not item.get("version") else f"{pkg} · {item['version']}"
            lbl_pkg = Gtk.Label(label=sub_txt, xalign=0)
            lbl_pkg.add_css_class("app-pkg")
            lbl_pkg.set_ellipsize(Pango.EllipsizeMode.END)
            col.append(lbl_pkg)

        # Spacer pushes action button cleanly to bottom of card
        spacer = Gtk.Box()
        spacer.set_vexpand(True)
        col.append(spacer)

        # Action row right under the title/description
        act = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        act.set_margin_top(6)

        if is_inst:
            b_rem = Gtk.Button(label=self.t("remove"))
            b_rem.add_css_class("btn-remove")
            b_rem.set_sensitive(not self.busy)
            b_rem.connect("clicked", lambda _b, p=pkg: self.run_package_op("remove", p))
            act.append(b_rem)

            # Quick "Open" button if a .desktop file exists
            df_name = item.get("desktop") or ""
            df_path = (Path("/usr/share/applications") / df_name) if df_name else self.desktop_files.get(
                re.sub(r"(-bin|-git|-desktop|-launcher)$", "", pkg.lower())
            )
            if df_path and df_path.is_file():
                b_open = Gtk.Button(label=self.t("open"))
                b_open.add_css_class("btn-secondary")
                b_open.connect("clicked", lambda _b, d=df_path: self.launch_desktop(d))
                act.append(b_open)

            inst_b = Gtk.Label(label="✓ " + self.t("installed_badge"))
            inst_b.add_css_class("badge-installed")
            inst_b.set_halign(Gtk.Align.END)
            inst_b.set_hexpand(True)
            act.append(inst_b)
        else:
            b_inst = Gtk.Button(label=self.t("install"))
            b_inst.add_css_class("btn-install")
            b_inst.set_sensitive(not self.busy)
            b_inst.connect("clicked", lambda _b, p=pkg: self.run_package_op("install", p))
            act.append(b_inst)

        col.append(act)
        card.append(col)
        return card

    def launch_desktop(self, desktop_path: Path):
        try:
            info = Gio.DesktopAppInfo.new_from_filename(str(desktop_path))
            if info:
                info.launch([], None)
        except Exception:
            pass

    def set_category(self, cat: str):
        self.current_cat = cat
        for cid, b in self.cat_btns.items():
            if cid == cat:
                b.add_css_class("active")
            else:
                b.remove_css_class("active")
        self._render_explore()

    def _render_explore(self):
        self._clear_container(self.explore_flow)
        for app in FEATURED_APPS:
            if self.current_cat != "all" and app["cat"] != self.current_cat:
                continue
            item = {
                "pkg": app["pkg"],
                "name": app["name"],
                "repo": app["repo"],
                "desc": app["desc_ru"],
                "desc_en": app["desc_en"],
                "icon": app["icon"],
                "desktop": app.get("desktop", ""),
                "votes": None,
                "version": self.installed.get(app["pkg"], ""),
            }
            self.explore_flow.append(self._make_app_card(item))

    def switch_tab(self, tab: str):
        self.current_tab = tab
        for tid, b in self.tab_btns.items():
            if tid == tab:
                b.add_css_class("active")
            else:
                b.remove_css_class("active")
        if tab != "search" and self.search_entry.get_text().strip():
            self.search_entry.set_text("")
        self.stack.set_visible_child_name(tab)
        if tab == "explore":
            self.set_category(self.current_cat)
        elif tab == "installed":
            self._load_installed_async()
        elif tab == "updates":
            self.refresh_updates()

    def on_search_changed(self, entry: Gtk.SearchEntry):
        q = entry.get_text().strip()
        if self._search_timer_id:
            GLib.source_remove(self._search_timer_id)
            self._search_timer_id = 0
        if not q:
            self.stack.set_visible_child_name(self.current_tab if self.current_tab != "search" else "explore")
            return
        self.stack.set_visible_child_name("search")
        self.lbl_search_hdr.set_label(self.t("searching"))
        self.search_spinner.start()
        self.lbl_no_results.set_visible(False)
        self._search_timer_id = GLib.timeout_add(300, self._trigger_search, q)

    def _trigger_search(self, query: str) -> bool:
        self._search_timer_id = 0
        self._search_seq += 1
        seq = self._search_seq

        def worker():
            res = search_pacman_and_aur(query)
            GLib.idle_add(self._on_search_done, seq, query, res)

        threading.Thread(target=worker, daemon=True).start()
        return False

    def _on_search_done(self, seq: int, query: str, results: list[dict]):
        if seq != self._search_seq:
            return
        self.search_spinner.stop()
        self.lbl_search_hdr.set_label(f"{self.t('search_results')}: «{query}» ({len(results)})")
        self._clear_container(self.search_flow)
        if not results:
            self.lbl_no_results.set_visible(True)
            return
        self.lbl_no_results.set_visible(False)
        for item in results:
            self.search_flow.append(self._make_app_card(item))

    def _load_installed_async(self):
        def worker():
            items = query_explicit_packages()
            GLib.idle_add(self._set_explicit_cache, items)
        threading.Thread(target=worker, daemon=True).start()

    def _set_explicit_cache(self, items: list[tuple[str, str, str]]):
        self._explicit_cache = items
        self._render_installed()

    def _render_installed(self):
        self._clear_container(self.installed_list)
        flt = self.inst_filter.get_text().strip().lower()
        shown = 0
        for pkg, ver, desc in self._explicit_cache:
            if flt and flt not in pkg.lower() and flt not in desc.lower():
                continue
            shown += 1
            if shown > 120:
                break
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            row.add_css_class("list-row-card")

            feat = FEATURED_BY_PKG.get(pkg)
            icon_key = feat["icon"] if feat else ""
            disp = feat["name"] if feat else pkg
            row.append(make_icon_widget(pkg, disp, icon_key, self.icon_theme, self.desktop_icons, size=30))

            mid = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            mid.set_hexpand(True)
            mid.set_valign(Gtk.Align.CENTER)
            t1 = Gtk.Label(label=f"{disp}  ({ver})", xalign=0)
            t1.add_css_class("app-title")
            t2 = Gtk.Label(label=desc or pkg, xalign=0)
            t2.add_css_class("app-desc")
            t2.set_ellipsize(Pango.EllipsizeMode.END)
            mid.append(t1)
            mid.append(t2)
            row.append(mid)

            b_rem = Gtk.Button(label=self.t("remove"))
            b_rem.add_css_class("btn-remove")
            b_rem.set_valign(Gtk.Align.CENTER)
            b_rem.set_sensitive(not self.busy)
            b_rem.connect("clicked", lambda _b, p=pkg: self.run_package_op("remove", p))
            row.append(b_rem)
            self.installed_list.append(row)

    def refresh_updates(self):
        self.lbl_updates_status.set_label(self.t("checking_updates"))
        self.btn_recheck_upd.set_sensitive(False)
        threading.Thread(target=self._bg_check_updates, daemon=True).start()

    def _bg_check_updates(self):
        upds = check_available_updates()
        GLib.idle_add(self._on_updates_loaded, upds)

    def _on_updates_loaded(self, upds: list[tuple[str, str, str, str]]):
        self._updates_list = upds
        self.btn_recheck_upd.set_sensitive(True)
        count = len(upds)
        lbl = f"{self.t('tab_updates')} ({count})" if count else self.t("tab_updates")
        self.tab_btns["updates"].set_label(lbl)

        self._clear_container(self.updates_list_box)
        if not upds:
            self.lbl_updates_status.set_label(self.t("up_to_date"))
            return
        self.lbl_updates_status.set_label(f"{count} ↑")
        for pkg, old_v, new_v, src in upds:
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            row.add_css_class("list-row-card")
            feat = FEATURED_BY_PKG.get(pkg)
            row.append(make_icon_widget(pkg, feat["name"] if feat else pkg, feat["icon"] if feat else "", self.icon_theme, self.desktop_icons, size=28))
            mid = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            mid.set_hexpand(True)
            mid.set_valign(Gtk.Align.CENTER)
            l1 = Gtk.Label(label=pkg, xalign=0)
            l1.add_css_class("app-title")
            l2 = Gtk.Label(label=f"{old_v}  →  {new_v}", xalign=0)
            l2.add_css_class("app-pkg")
            mid.append(l1)
            mid.append(l2)
            row.append(mid)
            badge = Gtk.Label(label=src)
            badge.add_css_class("badge-aur" if src == "AUR" else "badge-official")
            badge.set_valign(Gtk.Align.CENTER)
            row.append(badge)
            self.updates_list_box.append(row)

    def refresh_installed_state(self):
        self.installed = query_installed_packages()
        self.desktop_icons, self.desktop_files = build_desktop_icon_map()
        self._render_explore()
        if self.search_entry.get_text().strip():
            self._trigger_search(self.search_entry.get_text().strip())
        if self.current_tab == "installed":
            self._load_installed_async()

    def _find_askpass(self) -> str:
        for p in ASKPASS_PATHS:
            if p.is_file():
                return str(p)
        return ""

    def run_package_op(self, action: str, pkg: str):
        if self.busy:
            return
        self.busy = True
        self.op_drawer.set_visible(True)
        self.btn_close_drawer.set_visible(False)
        self.btn_cancel_op.set_visible(True)
        self.op_spinner.start()
        self.log_buf.set_text("")

        if action == "install":
            self.op_label.set_label(self.t("busy_install").format(pkg=pkg))
        elif action == "remove":
            self.op_label.set_label(self.t("busy_remove").format(pkg=pkg))
        else:
            self.op_label.set_label(self.t("busy_update"))

        self._render_explore()

        def pulse():
            if not self.busy:
                return False
            self.op_progress.pulse()
            return True

        GLib.timeout_add(90, pulse)

        def worker():
            if self.dry_run:
                import time
                GLib.idle_add(self._append_log, f"[PREVIEW DRY-RUN] action={action} pkg={pkg or 'ALL'}\n")
                for step in ("Syncing databases...", "Resolving dependencies...", "Done (preview mode — host untouched)."):
                    time.sleep(0.4)
                    GLib.idle_add(self._append_log, step + "\n")
                GLib.idle_add(self._on_op_finished, action, pkg, 0)
                return

            env = dict(os.environ)
            askpass = self._find_askpass()
            if askpass:
                env["SUDO_ASKPASS"] = askpass

            has_yay = bool(shutil.which("yay"))
            if has_yay:
                sudo_flags = "--sudoflags=-A" if askpass else ""
                base = ["yay", "--noconfirm", "--answerdiff=None", "--answerclean=None"]
                if sudo_flags:
                    base.append(sudo_flags)
                if action == "install":
                    cmd = base + ["-S", "--needed", pkg]
                elif action == "remove":
                    cmd = base + ["-Rns", pkg]
                else:
                    cmd = base + ["-Syyu"]
            else:
                sudo_cmd = ["sudo", "-A"] if askpass else ["pkexec"]
                if action == "install":
                    cmd = sudo_cmd + ["pacman", "-S", "--noconfirm", "--needed", pkg]
                elif action == "remove":
                    cmd = sudo_cmd + ["pacman", "-Rns", "--noconfirm", pkg]
                else:
                    cmd = sudo_cmd + ["pacman", "-Syyu", "--noconfirm"]

            GLib.idle_add(self._append_log, "$ " + " ".join(cmd) + "\n")
            try:
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    stdin=subprocess.DEVNULL,
                    text=True,
                    errors="replace",
                    env=env,
                    bufsize=1,
                )
                self.active_proc = proc
                for line in proc.stdout:
                    GLib.idle_add(self._append_log, line)
                rc = proc.wait()
            except Exception as exc:
                GLib.idle_add(self._append_log, f"\n[ERROR] {exc}\n")
                rc = 1
            finally:
                self.active_proc = None
            GLib.idle_add(self._on_op_finished, action, pkg, rc)

        threading.Thread(target=worker, daemon=True).start()

    def _append_log(self, text: str):
        end_it = self.log_buf.get_end_iter()
        self.log_buf.insert(end_it, text)
        mark = self.log_buf.create_mark(None, self.log_buf.get_end_iter(), False)
        self.log_view.scroll_to_mark(mark, 0.0, False, 0.0, 0.0)

    def _on_op_finished(self, action: str, pkg: str, rc: int):
        self.busy = False
        self.op_spinner.stop()
        self.btn_cancel_op.set_visible(False)
        self.btn_close_drawer.set_visible(True)
        self.op_progress.set_fraction(1.0 if rc == 0 else 0.0)
        if rc == 0:
            if action == "install":
                self.op_label.set_label(self.t("done_install").format(pkg=pkg))
            elif action == "remove":
                self.op_label.set_label(self.t("done_remove").format(pkg=pkg))
            else:
                self.op_label.set_label(self.t("done_update"))
        else:
            self.op_label.set_label(self.t("err_op").format(rc=rc))
            self.log_scroll.set_visible(True)
            self.btn_toggle_log.set_label(self.t("hide_log"))
        self.refresh_installed_state()
        if action == "update" and rc == 0:
            self.refresh_updates()

    def on_toggle_log(self, _btn):
        vis = not self.log_scroll.get_visible()
        self.log_scroll.set_visible(vis)
        self.btn_toggle_log.set_label(self.t("hide_log") if vis else self.t("show_log"))

    def on_cancel_op(self, _btn):
        if self.active_proc and self.active_proc.poll() is None:
            try:
                self.active_proc.terminate()
            except Exception:
                pass


class ChorosStoreApp(Adw.Application):
    def __init__(self, lang: str, dry_run: bool):
        super().__init__(application_id=APP_ID)
        self.lang = lang
        self.dry_run = dry_run

    def do_activate(self):
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        prov = Gtk.CssProvider()
        prov.load_from_string(CSS)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        win = self.props.active_window
        if not win:
            win = ChorosStoreWindow(self, self.lang, self.dry_run)
        win.present()


def main():
    parser = argparse.ArgumentParser(description="ChorOS Store — Graphical Pacman & AUR (yay) App Store")
    parser.add_argument("--lang", choices=["ru", "en"], default=None)
    parser.add_argument("--preview", "--dry-run", dest="dry_run", action="store_true")
    args, _ = parser.parse_known_args()

    is_dev = "/scratch/choros/" in str(Path(__file__).resolve())
    dry_run = args.dry_run or is_dev
    lang = args.lang or detect_lang()

    app = ChorosStoreApp(lang=lang, dry_run=dry_run)
    return app.run([])


if __name__ == "__main__":
    sys.exit(main())
