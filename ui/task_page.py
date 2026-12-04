"""今日任务页面：三级任务展示、勾选发券、增删。"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from models.task import LEVEL_NAMES, LEVEL_TICKET_NAMES
from service import task_service

_SECTION_STYLE = """
QGroupBox {
    border: 1px solid #d8e2e2;
    border-radius: 8px;
    margin-top: 10px;
    background-color: #ffffff;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: #2f4f4f;
    font-weight: bold;
}
"""


class TaskSection(QWidget):
    """一个等级的任务区：标题 + 任务列表 + 输入框/添加按钮。"""

    def __init__(self, level: str, notify, parent=None):
        super().__init__(parent)
        self._level = level
        self._notify = notify

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self._title = QLabel(LEVEL_NAMES[level])
        self._title.setStyleSheet("font-size: 15px; font-weight: bold; color: #2f4f4f;")
        layout.addWidget(self._title)

        self._list = QListWidget()
        self._list.setStyleSheet(
            "QListWidget { border: 1px solid #d8e2e2; border-radius: 6px; }"
            "QListWidget::item { border-bottom: 1px solid #eef3f3; }"
        )
        layout.addWidget(self._list, 1)

        add_row = QHBoxLayout()
        self._input = QLineEdit()
        self._input.setPlaceholderText(f"输入{LEVEL_NAMES[level]}内容...")
        self._input.returnPressed.connect(self._add_current)
        self._add_btn = QPushButton(f"添加{LEVEL_NAMES[level]}")
        self._add_btn.clicked.connect(self._add_current)
        add_row.addWidget(self._input, 1)
        add_row.addWidget(self._add_btn)
        layout.addLayout(add_row)

    def refresh(self) -> None:
        self._list.clear()
        if self._level == "large":
            tasks = task_service.get_large_tasks()
        else:
            tasks = task_service.get_daily_tasks(self._level)
        for task in tasks:
            self._append_row(task)

    def _append_row(self, task) -> None:
        item = QListWidgetItem(self._list)
        item.setData(Qt.UserRole, task.id)

        row = QWidget()
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(8, 4, 8, 4)
        row_layout.setSpacing(8)

        checkbox = QCheckBox(task.content)
        checkbox.setChecked(task.is_completed)
        if task.is_completed:
            font = checkbox.font()
            font.setStrikeOut(True)
            checkbox.setFont(font)
        checkbox.toggled.connect(
            lambda checked, t=task, cb=checkbox: self._on_toggle(t, checked, cb)
        )
        row_layout.addWidget(checkbox, 1)

        delete_btn = QPushButton("删除")
        delete_btn.setFixedWidth(52)
        delete_btn.clicked.connect(lambda _=False, tid=task.id: self._delete(tid))
        row_layout.addWidget(delete_btn)

        self._list.setItemWidget(item, row)
        item.setSizeHint(row.sizeHint())

    def _add_current(self) -> None:
        text = self._input.text().strip()
        if not text:
            return
        task_service.add_task(self._level, text)
        self._input.clear()
        self.refresh()

    def _delete(self, task_id: int) -> None:
        task_service.delete_task(task_id)
        self.refresh()

    def _on_toggle(self, task, checked: bool, checkbox: QCheckBox) -> None:
        if checked:
            ok, level = task_service.complete_task(task.id)
            if ok:
                font = checkbox.font()
                font.setStrikeOut(True)
                checkbox.setFont(font)
                self._notify(f"恭喜获得 1 张「{LEVEL_TICKET_NAMES[level]}」")
        else:
            task_service.reopen_task(task.id)
            font = checkbox.font()
            font.setStrikeOut(False)
            checkbox.setFont(font)


class TaskPage(QWidget):
    def __init__(self, notify, parent=None):
        super().__init__(parent)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(16, 12, 16, 12)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(14)

        self._small = TaskSection("small", notify)
        self._medium = TaskSection("medium", notify)
        self._large = TaskSection("large", notify)
        container_layout.addWidget(self._small)
        container_layout.addWidget(self._medium)
        container_layout.addWidget(self._large)
        container_layout.addStretch(1)

        scroll.setWidget(container)
        outer.addWidget(scroll)

    def refresh(self) -> None:
        self._small.refresh()
        self._medium.refresh()
        self._large.refresh()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.refresh()
