from __future__ import annotations

import os
import yaml
from typing import Any, Dict

from core.events import EventBus


class ConfigManager:
    def __init__(self, path: str, event_bus: EventBus) -> None:
        self.path = path
        self.event_bus = event_bus
        self.data: Dict[str, Any] = {}

    def load(self) -> None:
        if not os.path.exists(self.path):
            self.data = {}
            return
        with open(self.path, "r", encoding="utf-8") as f:
            self.data = yaml.safe_load(f) or {}
        self.event_bus.emit("config.loaded", self.data)

    def save(self) -> None:
        with open(self.path, "w", encoding="utf-8") as f:
            yaml.safe_dump(self.data, f, allow_unicode=True, sort_keys=False)
        self.event_bus.emit("config.saved", self.data)

    def get(self, path: str, default=None):
        node = self.data
        for part in path.split("."):
            if not isinstance(node, dict) or part not in node:
                return default
            node = node[part]
        return node

    def set(self, path: str, value) -> None:
        parts = path.split(".")
        node = self.data
        for p in parts[:-1]:
            if p not in node or not isinstance(node[p], dict):
                node[p] = {}
            node = node[p]
        node[parts[-1]] = value
        self.save()

