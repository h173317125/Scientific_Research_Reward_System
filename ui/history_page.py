"""历史记录页面：已完成任务的归档 / 历史专注记录（独立于今日任务表）。"""
from __future__ import annotations

from PySide6.QtWidgets import (
    QHeaderView,
    QLabel,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from models.focus_record import MODE_POMODORO
from models.task import LEVEL_NAMES
from service import focus_timer_service, task_service


def _fmt_duration(seconds: int) -> str:
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    if h > 0:
        return f"{h}小时{m}分{s}秒"
    if m > 0:
        return f"{m}分{s}秒"
    return f"{s}秒"


class _BaseTable(QTableWidget):
    """统一样式：只读、无行号。"""

    def __init__(self, columns, parent=None):
        super().__init__(0, len(columns), parent)
        self.setHorizontalHeaderLabels(columns)
        self.verticalHeader().setVisible(False)
        self.setEditTriggers(QTableWidget.NoEditTriggers)
        self.setSelectionMode(QTableWidget.NoSelection)


class ArchivedTasksTab(QWidget):
    """已完成并归档的小/中任务。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._table = _BaseTable(["完成时间", "等级", "内容", "创建时间"])
        header = self._table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Fixed)
        header.setSectionResizeMode(1, QHeaderView.Fixed)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.Fixed)
        self._table.setColumnWidth(0, 170)
        self._table.setColumnWidth(1, 110)
        self._table.setColumnWidth(3, 110)
        layout.addWidget(self._table)

    def refresh(self) -> None:
        tasks = task_service.get_history_daily_tasks()
        self._table.setRowCount(0)
        for t in tasks:
            row = self._table.rowCount()
            self._table.insertRow(row)
            self._table.setItem(row, 0, QTableWidgetItem(t.completed_date or ""))
            self._table.setItem(row, 1, QTableWidgetItem(LEVEL_NAMES.get(t.level, t.level)))
            self._table.setItem(row, 2, QTableWidgetItem(t.content))
            self._table.setItem(row, 3, QTableWidgetItem(t.created_date))
            self._table.setRowHeight(row, 36)


class CompletedLargeTasksTab(QWidget):
    """已完成并归档的阶段性大任务。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._table = _BaseTable(["内容", "创建时间", "完成时间"])
        header = self._table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.Fixed)
        header.setSectionResizeMode(2, QHeaderView.Fixed)
        self._table.setColumnWidth(1, 110)
        self._table.setColumnWidth(2, 170)
        layout.addWidget(self._table)

    def refresh(self) -> None:
        tasks = task_service.get_history_large_tasks()
        self._table.setRowCount(0)
        for t in tasks:
            row = self._table.rowCount()
            self._table.insertRow(row)
            self._table.setItem(row, 0, QTableWidgetItem(t.content))
            self._table.setItem(row, 1, QTableWidgetItem(t.created_date))
            self._table.setItem(row, 2, QTableWidgetItem(t.completed_date or ""))
            self._table.setRowHeight(row, 36)


class FocusHistoryTab(QWidget):
    """历史专注记录（今天之前的）。"""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._table = _BaseTable(["日期", "时段", "模式", "时长"])
        header = self._table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Fixed)
        header.setSectionResizeMode(1, QHeaderView.Fixed)
        header.setSectionResizeMode(2, QHeaderView.Fixed)
        header.setSectionResizeMode(3, QHeaderView.Stretch)
        self._table.setColumnWidth(0, 110)
        self._table.setColumnWidth(1, 170)
        self._table.setColumnWidth(2, 90)
        layout.addWidget(self._table)

    def refresh(self) -> None:
        records = focus_timer_service.get_past_records()
        self._table.setRowCount(0)
        for r in records:
            row = self._table.rowCount()
            self._table.insertRow(row)
            self._table.setItem(row, 0, QTableWidgetItem(r.date))
            self._table.setItem(row, 1, QTableWidgetItem(f"{r.start_time} - {r.end_time}"))
            mode_name = "番茄钟" if r.mode == MODE_POMODORO else "正计时"
            self._table.setItem(row, 2, QTableWidgetItem(mode_name))
            self._table.setItem(row, 3, QTableWidgetItem(_fmt_duration(r.duration_seconds)))
            self._table.setRowHeight(row, 36)


class HistoryPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)

        tip = QLabel("已完成任务会归档到独立的历史表，删除今日任务不影响此处；均带时间戳。")
        tip.setStyleSheet("color: #888888;")
        layout.addWidget(tip)

        self._tabs = QTabWidget()
        self._archived = ArchivedTasksTab()
        self._large = CompletedLargeTasksTab()
        self._focus = FocusHistoryTab()
        self._tabs.addTab(self._archived, "归档任务")
        self._tabs.addTab(self._large, "阶段性任务")
        self._tabs.addTab(self._focus, "专注记录")
        layout.addWidget(self._tabs)

    def refresh(self) -> None:
        self._archived.refresh()
        self._large.refresh()
        self._focus.refresh()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.refresh()
