#!/usr/bin/env python3
import os
import sys
import json
import shutil
import subprocess
from pathlib import Path
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QFont, QPixmap, QIcon
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QStackedWidget, QFrame, QLineEdit, QComboBox,
    QProgressBar, QTextEdit, QMessageBox, QScrollArea, QSizePolicy
)

ASSETS_DIR = Path("/usr/share/choros/installer")

QSS = """
QMainWindow, QWidget#root {
    background-color: #0b0f1a;
    color: #e2e8f0;
    font-family: "Inter", "Noto Sans", sans-serif;
    font-size: 13px;
}
QFrame#sidebar {
    background-color: #0f1422;
    border-right: 1px solid #1e293b;
}
QFrame#footer {
    background-color: #0f1422;
    border-top: 1px solid #1e293b;
}
QFrame#panel {
    background-color: #131826;
}
QLabel#brandTitle {
    font-size: 20px;
    font-weight: 800;
    color: #00f5d4;
}
QLabel#brandSub {
    font-size: 11px;
    color: #94a3b8;
}
QLabel#stepTitle {
    font-size: 20px;
    font-weight: 700;
    color: #f8fafc;
}
QLabel#stepSub {
    font-size: 12px;
    color: #94a3b8;
}
QLabel#sectionLabel {
    font-size: 11px;
    font-weight: 700;
    color: #38bdf8;
    letter-spacing: 1px;
}
QPushButton#navBtn {
    text-align: left;
    padding: 10px 14px;
    border-radius: 10px;
    border: 1px solid transparent;
    background-color: transparent;
    color: #94a3b8;
    font-weight: 500;
}
QPushButton#navBtn:hover {
    background-color: #172033;
    color: #e2e8f0;
}
QPushButton#navBtn[active="true"] {
    background-color: #15263d;
    border: 1px solid #00d4ff;
    color: #00f5d4;
    font-weight: 700;
}
QPushButton#navBtn[done="true"] {
    color: #cbd5e1;
}
QPushButton#card {
    text-align: left;
    padding: 12px 14px;
    border-radius: 12px;
    background-color: #182034;
    border: 1px solid #26334f;
    color: #e2e8f0;
}
QPushButton#card:hover {
    background-color: #1e2942;
    border-color: #38bdf8;
}
QPushButton#card[selected="true"] {
    background-color: #162942;
    border: 2px solid #00f5d4;
    color: #ffffff;
}
QPushButton#primaryBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00c9b7, stop:0.55 #2b8cff, stop:1 #8b5cf6);
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 9px 20px;
    font-weight: 700;
}
QPushButton#primaryBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00e5d0, stop:0.55 #429eff, stop:1 #9d74ff);
}
QPushButton#primaryBtn:disabled {
    background: #1e293b;
    color: #64748b;
}
QPushButton#secondaryBtn {
    background-color: #1b2438;
    color: #e2e8f0;
    border: 1px solid #2d3c5c;
    border-radius: 10px;
    padding: 9px 18px;
    font-weight: 600;
}
QPushButton#secondaryBtn:hover {
    background-color: #24314d;
    border-color: #38bdf8;
}
QPushButton#secondaryBtn:disabled {
    color: #475569;
    border-color: #1e293b;
}
QFrame#infoBox {
    background-color: #172034;
    border: 1px solid #26334f;
    border-radius: 12px;
    padding: 10px;
}
QFrame#accentBox {
    background-color: #112636;
    border: 1px solid #0ea5e9;
    border-radius: 12px;
}
QLineEdit, QComboBox {
    background-color: #0b0f1a;
    color: #f8fafc;
    border: 1px solid #2a3959;
    border-radius: 10px;
    padding: 8px 12px;
    font-size: 13px;
}
QLineEdit:focus, QComboBox:focus {
    border-color: #00f5d4;
}
QComboBox QAbstractItemView {
    background-color: #0f1422;
    color: #f1f5f9;
    selection-background-color: #1d3557;
    selection-color: #00f5d4;
}
QProgressBar {
    background-color: #0b0f1a;
    border: 1px solid #26334f;
    border-radius: 8px;
    height: 16px;
    text-align: center;
    color: #ffffff;
    font-weight: 700;
}
QProgressBar::chunk {
    border-radius: 7px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00f5d4, stop:0.5 #2ea8ff, stop:1 #8a5cff);
}
QTextEdit#logView {
    background-color: #090c14;
    color: #94a3b8;
    border: 1px solid #1e293b;
    border-radius: 10px;
    font-family: "JetBrainsMono Nerd Font", monospace;
    font-size: 11px;
    padding: 8px;
}
QScrollArea {
    border: none;
    background: transparent;
}
"""

