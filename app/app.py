import sys
import threading
import time
from typing import Optional

from core.events import EventBus
from config.manager import ConfigManager
from profiles.manager import ProfilesManager
from hotkeys.manager import HotkeyManager
from macro.playback import PlaybackEngine
from iodev.output_inject import OutputInjector
from ui.main_window import create_app_and_window
from macro.recording import load_json, Recording


def main() -> int:
    event_bus = EventBus()
    config = ConfigManager("config.yaml", event_bus)
    profiles = ProfilesManager(config, event_bus)
    injector = OutputInjector(event_bus)
    playback = PlaybackEngine(event_bus, injector, config, profiles)
    hotkeys = HotkeyManager(event_bus, config)

    # UI (PySide6) main thread
    qt_app, window = create_app_and_window(event_bus, config, profiles, playback)

    # Wire simple console commands
    def on_console(cmd: str) -> None:
        parts = cmd.split()
        if not parts:
            return
        if parts[0] == "set_speed" and len(parts) == 2:
            try:
                event_bus.emit("speed.set", float(parts[1]))
            except Exception:
                pass
        elif parts[0] == "load_record" and len(parts) >= 2:
            path = " ".join(parts[1:])
            try:
                rec = load_json(path)
                playback.set_recording(rec)
                event_bus.emit("record.loaded", rec.name)
            except Exception:
                pass
        elif parts[0] == "ghost" and len(parts) == 2:
            if parts[1].lower() in ("on", "off"):
                # Fire toggle only if needed
                desired = parts[1].lower() == "on"
                if injector.ghost_mode != desired:
                    event_bus.emit("ghost.toggle")

    event_bus.on("console.command", on_console)

    # Start hotkeys in background thread
    hk_thread = threading.Thread(target=hotkeys.run, daemon=True)
    hk_thread.start()

    # Start playback engine loop in background thread
    pb_thread = threading.Thread(target=playback.run_loop, daemon=True)
    pb_thread.start()

    # Load configuration and profiles
    config.load()
    profiles.load()

    # Preload active recording
    records_dir = profiles.get("records_dir", "./records")
    active_name = profiles.get("active_record", "ak_test")
    candidate = f"{records_dir}/{active_name}.json"
    try:
        rec = load_json(candidate)
        playback.set_recording(rec)
    except Exception:
        pass

    window.show()
    exit_code = qt_app.exec()
    event_bus.emit("app.exit")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())

