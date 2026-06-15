"""数据库模块 —— SQLite 本地存档。

封装 diary、dog_status、settings 三张表的 CRUD。
数据库文件默认位于项目根 data/moodpaws.db。
"""

import sqlite3
import json
import shutil
from datetime import datetime, date
from pathlib import Path
from typing import Optional, Any


# ── 路径工具 ────────────────────────────────────────────────

def _project_root() -> Path:
    """项目根目录（包含 data/ 和 assets/ 的目录）。"""
    # src/moodpaws/database.py → ../../..
    return Path(__file__).resolve().parent.parent.parent


def _db_path() -> Path:
    p = _project_root() / "data" / "moodpaws.db"
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def _ensure_data_dir():
    """确保 data 和 assets 目录存在。"""
    root = _project_root()
    for d in ["data", "assets/dogs", "assets/icons", "assets/backgrounds"]:
        (root / d).mkdir(parents=True, exist_ok=True)


# ── 连接管理 ────────────────────────────────────────────────

def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(str(_db_path()))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """初始化数据库，创建所有表。"""
    _ensure_data_dir()
    conn = _connect()
    try:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS diary (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                date        TEXT    NOT NULL,
                time_period TEXT    NOT NULL,
                mood        TEXT    NOT NULL,
                sub_moods   TEXT    DEFAULT '',
                events      TEXT    DEFAULT '',
                diary_text  TEXT    DEFAULT '',
                mood_score  INTEGER DEFAULT 50,
                stress_score INTEGER DEFAULT 30,
                energy_score INTEGER DEFAULT 60,
                dog_reply   TEXT    DEFAULT '',
                photo_path  TEXT    DEFAULT '',
                created_at  TEXT    NOT NULL
            );

            CREATE TABLE IF NOT EXISTS dog_status (
                id          INTEGER PRIMARY KEY CHECK (id = 1),
                dog_name    TEXT    DEFAULT 'Moon',
                state       TEXT    DEFAULT 'calm',
                intimacy    INTEGER DEFAULT 50,
                happiness   INTEGER DEFAULT 70,
                hunger      INTEGER DEFAULT 60,
                energy      INTEGER DEFAULT 70,
                cleanliness INTEGER DEFAULT 80,
                paw_points  INTEGER DEFAULT 0,
                last_decay_at TEXT,
                updated_at  TEXT    NOT NULL
            );

            CREATE TABLE IF NOT EXISTS settings (
                key   TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS achievements (
                key         TEXT PRIMARY KEY,
                unlocked_at TEXT NOT NULL
            );
        """)
        _migrate(conn)
        # 默认小狗
        row = conn.execute("SELECT COUNT(*) FROM dog_status").fetchone()
        if row[0] == 0:
            conn.execute("""
                INSERT INTO dog_status (id, dog_name, state, intimacy, happiness,
                                        hunger, energy, cleanliness, paw_points, updated_at)
                VALUES (1, 'Moon', 'calm', 50, 70, 60, 70, 80, 0, ?)
            """, (datetime.now().isoformat(),))
        # 默认设置
        defaults = {
            "username": "用户",
            "dog_name": "Moon",
            "theme_mode": "auto",
            "sleep_reminder": "true",
            "sleep_reminder_time": "22:30",
        }
        for k, v in defaults.items():
            conn.execute(
                "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v)
            )
        conn.commit()
    finally:
        conn.close()


def _migrate(conn: sqlite3.Connection):
    """为旧版本数据库补字段/补表（重复执行安全，列已存在时静默跳过）。"""
    def _add_column(table: str, col_def: str):
        try:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {col_def}")
        except sqlite3.OperationalError:
            pass  # 列已存在

    _add_column("diary", "photo_path TEXT DEFAULT ''")
    _add_column("dog_status", "last_decay_at TEXT")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS achievements (
            key         TEXT PRIMARY KEY,
            unlocked_at TEXT NOT NULL
        )
    """)
    conn.commit()


# ── 成就 ────────────────────────────────────────────────────

def unlock_achievement(key: str) -> bool:
    """解锁一个成就。返回 True 表示新解锁，False 表示早就解锁过。"""
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT key FROM achievements WHERE key=?", (key,)
        ).fetchone()
        if row:
            return False
        conn.execute(
            "INSERT INTO achievements (key, unlocked_at) VALUES (?, ?)",
            (key, datetime.now().isoformat()),
        )
        conn.commit()
        return True
    finally:
        conn.close()


