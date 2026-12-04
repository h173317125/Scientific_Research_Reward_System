"""任务实体。"""
from __future__ import annotations

from dataclasses import dataclass

# 任务等级常量
LEVEL_SMALL = "small"
LEVEL_MEDIUM = "medium"
LEVEL_LARGE = "large"

LEVELS = (LEVEL_SMALL, LEVEL_MEDIUM, LEVEL_LARGE)

# 等级中文展示名
LEVEL_NAMES = {
    LEVEL_SMALL: "短任务",
    LEVEL_MEDIUM: "今日核心任务",
    LEVEL_LARGE: "阶段性大任务",
}

# 等级对应的抽奖券中文名
LEVEL_TICKET_NAMES = {
    LEVEL_SMALL: "短奖励券",
    LEVEL_MEDIUM: "中奖励券",
    LEVEL_LARGE: "大奖励券",
}


@dataclass
class Task:
    id: int | None
    level: str
    content: str
    is_completed: bool = False
    created_date: str = ""
    completed_date: str | None = None

    @property
    def is_daily(self) -> bool:
        """小/中任务为每日任务，大任务为阶段性任务。"""
        return self.level in (LEVEL_SMALL, LEVEL_MEDIUM)
