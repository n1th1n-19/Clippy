import json
import base64
import time
from collections import deque
from dataclasses import dataclass, asdict
from typing import List, Optional

from config import MAX_HISTORY, PINNED_FILE


@dataclass
class ClipboardItem:
    type: str       # "text" | "image" | "file"
    content: str    # text string, base64 PNG, or file URI
    timestamp: float
    pinned: bool = False

    def preview(self) -> str:
        if self.type == "image":
            return "[Image]"
        if self.type == "file":
            uris = self.content.split("\n")
            names = [u.split("/")[-1] for u in uris if u]
            return ", ".join(names) if names else self.content
        text = self.content.replace("\n", " ").strip()
        return text[:80] + "…" if len(text) > 80 else text


class HistoryStore:
    def __init__(self):
        self._history: deque = deque(maxlen=MAX_HISTORY)
        self._pinned: List[ClipboardItem] = []
        self._load_pinned()

    def _load_pinned(self):
        if PINNED_FILE.exists():
            try:
                data = json.loads(PINNED_FILE.read_text())
                self._pinned = [ClipboardItem(**d) for d in data]
                for item in self._pinned:
                    item.pinned = True
            except Exception:
                self._pinned = []

    def _save_pinned(self):
        PINNED_FILE.write_text(json.dumps([asdict(i) for i in self._pinned], indent=2))

    def add(self, item: ClipboardItem):
        all_items = self.all_items()
        if all_items and all_items[0].content == item.content:
            return
        for pinned in self._pinned:
            if pinned.content == item.content:
                return
        self._history.appendleft(item)

    def pin(self, item: ClipboardItem):
        for p in self._pinned:
            if p.content == item.content:
                return
        item.pinned = True
        self._pinned.append(item)
        self._remove_from_history(item)
        self._save_pinned()

    def unpin(self, item: ClipboardItem):
        self._pinned = [p for p in self._pinned if p.content != item.content]
        item.pinned = False
        self._history.appendleft(item)
        self._save_pinned()

    def delete(self, item: ClipboardItem):
        if item.pinned:
            self._pinned = [p for p in self._pinned if p.content != item.content]
            self._save_pinned()
        else:
            self._remove_from_history(item)

    def _remove_from_history(self, item: ClipboardItem):
        self._history = deque(
            (i for i in self._history if i.content != item.content),
            maxlen=MAX_HISTORY,
        )

    def clear_history(self):
        self._history.clear()

    def all_items(self) -> List[ClipboardItem]:
        return list(self._pinned) + list(self._history)
