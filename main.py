"""科研自律奖励系统 - 程序入口。"""
from __future__ import annotations

import sys
import traceback

from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication, QMessageBox

from dao.database import init_database
from service.task_service import ensure_daily_reset
from ui.main_window import MainWindow


def _install_excepthook() -> None:
    """未捕获异常时弹出友好提示，避免打包后静默退出。"""
    def handler(exc_type, exc_value, exc_tb):
        detail = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        QMessageBox.critical(
            None,
            "程序出现错误",
            f"发生未预期的错误：\n{exc_value}\n\n详细信息已写入日志，请反馈给开发者。",
        )
        try:
            with open("error.log", "a", encoding="utf-8") as f:
                f.write(detail + "\n")
        except OSError:
            pass

    sys.excepthook = handler


def main() -> int:
    init_database()
    ensure_daily_reset()

    app = QApplication(sys.argv)
    app.setApplicationName("科研自律奖励系统")
    app.setFont(QFont("Microsoft YaHei", 10))
    _install_excepthook()

    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
