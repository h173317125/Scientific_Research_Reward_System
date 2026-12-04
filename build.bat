@echo off
REM 科研奖励系统打包脚本
REM 在项目根目录下双击运行，生成 dist\科研奖励系统.exe
cd /d "%~dp0"

if not exist ".venv\Scripts\pyinstaller.exe" (
    echo [错误] 未找到 .venv 环境或 PyInstaller，请先运行：.venv\Scripts\python.exe -m pip install pyinstaller
    pause
    exit /b 1
)

echo 开始打包...
".venv\Scripts\pyinstaller.exe" --clean --noconfirm research_reward.spec

if errorlevel 1 (
    echo [失败] 打包出错，请查看上方日志。
    pause
    exit /b 1
)

echo.
echo [完成] 打包成功，输出文件：dist\科研奖励系统.exe
pause
