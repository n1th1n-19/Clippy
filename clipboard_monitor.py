import base64
import io
import time

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib

from config import POLL_INTERVAL_MS
from history_store import ClipboardItem, HistoryStore


class ClipboardMonitor:
    def __init__(self, store: HistoryStore):
        self._store = store
        self._clipboard = Gtk_clipboard()
        self._last_text: str = ""
        self._last_image_hash: int = 0

    def start(self):
        GLib.timeout_add(POLL_INTERVAL_MS, self._poll)

    def _poll(self) -> bool:
        clipboard = self._clipboard

        # Try text first
        text = clipboard.wait_for_text()
        if text and text != self._last_text:
            self._last_text = text
            # Check if it looks like a file URI list
            if text.startswith("file://") or "\nfile://" in text:
                item = ClipboardItem(type="file", content=text.strip(), timestamp=time.time())
            else:
                item = ClipboardItem(type="text", content=text, timestamp=time.time())
            self._store.add(item)
            return True

        # Try image
        pixbuf = clipboard.wait_for_image()
        if pixbuf is not None:
            img_hash = hash((pixbuf.get_width(), pixbuf.get_height(), pixbuf.get_rowstride()))
            if img_hash != self._last_image_hash:
                self._last_image_hash = img_hash
                b64 = _pixbuf_to_base64(pixbuf)
                item = ClipboardItem(type="image", content=b64, timestamp=time.time())
                self._store.add(item)

        return True  # keep polling


def Gtk_clipboard():
    import gi
    gi.require_version("Gtk", "3.0")
    from gi.repository import Gtk, Gdk
    return Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)


def _pixbuf_to_base64(pixbuf) -> str:
    success, buf = pixbuf.save_to_bufferv("png", [], [])
    if success:
        return base64.b64encode(buf).decode()
    return ""
