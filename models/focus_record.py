"""专注记录实体。"""
from __future__ import annotations

from dataclasses import dataclass

# 计时模式常量
MODE_POMODORO = "pomodoro"
MODE_TIMER = "timer"


@dataclass
class FocusRecord:
    id: int | None
    date: str
    duration_seconds: int
    mode: str
    start_time: str
    end_time: str
