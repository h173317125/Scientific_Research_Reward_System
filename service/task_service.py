"""任务增删改查、完成判定、券发放与每日重置。"""
from __future__ import annotations

from datetime import datetime

from dao import task_dao
from dao import database
from models.task import Task
from service import ticket_service

_LAST_OPEN_KEY = "last_open_date"


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _today() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def add_task(level: str, content: str) -> Task:
    """新增任务（小/中任务记当天日期，大任务记创建日期）。"""
    content = content.strip()
    if not content:
        raise ValueError("任务内容不能为空")
    tid = task_dao.insert(level, content, _today())
    return task_dao.get_by_id(tid)


def delete_task(task_id: int) -> None:
    task_dao.delete(task_id)


def complete_task(task_id: int) -> tuple[bool, str | None]:
    """完成任务并发放对应等级抽奖券。

    返回 (是否成功, 券等级)。已完成任务重复勾选不会重复发券。
    """
    task = task_dao.get_by_id(task_id)
    if task is None or task.is_completed:
        return False, None
    task_dao.set_completed(task_id, True, _now())
    ticket_service.add_ticket(task.level, 1)
    return True, task.level


def reopen_task(task_id: int) -> bool:
    """取消完成状态，并在券仍有剩余时回收一张券。"""
    task = task_dao.get_by_id(task_id)
    if task is None or not task.is_completed:
        return False
    task_dao.set_completed(task_id, False, None)
    # 回收一张券（若已用完则不再扣，避免数量为负）
    ticket_service.add_ticket(task.level, -1)
    return True


def get_daily_tasks(level: str) -> list[Task]:
    """获取今日某等级任务（小/中任务）。"""
    return task_dao.get_daily_tasks(level, _today())


def get_large_tasks() -> list[Task]:
    """获取所有大任务（阶段性，不按日期过滤）。"""
    return task_dao.get_by_level("large")


def ensure_daily_reset() -> bool:
    """每日首次启动时执行重置。

    当前实现为「按日期归档」：小/中任务按创建日期过滤展示，
    新的一天自然显示为空白列表，历史任务保留在库中不删除。
    返回 True 表示今天首次打开（跨天）。
    """
    today = _today()
    last = database.get_meta(_LAST_OPEN_KEY)
    if last == today:
        return False
    database.set_meta(_LAST_OPEN_KEY, today)
    return True
