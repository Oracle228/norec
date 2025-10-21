from __future__ import annotations

from PySide6 import QtWidgets, QtGui, QtCore

from core.events import EventBus


class ConsoleWidget(QtWidgets.QWidget):
    def __init__(self, event_bus: EventBus) -> None:
        super().__init__()
        self.event_bus = event_bus
        layout = QtWidgets.QVBoxLayout(self)
        self.output = QtWidgets.QPlainTextEdit()
        self.output.setReadOnly(True)
        self.input = QtWidgets.QLineEdit()
        layout.addWidget(self.output)
        layout.addWidget(self.input)
        self.input.returnPressed.connect(self._on_enter)

    def log(self, text: str) -> None:
        self.output.appendPlainText(text)

    def _on_enter(self) -> None:
        cmd = self.input.text().strip()
        if not cmd:
            return
        self.output.appendPlainText(f"> {cmd}")
        self.event_bus.emit("console.command", cmd)
        self.input.clear()

