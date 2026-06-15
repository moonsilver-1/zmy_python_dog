"""养成引擎 —— 让小狗真正有「生命感」。

互动会改变小狗的五项数值（亲密度 / 快乐 / 饱食 / 体力 / 清洁），
数值会随时间慢慢衰减，并决定小狗当前的状态表情。
不打分、不评判，只是让陪伴变得「看得见」。
"""

from datetime import datetime
from .database import get_dog_status, update_dog_status


# 五项数值的字段名
STAT_FIELDS = ("intimacy", "happiness", "hunger", "energy", "cleanliness")

# 每个互动动作对各数值的影响（paw = 获得的爪爪积分）
ACTION_EFFECTS = {
    "摸摸小狗":    dict(happiness=8,  intimacy=3, energy=1,  paw=2),
    "喂小狗":      dict(hunger=22,    happiness=5, cleanliness=-3, paw=2),
    "带小狗散步":  dict(happiness=10, intimacy=4, energy=-12, hunger=-8, paw=3),
    "和小狗聊天":  dict(intimacy=6,   happiness=3, paw=2),
    "让小狗睡觉":  dict(energy=25,    happiness=2, paw=1),
    "给小狗洗澡":  dict(cleanliness=30, happiness=3, energy=-2, paw=2),
}

# 互动按钮文案 → emoji（与 dog_engine 的 DOG_ACTION_EMOJI 保持一致 + 新增洗澡）
ACTION_EMOJI = {
    "摸摸小狗": "🤗",
    "喂小狗": "🍖",
    "带小狗散步": "🚶",
    "和小狗聊天": "💬",
    "让小狗睡觉": "💤",
    "给小狗洗澡": "🛁",
}

# 每小时衰减速率（亲密度几乎不衰减，是长期感情）
_HOURLY_DECAY = {
    "hunger": -1.5,
    "energy": -1.0,
    "happiness": -0.8,
    "cleanliness": -0.6,
}

MIN_DECAY_SECONDS = 60  # 至少间隔 1 分钟才算衰减，避免频繁写库


def _clamp(v) -> int:
    return max(0, min(100, int(round(v))))


def compute_state(stats: dict) -> str:
    """根据数值推断小狗状态：happy / worried / sleepy / calm。"""
    happiness = stats.get("happiness", 70)
    hunger = stats.get("hunger", 60)
    energy = stats.get("energy", 70)
    if happiness < 30 or hunger < 25:
        return "worried"
    if energy < 28:
        return "sleepy"
    if happiness >= 68 and hunger >= 40:
        return "happy"
    return "calm"


def apply_decay() -> dict:
    """按距离上次衰减的时间差扣减小狗数值，返回更新后的 stats（含 state）。"""
    stats = get_dog_status()
    now = datetime.now()
    last = stats.get("last_decay_at")

    if not last:
        # 首次：只登记时间，不衰减
        update_dog_status(last_decay_at=now.isoformat())
        stats["state"] = compute_state(stats)
        return stats

    try:
        last_dt = datetime.fromisoformat(last)
        hours = max(0.0, (now - last_dt).total_seconds() / 3600.0)
    except Exception:
        hours = 0.0

    if hours * 3600 < MIN_DECAY_SECONDS:
        stats["state"] = compute_state(stats)
        return stats

    new = {}
    for field, rate in _HOURLY_DECAY.items():
        new[field] = _clamp(stats.get(field, 70) + rate * hours)

    new["state"] = compute_state({**stats, **new})
    new["last_decay_at"] = now.isoformat()
    update_dog_status(**new)
    return {**stats, **new}


def apply_decay_hours(hours: float) -> dict | None:
    """按指定游戏小时数衰减小狗数值（供游戏时钟驱动）。

    hours <= 0 时不衰减。返回更新后的 stats，或 None 表示未衰减。
    """
    if hours <= 0:
        return None
    stats = get_dog_status()
    new = {}
    for field, rate in _HOURLY_DECAY.items():
        new[field] = _clamp(stats.get(field, 70) + rate * hours)
    new["state"] = compute_state({**stats, **new})
    new["last_decay_at"] = datetime.now().isoformat()
    update_dog_status(**new)
    return {**stats, **new}


