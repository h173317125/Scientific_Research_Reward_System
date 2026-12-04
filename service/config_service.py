"""奖励池与用户偏好配置的读写（pools.json / settings.json）。"""
from __future__ import annotations

import json
import uuid
from pathlib import Path

from core import paths
from models.reward_item import RewardItem

# 等级 -> pools.json 中的键名
_LEVEL_POOL_KEY = {
    "small": "small_pool",
    "medium": "medium_pool",
    "large": "large_pool",
}

DEFAULT_SETTINGS = {
    "pomodoro_work_minutes": 25,
    "pomodoro_break_minutes": 5,
    "auto_start_break": True,
}


def load_pools() -> dict[str, list[RewardItem]]:
    """读取奖励池配置，返回 {level: [RewardItem, ...]}。"""
    path = paths.pools_path()
    pools: dict[str, list[RewardItem]] = {}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        raw = {}
    for level, key in _LEVEL_POOL_KEY.items():
        items = []
        for entry in raw.get(key, []):
            if isinstance(entry, dict):
                items.append(
                    RewardItem(
                        id=str(entry.get("id", "")),
                        name=str(entry.get("name", "")),
                        stackable=bool(entry.get("stackable", False)),
                        level=level,
                    )
                )
        pools[level] = items
    return pools


def save_pools(pools: dict[str, list[RewardItem]]) -> None:
    """把奖励池配置写回 pools.json。"""
    raw = {}
    for level, key in _LEVEL_POOL_KEY.items():
        raw[key] = [
            {"id": item.id, "name": item.name, "stackable": item.stackable}
            for item in pools.get(level, [])
        ]
    paths.pools_path().write_text(
        json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def _new_id(level: str) -> str:
    return f"{level[0]}{uuid.uuid4().hex[:6]}"


def add_pool_item(level: str, name: str, stackable: bool) -> RewardItem:
    pools = load_pools()
    item = RewardItem(id=_new_id(level), name=name, stackable=stackable, level=level)
    pools[level].append(item)
    save_pools(pools)
    return item


def update_pool_item(level: str, item_id: str, name: str, stackable: bool) -> bool:
    pools = load_pools()
    for item in pools[level]:
        if item.id == item_id:
            item.name = name
            item.stackable = stackable
            save_pools(pools)
            return True
    return False


def delete_pool_item(level: str, item_id: str) -> bool:
    pools = load_pools()
    before = len(pools[level])
    pools[level] = [i for i in pools[level] if i.id != item_id]
    if len(pools[level]) == before:
        return False
    save_pools(pools)
    return True


def load_settings() -> dict:
    try:
        raw = json.loads(paths.settings_path().read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return dict(DEFAULT_SETTINGS)
        settings = dict(DEFAULT_SETTINGS)
        settings.update({k: v for k, v in raw.items() if k in settings})
        return settings
    except (OSError, json.JSONDecodeError):
        return dict(DEFAULT_SETTINGS)


def save_settings(settings: dict) -> None:
    paths.settings_path().write_text(
        json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8"
    )
