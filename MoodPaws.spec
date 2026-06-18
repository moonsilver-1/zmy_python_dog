# -*- mode: python ; coding: utf-8 -*-
"""MoodPaws PyInstaller 打包配置（onefile 单文件、无控制台）。

构建命令（在项目根目录）：
    .venv\\Scripts\\pyinstaller.exe MoodPaws.spec --noconfirm
产物：dist\\MoodPaws.exe

说明：
- assets/ 整个打包进去（狗狗图 / 图标 / 背景 / 内置歌曲），运行时从 _MEIPASS 读。
- 数据库与照片写到 %APPDATA%\\MoodPaws（见 src/moodpaws/paths.py），exe 自身只读。
- collect_submodules('moodpaws') 把包内所有子模块列为隐藏导入，
  因为 app.py 在函数内延迟导入了 main_menu / save_dialog，静态分析抓不到。
"""

from PyInstaller.utils.hooks import collect_submodules, collect_data_files

hidden = collect_submodules("moodpaws")

a = Analysis(
    ["run.py"],
    pathex=["src"],
    binaries=[],
    datas=[
        ("assets", "assets"),  # 狗狗图 / 图标 / 背景 / 音乐（含内置歌曲）
    ] + collect_data_files("customtkinter"),  # CTk 主题 JSON
    hiddenimports=hidden,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],  # 不排除任何模块：matplotlib/pyparsing 等会间接 import unittest 等，
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="MoodPaws",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,  # 不压缩：避免杀软误报 / DLL 损坏，换取可靠性
    runtime_tmpdir=None,
    console=False,  # GUI 程序，不弹控制台
    disable_windowed_traceback=False,  # 崩溃时仍弹错误框，便于排查
    icon=None,  # 暂无 .ico；有需要可改成 'assets/icon.ico'
)
