#!/usr/bin/env python3
import os
import re
import sys
import json
import shutil
import subprocess
from pathlib import Path
from PyQt6.QtCore import Qt, QThread, QTimer, QRectF, pyqtSignal
from PyQt6.QtGui import QPixmap, QIcon, QPainter, QColor, QLinearGradient, QPen, QFont, QPainterPath
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QDialog, QWidget, QVBoxLayout, QHBoxLayout,
    QGridLayout, QLabel, QPushButton, QStackedWidget, QFrame, QLineEdit,
    QComboBox, QCompleter, QCheckBox, QProgressBar, QPlainTextEdit, QMessageBox,
    QScrollArea, QSlider, QSpinBox
)

ASSETS_DIR = Path("/usr/share/choros/installer")

LANGUAGES = [
    ("ru", "Русский", "ru_RU.UTF-8", "us", "ru"),
    ("en", "English", "en_US.UTF-8", "us", "ru"),
    ("uk", "Українська", "uk_UA.UTF-8", "us", "uk"),
    ("de", "Deutsch", "de_DE.UTF-8", "de", "us"),
    ("fr", "Français", "fr_FR.UTF-8", "fr", "us"),
    ("es", "Español", "es_ES.UTF-8", "es", "us"),
    ("pl", "Polski", "pl_PL.UTF-8", "pl", "us"),
    ("tr", "Türkçe", "tr_TR.UTF-8", "tr", "us"),
]

KEYBOARDS = [
    ("us", "English (US)"),
    ("ru", "Русская (RU)"),
    ("uk", "Українська (UA)"),
    ("de", "Deutsch (DE)"),
    ("fr", "Français (FR)"),
    ("es", "Español (ES)"),
    ("pl", "Polski (PL)"),
    ("tr", "Türkçe (TR)"),
]

TRANSLATIONS = {
    "ru": {
        "win_title": "Установщик ChorOS (Chorus Linux)",
        "choose_lang_title": "Выберите язык ChorOS",
        "choose_lang_sub": "На этом языке запустится установщик и настроится система",
        "continue": "Продолжить →",
        "try_live": "Сначала попробовать Live",
        "steps": ["1. Добро пожаловать", "2. Диск и разделы", "3. Браузер", "4. Пакеты", "5. Пользователь", "6. Сводка", "7. Установка"],
        "back": "← Назад",
        "next": "Далее →",
        "install_now": "Установить ChorOS →",
        "installing": "Установка...",
        "reboot": "Перезагрузить",
        "welcome_h": "Добро пожаловать в ChorOS (Chorus Linux)",
        "welcome_s": "Быстрый дистрибутив на базе Arch + CachyOS с красивым загрузчиком Limine и выбором окружения.",
        "lang_sec": "ЯЗЫК УСТАНОВЩИКА И СИСТЕМЫ",
        "kb_sec": "РАСКЛАДКА КЛАВИАТУРЫ (ПЕРЕКЛЮЧЕНИЕ: ALT + SHIFT)",
        "kb_primary": "Основная раскладка:",
        "kb_secondary": "Дополнительная раскладка:",
        "kb_none": "Только одна раскладка",
        "diag_sec": "ПРОВЕРКА СИСТЕМЫ",
        "net_ok": "✓ Интернет подключён",
        "net_err": "⚠ Нет интернета — подключите сеть!",
        "efi_ok": "✓ Режим загрузки: UEFI x86_64",
        "efi_warn": "⚠ Загрузка в BIOS (рекомендуется UEFI)",
        "limine_ok": "✓ Загрузчик: Limine + автодетект Windows 11",
        "disk_h": "Диск и разметка",
        "disk_s": "Выберите чистую установку на диск или безопасный Dual-boot рядом с Windows 11.",
        "erase_card": "Стереть диск (Btrfs + Limine)\nПолная установка на выбранный SSD/HDD",
        "dual_card": "Рядом с Windows 11 (Dual-boot)\nУказать существующий EFI и раздел под ChorOS",
        "browser_h": "Выбор браузера по умолчанию",
        "browser_s": "Выбранный браузер автоматически настроится по умолчанию и на клавишу Win + W.",
        "pkg_h": "Пакеты и компоненты",
        "pkg_s": "Выберите окружение рабочего стола, драйвера видеокарты и нужные приложения.",
        "de_sec": "ОКРУЖЕНИЕ РАБОЧЕГО СТОЛА",
        "gpu_sec": "ДРАЙВЕРА ВИДЕОКАРТЫ",
        "apps_sec": "ДОПОЛНИТЕЛЬНЫЕ ПРИЛОЖЕНИЯ",
        "user_h": "Учётная запись",
        "user_s": "Создайте пользователя с правами администратора (wheel).",
        "sum_h": "Сводка перед установкой",
        "sum_s": "Проверьте параметры — после нажатия «Установить ChorOS» начнётся разметка диска.",
        "inst_h": "Установка ChorOS (Chorus Linux)",
        "inst_s": "Быстрый. Стильный. Твой. Настраиваем систему, ядро, окружение и красивый Limine...",
        "confirm_t": "Подтверждение установки",
        "confirm_b": "Начать установку ChorOS (Chorus Linux)? Выбранный диск/раздел будет отформатирован.",
        "done_t": "ChorOS установлен!",
        "done_b": "ChorOS успешно установлен! Можно перезагружать компьютер.",
    },
    "en": {
        "win_title": "ChorOS (Chorus Linux) Installer",
        "choose_lang_title": "Choose ChorOS Language",
        "choose_lang_sub": "The installer and your installed system will use this language",
        "continue": "Continue →",
        "try_live": "Try Live Session First",
        "steps": ["1. Welcome", "2. Disk & Partitions", "3. Browser", "4. Packages", "5. User Account", "6. Summary", "7. Installing"],
        "back": "← Back",
        "next": "Next →",
        "install_now": "Install ChorOS →",
        "installing": "Installing...",
        "reboot": "Reboot Now",
        "welcome_h": "Welcome to ChorOS (Chorus Linux)",
        "welcome_s": "Fast Arch + CachyOS based Linux distribution with themed Limine bootloader and custom installer.",
        "lang_sec": "INSTALLER & SYSTEM LANGUAGE",
        "kb_sec": "KEYBOARD LAYOUT (SWITCH: ALT + SHIFT)",
        "kb_primary": "Primary layout:",
        "kb_secondary": "Secondary layout:",
        "kb_none": "Single layout only",
        "diag_sec": "SYSTEM CHECK",
        "net_ok": "✓ Internet connected",
        "net_err": "⚠ No internet — please connect!",
        "efi_ok": "✓ Boot mode: UEFI x86_64",
        "efi_warn": "⚠ BIOS mode (UEFI recommended)",
        "limine_ok": "✓ Bootloader: Limine + Windows 11 auto-detect",
        "disk_h": "Disk & Partitions",
        "disk_s": "Choose a clean disk install or safe Dual-boot alongside Windows 11.",
        "erase_card": "Erase Disk (Btrfs + Limine)\nClean install on the selected SSD/HDD",
        "dual_card": "Alongside Windows 11 (Dual-boot)\nSelect existing EFI and target partition",
        "browser_h": "Default Browser",
        "browser_s": "Selected browser will be set as system default and bound to Win + W.",
        "pkg_h": "Packages & Components",
        "pkg_s": "Choose your desktop environment, GPU drivers, and optional apps.",
        "de_sec": "DESKTOP ENVIRONMENT",
        "gpu_sec": "GPU DRIVERS",
        "apps_sec": "OPTIONAL APPLICATIONS",
        "user_h": "User Account",
        "user_s": "Create your administrator user account (wheel).",
        "sum_h": "Installation Summary",
        "sum_s": "Review your choices before formatting and installing ChorOS.",
        "inst_h": "Installing ChorOS (Chorus Linux)",
        "inst_s": "Fast. Stylish. Yours. Configuring kernel, desktop, browser, and Limine...",
        "confirm_t": "Confirm Installation",
        "confirm_b": "Start installing ChorOS (Chorus Linux)? The selected disk/partition will be formatted.",
        "done_t": "ChorOS Installed!",
        "done_b": "ChorOS has been installed successfully! You can reboot now.",
    },
    "uk": {
        "win_title": "Встановлювач ChorOS (Chorus Linux)",
        "choose_lang_title": "Оберіть мову ChorOS",
        "choose_lang_sub": "Цією мовою запуститься встановлювач і налаштується система",
        "continue": "Продовжити →",
        "try_live": "Спочатку спробувати Live",
        "steps": ["1. Вітаємо", "2. Диск і розділи", "3. Браузер", "4. Пакети", "5. Користувач", "6. Підсумок", "7. Встановлення"],
        "back": "← Назад",
        "next": "Далі →",
        "install_now": "Встановити ChorOS →",
        "installing": "Встановлення...",
        "reboot": "Перезавантажити",
        "welcome_h": "Вітаємо у ChorOS (Chorus Linux)",
        "welcome_s": "Швидкий дистрибутив на базі Arch + CachyOS з красивим завантажувачем Limine.",
        "lang_sec": "МОВА ВСТАНОВЛЮВАЧА ТА СИСТЕМИ",
        "kb_sec": "РОЗКЛАДКА КЛАВІАТУРИ (ПЕРЕМИКАННЯ: ALT + SHIFT)",
        "kb_primary": "Основна розкладка:",
        "kb_secondary": "Додаткова розкладка:",
        "kb_none": "Тільки одна розкладка",
        "diag_sec": "ПЕРЕВІРКА СИСТЕМИ",
        "net_ok": "✓ Інтернет підключено",
        "net_err": "⚠ Немає інтернету!",
        "efi_ok": "✓ Режим завантаження: UEFI x86_64",
        "efi_warn": "⚠ Режим BIOS (рекомендовано UEFI)",
        "limine_ok": "✓ Завантажувач: Limine + автовиявлення Windows 11",
        "disk_h": "Диск і розділи",
        "disk_s": "Оберіть чисте встановлення або Dual-boot поруч із Windows 11.",
        "erase_card": "Стерти диск (Btrfs + Limine)\nЧисте встановлення на обраний SSD/HDD",
        "dual_card": "Поруч із Windows 11 (Dual-boot)\nОбрати існуючий EFI та розділ для ChorOS",
        "browser_h": "Браузер за замовчуванням",
        "browser_s": "Обраний браузер відкриватиметься за клавішею Win + W.",
        "pkg_h": "Пакети та компоненти",
        "pkg_s": "Оберіть оточення, драйвери відеокарти та програми.",
        "de_sec": "ОТОЧЕННЯ РОБОЧОГО СТОЛУ",
        "gpu_sec": "ДРАЙВЕРИ ВІДЕОКАРТИ",
        "apps_sec": "ДОДАТКОВІ ПРОГРАМИ",
        "user_h": "Обліковий запис",
        "user_s": "Створіть користувача з правами адміністратора (wheel).",
        "sum_h": "Підсумок перед встановленням",
        "sum_s": "Перевірте параметри перед форматуванням диска.",
        "inst_h": "Встановлення ChorOS (Chorus Linux)",
        "inst_s": "Налаштовуємо систему, ядро, оточення та Limine...",
        "confirm_t": "Підтвердження",
        "confirm_b": "Почати встановлення ChorOS? Обраний диск/розділ буде відформатовано.",
        "done_t": "ChorOS встановлено!",
        "done_b": "ChorOS успішно встановлено! Можна перезавантажувати ПК.",
    },
    "de": {
        "win_title": "ChorOS (Chorus Linux) Installer",
        "choose_lang_title": "Sprache für ChorOS wählen",
        "choose_lang_sub": "Der Installer und das System verwenden diese Sprache",
        "continue": "Weiter →",
        "try_live": "Live-System testen",
        "steps": ["1. Willkommen", "2. Festplatte", "3. Browser", "4. Pakete", "5. Benutzer", "6. Übersicht", "7. Installation"],
        "back": "← Zurück",
        "next": "Weiter →",
        "install_now": "ChorOS installieren →",
        "installing": "Installiere...",
        "reboot": "Neu starten",
        "welcome_h": "Willkommen bei ChorOS (Chorus Linux)",
        "welcome_s": "Schnelle Arch + CachyOS Distribution mit Limine-Bootloader.",
        "lang_sec": "INSTALLER- & SYSTEMSPRACHE",
        "kb_sec": "TASTATURLAYOUT (WECHSEL: ALT + SHIFT)",
        "kb_primary": "Primäres Layout:",
        "kb_secondary": "Zweites Layout:",
        "kb_none": "Nur ein Layout",
        "diag_sec": "SYSTEMPRÜFUNG",
        "net_ok": "✓ Internet verbunden",
        "net_err": "⚠ Kein Internet!",
        "efi_ok": "✓ Startmodus: UEFI x86_64",
        "efi_warn": "⚠ BIOS-Modus (UEFI empfohlen)",
        "limine_ok": "✓ Bootloader: Limine + Windows 11 Erkennung",
        "disk_h": "Festplatte & Partitionen",
        "disk_s": "Saubere Installation oder sicherer Dual-Boot neben Windows 11.",
        "erase_card": "Festplatte löschen (Btrfs + Limine)\nKomplette Installation auf SSD/HDD",
        "dual_card": "Neben Windows 11 (Dual-Boot)\nBestehende EFI- & Zielpartition wählen",
        "browser_h": "Standardbrowser",
        "browser_s": "Der gewählte Browser wird als Standard und auf Win + W gesetzt.",
        "pkg_h": "Pakete & Komponenten",
        "pkg_s": "Desktop, GPU-Treiber und optionale Apps auswählen.",
        "de_sec": "DESKTOP-UMGEBUNG",
        "gpu_sec": "GRAFIKTREIBER",
        "apps_sec": "OPTIONALE APPS",
        "user_h": "Benutzerkonto",
        "user_s": "Administrator-Benutzerkonto erstellen (wheel).",
        "sum_h": "Zusammenfassung",
        "sum_s": "Auswahl vor der Installation prüfen.",
        "inst_h": "ChorOS wird installiert",
        "inst_s": "Kernel, Desktop, Browser und Limine werden eingerichtet...",
        "confirm_t": "Installation bestätigen",
        "confirm_b": "ChorOS jetzt installieren? Das gewählte Ziel wird formatiert.",
        "done_t": "ChorOS installiert!",
        "done_b": "ChorOS wurde erfolgreich installiert!",
    },
    "fr": {
        "win_title": "Installateur ChorOS (Chorus Linux)",
        "choose_lang_title": "Choisir la langue de ChorOS",
        "choose_lang_sub": "L'installateur et le système utiliseront cette langue",
        "continue": "Continuer →",
        "try_live": "Essayer la session Live",
        "steps": ["1. Bienvenue", "2. Disque", "3. Navigateur", "4. Paquets", "5. Utilisateur", "6. Résumé", "7. Installation"],
        "back": "← Retour",
        "next": "Suivant →",
        "install_now": "Installer ChorOS →",
        "installing": "Installation...",
        "reboot": "Redémarrer",
        "welcome_h": "Bienvenue sur ChorOS (Chorus Linux)",
        "welcome_s": "Distribution rapide basée sur Arch + CachyOS avec Limine.",
        "lang_sec": "LANGUE DE L'INSTALLATEUR ET DU SYSTÈME",
        "kb_sec": "CLAVIER (CHANGEMENT : ALT + SHIFT)",
        "kb_primary": "Disposition principale :",
        "kb_secondary": "Disposition secondaire :",
        "kb_none": "Une seule disposition",
        "diag_sec": "VÉRIFICATION DU SYSTÈME",
        "net_ok": "✓ Internet connecté",
        "net_err": "⚠ Pas d'internet !",
        "efi_ok": "✓ Mode UEFI x86_64",
        "efi_warn": "⚠ Mode BIOS (UEFI recommandé)",
        "limine_ok": "✓ Chargeur : Limine + détection Windows 11",
        "disk_h": "Disque et partitions",
        "disk_s": "Installation complète ou Dual-boot avec Windows 11.",
        "erase_card": "Effacer le disque (Btrfs + Limine)\nInstallation propre sur le SSD/HDD",
        "dual_card": "À côté de Windows 11 (Dual-boot)\nChoisir EFI existant et partition cible",
        "browser_h": "Navigateur par défaut",
        "browser_s": "Le navigateur choisi sera lié à Win + W.",
        "pkg_h": "Paquets et composants",
        "pkg_s": "Choisissez votre bureau, pilotes GPU et applications.",
        "de_sec": "ENVIRONNEMENT DE BUREAU",
        "gpu_sec": "PILOTES GRAPHIQUES",
        "apps_sec": "APPLICATIONS OPTIONNELLES",
        "user_h": "Compte utilisateur",
        "user_s": "Créez votre compte administrateur (wheel).",
        "sum_h": "Résumé",
        "sum_s": "Vérifiez vos choix avant l'installation.",
        "inst_h": "Installation de ChorOS",
        "inst_s": "Configuration du noyau, bureau et Limine...",
        "confirm_t": "Confirmer",
        "confirm_b": "Lancer l'installation de ChorOS ?",
        "done_t": "ChorOS installé !",
        "done_b": "ChorOS est installé ! Vous pouvez redémarrer.",
    },
    "es": {
        "win_title": "Instalador de ChorOS (Chorus Linux)",
        "choose_lang_title": "Elige el idioma de ChorOS",
        "choose_lang_sub": "El instalador y el sistema usarán este idioma",
        "continue": "Continuar →",
        "try_live": "Probar sesión Live",
        "steps": ["1. Bienvenida", "2. Disco", "3. Navegador", "4. Paquetes", "5. Usuario", "6. Resumen", "7. Instalación"],
        "back": "← Atrás",
        "next": "Siguiente →",
        "install_now": "Instalar ChorOS →",
        "installing": "Instalando...",
        "reboot": "Reiniciar",
        "welcome_h": "Bienvenido a ChorOS (Chorus Linux)",
        "welcome_s": "Distribución rápida basada en Arch + CachyOS con Limine.",
        "lang_sec": "IDIOMA DEL INSTALADOR Y DEL SISTEMA",
        "kb_sec": "TECLADO (CAMBIO: ALT + SHIFT)",
        "kb_primary": "Distribución principal:",
        "kb_secondary": "Distribución secundaria:",
        "kb_none": "Solo una distribución",
        "diag_sec": "COMPROBACIÓN DEL SISTEMA",
        "net_ok": "✓ Internet conectado",
        "net_err": "⚠ Sin conexión a internet",
        "efi_ok": "✓ Modo UEFI x86_64",
        "efi_warn": "⚠ Modo BIOS (se recomienda UEFI)",
        "limine_ok": "✓ Arranque: Limine + detección de Windows 11",
        "disk_h": "Disco y particiones",
        "disk_s": "Instalación limpia o Dual-boot seguro con Windows 11.",
        "erase_card": "Borrar disco (Btrfs + Limine)\nInstalación limpia en SSD/HDD",
        "dual_card": "Junto a Windows 11 (Dual-boot)\nElegir EFI existente y partición",
        "browser_h": "Navegador predeterminado",
        "browser_s": "El navegador elegido se abrirá con Win + W.",
        "pkg_h": "Paquetes y componentes",
        "pkg_s": "Elige escritorio, drivers GPU y aplicaciones.",
        "de_sec": "ENTORNO DE ESCRITORIO",
        "gpu_sec": "DRIVERS DE VIDEO",
        "apps_sec": "APLICACIONES OPCIONALES",
        "user_h": "Cuenta de usuario",
        "user_s": "Crea tu cuenta de administrador (wheel).",
        "sum_h": "Resumen",
        "sum_s": "Revisa tus opciones antes de instalar.",
        "inst_h": "Instalando ChorOS",
        "inst_s": "Configurando kernel, escritorio y Limine...",
        "confirm_t": "Confirmar instalación",
        "confirm_b": "¿Iniciar instalación de ChorOS?",
        "done_t": "¡ChorOS instalado!",
        "done_b": "¡ChorOS se instaló correctamente! Ya puedes reiniciar.",
    },
    "pl": {
        "win_title": "Instalator ChorOS (Chorus Linux)",
        "choose_lang_title": "Wybierz język ChorOS",
        "choose_lang_sub": "Instalator i system będą używać tego języka",
        "continue": "Dalej →",
        "try_live": "Najpierw przetestuj Live",
        "steps": ["1. Powitanie", "2. Dysk", "3. Przeglądarka", "4. Pakiety", "5. Użytkownik", "6. Podsumowanie", "7. Instalacja"],
        "back": "← Wstecz",
        "next": "Dalej →",
        "install_now": "Zainstaluj ChorOS →",
        "installing": "Instalowanie...",
        "reboot": "Uruchom ponownie",
        "welcome_h": "Witamy w ChorOS (Chorus Linux)",
        "welcome_s": "Szybka dystrybucja Arch + CachyOS z bootloaderem Limine.",
        "lang_sec": "JĘZYK INSTALATORA I SYSTEMU",
        "kb_sec": "UKŁAD KLAWIATURY (ZMIANA: ALT + SHIFT)",
        "kb_primary": "Główny układ:",
        "kb_secondary": "Dodatkowy układ:",
        "kb_none": "Tylko jeden układ",
        "diag_sec": "SPRAWDZENIE SYSTEMU",
        "net_ok": "✓ Połączono z internetem",
        "net_err": "⚠ Brak internetu!",
        "efi_ok": "✓ Tryb UEFI x86_64",
        "efi_warn": "⚠ Tryb BIOS (zalecane UEFI)",
        "limine_ok": "✓ Bootloader: Limine + wykrywanie Windows 11",
        "disk_h": "Dysk i partycje",
        "disk_s": "Czysta instalacja lub Dual-boot obok Windows 11.",
        "erase_card": "Wyczyść dysk (Btrfs + Limine)\nPełna instalacja na SSD/HDD",
        "dual_card": "Obok Windows 11 (Dual-boot)\nWybierz istniejące EFI i partycję",
        "browser_h": "Domyślna przeglądarka",
        "browser_s": "Wybrana przeglądarka będzie przypisana do Win + W.",
        "pkg_h": "Pakiety i komponenty",
        "pkg_s": "Wybierz środowisko, sterowniki GPU i aplikacje.",
        "de_sec": "ŚRODOWISKO GRAFICZNE",
        "gpu_sec": "STEROWNIKI GPU",
        "apps_sec": "DODATKOWE APLIKACJE",
        "user_h": "Konto użytkownika",
        "user_s": "Utwórz konto administratora (wheel).",
        "sum_h": "Podsumowanie",
        "sum_s": "Sprawdź ustawienia przed instalacją.",
        "inst_h": "Instalowanie ChorOS",
        "inst_s": "Konfiguracja jądra, pulpitu i Limine...",
        "confirm_t": "Potwierdzenie",
        "confirm_b": "Rozpocząć instalację ChorOS?",
        "done_t": "ChorOS zainstalowany!",
        "done_b": "ChorOS został pomyślnie zainstalowany!",
    },
    "tr": {
        "win_title": "ChorOS (Chorus Linux) Kurulumu",
        "choose_lang_title": "ChorOS Dilini Seçin",
        "choose_lang_sub": "Kurulum ve sistem bu dili kullanacaktır",
        "continue": "Devam Et →",
        "try_live": "Önce Live Dene",
        "steps": ["1. Hoş Geldiniz", "2. Disk", "3. Tarayıcı", "4. Paketler", "5. Kullanıcı", "6. Özet", "7. Kurulum"],
        "back": "← Geri",
        "next": "İleri →",
        "install_now": "ChorOS Kur →",
        "installing": "Kuruluyor...",
        "reboot": "Yeniden Başlat",
        "welcome_h": "ChorOS'a Hoş Geldiniz (Chorus Linux)",
        "welcome_s": "Limine önyükleyicili hızlı Arch + CachyOS tabanlı dağıtım.",
        "lang_sec": "KURULUM VE SİSTEM DİLİ",
        "kb_sec": "KLAVYE DÜZENİ (DEĞİŞTİRME: ALT + SHIFT)",
        "kb_primary": "Birincil düzen:",
        "kb_secondary": "İkincil düzen:",
        "kb_none": "Sadece tek düzen",
        "diag_sec": "SİSTEM KONTROLÜ",
        "net_ok": "✓ İnternet bağlı",
        "net_err": "⚠ İnternet bağlantısı yok!",
        "efi_ok": "✓ UEFI x86_64 modu",
        "efi_warn": "⚠ BIOS modu (UEFI önerilir)",
        "limine_ok": "✓ Önyükleyici: Limine + Windows 11 algılama",
        "disk_h": "Disk ve Bölümler",
        "disk_s": "Temiz kurulum veya Windows 11 yanında Dual-boot seçin.",
        "erase_card": "Diski Sil (Btrfs + Limine)\nSeçilen diske temiz kurulum",
        "dual_card": "Windows 11 Yanına (Dual-boot)\nMevcut EFI ve hedef bölümü seç",
        "browser_h": "Varsayılan Tarayıcı",
        "browser_s": "Seçilen tarayıcı Win + W kısayoluna atanır.",
        "pkg_h": "Paketler ve Bileşenler",
        "pkg_s": "Masaüstü ortamı, GPU sürücüsü ve uygulamaları seçin.",
        "de_sec": "MASAÜSTÜ ORTAMI",
        "gpu_sec": "GPU SÜRÜCÜLERİ",
        "apps_sec": "EK UYGULAMALAR",
        "user_h": "Kullanıcı Hesabı",
        "user_s": "Yönetici hesabınızı oluşturun (wheel).",
        "sum_h": "Kurulum Özeti",
        "sum_s": "Kuruluma başlamadan önce seçimleri kontrol edin.",
        "inst_h": "ChorOS Kuruluyor",
        "inst_s": "Çekirdek, masaüstü ve Limine yapılandırılıyor...",
        "confirm_t": "Kurulumu Onayla",
        "confirm_b": "ChorOS kurulumu başlatılsın mı?",
        "done_t": "ChorOS Kuruldu!",
        "done_b": "ChorOS başarıyla kuruldu! Yeniden başlatabilirsiniz.",
    },
}

