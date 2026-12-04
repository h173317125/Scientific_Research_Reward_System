"""路径与数据目录管理。

负责确定用户数据目录（数据库、可编辑配置文件），并在首次运行时
把默认配置文件从资源目录复制到用户数据目录。

用户数据目录默认位于 ``%APPDATA%/ResearchReward``，可用环境变量
``RESEARCH_REWARD_DATA_DIR`` 覆盖（测试时使用）。
"""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

# 用户数据目录中的文件名
DB_FILENAME = "reward.db"
POOLS_FILENAME = "pools.json"
SETTINGS_FILENAME = "settings.json"


def resource_dir() -> Path:
    """返回打包资源根目录。

    PyInstaller 单文件模式下资源解压到 ``sys._MEIPASS``；开发模式即为项目根目录。
    """
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parent.parent


def default_config_dir() -> Path:
    """返回默认配置文件模板目录。"""
    return resource_dir() / "config"


def get_data_dir() -> Path:
    """返回用户数据目录，确保其存在。"""
    override = os.environ.get("RESEARCH_REWARD_DATA_DIR")
    if override:
        data_dir = Path(override)
    else:
        base = os.environ.get("APPDATA") or str(Path.home())
        data_dir = Path(base) / "ResearchReward"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


def _seed_default_file(filename: str) -> None:
    """如果数据目录中缺少某配置文件，则从默认模板复制一份。"""
    data_dir = get_data_dir()
    target = data_dir / filename
    if target.exists():
        return
    source = default_config_dir() / filename
    if source.exists():
        shutil.copyfile(source, target)
    else:
        # 模板缺失时写入空配置占位，避免后续读取失败
        target.write_text("{}", encoding="utf-8")


def ensure_data_files() -> Path:
    """确保数据目录、默认配置文件存在，返回数据目录。"""
    data_dir = get_data_dir()
    _seed_default_file(POOLS_FILENAME)
    _seed_default_file(SETTINGS_FILENAME)
    return data_dir


def db_path() -> Path:
    """返回 SQLite 数据库文件路径。"""
    return get_data_dir() / DB_FILENAME


def pools_path() -> Path:
    """返回奖励池配置文件路径。"""
    return get_data_dir() / POOLS_FILENAME


def settings_path() -> Path:
    """返回用户偏好配置文件路径。"""
    return get_data_dir() / SETTINGS_FILENAME
