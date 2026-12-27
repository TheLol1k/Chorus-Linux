#!/usr/bin/env python3
"""
ChorOS Store — Native GTK4 + libadwaita graphical pacman & AUR (yay) app store for ChorOS (Chorus Linux).
"""
import argparse
import json
import os
import re
import shutil
import signal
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
        "search_placeholder": "Поиск приложений в Pacman и AUR...  (Ctrl+K)",
        "tab_explore": "Витрина",
        "tab_installed": "Установленные",
        "tab_updates": "Обновления",
        "hero_kicker": "CHOROS STORE · PACMAN & AUR",
        "hero_title": "Всё нужное — в один клик",
        "hero_sub": "Проверенные приложения из официальных репозиториев Arch, CachyOS и AUR без терминала.",
        "cat_useful": "Полезное",
        "cat_all": "Все (A–Z)",
        "cat_games": "Игры",
        "cat_social": "Общение и медиа",
        "cat_vpn": "VPN и сеть",
        "cat_tools": "Инструменты",
        "az_loading": "Загружаем каталог всех пакетов A–Z...",
        "az_filter_placeholder": "Фильтр среди всех пакетов (имя или описание)...",
        "az_repo_all": "Все репы",
        "az_repo_installed": "Установленные",
        "az_repo_not_installed": "Не установленные",
        "az_load_more": "Показать ещё (+60)",
        "az_showing": "ВСЕ ПАКЕТЫ A–Z · ПОКАЗАНО {shown} ИЗ {total}",
        "section_featured": "Полезное · Рекомендуемые приложения",
        "install": "Установить",
        "remove": "Удалить",
        "open": "Открыть",
        "installed_badge": "Установлено",
        "searching": "Ищем в Pacman и AUR...",
        "search_results": "Результаты поиска",
        "no_results": "Ничего не найдено. Попробуйте другой запрос.",
        "installed_title": "Установленные пакеты",
        "installed_sub": "Пакеты, установленные пользователем. Удаление автоматически очищает лишние зависимости.",
        "updates_title": "Обновления системы",
        "updates_sub": "Проверка пакетов Pacman и AUR через yay.",
        "update_all": "Обновить всё",
        "check_updates": "Проверить",
        "up_to_date": "Система полностью актуальна — новых обновлений нет.",
        "checking_updates": "Проверяем доступные обновления...",
        "busy_install": "Установка {pkg}...",
        "busy_remove": "Удаление {pkg}...",
        "busy_update": "Обновление системы (Pacman + AUR)...",
        "done_install": "✓ {pkg} успешно установлен",
        "done_remove": "✓ {pkg} удалён",
        "done_update": "✓ Все пакеты обновлены",
        "err_op": "✗ Ошибка операции (код {rc})",
        "err_auth": "✗ Отменено пользователем или неверный пароль",
        "show_log": "Лог",
        "hide_log": "Скрыть лог",
        "cancel": "Отмена",
        "preview_badge": "Превью",
        "filter_installed": "Фильтр по названию...",
    },
    "en": {
        "app_name": "ChorOS Store",
        "search_placeholder": "Search apps in Pacman & AUR...  (Ctrl+K)",
        "tab_explore": "Explore",
        "tab_installed": "Installed",
        "tab_updates": "Updates",
        "hero_kicker": "CHOROS STORE · PACMAN & AUR",
        "hero_title": "Everything you need, one click away",
        "hero_sub": "Curated apps from official Arch, CachyOS, ChorOS repositories and AUR powered by yay.",
        "cat_useful": "Useful",
        "cat_all": "All (A–Z)",
        "cat_games": "Gaming",
        "cat_social": "Social & Media",
        "cat_vpn": "VPN & Net",
        "cat_tools": "Tools",
        "az_loading": "Loading full A–Z package catalog...",
        "az_filter_placeholder": "Filter all packages (name or description)...",
        "az_repo_all": "All repos",
        "az_repo_installed": "Installed",
        "az_repo_not_installed": "Not installed",
        "az_load_more": "Load more (+60)",
        "az_showing": "ALL PACKAGES A–Z · SHOWING {shown} OF {total}",
        "section_featured": "Useful · Featured Apps",
        "install": "Install",
        "remove": "Remove",
        "open": "Open",
        "installed_badge": "Installed",
        "searching": "Searching Pacman & AUR...",
        "search_results": "Search Results",
        "no_results": "No matching packages found. Try another query.",
        "installed_title": "Installed Packages",
        "installed_sub": "Explicitly installed packages. Removing cleans unused dependencies automatically.",
        "updates_title": "System Updates",
        "updates_sub": "Checks both official Pacman repositories and AUR packages via yay.",
        "update_all": "Update All",
        "check_updates": "Refresh",
        "up_to_date": "Everything is up to date — no updates available.",
        "checking_updates": "Checking for available updates...",
        "busy_install": "Installing {pkg}...",
        "busy_remove": "Removing {pkg}...",
        "busy_update": "Updating system (Pacman + AUR)...",
        "done_install": "✓ {pkg} installed successfully",
        "done_remove": "✓ {pkg} removed",
        "done_update": "✓ All packages updated",
        "err_op": "✗ Operation failed (exit code {rc})",
        "err_auth": "✗ Authentication cancelled or wrong password",
        "show_log": "Log",
        "hide_log": "Hide Log",
        "cancel": "Cancel",
        "preview_badge": "Preview",
        "filter_installed": "Filter by name...",
    },
}

