<div align="center">
  <img src="assets/choros-logo.svg" alt="ChorOS Logo" width="110" height="110" />
  <h1>ChorOS · Chorus Linux</h1>
  <p><b>Быстрый и стильный Linux-дистрибутив на базе Arch Linux + CachyOS с собственным установщиком на PyQt6 и красивым загрузчиком Limine.</b></p>

  <p>
    <b>🇷🇺 Русский</b> · <a href="README.en.md">🇬🇧 English</a>
  </p>

  <p>
    <a href="https://github.com/TheLol1k/Chorus-Linux/releases/latest"><img src="https://img.shields.io/badge/Скачать-v2.0.0_ISO-00c9b7?style=for-the-badge&logo=github&logoColor=ffffff" alt="Скачать v2.0.0 ISO" /></a>
    <a href="https://t.me/chorusos"><img src="https://img.shields.io/badge/Telegram-@chorusos-26A5E4?style=for-the-badge&logo=telegram&logoColor=ffffff" alt="Telegram @chorusos" /></a>
    <a href="https://thelol1k.github.io/Chorus-Linux/"><img src="https://img.shields.io/badge/Сайт-ChorOS-0d111c?style=for-the-badge&logo=googlechrome&logoColor=00f5d4" alt="Сайт ChorOS" /></a>
    <img src="https://img.shields.io/badge/Arch_Linux-Base-0d111c?style=for-the-badge&logo=archlinux&logoColor=00f5d4" alt="Arch Linux" />
    <img src="https://img.shields.io/badge/Kernel-Chorus_Linux-0d111c?style=for-the-badge&logo=linux&logoColor=2ea8ff" alt="Chorus Linux Kernel" />
    <img src="https://img.shields.io/badge/Bootloader-Limine-0d111c?style=for-the-badge&logoColor=8a5cff" alt="Limine" />
    <img src="https://img.shields.io/badge/Installer-ChorOS_PyQt6-0d111c?style=for-the-badge&logoColor=38bdf8" alt="ChorOS Installer" />
    <img src="https://img.shields.io/badge/AUR-yay_ready-0d111c?style=for-the-badge&logoColor=00f5d4" alt="yay" />
  </p>

  <p>
    <a href="#возможности">Возможности</a> ·
    <a href="#окружения-и-браузеры">Окружения и браузеры</a> ·
    <a href="#обои-choros">Обои</a> ·
    <a href="#авторы">Авторы</a> ·
    <a href="https://t.me/chorusos">Telegram</a>
  </p>
</div>

<p align="center">
  <img src="assets/wallpapers/choros-dark.jpg" alt="ChorOS Default Dark Wallpaper" width="100%" />
</p>

---

## Возможности

* **Мощь Arch Linux + CachyOS:** официальные репозитории `core`, `extra`, `multilib`, ядро `linux-cachyos`, твики `cachyos-settings` / `ananicy-cpp`, автоматическое подключение оптимизированных репозиториев `cachyos-v3` под ваш процессор и предустановленный **`yay`** для AUR.
* **Красивый загрузчик Limine (UEFI + Legacy BIOS):** фирменное оформление ChorOS, поддержка снапшотов Btrfs, Legacy BIOS (`limine bios-install`) и автоматический **dual-boot с Windows 11** (`efi_chainload`).
* **Собственный Live ISO (от 2 ГБ ОЗУ):** сверхлёгкая Live-сессия на **Xfce4** (~320 МБ ОЗУ, без лагов даже на слабых ПК), нативный тёмный установщик **ChorOS (PyQt6)** со шрифтом `Inter`, 8 языками, 313 часовыми поясами, выбором раскладок (`Alt+Shift`), автоопределением GPU, превью браузеров и безопасным **dual-boot с Windows 11**.
* **Драйверы под любое железо:** автоопределение и выбор видеодрайвера в установщике (**NVIDIA** `nvidia-open-dkms` для GTX 16xx/RTX, `nvidia-580xx-dkms` для GTX 10xx/9xx, `nvidia-470xx-dkms` для GTX 7xx/6xx с автонастройкой `nvidia_drm.modeset=1`, **AMD** `vulkan-radeon`, **Intel / VM**) + микрокод, Wi-Fi, Bluetooth, PipeWire, NTFS/exFAT/Btrfs.
* **Обновления «по воздуху» без переустановки:** при каждом запуске система проверяет новый релиз в `TheLol1k/Chorus-Linux`, показывает список изменений и предлагает кнопку **«Обновить сейчас»** (`choros-update` через онлайн-репозиторий GitHub Releases) — без принуждения и без сброса данных.

---

## Системные требования

| Компонент | Минимум | Рекомендуется |
| :--- | :--- | :--- |
| **Процессор** | 64-битный `x86_64` (2 ядра) | `x86-64-v3` (4+ ядра, автооптимизация CachyOS) |
| **Оперативная память (ОЗУ)** | **2 ГБ** | 4–8 ГБ и выше |
| **Постоянная память (диск)** | **15 ГБ** | **32+ ГБ** (SSD / NVMe, Btrfs) |
| **Видеокарта** | **NVIDIA GTX 600+** или любой **AMD Radeon** (либо Intel) | **NVIDIA GTX 900+ / RTX** или **AMD Radeon RX 400 / 500 / 5000+** (Vulkan RADV) |
| **Загрузка** | UEFI или Legacy BIOS | UEFI (для Dual-boot с Windows 11) |
| **Интернет** | Требуется во время установки (онлайн-установщик) | Стабильное подключение |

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
Chorus-Linux/
├── archiso/     # Профиль Live ISO (KDE Plasma + linux-cachyos + Calamares)
├── packages/    # PKGBUILD-ы ChorOS (branding, wallpapers, limine, hyprland, settings, astra)
├── assets/      # Логотип, 5 обоев и скриншоты главных страниц браузеров
├── repo/        # Локальный pacman-репозиторий (генерируется build-repo.sh)
└── scripts/     # Скрипты сборки репо, сборки ISO и теста в QEMU/KVM
```

---

## Авторы

* **[TheLol1k](https://github.com/TheLol1k)** — создатель ChorOS (Chorus Linux) и Astra Browser
* **[BellienSystem](https://github.com/BellienSystem)** — создатель ChorOS (Chorus Linux) и Floria Browser
