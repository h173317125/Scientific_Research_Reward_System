"""SQLite 数据库初始化与连接管理。"""
from __future__ import annotations

import sqlite3
from pathlib import Path

from core import paths

_SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    level TEXT NOT NULL,
    content TEXT NOT NULL,
    is_completed INTEGER NOT NULL DEFAULT 0,
    created_date TEXT NOT NULL,
    completed_date TEXT
);

CREATE TABLE IF NOT EXISTS ticket_count (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_level TEXT NOT NULL UNIQUE,
    count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS reward_inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reward_name TEXT NOT NULL,
    reward_level TEXT NOT NULL,
    is_used INTEGER NOT NULL DEFAULT 0,
    obtained_time TEXT NOT NULL,
    used_time TEXT,
    is_stackable INTEGER NOT NULL DEFAULT 0,
    stack_count INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS focus_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    duration_seconds INTEGER NOT NULL,
    mode TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS task_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_id INTEGER,
    level TEXT NOT NULL,
    content TEXT NOT NULL,
    created_date TEXT NOT NULL,
    completed_date TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS app_meta (
    key TEXT PRIMARY KEY,
    value TEXT
);
"""

_TICKET_LEVELS = ("small", "medium", "large")


def get_connection() -> sqlite3.Connection:
    """获取数据库连接（每次新建，调用方负责关闭）。"""
    paths.ensure_data_files()
    conn = sqlite3.connect(paths.db_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_database() -> None:
    """初始化数据库：建表并写入券数量的三条初始记录。"""
    conn = get_connection()
    try:
        conn.executescript(_SCHEMA)
        for level in _TICKET_LEVELS:
            conn.execute(
                "INSERT OR IGNORE INTO ticket_count (ticket_level, count) VALUES (?, 0)",
                (level,),
            )
        conn.commit()
    finally:
        conn.close()


def get_meta(key: str) -> str | None:
    """读取应用元数据。"""
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT value FROM app_meta WHERE key = ?", (key,)
        ).fetchone()
        return row["value"] if row else None
    finally:
        conn.close()


def set_meta(key: str, value: str) -> None:
    """写入应用元数据。"""
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO app_meta (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )
        conn.commit()
    finally:
        conn.close()
