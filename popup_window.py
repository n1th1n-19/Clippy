import base64
import time

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk

from history_store import ClipboardItem, HistoryStore

THUMBNAIL_SIZE = 64
ROW_CONTENT_WIDTH = 320


class PopupWindow:
    def __init__(self, store: HistoryStore):
        self._store = store
        self._just_shown = False
        self._window = self._build_window()

    def _build_window(self) -> Gtk.Window:
        win = Gtk.Window(type=Gtk.WindowType.TOPLEVEL)
        win.set_type_hint(Gdk.WindowTypeHint.POPUP_MENU)
        win.set_decorated(False)
        win.set_resizable(False)
        win.set_skip_taskbar_hint(True)
        win.set_skip_pager_hint(True)
        win.set_keep_above(True)

        win.connect("key-press-event", self._on_key_press)
        win.connect("focus-out-event", self._on_focus_out)

        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        outer.set_size_request(ROW_CONTENT_WIDTH + 40, -1)

        # Header
        header = Gtk.Label(label="📋  Clipboard History")
        header.set_xalign(0)
        header.get_style_context().add_class("popup-header")
        header.set_margin_top(10)
        header.set_margin_bottom(8)
        header.set_margin_start(12)
        outer.pack_start(header, False, False, 0)

        sep = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
        outer.pack_start(sep, False, False, 0)

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_max_content_height(480)
        scroll.set_propagate_natural_height(True)

        self._listbox = Gtk.ListBox()
        self._listbox.set_selection_mode(Gtk.SelectionMode.NONE)
        self._listbox.connect("row-activated", self._on_row_activated)
        scroll.add(self._listbox)
        outer.pack_start(scroll, True, True, 0)

        win.add(outer)
        self._apply_css(win)
        return win

    def _apply_css(self, win: Gtk.Window):
        css = b"""
        window {
            background-color: #2b2b2b;
            border: 1px solid #555;
            border-radius: 6px;
        }
        .popup-header {
            font-size: 13px;
            font-weight: bold;
            color: #ffffff;
        }
        .item-row {
            padding: 6px 10px;
            border-bottom: 1px solid #3a3a3a;
        }
        .item-row:hover {
            background-color: #3d3d3d;
        }
        .item-label {
            font-size: 12px;
            color: #e0e0e0;
        }
        .pin-badge {
            font-size: 11px;
            color: #aaaaaa;
        }
        .pin-separator {
            background-color: #555;
            min-height: 1px;
            margin: 4px 0;
        }
        """
        provider = Gtk.CssProvider()
        provider.load_from_data(css)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )

    def show_at_cursor(self):
        self._just_shown = True
        GLib.timeout_add(250, self._clear_just_shown)
        self._refresh_list()
        self._window.show_all()
        self._position_near_cursor()
        self._window.present()
        self._window.grab_focus()

    def _clear_just_shown(self) -> bool:
        self._just_shown = False
        return False

    def hide(self):
        self._window.hide()

    def _position_near_cursor(self):
        display = Gdk.Display.get_default()
        seat = display.get_default_seat()
        pointer = seat.get_pointer()
        _, cx, cy = pointer.get_position()

        screen = Gdk.Screen.get_default()
        sw = screen.get_width()
        sh = screen.get_height()

        self._window.realize()
        ww, wh = self._window.get_size()

        x = cx + 10
        y = cy + 10

        if x + ww > sw:
            x = cx - ww - 10
        if y + wh > sh:
            y = cy - wh - 10

        self._window.move(max(0, x), max(0, y))

    def _refresh_list(self):
        for child in self._listbox.get_children():
            self._listbox.remove(child)

        items = self._store.all_items()
        if not items:
            placeholder = Gtk.Label(label="No clipboard history yet.")
            placeholder.set_margin_top(16)
            placeholder.set_margin_bottom(16)
            self._listbox.add(placeholder)
            return

        pinned_items = [i for i in items if i.pinned]
        unpinned_items = [i for i in items if not i.pinned]

        for item in pinned_items:
            self._listbox.add(self._make_row(item))

        if pinned_items and unpinned_items:
            sep_row = Gtk.ListBoxRow()
            sep_row.set_selectable(False)
            sep_row.set_activatable(False)
            sep = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
            sep.get_style_context().add_class("pin-separator")
            sep_row.add(sep)
            self._listbox.add(sep_row)

        for item in unpinned_items:
            self._listbox.add(self._make_row(item))

        self._listbox.show_all()

    def _make_row(self, item: ClipboardItem) -> Gtk.ListBoxRow:
        row = Gtk.ListBoxRow()
        row.get_style_context().add_class("item-row")
        row._item = item

        hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        hbox.set_margin_top(4)
        hbox.set_margin_bottom(4)
        hbox.set_margin_start(8)
        hbox.set_margin_end(8)

        if item.type == "image":
            widget = self._make_image_widget(item.content)
        else:
            label = Gtk.Label(label=item.preview())
            label.set_xalign(0)
            label.set_ellipsize(3)  # PANGO_ELLIPSIZE_END
            label.set_max_width_chars(50)
            label.get_style_context().add_class("item-label")
            widget = label

        hbox.pack_start(widget, True, True, 0)

        if item.pinned:
            pin_label = Gtk.Label(label="📌")
            pin_label.get_style_context().add_class("pin-badge")
            hbox.pack_end(pin_label, False, False, 0)

        row.add(hbox)

        row.connect("button-press-event", self._on_row_button_press)
        return row

    def _make_image_widget(self, b64: str) -> Gtk.Image:
        try:
            data = base64.b64decode(b64)
            loader = GdkPixbuf.PixbufLoader.new_with_type("png")
            loader.write(data)
            loader.close()
            pixbuf = loader.get_pixbuf()
            scaled = pixbuf.scale_simple(THUMBNAIL_SIZE, THUMBNAIL_SIZE, GdkPixbuf.InterpType.BILINEAR)
            return Gtk.Image.new_from_pixbuf(scaled)
        except Exception:
            return Gtk.Image.new_from_icon_name("image-x-generic", Gtk.IconSize.DND)

    def _on_row_activated(self, listbox, row):
        if not hasattr(row, "_item"):
            return
        self._copy_to_clipboard(row._item)
        self.hide()

    def _on_row_button_press(self, row, event):
        if event.button == 3:  # right click
            self._show_context_menu(row._item, event)
            return True
        return False

    def _show_context_menu(self, item: ClipboardItem, event):
        menu = Gtk.Menu()

        if item.pinned:
            unpin = Gtk.MenuItem(label="Unpin")
            unpin.connect("activate", lambda _: self._action_unpin(item))
            menu.append(unpin)
        else:
            pin = Gtk.MenuItem(label="Pin")
            pin.connect("activate", lambda _: self._action_pin(item))
            menu.append(pin)

        delete = Gtk.MenuItem(label="Delete")
        delete.connect("activate", lambda _: self._action_delete(item))
        menu.append(delete)

        menu.show_all()
        menu.popup_at_pointer(event)

    def _action_pin(self, item: ClipboardItem):
        self._store.pin(item)
        self._refresh_list()

    def _action_unpin(self, item: ClipboardItem):
        self._store.unpin(item)
        self._refresh_list()

    def _action_delete(self, item: ClipboardItem):
        self._store.delete(item)
        self._refresh_list()

    def _copy_to_clipboard(self, item: ClipboardItem):
        clipboard = _get_clipboard()
        if item.type == "text":
            clipboard.set_text(item.content, -1)
        elif item.type == "file":
            clipboard.set_text(item.content, -1)
        elif item.type == "image":
            try:
                data = base64.b64decode(item.content)
                loader = GdkPixbuf.PixbufLoader.new_with_type("png")
                loader.write(data)
                loader.close()
                pixbuf = loader.get_pixbuf()
                clipboard.set_image(pixbuf)
            except Exception:
                pass
        clipboard.store()

    def _on_key_press(self, widget, event):
        if event.keyval == Gdk.KEY_Escape:
            self.hide()
            return True
        return False

    def _on_focus_out(self, widget, event):
        if self._just_shown:
            return False
        self.hide()
        return False


def _get_clipboard():
    return Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
