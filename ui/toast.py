"""右下角轻提示（Toast）。"""
from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QLabel


class Toast(QLabel):
    """作为主窗口子控件、位于右下角的轻量提示标签。"""

    def __init__(self, parent):
        super().__init__(parent)
        self.setAlignment(Qt.AlignCenter)
        self.setWordWrap(True)
        self.setMaximumWidth(320)
        self.setStyleSheet(
            "background-color: rgba(47, 79, 79, 235);"
            "color: #ffffff;"
            "padding: 10px 18px;"
            "border-radius: 8px;"
            "font-size: 14px;"
        )
        self.hide()
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.hide)

    def show_message(self, text: str, duration: int = 2200) -> None:
        self.setText(text)
        self.adjustSize()
        parent = self.parentWidget()
        if parent is not None:
            margin = 24
            x = parent.width() - self.width() - margin
            y = parent.height() - self.height() - margin - 40
            self.move(max(0, x), max(0, y))
        self.raise_()
        self.show()
        self._timer.start(duration)
