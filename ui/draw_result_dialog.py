"""抽奖结果弹窗。"""
from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QDialog,
    QLabel,
    QPushButton,
    QVBoxLayout,
)


class DrawResultDialog(QDialog):
    """展示抽奖结果：先播放 1.5 秒「抽奖中...」动画，再显示奖励名称。"""

    def __init__(self, reward_name: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle("抽奖结果")
        self.setFixedSize(380, 240)
        self.setModal(True)
        self._reward_name = reward_name

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(18)

        self._label = QLabel("抽奖中")
        self._label.setAlignment(Qt.AlignCenter)
        self._label.setStyleSheet("font-size: 22px; color: #2f4f4f;")
        layout.addWidget(self._label)

        self._sub = QLabel("正在抽取奖励...")
        self._sub.setAlignment(Qt.AlignCenter)
        self._sub.setStyleSheet("font-size: 13px; color: #888888;")
        layout.addWidget(self._sub)

        self._btn = QPushButton("收入背包")
        self._btn.setEnabled(False)
        self._btn.setMinimumHeight(40)
        self._btn.clicked.connect(self.accept)
        layout.addWidget(self._btn)

        self._dots = 0
        self._anim_timer = QTimer(self)
        self._anim_timer.timeout.connect(self._tick)
        self._anim_timer.start(300)

        QTimer.singleShot(1500, self._reveal)

    def _tick(self) -> None:
        self._dots = (self._dots + 1) % 4
        self._label.setText("抽奖中" + "." * self._dots)

    def _reveal(self) -> None:
        self._anim_timer.stop()
        self._label.setText(self._reward_name)
        self._label.setWordWrap(True)
        self._label.setStyleSheet(
            "font-size: 26px; font-weight: bold; color: #2c6e6e;"
        )
        self._sub.setText("奖励已存入背包")
        self._btn.setEnabled(True)
