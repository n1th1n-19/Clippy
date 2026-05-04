#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "=== Clipboard Manager Installer ==="
echo

# Check dependencies
echo "[1/3] Checking dependencies..."
MISSING=()
for pkg in python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-appindicator3-0.1 socat; do
    if ! dpkg -s "$pkg" &>/dev/null; then
        MISSING+=("$pkg")
    fi
done

if [ ${#MISSING[@]} -gt 0 ]; then
    echo "Installing missing packages: ${MISSING[*]}"
    sudo apt-get install -y "${MISSING[@]}"
else
    echo "All dependencies present."
fi

# Install autostart
echo "[2/3] Installing autostart entry..."
mkdir -p "$HOME/.config/autostart"
DESKTOP_DST="$HOME/.config/autostart/clipboard-manager.desktop"
sed "s|/home/walterblack/Documents/Github/clip-board|$SCRIPT_DIR|g" \
    "$SCRIPT_DIR/clipboard-manager.desktop" > "$DESKTOP_DST"
echo "Autostart entry written to $DESKTOP_DST"

# Start now
echo "[3/3] Starting clipboard-manager..."
python3 "$SCRIPT_DIR/main.py" &
sleep 1
echo "Started (PID $!)."

echo
echo "=== Setup complete ==="
echo
echo "To bind a keyboard shortcut (recommended: Super+V):"
echo "  1. Open Settings → Keyboard → View and Customize Shortcuts → Custom Shortcuts"
echo "  2. Click '+' and add:"
echo "     Name:    Clipboard History"
echo "     Command: python3 $SCRIPT_DIR/main.py --show"
echo "  3. Assign shortcut key (e.g. Super+V)"
echo
echo "Or use socat directly:"
echo "  Command: bash -c 'echo SHOW | socat - UNIX-CONNECT:/tmp/clipboard-manager.sock'"
