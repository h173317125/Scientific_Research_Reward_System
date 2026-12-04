"""奖励背包页面：查看、使用与删除奖励。"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
    QHeaderView,
)

from models.task import LEVEL_TICKET_NAMES
from service import reward_service

_LEVELS = ["small", "medium", "large"]


class InventoryTab(QWidget):
    def __init__(self, level: str, used_filter: str, parent=None):
        super().__init__(parent)
        self._level = level
        self._used_filter = used_filter

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._table = QTableWidget(0, 5)
        self._table.setHorizontalHeaderLabels(["奖励名称", "获取时间", "数量", "状态", "操作"])
        self._table.verticalHeader().setVisible(False)
        self._table.setEditTriggers(QTableWidget.NoEditTriggers)
        self._table.setSelectionMode(QTableWidget.NoSelection)
        header = self._table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        layout.addWidget(self._table)

    def refresh(self) -> None:
        used = {"全部": None, "未使用": False, "已使用": True}.get(self._used_filter, None)
        items = reward_service.get_inventory(level=self._level, used=used)
        self._table.setRowCount(0)
        for item in items:
            row = self._table.rowCount()
            self._table.insertRow(row)

            self._table.setItem(row, 0, QTableWidgetItem(item.reward_name))
            self._table.setItem(row, 1, QTableWidgetItem(item.obtained_time))

            qty = str(item.stack_count) if item.is_stackable else "1"
            self._table.setItem(row, 2, QTableWidgetItem(qty))

            status = "已使用" if item.is_used else "未使用"
            status_item = QTableWidgetItem(status)
            if item.is_used:
                status_item.setForeground(Qt.gray)
            self._table.setItem(row, 3, status_item)

            btn = QPushButton()
            btn.setFixedWidth(72)
            if item.is_used:
                btn.setText("删除")
                btn.clicked.connect(lambda _=False, i=item: self._delete_item(i))
            else:
                btn.setText("使用")
                btn.clicked.connect(lambda _=False, i=item: self._use(i))
            self._table.setCellWidget(row, 4, btn)

            self._table.setRowHeight(row, 40)

    def _use(self, item) -> None:
        if item.is_stackable:
            qty, ok = QInputDialog.getInt(
                self,
                "使用奖励",
                f"「{item.reward_name}」\n剩余 {item.stack_count} 个，使用数量：",
                1, 1, item.stack_count,
            )
            if not ok:
                return
            if reward_service.use_reward(item.id, qty):
                self.refresh()
        else:
            ret = QMessageBox.question(
                self, "使用奖励", f"确定使用「{item.reward_name}」吗？",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
            )
            if ret == QMessageBox.Yes:
                reward_service.use_reward(item.id)
                self.refresh()

    def _delete_item(self, item) -> None:
        ret = QMessageBox.question(
            self, "删除记录", f"删除已使用的「{item.reward_name}」记录吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        )
        if ret == QMessageBox.Yes:
            reward_service.delete_reward(item.id)
            self.refresh()


class InventoryPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(10)

        top = QHBoxLayout()
        top.addWidget(QLabel("状态筛选："))
        self._filter = QComboBox()
        self._filter.addItems(["全部", "未使用", "已使用"])
        self._filter.currentTextChanged.connect(self.refresh)
        top.addWidget(self._filter)
        top.addStretch(1)
        self._clear_used_btn = QPushButton("清空已使用")
        self._clear_used_btn.clicked.connect(self._clear_used)
        top.addWidget(self._clear_used_btn)
        layout.addLayout(top)

        self._tabs = QTabWidget()
        self._tab_widgets: dict[str, InventoryTab] = {}
        for level in _LEVELS:
            tab = InventoryTab(level, self._filter.currentText())
            self._tab_widgets[level] = tab
            self._tabs.addTab(tab, LEVEL_TICKET_NAMES[level])
        layout.addWidget(self._tabs)

    def refresh(self, *_args) -> None:
        for level, tab in self._tab_widgets.items():
            tab._used_filter = self._filter.currentText()
            tab.refresh()

    def _clear_used(self) -> None:
        ret = QMessageBox.question(
            self, "清空已使用", "确定删除所有已使用的奖励记录吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        )
        if ret == QMessageBox.Yes:
            reward_service.clear_used_rewards()
            self.refresh()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.refresh()
