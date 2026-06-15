"""成就系统 —— 给坚持记录和陪伴的小奖励。

每个成就是一个可爱的徽章，解锁时会弹庆祝粒子。
所有判定基于已记录的数据 + 小狗数值 + 互动计数。
"""

from .database import (
    get_total_diary_count, get_consecutive_days, get_all_diaries,
    get_dog_status, get_unlocked_achievements,
    unlock_achievement, get_setting, set_setting,
)


# (key, emoji, 中文名, 描述) —— 徽章墙按此顺序展示
ACHIEVEMENTS = [
    ("first_diary",  "🌱", "初次相遇",     "写下第一篇心情日记"),
    ("streak_3",     "🔥", "三日之约",     "连续记录 3 天"),
    ("streak_7",     "🌟", "一周陪伴",     "连续记录满 7 天"),
    ("streak_30",    "🌙", "满月之约",     "连续记录满 30 天"),
    ("total_50",     "📔", "半百日记",     "累计记录 50 天"),
    ("total_100",    "💯", "百日筑梦",     "累计记录满 100 天"),
    ("intimacy_80",  "💗", "小狗的好朋友", "小狗亲密度达到 80"),
    ("intimacy_100", "💞", "灵魂伴侣",     "小狗亲密度拉满 100"),
    ("words_2000",   "✍️", "悄悄话",       "累计写下 2000 字"),
    ("words_5000",   "📝", "倾诉者",       "累计写下 5000 字"),
    ("night_owl",    "🦉", "夜猫子",       "在夜晚记录满 10 次"),
    ("early_bird",   "🌅", "早起的小狗",   "在清晨记录满 10 次"),
    ("paw_100",      "🐾", "爪爪收藏家",   "攒满 100 爪爪积分"),
    ("bath_done",    "🛁", "小狗伺候官",   "给小狗洗过一次澡"),
    ("chat_10",      "💬", "话痨搭档",     "和小狗聊过 10 次天"),
    ("walk_5",       "🚶", "散步搭子",     "带小狗散步 5 次"),
]

# 互动动作中文名 → 计数 key
_ACTION_KEY = {
    "摸摸小狗": "pet", "喂小狗": "feed", "带小狗散步": "walk",
    "和小狗聊天": "chat", "让小狗睡觉": "sleep", "给小狗洗澡": "bath",
}


def _get_int(key: str) -> int:
    try:
        return int(get_setting(key, "0"))
    except Exception:
        return 0


def _set_int(key: str, val: int):
    set_setting(key, str(val))


def record_action(action_name: str):
    """记录一次互动（用于互动类成就计数）。"""
    k = _ACTION_KEY.get(action_name)
    if not k:
        return
    key = "action_" + k
    _set_int(key, _get_int(key) + 1)


def build_context() -> dict:
    """从数据库现拉成就判定需要的全部数据。"""
    diaries = get_all_diaries(limit=100000)
    stats = get_dog_status()
    total_chars = sum(len(r.get("diary_text", "") or "") for r in diaries)
    night = sum(1 for r in diaries if r.get("time_period") == "night")
    morning = sum(1 for r in diaries if r.get("time_period") == "morning")
    return {
        "total": len(diaries),
        "consecutive": get_consecutive_days(),
        "total_chars": total_chars,
        "night_count": night,
        "morning_count": morning,
        "intimacy": stats.get("intimacy", 50),
        "paw_points": stats.get("paw_points", 0),
        "action_chat": _get_int("action_chat"),
        "action_walk": _get_int("action_walk"),
        "action_bath": _get_int("action_bath"),
    }


def _check(key: str, c: dict) -> bool:
    return {
        "first_diary":  c["total"] >= 1,
        "streak_3":     c["consecutive"] >= 3,
        "streak_7":     c["consecutive"] >= 7,
        "streak_30":    c["consecutive"] >= 30,
        "total_50":     c["total"] >= 50,
        "total_100":    c["total"] >= 100,
        "intimacy_80":  c["intimacy"] >= 80,
        "intimacy_100": c["intimacy"] >= 100,
        "words_2000":   c["total_chars"] >= 2000,
        "words_5000":   c["total_chars"] >= 5000,
        "night_owl":    c["night_count"] >= 10,
        "early_bird":   c["morning_count"] >= 10,
        "paw_100":      c["paw_points"] >= 100,
        "bath_done":    c["action_bath"] >= 1,
        "chat_10":      c["action_chat"] >= 10,
        "walk_5":       c["action_walk"] >= 5,
    }.get(key, False)


def check_new_unlocks() -> list[tuple]:
    """检查所有未解锁成就，返回本次新解锁的 [(key, emoji, name, desc), ...]。"""
    ctx = build_context()
    unlocked = set(get_unlocked_achievements())
    newly = []
    for key, emoji, name, desc in ACHIEVEMENTS:
        if key in unlocked:
            continue
        if _check(key, ctx) and unlock_achievement(key):
            newly.append((key, emoji, name, desc))
    return newly


def achievement_info(key: str):
    """根据 key 返回 (emoji, name, desc)，找不到返回占位。"""
    for k, emoji, name, desc in ACHIEVEMENTS:
        if k == key:
            return emoji, name, desc
    return "🔒", "未知成就", ""
