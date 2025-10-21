from __future__ import annotations

from PySide6 import QtWidgets, QtGui, QtCore

from core.events import EventBus
from config.manager import ConfigManager
from profiles.manager import ProfilesManager
from macro.playback import PlaybackEngine
from ui.overlay import OverlayDot
from ui.console import ConsoleWidget


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, event_bus: EventBus, config: ConfigManager, profiles: ProfilesManager, playback: PlaybackEngine) -> None:
        super().__init__()
        self.event_bus = event_bus
        self.config = config
        self.profiles = profiles
        self.playback = playback

        self.setWindowTitle("Recoil Macro")
        self.setMinimumSize(900, 600)

        central = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(central)
        self.setCentralWidget(central)

        self.status = QtWidgets.QLabel("Ready")
        layout.addWidget(self.status)

        self.speed_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.speed_slider.setMinimum(10)
        self.speed_slider.setMaximum(400)
        self.speed_slider.setValue(100)
        self.speed_slider.valueChanged.connect(self._on_speed)
        layout.addWidget(self.speed_slider)

        # Overlay dot window
        self.overlay = OverlayDot(event_bus, config)

        # Console dock
        self.console = ConsoleWidget(event_bus)
        dock = QtWidgets.QDockWidget("Console")
        dock.setWidget(self.console)
        self.addDockWidget(QtCore.Qt.BottomDockWidgetArea, dock)

        self.event_bus.on("ghost.state", self._on_ghost)

    def _on_speed(self, value: int) -> None:
        # map 10..400 to 0.1..4.0
        speed = value / 100.0
        self.event_bus.emit("speed.set", speed)

    def _on_ghost(self, enabled: bool) -> None:
        self.status.setText(f"Ghost: {'ON' if enabled else 'OFF'}")


def create_app_and_window(event_bus: EventBus, config: ConfigManager, profiles: ProfilesManager, playback: PlaybackEngine):
    app = QtWidgets.QApplication([])
    # dark palette
    palette = QtGui.QPalette()
    palette.setColor(QtGui.QPalette.Window, QtGui.QColor(18, 18, 20))
    palette.setColor(QtGui.QPalette.WindowText, QtGui.QColor(230, 230, 235))
    palette.setColor(QtGui.QPalette.Base, QtGui.QColor(24, 24, 26))
    palette.setColor(QtGui.QPalette.AlternateBase, QtGui.QColor(30, 30, 34))
    palette.setColor(QtGui.QPalette.ToolTipBase, QtGui.QColor(255, 255, 255))
    palette.setColor(QtGui.QPalette.ToolTipText, QtGui.QColor(0, 0, 0))
    palette.setColor(QtGui.QPalette.Text, QtGui.QColor(230, 230, 235))
    palette.setColor(QtGui.QPalette.Button, QtGui.QColor(30, 30, 34))
    palette.setColor(QtGui.QPalette.ButtonText, QtGui.QColor(230, 230, 235))
    palette.setColor(QtGui.QPalette.Highlight, QtGui.QColor(90, 120, 250))
    palette.setColor(QtGui.QPalette.HighlightedText, QtGui.QColor(255, 255, 255))
    app.setPalette(palette)

    window = MainWindow(event_bus, config, profiles, playback)
    return app, window

