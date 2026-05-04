import os
from pathlib import Path

MAX_HISTORY = 20
POLL_INTERVAL_MS = 500

DATA_DIR = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / "clipboard-manager"
PINNED_FILE = DATA_DIR / "pinned.json"
SOCKET_FILE = Path("/tmp/clipboard-manager.sock")

DATA_DIR.mkdir(parents=True, exist_ok=True)
