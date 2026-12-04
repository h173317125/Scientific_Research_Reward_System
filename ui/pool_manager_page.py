"""奖励池管理页面：增删改奖励项，实时保存到 pools.json。"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from models.task import LEVEL_TICKET_NAMES
from service import config_service

_LEVELS = ["small", "medium", "large"]


class PoolTab(QWidget):
    def __init__(self, level: str, parent=None):
        super().__init__(parent)
        self._level = level
        self._editing_id: str | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        self._table = QTableWidget(0, 3)
        self._table.setHorizontalHeaderLabels(["奖励名称", "可叠加", "操作"])
        self._table.verticalHeader().setVisible(False)
        self._table.setEditTriggers(QTableWidget.NoEditTriggers)
        self._table.setSelectionMode(QTableWidget.NoSelection)
        header = self._table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        layout.addWidget(self._table, 1)

        form = QHBoxLayout()
        self._name_input = QLineEdit()
        self._name_input.setPlaceholderText("奖励名称")
        self._stackable_check = QCheckBox("可叠加")
        self._submit_btn = QPushButton("添加奖励")
        self._submit_btn.clicked.connect(self._submit)
        self._cancel_btn = QPushButton("取消编辑")
        self._cancel_btn.setVisible(False)
        self._cancel_btn.clicked.connect(self._cancel_edit)
        form.addWidget(self._name_input, 1)
        form.addWidget(self._stackable_check)
        form.addWidget(self._submit_btn)
        form.addWidget(self._cancel_btn)
        layout.addLayout(form)

    def refresh(self) -> None:
        items = config_service.load_pools()[self._level]
        self._table.setRowCount(0)
        for item in items:
            row = self._table.rowCount()
            self._table.insertRow(row)
            self._table.setItem(row, 0, QTableWidgetItem(item.name))
            stack_item = QTableWidgetItem("是" if item.stackable else "否")
            stack_item.setTextAlignment(Qt.AlignCenter)
            self._table.setItem(row, 1, stack_item)

            ops = QWidget()
            ops_layout = QHBoxLayout(ops)
            ops_layout.setContentsMargins(4, 2, 4, 2)
            edit_btn = QPushButton("编辑")
            edit_btn.setFixedWidth(52)
            edit_btn.clicked.connect(lambda _=False, i=item: self._start_edit(i))
            del_btn = QPushButton("删除")
            del_btn.setFixedWidth(52)
            del_btn.clicked.connect(lambda _=False, i=item: self._delete(i))
            ops_layout.addWidget(edit_btn)
            ops_layout.addWidget(del_btn)
            self._table.setCellWidget(row, 2, ops)
            self._table.setRowHeight(row, 40)

    def _start_edit(self, item) -> None:
        self._editing_id = item.id
        self._name_input.setText(item.name)
        self._stackable_check.setChecked(item.stackable)
        self._submit_btn.setText("保存修改")
        self._cancel_btn.setVisible(True)

    def _cancel_edit(self) -> None:
        self._editing_id = None
        self._name_input.clear()
        self._stackable_check.setChecked(False)
        self._submit_btn.setText("添加奖励")
        self._cancel_btn.setVisible(False)

    def _submit(self) -> None:
        name = self._name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "提示", "奖励名称不能为空。")
            return
        stackable = self._stackable_check.isChecked()
        if self._editing_id is not None:
            config_service.update_pool_item(self._level, self._editing_id, name, stackable)
        else:
            config_service.add_pool_item(self._level, name, stackable)
        self._cancel_edit()
        self.refresh()

    def _delete(self, item) -> None:
        ret = QMessageBox.question(
            self, "删除奖励", f"确定删除「{item.name}」吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        )
        if ret == QMessageBox.Yes:
            if config_service.delete_pool_item(self._level, item.id):
                if self._editing_id == item.id:
                    self._cancel_edit()
                self.refresh()


class PoolManagerPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)

        tip = QLabel("修改会实时保存，已抽取到背包的奖励不受影响。")
        tip.setStyleSheet("color: #888888;")
        layout.addWidget(tip)

        self._tabs = QTabWidget()
        self._tab_widgets: dict[str, PoolTab] = {}
        for level in _LEVELS:
            tab = PoolTab(level)
            self._tab_widgets[level] = tab
            self._tabs.addTab(tab, LEVEL_TICKET_NAMES[level])
        layout.addWidget(self._tabs)

    def refresh(self) -> None:
        for tab in self._tab_widgets.values():
            tab.refresh()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.refresh()