BROWSERS = [
    ("astra-browser-bin", "Astra Browser", "По умолчанию · AdBlock + низкое ОЗУ", "browsers/astra-browser.png",
     "Основной браузер ChorOS от TheLol1k: встроенный AdBlock, оптимизация ОЗУ и тёмный космический стиль."),
    ("astra-lite-bin", "Astra Lite", "Ультралёгкий · Тема Luna", "browsers/astra-lite.png",
     "Облегчённая версия Astra с минимальным потреблением памяти для максимальной скорости."),
    ("floria-bin", "Floria Browser", "Наборы вкладок · BellienSystem", "browsers/floria.png",
     "Браузер от BellienSystem с запоминанием открытых вкладок в наборы для работы, учёбы и игр."),
    ("firefox", "Mozilla Firefox", "Классика · Arch extra", "browsers/firefox.svg",
     "Классический открытый браузер из официальных репозиториев Arch Linux с поддержкой всех расширений."),
]

DES = [
    ("kde", "KDE Plasma", "Современный, гибкий, привычный после Windows (SDDM)",
     ["plasma-meta", "sddm", "konsole", "kde-gtk-config", "breeze-gtk"]),
    ("hyprland", "Hyprland + Noctalia", "Тайлинговый Wayland с Noctalia Shell и 10 столами",
     ["hyprland", "choros-hyprland", "xdg-desktop-portal-hyprland", "polkit-kde-agent", "swaybg", "grim", "slurp", "wl-clipboard", "wofi", "sddm"]),
    ("gnome", "GNOME", "Минималистичный и плавный интерфейс (GDM)",
     ["gnome", "gnome-tweaks", "gdm"]),
    ("xfce", "Xfce", "Классический, максимально лёгкий и быстрый (SDDM)",
     ["xfce4", "xfce4-goodies", "sddm"]),
]

GPUS = [
    ("nvidia", "NVIDIA (RTX / GTX)", "nvidia-open-dkms + Vulkan + Wayland modeset",
     ["nvidia-open-dkms", "nvidia-utils", "lib32-nvidia-utils", "nvidia-settings"]),
    ("amd", "AMD Radeon", "Mesa + Vulkan RADV + lib32",
     ["mesa", "lib32-mesa", "vulkan-radeon", "lib32-vulkan-radeon", "xf86-video-amdgpu"]),
    ("intel", "Intel / Виртуальная машина", "Mesa + Vulkan Intel (универсальный)",
     ["mesa", "lib32-mesa", "vulkan-intel", "lib32-vulkan-intel"]),
]

OPTIONAL_APPS = [
    ("discord", "Discord", ["discord"], True),
    ("telegram", "Telegram", ["telegram-desktop"], True),
    ("steam", "Steam", ["steam", "gamemode", "lib32-gamemode", "mangohud"], True),
    ("spotify", "Spotify", ["spotify-launcher"], False),
]

BASE_PACKAGES = [
    "base", "base-devel", "linux-cachyos", "linux-cachyos-headers", "linux-firmware",
    "amd-ucode", "intel-ucode", "cachyos-keyring", "cachyos-mirrorlist",
    "cachyos-v3-mirrorlist", "cachyos-settings", "ananicy-cpp", "yay",
    "limine", "efibootmgr", "choros-branding", "choros-wallpapers",
    "choros-limine-theme", "choros-settings",
    "networkmanager", "bluez", "bluez-utils", "wireless-regdb",
    "pipewire", "pipewire-alsa", "pipewire-pulse", "pipewire-jack", "wireplumber",
    "sof-firmware", "cups", "btrfs-progs", "ntfs-3g", "exfatprogs", "dosfstools",
    "os-prober", "gvfs", "udisks2",
    "alacritty", "libnotify", "python", "mousepad", "kcalc", "kolourpaint",
    "dolphin", "gparted", "gwenview", "vlc", "ark", "okular", "spectacle",
    "7zip", "unrar", "unzip", "zip", "fastfetch", "btop", "git", "curl", "wget",
    "sudo", "xdg-user-dirs", "noto-fonts", "noto-fonts-cjk", "noto-fonts-emoji",
    "ttf-jetbrains-mono-nerd", "ttf-dejavu", "ttf-liberation", "inter-font"
]


def detect_disks():
    try:
        out = subprocess.check_output(
            ["lsblk", "-J", "-d", "-o", "NAME,SIZE,MODEL,TYPE"],
            text=True, stderr=subprocess.DEVNULL
        )
        data = json.loads(out)
        disks = []
        for d in data.get("blockdevices", []):
            if d.get("type") == "disk" and not d["name"].startswith(("loop", "sr", "zram")):
                model = (d.get("model") or "Disk").strip()
                disks.append((f"/dev/{d['name']}", f"/dev/{d['name']} — {d.get('size', '?')} ({model})"))
        return disks
    except Exception:
        return []


def detect_partitions():
    try:
        out = subprocess.check_output(
            ["lsblk", "-J", "-l", "-o", "NAME,SIZE,FSTYPE,PARTTYPENAME,TYPE"],
            text=True, stderr=subprocess.DEVNULL
        )
        data = json.loads(out)
        parts = []
        for p in data.get("blockdevices", []):
            if p.get("type") == "part":
                fs = p.get("fstype") or "unformatted"
                parts.append((f"/dev/{p['name']}", f"/dev/{p['name']} — {p.get('size', '?')} [{fs}]"))
        return parts
    except Exception:
        return []


