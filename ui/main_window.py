"""主窗口：底部 Tab 栏切换六个页面。"""
from __future__ import annotations

from PySide6.QtWidgets import QMainWindow, QTabWidget

from ui.focus_timer_page import FocusTimerPage
from ui.history_page import HistoryPage
from ui.inventory_page import InventoryPage
from ui.lottery_page import LotteryPage
from ui.pool_manager_page import PoolManagerPage
from ui.task_page import TaskPage
from ui.toast import Toast

STYLE = """
QMainWindow, QWidget { background-color: #f4f8f7; color: #2b3a3a; }
QTabWidget::pane { border: none; }
QTabBar::tab {
    background: #e2ecea;
    color: #4a5a5a;
    padding: 10px 22px;
    margin: 2px;
    border-radius: 6px;
}
QTabBar::tab:selected { background: #2c6e6e; color: #ffffff; }
QPushButton {
    background-color: #3a8a86;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
}
QPushButton:hover { background-color: #2c6e6e; }
QPushButton:disabled { background-color: #b8c8c6; color: #eff4f3; }
QPushButton:checked { background-color: #2c6e6e; }
QLineEdit {
    background: #ffffff;
    border: 1px solid #cfdbd9;
    border-radius: 6px;
    padding: 7px 10px;
}
QListWidget, QTableWidget {
    background: #ffffff;
    border: 1px solid #d8e2e2;
    border-radius: 6px;
}
QComboBox {
    background: #ffffff;
    border: 1px solid #cfdbd9;
    border-radius: 6px;
    padding: 6px 10px;
}
QSpinBox {
    background: #ffffff;
    border: 1px solid #cfdbd9;
    border-radius: 6px;
    padding: 4px 8px;
}
QHeaderView::section {
    background: #e6efed;
    color: #2f4f4f;
    padding: 6px;
    border: none;
    border-bottom: 1px solid #d5e0e0;
}
"""


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("科研自律奖励系统")
        self.resize(900, 650)
        self.setMinimumSize(760, 560)
        self.setStyleSheet(STYLE)

        self.tabs = QTabWidget()
        self.tabs.setTabPosition(QTabWidget.South)
        self.tabs.setDocumentMode(True)

        self.toast = Toast(self.tabs)

        self.task_page = TaskPage(self.toast.show_message)
        self.lottery_page = LotteryPage()
        self.inventory_page = InventoryPage()
        self.focus_page = FocusTimerPage(self.toast.show_message)
        self.history_page = HistoryPage()
        self.pool_page = PoolManagerPage()

        self.tabs.addTab(self.task_page, "📋 今日任务")
        self.tabs.addTab(self.lottery_page, "🎫 抽奖中心")
        self.tabs.addTab(self.inventory_page, "🎁 奖励背包")
        self.tabs.addTab(self.focus_page, "⏱️ 专注计时")
        self.tabs.addTab(self.history_page, "🗂️ 历史记录")
        self.tabs.addTab(self.pool_page, "⚙️ 奖励池管理")

        self.setCentralWidget(self.tabs)
