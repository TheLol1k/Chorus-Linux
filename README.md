<div align="center">
  <img src="assets/choros-logo.svg" alt="ChorOS Logo" width="110" height="110" />
  <h1>ChorOS · Linux Chorus</h1>
  <p><b>Быстрый и стильный Linux-дистрибутив на базе Arch Linux + CachyOS с красивым загрузчиком Limine и онлайн-установщиком Calamares.</b></p>

  <p>
    <img src="https://img.shields.io/badge/Arch_Linux-Base-0d111c?style=for-the-badge&logo=archlinux&logoColor=00f5d4" alt="Arch Linux" />
    <img src="https://img.shields.io/badge/Kernel-linux--cachyos-0d111c?style=for-the-badge&logo=linux&logoColor=2ea8ff" alt="CachyOS Kernel" />
    <img src="https://img.shields.io/badge/Bootloader-Limine-0d111c?style=for-the-badge&logoColor=8a5cff" alt="Limine" />
    <img src="https://img.shields.io/badge/Installer-Calamares-0d111c?style=for-the-badge&logoColor=38bdf8" alt="Calamares" />
    <img src="https://img.shields.io/badge/AUR-yay_ready-0d111c?style=for-the-badge&logoColor=00f5d4" alt="yay" />
  </p>

  <p>
    <a href="#возможности">Возможности</a> ·
    <a href="#окружения-и-браузеры">Окружения и браузеры</a> ·
    <a href="#обои-choros">Обои</a> ·
    <a href="#сборка-live-iso">Сборка Live ISO</a> ·
    <a href="#авторы">Авторы</a>
  </p>
</div>

<p align="center">
  <img src="assets/wallpapers/choros-dark.jpg" alt="ChorOS Default Dark Wallpaper" width="100%" />
</p>

---

## Возможности

* **Мощь Arch Linux + CachyOS:** официальные репозитории `core`, `extra`, `multilib`, ядро `linux-cachyos`, твики `cachyos-settings` / `ananicy-cpp`, автоматическое подключение оптимизированных репозиториев `cachyos-v3` под ваш процессор и предустановленный **`yay`** для AUR.
* **Красивый загрузчик Limine:** фирменное оформление ChorOS, поддержка снапшотов Btrfs и автоматический **dual-boot с Windows 11** (`efi_chainload`).
* **Умный Live ISO на KDE Plasma:** лёгкий онлайн-установщик **Calamares**, который скачивает только выбранное окружение, видеодрайверы и приложения.
* **Драйверы под любое железо:** выбор видеодрайвера в установщике (**NVIDIA** `nvidia-open-dkms` с автонастройкой `nvidia_drm.modeset=1` для Wayland, **AMD** `vulkan-radeon`, **Intel / VM**) + микрокод, Wi-Fi, Bluetooth, PipeWire, NTFS/exFAT/Btrfs.
* **Обновления «по воздуху» без переустановки:** при каждом запуске система проверяет новый релиз в `TheLol1k/Linux-Chorus`, показывает список изменений и предлагает кнопку **«Обновить сейчас»** (`choros-update` через онлайн-репозиторий GitHub Releases) — без принуждения и без сброса данных.

---

## Окружения и браузеры

### 4 окружения рабочего стола в установщике
| Окружение | Display Manager | Особенности в ChorOS |
| :--- | :---: | :--- |
| **KDE Plasma** | `SDDM` | Тёмная тема Breeze Dark, Dolphin, тёмные обои ChorOS по умолчанию |
| **Hyprland + Noctalia** | `SDDM` | Готовый `hyprland.conf`, оболочка **Noctalia Shell**, градиентные рамки и бинды |
| **GNOME** | `GDM` | Тёмный режим (`prefer-dark`) и фирменные обои через `dconf` |
| **Xfce** | `SDDM` | Максимально лёгкий и быстрый рабочий стол с тёмным оформлением |

### Выбор браузера по умолчанию (со скриншотами в установщике)
* **[Astra Browser](https://github.com/TheLol1k/Astra-Browser)** (`astra-browser-bin`) — основной браузер ChorOS со встроенным AdBlock и оптимизацией ОЗУ.
* **[Astra Lite](https://github.com/TheLol1k/Astra-Browser)** (`astra-lite-bin`) — облегчённая версия с минимальным потреблением памяти.
* **[Floria Browser](https://github.com/BellienSystem/Floria-Browser)** (`floria-bin`) — браузер от BellienSystem с наборами вкладок для работы, учёбы и игр.
* **Mozilla Firefox** (`firefox`) — классика из официальных репозиториев Arch Linux.

### Приложения и повседневный набор
* **Опционально в разделе «Пакеты»:** Discord, Telegram, Steam (+ GameMode & MangoHud), Spotify (`spotify-launcher`).
* **Обязательно из коробки:** полупрозрачный **Alacritty** (`opacity = 0.75`, `fastfetch` при запуске), `Mousepad`, `KCalc`, `KolourPaint`, `Dolphin`, `GParted`, `Gwenview`, `VLC`, `Ark` (`7zip`/`unrar`/`zip`), `Okular`, `Spectacle`, `fastfetch`, `btop`, `yay` и полный набор шрифтов (`noto-fonts`, `emoji`, `JetBrains Mono Nerd`).

---

## Обои ChorOS

Все 5 обоев устанавливаются в `/usr/share/backgrounds/choros/` (по умолчанию стоят **ChorOS Dark**):

| ChorOS Neon Waves | ChorOS Light Minimal |
| :---: | :---: |
| <img src="assets/wallpapers/choros-waves.jpg" alt="ChorOS Waves" width="100%" /> | <img src="assets/wallpapers/choros-light.jpg" alt="ChorOS Light" width="100%" /> |
| **ChorOS Mountains** | **ChorOS Synthwave** |
| <img src="assets/wallpapers/choros-mountains.jpg" alt="ChorOS Mountains" width="100%" /> | <img src="assets/wallpapers/choros-synthwave.jpg" alt="ChorOS Synthwave" width="100%" /> |

---

## Структура проекта

```text
Linux-Chorus/
├── archiso/     # Профиль Live ISO (KDE Plasma + linux-cachyos + Calamares)
├── packages/    # PKGBUILD-ы ChorOS (branding, wallpapers, limine, hyprland, settings, astra)
├── assets/      # Логотип, 5 обоев и скриншоты главных страниц браузеров
├── repo/        # Локальный pacman-репозиторий (генерируется build-repo.sh)
└── scripts/     # Скрипты сборки репо, сборки ISO и теста в QEMU/KVM
```

---

## Сборка Live ISO

> Сборка выполняется на Arch Linux (или Arch-based системе).

### 1. Установить инструменты сборки
```bash
sudo pacman -S --needed archiso qemu-desktop edk2-ovmf
```

### 2. Собрать локальный репозиторий ChorOS
```bash
./scripts/build-repo.sh --with-browsers
```
*(Для быстрой пересборки только тем и конфигов без скачивания браузеров — `./scripts/build-repo.sh`.)*

### 3. Собрать Live ISO
```bash
sudo ./scripts/build-iso.sh
```
Готовый образ появится в `out/choros-*.iso`.

### 4. Протестировать в QEMU/KVM (UEFI)
```bash
./scripts/test-vm.sh
```

---

## Авторы

* **[TheLol1k](https://github.com/TheLol1k)** — создатель ChorOS (Linux Chorus) и Astra Browser
* **[BellienSystem](https://github.com/BellienSystem)** — создатель ChorOS (Linux Chorus) и Floria Browser
