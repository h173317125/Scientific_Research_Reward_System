# -*- mode: python ; coding: utf-8 -*-
# 科研奖励系统 PyInstaller 打包配置（单文件、无控制台）
import os

# 图标可选：若根目录存在 app.ico 则使用，否则不设置图标
icon_path = os.path.join(os.path.dirname(os.path.abspath(SPEC)), "app.ico")
icon = icon_path if os.path.exists(icon_path) else None

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    # 将默认配置文件模板打包进 exe（运行时可从 sys._MEIPASS 读取）
    datas=[("config", "config")],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="科研奖励系统",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,          # --windowed：不显示控制台黑窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=icon,              # --icon（可选）
)
