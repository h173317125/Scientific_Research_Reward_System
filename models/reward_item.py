"""奖励相关实体：奖池条目（RewardItem）与库存条目（InventoryItem）。"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RewardItem:
    """奖励池配置中的单个奖励条目。"""
    id: str
    name: str
    stackable: bool
    level: str = ""


@dataclass
class InventoryItem:
    """奖励库存中的一条记录。"""
    id: int | None
    reward_name: str
    reward_level: str
    is_used: bool = False
    obtained_time: str = ""
    used_time: str | None = None
    is_stackable: bool = False
    stack_count: int = 1
