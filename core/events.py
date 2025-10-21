from __future__ import annotations

import threading
from typing import Callable, Dict, List, DefaultDict
from collections import defaultdict


class EventBus:
    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._subscribers: DefaultDict[str, List[Callable]] = defaultdict(list)

    def on(self, event: str, callback: Callable) -> None:
        with self._lock:
            self._subscribers[event].append(callback)

    def off(self, event: str, callback: Callable) -> None:
        with self._lock:
            if callback in self._subscribers[event]:
                self._subscribers[event].remove(callback)

    def emit(self, event: str, *args, **kwargs) -> None:
        with self._lock:
            subscribers = list(self._subscribers.get(event, ()))
        for cb in subscribers:
            try:
                cb(*args, **kwargs)
            except Exception:
                # Avoid crashing on listener errors
                pass

