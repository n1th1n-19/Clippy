#!/usr/bin/env python3
import os
import socket
import sys
import threading

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk

from clipboard_monitor import ClipboardMonitor
from config import SOCKET_FILE
from history_store import HistoryStore
from popup_window import PopupWindow
from tray_icon import TrayIcon


class ClipboardApp:
    def __init__(self):
        self._store = HistoryStore()
        self._popup = PopupWindow(self._store)
        self._monitor = ClipboardMonitor(self._store)
        self._tray = TrayIcon(
            store=self._store,
            show_popup_fn=self._show_popup,
            quit_fn=self._quit,
        )

    def run(self):
        self._monitor.start()
        self._start_socket_listener()
        Gtk.main()

    def _show_popup(self):
        GLib.idle_add(self._popup.show_at_cursor)

    def _quit(self):
        Gtk.main_quit()

    def _start_socket_listener(self):
        if SOCKET_FILE.exists():
            SOCKET_FILE.unlink()

        server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        server.bind(str(SOCKET_FILE))
        server.listen(5)

        def _listen():
            while True:
                try:
                    conn, _ = server.accept()
                    data = conn.recv(64).decode().strip()
                    conn.close()
                    if data == "SHOW":
                        GLib.idle_add(self._popup.show_at_cursor)
                except Exception:
                    pass

        thread = threading.Thread(target=_listen, daemon=True)
        thread.start()


def _check_already_running() -> bool:
    """Send SHOW to existing instance if running, return True if signal was sent."""
    if not SOCKET_FILE.exists():
        return False
    try:
        client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        client.connect(str(SOCKET_FILE))
        client.sendall(b"SHOW")
        client.close()
        return True
    except Exception:
        return False


if __name__ == "__main__":
    if "--show" in sys.argv:
        if not _check_already_running():
            print("clipboard-manager is not running", file=sys.stderr)
            sys.exit(1)
        sys.exit(0)

    if _check_already_running():
        print("clipboard-manager already running — sent SHOW signal")
        sys.exit(0)

    app = ClipboardApp()
    app.run()
