"""奖励库存查询与使用/核销。"""
from __future__ import annotations

from datetime import datetime

from dao import reward_dao
from models.reward_item import InventoryItem


def get_inventory(level: str | None = None, used: bool | None = None) -> list[InventoryItem]:
    return reward_dao.get_all(level=level, used=used)


def use_reward(item_id: int, quantity: int = 1) -> bool:
    """使用奖励。

    - 不可叠加奖励：直接标记为已使用。
    - 可叠加奖励：扣减指定数量；扣至 0 时标记为已用完。
    """
    item = reward_dao.get_by_id(item_id)
    if item is None or item.is_used:
        return False
    if quantity <= 0:
        return False

    if item.is_stackable:
        if quantity > item.stack_count:
            return False
        remaining = item.stack_count - quantity
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if remaining == 0:
            reward_dao.mark_used(item_id, now)
        else:
            reward_dao.update_stack_count(item_id, remaining)
        return True
    else:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        reward_dao.mark_used(item_id, now)
        return True


def delete_reward(item_id: int) -> None:
    reward_dao.delete(item_id)


def clear_used_rewards() -> int:
    """清空所有已使用的奖励记录，返回删除条数。"""
    return reward_dao.delete_used()
