import gi
gi.require_version("Gtk", "3.0")
gi.require_version("AppIndicator3", "0.1")
from gi.repository import AppIndicator3, Gtk

from history_store import HistoryStore


class TrayIcon:
    def __init__(self, store: HistoryStore, show_popup_fn, quit_fn):
        self._store = store
        self._show_popup = show_popup_fn
        self._quit = quit_fn

        self._indicator = AppIndicator3.Indicator.new(
            "clipboard-manager",
            "edit-paste",
            AppIndicator3.IndicatorCategory.APPLICATION_STATUS,
        )
        self._indicator.set_status(AppIndicator3.IndicatorStatus.ACTIVE)
        self._indicator.set_title("Clipboard Manager")
        self._indicator.set_menu(self._build_menu())

    def _build_menu(self) -> Gtk.Menu:
        menu = Gtk.Menu()

        show_item = Gtk.MenuItem(label="Show History")
        show_item.connect("activate", lambda _: self._show_popup())
        menu.append(show_item)

        menu.append(Gtk.SeparatorMenuItem())

        clear_item = Gtk.MenuItem(label="Clear History")
        clear_item.connect("activate", self._on_clear)
        menu.append(clear_item)

        menu.append(Gtk.SeparatorMenuItem())

        quit_item = Gtk.MenuItem(label="Quit")
        quit_item.connect("activate", lambda _: self._quit())
        menu.append(quit_item)

        menu.show_all()
        return menu

    def _on_clear(self, _):
        self._store.clear_history()
