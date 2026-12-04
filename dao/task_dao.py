"""任务表数据操作。"""
from __future__ import annotations

from dao import database
from models.task import Task


def _row_to_task(row) -> Task:
    return Task(
        id=row["id"],
        level=row["level"],
        content=row["content"],
        is_completed=bool(row["is_completed"]),
        created_date=row["created_date"],
        completed_date=row["completed_date"],
    )


def insert(level: str, content: str, created_date: str) -> int:
    conn = database.get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO tasks (level, content, is_completed, created_date) "
            "VALUES (?, ?, 0, ?)",
            (level, content, created_date),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def get_by_id(task_id: int) -> Task | None:
    conn = database.get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM tasks WHERE id = ?", (task_id,)
        ).fetchone()
        return _row_to_task(row) if row else None
    finally:
        conn.close()


def get_by_level(level: str) -> list[Task]:
    conn = database.get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM tasks WHERE level = ? ORDER BY id", (level,)
        ).fetchall()
        return [_row_to_task(r) for r in rows]
    finally:
        conn.close()


def get_daily_tasks(level: str, date: str) -> list[Task]:
    """获取某等级在某日创建的任务（小/中任务按日期过滤）。"""
    conn = database.get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM tasks WHERE level = ? AND created_date = ? ORDER BY id",
            (level, date),
        ).fetchall()
        return [_row_to_task(r) for r in rows]
    finally:
        conn.close()


def delete(task_id: int) -> None:
    conn = database.get_connection()
    try:
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
    finally:
        conn.close()


def set_completed(
    task_id: int, is_completed: bool, completed_date: str | None
) -> None:
    conn = database.get_connection()
    try:
        conn.execute(
            "UPDATE tasks SET is_completed = ?, completed_date = ? WHERE id = ?",
            (1 if is_completed else 0, completed_date, task_id),
        )
        conn.commit()
    finally:
        conn.close()


def _history_row_to_task(row) -> Task:
    return Task(
        id=row["id"],
        level=row["level"],
        content=row["content"],
        is_completed=True,
        created_date=row["created_date"],
        completed_date=row["completed_date"],
    )


def insert_history(
    task_id: int, level: str, content: str, created_date: str, completed_date: str
) -> int:
    """把完成任务归档到独立的 task_history 表。"""
    conn = database.get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO task_history (task_id, level, content, created_date, completed_date) "
            "VALUES (?, ?, ?, ?, ?)",
            (task_id, level, content, created_date, completed_date),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def delete_history_by_task(task_id: int) -> int:
    """按原任务 id 移除历史归档（取消完成时使用）。"""
    conn = database.get_connection()
    try:
        cur = conn.execute("DELETE FROM task_history WHERE task_id = ?", (task_id,))
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()


def get_history(levels) -> list[Task]:
    """查询历史归档表中指定等级的任务，按完成时间倒序。"""
    placeholders = ",".join("?" for _ in levels)
    conn = database.get_connection()
    try:
        rows = conn.execute(
            f"SELECT * FROM task_history WHERE level IN ({placeholders}) "
            "ORDER BY completed_date DESC, id DESC",
            levels,
        ).fetchall()
        return [_history_row_to_task(r) for r in rows]
    finally:
        conn.close()
