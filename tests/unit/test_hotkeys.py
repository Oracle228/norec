from core.events import EventBus
from config.manager import ConfigManager
from hotkeys.manager import HotkeyManager


def test_hotkeys_bindings_minimal(tmp_path):
    bus = EventBus()
    cfg = ConfigManager(str(tmp_path / "config.yaml"), bus)
    cfg.data = {
        "hotkeys": {
            "play_hold": "mouse.left",
            "record_toggle": "F9",
            "ghost_toggle": "F10",
        }
    }
    hk = HotkeyManager(bus, cfg)
    # Can't simulate real OS listeners here; ensure constructor works
    assert hk is not None
