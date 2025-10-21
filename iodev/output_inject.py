from __future__ import annotations

import platform
from typing import Tuple

# Lazy import to avoid headless import errors
try:
    from importlib import import_module
    _mouse_mod = import_module("pynput.mouse")
    Controller = _mouse_mod.Controller  # type: ignore[attr-defined]
except Exception:  # pragma: no cover - headless fallback
    Controller = None  # type: ignore[assignment]

from core.events import EventBus


class OutputInjector:
    def __init__(self, event_bus: EventBus) -> None:
        self.event_bus = event_bus
        self.mouse = None
        self.enabled = True
        self.ghost_mode = False

        if Controller is not None:
            try:
                self.mouse = Controller()
            except Exception:
                self.ghost_mode = True
                self.enabled = False
        else:
            self.ghost_mode = True
            self.enabled = False

        # Detect platform limitations (Wayland, etc.)
        if platform.system() == "Linux":
            # Best-effort detection; if injection fails, we switch to ghost on error
            pass

        self.event_bus.on("ghost.toggle", self._toggle_ghost)
        self.event_bus.on("panic.stop", self._panic)

    def _toggle_ghost(self) -> None:
        self.ghost_mode = not self.ghost_mode
        self.event_bus.emit("ghost.state", self.ghost_mode)

    def _panic(self) -> None:
        # Disable injection immediately
        self.enabled = False

    def try_move(self, dx: float, dy: float) -> bool:
        if not self.enabled or self.ghost_mode or self.mouse is None:
            return False
        try:
            self.mouse.move(int(dx), int(dy))
            return True
        except Exception:
            # Fallback to ghost mode if injection blocked
            self.ghost_mode = True
            self.event_bus.emit("ghost.state", self.ghost_mode)
            return False

