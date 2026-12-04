"""阶段一：数据层单元测试。"""
from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

# 必须在导入 dao 之前设置数据目录
_tmp = tempfile.mkdtemp(prefix="rr_test_")
os.environ["RESEARCH_REWARD_DATA_DIR"] = _tmp

from dao import database  # noqa: E402
from dao import task_dao, ticket_dao, reward_dao, focus_dao  # noqa: E402
from core import paths  # noqa: E402


class TestDataLayer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        database.init_database()

    def tearDown(self):
        # 每个用例之间清空数据，保证独立性
        conn = database.get_connection()
        try:
            for table in ("tasks", "reward_inventory", "focus_records", "task_history"):
                conn.execute(f"DELETE FROM {table}")
            conn.execute("UPDATE ticket_count SET count = 0")
            conn.commit()
        finally:
            conn.close()

    def test_config_files_seeded(self):
        self.assertTrue(paths.pools_path().exists())
        self.assertTrue(paths.settings_path().exists())

    def test_ticket_rows_initialized(self):
        self.assertEqual(ticket_dao.get_all_counts(), {
            "small": 0, "medium": 0, "large": 0,
        })

    def test_task_insert_and_get(self):
        tid = task_dao.insert("small", "读论文", "2026-12-04")
        task = task_dao.get_by_id(tid)
        self.assertIsNotNone(task)
        self.assertEqual(task.content, "读论文")
        self.assertFalse(task.is_completed)

    def test_task_complete(self):
        tid = task_dao.insert("medium", "写报告", "2026-12-04")
        task_dao.set_completed(tid, True, "2026-12-04 10:00:00")
        task = task_dao.get_by_id(tid)
        self.assertTrue(task.is_completed)
        self.assertEqual(task.completed_date, "2026-12-04 10:00:00")

    def test_task_delete(self):
        tid = task_dao.insert("small", "临时任务", "2026-12-04")
        task_dao.delete(tid)
        self.assertIsNone(task_dao.get_by_id(tid))

    def test_ticket_add_and_consume(self):
        ticket_dao.add("small", 3)
        self.assertEqual(ticket_dao.get_count("small"), 3)
        self.assertTrue(ticket_dao.consume("small"))
        self.assertEqual(ticket_dao.get_count("small"), 2)
        ticket_dao.add("small", -10)
        self.assertEqual(ticket_dao.get_count("small"), 0)  # 不出现负数

    def test_ticket_consume_when_empty(self):
        self.assertFalse(ticket_dao.consume("large"))

    def test_reward_insert_and_get(self):
        rid = reward_dao.insert("奶茶", "medium", "2026-12-04 12:00:00", False)
        item = reward_dao.get_by_id(rid)
        self.assertEqual(item.reward_name, "奶茶")
        self.assertFalse(item.is_used)

    def test_reward_find_unused_same(self):
        reward_dao.insert("3元自由支配券", "small", "t1", True, 1)
        reward_dao.insert("3元自由支配券", "small", "t2", True, 1)
        found = reward_dao.find_unused_same("3元自由支配券", "small")
        self.assertIsNotNone(found)

    def test_reward_mark_used(self):
        rid = reward_dao.insert("电影", "large", "t", False)
        reward_dao.mark_used(rid, "t2")
        self.assertTrue(reward_dao.get_by_id(rid).is_used)

    def test_focus_insert_and_query(self):
        focus_dao.insert("2026-12-04", 1500, "timer", "09:00", "09:25")
        records = focus_dao.get_by_date("2026-12-04")
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].duration_seconds, 1500)


if __name__ == "__main__":
    unittest.main()
