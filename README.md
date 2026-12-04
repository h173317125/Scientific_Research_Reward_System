# 科研自律奖励系统（Research Reward System）

桌面端任务管理、抽奖激励与专注计时一体化应用。通过「任务完成 → 获得抽奖券 → 手动抽奖 → 奖励入库」的游戏化机制提升科研学习驱动力，并集成番茄钟与自由正计时。

## 运行环境

- Python 3.10+
- PySide6（见 `requirements.txt`）

## 快速开始

```powershell
# 创建并激活虚拟环境
python -m venv .venv
.venv\Scripts\Activate.ps1

# 安装依赖
pip install -r requirements.txt

# 运行程序
python main.py
```

## 运行测试

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v
```

## 打包

```powershell
# 双击 build.bat，或执行：
.venv\Scripts\python.exe -m pip install pyinstaller
.venv\Scripts\pyinstaller.exe --clean --noconfirm research_reward.spec
```

产物位于 `dist\科研奖励系统.exe`（单文件、无控制台窗口）。可选地在项目根目录放置 `app.ico` 以自定义图标。

## 目录结构

```
├── main.py                  # 程序入口
├── research_reward.spec     # PyInstaller 打包配置
├── build.bat                # 打包脚本
├── config/                  # 默认配置模板（首次运行复制到用户目录）
├── core/                    # 路径与数据目录管理
├── models/                  # 数据实体类
├── dao/                     # 数据访问层（SQLite）
├── service/                 # 业务逻辑层
├── ui/                      # 表现层（PySide6）
├── tests/                   # 单元测试
└── scripts/                 # 辅助脚本
```

## 数据存储位置

首次运行自动在用户目录生成数据文件（默认 `%APPDATA%\ResearchReward\`）：

- `reward.db` —— SQLite 数据库（任务、券、奖励库存、专注记录）
- `pools.json` —— 奖励池配置（可直接编辑）
- `settings.json` —— 用户偏好（番茄钟默认参数等）

可通过环境变量 `RESEARCH_REWARD_DATA_DIR` 覆盖数据目录（测试用）。

## 关键设计说明

- **每日重置**：小/中任务按创建日期过滤展示，新的一天自动呈现空白列表，历史任务保留在库中（按日期归档，不物理删除）；大任务为阶段性任务，不随日期重置。
- **发券**：任务勾选完成即发放对应等级券一张，重复勾选不重复发券；取消勾选会回收一张券（已用完则不再扣，避免负数）。
- **抽奖入库**：点击抽奖时即扣券并抽取奖励、立即存入背包，弹窗仅作展示确认，避免关闭弹窗导致奖励丢失。
- **可叠加奖励**：抽到同类未使用的可叠加奖励时合并数量，不新增记录。
- **计时**：番茄钟工作时长与休息时长可在页面内直接调节（自动保存到 settings.json），每完成一个工作段自动保存一条专注记录；正计时在「重置」时保存记录。
- **历史记录**：任务完成时复制到独立的 `task_history` 表（取消完成则移除），删除今日任务不影响历史；「历史记录」页查看已完成的小/中任务、阶段性大任务、历史专注记录，均带时间戳。
- **奖励背包**：已使用的奖励记录可单条删除，也可一键「清空已使用」。

## 技术栈

PySide6 / SQLite / JSON / PyInstaller（详见 `系统项目架构书.txt`）
