"""抽奖中心页面：三等级券数量展示与手动抽奖。"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from models.task import LEVEL_TICKET_NAMES
from service import draw_service, ticket_service
from ui.draw_result_dialog import DrawResultDialog

_CARD_LEVELS = ["small", "medium", "large"]
_CARD_COLORS = {
    "small": "#e8f4f0",
    "medium": "#eaf2f8",
    "large": "#f3ede6",
}


class LotteryCard(QGroupBox):
    def __init__(self, level: str, parent=None):
        super().__init__(parent)
        self._level = level
        self.setTitle(LEVEL_TICKET_NAMES[level])
        self.setStyleSheet(
            f"QGroupBox {{ background-color: {_CARD_COLORS[level]};"
            " border: 1px solid #d5e0e0; border-radius: 10px;"
            " font-weight: bold; color: #2f4f4f; }"
            "QGroupBox::title { subcontrol-origin: margin; left: 14px; padding: 0 6px; }"
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 24, 20, 20)
        layout.setSpacing(14)

        self._count_label = QLabel("剩余 0 张")
        self._count_label.setAlignment(Qt.AlignCenter)
        self._count_label.setStyleSheet("font-size: 16px; color: #444444;")
        layout.addWidget(self._count_label)

        self._draw_btn = QPushButton(f"抽取{LEVEL_TICKET_NAMES[level]}")
        self._draw_btn.setMinimumHeight(40)
        self._draw_btn.clicked.connect(self._draw)
        layout.addWidget(self._draw_btn)

    def refresh(self) -> None:
        count = ticket_service.get_ticket_count(self._level)
        self._count_label.setText(f"剩余 {count} 张")
        self._draw_btn.setEnabled(count > 0)

    def _draw(self) -> None:
        if not ticket_service.consume_ticket(self._level):
            self.refresh()
            return
        item = draw_service.draw_reward(self._level)
        if item is None:
            # 奖池为空时退回券，避免用户损失
            ticket_service.add_ticket(self._level, 1)
            QMessageBox.warning(self, "提示", "当前奖池为空，请先到「奖励池管理」添加奖励。")
            self.refresh()
            return
        draw_service.grant_reward(item)
        self.refresh()
        dlg = DrawResultDialog(item.name, self)
        dlg.exec()


class LotteryPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        self._cards = {}
        for level in _CARD_LEVELS:
            card = LotteryCard(level)
            self._cards[level] = card
            layout.addWidget(card, 1)

    def refresh(self) -> None:
        for card in self._cards.values():
            card.refresh()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.refresh()
