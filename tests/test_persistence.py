"""阶段六：跨进程持久化验证（模拟关闭程序后重新打开）。"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = tempfile.mkdtemp(prefix="rr_persist_")

_WRITE = """
from dao.database import init_database
from service import task_service, ticket_service, focus_timer_service, draw_service
from models.reward_item import RewardItem
init_database()
t = task_service.add_task("small", "持久化测试任务")
task_service.complete_task(t.id)
ticket_service.add_ticket("medium", 2)
draw_service.grant_reward(RewardItem(id="p1", name="奶茶", stackable=False, level="medium"))
focus_timer_service.save_record("2026-12-04", 600, "timer", "10:00", "10:10")
print("WRITE_OK")
"""

_VERIFY = """
from dao.database import init_database
from service import task_service, ticket_service, reward_service, focus_timer_service
init_database()
tasks = task_service.get_daily_tasks("small")
assert len(tasks) == 1 and tasks[0].content == "持久化测试任务" and tasks[0].is_completed
hist = task_service.get_history_daily_tasks()
assert len(hist) == 1 and hist[0].content == "持久化测试任务"
assert ticket_service.get_ticket_count("small") == 1
assert ticket_service.get_ticket_count("medium") == 2
inv = reward_service.get_inventory(level="medium")
assert len(inv) == 1 and inv[0].reward_name == "奶茶"
recs = focus_timer_service.get_records_by_date("2026-12-04")
assert len(recs) == 1 and recs[0].duration_seconds == 600
print("VERIFY_OK")
"""


def _run(code: str) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["RESEARCH_REWARD_DATA_DIR"] = DATA_DIR
    return subprocess.run(
        [sys.executable, "-c", code],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
    )


class TestPersistence(unittest.TestCase):
    def test_data_survives_restart(self):
        w = _run(_WRITE)
        self.assertEqual(w.returncode, 0, w.stderr)
        self.assertIn("WRITE_OK", w.stdout)

        v = _run(_VERIFY)
        self.assertEqual(v.returncode, 0, v.stderr)
        self.assertIn("VERIFY_OK", v.stdout)


if __name__ == "__main__":
    unittest.main()
