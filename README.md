# Clipboard Manager for Pop!_OS

A clipboard history manager for Pop!_OS / GNOME — similar to Windows' Win+V panel.

Tracks copied text, images, and files. Pin items to keep them across reboots. Triggered via keyboard shortcut or system tray icon.

---

## Features

- Clipboard history — last 20 copied items (text, images, files)
- Pin items — pinned entries persist across reboots
- Popup near cursor — appears where your mouse is
- System tray icon — left-click to open, right-click for menu
- Keyboard shortcut support — bind any key combo via GNOME Settings
- Auto-starts on login

---

## Requirements

- Pop!_OS / Ubuntu 20.04+ with GNOME
- Python 3.8+
- GTK3 + AppIndicator3 (installed via apt)

---

## Install

```bash
git clone https://github.com/yourusername/clip-board.git
cd clip-board
./install.sh
```

The install script:
1. Installs system dependencies via `apt`
2. Copies autostart entry to `~/.config/autostart/`
3. Starts the daemon immediately

---

## Keyboard Shortcut Setup

After install, bind a shortcut in GNOME:

1. Open **Settings → Keyboard → View and Customize Shortcuts → Custom Shortcuts**
2. Click **+** and enter:
   - **Name:** Clipboard History
   - **Command:** `python3 /path/to/clip-board/main.py --show`
3. Assign a key (recommended: `Super+V`)

---

## Usage

| Action | Result |
|---|---|
| Press shortcut / click tray | Open clipboard popup |
| Click item | Copy it back to clipboard |
| Right-click item | Pin / Unpin / Delete |
| `Escape` or click outside | Dismiss popup |
| Right-click tray → Clear History | Wipe unpinned history |
| Right-click tray → Quit | Stop the daemon |

---

## Project Structure

```
clip-board/
├── main.py                  # Entry point, socket listener, app wiring
├── clipboard_monitor.py     # Polls clipboard every 500ms for changes
├── history_store.py         # 20-item ring buffer + persistent pinned JSON
├── popup_window.py          # GTK3 dark popup window near cursor
├── tray_icon.py             # AppIndicator3 system tray icon
├── config.py                # Paths and constants
├── clipboard-manager.desktop  # XDG autostart entry
└── install.sh               # Dependency install + autostart setup
```

**Data stored at:**
- Pinned items: `~/.local/share/clipboard-manager/pinned.json`
- Autostart entry: `~/.config/autostart/clipboard-manager.desktop`

---

## Manual Start / Stop

```bash
# Start
python3 ~/path/to/clip-board/main.py &

# Stop
pkill -f "python3.*main.py"

# Restart
pkill -f "python3.*main.py"; python3 ~/path/to/clip-board/main.py &
```

---

## Dependencies

Installed automatically by `install.sh`:

```
python3-gi
python3-gi-cairo
gir1.2-gtk-3.0
gir1.2-appindicator3-0.1
socat
```