# Verified exact package names across Arch extra / multilib / AUR
FEATURED_APPS = [
    {
        "pkg": "discord",
        "name": "Discord",
        "icon": "discord",
        "tint": "tint-indigo",
        "repo": "Official",
        "cat": "social",
        "desc_ru": "Голосовой и текстовый чат для общения, серверов и игр",
        "desc_en": "All-in-one voice, video and text chat for communities & gaming",
        "desktop": "discord.desktop",
    },
    {
        "pkg": "telegram-desktop",
        "name": "Telegram",
        "icon": "telegram",
        "tint": "tint-sky",
        "repo": "Official",
        "cat": "social",
        "desc_ru": "Быстрый мессенджер с каналами, звонками и мини-приложениями",
        "desc_en": "Fast cloud messenger with channels, calls and mini apps",
        "desktop": "org.telegram.desktop.desktop",
    },
    {
        "pkg": "firefox",
        "name": "Firefox",
        "icon": "firefox",
        "tint": "tint-orange",
        "repo": "Official",
        "cat": "social",
        "desc_ru": "Быстрый и приватный открытый веб-браузер от Mozilla",
        "desc_en": "Fast, private and open-source web browser by Mozilla",
        "desktop": "firefox.desktop",
    },
    {
        "pkg": "steam",
        "name": "Steam",
        "icon": "steam",
        "tint": "tint-blue",
        "repo": "Official",
        "cat": "games",
        "desc_ru": "Игровая платформа Valve с поддержкой Proton для Windows-игр",
        "desc_en": "Valve's PC gaming platform with Proton support for Windows games",
        "desktop": "steam.desktop",
    },
    {
        "pkg": "spotify-launcher",
        "name": "Spotify",
        "icon": "spotify",
        "tint": "tint-green",
        "repo": "Official",
        "cat": "social",
        "desc_ru": "Музыка, плейлисты и подкасты в одном клиенте",
        "desc_en": "Music, playlists and podcasts streaming client",
        "desktop": "spotify-launcher.desktop",
    },
    {
        "pkg": "yandex-music",
        "name": "Yandex Music",
        "icon": "yandexmusic",
        "tint": "tint-amber",
        "repo": "AUR",
        "cat": "social",
        "desc_ru": "Официальное десктопное приложение Яндекс Музыки с Моей волной",
        "desc_en": "Official Yandex Music desktop client for Linux",
        "desktop": "yandexmusic.desktop",
    },
    {
        "pkg": "prismlauncher",
        "name": "Prism Launcher",
        "icon": "prismlauncher",
        "tint": "tint-teal",
        "repo": "Official",
        "cat": "games",
        "desc_ru": "Лучший лаунчер Minecraft с поддержкой модов, сборок и версий",
        "desc_en": "Custom Minecraft launcher with modpacks & multi-instance support",
        "desktop": "org.prismlauncher.PrismLauncher.desktop",
    },
    {
        "pkg": "hiddify-desktop-bin",
        "name": "Hiddify",
        "icon": "hiddify",
        "tint": "tint-cyan",
        "repo": "AUR",
        "cat": "vpn",
        "desc_ru": "Универсальный VPN и прокси-клиент на Sing-box и Xray",
        "desc_en": "Multi-platform auto-proxy & VPN client powered by Sing-box / Xray",
        "desktop": "hiddify.desktop",
    },
    {
        "pkg": "wine",
        "name": "Wine",
        "icon": "wine",
        "tint": "tint-rose",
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
        "tint": "tint-mono",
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
        "tint": "tint-violet",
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
        "tint": "tint-amber",
        "repo": "AUR",
        "cat": "tools",
        "desc_ru": "Удобный менеджер изолированных окружений Wine/Proton для софта",
        "desc_en": "Manage isolated Wine & Proton environments for Windows apps",
        "desktop": "com.usebottles.bottles.desktop",
    },
]

FEATURED_BY_PKG = {a["pkg"]: a for a in FEATURED_APPS}

