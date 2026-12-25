<div align="center">
  <img src="assets/choros-logo.svg" alt="ChorOS Logo" width="110" height="110" />
  <h1>ChorOS · Chorus Linux</h1>
  <p><b>A fast, modern Linux distribution based on Arch Linux + CachyOS with a custom PyQt6 installer and themed Limine bootloader.</b></p>

  <p>
    <a href="README.md">🇷🇺 Русский</a> · <b>🇬🇧 English</b>
  </p>

  <p>
    <a href="https://github.com/TheLol1k/Chorus-Linux/releases/latest"><img src="https://img.shields.io/badge/Download-v2.0.0_ISO-00c9b7?style=for-the-badge&logo=github&logoColor=ffffff" alt="Download v2.0.0 ISO" /></a>
    <a href="https://t.me/chorusos"><img src="https://img.shields.io/badge/Telegram-@chorusos-26A5E4?style=for-the-badge&logo=telegram&logoColor=ffffff" alt="Telegram @chorusos" /></a>
    <a href="https://thelol1k.github.io/Chorus-Linux/"><img src="https://img.shields.io/badge/Website-ChorOS-0d111c?style=for-the-badge&logo=googlechrome&logoColor=00f5d4" alt="ChorOS Website" /></a>
    <img src="https://img.shields.io/badge/Arch_Linux-Base-0d111c?style=for-the-badge&logo=archlinux&logoColor=00f5d4" alt="Arch Linux" />
    <img src="https://img.shields.io/badge/Kernel-Chorus_Linux-0d111c?style=for-the-badge&logo=linux&logoColor=2ea8ff" alt="Chorus Linux Kernel" />
    <img src="https://img.shields.io/badge/Bootloader-Limine-0d111c?style=for-the-badge&logoColor=8a5cff" alt="Limine" />
    <img src="https://img.shields.io/badge/Installer-ChorOS_PyQt6-0d111c?style=for-the-badge&logoColor=38bdf8" alt="ChorOS Installer" />
    <img src="https://img.shields.io/badge/AUR-yay_ready-0d111c?style=for-the-badge&logoColor=00f5d4" alt="yay" />
  </p>

  <p>
    <a href="#features">Features</a> ·
    <a href="#desktops--browsers">Desktops & Browsers</a> ·
    <a href="#wallpapers">Wallpapers</a> ·
    <a href="#authors">Authors</a> ·
    <a href="https://t.me/chorusos">Telegram</a>
  </p>
</div>

<p align="center">
  <img src="assets/wallpapers/choros-dark.jpg" alt="ChorOS Default Dark Wallpaper" width="100%" />
</p>

---

## Features

