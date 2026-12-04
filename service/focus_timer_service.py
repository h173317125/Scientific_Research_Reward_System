"""专注记录的保存与查询（计时状态机在 UI 层用 QTimer 驱动）。"""
from __future__ import annotations

from datetime import datetime

from dao import focus_dao
from models.focus_record import FocusRecord


def save_record(
    date: str,
    duration_seconds: int,
    mode: str,
    start_time: str,
    end_time: str,
) -> FocusRecord:
    rid = focus_dao.insert(date, duration_seconds, mode, start_time, end_time)
    return FocusRecord(rid, date, duration_seconds, mode, start_time, end_time)


def get_records_by_date(date: str) -> list[FocusRecord]:
    return focus_dao.get_by_date(date)


def get_total_seconds_by_date(date: str) -> int:
    return sum(r.duration_seconds for r in focus_dao.get_by_date(date))


def get_past_records() -> list[FocusRecord]:
    """获取今天之前的全部专注记录（历史）。"""
    today = datetime.now().strftime("%Y-%m-%d")
    return focus_dao.get_before_date(today)
