"""抽奖券数量管理。"""
from __future__ import annotations

from dao import ticket_dao


def add_ticket(level: str, count: int = 1) -> int:
    """增加指定等级券数量，返回最新数量。"""
    return ticket_dao.add(level, count)


def consume_ticket(level: str) -> bool:
    """消耗一张券，成功返回 True。"""
    return ticket_dao.consume(level)


def get_ticket_count(level: str) -> int:
    """查询剩余券数量。"""
    return ticket_dao.get_count(level)


def get_all_counts() -> dict[str, int]:
    """查询三个等级券数量。"""
    return ticket_dao.get_all_counts()
