"""抽奖券数据表操作。"""
from __future__ import annotations

from dao import database


def get_count(level: str) -> int:
    conn = database.get_connection()
    try:
        row = conn.execute(
            "SELECT count FROM ticket_count WHERE ticket_level = ?", (level,)
        ).fetchone()
        return row["count"] if row else 0
    finally:
        conn.close()


def get_all_counts() -> dict[str, int]:
    conn = database.get_connection()
    try:
        rows = conn.execute("SELECT ticket_level, count FROM ticket_count").fetchall()
        return {r["ticket_level"]: r["count"] for r in rows}
    finally:
        conn.close()


def add(level: str, delta: int) -> int:
    """原子地增加（或减少）指定等级券数量，返回最新值。"""
    conn = database.get_connection()
    try:
        conn.execute(
            "INSERT INTO ticket_count (ticket_level, count) VALUES (?, 0) "
            "ON CONFLICT(ticket_level) DO NOTHING",
            (level,),
        )
        conn.execute(
            "UPDATE ticket_count SET count = MAX(0, count + ?) "
            "WHERE ticket_level = ?",
            (delta, level),
        )
        conn.commit()
        row = conn.execute(
            "SELECT count FROM ticket_count WHERE ticket_level = ?", (level,)
        ).fetchone()
        return row["count"] if row else 0
    finally:
        conn.close()


def consume(level: str) -> bool:
    """消耗一张券：数量 > 0 时扣减 1 并返回 True，否则返回 False。"""
    conn = database.get_connection()
    try:
        cur = conn.execute(
            "UPDATE ticket_count SET count = count - 1 "
            "WHERE ticket_level = ? AND count > 0",
            (level,),
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()