def is_achievement_unlocked(key: str) -> bool:
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT key FROM achievements WHERE key=?", (key,)
        ).fetchone()
        return row is not None
    finally:
        conn.close()


def get_unlocked_achievements() -> list[str]:
    conn = _connect()
    try:
        rows = conn.execute("SELECT key FROM achievements").fetchall()
        return [r[0] for r in rows]
    finally:
        conn.close()


def get_unlocked_achievements_with_time() -> dict:
    """返回 {成就key: 解锁时间iso字符串}。"""
    conn = _connect()
    try:
        rows = conn.execute("SELECT key, unlocked_at FROM achievements").fetchall()
        return {r[0]: r[1] for r in rows}
    finally:
        conn.close()


# ── diary CRUD ──────────────────────────────────────────────

def save_diary(
    date_str: str,
    time_period: str,
    mood: str,
    sub_moods: list[str],
    events: list[str],
    diary_text: str,
    mood_score: int,
    stress_score: int,
    energy_score: int,
    dog_reply: str,
    photo_path: str = "",
) -> int:
    """保存一条日记，返回 id。"""
    conn = _connect()
    try:
        cur = conn.execute("""
            INSERT INTO diary (date, time_period, mood, sub_moods, events,
                               diary_text, mood_score, stress_score,
                               energy_score, dog_reply, photo_path, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            date_str, time_period, mood,
            json.dumps(sub_moods, ensure_ascii=False),
            json.dumps(events, ensure_ascii=False),
            diary_text, mood_score, stress_score, energy_score, dog_reply,
            photo_path, datetime.now().isoformat(),
        ))
        conn.commit()
        return cur.lastrowid  # type: ignore
    finally:
        conn.close()


def update_diary(
    diary_id: int,
    mood: str,
    sub_moods: list[str],
    events: list[str],
    diary_text: str,
    mood_score: int,
    stress_score: int,
    energy_score: int,
    dog_reply: str,
    time_period: str,
    photo_path: str = "",
):
    """更新一条已有日记。"""
    conn = _connect()
    try:
        conn.execute("""
            UPDATE diary SET mood=?, sub_moods=?, events=?, diary_text=?,
                             mood_score=?, stress_score=?, energy_score=?,
                             dog_reply=?, time_period=?, photo_path=?
            WHERE id=?
        """, (
            mood,
            json.dumps(sub_moods, ensure_ascii=False),
            json.dumps(events, ensure_ascii=False),
            diary_text, mood_score, stress_score, energy_score, dog_reply,
            time_period, photo_path, diary_id,
        ))
        conn.commit()
    finally:
        conn.close()


def get_today_diary(date_str: str) -> Optional[dict]:
    """获取指定日期的日记（取最新一条）。"""
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT * FROM diary WHERE date=? ORDER BY id DESC LIMIT 1",
            (date_str,),
        ).fetchone()
        if row is None:
            return None
        return _row_to_diary(row)
    finally:
        conn.close()


def get_all_diaries(
    mood_filter: str | None = None,
    keyword: str | None = None,
    limit: int = 500,
) -> list[dict]:
    """按日期倒序获取日记列表，支持心情筛选和关键词搜索。"""
    conn = _connect()
    try:
        sql = "SELECT * FROM diary WHERE 1=1"
        params: list[Any] = []
        if mood_filter:
            sql += " AND mood=?"
            params.append(mood_filter)
        if keyword:
            sql += " AND (diary_text LIKE ? OR events LIKE ?)"
            params.append(f"%{keyword}%")
            params.append(f"%{keyword}%")
        sql += " ORDER BY date DESC, id DESC LIMIT ?"
        params.append(limit)
        rows = conn.execute(sql, params).fetchall()
        return [_row_to_diary(r) for r in rows]
    finally:
        conn.close()


def get_diary_by_id(diary_id: int) -> Optional[dict]:
    """根据 id 获取单条日记。"""
    conn = _connect()
    try:
        row = conn.execute("SELECT * FROM diary WHERE id=?", (diary_id,)).fetchone()
        if row is None:
            return None
        return _row_to_diary(row)
    finally:
        conn.close()


def delete_diary(diary_id: int):
    """删除单条日记。"""
    conn = _connect()
    try:
        conn.execute("DELETE FROM diary WHERE id=?", (diary_id,))
        conn.commit()
    finally:
        conn.close()


def _row_to_diary(row: sqlite3.Row) -> dict:
    """把 Row 转为字典，解析 JSON 字段。"""
    d = dict(row)
    d["sub_moods"] = json.loads(d.get("sub_moods") or "[]")
    d["events"] = json.loads(d.get("events") or "[]")
    return d


# ── diary 统计查询 ──────────────────────────────────────────

def get_diaries_since(days: int) -> list[dict]:
    """获取最近 N 天的日记。"""
    from datetime import timedelta
    since = (date.today() - timedelta(days=days)).isoformat()
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT * FROM diary WHERE date >= ? ORDER BY date ASC",
            (since,),
        ).fetchall()
        return [_row_to_diary(r) for r in rows]
    finally:
        conn.close()


def get_diaries_in_month(year: int, month: int) -> list[dict]:
    """获取指定年月的日记。"""
    prefix = f"{year}-{month:02d}"
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT * FROM diary WHERE date LIKE ? ORDER BY date ASC",
            (f"{prefix}%",),
        ).fetchall()
        return [_row_to_diary(r) for r in rows]
    finally:
        conn.close()


def get_total_diary_count() -> int:
    conn = _connect()
    try:
        row = conn.execute("SELECT COUNT(*) FROM diary").fetchone()
        return row[0]
    finally:
        conn.close()


def get_consecutive_days() -> int:
    """连续记录天数。"""
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT DISTINCT date FROM diary ORDER BY date DESC"
        ).fetchall()
        if not rows:
            return 0
        dates = [row[0] for row in rows]
        from datetime import datetime as _dt, timedelta as _td
        today = date.today()
        count = 0
        current = today
        for d_str in dates:
            d = _dt.strptime(d_str, "%Y-%m-%d").date()
            if d == current:
                count += 1
                current -= _td(days=1)
            elif d < current:
                break
        return count
    finally:
        conn.close()


# ── dog_status CRUD ─────────────────────────────────────────

def get_dog_status() -> dict:
    """获取小狗状态。"""
    conn = _connect()
    try:
        row = conn.execute("SELECT * FROM dog_status WHERE id=1").fetchone()
        if row is None:
            return {}
        return dict(row)
    finally:
        conn.close()


def update_dog_status(**kwargs):
    """更新小狗状态字段。"""
    if not kwargs:
        return
    conn = _connect()
    try:
        sets = ", ".join(f"{k}=?" for k in kwargs)
        vals = list(kwargs.values())
        vals.append(datetime.now().isoformat())
        conn.execute(
            f"UPDATE dog_status SET {sets}, updated_at=? WHERE id=1",
            vals,
        )
        conn.commit()
    finally:
        conn.close()


# ── settings CRUD ───────────────────────────────────────────

def get_setting(key: str, default: str = "") -> str:
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT value FROM settings WHERE key=?", (key,)
        ).fetchone()
        return row[0] if row else default
    finally:
        conn.close()


def set_setting(key: str, value: str):
    conn = _connect()
    try:
        conn.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
            (key, value),
        )
        conn.commit()
    finally:
        conn.close()


def get_all_settings() -> dict[str, str]:
    conn = _connect()
    try:
        rows = conn.execute("SELECT key, value FROM settings").fetchall()
        return {r[0]: r[1] for r in rows}
    finally:
        conn.close()


# ── 导入/导出/清空 ──────────────────────────────────────────

def export_database(dest_path: str) -> bool:
    """导出数据库到指定路径。"""
    try:
        shutil.copy2(str(_db_path()), dest_path)
        return True
    except Exception:
        return False


def import_database(src_path: str) -> bool:
    """从指定路径导入数据库。"""
    try:
        shutil.copy2(src_path, str(_db_path()))
        return True
    except Exception:
        return False


def clear_all_data() -> bool:
    """清空所有数据。"""
    try:
        conn = _connect()
        conn.execute("DELETE FROM diary")
        conn.execute("DELETE FROM achievements")
        conn.execute(
            "UPDATE dog_status SET intimacy=50, happiness=70, hunger=60, "
            "energy=70, cleanliness=80, paw_points=0, state='calm', "
            "updated_at=?",
            (datetime.now().isoformat(),),
        )
        conn.commit()
        conn.close()
        return True
    except Exception:
        return False
