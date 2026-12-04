"""随机抽奖算法与奖励入库。"""
from __future__ import annotations

import random
from datetime import datetime

from dao import reward_dao
from models.reward_item import RewardItem, InventoryItem
from service import config_service


def draw_reward(level: str) -> RewardItem | None:
    """从对应等级奖池随机抽取一个奖励，奖池为空时返回 None。

    纯随机等概率抽取（random.choice），预留权重配置扩展位。
    """
    pools = config_service.load_pools()
    items = pools.get(level, [])
    if not items:
        return None
    return random.choice(items)


def grant_reward(reward_item: RewardItem) -> InventoryItem:
    """将抽取到的奖励存入库存，处理可叠加奖励的合并。"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if reward_item.stackable:
        existing = reward_dao.find_unused_same(reward_item.name, reward_item.level)
        if existing is not None:
            new_count = existing.stack_count + 1
            reward_dao.update_stack_count(existing.id, new_count)
            return reward_dao.get_by_id(existing.id)
    rid = reward_dao.insert(
        reward_item.name,
        reward_item.level,
        now,
        reward_item.stackable,
        stack_count=1,
    )
    return reward_dao.get_by_id(rid)
