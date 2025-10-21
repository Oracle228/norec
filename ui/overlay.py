from __future__ import annotations

from PySide6 import QtWidgets, QtGui, QtCore

from core.events import EventBus
from config.manager import ConfigManager


class OverlayDot(QtWidgets.QWidget):
    def __init__(self, event_bus: EventBus, config: ConfigManager) -> None:
        super().__init__(None, QtCore.Qt.FramelessWindowHint | QtCore.Qt.Tool)
        self.event_bus = event_bus
        self.config = config
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground)
        self.setWindowFlag(QtCore.Qt.WindowStaysOnTopHint, True)
        # Click-through
        self.setWindowFlag(QtCore.Qt.WindowTransparentForInput, True)
        self.resize(200, 200)

        self._timer = QtCore.QTimer(self)
        self._timer.timeout.connect(self.update)
        fps = config.get("app.overlay_fps", 120)
        self._timer.start(max(1, int(1000 / fps)))

        screen = QtWidgets.QApplication.primaryScreen()
        geo = screen.availableGeometry() if screen else QtCore.QRect(0, 0, 800, 600)
        self.move(int(geo.center().x() - self.width() / 2), int(geo.center().y() - self.height() / 2))

        self._offset = QtCore.QPointF(0.0, 0.0)
        self.event_bus.on("overlay.target", self._on_target)

        self.show()

    def _on_target(self, dx: float, dy: float) -> None:
        # Visualize guidance vector; scale for visibility
        scale = 2.0
        self._offset = QtCore.QPointF(dx * scale, dy * scale)

    def paintEvent(self, event):  # type: ignore[override]
        painter = QtGui.QPainter(self)
        painter.setRenderHints(QtGui.QPainter.Antialiasing, True)
        painter.fillRect(self.rect(), QtCore.Qt.transparent)
        # Simple centered dot
        radius = 4
        center = self.rect().center() + QtCore.QPoint(int(self._offset.x()), int(self._offset.y()))
        color = QtGui.QColor(90, 200, 255, 220)
        pen = QtGui.QPen(QtGui.QColor(0, 0, 0, 120))
        pen.setWidth(2)
        painter.setPen(pen)
        brush = QtGui.QBrush(color)
        painter.setBrush(brush)
        painter.drawEllipse(center, radius, radius)