QSS = """
QMainWindow, QDialog, QWidget#root {
    background-color: #0b0f1a;
    color: #e2e8f0;
    font-family: "Inter", "Noto Sans", sans-serif;
    font-size: 13px;
}
QFrame#sidebar { background-color: #0f1422; border-right: 1px solid #1e293b; }
QFrame#footer { background-color: #0f1422; border-top: 1px solid #1e293b; }
QFrame#panel { background-color: #131826; }
QLabel#brandTitle { font-size: 20px; font-weight: 800; color: #00f5d4; }
QLabel#brandSub { font-size: 11px; color: #94a3b8; }
QLabel#stepTitle { font-size: 20px; font-weight: 700; color: #f8fafc; }
QLabel#stepSub { font-size: 12px; color: #94a3b8; }
QLabel#sectionLabel { font-size: 11px; font-weight: 700; color: #38bdf8; letter-spacing: 1px; }
QPushButton#navBtn {
    text-align: left; padding: 10px 14px; border-radius: 10px;
    border: 1px solid transparent; background-color: transparent;
    color: #94a3b8; font-weight: 500;
}
QPushButton#navBtn:hover { background-color: #172033; color: #e2e8f0; }
QPushButton#navBtn[active="true"] {
    background-color: #15263d; border: 1px solid #00d4ff;
    color: #00f5d4; font-weight: 700;
}
QPushButton#navBtn[done="true"] { color: #cbd5e1; }
QPushButton#card {
    text-align: left; padding: 11px 14px; border-radius: 12px;
    background-color: #182034; border: 1px solid #26334f; color: #e2e8f0;
}
QPushButton#card:hover { background-color: #1e2942; border-color: #38bdf8; }
QPushButton#card[selected="true"] {
    background-color: #162942; border: 2px solid #00f5d4; color: #ffffff;
}
QPushButton#primaryBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00c9b7, stop:0.55 #2b8cff, stop:1 #8b5cf6);
    color: #ffffff; border: none; border-radius: 10px; padding: 9px 20px; font-weight: 700;
}
QPushButton#primaryBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00e5d0, stop:0.55 #429eff, stop:1 #9d74ff);
}
QPushButton#primaryBtn:disabled { background: #1e293b; color: #64748b; }
QPushButton#secondaryBtn {
    background-color: #1b2438; color: #e2e8f0; border: 1px solid #2d3c5c;
    border-radius: 10px; padding: 9px 18px; font-weight: 600;
}
QPushButton#secondaryBtn:hover { background-color: #24314d; border-color: #38bdf8; }
QPushButton#secondaryBtn:disabled { color: #475569; border-color: #1e293b; }
QFrame#infoBox { background-color: #172034; border: 1px solid #26334f; border-radius: 12px; padding: 10px; }
QFrame#accentBox { background-color: #112636; border: 1px solid #0ea5e9; border-radius: 12px; }
QFrame#subPill {
    background-color: #121b2e; border: 1px solid #263554; border-radius: 12px;
}
QFrame#subPill[selected="true"] {
    background-color: #162942; border: 2px solid #00f5d4;
}
QPushButton#subCardBtn {
    background: transparent; color: #cbd5e1; border: none; text-align: left;
    padding: 10px 12px 6px 12px; font-weight: 600;
}
QPushButton#subCardBtn[selected="true"] { color: #ffffff; }
QCheckBox#subCheck {
    color: #94a3b8; font-size: 12px; font-weight: 600; spacing: 8px;
    padding: 4px 12px 10px 12px;
}
QCheckBox#subCheck:checked { color: #00f5d4; }
QCheckBox#subCheck:disabled { color: #64748b; }
QCheckBox#subCheck::indicator {
    width: 15px; height: 15px; border-radius: 4px;
    border: 1px solid #3b4f75; background-color: #0b0f1a;
}
QCheckBox#subCheck::indicator:checked {
    background-color: #00f5d4; border-color: #00f5d4;
}
QCheckBox#subCheck::indicator:checked:disabled {
    background-color: #164e63; border-color: #0e7490;
}
QLineEdit, QComboBox, QSpinBox {
    background-color: #0b0f1a; color: #f8fafc; border: 1px solid #2a3959;
    border-radius: 10px; padding: 8px 12px; font-size: 13px;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus { border-color: #00f5d4; }
QComboBox QAbstractItemView {
    background-color: #0f1422; color: #f1f5f9;
    selection-background-color: #1d3557; selection-color: #00f5d4;
}
QProgressBar {
    background-color: #0b0f1a; border: 1px solid #26334f; border-radius: 8px;
    height: 16px; text-align: center; color: #ffffff; font-weight: 700;
}
QProgressBar::chunk {
    border-radius: 7px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00f5d4, stop:0.5 #2ea8ff, stop:1 #8a5cff);
}
QPlainTextEdit#logView {
    background-color: #090c14; color: #94a3b8; border: 1px solid #1e293b;
    border-radius: 10px; font-family: "JetBrainsMono Nerd Font", monospace; font-size: 11px; padding: 8px;
}
QScrollArea { border: none; background: transparent; }
"""

DEFAULT_MIRRORLIST = """## ChorOS (Chorus Linux) default Arch Linux mirrors
Server = https://mirror.yandex.ru/archlinux/$repo/os/$arch
Server = https://mirror.rackspace.com/archlinux/$repo/os/$arch
Server = https://fastly.mirror.pkgbuild.com/$repo/os/$arch
Server = https://mirror.osbeck.com/archlinux/$repo/os/$arch
Server = https://geo.mirror.pkgbuild.com/$repo/os/$arch
"""

BROWSERS = [
    ("astra-browser-bin", "Astra Browser", "AdBlock + Low RAM · TheLol1k", "browsers/astra-browser.png",
     "Основной браузер ChorOS: встроенный AdBlock, оптимизация ОЗУ и тёмный стиль."),
    ("astra-lite-bin", "Astra Lite", "Ultra-light · Luna Theme", "browsers/astra-lite.png",
     "Облегчённая версия Astra с минимальным потреблением памяти."),
    ("floria-bin", "Floria Browser", "Tab Sets · BellienSystem", "browsers/floria.png",
     "Браузер от BellienSystem с умными наборами вкладок для работы, учёбы и игр."),
    ("firefox", "Mozilla Firefox", "Classic · Arch extra", "browsers/firefox.png",
     "Классический открытый браузер из официальных репозиториев Arch Linux."),
]

DES = [
    ("kde", "KDE Plasma", "Breeze Dark + ChorOS Start Icon (Noctalia Login)",
     ["plasma-meta", "noctalia-greeter", "konsole", "kde-gtk-config", "breeze-gtk"]),
    ("hyprland", "Hyprland + Noctalia", "Wayland tiling + Noctalia Shell & Login + 10 WS",
     ["hyprland", "noctalia", "noctalia-greeter", "choros-hyprland", "xdg-desktop-portal-hyprland", "xdg-desktop-portal-gtk", "polkit-kde-agent", "qt6ct", "brightnessctl", "swaybg", "grim", "slurp", "wl-clipboard", "wofi"]),
    ("gnome", "GNOME", "Clean dark UI (Noctalia Login)",
     ["gnome", "gnome-tweaks", "gnome-themes-extra", "noctalia-greeter"]),
    ("xfce", "Xfce", "Ultra-fast lightweight desktop (Noctalia Login)",
     ["xfce4", "xfce4-goodies", "xfce4-whiskermenu-plugin", "xorg-server", "xorg-xinit", "network-manager-applet", "polkit-gnome", "gnome-themes-extra", "adwaita-icon-theme", "noctalia-greeter"]),
]

GPUS = [
    ("nvidia", "NVIDIA (RTX / GTX 16xx+)", "nvidia-open-dkms · Turing & newer",
     ["nvidia-open-dkms", "nvidia-utils", "lib32-nvidia-utils", "nvidia-settings", "mesa", "lib32-mesa"]),
    ("nvidia-580xx", "NVIDIA Legacy (GTX 10xx / 9xx)", "nvidia-580xx-dkms · Pascal & Maxwell",
     ["nvidia-580xx-dkms", "nvidia-580xx-utils", "lib32-nvidia-580xx-utils", "nvidia-580xx-settings", "mesa", "lib32-mesa"]),
    ("nvidia-470xx", "NVIDIA Old (GTX 7xx / 6xx)", "nvidia-470xx-dkms · Kepler",
     ["nvidia-470xx-dkms", "nvidia-470xx-utils", "lib32-nvidia-470xx-utils", "nvidia-470xx-settings", "mesa", "lib32-mesa"]),
    ("amd", "AMD Radeon", "Mesa + Vulkan RADV + lib32",
     ["mesa", "lib32-mesa", "vulkan-radeon", "lib32-vulkan-radeon", "xf86-video-amdgpu"]),
    ("intel", "Intel / VM", "Mesa + Vulkan Intel",
     ["mesa", "lib32-mesa", "vulkan-intel", "lib32-vulkan-intel"]),
]

DEFAULT_TZ_BY_LANG = {
    "ru": "Europe/Moscow",
    "uk": "Europe/Kyiv",
    "de": "Europe/Berlin",
    "fr": "Europe/Paris",
    "es": "Europe/Madrid",
    "pl": "Europe/Warsaw",
    "tr": "Europe/Istanbul",
    "en": "UTC",
}

FALLBACK_TIMEZONES = [
    "UTC", "Europe/Moscow", "Europe/Samara", "Asia/Yekaterinburg", "Asia/Novosibirsk",
    "Asia/Vladivostok", "Europe/Minsk", "Europe/Kyiv", "Asia/Almaty", "Asia/Tashkent",
    "Asia/Tbilisi", "Asia/Yerevan", "Asia/Baku", "Europe/London", "Europe/Berlin",
    "Europe/Paris", "Europe/Madrid", "Europe/Warsaw", "Europe/Istanbul", "Europe/Rome",
    "America/New_York", "America/Chicago", "America/Denver", "America/Los_Angeles",
    "America/Toronto", "America/Sao_Paulo", "Asia/Dubai", "Asia/Kolkata", "Asia/Bangkok",
    "Asia/Singapore", "Asia/Tokyo", "Asia/Seoul", "Asia/Shanghai", "Australia/Sydney",
]

