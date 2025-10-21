from __future__ import annotations

import time
import threading
from typing import Optional, List

from core.events import EventBus
from config.manager import ConfigManager
from profiles.manager import ProfilesManager
from iodev.output_inject import OutputInjector
from macro.recording import Recording, Frame


class PlaybackEngine:
    def __init__(self, event_bus: EventBus, injector: OutputInjector, config: ConfigManager, profiles: ProfilesManager) -> None:
        self.event_bus = event_bus
        self.injector = injector
        self.config = config
        self.profiles = profiles
        self._running = False
        self._stop_flag = threading.Event()
        self._lock = threading.RLock()
        self._active_recording: Optional[Recording] = None
        self._speed = 1.0
        self._scale = 1.0

        self.event_bus.on("play_hold.down", self._start)
        self.event_bus.on("play_hold.up", self._stop)
        self.event_bus.on("panic.stop", self._stop)
        self.event_bus.on("speed.adjust", self._adjust_speed)
        self.event_bus.on("speed.set", self._set_speed)

    def _adjust_speed(self, delta: float) -> None:
        with self._lock:
            self._speed = max(0.1, min(4.0, self._speed + delta))

    def set_recording(self, recording: Recording) -> None:
        with self._lock:
            self._active_recording = recording

    def _start(self) -> None:
        with self._lock:
            self._stop_flag.clear()
            self._running = True
            # reset playback state for fresh start
            if hasattr(self, "_state"):
                delattr(self, "_state")

    def _stop(self) -> None:
        # immediate stop, no inertia
        self._stop_flag.set()
        with self._lock:
            self._running = False

    def run_loop(self) -> None:
        polling_hz = self.config.get("app.polling_hz", 500)
        dt_target = 1.0 / max(1, polling_hz)
        while True:
            start = time.perf_counter()
            self._tick()
            elapsed = time.perf_counter() - start
            to_sleep = max(0.0, dt_target - elapsed)
            time.sleep(to_sleep)

    def _tick(self) -> None:
        if self._stop_flag.is_set():
            return
        with self._lock:
            if not self._running or not self._active_recording:
                return
            rec = self._active_recording
            speed = self._speed
            scale = self._scale

        # Simple sequential frame stepping honoring speed
        now = time.perf_counter()
        if not hasattr(self, "_state"):
            self._state = {
                "idx": 0,
                "t_next": now,
            }
        idx = self._state["idx"]
        if idx >= len(rec.frames):
            self._stop()
            return
        frame: Frame = rec.frames[idx]
        if now >= self._state["t_next"]:
            dx = frame.dx * scale
            dy = frame.dy * scale
            moved = self.injector.try_move(dx, dy)
            # Next frame time adjusted by speed
            next_dt = max(0.0, frame.dt_ms / 1000.0) / max(0.001, speed)
            self._state["t_next"] = now + next_dt
            self._state["idx"] = idx + 1
            # Emit overlay target (opposite vector for ghost guidance)
            self.event_bus.emit("overlay.target", -dx, -dy)

    def _set_speed(self, value: float) -> None:
        with self._lock:
            self._speed = max(0.1, min(4.0, float(value)))