CSS = """
window {
    background-color: #08090c;
    background-image: radial-gradient(circle at 18% 0%, rgba(255, 255, 255, 0.045) 0%, transparent 45%),
                      radial-gradient(circle at 86% 12%, rgba(148, 163, 184, 0.04) 0%, transparent 40%);
    color: #f3f4f6;
    font-family: "Inter", "Roboto", "Noto Sans", sans-serif;
}

.topbar {
    background-color: rgba(12, 14, 19, 0.92);
    border-bottom: 1px solid rgba(255, 255, 255, 0.075);
    padding: 12px 24px;
}

.brand-pill {
    padding: 2px 4px;
}

.brand-title {
    font-size: 15.5px;
    font-weight: 800;
    letter-spacing: -0.35px;
    color: #ffffff;
}

.brand-sub {
    font-size: 10.5px;
    font-family: "JetBrainsMono Nerd Font", monospace;
    color: rgba(255, 255, 255, 0.44);
}

.search-box {
    background-color: rgba(255, 255, 255, 0.045);
    border: 1px solid rgba(255, 255, 255, 0.11);
    border-radius: 12px;
    padding: 3px 12px;
    min-height: 36px;
    color: #ffffff;
    font-size: 13px;
    transition: border-color 150ms ease, background-color 150ms ease, box-shadow 150ms ease;
}
.search-box:hover {
    background-color: rgba(255, 255, 255, 0.065);
    border-color: rgba(255, 255, 255, 0.18);
}
.search-box:focus-within {
    background-color: rgba(255, 255, 255, 0.08);
    border-color: rgba(255, 255, 255, 0.55);
    box-shadow: 0 0 0 3px rgba(255, 255, 255, 0.07);
}

.nav-track {
    background-color: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    padding: 3px;
}

.nav-pill {
    background-color: transparent;
    color: rgba(255, 255, 255, 0.62);
    border: none;
    border-radius: 9px;
    padding: 6px 13px;
    font-size: 12.5px;
    font-weight: 600;
    transition: all 140ms ease;
}
.nav-pill:hover {
    background-color: rgba(255, 255, 255, 0.06);
    color: #ffffff;
}
.nav-pill.active {
    background-color: #ffffff;
    color: #08090c;
    font-weight: 700;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.35);
}

.hero-card {
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.065) 0%, rgba(255, 255, 255, 0.018) 55%, rgba(255, 255, 255, 0.035) 100%);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-top-color: rgba(255, 255, 255, 0.16);
    border-radius: 20px;
    padding: 22px 26px;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.32);
}

.hero-kicker {
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 1.4px;
    font-family: "JetBrainsMono Nerd Font", monospace;
    color: rgba(255, 255, 255, 0.52);
}

.hero-title {
    font-size: 24px;
    font-weight: 800;
    letter-spacing: -0.5px;
    color: #ffffff;
}

.hero-sub {
    font-size: 13px;
    color: rgba(255, 255, 255, 0.62);
}

.section-lbl {
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.6px;
    color: rgba(255, 255, 255, 0.50);
}

.cat-pill {
    background-color: rgba(255, 255, 255, 0.045);
    color: rgba(255, 255, 255, 0.72);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 999px;
    padding: 6px 14px;
    font-size: 12px;
    font-weight: 600;
    transition: all 130ms ease;
}
.cat-pill:hover {
    background-color: rgba(255, 255, 255, 0.10);
    color: #ffffff;
    border-color: rgba(255, 255, 255, 0.20);
}
.cat-pill.active {
    background-color: #ffffff;
    color: #08090c;
    border-color: #ffffff;
    font-weight: 700;
}

.az-bar-card {
    background-color: rgba(255, 255, 255, 0.032);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    padding: 14px 16px;
}

.az-letter {
    background-color: rgba(255, 255, 255, 0.04);
    color: rgba(255, 255, 255, 0.68);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 7px;
    padding: 3px 7px;
    min-width: 24px;
    min-height: 24px;
    font-size: 11px;
    font-weight: 700;
    font-family: "JetBrainsMono Nerd Font", monospace;
    transition: all 110ms ease;
}
.az-letter:hover {
    background-color: rgba(255, 255, 255, 0.12);
    color: #ffffff;
}
.az-letter.active {
    background-color: #ffffff;
    color: #08090c;
    border-color: #ffffff;
}

.repo-pill {
    background-color: rgba(255, 255, 255, 0.04);
    color: rgba(255, 255, 255, 0.68);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 8px;
    padding: 4px 10px;
    font-size: 11.5px;
    font-weight: 600;
    transition: all 110ms ease;
}
.repo-pill:hover {
    background-color: rgba(255, 255, 255, 0.10);
    color: #ffffff;
}
.repo-pill.active {
    background-color: rgba(255, 255, 255, 0.92);
    color: #08090c;
    border-color: #ffffff;
    font-weight: 700;
}

.app-card {
    background: linear-gradient(180deg, #13161e 0%, #0f1218 100%);
    border: 1px solid rgba(255, 255, 255, 0.075);
    border-top-color: rgba(255, 255, 255, 0.13);
    border-radius: 16px;
    padding: 16px;
    min-height: 132px;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.24);
    transition: all 160ms ease;
}
.app-card:hover {
    background: linear-gradient(180deg, #181c27 0%, #131720 100%);
    border-color: rgba(255, 255, 255, 0.22);
    border-top-color: rgba(255, 255, 255, 0.30);
    box-shadow: 0 12px 26px rgba(0, 0, 0, 0.42);
}

.icon-tile {
    background-color: rgba(255, 255, 255, 0.055);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 14px;
    min-width: 56px;
    min-height: 56px;
}

.tint-indigo { background-color: rgba(88, 101, 242, 0.15); border-color: rgba(88, 101, 242, 0.28); }
.tint-sky    { background-color: rgba(38, 165, 228, 0.15); border-color: rgba(38, 165, 228, 0.28); }
.tint-orange { background-color: rgba(255, 113, 57, 0.15); border-color: rgba(255, 113, 57, 0.28); }
.tint-blue   { background-color: rgba(102, 192, 244, 0.14); border-color: rgba(102, 192, 244, 0.26); }
.tint-green  { background-color: rgba(29, 185, 84, 0.15); border-color: rgba(29, 185, 84, 0.28); }
.tint-teal   { background-color: rgba(45, 212, 191, 0.14); border-color: rgba(45, 212, 191, 0.26); }
.tint-cyan   { background-color: rgba(34, 211, 238, 0.14); border-color: rgba(34, 211, 238, 0.26); }
.tint-rose   { background-color: rgba(244, 63, 94, 0.14); border-color: rgba(244, 63, 94, 0.26); }
.tint-violet { background-color: rgba(168, 85, 247, 0.15); border-color: rgba(168, 85, 247, 0.28); }
.tint-amber  { background-color: rgba(245, 158, 11, 0.14); border-color: rgba(245, 158, 11, 0.26); }
.tint-mono   { background-color: rgba(255, 255, 255, 0.08); border-color: rgba(255, 255, 255, 0.18); }

.monogram-lbl {
    font-size: 19px;
    font-weight: 800;
    color: rgba(255, 255, 255, 0.86);
    font-family: "JetBrainsMono Nerd Font", monospace;
}

.app-title {
    font-size: 15px;
    font-weight: 700;
    letter-spacing: -0.2px;
    color: #ffffff;
}

.app-desc {
    font-size: 12px;
    line-height: 1.35;
    color: rgba(255, 255, 255, 0.56);
}

.app-pkg {
    font-size: 10.5px;
    font-family: "JetBrainsMono Nerd Font", monospace;
    color: rgba(255, 255, 255, 0.38);
}

.badge-official {
    background-color: rgba(255, 255, 255, 0.075);
    color: rgba(255, 255, 255, 0.78);
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 6px;
    padding: 2px 7px;
    font-size: 10px;
    font-weight: 700;
    font-family: "JetBrainsMono Nerd Font", monospace;
}

.badge-aur {
    background-color: rgba(56, 189, 248, 0.12);
    color: #7dd3fc;
    border: 1px solid rgba(56, 189, 248, 0.22);
    border-radius: 6px;
    padding: 2px 7px;
    font-size: 10px;
    font-weight: 700;
    font-family: "JetBrainsMono Nerd Font", monospace;
}

.badge-installed {
    background-color: rgba(52, 211, 153, 0.12);
    color: #6ee7b7;
    border: 1px solid rgba(52, 211, 153, 0.22);
    border-radius: 7px;
    padding: 3px 8px;
    font-size: 10.5px;
    font-weight: 700;
}

.btn-install {
    background-color: #ffffff;
    color: #08090c;
    border: none;
    border-radius: 10px;
    padding: 6px 16px;
    font-size: 12.5px;
    font-weight: 700;
    min-height: 30px;
    box-shadow: 0 2px 8px rgba(255, 255, 255, 0.08);
    transition: all 120ms ease;
}
.btn-install:hover {
    background-color: #e5e7eb;
    box-shadow: 0 4px 12px rgba(255, 255, 255, 0.14);
}
.btn-install:disabled {
    background-color: rgba(255, 255, 255, 0.14);
    color: rgba(255, 255, 255, 0.40);
    box-shadow: none;
}

.btn-remove {
    background-color: rgba(244, 63, 94, 0.12);
    color: #fda4af;
    border: 1px solid rgba(244, 63, 94, 0.26);
    border-radius: 10px;
    padding: 6px 14px;
    font-size: 12.5px;
    font-weight: 600;
    min-height: 30px;
    transition: all 120ms ease;
}
.btn-remove:hover {
    background-color: rgba(244, 63, 94, 0.24);
    color: #ffffff;
}

.btn-secondary {
    background-color: rgba(255, 255, 255, 0.06);
    color: rgba(255, 255, 255, 0.88);
    border: 1px solid rgba(255, 255, 255, 0.11);
    border-radius: 10px;
    padding: 6px 14px;
    font-size: 12.5px;
    font-weight: 600;
    min-height: 30px;
    transition: all 120ms ease;
}
.btn-secondary:hover {
    background-color: rgba(255, 255, 255, 0.13);
    color: #ffffff;
}

.list-row-card {
    background: linear-gradient(180deg, #13161e 0%, #101219 100%);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 14px;
    padding: 12px 16px;
    transition: border-color 140ms ease, background-color 140ms ease;
}
.list-row-card:hover {
    background: #171b26;
    border-color: rgba(255, 255, 255, 0.18);
}

.op-drawer {
    background-color: rgba(16, 18, 25, 0.98);
    border-top: 1px solid rgba(255, 255, 255, 0.12);
    padding: 12px 24px;
}

.op-log {
    background-color: #07080b;
    color: #cbd5e1;
    font-family: "JetBrainsMono Nerd Font", monospace;
    font-size: 11.5px;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 8px;
}

.preview-pill {
    background-color: rgba(251, 191, 36, 0.13);
    color: #fde68a;
    border: 1px solid rgba(251, 191, 36, 0.28);
    border-radius: 8px;
    padding: 3px 9px;
    font-size: 11px;
    font-weight: 600;
}

progressbar trough {
    background-color: rgba(255, 255, 255, 0.08);
    border-radius: 999px;
    min-height: 6px;
}
progressbar progress {
    background-color: #ffffff;
    border-radius: 999px;
    min-height: 6px;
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


def make_icon_widget(
    pkg: str,
    display_name: str,
    icon_key: str,
    icon_theme: Gtk.IconTheme,
    desktop_icons: dict[str, str],
    size: int = 36,
    tint_cls: str = "",
) -> Gtk.Widget:
    """Create a sleek rounded icon tile using bundled icon -> system icon theme -> monogram fallback."""
    tile = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
    tile.add_css_class("icon-tile")
    if tint_cls:
        tile.add_css_class(tint_cls)
    tile.set_size_request(56, 56)
    tile.set_halign(Gtk.Align.START)
    tile.set_valign(Gtk.Align.START)
    tile.set_hexpand(False)
    tile.set_vexpand(False)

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

    # 3. Clean monochrome monogram fallback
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
        out = subprocess.check_output(
            ["pacman", "-Qei"], text=True, stderr=subprocess.DEVNULL, env={**os.environ, "LC_ALL": "C"}
        )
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
                "tint": a.get("tint", ""),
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
                        "tint": "",
                        "desktop": "",
                        "score": exact + 150,
                    })
                    seen.add(pkg)
                i += 2
            else:
                i += 1
    except Exception:
        pass

    # 3. AUR RPC v5 search
    try:
        url = "https://aur.archlinux.org/rpc/v5/search/" + urllib.parse.quote(q)
        req = urllib.request.Request(url, headers={"User-Agent": "ChorOS-Store/1.1"})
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
                "tint": "",
                "desktop": "",
                "score": bonus + min(100, int(pop * 20)) + min(80, votes // 2),
            })
            seen.add(pkg)
    except Exception:
        pass

    results.sort(key=lambda x: -x.get("score", 0))
    return results[:60]


def load_all_repo_packages() -> list[dict]:
    """Load all packages from all enabled pacman repos sorted strictly A -> Z (takes ~180 ms)."""
    items = []
    seen = set()
    try:
        out = subprocess.check_output(
            ["pacman", "-Ss", ""],
            text=True,
            stderr=subprocess.DEVNULL,
            env={**os.environ, "LC_ALL": "C"},
        )
        lines = out.splitlines()
        i = 0
        while i < len(lines):
            hdr = lines[i]
            if not hdr.startswith(" ") and "/" in hdr:
                parts = hdr.split()
                repo, pkg = parts[0].split("/", 1)
                ver = parts[1] if len(parts) > 1 else ""
                desc = lines[i + 1].strip() if (i + 1 < len(lines) and lines[i + 1].startswith(" ")) else ""
                if pkg not in seen:
                    feat = FEATURED_BY_PKG.get(pkg)
                    repo_norm = "choros" if repo == "choros" else ("cachyos" if "cachyos" in repo else repo)
                    repo_label = "ChorOS" if repo == "choros" else ("CachyOS" if "cachyos" in repo else repo)
                    items.append({
                        "pkg": pkg,
                        "name": feat["name"] if feat else pkg,
                        "version": ver,
                        "repo": repo_label,
                        "repo_key": repo_norm,
                        "desc": feat["desc_ru"] if feat else desc,
                        "desc_en": feat["desc_en"] if feat else desc,
                        "votes": None,
                        "icon": feat["icon"] if feat else "",
                        "tint": feat.get("tint", "") if feat else "",
                        "desktop": feat.get("desktop", "") if feat else "",
                    })
                    seen.add(pkg)
                i += 2
            else:
                i += 1
    except Exception:
        pass

    # Include curated AUR featured apps in the A-Z catalog too so users can find them there
    for a in FEATURED_APPS:
        if a["pkg"] not in seen:
            items.append({
                "pkg": a["pkg"],
                "name": a["name"],
                "version": "",
                "repo": a["repo"],
                "repo_key": "aur" if a["repo"] == "AUR" else "extra",
                "desc": a["desc_ru"],
                "desc_en": a["desc_en"],
                "votes": None,
                "icon": a["icon"],
                "tint": a.get("tint", ""),
                "desktop": a.get("desktop", ""),
            })
            seen.add(a["pkg"])

    items.sort(key=lambda x: x["pkg"].lower())
    return items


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
        self.current_cat = "useful"
        self.az_letter = "ALL"
        self.az_repo = "all"
        self.az_limit = 60
        self._all_pkgs_cache: list[dict] | None = None
        self._all_pkgs_loading = False
        self._az_filtered: list[dict] = []
        self._az_filter_timer_id = 0
        self.active_proc: subprocess.Popen | None = None
        self.busy = False
        self._search_timer_id = 0
        self._search_seq = 0
        self._updates_list: list[tuple[str, str, str, str]] = []
        self._explicit_cache: list[tuple[str, str, str]] = []

        self.set_title(self.t("app_name"))
        self.set_default_size(1140, 740)
        self.set_size_request(860, 560)

        # Keyboard shortcuts: Ctrl+K / Ctrl+F focuses search, Escape clears search
        key_ctrl = Gtk.EventControllerKey()
        key_ctrl.connect("key-pressed", self._on_key_pressed)
        self.add_controller(key_ctrl)

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)

        # === TOP HEADER BAR (clamped so elements never stretch across ultrawide displays) ===
        topbar_wrap = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        topbar_wrap.add_css_class("topbar")
        topbar_clamp = Adw.Clamp()
        topbar_clamp.set_maximum_size(1200)
        topbar_clamp.set_tightening_threshold(900)

        topbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=18)

        # Brand
        brand = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        brand.add_css_class("brand-pill")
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
        bt2 = Gtk.Label(label="pacman · AUR", xalign=0)
        bt2.add_css_class("brand-sub")
        btxt.append(bt1)
        btxt.append(bt2)
        brand.append(btxt)
        topbar.append(brand)

        # Centered bounded Search Entry
        search_clamp = Adw.Clamp()
        search_clamp.set_maximum_size(460)
        search_clamp.set_hexpand(True)
        search_clamp.set_valign(Gtk.Align.CENTER)
        self.search_entry = Gtk.SearchEntry()
        self.search_entry.add_css_class("search-box")
        self.search_entry.set_placeholder_text(self.t("search_placeholder"))
        self.search_entry.connect("search-changed", self.on_search_changed)
        search_clamp.set_child(self.search_entry)
        topbar.append(search_clamp)

        if self.dry_run:
            prev_lbl = Gtk.Label(label=self.t("preview_badge"))
            prev_lbl.add_css_class("preview-pill")
            prev_lbl.set_valign(Gtk.Align.CENTER)
            topbar.append(prev_lbl)

        # Segmented Navigation Pills
        nav_track = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=2)
        nav_track.add_css_class("nav-track")
        nav_track.set_valign(Gtk.Align.CENTER)
        self.tab_btns: dict[str, Gtk.Button] = {}
        for tid, key in (("explore", "tab_explore"), ("installed", "tab_installed"), ("updates", "tab_updates")):
            b = Gtk.Button(label=self.t(key))
            b.add_css_class("nav-pill")
            b.connect("clicked", lambda _btn, t_id=tid: self.switch_tab(t_id))
            nav_track.append(b)
            self.tab_btns[tid] = b
        topbar.append(nav_track)

        topbar_clamp.set_child(topbar)
        topbar_wrap.append(topbar_clamp)
        root.append(topbar_wrap)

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

        # === BOTTOM OPERATION DRAWER (clamped width) ===
        self.op_drawer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.op_drawer.add_css_class("op-drawer")
        self.op_drawer.set_visible(False)

        op_clamp = Adw.Clamp()
        op_clamp.set_maximum_size(1200)
        op_inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)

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
        op_inner.append(op_row)

        self.op_progress = Gtk.ProgressBar()
        op_inner.append(self.op_progress)

        self.log_scroll = Gtk.ScrolledWindow()
        self.log_scroll.set_min_content_height(150)
        self.log_scroll.set_max_content_height(200)
        self.log_scroll.set_visible(False)
        self.log_view = Gtk.TextView()
        self.log_view.set_editable(False)
        self.log_view.set_cursor_visible(False)
        self.log_view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.log_view.add_css_class("op-log")
        self.log_buf = self.log_view.get_buffer()
        self.log_scroll.set_child(self.log_view)
        op_inner.append(self.log_scroll)

        op_clamp.set_child(op_inner)
        self.op_drawer.append(op_clamp)
        root.append(self.op_drawer)
        self.set_content(root)

        self.refresh_installed_state()
        self.switch_tab("explore")
        threading.Thread(target=self._bg_check_updates, daemon=True).start()

    def _on_key_pressed(self, _ctrl, keyval, _keycode, state):
        ctrl = bool(state & Gdk.ModifierType.CONTROL_MASK)
        if ctrl and keyval in (Gdk.KEY_k, Gdk.KEY_K, Gdk.KEY_f, Gdk.KEY_F):
            self.search_entry.grab_focus()
            return True
        if keyval == Gdk.KEY_Escape and self.search_entry.get_text().strip():
            self.search_entry.set_text("")
            return True
        return False

    def t(self, key: str) -> str:
        return STRINGS.get(self.lang, STRINGS["en"])[key]

    def _wrap_page(self, content: Gtk.Widget) -> Gtk.ScrolledWindow:
        """Scrollable clamped container that prevents cards from stretching horizontally or vertically."""
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        clamp = Adw.Clamp()
        clamp.set_maximum_size(1200)
        clamp.set_tightening_threshold(900)
        clamp.set_valign(Gtk.Align.START)
        clamp.set_child(content)
        scroll.set_child(clamp)
        return scroll

    def _build_explore_page(self) -> Gtk.Widget:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        box.set_valign(Gtk.Align.START)
        box.set_margin_top(22)
        box.set_margin_bottom(28)
        box.set_margin_start(24)
        box.set_margin_end(24)

        hero = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        hero.add_css_class("hero-card")
        hero.set_valign(Gtk.Align.START)

        hk = Gtk.Label(label=self.t("hero_kicker"), xalign=0)
        hk.add_css_class("hero-kicker")
        ht = Gtk.Label(label=self.t("hero_title"), xalign=0)
        ht.add_css_class("hero-title")
        hs = Gtk.Label(label=self.t("hero_sub"), xalign=0, wrap=True)
        hs.add_css_class("hero-sub")
        hero.append(hk)
        hero.append(ht)
        hero.append(hs)

        # Category filter pills ("Полезное" = curated showcase; "Все (A–Z)" = full catalog A-Z)
        cat_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        cat_row.set_margin_top(10)
        self.cat_btns: dict[str, Gtk.Button] = {}
        for cid, key in (
            ("useful", "cat_useful"),
            ("all_az", "cat_all"),
            ("games", "cat_games"),
            ("social", "cat_social"),
            ("vpn", "cat_vpn"),
            ("tools", "cat_tools"),
        ):
            b = Gtk.Button(label=self.t(key))
            b.add_css_class("cat-pill")
            b.connect("clicked", lambda _btn, c=cid: self.set_category(c))
            cat_row.append(b)
            self.cat_btns[cid] = b
        hero.append(cat_row)
        box.append(hero)

        # A-Z Filter Panel (shown when "Все (A–Z)" is active)
        self.az_filter_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.az_filter_box.add_css_class("az-bar-card")
        self.az_filter_box.set_visible(False)

        az_top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        repo_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        repo_row.set_valign(Gtk.Align.CENTER)
        self.az_repo_btns: dict[str, Gtk.Button] = {}
        for rk, rlbl in (
            ("all", self.t("az_repo_all")),
            ("choros", "ChorOS"),
            ("cachyos", "CachyOS"),
            ("extra", "extra"),
            ("core", "core"),
            ("multilib", "multilib"),
            ("installed", self.t("az_repo_installed")),
            ("not_installed", self.t("az_repo_not_installed")),
        ):
            rb = Gtk.Button(label=rlbl)
            rb.add_css_class("repo-pill")
            if rk == "all":
                rb.add_css_class("active")
            rb.connect("clicked", lambda _b, k=rk: self.set_az_repo(k))
            repo_row.append(rb)
            self.az_repo_btns[rk] = rb
        az_top.append(repo_row)

        self.az_search_entry = Gtk.SearchEntry()
        self.az_search_entry.add_css_class("search-box")
        self.az_search_entry.set_placeholder_text(self.t("az_filter_placeholder"))
        self.az_search_entry.set_hexpand(True)
        self.az_search_entry.set_valign(Gtk.Align.CENTER)
        self.az_search_entry.connect("search-changed", self.on_az_filter_changed)
        az_top.append(self.az_search_entry)
        self.az_filter_box.append(az_top)

        # Alphabet A-Z strip (wrapped nicely inside a FlowBox)
        alpha_flow = Gtk.FlowBox()
        alpha_flow.set_selection_mode(Gtk.SelectionMode.NONE)
        alpha_flow.set_halign(Gtk.Align.START)
        alpha_flow.set_valign(Gtk.Align.START)
        alpha_flow.set_max_children_per_line(28)
        alpha_flow.set_column_spacing(4)
        alpha_flow.set_row_spacing(4)
        self.az_letter_btns: dict[str, Gtk.Button] = {}
        letters = [("ALL", "Все" if self.lang == "ru" else "All"), ("0-9", "0–9")] + [(chr(c), chr(c)) for c in range(ord("A"), ord("Z") + 1)]
        for lk, llbl in letters:
            lb = Gtk.Button(label=llbl)
            lb.add_css_class("az-letter")
            if lk == "ALL":
                lb.add_css_class("active")
            lb.connect("clicked", lambda _b, k=lk: self.set_az_letter(k))
            alpha_flow.append(lb)
            self.az_letter_btns[lk] = lb
        self.az_filter_box.append(alpha_flow)
        box.append(self.az_filter_box)

        sec_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        self.az_spinner = Gtk.Spinner()
        self.lbl_explore_sec = Gtk.Label(label=self.t("section_featured").upper(), xalign=0)
        self.lbl_explore_sec.add_css_class("section-lbl")
        sec_row.append(self.az_spinner)
        sec_row.append(self.lbl_explore_sec)
        box.append(sec_row)

        # FlowBox pinned to START both vertically and horizontally so 1-2 cards NEVER stretch across the window!
        self.explore_flow = Gtk.FlowBox()
        self.explore_flow.set_selection_mode(Gtk.SelectionMode.NONE)
        self.explore_flow.set_homogeneous(True)
        self.explore_flow.set_valign(Gtk.Align.START)
        self.explore_flow.set_halign(Gtk.Align.START)
        self.explore_flow.set_vexpand(False)
        self.explore_flow.set_min_children_per_line(1)
        self.explore_flow.set_max_children_per_line(3)
        self.explore_flow.set_column_spacing(14)
        self.explore_flow.set_row_spacing(14)
        box.append(self.explore_flow)

        self.btn_az_more = Gtk.Button(label=self.t("az_load_more"))
        self.btn_az_more.add_css_class("btn-secondary")
        self.btn_az_more.set_halign(Gtk.Align.CENTER)
        self.btn_az_more.set_margin_top(6)
        self.btn_az_more.set_visible(False)
        self.btn_az_more.connect("clicked", self.on_az_load_more)
        box.append(self.btn_az_more)

        return self._wrap_page(box)

    def _build_search_page(self) -> Gtk.Widget:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        box.set_valign(Gtk.Align.START)
        box.set_margin_top(22)
        box.set_margin_bottom(28)
        box.set_margin_start(24)
        box.set_margin_end(24)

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
        self.search_flow.set_valign(Gtk.Align.START)
        self.search_flow.set_halign(Gtk.Align.START)
        self.search_flow.set_vexpand(False)
        self.search_flow.set_min_children_per_line(1)
        self.search_flow.set_max_children_per_line(3)
        self.search_flow.set_column_spacing(14)
        self.search_flow.set_row_spacing(14)
        box.append(self.search_flow)

        self.lbl_no_results = Gtk.Label(label=self.t("no_results"))
        self.lbl_no_results.add_css_class("hero-sub")
        self.lbl_no_results.set_margin_top(28)
        self.lbl_no_results.set_visible(False)
        box.append(self.lbl_no_results)

        return self._wrap_page(box)

    def _build_installed_page(self) -> Gtk.Widget:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        box.set_valign(Gtk.Align.START)
        box.set_margin_top(22)
        box.set_margin_bottom(28)
        box.set_margin_start(24)
        box.set_margin_end(24)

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
        self.installed_list.set_valign(Gtk.Align.START)
        box.append(self.installed_list)

        return self._wrap_page(box)

    def _build_updates_page(self) -> Gtk.Widget:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        box.set_valign(Gtk.Align.START)
        box.set_margin_top(22)
        box.set_margin_bottom(28)
        box.set_margin_start(24)
        box.set_margin_end(24)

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
        self.updates_list_box.set_valign(Gtk.Align.START)
        box.append(self.updates_list_box)

        return self._wrap_page(box)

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
        card.set_valign(Gtk.Align.START)
        card.set_halign(Gtk.Align.START)
        card.set_hexpand(False)
        card.set_vexpand(False)
        card.set_size_request(362, 138)

        # Left: crisp brand-tinted icon tile
        icon_w = make_icon_widget(
            pkg, name, item.get("icon", ""), self.icon_theme, self.desktop_icons,
            size=34, tint_cls=item.get("tint", "")
        )
        card.append(icon_w)

        # Right: title + badge + description + Install/Remove button cleanly underneath
        col = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        col.set_hexpand(True)
        col.set_valign(Gtk.Align.FILL)

        top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        lbl_name = Gtk.Label(label=name, xalign=0)
        lbl_name.add_css_class("app-title")
        lbl_name.set_ellipsize(Pango.EllipsizeMode.END)
        lbl_name.set_max_width_chars(18)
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
            lbl_desc.set_max_width_chars(32)
            lbl_desc.set_ellipsize(Pango.EllipsizeMode.END)
            col.append(lbl_desc)

        if name.lower() != pkg.lower() or item.get("version"):
            sub_txt = pkg if not item.get("version") else f"{pkg} · {item['version']}"
            lbl_pkg = Gtk.Label(label=sub_txt, xalign=0)
            lbl_pkg.add_css_class("app-pkg")
            lbl_pkg.set_max_width_chars(30)
            lbl_pkg.set_ellipsize(Pango.EllipsizeMode.END)
            col.append(lbl_pkg)

        # Action row directly under title/description (no awkward vertical stretch)
        act = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        act.set_margin_top(8)
        act.set_valign(Gtk.Align.END)
        act.set_vexpand(True)

        if is_inst:
            b_rem = Gtk.Button(label=self.t("remove"))
            b_rem.add_css_class("btn-remove")
            b_rem.set_sensitive(not self.busy)
            b_rem.connect("clicked", lambda _b, p=pkg: self.run_package_op("remove", p))
            act.append(b_rem)

            df_name = item.get("desktop") or ""
            df_path = (Path("/usr/share/applications") / df_name) if df_name else self.desktop_files.get(
                re.sub(r"(-bin|-git|-desktop|-launcher)$", "", pkg.lower())
            )
            if df_path and df_path.is_file():
                b_open = Gtk.Button(label=self.t("open"))
                b_open.add_css_class("btn-secondary")
                b_open.connect("clicked", lambda _b, d=df_path: self.launch_desktop(d))
                act.append(b_open)

            inst_b = Gtk.Label(label="✓")
            inst_b.set_tooltip_text(self.t("installed_badge"))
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
        is_az = cat == "all_az"
        self.az_filter_box.set_visible(is_az)
        if is_az:
            self.az_limit = 60
            if self._all_pkgs_cache is None:
                self._load_all_pkgs_async()
                return
        self._render_explore()

    def _load_all_pkgs_async(self):
        if self._all_pkgs_loading:
            return
        self._all_pkgs_loading = True
        self._clear_container(self.explore_flow)
        self.btn_az_more.set_visible(False)
        self.az_spinner.start()
        self.lbl_explore_sec.set_label(self.t("az_loading").upper())

        def worker():
            pkgs = load_all_repo_packages()
            GLib.idle_add(self._on_all_pkgs_loaded, pkgs)

        threading.Thread(target=worker, daemon=True).start()

    def _on_all_pkgs_loaded(self, pkgs: list[dict]):
        self._all_pkgs_loading = False
        self._all_pkgs_cache = pkgs
        self.az_spinner.stop()
        if self.current_cat == "all_az":
            self._render_explore()

    def set_az_letter(self, letter: str):
        self.az_letter = letter
        self.az_limit = 60
        for lk, b in self.az_letter_btns.items():
            if lk == letter:
                b.add_css_class("active")
            else:
                b.remove_css_class("active")
        if self.current_cat == "all_az":
            self._render_explore()

    def set_az_repo(self, repo_key: str):
        self.az_repo = repo_key
        self.az_limit = 60
        for rk, b in self.az_repo_btns.items():
            if rk == repo_key:
                b.add_css_class("active")
            else:
                b.remove_css_class("active")
        if self.current_cat == "all_az":
            self._render_explore()

    def on_az_filter_changed(self, _entry):
        if self._az_filter_timer_id:
            GLib.source_remove(self._az_filter_timer_id)
        self._az_filter_timer_id = GLib.timeout_add(160, self._apply_az_text_filter)

    def _apply_az_text_filter(self) -> bool:
        self._az_filter_timer_id = 0
        self.az_limit = 60
        if self.current_cat == "all_az":
            self._render_explore()
        return False

    def on_az_load_more(self, _btn):
        if self.current_cat != "all_az":
            return
        prev = self.az_limit
        self.az_limit += 60
        batch = self._az_filtered[prev : self.az_limit]
        for item in batch:
            self.explore_flow.append(self._make_app_card(item))
        total = len(self._az_filtered)
        shown = min(self.az_limit, total)
        self.lbl_explore_sec.set_label(self.t("az_showing").format(shown=shown, total=total))
        self.btn_az_more.set_visible(shown < total)

    def _render_explore(self):
        self._clear_container(self.explore_flow)
        if self.current_cat == "all_az":
            if self._all_pkgs_cache is None:
                self._load_all_pkgs_async()
                return
            flt = self.az_search_entry.get_text().strip().lower()
            letter = self.az_letter
            rk = self.az_repo
            matched = []
            for it in self._all_pkgs_cache:
                p_low = it["pkg"].lower()
                if letter != "ALL":
                    if letter == "0-9":
                        if not (p_low and p_low[0].isdigit()):
                            continue
                    else:
                        if not p_low.startswith(letter.lower()):
                            continue
                if rk == "installed":
                    if it["pkg"] not in self.installed:
                        continue
                elif rk == "not_installed":
                    if it["pkg"] in self.installed:
                        continue
                elif rk != "all":
                    if it.get("repo_key") != rk:
                        continue
                if flt:
                    if flt not in p_low and flt not in it.get("desc", "").lower() and flt not in it.get("name", "").lower():
                        continue
                matched.append(it)

            self._az_filtered = matched
            total = len(matched)
            batch = matched[: self.az_limit]
            for item in batch:
                self.explore_flow.append(self._make_app_card(item))
            self.lbl_explore_sec.set_label(self.t("az_showing").format(shown=len(batch), total=total))
            self.btn_az_more.set_visible(len(batch) < total)
            return

        self.btn_az_more.set_visible(False)
        shown = 0
        for app in FEATURED_APPS:
            if self.current_cat != "useful" and app["cat"] != self.current_cat:
                continue
            shown += 1
            item = {
                "pkg": app["pkg"],
                "name": app["name"],
                "repo": app["repo"],
                "desc": app["desc_ru"],
                "desc_en": app["desc_en"],
                "icon": app["icon"],
                "tint": app.get("tint", ""),
                "desktop": app.get("desktop", ""),
                "votes": None,
                "version": self.installed.get(app["pkg"], ""),
            }
            self.explore_flow.append(self._make_app_card(item))
        cat_lbl = self.cat_btns[self.current_cat].get_label() if self.current_cat in self.cat_btns else self.t("cat_useful")
        self.lbl_explore_sec.set_label(f"{cat_lbl.upper()} · {shown}")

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
            tint = feat.get("tint", "") if feat else ""
            disp = feat["name"] if feat else pkg
            row.append(make_icon_widget(pkg, disp, icon_key, self.icon_theme, self.desktop_icons, size=30, tint_cls=tint))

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
            row.append(
                make_icon_widget(
                    pkg,
                    feat["name"] if feat else pkg,
                    feat["icon"] if feat else "",
                    self.icon_theme,
                    self.desktop_icons,
                    size=28,
                    tint_cls=feat.get("tint", "") if feat else "",
                )
            )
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
        self.btn_update_all.set_sensitive(False)
        if self.current_tab == "installed":
            self._render_installed()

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
                # Authenticate once up front via our GTK4 dialog so cancel/wrong password fails cleanly
                auth = subprocess.run(
                    ["sudo", "-A", "-v"],
                    env=env,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE,
                    text=True,
                )
                if auth.returncode != 0:
                    if auth.stderr:
                        GLib.idle_add(self._append_log, auth.stderr)
                    GLib.idle_add(self._on_op_finished, action, pkg, -2)
                    return

            has_yay = bool(shutil.which("yay"))
            if has_yay:
                base = [
                    "yay",
                    "--noconfirm",
                    "--sudoloop",
                    "--answerdiff=None",
                    "--answerclean=None",
                    "--answeredit=None",
                    "--answerupgrade=None",
                ]
                if askpass:
                    base += ["--sudoflags", "-A"]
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
                    start_new_session=True,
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
        self.btn_update_all.set_sensitive(True)
        self.op_progress.set_fraction(1.0 if rc == 0 else 0.0)
        if rc == 0:
            if action == "install":
                self.op_label.set_label(self.t("done_install").format(pkg=pkg))
            elif action == "remove":
                self.op_label.set_label(self.t("done_remove").format(pkg=pkg))
            else:
                self.op_label.set_label(self.t("done_update"))
        elif rc == -2:
            self.op_label.set_label(self.t("err_auth"))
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
                os.killpg(os.getpgid(self.active_proc.pid), signal.SIGTERM)
            except Exception:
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