OPTIONAL_APPS = [
    ("discord", "Discord", ["discord"], True),
    ("telegram", "Telegram", ["telegram-desktop", "webkitgtk-6.0", "webkit2gtk-4.1"], True),
    ("steam", "Steam", ["steam", "gamemode", "lib32-gamemode", "mangohud", "lib32-mangohud", "lib32-mesa", "lib32-gtk3", "lib32-libpulse", "xorg-fonts-misc"], True),
    ("spotify", "Spotify", ["spotify-launcher"], False),
]

AI_AND_TOOLS = [
    ("choros-store", "ChorOS Store", "Маркет приложений из AUR/Pacman", ["choros-store"], True),
    ("opencode", "OpenCode", "Бесплатный ИИ-агент для вашей системы", ["opencode-desktop"], False),
    ("chatgpt", "ChatGPT", "ИИ-агент от OpenAI Codex + ChatGPT", ["chatgpt-desktop"], False),
    ("claude", "Claude", "ИИ-агент для компьютера от Anthropic\n+ чат с Claude", ["claude-desktop"], False),
    ("antigravity", "Antigravity", "ИИ-агент для компьютера от Google", ["antigravity"], False),
    ("zapret", "Zapret", "Обход блокировок Discord и YouTube в России\n(service.sh в меню приложений)", ["nftables"], False),
    ("wine", "Wine", "Прослойка для запуска .exe и .bat приложений\n(почти не влияет на производительность)", ["wine", "wine-mono", "wine-gecko", "winetricks"], False),
]

ZAPRET_ICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" fill="none">
  <rect width="128" height="128" rx="28" fill="#0b1020"/>
  <path d="M64 18L104 34V62C104 86.5 87 104.5 64 112C41 104.5 24 86.5 24 62V34L64 18Z" stroke="#00f5d4" stroke-width="6" fill="#132238"/>
  <path d="M70 38L44 68H63L58 92L84 62H65L70 38Z" fill="#00f5d4"/>