def apply_action(action_name: str) -> dict:
    """执行一个互动动作，更新数值并返回反馈信息。

    返回:
        stats:      更新后的完整数值 dict
        deltas:     {字段: 真实变化量}  （考虑 clamp 后的实际增减）
        paw_gained: 本动作获得的爪爪积分
        state:      新状态
        hint:       数值过低时小狗的一句温柔提醒（可能为 None）
    """
    effect = ACTION_EFFECTS.get(action_name)
    stats = get_dog_status()

    if effect is None:
        stats["state"] = compute_state(stats)
        return {"stats": stats, "deltas": {}, "paw_gained": 0,
                "state": stats["state"], "hint": None}

    deltas = {}
    paw_gained = 0
    for field, delta in effect.items():
        if field == "paw":
            paw_gained = delta
            continue
        cur = stats.get(field, 70)
        new_val = _clamp(cur + delta)
        deltas[field] = new_val - cur
        stats[field] = new_val

    stats["paw_points"] = stats.get("paw_points", 0) + paw_gained
    stats["state"] = compute_state(stats)
    stats["last_decay_at"] = datetime.now().isoformat()

    write = {k: v for k, v in stats.items() if k not in ("id", "updated_at")}
    update_dog_status(**write)

    return {
        "stats": stats,
        "deltas": deltas,
        "paw_gained": paw_gained,
        "state": stats["state"],
        "hint": _low_stat_hint(stats),
    }


def _low_stat_hint(stats: dict) -> str | None:
    """某项数值过低时，小狗用一句话轻轻提醒。"""
    if stats.get("hunger", 100) < 25:
        return "（小狗肚子咕咕叫啦，要不要喂喂它？🍖）"
    if stats.get("energy", 100) < 25:
        return "（小狗看起来好累，让它睡一会儿吧 💤）"
    if stats.get("cleanliness", 100) < 25:
        return "（小狗身上脏脏的，洗个澡会更开心哦 🛁）"
    if stats.get("happiness", 100) < 25:
        return "（小狗有点闷闷的，摸摸它或带它散散步吧 🤗）"
    return None


def apply_diary_influence(mood_score: int, energy_score: int) -> dict:
    """写日记时，主人的心情联动小狗数值。

    每次记录都让亲密度 +2；心情好小狗也跟着开心，心情差小狗也会受一点影响。
    """
    stats = get_dog_status()
    happy_delta = (mood_score - 50) // 5 + 4
    energy_delta = (energy_score - 60) // 6
    new = {
        "happiness": _clamp(stats.get("happiness", 70) + happy_delta),
        "intimacy": _clamp(stats.get("intimacy", 50) + 2),
        "energy": _clamp(stats.get("energy", 70) + energy_delta),
    }
    new["state"] = compute_state({**stats, **new})
    update_dog_status(**new)
    return {**stats, **new}


# ── 数值 → 中文标签 + emoji，供进度条展示 ─────────────────────
STAT_LABELS = {
    "intimacy":   ("亲密度", "💗"),
    "happiness":  ("快乐值", "😊"),
    "hunger":     ("饱食度", "🍖"),
    "energy":     ("体力值", "⚡"),
    "cleanliness":("清洁度", "🛁"),
}


def stat_level_text(stats: dict) -> str:
    """把五项数值汇总成一句话（小狗页底部小提示用）。"""
    state = stats.get("state", compute_state(stats))
    mood_word = {
        "happy": "心情超好", "calm": "很平静", "worried": "有点挂念你", "sleepy": "困绵绵的",
    }.get(state, "很平静")
    return f"小狗现在{mood_word}，爪爪积分已经攒到 {stats.get('paw_points', 0)} 啦 🐾"


# ── 亲密度 → 关系等级 ───────────────────────────────────────
RELATIONSHIP_LEVELS = [
    (0,  "刚相遇",   "🌱"),
    (20, "渐渐熟悉", "🌿"),
    (40, "好朋友",   "😊"),
    (60, "亲密伙伴", "💗"),
    (80, "家人",     "💞"),
]


def relationship_level(intimacy: int) -> tuple[str, str]:
    """根据亲密度返回 (关系名, emoji)。"""
    name, emoji = RELATIONSHIP_LEVELS[0][1], RELATIONSHIP_LEVELS[0][2]
    for threshold, n, e in RELATIONSHIP_LEVELS:
        if intimacy >= threshold:
            name, emoji = n, e
    return name, emoji
