from __future__ import annotations

from typing import Dict, Any

from core.events import EventBus
from config.manager import ConfigManager


class ProfilesManager:
    def __init__(self, config: ConfigManager, event_bus: EventBus) -> None:
        self.config = config
        self.event_bus = event_bus
        self.active_profile_name: str = "default"
        self.profile: Dict[str, Any] = {}

    def load(self) -> None:
        profiles = self.config.get("profiles", {})
        self.active_profile_name = next(iter(profiles.keys()), "default")
        self.profile = profiles.get(self.active_profile_name, {})
        self.event_bus.emit("profile.changed", self.active_profile_name, self.profile)

    def switch(self, name: str) -> None:
        profiles = self.config.get("profiles", {})
        if name in profiles:
            self.active_profile_name = name
            self.profile = profiles[name]
            self.event_bus.emit("profile.changed", name, self.profile)

    def get(self, path: str, default=None):
        node = self.profile
        for part in path.split("."):
            if not isinstance(node, dict) or part not in node:
                return default
            node = node[part]
        return node

