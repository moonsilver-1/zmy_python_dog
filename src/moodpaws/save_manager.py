"""存档管理 —— 多槽位存档（每个槽是数据库文件的副本）。

提供 3 个固定槽位，保存时复制当前 db 到 saves/save_N.db，
读取时反向复制。元信息（用户名、小狗名、记录天数、爪爪积分）直接从存档 db 读。
"""

import shutil
import sqlite3
from pathlib import Path
from datetime import datetime

from .database import _db_path


def _saves_dir() -> Path:
    d = _db_path().parent / "saves"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _slot_path(slot: int) -> Path:
    return _saves_dir() / f"save_{slot}.db"


def _read_meta(path: Path) -> dict:
    """打开存档 db，读出展示用的元信息。"""
    meta = {"username": "", "dog_name": "", "days": 0, "paw": 0}
    try:
        conn = sqlite3.connect(str(path))
        conn.row_factory = sqlite3.Row
        try:
            row = conn.execute("SELECT value FROM settings WHERE key='username'").fetchone()
            if row:
                meta["username"] = row[0]
            row = conn.execute("SELECT value FROM settings WHERE key='dog_name'").fetchone()
            if row:
                meta["dog_name"] = row[0]
            row = conn.execute("SELECT paw_points, dog_name FROM dog_status WHERE id=1").fetchone()
            if row:
                meta["paw"] = row[0] or 0
                if not meta["dog_name"]:
                    meta["dog_name"] = row[1]
            row = conn.execute("SELECT COUNT(DISTINCT date) FROM diary").fetchone()
            if row:
                meta["days"] = row[0]
        except Exception:
            pass
        conn.close()
    except Exception:
        pass
    return meta


def list_slots(num_slots: int = 3) -> list[dict]:
    """返回各槽位信息：{slot, exists, saved_at, username, dog_name, days, paw}。"""
    slots = []
    for slot in range(1, num_slots + 1):
        p = _slot_path(slot)
        info = {"slot": slot, "exists": p.exists(), "saved_at": None,
                "username": "", "dog_name": "", "days": 0, "paw": 0}
        if p.exists():
            info["saved_at"] = datetime.fromtimestamp(
                p.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
            info.update(_read_meta(p))
        slots.append(info)
    return slots


def save_to_slot(slot: int) -> bool:
    try:
        shutil.copy2(str(_db_path()), str(_slot_path(slot)))
        return True
    except Exception:
        return False


def load_from_slot(slot: int) -> bool:
    try:
        shutil.copy2(str(_slot_path(slot)), str(_db_path()))
        return True
    except Exception:
        return False


def delete_slot(slot: int) -> bool:
    try:
        p = _slot_path(slot)
        if p.exists():
            p.unlink()
        return True
    except Exception:
        return False
