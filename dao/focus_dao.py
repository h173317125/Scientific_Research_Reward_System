"""专注记录表数据操作。"""
from __future__ import annotations

from dao import database
from models.focus_record import FocusRecord


def _row_to_record(row) -> FocusRecord:
    return FocusRecord(
        id=row["id"],
        date=row["date"],
        duration_seconds=row["duration_seconds"],
        mode=row["mode"],
        start_time=row["start_time"],
        end_time=row["end_time"],
    )


def insert(
    date: str,
    duration_seconds: int,
    mode: str,
    start_time: str,
    end_time: str,
) -> int:
    conn = database.get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO focus_records (date, duration_seconds, mode, start_time, end_time) "
            "VALUES (?, ?, ?, ?, ?)",
            (date, duration_seconds, mode, start_time, end_time),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def get_by_date(date: str) -> list[FocusRecord]:
    conn = database.get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM focus_records WHERE date = ? ORDER BY id", (date,)
        ).fetchall()
        return [_row_to_record(r) for r in rows]
    finally:
        conn.close()


def get_all() -> list[FocusRecord]:
    conn = database.get_connection()
    try:
        rows = conn.execute("SELECT * FROM focus_records ORDER BY id").fetchall()
        return [_row_to_record(r) for r in rows]
    finally:
        conn.close()


def get_before_date(date: str) -> list[FocusRecord]:
    """获取日期早于 date 的专注记录（历史）。"""
    conn = database.get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM focus_records WHERE date < ? ORDER BY date DESC, id DESC",
            (date,),
        ).fetchall()
        return [_row_to_record(r) for r in rows]
    finally:
        conn.close()