def check_internet():
    return subprocess.run(
        ["curl", "-fsS", "--max-time", "4", "https://archlinux.org"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    ).returncode == 0


class InstallWorker(QThread):
    progress = pyqtSignal(int, str)
    log = pyqtSignal(str)
    finished_ok = pyqtSignal(bool, str)

    def __init__(self, cfg):
        super().__init__()
        self.cfg = cfg

    def run_cmd(self, cmd, chroot=False):
        if chroot:
            cmd = ["arch-chroot", "/mnt"] + cmd
        self.log.emit("$ " + " ".join(cmd))
        proc = subprocess.Popen(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1
        )
        for line in proc.stdout:
            self.log.emit(line.rstrip())
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"Команда завершилась с кодом {rc}: {' '.join(cmd)}")

    def run(self):
        try:
            cfg = self.cfg
            subprocess.run(["umount", "-R", "/mnt"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            # 1. Partition & Format
            self.progress.emit(10, "Подготовка и разметка диска...")
            if cfg["part_mode"] == "erase":
                disk = cfg["disk"]
                if not disk:
                    raise RuntimeError("Не выбран диск для установки.")
                sep = "p" if ("nvme" in disk or "mmcblk" in disk) else ""
                efi_part = f"{disk}{sep}1"
                root_part = f"{disk}{sep}2"

                self.run_cmd(["wipefs", "-af", disk])
                self.run_cmd(["parted", "-s", disk, "mklabel", "gpt"])
                self.run_cmd(["parted", "-s", disk, "mkpart", "EFI", "fat32", "1MiB", "513MiB"])
                self.run_cmd(["parted", "-s", disk, "set", "1", "esp", "on"])
                self.run_cmd(["parted", "-s", disk, "mkpart", "CHOROS", "btrfs", "513MiB", "100%"])
                self.run_cmd(["partprobe", disk])
                subprocess.run(["sleep", "2"])

                self.run_cmd(["mkfs.fat", "-F32", "-n", "EFI", efi_part])
                self.run_cmd(["mkfs.btrfs", "-f", "-L", "CHOROS", root_part])
            else:
                efi_part = cfg["efi_part"]
                root_part = cfg["root_part"]
                if not efi_part or not root_part:
                    raise RuntimeError("Для Dual-boot выберите существующий EFI-раздел и раздел под ChorOS.")
                self.run_cmd(["mkfs.btrfs", "-f", "-L", "CHOROS", root_part])

            # 2. Mount Btrfs subvolumes & EFI
            self.progress.emit(20, "Создание сабволюмов Btrfs и монтирование...")
            self.run_cmd(["mount", root_part, "/mnt"])
            for sv in ("@", "@home", "@cache", "@log"):
                self.run_cmd(["btrfs", "subvolume", "create", f"/mnt/{sv}"])
            self.run_cmd(["umount", "/mnt"])

            opts = "noatime,compress=zstd:1"
            self.run_cmd(["mount", "-o", f"{opts},subvol=@", root_part, "/mnt"])
            os.makedirs("/mnt/home", exist_ok=True)
            os.makedirs("/mnt/var/cache", exist_ok=True)
            os.makedirs("/mnt/var/log", exist_ok=True)
            os.makedirs("/mnt/boot/efi", exist_ok=True)
            self.run_cmd(["mount", "-o", f"{opts},subvol=@home", root_part, "/mnt/home"])
            self.run_cmd(["mount", "-o", f"{opts},subvol=@cache", root_part, "/mnt/var/cache"])
            self.run_cmd(["mount", "-o", f"{opts},subvol=@log", root_part, "/mnt/var/log"])
            self.run_cmd(["mount", efi_part, "/mnt/boot/efi"])

            # 3. Install packages via pacstrap
            self.progress.emit(35, "Установка ядра, окружения, драйверов и пакетов ChorOS...")
            pkgs = list(BASE_PACKAGES)
            pkgs.append(cfg["browser"])
            for k, _, _, p in DES:
                if k == cfg["de"]:
                    pkgs.extend(p)
            for k, _, _, p in GPUS:
                if k == cfg["gpu"]:
                    pkgs.extend(p)
            for k, _, p, _ in OPTIONAL_APPS:
                if cfg["apps"].get(k):
                    pkgs.extend(p)

            # Deduplicate preserving order
            pkgs = list(dict.fromkeys(pkgs))
            self.run_cmd(["pacstrap", "-K", "/mnt"] + pkgs)

            # 4. fstab, pacman.conf, locale, timezone, hostname
            self.progress.emit(72, "Генерация fstab, локали и параметров системы...")
            fstab = subprocess.check_output(["genfstab", "-U", "/mnt"], text=True)
            Path("/mnt/etc/fstab").write_text(fstab)
            shutil.copy2("/etc/pacman.conf", "/mnt/etc/pacman.conf")

            Path("/mnt/etc/hostname").write_text(cfg["hostname"] + "\n")
            Path("/mnt/etc/hosts").write_text(
                f"127.0.0.1 localhost\n::1 localhost\n127.0.1.1 {cfg['hostname']}.localdomain {cfg['hostname']}\n"
            )
            Path("/mnt/etc/locale.gen").write_text("en_US.UTF-8 UTF-8\nru_RU.UTF-8 UTF-8\n")
            locale = "ru_RU.UTF-8" if cfg["lang"] == "ru" else "en_US.UTF-8"
            Path("/mnt/etc/locale.conf").write_text(f"LANG={locale}\n")
            self.run_cmd(["locale-gen"], chroot=True)
            self.run_cmd(["ln", "-sf", "/usr/share/zoneinfo/Europe/Moscow", "/etc/localtime"], chroot=True)
            self.run_cmd(["hwclock", "--systohc"], chroot=True)

            # 5. Create user & sudoers
            self.progress.emit(82, f"Создание пользователя {cfg['username']}...")
            user = cfg["username"]
            pwd = cfg["password"]
            self.run_cmd(["useradd", "-m", "-G", "wheel,audio,video,optical,storage", "-s", "/usr/bin/bash", user], chroot=True)
            p = subprocess.Popen(["arch-chroot", "/mnt", "chpasswd"], stdin=subprocess.PIPE, text=True)
            p.communicate(f"{user}:{pwd}\nroot:{pwd}\n")
            Path("/mnt/etc/sudoers.d/10-wheel").write_text("%wheel ALL=(ALL:ALL) ALL\n")
            os.chmod("/mnt/etc/sudoers.d/10-wheel", 0o440)

            # 6. ChorOS postinstall & Limine bootloader
            self.progress.emit(90, "Настройка ChorOS, тем DE, браузера и красивого Limine...")
            self.run_cmd(["/usr/local/bin/choros-postinstall"], chroot=True)
            self.run_cmd(["mkinitcpio", "-P"], chroot=True)
            self.run_cmd(["/usr/local/bin/choros-setup-limine"], chroot=True)

            self.progress.emit(100, "Установка ChorOS (Linux Chorus) успешно завершена!")
            self.finished_ok.emit(True, "ChorOS успешно установлен! Можно перезагружать компьютер.")
        except Exception as e:
            self.log.emit(f"\n[ERROR] {e}")
            self.finished_ok.emit(False, str(e))


class ChorosInstaller(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Установщик ChorOS (Linux Chorus)")
        self.resize(1040, 670)
        self.setMinimumSize(920, 600)

        logo_path = ASSETS_DIR / "choros-logo.svg"
        if logo_path.exists():
            self.setWindowIcon(QIcon(str(logo_path)))

        self.cfg = {
            "lang": "ru",
            "part_mode": "erase",
            "disk": "",
            "efi_part": "",
            "root_part": "",
            "browser": "astra-browser-bin",
            "de": "kde",
            "gpu": "amd",
            "apps": {k: default for k, _, _, default in OPTIONAL_APPS},
            "username": "user",
            "hostname": "choros-pc",
            "password": "",
        }
        self.current_step = 0
        self.step_names = [
            "1. Добро пожаловать",
            "2. Диск и разделы",
            "3. Браузер",
            "4. Пакеты",
            "5. Пользователь",
            "6. Сводка",
            "7. Установка",
        ]

        root = QWidget(objectName="root")
        self.setCentralWidget(root)
        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Sidebar
        sidebar = QFrame(objectName="sidebar")
        sidebar.setFixedWidth(230)
        sb_lay = QVBoxLayout(sidebar)
        sb_lay.setContentsMargins(16, 20, 16, 16)
        sb_lay.setSpacing(6)

        brand_row = QHBoxLayout()
        logo_lbl = QLabel()
        if logo_path.exists():
            logo_lbl.setPixmap(QPixmap(str(logo_path)).scaled(42, 42, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        brand_row.addWidget(logo_lbl)
        btxt = QVBoxLayout()
        btxt.setSpacing(0)
        btxt.addWidget(QLabel("ChorOS", objectName="brandTitle"))
        btxt.addWidget(QLabel("Linux Chorus · 2026", objectName="brandSub"))
        brand_row.addLayout(btxt)
        brand_row.addStretch()
        sb_lay.addLayout(brand_row)
        sb_lay.addSpacing(14)

        self.nav_btns = []
        for idx, name in enumerate(self.step_names):
            btn = QPushButton(name, objectName="navBtn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, i=idx: self.try_jump(i))
            sb_lay.addWidget(btn)
            self.nav_btns.append(btn)

        sb_lay.addStretch()
        sb_meta = QLabel("Ядро: Linux Chorus\nЗагрузчик: Limine\nAUR: yay из коробки", objectName="brandSub")
        sb_lay.addWidget(sb_meta)
        outer.addWidget(sidebar)

        # Right side: Stack + Footer
        right = QWidget()
        r_lay = QVBoxLayout(right)
        r_lay.setContentsMargins(0, 0, 0, 0)
        r_lay.setSpacing(0)

        self.stack = QStackedWidget()
        self.stack.setObjectName("panel")
        r_lay.addWidget(self.stack, 1)

        # Build pages
        self.stack.addWidget(self.build_welcome_page())
        self.stack.addWidget(self.build_disk_page())
        self.stack.addWidget(self.build_browser_page())
        self.stack.addWidget(self.build_packages_page())
        self.stack.addWidget(self.build_user_page())
        self.stack.addWidget(self.build_summary_page())
        self.stack.addWidget(self.build_install_page())

        # Footer
        footer = QFrame(objectName="footer")
        f_lay = QHBoxLayout(footer)
        f_lay.setContentsMargins(20, 12, 20, 12)
        self.footer_status = QLabel("● Онлайн-установка ChorOS", objectName="brandSub")
        f_lay.addWidget(self.footer_status)
        f_lay.addStretch()

        self.btn_back = QPushButton("← Назад", objectName="secondaryBtn")
        self.btn_back.clicked.connect(self.go_prev)
        self.btn_next = QPushButton("Далее →", objectName="primaryBtn")
        self.btn_next.clicked.connect(self.go_next)
        f_lay.addWidget(self.btn_back)
        f_lay.addWidget(self.btn_next)
        r_lay.addWidget(footer)

        outer.addWidget(right, 1)
        self.update_nav()

    def try_jump(self, idx):
        if self.current_step == 6:
            return
        if idx < 6:
            self.set_step(idx)

    def build_welcome_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(28, 26, 28, 20)
        lay.setSpacing(16)

        hero = QFrame(objectName="accentBox")
        h_lay = QVBoxLayout(hero)
        h_lay.setContentsMargins(20, 18, 20, 18)
        h_lay.addWidget(QLabel("Добро пожаловать в ChorOS (Linux Chorus)", objectName="stepTitle"))
        h_lay.addWidget(QLabel("Быстрый дистрибутив на базе Arch + CachyOS с красивым загрузчиком Limine и выбором окружения.", objectName="stepSub"))
        lay.addWidget(hero)

        grid = QHBoxLayout()
        grid.setSpacing(14)

        lang_box = QFrame(objectName="infoBox")
        lb = QVBoxLayout(lang_box)
        lb.addWidget(QLabel("ЯЗЫК СИСТЕМЫ", objectName="sectionLabel"))
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["Русский (Россия)", "English (United States)"])
        self.lang_combo.currentIndexChanged.connect(lambda i: self.cfg.update(lang="ru" if i == 0 else "en"))
        lb.addWidget(self.lang_combo)
        lb.addWidget(QLabel("Раскладка RU/EN (Alt+Shift) настроится автоматически.", objectName="stepSub"))
        lb.addStretch()
        grid.addWidget(lang_box, 1)

        diag_box = QFrame(objectName="infoBox")
        db = QVBoxLayout(diag_box)
        db.addWidget(QLabel("ПРОВЕРКА СИСТЕМЫ", objectName="sectionLabel"))
        net_ok = check_internet()
        efi_ok = Path("/sys/firmware/efi").exists()
        db.addWidget(QLabel("✓ Интернет подключён" if net_ok else "⚠ Нет интернета — подключите сеть!", styleSheet=f"color: {'#34d399' if net_ok else '#fb7185'}; font-weight:600;"))
        db.addWidget(QLabel("✓ Режим загрузки: UEFI x86_64" if efi_ok else "⚠ Загрузка в BIOS (рекомендуется UEFI)", styleSheet=f"color: {'#34d399' if efi_ok else '#fbbf24'};"))
        db.addWidget(QLabel("✓ Загрузчик: Limine + автодетект Windows 11", styleSheet="color: #38bdf8;"))
        db.addStretch()
        grid.addWidget(diag_box, 1)

        lay.addLayout(grid)
        lay.addStretch()
        return w

    def build_disk_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(28, 24, 28, 20)
        lay.setSpacing(14)

        lay.addWidget(QLabel("Диск и разметка", objectName="stepTitle"))
        lay.addWidget(QLabel("Выберите чистую установку на диск или безопасный Dual-boot рядом с Windows 11.", objectName="stepSub"))

        mode_row = QHBoxLayout()
        self.btn_mode_erase = QPushButton("Стереть диск (Btrfs + Limine)\nПолная установка на выбранный SSD/HDD", objectName="card")
        self.btn_mode_dual = QPushButton("Рядом с Windows 11 (Dual-boot)\nУказать существующий EFI и раздел под ChorOS", objectName="card")
        self.btn_mode_erase.clicked.connect(lambda: self.set_part_mode("erase"))
        self.btn_mode_dual.clicked.connect(lambda: self.set_part_mode("dual"))
        mode_row.addWidget(self.btn_mode_erase)
        mode_row.addWidget(self.btn_mode_dual)
        lay.addLayout(mode_row)

        self.erase_frame = QFrame(objectName="infoBox")
        ef = QVBoxLayout(self.erase_frame)
        ef.addWidget(QLabel("ВЫБЕРИТЕ ДИСК (ВСЕ ДАННЫЕ НА НЁМ БУДУТ СТЁРТЫ)", objectName="sectionLabel"))
        self.disk_combo = QComboBox()
        ef.addWidget(self.disk_combo)
        lay.addWidget(self.erase_frame)

        self.dual_frame = QFrame(objectName="infoBox")
        df = QVBoxLayout(self.dual_frame)
        df.addWidget(QLabel("DUAL-BOOT С WINDOWS 11 (EFI НЕ ФОРМАТИРУЕТСЯ)", objectName="sectionLabel"))
        df.addWidget(QLabel("1. Существующий EFI-раздел (FAT32 ~100-512 МБ):", objectName="stepSub"))
        self.efi_combo = QComboBox()
        df.addWidget(self.efi_combo)
        df.addWidget(QLabel("2. Раздел для установки ChorOS (будет отформатирован в Btrfs):", objectName="stepSub"))
        self.root_combo = QComboBox()
        df.addWidget(self.root_combo)
        gparted_row = QHBoxLayout()
        btn_gp = QPushButton("Открыть GParted (освободить место)", objectName="secondaryBtn")
        btn_gp.clicked.connect(lambda: subprocess.Popen(["gparted"]))
        btn_ref = QPushButton("Обновить список дисков", objectName="secondaryBtn")
        btn_ref.clicked.connect(self.refresh_disks)
        gparted_row.addWidget(btn_gp)
        gparted_row.addWidget(btn_ref)
        gparted_row.addStretch()
        df.addLayout(gparted_row)
        lay.addWidget(self.dual_frame)

        lay.addStretch()
        self.refresh_disks()
        self.set_part_mode("erase")
        return w

    def refresh_disks(self):
        self.disk_combo.clear()
        self.disks = detect_disks()
        for dev, label in self.disks:
            self.disk_combo.addItem(label, dev)
        self.efi_combo.clear()
        self.root_combo.clear()
        self.parts = detect_partitions()
        for dev, label in self.parts:
            self.efi_combo.addItem(label, dev)
            self.root_combo.addItem(label, dev)

    def set_part_mode(self, mode):
        self.cfg["part_mode"] = mode
        self.btn_mode_erase.setProperty("selected", mode == "erase")
        self.btn_mode_dual.setProperty("selected", mode == "dual")
        self.erase_frame.setVisible(mode == "erase")
        self.dual_frame.setVisible(mode == "dual")
        for b in (self.btn_mode_erase, self.btn_mode_dual):
            b.style().unpolish(b); b.style().polish(b)

    def build_browser_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(28, 24, 28, 20)
        lay.setSpacing(12)

        lay.addWidget(QLabel("Выбор браузера по умолчанию", objectName="stepTitle"))
        lay.addWidget(QLabel("Выбранный браузер автоматически настроится по умолчанию и на клавишу Win + W.", objectName="stepSub"))

        body = QHBoxLayout()
        body.setSpacing(16)

        left = QVBoxLayout()
        left.setSpacing(8)
        self.browser_btns = {}
        for pkg, name, sub, _, _ in BROWSERS:
            btn = QPushButton(f"{name}\n{sub}", objectName="card")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, p=pkg: self.select_browser(p))
            left.addWidget(btn)
            self.browser_btns[pkg] = btn
        left.addStretch()
        body.addLayout(left, 5)

        right = QVBoxLayout()
        self.browser_preview = QLabel()
        self.browser_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.browser_preview.setMinimumSize(400, 245)
        self.browser_preview.setStyleSheet("background:#0b0f1a; border:1px solid #26334f; border-radius:12px; padding:6px;")
        right.addWidget(self.browser_preview)

        self.browser_desc = QLabel(objectName="stepSub")
        self.browser_desc.setWordWrap(True)
        desc_box = QFrame(objectName="infoBox")
        dl = QVBoxLayout(desc_box)
        dl.addWidget(self.browser_desc)
        right.addWidget(desc_box)
        right.addStretch()
        body.addLayout(right, 7)

        lay.addLayout(body, 1)
        self.select_browser("astra-browser-bin")
        return w

    def select_browser(self, pkg):
        self.cfg["browser"] = pkg
        for p, btn in self.browser_btns.items():
            btn.setProperty("selected", p == pkg)
            btn.style().unpolish(btn); btn.style().polish(btn)
        for p, name, _, img_rel, desc in BROWSERS:
            if p == pkg:
                img_path = ASSETS_DIR / img_rel
                if img_path.exists():
                    pix = QPixmap(str(img_path))
                    self.browser_preview.setPixmap(pix.scaled(420, 240, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                self.browser_desc.setText(f"{name}: {desc}")

    def build_packages_page(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(28, 22, 28, 20)
        lay.setSpacing(12)

        lay.addWidget(QLabel("Пакеты и компоненты", objectName="stepTitle"))
        lay.addWidget(QLabel("Выберите окружение рабочего стола, драйвера видеокарты и нужные приложения.", objectName="stepSub"))

        # DE
        lay.addWidget(QLabel("ОКРУЖЕНИЕ РАБОЧЕГО СТОЛА", objectName="sectionLabel"))
        de_grid = QGridLayout()
        de_grid.setSpacing(8)
        self.de_btns = {}
        for i, (k, name, desc, _) in enumerate(DES):
            btn = QPushButton(f"{name}\n{desc}", objectName="card")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, key=k: self.select_de(key))
            de_grid.addWidget(btn, i // 2, i % 2)
            self.de_btns[k] = btn
        lay.addLayout(de_grid)

        # GPU
        lay.addWidget(QLabel("ДРАЙВЕРА ВИДЕОКАРТЫ", objectName="sectionLabel"))
        gpu_row = QHBoxLayout()
        gpu_row.setSpacing(8)
        self.gpu_btns = {}
        for k, name, desc, _ in GPUS:
            btn = QPushButton(f"{name}\n{desc}", objectName="card")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, key=k: self.select_gpu(key))
            gpu_row.addWidget(btn)
            self.gpu_btns[k] = btn
        lay.addLayout(gpu_row)

        # Optional apps
        lay.addWidget(QLabel("ДОПОЛНИТЕЛЬНЫЕ ПРИЛОЖЕНИЯ", objectName="sectionLabel"))
        app_row = QHBoxLayout()
        app_row.setSpacing(8)
        self.app_btns = {}
        for k, name, _, _ in OPTIONAL_APPS:
            btn = QPushButton(name, objectName="card")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, key=k: self.toggle_app(key))
            app_row.addWidget(btn)
            self.app_btns[k] = btn
        lay.addLayout(app_row)

        mand = QFrame(objectName="accentBox")
        ml = QVBoxLayout(mand)
        ml.setContentsMargins(14, 10, 14, 10)
        m_lbl = QLabel("✓ Обязательно из коробки: полупрозрачный Alacritty, Mousepad, KCalc, KolourPaint, Dolphin, GParted, Gwenview, VLC, Ark, Okular, yay и шрифты.")
        m_lbl.setWordWrap(True)
        m_lbl.setStyleSheet("color: #bae6fd; font-size: 12px;")
        ml.addWidget(m_lbl)
        lay.addWidget(mand)
        lay.addStretch()

        self.select_de("kde")
        self.select_gpu("amd")
        self.refresh_apps()
        scroll.setWidget(w)
        return scroll

    def select_de(self, k):
        self.cfg["de"] = k
        for key, btn in self.de_btns.items():
            btn.setProperty("selected", key == k)
            btn.style().unpolish(btn); btn.style().polish(btn)

    def select_gpu(self, k):
        self.cfg["gpu"] = k
        for key, btn in self.gpu_btns.items():
            btn.setProperty("selected", key == k)
            btn.style().unpolish(btn); btn.style().polish(btn)

    def toggle_app(self, k):
        self.cfg["apps"][k] = not self.cfg["apps"][k]
        self.refresh_apps()

    def refresh_apps(self):
        for k, name, _, _ in OPTIONAL_APPS:
            sel = self.cfg["apps"][k]
            btn = self.app_btns[k]
            btn.setText(f"✓ {name}" if sel else f"+ {name}")
            btn.setProperty("selected", sel)
            btn.style().unpolish(btn); btn.style().polish(btn)

    def build_user_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(28, 24, 28, 20)
        lay.setSpacing(12)

        lay.addWidget(QLabel("Учётная запись", objectName="stepTitle"))
        lay.addWidget(QLabel("Создайте пользователя с правами администратора (wheel).", objectName="stepSub"))

        form = QFrame(objectName="infoBox")
        fl = QVBoxLayout(form)
        fl.setSpacing(10)
        fl.addWidget(QLabel("Имя пользователя (латиница, без пробелов):", objectName="stepSub"))
        self.in_user = QLineEdit("user")
        fl.addWidget(self.in_user)

        fl.addWidget(QLabel("Имя компьютера:", objectName="stepSub"))
        self.in_host = QLineEdit("choros-pc")
        fl.addWidget(self.in_host)

        fl.addWidget(QLabel("Пароль:", objectName="stepSub"))
        self.in_pass = QLineEdit()
        self.in_pass.setEchoMode(QLineEdit.EchoMode.Password)
        fl.addWidget(self.in_pass)

        fl.addWidget(QLabel("Повторите пароль:", objectName="stepSub"))
        self.in_pass2 = QLineEdit()
        self.in_pass2.setEchoMode(QLineEdit.EchoMode.Password)
        fl.addWidget(self.in_pass2)

        lay.addWidget(form)
        lay.addStretch()
        return w

    def build_summary_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(28, 24, 28, 20)
        lay.setSpacing(14)

        lay.addWidget(QLabel("Сводка перед установкой", objectName="stepTitle"))
        lay.addWidget(QLabel("Проверьте параметры — после нажатия «Установить ChorOS» начнётся разметка диска.", objectName="stepSub"))

        self.summary_label = QLabel()
        self.summary_label.setWordWrap(True)
        self.summary_label.setStyleSheet("font-size: 13px; line-height: 1.6;")
        box = QFrame(objectName="infoBox")
        bl = QVBoxLayout(box)
        bl.setContentsMargins(18, 16, 18, 16)
        bl.addWidget(self.summary_label)
        lay.addWidget(box)
        lay.addStretch()
        return w

    def build_install_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(28, 24, 28, 20)
        lay.setSpacing(14)

        banner = QFrame(objectName="accentBox")
        bl = QVBoxLayout(banner)
        bl.setContentsMargins(20, 16, 20, 16)
        bl.addWidget(QLabel("Установка ChorOS (Linux Chorus)", objectName="stepTitle"))
        bl.addWidget(QLabel("Быстрый. Стильный. Твой. Настраиваем систему, ядро, окружение и красивый Limine...", objectName="stepSub"))
        lay.addWidget(banner)

        self.inst_stage = QLabel("Подготовка...", styleSheet="color:#00f5d4; font-weight:600;")
        lay.addWidget(self.inst_stage)

        self.inst_bar = QProgressBar()
        self.inst_bar.setRange(0, 100)
        lay.addWidget(self.inst_bar)

        self.inst_log = QTextEdit(objectName="logView")
        self.inst_log.setReadOnly(True)
        lay.addWidget(self.inst_log, 1)
        return w

    def update_summary(self):
        self.cfg["disk"] = self.disk_combo.currentData() or ""
        self.cfg["efi_part"] = self.efi_combo.currentData() or ""
        self.cfg["root_part"] = self.root_combo.currentData() or ""
        self.cfg["username"] = self.in_user.text().strip()
        self.cfg["hostname"] = self.in_host.text().strip() or "choros-pc"
        self.cfg["password"] = self.in_pass.text()

        de_name = dict((k, n) for k, n, _, _ in DES)[self.cfg["de"]]
        gpu_name = dict((k, n) for k, n, _, _ in GPUS)[self.cfg["gpu"]]
        br_name = dict((k, n) for k, n, _, _, _ in BROWSERS)[self.cfg["browser"]]
        apps = [n for k, n, _, _ in OPTIONAL_APPS if self.cfg["apps"][k]]
        disk_txt = f"Стереть диск {self.cfg['disk']} (Btrfs + Limine)" if self.cfg["part_mode"] == "erase" else f"Dual-boot: EFI={self.cfg['efi_part']} (без формата), ChorOS={self.cfg['root_part']} (Btrfs)"

        self.summary_label.setText(
            f"<b>Диск:</b> {disk_txt}<br>"
            f"<b>Окружение:</b> <span style='color:#00f5d4'>{de_name}</span><br>"
            f"<b>Драйвер видеокарты:</b> <span style='color:#34d399'>{gpu_name}</span><br>"
            f"<b>Браузер по умолчанию:</b> <span style='color:#c084fc'>{br_name}</span><br>"
            f"<b>Доп. приложения:</b> {', '.join(apps) if apps else 'Только базовый набор'}<br>"
            f"<b>Пользователь:</b> {self.cfg['username']}@{self.cfg['hostname']}<br>"
            f"<b>Загрузчик:</b> Limine (тема ChorOS + автодетект Windows 11)"
        )

    def set_step(self, idx):
        self.current_step = idx
        if idx == 5:
            self.update_summary()
        self.stack.setCurrentIndex(idx)
        self.update_nav()

    def update_nav(self):
        for i, btn in enumerate(self.nav_btns):
            btn.setProperty("active", i == self.current_step)
            btn.setProperty("done", i < self.current_step)
            btn.style().unpolish(btn); btn.style().polish(btn)

        self.btn_back.setEnabled(0 < self.current_step < 6)
        if self.current_step == 5:
            self.btn_next.setText("Установить ChorOS →")
        elif self.current_step == 6:
            self.btn_next.setText("Установка...")
            self.btn_next.setEnabled(False)
        else:
            self.btn_next.setText("Далее →")
            self.btn_next.setEnabled(True)

    def go_prev(self):
        if self.current_step > 0:
            self.set_step(self.current_step - 1)

    def go_next(self):
        if self.current_step == 4:
            u = self.in_user.text().strip()
            p1, p2 = self.in_pass.text(), self.in_pass2.text()
            if not u or " " in u:
                QMessageBox.warning(self, "ChorOS", "Введите корректное имя пользователя (латиницей, без пробелов).")
                return
            if not p1 or p1 != p2:
                QMessageBox.warning(self, "ChorOS", "Пароли не совпадают или пустые.")
                return
        if self.current_step == 5:
            self.update_summary()
            ans = QMessageBox.question(
                self, "Подтверждение установки",
                "Начать установку ChorOS (Linux Chorus)? Выбранный диск/раздел будет отформатирован."
            )
            if ans != QMessageBox.StandardButton.Yes:
                return
            self.set_step(6)
            self.start_install()
            return
        if self.current_step < 6:
            self.set_step(self.current_step + 1)

    def start_install(self):
        self.worker = InstallWorker(self.cfg)
        self.worker.progress.connect(lambda pct, txt: (self.inst_bar.setValue(pct), self.inst_stage.setText(txt)))
        self.worker.log.connect(self.inst_log.append)
        self.worker.finished_ok.connect(self.on_install_done)
        self.worker.start()

    def on_install_done(self, ok, msg):
        if ok:
            self.btn_next.setText("Перезагрузить")
            self.btn_next.setEnabled(True)
            self.btn_next.clicked.disconnect()
            self.btn_next.clicked.connect(lambda: subprocess.Popen(["systemctl", "reboot"]))
            QMessageBox.information(self, "ChorOS установлен!", msg)
        else:
            self.btn_back.setEnabled(True)
            QMessageBox.critical(self, "Ошибка установки", msg)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(QSS)
    win = ChorosInstaller()
    win.show()
    sys.exit(app.exec())
