"""真实窗口启动冒烟：显示主窗口 1.5 秒后自动退出。"""
from __future__ import annotations

import os
import sys
import tempfile

# 将项目根目录加入 sys.path，使脚本可从任意目录直接运行
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("RESEARCH_REWARD_DATA_DIR", tempfile.mkdtemp(prefix="rr_launch_"))

from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication

from dao.database import init_database
from ui.main_window import MainWindow


def main() -> int:
    init_database()
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    QTimer.singleShot(1500, app.quit)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
