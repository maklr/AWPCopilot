# awpcopilot/gui/history_store.py
from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Deque, Dict, Optional

# represents one chat history entry, either user or ai, optionally a checkbox
@dataclass
class HistoryEntry:
    text: str
    is_user: bool
    is_checkbox: bool = False
    checked: Optional[bool] = None
    uid: Optional[str] = None

# manages conversation history per step context
class HistoryStore:
    def __init__(self, maxlen: int = 20):
        self._maxlen = maxlen
        # mapping context -> deque of history entries
        self._hist: Dict[Optional[str], Deque[HistoryEntry]] = \
            defaultdict(lambda: deque(maxlen=self._maxlen))
        # ensure default context exists
        self._hist[None]

    # append a new history entry
    def append(
        self,
        context: Optional[str],
        text: str,
        is_user: bool,
        *,
        is_checkbox: bool = False,
        checked: Optional[bool] = None,
        uid: Optional[str] = None
    ) -> None:
        entry = HistoryEntry(
            text=text,
            is_user=is_user,
            is_checkbox=is_checkbox,
            checked=checked if is_checkbox else None,
            uid=uid if is_checkbox else None,
        )
        self._hist[context].append(entry)

    # load history deque for given context
    def load(self, context: Optional[str]) -> Deque[HistoryEntry]:
        return self._hist[context]

    # update checkbox entry state by uid
    def update_checkbox(self, context: Optional[str], uid: str, checked: bool) -> None:
        for entry in reversed(self._hist[context]):
            if entry.is_checkbox and entry.uid == uid:
                entry.checked = checked
                return

    # list all available contexts
    def contexts(self) -> list[Optional[str]]:
        return list(self._hist.keys())