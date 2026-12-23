# ChorOS (Linux Chorus)

Дистрибутив на базе **Arch Linux + CachyOS** с загрузочным **Live ISO** (KDE Plasma), графическим установщиком **Calamares**, красивым загрузчиком **Limine** (с поддержкой dual-boot Windows 11), выбором 4 окружений (KDE Plasma, Hyprland + Noctalia, GNOME, Xfce), выбором драйверов (NVIDIA / AMD / Intel) и 4 браузеров (Astra Browser, Astra Lite, Floria, Firefox).

## Сборка

### 1. Установить инструменты сборки (один раз на Arch Linux)
```bash
sudo pacman -S --needed archiso qemu-desktop edk2-ovmf
```

### 2. Собрать локальный репозиторий ChorOS (включая браузеры Astra / Astra Lite / Floria)
```bash
./scripts/build-repo.sh --with-browsers
```
*(Для быстрой пересборки только брендинга/тем без скачивания браузеров — `./scripts/build-repo.sh`.)*

### 3. Собрать Live ISO
```bash
sudo ./scripts/build-iso.sh
```
Готовый образ появится в `out/choros-*.iso`.

### 4. Протестировать ISO в виртуалке (QEMU/KVM UEFI)
```bash
./scripts/test-vm.sh
```
