#!/usr/bin/env python3
"""Minimal GTK4 + libadwaita SUDO_ASKPASS dialog for ChorOS Store."""
import os
import sys
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, Gtk

IS_RU = (os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or "").lower().startswith("ru")

CSS = """
window {
    background-color: #0e1015;
    color: #f4f5f7;
}
.ask-card {
    background-color: #14171f;
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 16px;
    padding: 22px;
}
.ask-title {
    font-size: 16px;
    font-weight: 700;
    color: #ffffff;
}
.ask-sub {
    font-size: 12px;
    color: rgba(255, 255, 255, 0.62);
}
entry {
    background-color: #0b0d12;
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 10px;
    padding: 8px 12px;
    min-height: 22px;
}
entry:focus-within {
    border-color: #ffffff;
}
button.ask-primary {
    background-color: #ffffff;
    color: #0a0b0e;
    font-weight: 700;
    border-radius: 10px;
    padding: 8px 18px;
}
button.ask-primary:hover {
    background-color: #e5e7eb;
}
button.ask-cancel {
    background-color: rgba(255, 255, 255, 0.06);
    color: rgba(255, 255, 255, 0.85);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 10px;
    padding: 8px 16px;
}
"""


class AskpassApp(Adw.Application):
    def __init__(self, prompt: str):
        super().__init__(application_id="org.choros.Askpass")
        self.prompt = prompt
        self.result = None

    def do_activate(self):
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        prov = Gtk.CssProvider()
        prov.load_from_string(CSS)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), prov, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        win = Adw.ApplicationWindow(application=self)
        win.set_title("ChorOS Store — Аутентификация" if IS_RU else "ChorOS Store — Authentication")
        win.set_default_size(400, 190)
        win.set_resizable(False)

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        outer.set_margin_top(14)
        outer.set_margin_bottom(14)
        outer.set_margin_start(14)
        outer.set_margin_end(14)

        card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        card.add_css_class("ask-card")

        title = Gtk.Label(
            label="Требуется пароль администратора" if IS_RU else "Administrator password required",
            xalign=0,
        )
        title.add_css_class("ask-title")
        card.append(title)

        sub = Gtk.Label(
            label="Введите пароль пользователя для установки или удаления пакетов"
            if IS_RU else "Enter your user password to install or remove packages",
            xalign=0,
            wrap=True,
        )
        sub.add_css_class("ask-sub")
        card.append(sub)

        entry = Gtk.PasswordEntry()
        entry.set_show_peek_icon(True)
        entry.set_property("placeholder-text", "Пароль..." if IS_RU else "Password...")
        card.append(entry)

        btns = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        btns.set_halign(Gtk.Align.END)
        btns.set_margin_top(4)

        b_cancel = Gtk.Button(label="Отмена" if IS_RU else "Cancel")
        b_cancel.add_css_class("ask-cancel")
        b_ok = Gtk.Button(label="Подтвердить" if IS_RU else "Authenticate")
        b_ok.add_css_class("ask-primary")

        def on_ok(*_):
            self.result = entry.get_text()
            win.close()

        def on_cancel(*_):
            self.result = None
            win.close()

        entry.connect("activate", on_ok)
        b_ok.connect("clicked", on_ok)
        b_cancel.connect("clicked", on_cancel)

        key = Gtk.EventControllerKey()
        key.connect("key-pressed", lambda _c, kv, _kc, _st: (on_cancel(), True)[1] if kv == Gdk.KEY_Escape else False)
        win.add_controller(key)

        btns.append(b_cancel)
        btns.append(b_ok)
        card.append(btns)
        outer.append(card)

        win.set_content(outer)
        win.present()
        entry.grab_focus()


def main():
    prompt = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else ""
    app = AskpassApp(prompt)
    app.run([])
    if app.result is not None:
        sys.stdout.write(app.result + "\n")
        sys.stdout.flush()
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
