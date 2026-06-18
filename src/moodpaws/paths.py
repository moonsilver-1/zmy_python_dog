"""路径工具 —— 统一处理只读资源与可写数据的定位，兼容 PyInstaller 打包。

- 只读资源（assets：狗狗图 / 图标 / 背景 / 音乐）：开发时在项目根 assets/，
  打包后在 PyInstaller 的 _MEIPASS 临时目录里（只读）。
- 可写数据（data：数据库 / 照片）：开发时在项目根 data/；打包后 exe 自身
  目录只读，必须放到用户可写目录（%APPDATA%/MoodPaws），否则首次写库就崩。
"""

import os
import sys
from pathlib import Path


def is_frozen() -> bool:
    """是否运行在 PyInstaller 打包后的环境。"""
    return getattr(sys, "frozen", False)


def bundle_root() -> Path:
    """只读资源根目录。打包后是 sys._MEIPASS；开发时是项目根。"""
    if is_frozen():
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    # src/moodpaws/paths.py → 上三级 = 项目根
    return Path(__file__).resolve().parent.parent.parent


def resource(*parts) -> Path:
    """只读资源（图标 / 狗狗图 / 背景 / 音乐）的绝对路径。"""
    return bundle_root().joinpath(*parts)


def data_root() -> Path:
    """可写数据根目录。打包后放到用户目录；开发时用项目根 data/。"""
    if is_frozen():
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
        d = Path(base) / "MoodPaws"
    else:
        d = bundle_root() / "data"
    d.mkdir(parents=True, exist_ok=True)
    return d


def db_path() -> Path:
    """SQLite 数据库文件路径。"""
    return data_root() / "moodpaws.db"


def photos_dir() -> Path:
    """照片存放目录（可写）。"""
    d = data_root() / "photos"
    d.mkdir(parents=True, exist_ok=True)
    return d
