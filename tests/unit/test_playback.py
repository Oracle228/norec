import time
from core.events import EventBus
from macro.playback import PlaybackEngine
from macro.recording import Recording, Frame
from config.manager import ConfigManager
from profiles.manager import ProfilesManager


class DummyInjector:
    def __init__(self):
        self.moves = []
        self.enabled = True
        self.ghost_mode = False

    def try_move(self, dx, dy):
        self.moves.append((dx, dy))
        return True


def build_playback(tmp_path):
    event_bus = EventBus()
    cfg = ConfigManager(str(tmp_path / "config.yaml"), event_bus)
    cfg.data = {"app": {"polling_hz": 1000}}
    profiles = ProfilesManager(cfg, event_bus)
    profiles.profile = {}
    injector = DummyInjector()
    playback = PlaybackEngine(event_bus, injector, cfg, profiles)
    return event_bus, playback, injector


def test_stop_on_release(tmp_path):
    event_bus, playback, injector = build_playback(tmp_path)
    rec = Recording("t", [Frame(10, 1, 1) for _ in range(100)])
    playback.set_recording(rec)

    # Start loop in thread
    import threading
    t = threading.Thread(target=playback.run_loop, daemon=True)
    t.start()

    event_bus.emit("play_hold.down")
    time.sleep(0.01)
    event_bus.emit("play_hold.up")
    moves_after = len(injector.moves)
    time.sleep(0.02)
    # Ensure no more moves after release
    assert len(injector.moves) == moves_after