</svg>
"""

BASE_PACKAGES = [
    "base", "base-devel", "linux-cachyos", "linux-cachyos-headers", "linux-firmware",
    "amd-ucode", "intel-ucode", "archlinux-keyring", "cachyos-keyring", "cachyos-mirrorlist",
    "cachyos-v3-mirrorlist", "cachyos-settings", "ananicy-cpp", "yay",
    "limine", "efibootmgr", "choros-branding", "choros-wallpapers",
    "choros-limine-theme", "choros-settings", "choros-welcome",
    "python-gobject", "python-cairo", "python-pillow", "gtk4", "libadwaita", "gtk4-layer-shell",
    "webkitgtk-6.0", "webkit2gtk-4.1",
    "networkmanager", "bluez", "bluez-utils", "wireless-regdb", "iw", "usb_modeswitch", "usbutils",
    "pipewire", "pipewire-alsa", "pipewire-pulse", "pipewire-jack", "wireplumber",
    "sof-firmware", "cups", "btrfs-progs", "ntfs-3g", "exfatprogs", "dosfstools",
    "os-prober", "gvfs", "udisks2", "psmisc", "pciutils", "xorg-xrandr",
    "alacritty", "libnotify", "python", "nano", "vim", "mousepad", "kcalc", "kolourpaint",
    "dolphin", "gparted", "gwenview", "vlc", "ark", "okular", "spectacle",
    "7zip", "unrar", "unzip", "zip", "fastfetch", "btop", "git", "curl", "wget",
    "sudo", "xdg-user-dirs", "noto-fonts", "noto-fonts-cjk", "noto-fonts-emoji", "noto-fonts-extra",
    "unicode-emoji", "ttf-jetbrains-mono-nerd", "ttf-nerd-fonts-symbols", "ttf-nerd-fonts-symbols-mono",
    "otf-font-awesome", "ttf-dejavu", "ttf-liberation", "ttf-roboto", "ttf-roboto-mono",
    "ttf-opensans", "ttf-ubuntu-font-family", "ttf-fira-sans", "ttf-fira-code", "ttf-cascadia-code",
    "ttf-carlito", "ttf-caladea", "ttf-croscore", "gnu-free-fonts", "inter-font"
]


def load_timezones():
    tzs = set()
    tab = Path("/usr/share/zoneinfo/zone1970.tab")
    if tab.exists():
        for line in tab.read_text(errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) >= 3 and Path("/usr/share/zoneinfo", parts[2]).is_file():
                tzs.add(parts[2])
    if not tzs:
        tzs.update(FALLBACK_TIMEZONES)
    tzs.add("UTC")
    return sorted(tzs)


def detect_gpu():
    """Auto-detect GPU in Live ISO via lspci and return (driver_key, human_label)."""
    try:
        out = subprocess.check_output(["lspci"], text=True, stderr=subprocess.DEVNULL)
    except Exception:
        return ("intel", "Unknown GPU")

    gpus = []
    for line in out.splitlines():
        if re.search(r"(VGA compatible controller|3D controller|Display controller):", line, re.I):
            desc = line.split(":", 2)[-1].strip()
            gpus.append(desc)

    if not gpus:
        return ("intel", "Generic / VM")

    # Prefer discrete NVIDIA or AMD GPU on hybrid laptops
    def classify_nvidia(name):
        up = name.upper()
        # Modern Turing+ (RTX 20xx–50xx, GTX 16xx, TU/GA/AD/GB, RTX A/Ada/Blackwell, MX450/550/570, T400/T600/T1000)
        if re.search(r"\b(RTX|GTX\s*16\d\d|MX[45]\d\d|T[46]00|T1000|TU\d\d\d|GA\d\d\d|AD\d\d\d|GB\d\d\d)\b", up):
            return "nvidia"
        # Pascal & Maxwell (GTX 10xx, GTX 9xx, GTX 750/745, GT 1030, MX110–350, GP/GM chips, Quadro P/M)
        if re.search(r"\b(GTX\s*10\d\d|GT\s*1030|GTX\s*9\d\d|GTX\s*750|GTX\s*745|MX[123]\d\d|GP\d\d\d|GM\d\d\d|QUADRO\s*[PM])\b", up):
            return "nvidia-580xx"
        # Kepler (GTX 7xx except 750/745, GTX 6xx, GT 7xx/6xx, GK chips)
        if re.search(r"\b(GTX\s*[67]\d\d|GT\s*[67]\d\d|GK\d\d\d|QUADRO\s*K)\b", up):
            return "nvidia-470xx"
        return "nvidia"

    for g in gpus:
        if "NVIDIA" in g.upper():
            return (classify_nvidia(g), g)
    for g in gpus:
        if re.search(r"AMD|ATI|RADEON", g, re.I):
            return ("amd", g)
    return ("intel", gpus[0])


def detect_live_disk():
    """Return parent disk (/dev/sdX) of the running Live ISO so we never offer to erase it."""
    for mp in ("/run/archiso/bootmnt", "/run/archiso/airootfs"):
        try:
            src = subprocess.check_output(["findmnt", "-n", "-o", "SOURCE", mp], text=True, stderr=subprocess.DEVNULL).strip()
            src = re.sub(r"\[.*\]$", "", src)
            if src.startswith("/dev/"):
                pk = subprocess.check_output(["lsblk", "-no", "pkname", src], text=True, stderr=subprocess.DEVNULL).strip()
                if pk:
                    return f"/dev/{pk.splitlines()[0].strip()}"
                return src
        except Exception:
            pass
    return None


def detect_disks():
    live_disk = detect_live_disk()
    try:
        out = subprocess.check_output(["lsblk", "-J", "-d", "-b", "-o", "NAME,SIZE,MODEL,TYPE"], text=True, stderr=subprocess.DEVNULL)
        disks = []
        for d in json.loads(out).get("blockdevices", []):
            if d.get("type") == "disk" and not d["name"].startswith(("loop", "sr", "zram")):
                dev = f"/dev/{d['name']}"
                if live_disk and dev == live_disk:
                    continue
                size_b = int(d.get("size") or 0)
                if size_b < 8 * 1024**3:
                    continue
                gb = size_b / (1024**3)
                model = (d.get("model") or "Disk").strip()
                disks.append((dev, f"{dev} — {gb:.1f} GB ({model})"))
        return disks
    except Exception:
        return []


def probe_efi_info(dev, existing_mp=None):
    """Return (free_mb, has_windows_efi) for a FAT32 partition."""
    free_mb = None
    has_win = False
    tmp_mnt = None
    check_dir = existing_mp if (existing_mp and os.path.isdir(existing_mp)) else None
    try:
        if not check_dir and os.geteuid() == 0:
            tmp_mnt = f"/tmp/choros-probe-{os.path.basename(dev)}"
            os.makedirs(tmp_mnt, exist_ok=True)
            if subprocess.run(["mount", "-o", "ro", dev, tmp_mnt], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0:
                check_dir = tmp_mnt
        if check_dir:
            st = os.statvfs(check_dir)
            free_mb = int((st.f_bavail * st.f_frsize) / (1024 * 1024))
            efi_dir = Path(check_dir) / "EFI"
            if not efi_dir.exists():
                efi_dir = Path(check_dir) / "efi"
            if efi_dir.exists():
                for root_d, _, files in os.walk(efi_dir):
                    if any(f.lower() == "bootmgfw.efi" for f in files):
                        has_win = True
                        break
    except Exception:
        pass
    finally:
        if tmp_mnt and os.path.isdir(tmp_mnt):
            subprocess.run(["umount", tmp_mnt], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                os.rmdir(tmp_mnt)
            except Exception:
                pass
    return free_mb, has_win


def detect_partitions_detailed():
    live_disk = detect_live_disk()
    try:
        out = subprocess.check_output(
            ["lsblk", "-J", "-l", "-b", "-o", "NAME,PKNAME,SIZE,FSTYPE,PARTTYPENAME,LABEL,MOUNTPOINT,TYPE"],
            text=True, stderr=subprocess.DEVNULL
        )
        parts = []
        for p in json.loads(out).get("blockdevices", []):
            if p.get("type") != "part":
                continue
            pk = p.get("pkname") or ""
            parent_dev = f"/dev/{pk}" if pk else ""
            if live_disk and parent_dev == live_disk:
                continue
            dev = f"/dev/{p['name']}"
            size_b = int(p.get("size") or 0)
            size_gb = size_b / (1024**3)
            fs = (p.get("fstype") or "").lower()
            pt_name = (p.get("parttypename") or "").lower()
            label = (p.get("label") or "").strip()
            mp = p.get("mountpoint") or ""
            is_efi = (fs == "vfat") and ("efi" in pt_name or size_b <= 2 * 1024**3)
            free_mb, has_win_efi = (None, False)
            if is_efi:
                free_mb, has_win_efi = probe_efi_info(dev, mp)
            is_win_ntfs = (fs == "ntfs") and (size_b >= 18 * 1024**3)

            tags = []
            if has_win_efi:
                tags.append("Windows EFI")
            elif is_efi:
                tags.append("EFI")
            if free_mb is not None:
                tags.append(f"free {free_mb} MB")
            if is_win_ntfs:
                tags.append("Windows / NTFS")
            elif fs:
                tags.append(fs)
            else:
                tags.append("unformatted")
            if label:
                tags.append(label)

            size_str = f"{size_b / (1024**2):.0f} MB" if size_b < 1024**3 else f"{size_gb:.1f} GB"
            display = f"{dev} — {size_str} [{' · '.join(tags)}]"
            parts.append({
                "dev": dev,
                "disk": parent_dev,
                "size_b": size_b,
                "size_gb": size_gb,
                "fstype": fs or "unformatted",
                "is_efi": is_efi,
                "has_win_efi": has_win_efi,
                "free_mb": free_mb,
                "is_win_ntfs": is_win_ntfs,
                "label": label,
                "mountpoint": mp,
                "display": display,
            })
        return parts
    except Exception:
        return []


def detect_partitions():
    return [(p["dev"], p["display"]) for p in detect_partitions_detailed()]


def detect_unallocated_spaces(min_gb=16.0):
    """Find contiguous unallocated free regions (>= min_gb) across non-live disks."""
    spaces = []
    min_b = int(min_gb * (1024**3))
    for disk, disk_label in detect_disks():
        try:
            out = subprocess.check_output(
                ["parted", "-ms", disk, "unit", "B", "print", "free"],
                text=True, stderr=subprocess.DEVNULL
            )
            pttype = "gpt"
            for line in out.splitlines():
                if line.startswith(disk + ":"):
                    cols = line.split(":")
                    if len(cols) >= 6:
                        pttype = cols[5].strip().lower()
                elif ":free;" in line:
                    cols = line.rstrip(";").split(":")
                    if len(cols) >= 5:
                        start_b = int(cols[1].rstrip("B"))
                        end_b = int(cols[2].rstrip("B"))
                        size_b = int(cols[3].rstrip("B"))
                        if size_b >= min_b:
                            spaces.append({
                                "disk": disk,
                                "pttype": pttype,
                                "start_b": start_b,
                                "end_b": end_b,
                                "size_b": size_b,
                                "size_gb": size_b / (1024**3),
                                "display": f"{disk} — {size_b / (1024**3):.1f} GB свободного места ({pttype.upper()})",
                            })
        except Exception:
            continue
    return spaces


def probe_ntfs_shrinkable(part_info):
    """Inspect NTFS partition with ntfsresize --info to determine safe shrink range."""
    dev = part_info["dev"]
    size_b = part_info["size_b"]
    res = {
        "ok": False,
        "hibernated": False,
        "min_win_b": size_b,
        "max_choros_gb": 0,
        "error": "",
    }
    if os.geteuid() != 0 or not shutil.which("ntfsresize"):
        # Fallback estimate for non-root preview testing
        max_gb = max(0, int((size_b / (1024**3)) - 25))
        if max_gb >= 20:
            res.update(ok=True, min_win_b=int(size_b - max_gb * (1024**3)), max_choros_gb=max_gb)
        else:
            res["error"] = "Недостаточно места для сжатия"
        return res

    # Temporarily unmount if mounted in Live session so ntfsresize can probe safely
    was_mp = part_info.get("mountpoint")
    if was_mp:
        subprocess.run(["umount", dev], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    proc = subprocess.run(
        ["ntfsresize", "--info", "--force", "-b", dev],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace"
    )
    out = proc.stdout or ""
    low = out.lower()
    if "hibernated" in low or "fast restart" in low or "fast startup" in low:
        res["hibernated"] = True
        res["error"] = "Windows в режиме быстрого запуска / гибернации"
        return res
    if proc.returncode != 0:
        if "dirty" in low or "chkdsk" in low or "inconsistent" in low:
            res["error"] = "Файловая система Windows помечена как грязная (нужен перезапуск Windows)"
        else:
            res["error"] = "Не удалось проанализировать раздел NTFS"
        return res

    m = re.search(r"You might resize at\s+(\d+)\s+bytes", out)
    if not m:
        res["error"] = "Не удалось определить минимальный размер NTFS"
        return res
    min_ntfs_b = int(m.group(1))
    # Leave at least +12 GiB headroom for Windows updates/pagefile + 1 GiB for ChorOS ESP
    safe_win_min_b = min_ntfs_b + 12 * (1024**3)
    avail_for_choros_b = size_b - safe_win_min_b
    max_choros_gb = int(avail_for_choros_b // (1024**3))
    if max_choros_gb < 20:
        res["error"] = f"Слишком мало свободного места внутри Windows (доступно ~{max(0, max_choros_gb)} ГБ, нужно минимум 20 ГБ)"
        return res
    res.update(ok=True, min_win_b=safe_win_min_b, max_choros_gb=max_choros_gb)
    return res


def get_disk_pttype(disk):
    try:
        out = subprocess.check_output(["blkid", "-s", "PTTYPE", "-o", "value", disk], text=True, stderr=subprocess.DEVNULL).strip().lower()
        if out:
            return out
    except Exception:
        pass
    try:
        out = subprocess.check_output(["parted", "-ms", disk, "print"], text=True, stderr=subprocess.DEVNULL)
        for line in out.splitlines():
            if line.startswith(disk + ":"):
                cols = line.split(":")
                if len(cols) >= 6:
                    return cols[5].strip().lower()
    except Exception:
        pass
    return "gpt"


def get_part_number(dev):
    base = os.path.basename(dev)
    pfile = Path(f"/sys/class/block/{base}/partition")
    if pfile.exists():
        return int(pfile.read_text().strip())
    m = re.search(r"(\d+)$", dev)
    if m:
        return int(m.group(1))
    raise RuntimeError(f"Cannot determine partition number for {dev}")


def get_part_bounds_bytes(disk, part_num):
    """Return (start_b, end_b, size_b) of partition number `part_num` on `disk`."""
    out = subprocess.check_output(["parted", "-ms", disk, "unit", "B", "print"], text=True, stderr=subprocess.DEVNULL)
    for line in out.splitlines():
        cols = line.rstrip(";").split(":")
        if cols and cols[0].isdigit() and int(cols[0]) == part_num and len(cols) >= 4:
            return int(cols[1].rstrip("B")), int(cols[2].rstrip("B")), int(cols[3].rstrip("B"))
    raise RuntimeError(f"Could not read partition bounds for {disk} part {part_num}")


def list_disk_part_devs(disk):
    out = subprocess.check_output(["lsblk", "-nrpo", "NAME,TYPE", disk], text=True, stderr=subprocess.DEVNULL)
    return {line.split()[0] for line in out.splitlines() if len(line.split()) >= 2 and line.split()[1] == "part"}


def unmount_device(dev):
    try:
        mps = subprocess.check_output(["findmnt", "-n", "-o", "TARGET", dev], text=True, stderr=subprocess.DEVNULL).splitlines()
        for mp in mps:
            mp = mp.strip()
            if mp:
                subprocess.run(["umount", "-l", mp], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass
    subprocess.run(["swapoff", dev], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def check_internet():
    return subprocess.run(
        ["curl", "-fsS", "--max-time", "4", "https://archlinux.org"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    ).returncode == 0


def detect_ram_gb():
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemTotal:"):
                kb = int(line.split()[1])
                return kb / (1024 * 1024)
    except Exception:
        pass
    return 0.0


class PartitionSplitBar(QWidget):
    """Interactive visual disk bar: drag the divider directly on the bar to choose how much space ChorOS gets."""
    valueChanged = pyqtSignal(int)

    def __init__(self, left_label="Windows", left_color="#2563eb", left_color_dark="#1e3a8a", parent=None):
        super().__init__(parent)
        self.left_label = left_label
        self.left_color = QColor(left_color)
        self.left_color_dark = QColor(left_color_dark)
        self.total_gb = 100.0
        self.min_left_gb = 20.0
        self.min_choros_gb = 20
        self.max_choros_gb = 80
        self.choros_gb = 40
        self._dragging = False
        self._hover_handle = False
        self._enabled_bar = True
        self.setMinimumHeight(60)
        self.setMaximumHeight(64)
        self.setMouseTracking(True)

    def configure(self, total_gb, min_choros_gb, max_choros_gb, value_gb, min_left_gb=0.0, enabled=True):
        self.total_gb = max(1.0, float(total_gb))
        self.min_choros_gb = max(1, int(min_choros_gb))
        self.max_choros_gb = max(self.min_choros_gb, int(max_choros_gb))
        self.min_left_gb = max(0.0, min(self.total_gb, float(min_left_gb)))
        self.choros_gb = max(self.min_choros_gb, min(self.max_choros_gb, int(value_gb)))
        self._enabled_bar = bool(enabled)
        self.setCursor(Qt.CursorShape.SizeHorCursor if self._enabled_bar else Qt.CursorShape.ArrowCursor)
        self.update()

    def setValue(self, val):
        clamped = max(self.min_choros_gb, min(self.max_choros_gb, int(val)))
        if clamped != self.choros_gb:
            self.choros_gb = clamped
            self.update()

    def _split_x(self):
        pad = 10.0
        inner_w = max(1.0, self.width() - 2 * pad)
        left_gb = max(0.0, self.total_gb - self.choros_gb)
        frac = max(0.0, min(1.0, left_gb / self.total_gb))
        return pad + frac * inner_w

    def _update_from_x(self, x):
        if not self._enabled_bar:
            return
        pad = 10.0
        inner_w = max(1.0, self.width() - 2 * pad)
        frac = max(0.0, min(1.0, (x - pad) / inner_w))
        left_gb = frac * self.total_gb
        new_choros = int(round(self.total_gb - left_gb))
        new_choros = max(self.min_choros_gb, min(self.max_choros_gb, new_choros))
        if new_choros != self.choros_gb:
            self.choros_gb = new_choros
            self.update()
            self.valueChanged.emit(self.choros_gb)

    def mousePressEvent(self, event):
        if self._enabled_bar and event.button() == Qt.MouseButton.LeftButton:
            self._dragging = True
            self._update_from_x(event.position().x())
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._enabled_bar:
            x = event.position().x()
            if self._dragging:
                self._update_from_x(x)
            else:
                near = abs(x - self._split_x()) <= 16
                if near != self._hover_handle:
                    self._hover_handle = near
                    self.update()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._dragging:
            self._dragging = False
            self.update()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w = float(self.width())
        h = float(self.height())
        pad_x = 10.0
        bar_y = 6.0
        bar_h = h - 12.0
        bar_w = max(10.0, w - 2 * pad_x)
        bar_rect = QRectF(pad_x, bar_y, bar_w, bar_h)

        # Rounded clip for sleek bar
        clip = QPainterPath()
        clip.addRoundedRect(bar_rect, 11.0, 11.0)
        p.save()
        p.setClipPath(clip)

        if not self._enabled_bar:
            p.fillRect(bar_rect, QColor("#111827"))
            p.restore()
            p.setPen(QPen(QColor("#26334f"), 1.2))
            p.drawRoundedRect(bar_rect, 11.0, 11.0)
            p.setPen(QColor("#64748b"))
            p.setFont(QFont("Inter", 10))
            p.drawText(bar_rect, Qt.AlignmentFlag.AlignCenter, "Недоступно для выбранного раздела")
            return

        sx = self._split_x()
        left_w = max(0.0, sx - pad_x)
        right_w = max(0.0, (pad_x + bar_w) - sx)
        left_gb = max(0.0, self.total_gb - self.choros_gb)

        # Left segment (Windows or Remaining Unallocated)
        if left_w > 0.5:
            lg = QLinearGradient(pad_x, bar_y, pad_x + left_w, bar_y + bar_h)
            lg.setColorAt(0.0, self.left_color_dark)
            lg.setColorAt(1.0, self.left_color)
            p.fillRect(QRectF(pad_x, bar_y, left_w, bar_h), lg)

            # Protected/used Windows zone indicator on far left
            if self.min_left_gb > 0.5:
                used_w = min(left_w, (self.min_left_gb / self.total_gb) * bar_w)
                p.fillRect(QRectF(pad_x, bar_y, used_w, bar_h), QColor(7, 11, 24, 95))
                p.setPen(QPen(QColor(255, 255, 255, 45), 1.0, Qt.PenStyle.DashLine))
                p.drawLine(int(pad_x + used_w), int(bar_y + 2), int(pad_x + used_w), int(bar_y + bar_h - 2))

        # Right segment (ChorOS gradient)
        if right_w > 0.5:
            rg = QLinearGradient(sx, bar_y, pad_x + bar_w, bar_y)
            rg.setColorAt(0.0, QColor("#00d4be"))
            rg.setColorAt(1.0, QColor("#2ea8ff"))
            p.fillRect(QRectF(sx, bar_y, right_w, bar_h), rg)
            # Subtle 1 GB EFI accent strip on left edge of ChorOS block
            efi_w = max(3.0, min(10.0, (1.0 / self.total_gb) * bar_w))
            p.fillRect(QRectF(sx, bar_y, min(efi_w, right_w), bar_h), QColor(255, 255, 255, 65))

        # Labels inside segments
        f_bold = QFont("Inter", 10, QFont.Weight.Bold)
        p.setFont(f_bold)
        if left_w >= 86:
            p.setPen(QColor("#f8fafc"))
            txt_l = f"{self.left_label}: {left_gb:.0f} ГБ"
            p.drawText(QRectF(pad_x + 10, bar_y, left_w - 22, bar_h), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, txt_l)
        if right_w >= 86:
            p.setPen(QColor("#06131f"))
            txt_r = f"ChorOS: {self.choros_gb} ГБ"
            p.drawText(QRectF(sx + 12, bar_y, right_w - 20, bar_h), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight, txt_r)

        p.restore()

        # Outer border
        p.setPen(QPen(QColor("#334155"), 1.2))
        p.drawRoundedRect(bar_rect, 11.0, 11.0)

        # Draggable glowing divider handle right on the bar
        handle_w = 14.0
        handle_h = bar_h + 6.0
        hx = max(pad_x + 2.0, min(pad_x + bar_w - handle_w - 2.0, sx - handle_w / 2.0))
        hy = bar_y - 3.0
        h_rect = QRectF(hx, hy, handle_w, handle_h)
        h_bg = QColor("#00f5d4") if (self._dragging or self._hover_handle) else QColor("#f8fafc")
        p.setBrush(h_bg)
        p.setPen(QPen(QColor("#070b18"), 1.8))
        p.drawRoundedRect(h_rect, 6.0, 6.0)

        # 3 vertical grip dots inside handle
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#070b18"))
        cx = hx + handle_w / 2.0
        cy = hy + handle_h / 2.0
        for dy in (-7.0, 0.0, 7.0):
            p.drawEllipse(QRectF(cx - 1.6, cy + dy - 1.6, 3.2, 3.2))


class LanguagePickerDialog(QDialog):
    """Shown first when booting Live ISO so the user picks the language before the installer opens."""
    def __init__(self):
        super().__init__()
        self.selected_lang = "ru"
        self.launch_installer = True
        self.setWindowTitle("ChorOS (Chorus Linux)")
        self.setFixedSize(560, 440)
        logo_path = ASSETS_DIR / "choros-logo.svg"
        if logo_path.exists():
            self.setWindowIcon(QIcon(str(logo_path)))

        lay = QVBoxLayout(self)
        lay.setContentsMargins(28, 24, 28, 22)
        lay.setSpacing(14)

        hdr = QHBoxLayout()
        if logo_path.exists():
            ll = QLabel()
            ll.setPixmap(QPixmap(str(logo_path)).scaled(48, 48, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            hdr.addWidget(ll)
        ht = QVBoxLayout()
        self.lbl_title = QLabel("Выберите язык ChorOS", objectName="stepTitle")
        self.lbl_sub = QLabel("На этом языке запустится установщик и настроится система", objectName="stepSub")
        ht.addWidget(self.lbl_title)
        ht.addWidget(self.lbl_sub)
        hdr.addLayout(ht)
        hdr.addStretch()
        lay.addLayout(hdr)

        grid = QGridLayout()
        grid.setSpacing(8)
        self.btns = {}
        for i, (code, label, _, _, _) in enumerate(LANGUAGES):
            b = QPushButton(label, objectName="card")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _, c=code: self.pick(c))
            grid.addWidget(b, i // 2, i % 2)
            self.btns[code] = b
        lay.addLayout(grid)
        lay.addStretch()

        row = QHBoxLayout()
        self.btn_live = QPushButton("Сначала попробовать Live", objectName="secondaryBtn")
        self.btn_live.clicked.connect(self.on_try_live)
        self.btn_go = QPushButton("Продолжить →", objectName="primaryBtn")
        self.btn_go.clicked.connect(self.accept)
        row.addWidget(self.btn_live)
        row.addStretch()
        row.addWidget(self.btn_go)
        lay.addLayout(row)

        self.pick("ru")

    def pick(self, code):
        self.selected_lang = code
        t = TRANSLATIONS[code]
        self.lbl_title.setText(t["choose_lang_title"])
        self.lbl_sub.setText(t["choose_lang_sub"])
        self.btn_go.setText(t["continue"])
        self.btn_live.setText(t["try_live"])
        for c, b in self.btns.items():
            b.setProperty("selected", c == code)
            b.style().unpolish(b); b.style().polish(b)

    def on_try_live(self):
        self.launch_installer = False
        self.reject()


class InstallWorker(QThread):
    progress = pyqtSignal(int, str)
    log = pyqtSignal(str)
    finished_ok = pyqtSignal(bool, str)

    def __init__(self, cfg):
        super().__init__()
        self.cfg = cfg

    def run_cmd(self, cmd, chroot=False, on_line=None):
        if chroot:
            cmd = ["arch-chroot", "/mnt"] + cmd
        self.log.emit("$ " + " ".join(cmd))
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", bufsize=1)
        for line in proc.stdout:
            clean = line.rstrip()
            if clean:
                self.log.emit(clean)
                if on_line:
                    on_line(clean)
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"Command failed ({rc}): {' '.join(cmd)}")

    def cleanup_mounts(self, disk=None):
        """Kill any lingering gpg-agent/processes holding /mnt and cleanly unmount."""
        if Path("/mnt/etc/pacman.d/gnupg").exists():
            subprocess.run(
                ["gpgconf", "--homedir", "/mnt/etc/pacman.d/gnupg", "--kill", "all"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
        if subprocess.run(["mountpoint", "-q", "/mnt"]).returncode == 0:
            subprocess.run(["fuser", "-km", "/mnt"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(["sleep", "1"])
            rc = subprocess.run(["umount", "-R", "/mnt"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
            if rc != 0:
                subprocess.run(["umount", "-Rl", "/mnt"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if disk:
            subprocess.run(["partprobe", disk], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(["udevadm", "settle"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def ensure_mirrors_and_keyring(self):
        """Verify Arch/CachyOS/ChorOS mirrors and initialize PGP keyrings BEFORE touching any disk."""
        self.progress.emit(4, "Checking Pacman mirrors & PGP keyrings...")
        repos = subprocess.check_output(["pacman-conf", "--repo-list"], text=True).splitlines()
        missing_servers = []
        for repo in repos:
            servers = subprocess.check_output(["pacman-conf", "--repo", repo, "Server"], text=True).strip()
            if not servers:
                missing_servers.append(repo)

        if missing_servers:
            self.log.emit(f"[INFO] No active mirrors for {', '.join(missing_servers)} — writing ChorOS default mirrorlist...")
            os.makedirs("/etc/pacman.d", exist_ok=True)
            Path("/etc/pacman.d/mirrorlist").write_text(DEFAULT_MIRRORLIST)

        # Re-check every repo has at least one mirror
        for repo in repos:
            servers = subprocess.check_output(["pacman-conf", "--repo", repo, "Server"], text=True).strip()
            if not servers:
                raise RuntimeError(f"No mirrors configured for repository: {repo}")

        # Ensure Live ISO keyring is initialized and populated
        if not Path("/etc/pacman.d/gnupg/pubring.gpg").exists():
            self.run_cmd(["pacman-key", "--init"])
        self.run_cmd(["pacman-key", "--populate", "archlinux", "cachyos"])
        self.run_cmd(["pacman", "-Syy"])

    def _create_dualboot_parts_in_gap(self, disk, pttype, start_b, end_b, is_efi):
        """Create a dedicated 1024 MiB FAT32 ChorOS Boot/EFI partition + Btrfs root inside [start_b, end_b]."""
        mib = 1024 * 1024
        # Align start up to 1 MiB and end down to 1 MiB (leaving 1 MiB margin at disk end for GPT backup header)
        s_mib = (start_b + mib - 1) // mib
        e_mib = (end_b // mib) - 1
        esp_mib = 1024 if (e_mib - s_mib) >= 18 * 1024 else 512
        if e_mib - s_mib < esp_mib + 12 * 1024:
            raise RuntimeError(f"Not enough free space in selected region ({e_mib - s_mib} MiB available).")

        split_mib = s_mib + esp_mib
        before = list_disk_part_devs(disk)

        if pttype == "gpt":
            self.run_cmd(["parted", "-s", "-a", "optimal", disk, "mkpart", "CHOROS-EFI", "fat32", f"{s_mib}MiB", f"{split_mib}MiB"])
            self.run_cmd(["partprobe", disk])
            self.run_cmd(["udevadm", "settle"])
            after_esp = list_disk_part_devs(disk)
            new_esp = sorted(after_esp - before)
            if not new_esp:
                raise RuntimeError("Failed to detect newly created ChorOS EFI partition.")
            efi_part = new_esp[0]
            if is_efi:
                esp_num = get_part_number(efi_part)
                self.run_cmd(["parted", "-s", disk, "set", str(esp_num), "esp", "on"])

            self.run_cmd(["parted", "-s", "-a", "optimal", disk, "mkpart", "CHOROS", "btrfs", f"{split_mib}MiB", f"{e_mib}MiB"])
            self.run_cmd(["partprobe", disk])
            self.run_cmd(["udevadm", "settle"])
            after_root = list_disk_part_devs(disk)
            new_root = sorted(after_root - after_esp)
            if not new_root:
                raise RuntimeError("Failed to detect newly created ChorOS Btrfs partition.")
            root_part = new_root[0]
        else:
            # MBR (msdos): check existing primary partition count (max 4 primary; use extended/logical if needed)
            out = subprocess.check_output(["parted", "-ms", disk, "print"], text=True, stderr=subprocess.DEVNULL)
            prim_count = 0
            has_extended = False
            for line in out.splitlines():
                cols = line.rstrip(";").split(":")
                if cols and cols[0].isdigit():
                    pnum = int(cols[0])
                    if pnum <= 4:
                        prim_count += 1
                    if len(cols) >= 5 and "extended" in cols[4].lower():
                        has_extended = True
            ptype = "primary"
            if prim_count >= 3 and not has_extended:
                self.run_cmd(["parted", "-s", "-a", "optimal", disk, "mkpart", "extended", f"{s_mib}MiB", f"{e_mib}MiB"])
                self.run_cmd(["partprobe", disk])
                self.run_cmd(["udevadm", "settle"])
                before = list_disk_part_devs(disk)
                s_mib += 1
                split_mib = s_mib + esp_mib
                ptype = "logical"
            elif has_extended and prim_count >= 3:
                ptype = "logical"
                s_mib += 1
                split_mib = s_mib + esp_mib

            self.run_cmd(["parted", "-s", "-a", "optimal", disk, "mkpart", ptype, "fat32", f"{s_mib}MiB", f"{split_mib}MiB"])
            self.run_cmd(["partprobe", disk])
            self.run_cmd(["udevadm", "settle"])
            after_esp = list_disk_part_devs(disk)
            new_esp = sorted(after_esp - before)
            if not new_esp:
                raise RuntimeError("Failed to detect newly created ChorOS Boot partition.")
            efi_part = new_esp[0]

            root_s_mib = split_mib + (1 if ptype == "logical" else 0)
            self.run_cmd(["parted", "-s", "-a", "optimal", disk, "mkpart", ptype, "btrfs", f"{root_s_mib}MiB", f"{e_mib}MiB"])
            self.run_cmd(["partprobe", disk])
            self.run_cmd(["udevadm", "settle"])
            after_root = list_disk_part_devs(disk)
            new_root = sorted(after_root - after_esp)
            if not new_root:
                raise RuntimeError("Failed to detect newly created ChorOS Btrfs partition.")
            root_part = new_root[0]

        subprocess.run(["sleep", "2"])
        self.run_cmd(["mkfs.fat", "-F32", "-n", "CHOROS-EFI" if is_efi else "CHOROS-BOOT", efi_part])
        self.run_cmd(["mkfs.btrfs", "-f", "-L", "CHOROS", root_part])
        return efi_part, root_part

    def _shrink_windows_and_create_parts(self, part_dev, choros_gb, is_efi):
        """Safely shrink Windows NTFS partition and create ChorOS EFI + Btrfs in freed space."""
        pk = subprocess.check_output(["lsblk", "-no", "pkname", part_dev], text=True).strip().splitlines()[0]
        disk = f"/dev/{pk}"
        pttype = get_disk_pttype(disk)
        part_num = get_part_number(part_dev)
        sec_size = int(subprocess.check_output(["blockdev", "--getss", disk], text=True).strip() or "512")

        unmount_device(part_dev)
        start_b, end_b, size_b = get_part_bounds_bytes(disk, part_num)
        mib = 1024 * 1024
        gib = 1024**3

        # Keep 16 MiB safety pad between NTFS end and partition end during resize, then expand NTFS back into pad
        choros_b = int(choros_gb * gib)
        new_part_size_b = ((size_b - choros_b) // mib) * mib
        new_ntfs_b = new_part_size_b - 16 * mib
        if new_ntfs_b < 20 * gib or new_part_size_b >= size_b - 16 * gib:
            raise RuntimeError("Invalid shrink size calculation — aborting safely without modifying Windows.")

        self.progress.emit(14, f"Checking Windows NTFS partition ({part_dev}) before shrinking...")
        self.run_cmd(["ntfsresize", "--no-action", "--force", "-s", str(new_ntfs_b), part_dev])

        self.progress.emit(16, f"Shrinking Windows NTFS partition to {new_part_size_b / gib:.1f} GB...")
        self.run_cmd(["ntfsresize", "--force", "--no-progress-bar", "-s", str(new_ntfs_b), part_dev])

        # Resize partition table entry safely using sfdisk with exact sector counts
        new_sectors = new_part_size_b // sec_size
        self.log.emit(f"$ sfdisk --no-reread -N {part_num} {disk}  (size={new_sectors} sectors)")
        p = subprocess.Popen(
            ["sfdisk", "--no-reread", "-N", str(part_num), disk],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
        )
        out, _ = p.communicate(f", {new_sectors}\n")
        for line in (out or "").splitlines():
            if line.strip():
                self.log.emit(line)
        if p.returncode != 0:
            raise RuntimeError(f"sfdisk failed ({p.returncode}) while shrinking partition table.")

        self.run_cmd(["partprobe", disk])
        self.run_cmd(["udevadm", "settle"])
        subprocess.run(["sleep", "2"])

        # Grow NTFS cleanly into the 16 MiB safety buffer so filesystem matches partition end exactly
        self.run_cmd(["ntfsresize", "--force", "--no-progress-bar", part_dev])

        new_start_b, new_end_b, _ = get_part_bounds_bytes(disk, part_num)
        gap_start_b = new_end_b + 1
        gap_end_b = end_b
        self.progress.emit(20, "Creating ChorOS EFI (1 GB) and Btrfs partitions in freed space...")
        return self._create_dualboot_parts_in_gap(disk, pttype, gap_start_b, gap_end_b, is_efi)

    def run(self):
        cfg = self.cfg
        target_disk = cfg["disk"] if cfg.get("part_mode") == "erase" else None
        try:
            # 1. Pre-flight BEFORE touching disk (mirrors, PGP keys, clean any previous /mnt)
            self.cleanup_mounts(target_disk)
            self.ensure_mirrors_and_keyring()

            # 2. Disk partitioning & formatting (supports both UEFI/GPT and Legacy BIOS/MBR)
            is_efi = Path("/sys/firmware/efi").exists()
            self.progress.emit(12, f"Partitioning & formatting disk ({'UEFI/GPT' if is_efi else 'Legacy BIOS/MBR'})...")
            if cfg["part_mode"] == "erase":
                disk = cfg["disk"]
                if not disk:
                    raise RuntimeError("No target disk selected.")
                for pdev in list_disk_part_devs(disk):
                    unmount_device(pdev)
                sep = "p" if ("nvme" in disk or "mmcblk" in disk) else ""
                efi_part = f"{disk}{sep}1"
                root_part = f"{disk}{sep}2"
                self.run_cmd(["wipefs", "-af", disk])
                if is_efi:
                    self.run_cmd(["parted", "-s", disk, "mklabel", "gpt"])
                    self.run_cmd(["parted", "-s", disk, "mkpart", "EFI", "fat32", "1MiB", "1025MiB"])
                    self.run_cmd(["parted", "-s", disk, "set", "1", "esp", "on"])
                    self.run_cmd(["parted", "-s", disk, "mkpart", "CHOROS", "btrfs", "1025MiB", "100%"])
                else:
                    self.run_cmd(["parted", "-s", disk, "mklabel", "msdos"])
                    self.run_cmd(["parted", "-s", disk, "mkpart", "primary", "fat32", "1MiB", "513MiB"])
                    self.run_cmd(["parted", "-s", disk, "set", "1", "boot", "on"])
                    self.run_cmd(["parted", "-s", disk, "mkpart", "primary", "btrfs", "513MiB", "100%"])
                self.run_cmd(["partprobe", disk])
                self.run_cmd(["udevadm", "settle"])
                subprocess.run(["sleep", "2"])
                self.run_cmd(["mkfs.fat", "-F32", "-n", "EFI" if is_efi else "BOOT", efi_part])
                self.run_cmd(["mkfs.btrfs", "-f", "-L", "CHOROS", root_part])
            else:
                submode = cfg.get("dual_submode", "manual")
                if submode == "free":
                    sp = cfg.get("free_space")
                    if not sp:
                        raise RuntimeError("No unallocated free space selected.")
                    alloc_gb = int(cfg.get("free_gb") or 0)
                    use_end_b = sp["end_b"]
                    if alloc_gb >= 16 and alloc_gb < int(sp["size_gb"]):
                        use_end_b = min(sp["end_b"], sp["start_b"] + alloc_gb * (1024**3))
                    efi_part, root_part = self._create_dualboot_parts_in_gap(
                        sp["disk"], sp["pttype"], sp["start_b"], use_end_b, is_efi
                    )
                elif submode == "shrink":
                    win_part = cfg.get("shrink_part")
                    choros_gb = int(cfg.get("shrink_gb") or 0)
                    if not win_part or choros_gb < 20:
                        raise RuntimeError("Select a Windows partition and allocate at least 20 GB for ChorOS.")
                    efi_part, root_part = self._shrink_windows_and_create_parts(win_part, choros_gb, is_efi)
                else:
                    efi_part = cfg["efi_part"]
                    root_part = cfg["root_part"]
                    if not root_part:
                        raise RuntimeError("Select target ChorOS partition.")
                    if is_efi and not efi_part:
                        raise RuntimeError("Select existing EFI partition.")
                    if efi_part == root_part:
                        raise RuntimeError("EFI partition and ChorOS Root partition cannot be the same partition!")
                    unmount_device(root_part)
                    if efi_part:
                        unmount_device(efi_part)

                    # Auto-protect cramped 100 MB Windows EFI partitions from ENOSPC by carving a 1 GB ChorOS ESP
                    # out of the selected target root partition on GPT (leaving Windows EFI 100% untouched!).
                    carved = False
                    if is_efi and efi_part:
                        free_mb, _ = probe_efi_info(efi_part)
                        if free_mb is not None and free_mb < 140:
                            pk = subprocess.check_output(["lsblk", "-no", "pkname", root_part], text=True).strip().splitlines()[0]
                            rdisk = f"/dev/{pk}"
                            rpt = get_disk_pttype(rdisk)
                            rnum = get_part_number(root_part)
                            rstart, rend, rsize = get_part_bounds_bytes(rdisk, rnum)
                            if rpt == "gpt" and rsize >= 18 * (1024**3):
                                self.log.emit(
                                    f"[INFO] Selected EFI ({efi_part}) only has {free_mb} MB free (< 140 MB). "
                                    f"Creating a dedicated 1 GB ChorOS EFI + Btrfs inside {root_part} so Windows EFI stays untouched."
                                )
                                self.run_cmd(["parted", "-s", rdisk, "rm", str(rnum)])
                                self.run_cmd(["partprobe", rdisk])
                                self.run_cmd(["udevadm", "settle"])
                                efi_part, root_part = self._create_dualboot_parts_in_gap(rdisk, rpt, rstart, rend, True)
                                carved = True
                            else:
                                raise RuntimeError(
                                    f"Selected EFI partition ({efi_part}) only has {free_mb} MB free — at least 140 MB is required "
                                    f"for the kernel & initramfs. Use 'Unallocated space' / 'Shrink Windows' mode or create a 1 GB FAT32 EFI partition."
                                )
                    if not carved:
                        self.run_cmd(["mkfs.btrfs", "-f", "-L", "CHOROS", root_part])

            # 3. Btrfs subvolumes & mount
            self.progress.emit(22, "Creating Btrfs subvolumes & mounting...")
            self.run_cmd(["mount", root_part, "/mnt"])
            for sv in ("@", "@home", "@cache", "@log"):
                self.run_cmd(["btrfs", "subvolume", "create", f"/mnt/{sv}"])
            self.run_cmd(["umount", "/mnt"])

            opts = "noatime,compress=zstd:1"
            self.run_cmd(["mount", "-o", f"{opts},subvol=@", root_part, "/mnt"])
            for d in ("home", "var/cache", "var/log", "boot/efi"):
                os.makedirs(f"/mnt/{d}", exist_ok=True)
            self.run_cmd(["mount", "-o", f"{opts},subvol=@home", root_part, "/mnt/home"])
            self.run_cmd(["mount", "-o", f"{opts},subvol=@cache", root_part, "/mnt/var/cache"])
            self.run_cmd(["mount", "-o", f"{opts},subvol=@log", root_part, "/mnt/var/log"])
            if efi_part:
                self.run_cmd(["mount", efi_part, "/mnt/boot/efi"])

            # 4. Install packages with live progress feedback (35% -> 72%)
            self.progress.emit(35, "Downloading & installing ChorOS packages (this may take 5–15 min)...")
            pkgs = list(BASE_PACKAGES) + [cfg["browser"]]
            for k, _, _, p in DES:
                if k == cfg["de"]:
                    pkgs.extend(p)
            for k, _, _, p in GPUS:
                if k == cfg["gpu"]:
                    pkgs.extend(p)
            for k, _, p, _ in OPTIONAL_APPS:
                if cfg["apps"].get(k):
                    pkgs.extend(p)
            for k, _, _, p, _ in AI_AND_TOOLS:
                if cfg.get("extra_tools", {}).get(k):
                    pkgs.extend(p)
            pkgs = list(dict.fromkeys(pkgs))

            pac_state = {"pct": 35, "dl": 0, "inst": 0}
            def on_pacstrap_line(line):
                low = line.lower()
                if "downloading" in low or "получение" in low or ".pkg.tar." in low:
                    pac_state["dl"] += 1
                    nxt = min(54, 35 + pac_state["dl"] // 12)
                    if nxt > pac_state["pct"]:
                        pac_state["pct"] = nxt
                        self.progress.emit(nxt, f"Downloading packages... ({pac_state['dl']})")
                elif "installing " in low or "установка " in low:
                    pac_state["inst"] += 1
                    nxt = min(71, 54 + pac_state["inst"] // 14)
                    if nxt > pac_state["pct"]:
                        pac_state["pct"] = nxt
                        self.progress.emit(nxt, f"Installing packages... ({pac_state['inst']})")

            self.run_cmd(["pacstrap", "-K", "/mnt"] + pkgs, on_line=on_pacstrap_line)

            # 5. Copy pacman.conf, working mirrorlist & populate target keyrings
            self.progress.emit(72, "Configuring mirrors, keyrings, locale, keyboard (Alt+Shift) & fstab...")
            Path("/mnt/etc/fstab").write_text(subprocess.check_output(["genfstab", "-U", "/mnt"], text=True))
            shutil.copy2("/etc/pacman.conf", "/mnt/etc/pacman.conf")
            os.makedirs("/mnt/etc/pacman.d", exist_ok=True)
            shutil.copy2("/etc/pacman.d/mirrorlist", "/mnt/etc/pacman.d/mirrorlist")
            self.run_cmd(["pacman-key", "--populate", "archlinux", "cachyos"], chroot=True)

            Path("/mnt/etc/hostname").write_text(cfg["hostname"] + "\n")
            Path("/mnt/etc/hosts").write_text(
                f"127.0.0.1 localhost\n::1 localhost\n127.0.1.1 {cfg['hostname']}.localdomain {cfg['hostname']}\n"
            )

            # Locale & Timezone
            locale_str = dict((c, loc) for c, _, loc, _, _ in LANGUAGES).get(cfg["lang"], "en_US.UTF-8")
            Path("/mnt/etc/locale.gen").write_text(f"en_US.UTF-8 UTF-8\n{locale_str} UTF-8\n")
            Path("/mnt/etc/locale.conf").write_text(f"LANG={locale_str}\n")
            self.run_cmd(["locale-gen"], chroot=True)
            tz = cfg.get("timezone") or "UTC"
            if not Path("/mnt/usr/share/zoneinfo", tz).is_file():
                tz = "UTC"
            self.run_cmd(["ln", "-sf", f"/usr/share/zoneinfo/{tz}", "/etc/localtime"], chroot=True)
            self.run_cmd(["hwclock", "--systohc"], chroot=True)

            # Keyboard layouts (always Alt+Shift toggle)
            kb1, kb2 = cfg["kb1"], cfg["kb2"]
            kb_list = kb1 if (not kb2 or kb2 == "none" or kb2 == kb1) else f"{kb1},{kb2}"
            os.makedirs("/mnt/etc/X11/xorg.conf.d", exist_ok=True)
            Path("/mnt/etc/X11/xorg.conf.d/00-keyboard.conf").write_text(
                'Section "InputClass"\n'
                '    Identifier "system-keyboard"\n'
                '    MatchIsKeyboard "on"\n'
                f'    Option "XkbLayout" "{kb_list}"\n'
                '    Option "XkbOptions" "grp:alt_shift_toggle"\n'
                'EndSection\n'
            )
            # KDE Plasma keyboard config
            os.makedirs("/mnt/etc/skel/.config", exist_ok=True)
            Path("/mnt/etc/skel/.config/kxkbrc").write_text(
                f"[Layout]\nLayoutList={kb_list}\nOptions=grp:alt_shift_toggle\nResetOldOptions=true\nUse=true\n"
            )
            # Hyprland 0.57+ Lua keyboard config (plus legacy .conf fallback)
            hypr_lua = Path("/mnt/etc/skel/.config/hypr/hyprland.lua")
            if hypr_lua.exists():
                txt = hypr_lua.read_text()
                txt = txt.replace('kb_layout    = "us,ru"', f'kb_layout    = "{kb_list}"')
                hypr_lua.write_text(txt)
            hypr_cfg = Path("/mnt/etc/skel/.config/hypr/hyprland.conf")
            if hypr_cfg.exists():
                txt = hypr_cfg.read_text()
                txt = txt.replace("kb_layout = us,ru", f"kb_layout = {kb_list}")
                hypr_cfg.write_text(txt)
            # GNOME keyboard config
            os.makedirs("/mnt/etc/dconf/db/local.d", exist_ok=True)
            g_sources = ", ".join([f"('xkb', '{x}')" for x in kb_list.split(",")])
            Path("/mnt/etc/dconf/db/local.d/02-choros-keyboard").write_text(
                f"[org/gnome/desktop/input-sources]\nsources=[{g_sources}]\nxkb-options=['grp:alt_shift_toggle']\n"
            )
            # Xfce keyboard config
            os.makedirs("/mnt/etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml", exist_ok=True)
            Path("/mnt/etc/skel/.config/xfce4/xfconf/xfce-perchannel-xml/keyboard-layout.xml").write_text(
                '<?xml version="1.0" encoding="UTF-8"?>\n'
                '<channel name="keyboard-layout" version="1.0">\n'
                '  <property name="Default" type="empty">\n'
                '    <property name="XkbDisable" type="bool" value="false"/>\n'
                f'    <property name="XkbLayout" type="string" value="{kb_list}"/>\n'
                '    <property name="XkbOptions" type="empty">\n'
                '      <property name="Group" type="string" value="grp:alt_shift_toggle"/>\n'
                '    </property>\n'
                '  </property>\n'
                '</channel>\n'
            )

            self.progress.emit(82, f"Creating user {cfg['username']}...")
            user, pwd = cfg["username"], cfg["password"]
            self.run_cmd(["useradd", "-m", "-G", "wheel,audio,video,optical,storage", "-s", "/usr/bin/bash", user], chroot=True)
            p = subprocess.Popen(["arch-chroot", "/mnt", "chpasswd"], stdin=subprocess.PIPE, text=True)
            p.communicate(f"{user}:{pwd}\nroot:{pwd}\n")
            Path("/mnt/etc/sudoers.d/10-wheel").write_text("%wheel ALL=(ALL:ALL) ALL\n")
            os.chmod("/mnt/etc/sudoers.d/10-wheel", 0o440)

            self.progress.emit(86, "Applying ChorOS defaults, themes & optional tools...")
            self.run_cmd(["/usr/local/bin/choros-postinstall"], chroot=True)

            # Optional AI-Unlocker for Antigravity (https://github.com/confeden/Antigravity)
            if cfg.get("extra_tools", {}).get("antigravity") and cfg.get("ai_unlocker", True):
                self.install_ai_unlocker(user)

            # Optional Zapret (https://github.com/Sergeydigl3/zapret-discord-youtube-linux)
            if cfg.get("extra_tools", {}).get("zapret"):
                self.install_zapret(user)

            self.progress.emit(92, "Building initramfs & installing Limine bootloader...")
            self.run_cmd(["mkinitcpio", "-P"], chroot=True)
            self.run_cmd(["/usr/local/bin/choros-setup-limine"], chroot=True)

            subprocess.run(["sync"])
            self.progress.emit(100, TRANSLATIONS[cfg["lang"]]["done_b"])
            self.finished_ok.emit(True, TRANSLATIONS[cfg["lang"]]["done_b"])
        except Exception as e:
            self.log.emit(f"\n[ERROR] {e}")
            self.finished_ok.emit(False, str(e))
        finally:
            self.cleanup_mounts(target_disk)

    def install_ai_unlocker(self, user):
        """Download and install latest Linux AI-Unlocker into the user's home and app menu."""
        try:
            self.log.emit("[ChorOS] Installing AI-Unlocker (https://github.com/confeden/Antigravity)...")
            api_json = subprocess.check_output(
                ["curl", "-fsSL", "--max-time", "20", "-H", "Accept: application/vnd.github+json",
                 "https://api.github.com/repos/confeden/Antigravity/releases/latest"],
                text=True
            )
            rel = json.loads(api_json)
            tar_url = ""
            for asset in rel.get("assets", []):
                name = asset.get("name", "")
                if name.endswith("_linux.tar.gz") or ("linux" in name.lower() and name.endswith(".tar.gz")):
                    tar_url = asset.get("browser_download_url", "")
                    break
            if not tar_url:
                self.log.emit("[WARN] AI-Unlocker Linux archive not found in latest release, skipping.")
                return

            tmp_tar = "/tmp/choros-ai-unlocker.tar.gz"
            tmp_dir = "/tmp/choros-ai-unlocker-extract"
            shutil.rmtree(tmp_dir, ignore_errors=True)
            os.makedirs(tmp_dir, exist_ok=True)
            self.run_cmd(["curl", "-fsSL", "--max-time", "60", tar_url, "-o", tmp_tar])
            self.run_cmd(["tar", "-xzf", tmp_tar, "-C", tmp_dir])

            # Locate unpacked folder containing ag_unlocker
            src_dir = None
            for root_d, _, files in os.walk(tmp_dir):
                if "ag_unlocker" in files:
                    src_dir = Path(root_d)
                    break
            if not src_dir:
                self.log.emit("[WARN] ag_unlocker binary not found inside archive, skipping.")
                return

            app_dir = Path(f"/mnt/home/{user}/.local/share/ag-unlocker")
            desk_dir = Path(f"/mnt/home/{user}/.local/share/applications")
            os.makedirs(app_dir, exist_ok=True)
            os.makedirs(desk_dir, exist_ok=True)

            for fname in ("ag_unlocker", "launch.sh", "icon.png", "NotoSans-OFL.txt"):
                fp = src_dir / fname
                if fp.exists():
                    shutil.copy2(fp, app_dir / fname)
            for exe in ("ag_unlocker", "launch.sh"):
                ep = app_dir / exe
                if ep.exists():
                    os.chmod(ep, 0o755)

            user_app_dir = f"/home/{user}/.local/share/ag-unlocker"
            icon_line = f"Icon={user_app_dir}/icon.png" if (app_dir / "icon.png").exists() else "Icon=choros-logo"
            (desk_dir / "ag-unlocker.desktop").write_text(
                "[Desktop Entry]\n"
                "Type=Application\n"
                "Version=1.0\n"
                "Name=AI Unlocker\n"
                "Comment=Разблокировать Antigravity 2.0 / IDE / CLI\n"
                f'Exec=bash "{user_app_dir}/launch.sh"\n'
                f"{icon_line}\n"
                "Terminal=false\n"
                "Categories=Utility;Network;\n"
                "StartupNotify=false\n"
            )
            self.run_cmd(["chown", "-R", f"{user}:{user}", f"/home/{user}/.local"], chroot=True)
            shutil.rmtree(tmp_dir, ignore_errors=True)
            if os.path.exists(tmp_tar):
                os.remove(tmp_tar)
            self.log.emit("[ChorOS] AI-Unlocker installed and added to the application menu.")
        except Exception as e:
            self.log.emit(f"[WARN] AI-Unlocker installation skipped due to error: {e}")

    def install_zapret(self, user):
        """Clone Sergeydigl3/zapret-discord-youtube-linux, download deps, and add service.sh desktop icon."""
        try:
            self.log.emit("[ChorOS] Installing Zapret (https://github.com/Sergeydigl3/zapret-discord-youtube-linux)...")
            target = "/mnt/opt/zapret-discord-youtube-linux"
            shutil.rmtree(target, ignore_errors=True)
            self.run_cmd(["git", "clone", "--depth", "1", "https://github.com/Sergeydigl3/zapret-discord-youtube-linux.git", target])
            svc = Path(target) / "service.sh"
            if svc.exists():
                os.chmod(svc, 0o755)
            self.run_cmd(["chown", "-R", f"{user}:{user}", "/opt/zapret-discord-youtube-linux"], chroot=True)
            # Pre-download recommended nfqws + Flowseal strategies inside chroot (non-fatal)
            subprocess.run(
                ["arch-chroot", "/mnt", "su", "-", user, "-c",
                 "cd /opt/zapret-discord-youtube-linux && ./service.sh download-deps --default"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )

            os.makedirs("/mnt/usr/share/pixmaps", exist_ok=True)
            os.makedirs("/mnt/usr/share/applications", exist_ok=True)
            Path("/mnt/usr/share/pixmaps/choros-zapret.svg").write_text(ZAPRET_ICON_SVG)
            Path("/mnt/usr/share/applications/zapret-service.desktop").write_text(
                "[Desktop Entry]\n"
                "Type=Application\n"
                "Name=Zapret (Discord & YouTube)\n"
                "GenericName=Zapret Service\n"
                "Comment=Обход блокировок Discord и YouTube в России (service.sh)\n"
                "Exec=alacritty --working-directory /opt/zapret-discord-youtube-linux -e bash -c './service.sh; echo \"\"; read -r -p \"Нажмите Enter для выхода...\"'\n"
                "Icon=choros-zapret\n"
                "Terminal=false\n"
                "Categories=Network;System;\n"
            )
            self.log.emit("[ChorOS] Zapret installed with service.sh launcher in the application menu.")
        except Exception as e:
            self.log.emit(f"[WARN] Zapret installation skipped due to error: {e}")


class ChorosInstaller(QMainWindow):
    def __init__(self, initial_lang="ru"):
        super().__init__()
        self.resize(1040, 680)
        self.setMinimumSize(920, 610)
        logo_path = ASSETS_DIR / "choros-logo.svg"
        if logo_path.exists():
            self.setWindowIcon(QIcon(str(logo_path)))

        lang_meta = dict((c, (kb1, kb2)) for c, _, _, kb1, kb2 in LANGUAGES)
        def_kb1, def_kb2 = lang_meta.get(initial_lang, ("us", "ru"))
        self._detected_gpu_key, self._detected_gpu_name = detect_gpu()
        self._timezones = load_timezones()
        def_tz = DEFAULT_TZ_BY_LANG.get(initial_lang, "UTC")
        if def_tz not in self._timezones:
            def_tz = "UTC"

        self.cfg = {
            "lang": initial_lang,
            "timezone": def_tz,
            "kb1": def_kb1,
            "kb2": def_kb2,
            "part_mode": "erase",
            "dual_submode": "free",
            "free_space": None,
            "free_gb": 40,
            "shrink_part": "",
            "shrink_gb": 40,
            "disk": "",
            "efi_part": "",
            "root_part": "",
            "browser": "astra-browser-bin",
            "de": "kde",
            "gpu": self._detected_gpu_key,
            "apps": {k: default for k, _, _, default in OPTIONAL_APPS},
            "extra_tools": {k: default for k, _, _, _, default in AI_AND_TOOLS},
            "ai_unlocker": True,
            "username": "user",
            "hostname": "choros-pc",
            "password": "",
        }
        self.current_step = 0

        root = QWidget(objectName="root")
        self.setCentralWidget(root)
        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Sidebar
        sidebar = QFrame(objectName="sidebar")
        sidebar.setFixedWidth(235)
        sb_lay = QVBoxLayout(sidebar)
        sb_lay.setContentsMargins(16, 20, 16, 16)
        sb_lay.setSpacing(6)

        brand_row = QHBoxLayout()
        if logo_path.exists():
            ll = QLabel()
            ll.setPixmap(QPixmap(str(logo_path)).scaled(42, 42, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            brand_row.addWidget(ll)
        btxt = QVBoxLayout()
        btxt.setSpacing(0)
        btxt.addWidget(QLabel("ChorOS", objectName="brandTitle"))
        btxt.addWidget(QLabel("Chorus Linux · 2026", objectName="brandSub"))
        brand_row.addLayout(btxt)
        brand_row.addStretch()
        sb_lay.addLayout(brand_row)
        sb_lay.addSpacing(12)

        self.nav_btns = []
        for idx in range(7):
            btn = QPushButton("", objectName="navBtn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, i=idx: self.try_jump(i))
            sb_lay.addWidget(btn)
            self.nav_btns.append(btn)

        sb_lay.addStretch()
        # Live language switcher right in the sidebar too
        self.sb_lang = QComboBox()
        for c, label, _, _, _ in LANGUAGES:
            self.sb_lang.addItem(f"🌐 {label}", c)
        self.sb_lang.currentIndexChanged.connect(self.on_sidebar_lang_changed)
        sb_lay.addWidget(self.sb_lang)
        sb_lay.addSpacing(6)
        sb_lay.addWidget(QLabel("Kernel: Chorus Linux\nBoot: Limine · AUR: yay", objectName="brandSub"))
        outer.addWidget(sidebar)

        # Right column
        right = QWidget()
        r_lay = QVBoxLayout(right)
        r_lay.setContentsMargins(0, 0, 0, 0)
        r_lay.setSpacing(0)

        self.stack = QStackedWidget(objectName="panel")
        r_lay.addWidget(self.stack, 1)

        self.stack.addWidget(self.build_welcome_page())
        self.stack.addWidget(self.build_disk_page())
        self.stack.addWidget(self.build_browser_page())
        self.stack.addWidget(self.build_packages_page())
        self.stack.addWidget(self.build_user_page())
        self.stack.addWidget(self.build_summary_page())
        self.stack.addWidget(self.build_install_page())

        footer = QFrame(objectName="footer")
        f_lay = QHBoxLayout(footer)
        f_lay.setContentsMargins(20, 12, 20, 12)
        f_lay.addWidget(QLabel("● ChorOS Online Installer", objectName="brandSub"))
        f_lay.addStretch()
        self.btn_back = QPushButton("", objectName="secondaryBtn")
        self.btn_back.clicked.connect(self.go_prev)
        self.btn_next = QPushButton("", objectName="primaryBtn")
        self.btn_next.clicked.connect(self.go_next)
        f_lay.addWidget(self.btn_back)
        f_lay.addWidget(self.btn_next)
        r_lay.addWidget(footer)

        outer.addWidget(right, 1)
        self.apply_language(initial_lang, sync_combos=True)
        self.update_nav()

    def t(self, key):
        return TRANSLATIONS.get(self.cfg["lang"], TRANSLATIONS["en"])[key]

    def on_sidebar_lang_changed(self, idx):
        code = self.sb_lang.itemData(idx)
        if code and code != self.cfg["lang"]:
            self.apply_language(code, sync_combos=True)

    def on_welcome_lang_changed(self, idx):
        code = self.lang_combo.itemData(idx)
        if code and code != self.cfg["lang"]:
            self.apply_language(code, sync_combos=True)

    def on_tz_changed(self, text):
        tz = text.strip()
        if tz in self._timezones:
            self.cfg["timezone"] = tz

    def apply_language(self, code, sync_combos=False):
        self.cfg["lang"] = code
        t = TRANSLATIONS.get(code, TRANSLATIONS["en"])
        self.setWindowTitle(t["win_title"])

        if sync_combos:
            for combo in (self.sb_lang, self.lang_combo):
                combo.blockSignals(True)
                for i in range(combo.count()):
                    if combo.itemData(i) == code:
                        combo.setCurrentIndex(i)
                        break
                combo.blockSignals(False)

        for i, txt in enumerate(t["steps"]):
            self.nav_btns[i].setText(txt)

        self.lbl_welcome_h.setText(t["welcome_h"])
        self.lbl_welcome_s.setText(t["welcome_s"])
        self.lbl_lang_sec.setText(t["lang_sec"])
        self.lbl_kb_sec.setText(t["kb_sec"])
        self.lbl_kb1.setText(t["kb_primary"])
        self.lbl_kb2.setText(t["kb_secondary"])
        self.kb2_combo.setItemText(self.kb2_combo.count() - 1, t["kb_none"])
        self.lbl_diag_sec.setText(t["diag_sec"])
        self.lbl_net.setText(t["net_ok"] if self._net_ok else t["net_err"])
        self.lbl_efi.setText(t["efi_ok"] if self._efi_ok else t["efi_warn"])
        self.lbl_limine.setText(t["limine_ok"])

        self.lbl_disk_h.setText(t["disk_h"])
        self.lbl_disk_s.setText(t["disk_s"])
        self.btn_mode_erase.setText(t["erase_card"])
        self.btn_mode_dual.setText(t["dual_card"])

        self.lbl_browser_h.setText(t["browser_h"])
        self.lbl_browser_s.setText(t["browser_s"])
        self.lbl_pkg_h.setText(t["pkg_h"])
        self.lbl_pkg_s.setText(t["pkg_s"])
        self.lbl_de_sec.setText(t["de_sec"])
        self.lbl_gpu_sec.setText(t["gpu_sec"])
        self.lbl_apps_sec.setText(t["apps_sec"])

        self.lbl_user_h.setText(t["user_h"])
        self.lbl_user_s.setText(t["user_s"])
        self.lbl_sum_h.setText(t["sum_h"])
        self.lbl_sum_s.setText(t["sum_s"])
        self.lbl_inst_h.setText(t["inst_h"])
        self.lbl_inst_s.setText(t["inst_s"])

        if hasattr(self, "extra_btns"):
            self.refresh_apps()
        self.update_nav()

    def try_jump(self, idx):
        if self.current_step < 6 and idx < 6:
            self.set_step(idx)

    def build_welcome_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(28, 24, 28, 20)
        lay.setSpacing(14)

        hero = QFrame(objectName="accentBox")
        h_lay = QVBoxLayout(hero)
        h_lay.setContentsMargins(20, 16, 20, 16)
        self.lbl_welcome_h = QLabel("", objectName="stepTitle")
        self.lbl_welcome_s = QLabel("", objectName="stepSub")
        self.lbl_welcome_s.setWordWrap(True)
        h_lay.addWidget(self.lbl_welcome_h)
        h_lay.addWidget(self.lbl_welcome_s)
        lay.addWidget(hero)

        # Row 1: Language + System Check
        row = QHBoxLayout()
        row.setSpacing(12)

        lang_box = QFrame(objectName="infoBox")
        lb = QVBoxLayout(lang_box)
        self.lbl_lang_sec = QLabel("", objectName="sectionLabel")
        lb.addWidget(self.lbl_lang_sec)
        self.lang_combo = QComboBox()
        for c, label, loc, _, _ in LANGUAGES:
            self.lang_combo.addItem(f"{label} ({loc})", c)
        self.lang_combo.currentIndexChanged.connect(self.on_welcome_lang_changed)
        lb.addWidget(self.lang_combo)

        lb.addSpacing(8)
        self.lbl_tz_sec = QLabel("TIMEZONE / ЧАСОВОЙ ПОЯС", objectName="sectionLabel")
        lb.addWidget(self.lbl_tz_sec)
        self.tz_combo = QComboBox()
        self.tz_combo.setEditable(True)
        self.tz_combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        for tz in self._timezones:
            self.tz_combo.addItem(tz, tz)
        comp = QCompleter(self._timezones, self.tz_combo)
        comp.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        comp.setFilterMode(Qt.MatchFlag.MatchContains)
        self.tz_combo.setCompleter(comp)
        tz_idx = self.tz_combo.findText(self.cfg["timezone"])
        if tz_idx >= 0:
            self.tz_combo.setCurrentIndex(tz_idx)
        self.tz_combo.currentTextChanged.connect(self.on_tz_changed)
        lb.addWidget(self.tz_combo)
        lb.addStretch()
        row.addWidget(lang_box, 1)

        diag_box = QFrame(objectName="infoBox")
        db = QVBoxLayout(diag_box)
        self.lbl_diag_sec = QLabel("", objectName="sectionLabel")
        db.addWidget(self.lbl_diag_sec)
        self._net_ok = check_internet()
        self._efi_ok = Path("/sys/firmware/efi").exists()
        self._ram_gb = detect_ram_gb()
        self._ram_ok = self._ram_gb >= 1.8
        self.lbl_net = QLabel("", styleSheet=f"color: {'#34d399' if self._net_ok else '#fb7185'}; font-weight:600;")
        self.lbl_ram = QLabel(
            f"✓ RAM: {self._ram_gb:.1f} GB (min 2 GB)" if self._ram_ok else f"⚠ RAM: {self._ram_gb:.1f} GB (< 2 GB min!)",
            styleSheet=f"color: {'#34d399' if self._ram_ok else '#fb7185'}; font-weight:600;"
        )
        self.lbl_efi = QLabel("", styleSheet=f"color: {'#34d399' if self._efi_ok else '#fbbf24'};")
        self.lbl_limine = QLabel("", styleSheet="color: #38bdf8;")
        db.addWidget(self.lbl_net)
        db.addWidget(self.lbl_ram)
        db.addWidget(self.lbl_efi)
        db.addWidget(self.lbl_limine)
        db.addStretch()
        row.addWidget(diag_box, 1)
        lay.addLayout(row)

        # Row 2: Keyboard Layout Selector (always Alt+Shift)
        kb_box = QFrame(objectName="infoBox")
        kb_lay = QVBoxLayout(kb_box)
        self.lbl_kb_sec = QLabel("", objectName="sectionLabel")
        kb_lay.addWidget(self.lbl_kb_sec)

        kb_grid = QHBoxLayout()
        kb_grid.setSpacing(14)

        k1_col = QVBoxLayout()
        self.lbl_kb1 = QLabel("", objectName="stepSub")
        self.kb1_combo = QComboBox()
        for code, name in KEYBOARDS:
            self.kb1_combo.addItem(name, code)
        self.kb1_combo.currentIndexChanged.connect(lambda: self.cfg.update(kb1=self.kb1_combo.currentData()))
        k1_col.addWidget(self.lbl_kb1)
        k1_col.addWidget(self.kb1_combo)
        kb_grid.addLayout(k1_col, 1)

        k2_col = QVBoxLayout()
        self.lbl_kb2 = QLabel("", objectName="stepSub")
        self.kb2_combo = QComboBox()
        for code, name in KEYBOARDS:
            self.kb2_combo.addItem(name, code)
        self.kb2_combo.addItem("Single layout only", "none")
        self.kb2_combo.currentIndexChanged.connect(lambda: self.cfg.update(kb2=self.kb2_combo.currentData()))
        k2_col.addWidget(self.lbl_kb2)
        k2_col.addWidget(self.kb2_combo)
        kb_grid.addLayout(k2_col, 1)

        kb_lay.addLayout(kb_grid)
        lay.addWidget(kb_box)

        # Set default kb combos
        for combo, target in ((self.kb1_combo, self.cfg["kb1"]), (self.kb2_combo, self.cfg["kb2"])):
            for i in range(combo.count()):
                if combo.itemData(i) == target:
                    combo.setCurrentIndex(i)
                    break

        lay.addStretch()
        return w

    def build_disk_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(28, 24, 28, 20)
        lay.setSpacing(14)

        self.lbl_disk_h = QLabel("", objectName="stepTitle")
        self.lbl_disk_s = QLabel("", objectName="stepSub")
        lay.addWidget(self.lbl_disk_h)
        lay.addWidget(self.lbl_disk_s)

        mode_row = QHBoxLayout()
        self.btn_mode_erase = QPushButton("", objectName="card")
        self.btn_mode_dual = QPushButton("", objectName="card")
        self.btn_mode_erase.clicked.connect(lambda: self.set_part_mode("erase"))
        self.btn_mode_dual.clicked.connect(lambda: self.set_part_mode("dual"))
        mode_row.addWidget(self.btn_mode_erase)
        mode_row.addWidget(self.btn_mode_dual)
        lay.addLayout(mode_row)

        self.erase_frame = QFrame(objectName="infoBox")
        ef = QVBoxLayout(self.erase_frame)
        ef.addWidget(QLabel("TARGET DISK (ALL DATA WILL BE ERASED)", objectName="sectionLabel"))
        self.disk_combo = QComboBox()
        ef.addWidget(self.disk_combo)
        lay.addWidget(self.erase_frame)

        self.dual_frame = QFrame(objectName="infoBox")
        df = QVBoxLayout(self.dual_frame)
        df.setSpacing(10)
        df.addWidget(QLabel("DUAL-BOOT ALONGSIDE WINDOWS (WINDOWS EFI IS NEVER FORMATTED)", objectName="sectionLabel"))

        # 3 sub-mode buttons: Unallocated free space | Shrink Windows | Manual partitions
        sub_row = QHBoxLayout()
        sub_row.setSpacing(8)
        self.btn_dual_free = QPushButton("Свободное место (Авто)", objectName="card")
        self.btn_dual_shrink = QPushButton("Сжать Windows (Авто)", objectName="card")
        self.btn_dual_manual = QPushButton("Выбрать вручную", objectName="card")
        for b, sm in ((self.btn_dual_free, "free"), (self.btn_dual_shrink, "shrink"), (self.btn_dual_manual, "manual")):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _, m=sm: self.set_dual_submode(m))
            sub_row.addWidget(b)
        df.addLayout(sub_row)

        # Sub-panel 1: Unallocated free space (best & safest) with interactive split bar
        self.dual_free_box = QWidget()
        fl = QVBoxLayout(self.dual_free_box)
        fl.setContentsMargins(0, 4, 0, 0)
        fl.setSpacing(8)
        self.lbl_free_hint = QLabel(
            "Перетяните бегунок прямо на полоске, чтобы выбрать, сколько свободного места выделить под ChorOS "
            "(1 ГБ EFI + остальное под Btrfs). Windows и её 100 МБ EFI не затрагиваются.",
            objectName="stepSub"
        )
        self.lbl_free_hint.setWordWrap(True)
        fl.addWidget(self.lbl_free_hint)
        self.free_combo = QComboBox()
        self.free_combo.currentIndexChanged.connect(self.on_free_space_changed)
        fl.addWidget(self.free_combo)

        self.free_split_bar = PartitionSplitBar(left_label="Оставить свободным", left_color="#334155", left_color_dark="#1e293b")
        self.free_split_bar.valueChanged.connect(self.on_free_size_changed)
        fl.addWidget(self.free_split_bar)

        free_ctrl = QHBoxLayout()
        self.lbl_free_split = QLabel("", styleSheet="color:#00f5d4; font-weight:600; font-size:12px;")
        self.free_spin = QSpinBox()
        self.free_spin.setSuffix(" ГБ")
        self.free_spin.setMinimum(16)
        self.free_spin.setMaximum(4096)
        self.free_spin.setFixedWidth(105)
        self.free_spin.valueChanged.connect(self.on_free_size_changed)
        free_ctrl.addWidget(self.lbl_free_split, 1)
        free_ctrl.addWidget(QLabel("Под ChorOS:", objectName="stepSub"))
        free_ctrl.addWidget(self.free_spin)
        fl.addLayout(free_ctrl)
        df.addWidget(self.dual_free_box)

        # Sub-panel 2: Auto-shrink Windows NTFS with interactive draggable split bar
        self.dual_shrink_box = QWidget()
        sl = QVBoxLayout(self.dual_shrink_box)
        sl.setContentsMargins(0, 4, 0, 0)
        sl.setSpacing(8)
        sl.addWidget(QLabel("Раздел Windows (NTFS) — перетяните разделитель на полоске, чтобы выделить место под ChorOS:", objectName="stepSub"))
        self.shrink_combo = QComboBox()
        self.shrink_combo.currentIndexChanged.connect(self.on_shrink_part_changed)
        sl.addWidget(self.shrink_combo)

        self.lbl_shrink_status = QLabel("", objectName="stepSub")
        self.lbl_shrink_status.setWordWrap(True)
        sl.addWidget(self.lbl_shrink_status)

        self.shrink_split_bar = PartitionSplitBar(left_label="Windows", left_color="#2563eb", left_color_dark="#1e3a8a")
        self.shrink_split_bar.valueChanged.connect(self.on_shrink_slider_changed)
        sl.addWidget(self.shrink_split_bar)

        shrink_ctrl = QHBoxLayout()
        self.lbl_shrink_split = QLabel("", styleSheet="color:#00f5d4; font-weight:600; font-size:12px;")
        self.shrink_spin = QSpinBox()
        self.shrink_spin.setSuffix(" ГБ")
        self.shrink_spin.setMinimum(20)
        self.shrink_spin.setMaximum(4096)
        self.shrink_spin.setFixedWidth(105)
        self.shrink_spin.valueChanged.connect(self.on_shrink_slider_changed)
        shrink_ctrl.addWidget(self.lbl_shrink_split, 1)
        shrink_ctrl.addWidget(QLabel("Под ChorOS:", objectName="stepSub"))
        shrink_ctrl.addWidget(self.shrink_spin)
        sl.addLayout(shrink_ctrl)
        df.addWidget(self.dual_shrink_box)

        # Sub-panel 3: Manual partitions (with smart 100 MB Windows EFI protection)
        self.dual_manual_box = QWidget()
        ml = QVBoxLayout(self.dual_manual_box)
        ml.setContentsMargins(0, 4, 0, 0)
        ml.setSpacing(6)
        ml.addWidget(QLabel("1. Существующий EFI-раздел (FAT32, не форматируется):", objectName="stepSub"))
        self.efi_combo = QComboBox()
        self.efi_combo.currentIndexChanged.connect(self.update_manual_efi_hint)
        ml.addWidget(self.efi_combo)
        ml.addWidget(QLabel("2. Целевой раздел под ChorOS (будет отформатирован в Btrfs, ≥ 16 ГБ):", objectName="stepSub"))
        self.root_combo = QComboBox()
        self.root_combo.currentIndexChanged.connect(self.update_manual_efi_hint)
        ml.addWidget(self.root_combo)
        self.lbl_manual_warn = QLabel("", objectName="stepSub")
        self.lbl_manual_warn.setWordWrap(True)
        ml.addWidget(self.lbl_manual_warn)
        df.addWidget(self.dual_manual_box)

        gp_row = QHBoxLayout()
        btn_gp = QPushButton("GParted", objectName="secondaryBtn")
        btn_gp.clicked.connect(lambda: subprocess.Popen(["gparted"]))
        btn_ref = QPushButton("↻ Обновить диски", objectName="secondaryBtn")
        btn_ref.clicked.connect(self.refresh_disks)
        gp_row.addWidget(btn_gp)
        gp_row.addWidget(btn_ref)
        gp_row.addStretch()
        df.addLayout(gp_row)
        lay.addWidget(self.dual_frame)

        lay.addStretch()
        self._parts_detailed = []
        self._free_spaces = []
        self._shrink_probes = {}
        self.refresh_disks()
        self.set_part_mode("erase")
        return w

    def set_dual_submode(self, submode):
        self.cfg["dual_submode"] = submode
        for b, m in ((self.btn_dual_free, "free"), (self.btn_dual_shrink, "shrink"), (self.btn_dual_manual, "manual")):
            b.setProperty("selected", m == submode)
            b.style().unpolish(b); b.style().polish(b)
        self.dual_free_box.setVisible(submode == "free")
        self.dual_shrink_box.setVisible(submode == "shrink")
        self.dual_manual_box.setVisible(submode == "manual")
        if submode == "free":
            self.on_free_space_changed()
        elif submode == "shrink":
            self.on_shrink_part_changed()
        elif submode == "manual":
            self.update_manual_efi_hint()

    def on_free_space_changed(self):
        idx = self.free_combo.currentIndex()
        sp = self.free_combo.itemData(idx) if idx >= 0 else None
        if not sp:
            self.free_split_bar.configure(100, 16, 100, 100, enabled=False)
            self.free_spin.setEnabled(False)
            self.lbl_free_split.setText("Нет свободной области ≥ 16 ГБ")
            return
        max_gb = max(16, int(sp["size_gb"]))
        self.free_spin.setEnabled(True)
        self.free_spin.blockSignals(True)
        self.free_spin.setMinimum(16)
        self.free_spin.setMaximum(max_gb)
        self.free_spin.setValue(max_gb)
        self.free_spin.blockSignals(False)
        self.free_split_bar.configure(sp["size_gb"], 16, max_gb, max_gb, min_left_gb=0.0, enabled=True)
        self.on_free_size_changed(max_gb)

    def on_free_size_changed(self, val):
        idx = self.free_combo.currentIndex()
        sp = self.free_combo.itemData(idx) if idx >= 0 else None
        if not sp:
            return
        max_gb = max(16, int(sp["size_gb"]))
        val = max(16, min(max_gb, int(val)))
        self.free_split_bar.setValue(val)
        self.free_spin.blockSignals(True)
        self.free_spin.setValue(val)
        self.free_spin.blockSignals(False)
        left_gb = max(0.0, sp["size_gb"] - val)
        self.cfg["free_space"] = sp
        self.cfg["free_gb"] = val
        self.lbl_free_split.setText(
            f"Останется свободным: ~{left_gb:.1f} ГБ   |   ChorOS: {val} ГБ (1 ГБ EFI + {val - 1} ГБ Btrfs)"
        )

    def on_shrink_part_changed(self):
        idx = self.shrink_combo.currentIndex()
        pinfo = self.shrink_combo.itemData(idx) if idx >= 0 else None
        if not pinfo:
            self.shrink_split_bar.configure(100, 20, 80, 40, enabled=False)
            self.shrink_spin.setEnabled(False)
            self.lbl_shrink_status.setText("⚠ Не найдено разделов Windows (NTFS ≥ 18 ГБ). Выберите «Свободное место» или «Выбрать вручную».")
            self.lbl_shrink_status.setStyleSheet("color:#fbbf24;")
            self.lbl_shrink_split.setText("")
            self._cur_shrink_probe = None
            return
        dev = pinfo["dev"]
        if dev not in self._shrink_probes:
            self._shrink_probes[dev] = probe_ntfs_shrinkable(pinfo)
        probe = self._shrink_probes[dev]
        self._cur_shrink_probe = probe
        if not probe["ok"]:
            self.shrink_split_bar.configure(pinfo["size_gb"], 20, 40, 20, enabled=False)
            self.shrink_spin.setEnabled(False)
            hint = probe["error"]
            if probe.get("hibernated"):
                hint += " — зайдите в Windows и нажмите «Перезагрузка» (не «Завершение работы»), чтобы отключить Fast Startup, либо сожмите диск C: в Управлении дисками Windows."
            self.lbl_shrink_status.setText(f"⚠ {hint}")
            self.lbl_shrink_status.setStyleSheet("color:#fb7185;")
            self.lbl_shrink_split.setText("")
            return
        max_gb = max(20, probe["max_choros_gb"])
        default_gb = min(max_gb, max(32, max_gb // 2))
        min_win_gb = probe["min_win_b"] / (1024**3)
        self.shrink_spin.setEnabled(True)
        self.shrink_spin.blockSignals(True)
        self.shrink_spin.setMinimum(20)
        self.shrink_spin.setMaximum(max_gb)
        self.shrink_spin.setValue(default_gb)
        self.shrink_spin.blockSignals(False)
        self.shrink_split_bar.configure(pinfo["size_gb"], 20, max_gb, default_gb, min_left_gb=min_win_gb, enabled=True)
        self.lbl_shrink_status.setText("✓ Можно безопасно сжать Windows. Тяните разделитель на полоске (тёмная зона слева — файлы Windows):")
        self.lbl_shrink_status.setStyleSheet("color:#34d399;")
        self.on_shrink_slider_changed(default_gb)

    def on_shrink_slider_changed(self, val):
        idx = self.shrink_combo.currentIndex()
        pinfo = self.shrink_combo.itemData(idx) if idx >= 0 else None
        if not pinfo:
            return
        probe = getattr(self, "_cur_shrink_probe", None)
        max_gb = max(20, probe["max_choros_gb"]) if (probe and probe.get("ok")) else 20
        val = max(20, min(max_gb, int(val)))
        self.shrink_split_bar.setValue(val)
        self.shrink_spin.blockSignals(True)
        self.shrink_spin.setValue(val)
        self.shrink_spin.blockSignals(False)
        total_gb = pinfo["size_gb"]
        win_gb = max(0.0, total_gb - val)
        self.cfg["shrink_part"] = pinfo["dev"]
        self.cfg["shrink_gb"] = int(val)
        self.lbl_shrink_split.setText(
            f"Windows останется: ~{win_gb:.1f} ГБ   |   ChorOS: {val} ГБ (1 ГБ EFI + {val - 1} ГБ Btrfs)"
        )

    def update_manual_efi_hint(self):
        efi_dev = self.efi_combo.currentData() or ""
        root_dev = self.root_combo.currentData() or ""
        pmap = {p["dev"]: p for p in self._parts_detailed}
        ep = pmap.get(efi_dev)
        rp = pmap.get(root_dev)
        msgs = []
        color = "#94a3b8"
        if efi_dev and root_dev and efi_dev == root_dev:
            msgs.append("✗ Ошибка: EFI и раздел ChorOS не могут быть одним и тем же разделом!")
            color = "#fb7185"
        if rp and rp["is_win_ntfs"]:
            msgs.append("⚠ Внимание: выбранный целевой раздел — это Windows (NTFS)! Форматирование сотрёт Windows.")
            color = "#fb7185"
        if rp and rp["size_gb"] < 15.0:
            msgs.append(f"⚠ Целевой раздел слишком мал ({rp['size_gb']:.1f} ГБ — нужно минимум 15 ГБ).")
            color = "#fb7185"
        if ep and ep.get("free_mb") is not None and ep["free_mb"] < 140:
            msgs.append(
                f"ℹ В выбранном EFI ({efi_dev}) свободно только {ep['free_mb']} МБ (стандартный 100 МБ Windows EFI). "
                "Установщик сам выделит отдельный 1 ГБ EFI внутри целевого раздела ChorOS, не трогая Windows EFI!"
            )
            if color == "#94a3b8":
                color = "#38bdf8"
        self.lbl_manual_warn.setText("\n".join(msgs))
        self.lbl_manual_warn.setStyleSheet(f"color:{color};")

    def refresh_disks(self):
        self._shrink_probes = {}
        self.disk_combo.clear()
        for dev, label in detect_disks():
            self.disk_combo.addItem(label, dev)

        self._parts_detailed = detect_partitions_detailed()
        self._free_spaces = detect_unallocated_spaces(min_gb=16.0)

        self.free_combo.clear()
        if self._free_spaces:
            for sp in self._free_spaces:
                self.free_combo.addItem(sp["display"], sp)
        else:
            self.free_combo.addItem("Неразмеченного места ≥ 16 ГБ не найдено (используйте «Сжать Windows» или GParted)", None)

        self.shrink_combo.clear()
        win_parts = [p for p in self._parts_detailed if p["is_win_ntfs"]]
        for p in win_parts:
            self.shrink_combo.addItem(p["display"], p)

        self.efi_combo.blockSignals(True)
        self.root_combo.blockSignals(True)
        self.efi_combo.clear()
        self.root_combo.clear()
        efi_best_idx = 0
        root_best_idx = -1
        for i, p in enumerate(self._parts_detailed):
            self.efi_combo.addItem(p["display"], p["dev"])
            self.root_combo.addItem(p["display"], p["dev"])
            if p["has_win_efi"] or (p["is_efi"] and efi_best_idx == 0):
                efi_best_idx = i
            if (not p["is_efi"]) and (not p["is_win_ntfs"]) and p["size_gb"] >= 15.0 and root_best_idx == -1:
                root_best_idx = i
        if self.efi_combo.count() > 0:
            self.efi_combo.setCurrentIndex(efi_best_idx)
        if root_best_idx >= 0:
            self.root_combo.setCurrentIndex(root_best_idx)
        elif self.root_combo.count() > 1:
            self.root_combo.setCurrentIndex(1 if efi_best_idx == 0 else 0)
        self.efi_combo.blockSignals(False)
        self.root_combo.blockSignals(False)

        # Smart default sub-mode: free space if available, else shrink Windows if NTFS found, else manual
        if self._free_spaces:
            self.set_dual_submode("free")
        elif win_parts:
            self.set_dual_submode("shrink")
        else:
            self.set_dual_submode("manual")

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

        self.lbl_browser_h = QLabel("", objectName="stepTitle")
        self.lbl_browser_s = QLabel("", objectName="stepSub")
        lay.addWidget(self.lbl_browser_h)
        lay.addWidget(self.lbl_browser_s)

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
        QVBoxLayout(desc_box).addWidget(self.browser_desc)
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
                    self.browser_preview.setPixmap(QPixmap(str(img_path)).scaled(420, 240, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                self.browser_desc.setText(f"{name}: {desc}")

    def build_packages_page(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(28, 22, 28, 20)
        lay.setSpacing(12)

        self.lbl_pkg_h = QLabel("", objectName="stepTitle")
        self.lbl_pkg_s = QLabel("", objectName="stepSub")
        lay.addWidget(self.lbl_pkg_h)
        lay.addWidget(self.lbl_pkg_s)

        self.lbl_de_sec = QLabel("", objectName="sectionLabel")
        lay.addWidget(self.lbl_de_sec)
        de_split = QHBoxLayout()
        de_split.setSpacing(12)
        de_left = QVBoxLayout()
        de_left.setSpacing(6)
        self.de_btns = {}
        for k, name, desc, _ in DES:
            btn = QPushButton(f"{name}\n{desc}", objectName="card")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, key=k: self.select_de(key))
            de_left.addWidget(btn)
            self.de_btns[k] = btn
        de_split.addLayout(de_left, 5)

        self.de_preview = QLabel()
        self.de_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.de_preview.setMinimumSize(360, 210)
        self.de_preview.setStyleSheet("background:#0b0f1a; border:1px solid #26334f; border-radius:12px; padding:6px;")
        de_split.addWidget(self.de_preview, 6)
        lay.addLayout(de_split)

        gpu_hdr = QHBoxLayout()
        self.lbl_gpu_sec = QLabel("", objectName="sectionLabel")
        gpu_hdr.addWidget(self.lbl_gpu_sec)
        gpu_hdr.addStretch()
        short_gpu = (self._detected_gpu_name[:52] + "…") if len(self._detected_gpu_name) > 54 else self._detected_gpu_name
        self.lbl_gpu_det = QLabel(f"✓ Auto-detected: {short_gpu}", styleSheet="color: #00f5d4; font-size: 11px; font-weight: 600;")
        gpu_hdr.addWidget(self.lbl_gpu_det)
        lay.addLayout(gpu_hdr)

        gpu_grid = QGridLayout()
        gpu_grid.setSpacing(8)
        self.gpu_btns = {}
        for i, (k, name, desc, _) in enumerate(GPUS):
            btn = QPushButton(f"{name}\n{desc}", objectName="card")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, key=k: self.select_gpu(key))
            gpu_grid.addWidget(btn, i // 3, i % 3)
            self.gpu_btns[k] = btn
        lay.addLayout(gpu_grid)

        self.lbl_apps_sec = QLabel("", objectName="sectionLabel")
        lay.addWidget(self.lbl_apps_sec)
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

        self.lbl_ai_sec = QLabel("AI-АГЕНТЫ И ДОП. ИНСТРУМЕНТЫ / AI AGENTS & TOOLS", objectName="sectionLabel")
        lay.addWidget(self.lbl_ai_sec)
        ai_grid = QGridLayout()
        ai_grid.setSpacing(8)
        self.extra_btns = {}
        self.antigravity_pill = None
        self.chk_ai_unlocker = None

        for i, (k, name, desc, _, _) in enumerate(AI_AND_TOOLS):
            if k == "antigravity":
                pill = QFrame(objectName="subPill")
                pl = QVBoxLayout(pill)
                pl.setContentsMargins(0, 0, 0, 0)
                pl.setSpacing(0)
                btn = QPushButton(f"+ {name}\n{desc}", objectName="subCardBtn")
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.clicked.connect(lambda _, key=k: self.toggle_extra(key))
                pl.addWidget(btn)

                chk = QCheckBox("Установить AI-Unlocker", objectName="subCheck")
                chk.setCursor(Qt.CursorShape.PointingHandCursor)
                chk.setChecked(True)
                chk.toggled.connect(lambda checked: self.cfg.update(ai_unlocker=checked))
                pl.addWidget(chk)

                self.antigravity_pill = pill
                self.chk_ai_unlocker = chk
                self.extra_btns[k] = btn
                ai_grid.addWidget(pill, i // 2, i % 2)
            else:
                btn = QPushButton(f"+ {name}\n{desc}", objectName="card")
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.clicked.connect(lambda _, key=k: self.toggle_extra(key))
                self.extra_btns[k] = btn
                ai_grid.addWidget(btn, i // 2, i % 2)
        lay.addLayout(ai_grid)

        mand = QFrame(objectName="accentBox")
        ml = QVBoxLayout(mand)
        ml.setContentsMargins(14, 10, 14, 10)
        m_lbl = QLabel("✓ Included: Alacritty (0.75 opacity), Mousepad, KCalc, KolourPaint, Dolphin, GParted, Gwenview, VLC, Ark, Okular, yay, Inter & Noto fonts.")
        m_lbl.setWordWrap(True)
        m_lbl.setStyleSheet("color: #bae6fd; font-size: 12px;")
        ml.addWidget(m_lbl)
        lay.addWidget(mand)
        lay.addStretch()

        self.select_de("kde")
        self.select_gpu(self._detected_gpu_key)
        self.refresh_apps()
        scroll.setWidget(w)
        return scroll

    def select_de(self, k):
        self.cfg["de"] = k
        for key, btn in self.de_btns.items():
            btn.setProperty("selected", key == k)
            btn.style().unpolish(btn); btn.style().polish(btn)
        img_path = ASSETS_DIR / "desktops" / f"{k}.png"
        if img_path.exists():
            self.de_preview.setPixmap(QPixmap(str(img_path)).scaled(380, 215, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))

    def select_gpu(self, k):
        self.cfg["gpu"] = k
        for key, btn in self.gpu_btns.items():
            btn.setProperty("selected", key == k)
            btn.style().unpolish(btn); btn.style().polish(btn)

    def toggle_app(self, k):
        self.cfg["apps"][k] = not self.cfg["apps"][k]
        self.refresh_apps()

    def toggle_extra(self, k):
        self.cfg["extra_tools"][k] = not self.cfg["extra_tools"][k]
        self.refresh_apps()

    def refresh_apps(self):
        for k, name, _, _ in OPTIONAL_APPS:
            sel = self.cfg["apps"][k]
            btn = self.app_btns[k]
            btn.setText(f"✓ {name}" if sel else f"+ {name}")
            btn.setProperty("selected", sel)
            btn.style().unpolish(btn); btn.style().polish(btn)

        for k, name, desc, _, _ in AI_AND_TOOLS:
            sel = self.cfg["extra_tools"][k]
            btn = self.extra_btns[k]
            show_desc = desc
            if k == "choros-store" and self.cfg.get("lang", "ru") != "ru":
                show_desc = "Apps Market from AUR/Pacman"
            btn.setText(f"✓ {name}\n{show_desc}" if sel else f"+ {name}\n{show_desc}")
            btn.setProperty("selected", sel)
            btn.style().unpolish(btn); btn.style().polish(btn)
            if k == "antigravity" and self.antigravity_pill is not None:
                self.antigravity_pill.setProperty("selected", sel)
                self.antigravity_pill.style().unpolish(self.antigravity_pill)
                self.antigravity_pill.style().polish(self.antigravity_pill)
                if self.chk_ai_unlocker is not None:
                    self.chk_ai_unlocker.setEnabled(sel)

    def build_user_page(self):
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(28, 24, 28, 20)
        lay.setSpacing(12)

        self.lbl_user_h = QLabel("", objectName="stepTitle")
        self.lbl_user_s = QLabel("", objectName="stepSub")
        lay.addWidget(self.lbl_user_h)
        lay.addWidget(self.lbl_user_s)

        form = QFrame(objectName="infoBox")
        fl = QVBoxLayout(form)
        fl.setSpacing(10)
        fl.addWidget(QLabel("Username (latin, no spaces):", objectName="stepSub"))
        self.in_user = QLineEdit("user")
        fl.addWidget(self.in_user)
        fl.addWidget(QLabel("Hostname:", objectName="stepSub"))
        self.in_host = QLineEdit("choros-pc")
        fl.addWidget(self.in_host)
        fl.addWidget(QLabel("Password:", objectName="stepSub"))
        self.in_pass = QLineEdit()
        self.in_pass.setEchoMode(QLineEdit.EchoMode.Password)
        fl.addWidget(self.in_pass)
        fl.addWidget(QLabel("Confirm password:", objectName="stepSub"))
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

        self.lbl_sum_h = QLabel("", objectName="stepTitle")
        self.lbl_sum_s = QLabel("", objectName="stepSub")
        lay.addWidget(self.lbl_sum_h)
        lay.addWidget(self.lbl_sum_s)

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
        self.lbl_inst_h = QLabel("", objectName="stepTitle")
        self.lbl_inst_s = QLabel("", objectName="stepSub")
        bl.addWidget(self.lbl_inst_h)
        bl.addWidget(self.lbl_inst_s)
        lay.addWidget(banner)

        self.inst_stage = QLabel("...", styleSheet="color:#00f5d4; font-weight:600;")
        lay.addWidget(self.inst_stage)
        self.inst_bar = QProgressBar()
        self.inst_bar.setRange(0, 100)
        lay.addWidget(self.inst_bar)
        self.inst_log = QPlainTextEdit(objectName="logView")
        self.inst_log.setReadOnly(True)
        self.inst_log.setMaximumBlockCount(1500)
        lay.addWidget(self.inst_log, 1)
        return w

    def update_summary(self):
        self.cfg["disk"] = self.disk_combo.currentData() or ""
        self.cfg["efi_part"] = self.efi_combo.currentData() or ""
        self.cfg["root_part"] = self.root_combo.currentData() or ""
        self.cfg["free_space"] = self.free_combo.currentData()
        if self.cfg["free_space"]:
            self.cfg["free_gb"] = int(self.free_spin.value())
        if self.shrink_combo.currentIndex() >= 0 and self.shrink_combo.currentData():
            self.cfg["shrink_part"] = self.shrink_combo.currentData()["dev"]
            self.cfg["shrink_gb"] = int(self.shrink_spin.value())
        self.cfg["username"] = self.in_user.text().strip()
        self.cfg["hostname"] = self.in_host.text().strip() or "choros-pc"
        self.cfg["password"] = self.in_pass.text()

        de_name = dict((k, n) for k, n, _, _ in DES)[self.cfg["de"]]
        gpu_name = dict((k, n) for k, n, _, _ in GPUS)[self.cfg["gpu"]]
        br_name = dict((k, n) for k, n, _, _, _ in BROWSERS)[self.cfg["browser"]]
        lang_name = dict((c, n) for c, n, _, _, _ in LANGUAGES)[self.cfg["lang"]]
        kb_str = self.cfg["kb1"] if (self.cfg["kb2"] in ("none", "", self.cfg["kb1"])) else f"{self.cfg['kb1']} + {self.cfg['kb2']} (Alt+Shift)"
        apps = [n for k, n, _, _ in OPTIONAL_APPS if self.cfg["apps"][k]]
        for k, n, _, _, _ in AI_AND_TOOLS:
            if self.cfg["extra_tools"].get(k):
                if k == "antigravity" and self.cfg.get("ai_unlocker", True):
                    apps.append(f"{n} + AI-Unlocker")
                else:
                    apps.append(n)
        if self.cfg["part_mode"] == "erase":
            disk_txt = f"Erase {self.cfg['disk']} (1 GB EFI + Btrfs)"
        elif self.cfg.get("dual_submode") == "free" and self.cfg.get("free_space"):
            sp = self.cfg["free_space"]
            disk_txt = f"Dual-boot (Free space): {sp['disk']} — allocate {self.cfg.get('free_gb', int(sp['size_gb']))} GB of {sp['size_gb']:.1f} GB (new 1 GB ChorOS EFI + Btrfs; Windows untouched)"
        elif self.cfg.get("dual_submode") == "shrink":
            disk_txt = f"Dual-boot (Shrink Windows): {self.cfg['shrink_part']} -> allocate {self.cfg['shrink_gb']} GB for ChorOS (1 GB EFI + Btrfs)"
        else:
            disk_txt = f"Dual-boot (Manual): EFI={self.cfg['efi_part']}, Root={self.cfg['root_part']} (Btrfs)"

        boot_mode_txt = "Limine (UEFI + Windows 11 auto-detect)" if self._efi_ok else "Limine (Legacy BIOS / MBR)"
        self.summary_label.setText(
            f"<b>Language:</b> {lang_name} · <b>Timezone:</b> {self.cfg['timezone']} · <b>Keyboard:</b> {kb_str}<br>"
            f"<b>Disk:</b> {disk_txt}<br>"
            f"<b>Desktop:</b> <span style='color:#00f5d4'>{de_name}</span><br>"
            f"<b>GPU Driver:</b> <span style='color:#34d399'>{gpu_name}</span><br>"
            f"<b>Default Browser:</b> <span style='color:#c084fc'>{br_name}</span><br>"
            f"<b>Optional Apps:</b> {', '.join(apps) if apps else 'Base set only'}<br>"
            f"<b>User:</b> {self.cfg['username']}@{self.cfg['hostname']}<br>"
            f"<b>Bootloader:</b> {boot_mode_txt}"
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

        self.btn_back.setText(self.t("back"))
        self.btn_back.setEnabled(0 < self.current_step < 6)
        if self.current_step == 5:
            self.btn_next.setText(self.t("install_now"))
            self.btn_next.setEnabled(True)
        elif self.current_step == 6:
            self.btn_next.setText(self.t("installing"))
            self.btn_next.setEnabled(False)
        else:
            self.btn_next.setText(self.t("next"))
            self.btn_next.setEnabled(True)

    def go_prev(self):
        if self.current_step > 0:
            self.set_step(self.current_step - 1)

    def go_next(self):
        if self.current_step == 1:
            if self.cfg["part_mode"] == "erase":
                if not self.disk_combo.currentData():
                    QMessageBox.warning(self, "ChorOS", "Выберите целевой диск для установки.")
                    return
            else:
                sm = self.cfg.get("dual_submode", "manual")
                if sm == "free":
                    if not self.free_combo.currentData():
                        QMessageBox.warning(
                            self, "ChorOS",
                            "Неразмеченного места ≥ 16 ГБ не найдено.\nПереключитесь на «Сжать Windows (Авто)» или освободите место в GParted."
                        )
                        return
                elif sm == "shrink":
                    probe = getattr(self, "_cur_shrink_probe", None)
                    if not probe or not probe.get("ok"):
                        QMessageBox.warning(
                            self, "ChorOS",
                            "Невозможно автоматически сжать выбранный раздел Windows.\n"
                            "Если включён Fast Startup — перезагрузите Windows (кнопка «Перезагрузка»), либо сожмите диск C: в Windows и выберите «Свободное место»."
                        )
                        return
                else:
                    efi_dev = self.efi_combo.currentData() or ""
                    root_dev = self.root_combo.currentData() or ""
                    if not root_dev or (self._efi_ok and not efi_dev):
                        QMessageBox.warning(self, "ChorOS", "Выберите EFI-раздел и целевой раздел под ChorOS.")
                        return
                    if efi_dev == root_dev:
                        QMessageBox.warning(self, "ChorOS", "EFI-раздел и раздел под ChorOS не могут совпадать!")
                        return
                    pmap = {p["dev"]: p for p in self._parts_detailed}
                    rp = pmap.get(root_dev)
                    if rp and rp["size_gb"] < 15.0:
                        QMessageBox.warning(self, "ChorOS", f"Раздел {root_dev} слишком мал ({rp['size_gb']:.1f} ГБ). Минимум 15 ГБ.")
                        return
                    if rp and rp["is_win_ntfs"]:
                        ans = QMessageBox.warning(
                            self, "ChorOS — Внимание!",
                            f"Раздел {root_dev} похож на раздел Windows (NTFS)!\n"
                            "Если продолжить, Windows на этом разделе будет СТЁРТА.\n\n"
                            "Для сохранения Windows используйте «Сжать Windows (Авто)» или «Свободное место».\n"
                            "Всё равно отформатировать этот раздел?",
                            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                            QMessageBox.StandardButton.No,
                        )
                        if ans != QMessageBox.StandardButton.Yes:
                            return
        if self.current_step == 4:
            u = self.in_user.text().strip()
            p1, p2 = self.in_pass.text(), self.in_pass2.text()
            if not u or " " in u:
                QMessageBox.warning(self, "ChorOS", "Invalid username (latin letters, no spaces).")
                return
            if not p1 or p1 != p2:
                QMessageBox.warning(self, "ChorOS", "Passwords do not match or are empty.")
                return
        if self.current_step == 5:
            self.update_summary()
            ans = QMessageBox.question(self, self.t("confirm_t"), self.t("confirm_b"))
            if ans != QMessageBox.StandardButton.Yes:
                return
            self.set_step(6)
            self.start_install()
            return
        if self.current_step < 6:
            self.set_step(self.current_step + 1)

    def start_install(self):
        self._installing = True
        self._log_buf = []
        self._log_timer = QTimer(self)
        self._log_timer.setInterval(100)
        self._log_timer.timeout.connect(self._flush_log)
        self._log_timer.start()

        self.worker = InstallWorker(self.cfg)
        self.worker.progress.connect(lambda pct, txt: (self.inst_bar.setValue(pct), self.inst_stage.setText(txt)))
        self.worker.log.connect(self._queue_log)
        self.worker.finished_ok.connect(self.on_install_done)
        self.worker.start()

    def _queue_log(self, line):
        self._log_buf.append(line)

    def _flush_log(self):
        if not self._log_buf:
            return
        chunk = "\n".join(self._log_buf)
        self._log_buf.clear()
        self.inst_log.appendPlainText(chunk)

    def closeEvent(self, event):
        if getattr(self, "_installing", False):
            QMessageBox.warning(self, "ChorOS", "Installation is in progress — please wait until it finishes.")
            event.ignore()
            return
        super().closeEvent(event)

    def on_install_done(self, ok, msg):
        self._installing = False
        if hasattr(self, "_log_timer"):
            self._log_timer.stop()
            self._flush_log()
        if ok:
            self.btn_next.setText(self.t("reboot"))
            self.btn_next.setEnabled(True)
            self.btn_next.clicked.disconnect()
            self.btn_next.clicked.connect(lambda: subprocess.Popen(["systemctl", "reboot"]))
            QMessageBox.information(self, self.t("done_t"), msg)
        else:
            self.btn_back.setEnabled(True)
            QMessageBox.critical(self, "Error", msg)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(QSS)

    chosen_lang = "ru"
    if "--choose-lang" in sys.argv:
        dlg = LanguagePickerDialog()
        res = dlg.exec()
        if not dlg.launch_installer or res != QDialog.DialogCode.Accepted:
            sys.exit(0)
        chosen_lang = dlg.selected_lang

    win = ChorosInstaller(initial_lang=chosen_lang)
    win.show()
    sys.exit(app.exec())
