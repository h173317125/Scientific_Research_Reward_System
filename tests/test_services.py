"""阶段二：业务逻辑层单元测试。"""
from __future__ import annotations

import os
import tempfile
import unittest

os.environ["RESEARCH_REWARD_DATA_DIR"] = tempfile.mkdtemp(prefix="rr_svc_")

from dao import database  # noqa: E402
from service import (  # noqa: E402
    task_service,
    ticket_service,
    draw_service,
    reward_service,
    config_service,
    focus_timer_service,
)


class TestServices(unittest.TestCase):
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

    def test_add_task_rejects_empty(self):
        with self.assertRaises(ValueError):
            task_service.add_task("small", "   ")

    def test_complete_task_grants_ticket_once(self):
        task = task_service.add_task("small", "读文献")
        ok, level = task_service.complete_task(task.id)
        self.assertTrue(ok)
        self.assertEqual(level, "small")
        self.assertEqual(ticket_service.get_ticket_count("small"), 1)
        # 重复完成不重复发券
        ok2, _ = task_service.complete_task(task.id)
        self.assertFalse(ok2)
        self.assertEqual(ticket_service.get_ticket_count("small"), 1)

    def test_reopen_task_claws_back_ticket(self):
        task = task_service.add_task("medium", "写综述")
        task_service.complete_task(task.id)
        self.assertEqual(ticket_service.get_ticket_count("medium"), 1)
        task_service.reopen_task(task.id)
        self.assertEqual(ticket_service.get_ticket_count("medium"), 0)

    def test_daily_tasks_filtered_by_date(self):
        task_service.add_task("small", "今日小任务")
        task_service.add_task("large", "阶段大任务")
        self.assertEqual(len(task_service.get_daily_tasks("small")), 1)
        # 大任务不受日期过滤，始终可见
        self.assertEqual(len(task_service.get_large_tasks()), 1)

    def test_ensure_daily_reset_sets_meta(self):
        self.assertTrue(task_service.ensure_daily_reset())  # 首次
        self.assertFalse(task_service.ensure_daily_reset())  # 同日不再触发

    def test_draw_reward_returns_from_pool(self):
        for _ in range(20):
            item = draw_service.draw_reward("small")
            self.assertIsNotNone(item)
            self.assertEqual(item.level, "small")

    def test_grant_reward_stackable_merges(self):
        item = draw_service.draw_reward("small")
        # 找一个可叠加奖励，否则手动构造
        stackable = config_service.load_pools()["small"]
        target = next((i for i in stackable if i.stackable), None)
        if target is None:
            self.skipTest("small 奖池无叠加项")
        from models.reward_item import RewardItem
        r = RewardItem(id=target.id, name=target.name, stackable=True, level="small")
        draw_service.grant_reward(r)
        inv = reward_service.get_inventory(level="small")
        self.assertEqual(len(inv), 1)
        self.assertEqual(inv[0].stack_count, 1)
        draw_service.grant_reward(r)
        inv = reward_service.get_inventory(level="small")
        self.assertEqual(len(inv), 1)
        self.assertEqual(inv[0].stack_count, 2)

    def test_grant_reward_non_stackable_separate(self):
        from models.reward_item import RewardItem
        r = RewardItem(id="x1", name="奶茶", stackable=False, level="medium")
        draw_service.grant_reward(r)
        draw_service.grant_reward(r)
        inv = reward_service.get_inventory(level="medium")
        self.assertEqual(len(inv), 2)

    def test_use_reward_stackable(self):
        from models.reward_item import RewardItem
        r = RewardItem(id="x2", name="券", stackable=True, level="small")
        draw_service.grant_reward(r)
        draw_service.grant_reward(r)
        inv = reward_service.get_inventory(level="small")
        self.assertEqual(inv[0].stack_count, 2)
        self.assertTrue(reward_service.use_reward(inv[0].id, 1))
        self.assertEqual(reward_service.get_inventory(level="small")[0].stack_count, 1)
        self.assertTrue(reward_service.use_reward(inv[0].id, 1))
        self.assertTrue(reward_service.get_inventory(level="small")[0].is_used)

    def test_use_reward_non_stackable(self):
        from models.reward_item import RewardItem
        r = RewardItem(id="x3", name="电影", stackable=False, level="large")
        draw_service.grant_reward(r)
        inv = reward_service.get_inventory(level="large")
        self.assertTrue(reward_service.use_reward(inv[0].id))
        self.assertTrue(reward_service.get_inventory(level="large")[0].is_used)

    def test_focus_record_roundtrip(self):
        focus_timer_service.save_record("2026-12-04", 1500, "timer", "09:00", "09:25")
        recs = focus_timer_service.get_records_by_date("2026-12-04")
        self.assertEqual(len(recs), 1)
        self.assertEqual(focus_timer_service.get_total_seconds_by_date("2026-12-04"), 1500)

    def test_config_add_and_delete_pool_item(self):
        before = len(config_service.load_pools()["small"])
        item = config_service.add_pool_item("small", "测试奖励", False)
        self.assertEqual(len(config_service.load_pools()["small"]), before + 1)
        self.assertTrue(config_service.delete_pool_item("small", item.id))
        self.assertEqual(len(config_service.load_pools()["small"]), before)

    def test_config_update_pool_item(self):
        item = config_service.add_pool_item("medium", "旧名", False)
        self.assertTrue(config_service.update_pool_item("medium", item.id, "新名", True))
        pools = config_service.load_pools()["medium"]
        found = next(i for i in pools if i.id == item.id)
        self.assertEqual(found.name, "新名")
        self.assertTrue(found.stackable)
        config_service.delete_pool_item("medium", item.id)

    def test_history_daily_tasks(self):
        t1 = task_service.add_task("small", "完成的小任务")
        task_service.complete_task(t1.id)
        task_service.add_task("medium", "未完成的中任务")
        history = task_service.get_history_daily_tasks()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0].content, "完成的小任务")

    def test_history_large_tasks(self):
        t = task_service.add_task("large", "阶段任务A")
        task_service.complete_task(t.id)
        task_service.add_task("large", "阶段任务B")
        history = task_service.get_history_large_tasks()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0].content, "阶段任务A")

    def test_delete_task_keeps_history(self):
        t = task_service.add_task("large", "持久化阶段任务")
        task_service.complete_task(t.id)
        self.assertEqual(len(task_service.get_history_large_tasks()), 1)
        task_service.delete_task(t.id)
        # 删除今日任务后，历史记录应保留
        history = task_service.get_history_large_tasks()
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0].content, "持久化阶段任务")

    def test_reopen_removes_history(self):
        t = task_service.add_task("small", "临时完成")
        task_service.complete_task(t.id)
        self.assertEqual(len(task_service.get_history_daily_tasks()), 1)
        task_service.reopen_task(t.id)
        self.assertEqual(len(task_service.get_history_daily_tasks()), 0)

    def test_past_focus_records_query(self):
        from datetime import datetime
        focus_timer_service.save_record("2020-01-01", 100, "timer", "08:00", "08:01")
        today = datetime.now().strftime("%Y-%m-%d")
        focus_timer_service.save_record(today, 200, "timer", "09:00", "09:03")
        past = focus_timer_service.get_past_records()
        self.assertEqual(len(past), 1)
        self.assertEqual(past[0].duration_seconds, 100)

    def test_delete_reward(self):
        from models.reward_item import RewardItem
        r = RewardItem(id="y2", name="测试券", stackable=False, level="small")
        draw_service.grant_reward(r)
        inv = reward_service.get_inventory(level="small")
        self.assertEqual(len(inv), 1)
        reward_service.delete_reward(inv[0].id)
        self.assertEqual(len(reward_service.get_inventory(level="small")), 0)

    def test_clear_used_rewards(self):
        from models.reward_item import RewardItem
        r = RewardItem(id="y3", name="奶茶", stackable=False, level="medium")
        draw_service.grant_reward(r)
        inv = reward_service.get_inventory(level="medium")
        reward_service.use_reward(inv[0].id)
        draw_service.grant_reward(r)
        cleared = reward_service.clear_used_rewards()
        self.assertEqual(cleared, 1)
        remaining = reward_service.get_inventory(level="medium")
        self.assertEqual(len(remaining), 1)
        self.assertFalse(remaining[0].is_used)


if __name__ == "__main__":
    unittest.main()
