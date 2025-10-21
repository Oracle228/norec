from __future__ import annotations

import threading
from typing import Dict, Callable

try:
    from pynput import keyboard, mouse  # type: ignore
except Exception:  # Headless (no X)
    keyboard = None  # type: ignore
    mouse = None  # type: ignore

from core.events import EventBus
from config.manager import ConfigManager


class HotkeyManager:
    def __init__(self, event_bus: EventBus, config: ConfigManager) -> None:
        self.event_bus = event_bus
        self.config = config
        self._mouse_listener: mouse.Listener | None = None
        self._keyboard_listener: keyboard.Listener | None = None
        self._play_hold_pressed = False

    def _is_play_hold(self, btn_or_key) -> bool:
        bind = self.config.get("hotkeys.play_hold", "mouse.left")
        if mouse is not None and isinstance(btn_or_key, getattr(mouse, 'Button', tuple())):
            mapping = {
                getattr(mouse.Button, 'left', object()): "mouse.left",
                getattr(mouse.Button, 'right', object()): "mouse.right",
                getattr(mouse.Button, 'middle', object()): "mouse.middle",
                getattr(mouse.Button, 'x1', object()): "XButton1",
                getattr(mouse.Button, 'x2', object()): "XButton2",
            }
            return mapping.get(btn_or_key) == bind
        if keyboard is not None and isinstance(btn_or_key, getattr(keyboard, 'Key', tuple())):
            return getattr(btn_or_key, "name", str(btn_or_key)) == bind
        return False

    def _on_click(self, x, y, button, pressed):
        if self._is_play_hold(button):
            self._play_hold_pressed = pressed
            if pressed:
                self.event_bus.emit("play_hold.down")
            else:
                # CRITICAL: stop immediately on release
                self.event_bus.emit("play_hold.up")

    def _on_key(self, key):
        # Map configured keys
        def match(path: str) -> bool:
            conf = self.config.get(path)
            if not conf:
                return False
            try:
                return key.char == conf  # type: ignore[attr-defined]
            except Exception:
                return str(key).strip("Key.") == conf or getattr(key, "name", str(key)) == conf

        if match("hotkeys.record_toggle"):
            self.event_bus.emit("record.toggle")
        elif match("hotkeys.ghost_toggle"):
            self.event_bus.emit("ghost.toggle")
        elif match("hotkeys.overlay_cycle"):
            self.event_bus.emit("overlay.cycle")
        elif match("hotkeys.speed_up"):
            self.event_bus.emit("speed.adjust", +0.05)
        elif match("hotkeys.speed_down"):
            self.event_bus.emit("speed.adjust", -0.05)
        elif match("hotkeys.select_prev_record"):
            self.event_bus.emit("record.select.prev")
        elif match("hotkeys.select_next_record"):
            self.event_bus.emit("record.select.next")
        elif match("hotkeys.ui_toggle"):
            self.event_bus.emit("ui.toggle")
        elif match("hotkeys.profile_prev"):
            self.event_bus.emit("profile.prev")
        elif match("hotkeys.profile_next"):
            self.event_bus.emit("profile.next")
        elif match("hotkeys.panic_stop"):
            self.event_bus.emit("panic.stop")

    def run(self) -> None:
        if mouse is None or keyboard is None:
            # Headless: cannot start listeners; idle loop
            return
        self._mouse_listener = mouse.Listener(on_click=self._on_click)
        self._keyboard_listener = keyboard.Listener(on_press=self._on_key)
        self._mouse_listener.start()
        self._keyboard_listener.start()
        self._mouse_listener.join()
        self._keyboard_listener.join()

