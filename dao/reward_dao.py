"""奖励库存表数据操作。"""
from __future__ import annotations

from dao import database
from models.reward_item import InventoryItem


def _row_to_item(row) -> InventoryItem:
    return InventoryItem(
        id=row["id"],
        reward_name=row["reward_name"],
        reward_level=row["reward_level"],
        is_used=bool(row["is_used"]),
        obtained_time=row["obtained_time"],
        used_time=row["used_time"],
        is_stackable=bool(row["is_stackable"]),
        stack_count=row["stack_count"],
    )


def insert(
    reward_name: str,
    reward_level: str,
    obtained_time: str,
    is_stackable: bool,
    stack_count: int = 1,
) -> int:
    conn = database.get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO reward_inventory "
            "(reward_name, reward_level, is_used, obtained_time, is_stackable, stack_count) "
            "VALUES (?, ?, 0, ?, ?, ?)",
            (reward_name, reward_level, obtained_time, 1 if is_stackable else 0, stack_count),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def get_by_id(item_id: int) -> InventoryItem | None:
    conn = database.get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM reward_inventory WHERE id = ?", (item_id,)
        ).fetchone()
        return _row_to_item(row) if row else None
    finally:
        conn.close()


def find_unused_same(name: str, level: str) -> InventoryItem | None:
    """查找同类且未使用、可叠加的库存记录（用于叠加逻辑）。"""
    conn = database.get_connection()
    try:
        row = conn.execute(
            "SELECT * FROM reward_inventory "
            "WHERE reward_name = ? AND reward_level = ? AND is_used = 0 AND is_stackable = 1 "
            "ORDER BY id LIMIT 1",
            (name, level),
        ).fetchone()
        return _row_to_item(row) if row else None
    finally:
        conn.close()


def get_all(level: str | None = None, used: bool | None = None) -> list[InventoryItem]:
    query = "SELECT * FROM reward_inventory"
    conditions = []
    params: list = []
    if level is not None:
        conditions.append("reward_level = ?")
        params.append(level)
    if used is not None:
        conditions.append("is_used = ?")
        params.append(1 if used else 0)
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY obtained_time DESC, id DESC"

    conn = database.get_connection()
    try:
        rows = conn.execute(query, params).fetchall()
        return [_row_to_item(r) for r in rows]
    finally:
        conn.close()


def update_stack_count(item_id: int, stack_count: int) -> None:
    conn = database.get_connection()
    try:
        conn.execute(
            "UPDATE reward_inventory SET stack_count = ? WHERE id = ?",
            (stack_count, item_id),
        )
        conn.commit()
    finally:
        conn.close()


def mark_used(item_id: int, used_time: str) -> None:
    conn = database.get_connection()
    try:
        conn.execute(
            "UPDATE reward_inventory SET is_used = 1, used_time = ? WHERE id = ?",
            (used_time, item_id),
        )
        conn.commit()
    finally:
        conn.close()


def delete(item_id: int) -> None:
    conn = database.get_connection()
    try:
        conn.execute("DELETE FROM reward_inventory WHERE id = ?", (item_id,))
        conn.commit()
    finally:
        conn.close()


def delete_used() -> int:
    """删除所有已使用的库存记录，返回删除条数。"""
    conn = database.get_connection()
    try:
        cur = conn.execute("DELETE FROM reward_inventory WHERE is_used = 1")
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()