* **Arch Linux + CachyOS Performance:** Official `core`, `extra`, `multilib` repositories, `linux-cachyos` kernel, `cachyos-settings` / `ananicy-cpp`, automatic `cachyos-v3` CPU optimization on install, and **`yay`** preinstalled for AUR.
* **Custom Native Installer (`choros-installer`, 2 GB RAM minimum):** Ultra-light **Xfce4** Live ISO (~320 MB RAM) with PyQt6 dark UI, `Inter` font, 8 languages, 313 worldwide timezones, keyboard layout selector (`Alt+Shift`), automatic GPU detection, browser homepage previews, clean Btrfs install, and safe **Windows 11 dual-boot** support.
* **Themed Limine Bootloader (UEFI + Legacy BIOS):** Custom ChorOS dark theme, automatic kernel sync hook on updates, full Legacy BIOS (`limine bios-install`) support, and automatic **Windows 11** detection via `efi_chainload`.
* **Hardware Drivers Out of the Box:** Auto-detected & selectable GPU drivers in the installer (**NVIDIA** `nvidia-open-dkms` for GTX 16xx/RTX, `nvidia-580xx-dkms` for GTX 10xx/9xx, `nvidia-470xx-dkms` for GTX 7xx/6xx with automatic `nvidia_drm.modeset=1`, **AMD** `vulkan-radeon`, **Intel / VM**) plus microcode, Wi-Fi, Bluetooth, PipeWire, and NTFS/exFAT/Btrfs.
* **Non-Intrusive OTA Updates:** Checks GitHub Releases on startup, shows what changed, and offers an optional **Update Now** button (`choros-update`) without ever forcing updates or wiping user data.
* **Unified Global Keybindings (all 4 DEs):** `Win + W` (default browser), `Win + E` (Dolphin), ``Win + ` `` / `Win + Enter` (semi-transparent Alacritty), `Win + Q` / `Alt + F4` (close window), plus 10 persistent workspaces (`Win + 1..9, 0`) on Hyprland + Noctalia.

---

## System Requirements

| Component | Minimum | Recommended |
| :--- | :--- | :--- |
| **CPU** | 64-bit `x86_64` (2 cores) | `x86-64-v3` (4+ cores, auto CachyOS optimization) |
| **RAM** | **2 GB** | 4–8 GB or more |
| **Storage** | **15 GB** | **32+ GB** (SSD / NVMe, Btrfs) |
| **GPU** | **NVIDIA GTX 600+** or any **AMD Radeon** (or Intel) | **NVIDIA GTX 900+ / RTX** or **AMD Radeon RX 400 / 500 / 5000+** (Vulkan RADV) |
| **Firmware** | UEFI or Legacy BIOS | UEFI (for Windows 11 Dual-boot) |
| **Internet** | Required during installation (online installer) | Stable broadband |

---

## Desktops & Browsers

### 4 Desktop Environments in the Installer
| Environment | Display Manager | ChorOS Defaults |
| :--- | :---: | :--- |
| **KDE Plasma** | `SDDM` | Breeze Dark theme, Dolphin, ChorOS Dark wallpaper |
| **Hyprland + Noctalia** | `SDDM` | Preconfigured `hyprland.conf`, **Noctalia Shell**, gradient borders & 10 workspaces |
| **GNOME** | `GDM` | Dark style (`prefer-dark`) and ChorOS Dark wallpaper via `dconf` |
| **Xfce** | `SDDM` | Lightweight, fast dark desktop ready out of the box |

### Default Browser Selector (with Live Previews)
* **[Astra Browser](https://github.com/TheLol1k/Astra-Browser)** (`astra-browser-bin`) — ChorOS flagship browser with built-in AdBlock and low RAM usage.
* **[Astra Lite](https://github.com/TheLol1k/Astra-Browser)** (`astra-lite-bin`) — lightweight Luna edition for maximum speed.
* **[Floria Browser](https://github.com/BellienSystem/Floria-Browser)** (`floria-bin`) — browser by BellienSystem with smart tab sets for work, study, and gaming.
* **Mozilla Firefox** (`firefox`) — classic open-source browser from Arch `extra`.

### Preinstalled & Optional Apps
* **Optional in Installer:** Discord, Telegram, Steam (+ GameMode & MangoHud), Spotify (`spotify-launcher`).
* **Included by Default:** Semi-transparent **Alacritty** (`opacity = 0.75` + custom ChorOS gradient `fastfetch`), `Mousepad`, `KCalc`, `KolourPaint`, `Dolphin`, `GParted`, `Gwenview`, `VLC`, `Ark` (`7zip`/`unrar`/`zip`), `Okular`, `Spectacle`, `btop`, `yay`, and fonts (`Inter`, `Noto`, `Emoji`, `JetBrains Mono Nerd`).

---

## Wallpapers

All 5 official wallpapers are installed in `/usr/share/backgrounds/choros/` (**ChorOS Dark** is set by default across all 4 DEs):

| ChorOS Neon Waves | ChorOS Light Minimal |
| :---: | :---: |
| <img src="assets/wallpapers/choros-waves.jpg" alt="ChorOS Waves" width="100%" /> | <img src="assets/wallpapers/choros-light.jpg" alt="ChorOS Light" width="100%" /> |
| **ChorOS Mountains** | **ChorOS Synthwave** |
| <img src="assets/wallpapers/choros-mountains.jpg" alt="ChorOS Mountains" width="100%" /> | <img src="assets/wallpapers/choros-synthwave.jpg" alt="ChorOS Synthwave" width="100%" /> |

---

## Project Structure

```text
Chorus-Linux/
├── archiso/     # Live ISO profile (KDE Plasma + linux-cachyos + ChorOS Installer)
├── packages/    # ChorOS PKGBUILDs (branding, wallpapers, limine, hyprland, settings, installer, astra)
├── assets/      # Logo, 5 wallpapers, and browser homepage screenshots
├── repo/        # Local pacman repository (built via scripts/build-repo.sh)
└── scripts/     # Scripts to build the repo, build the ISO, and test in QEMU/KVM
```

---

## Authors

* **[TheLol1k](https://github.com/TheLol1k)** — creator of ChorOS (Chorus Linux) and Astra Browser
* **[BellienSystem](https://github.com/BellienSystem)** — co-author and creator of Floria Browser
