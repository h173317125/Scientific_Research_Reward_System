"""阶段三~五：UI 冒烟测试（离屏渲染）。"""
from __future__ import annotations

import os
import tempfile
import unittest

# 必须在导入 PySide6 / 创建 QApplication 之前设置
os.environ["QT_QPA_PLATFORM"] = "offscreen"
os.environ["RESEARCH_REWARD_DATA_DIR"] = tempfile.mkdtemp(prefix="rr_ui_")

from PySide6.QtWidgets import QApplication  # noqa: E402

from dao import database  # noqa: E402
from models.focus_record import MODE_TIMER, MODE_POMODORO  # noqa: E402
from service import focus_timer_service  # noqa: E402
from ui.focus_timer_page import FocusTimerPage  # noqa: E402
from ui.main_window import MainWindow  # noqa: E402

_app = QApplication.instance() or QApplication([])


class TestUISmoke(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database.init_database()

    def tearDown(self):
        conn = database.get_connection()
        try:
            for table in ("tasks", "reward_inventory", "focus_records", "task_history"):
                conn.execute(f"DELETE FROM {table}")
            conn.execute("UPDATE ticket_count SET count = 0")
            conn.commit()
        finally:
            conn.close()

    def test_main_window_builds_with_six_tabs(self):
        win = MainWindow()
        self.assertEqual(win.tabs.count(), 6)
        win.show()
        _app.processEvents()
        # 依次切换到每个页面并刷新，验证各页面 refresh 不抛异常
        for i in range(win.tabs.count()):
            win.tabs.setCurrentIndex(i)
            _app.processEvents()
        win.close()

    def test_timer_mode_state_machine(self):
        notify = lambda text: None
        page = FocusTimerPage(notify)
        page._set_mode(MODE_TIMER)
        page._start()
        self.assertEqual(page._state, "running")
        for _ in range(5):
            page._tick()
        self.assertEqual(page._elapsed, 5)
        page._pause()
        self.assertEqual(page._state, "paused")
        page._resume()
        for _ in range(3):
            page._tick()
        self.assertEqual(page._elapsed, 8)
        page._reset()
        self.assertEqual(page._elapsed, 0)
        self.assertEqual(page._state, "idle")

        from datetime import datetime
        today = datetime.now().strftime("%Y-%m-%d")
        recs = focus_timer_service.get_records_by_date(today)
        self.assertEqual(len(recs), 1)
        self.assertEqual(recs[0].duration_seconds, 8)
        self.assertEqual(recs[0].mode, MODE_TIMER)

    def test_pomodoro_settings_spinbox(self):
        from service import config_service
        notify = lambda text: None
        page = FocusTimerPage(notify)
        page._set_mode(MODE_POMODORO)
        self.assertFalse(page._settings_widget.isHidden())
        page._work_spin.setValue(30)
        page._break_spin.setValue(10)
        self.assertEqual(page._work_seconds, 30 * 60)
        self.assertEqual(page._break_seconds, 10 * 60)
        self.assertEqual(page._remaining, 30 * 60)
        s = config_service.load_settings()
        self.assertEqual(s["pomodoro_work_minutes"], 30)
        self.assertEqual(s["pomodoro_break_minutes"], 10)
        # 切换正计时模式时设置区隐藏
        page._set_mode(MODE_TIMER)
        self.assertTrue(page._settings_widget.isHidden())
        # 恢复默认，避免影响其它用例
        config_service.save_settings(
            {"pomodoro_work_minutes": 25, "pomodoro_break_minutes": 5, "auto_start_break": True}
        )

    def test_pomodoro_work_completion_saves_record(self):
        notify = lambda text: None
        page = FocusTimerPage(notify)
        page._work_seconds = 2
        page._break_seconds = 1
        page._set_mode(MODE_POMODORO)
        page._start()
        for _ in range(2):
            page._tick()  # 工作倒计时结束
        self.assertEqual(page._phase, "break")
        from datetime import datetime
        today = datetime.now().strftime("%Y-%m-%d")
        recs = focus_timer_service.get_records_by_date(today)
        self.assertEqual(len(recs), 1)
        self.assertEqual(recs[0].duration_seconds, 2)
        self.assertEqual(recs[0].mode, MODE_POMODORO)


if __name__ == "__main__":
    unittest.main()
