"""小狗回应引擎 —— 根据心情、事件、时间、日记文本生成小狗互动回应。

不使用任何评分系统，小狗无条件陪伴。
"""

import random
from collections import Counter

from .mood_library import get_mood
from .event_library import get_event
from .theme import get_time_period


# ── 时间问候语 ──────────────────────────────────────────────

_TIME_GREETINGS = {
    "morning": [
        "清晨的小狗伸了个懒腰：",
        "早安呀{name}！小狗抖了抖耳朵：",
        "阳光从窗户洒进来，小狗打了个小哈欠：",
    ],
    "daytime": [
        "{name}，小狗在窗边摇了摇尾巴：",
        "白天的小狗精神满满，想陪{name}：",
        "窗外的光很亮，小狗眯了眯眼：",
    ],
    "dusk": [
        "傍晚的光很软，小狗趴在{name}旁边：",
        "天色慢慢变暖，小狗挪到{name}脚边：",
        "黄昏时分，小狗安静地等{name}回来：",
    ],
    "night": [
        "{name}，小狗把小夜灯打开了：",
        "安静的夜晚，小狗趴在{name}旁边：",
        "星星出来了，小狗打着哈欠陪{name}：",
    ],
}

_NIGHT_REMINDERS = [
    "{name}今天也辛苦啦，写完日记就早点休息吧。",
    "已经很晚了，小狗想提醒{name}该睡觉了。",
    "夜深了，小狗帮{name}盖好了毯子。",
]


def _infer_state(mood_name: str, sub_moods: list[str], event_names: list[str]) -> str:
    """根据心情和事件推断小狗的视觉状态（happy/worried/calm/sleepy）。"""
    get_mood(mood_name)
    # 如果主人心情不好，小狗会担心
    negative_moods = {"难过", "焦虑", "委屈", "愤怒", "孤独", "破防", "烦躁", "失落", "害怕", "沮丧", "有压力"}
    if mood_name in negative_moods:
        return "worried"
    if mood_name in {"疲惫", "想休息"}:
        return "sleepy"
    # 压力类事件多则担心
    stress_events = {"DDL临近", "考试没复习完", "代码跑不通", "事情堆在一起", "被催进度"}
    if any(e in stress_events for e in event_names):
        return "worried"
    if mood_name in {"开心", "惊喜", "兴奋", "自豪", "治愈", "被鼓励"}:
        return "happy"
    return "calm"


# ── 核心：生成小狗回应 ──────────────────────────────────────

def generate_reply(
    mood_name: str,
    sub_moods: list[str],
    event_names: list[str],
    diary_text: str,
    period: str | None = None,
    username: str = "",
) -> dict:
    """生成小狗回应。

    返回 dict:
        dog_reply: str   完整回应文本
        dog_state: str   happy / worried / sleepy / calm
    """
    if period is None:
        period = get_time_period()

    # 称呼用：有名字就用名字，否则空
    nick = f" {username}" if username else ""

    # 推断小狗状态
    dog_state = _infer_state(mood_name, sub_moods, event_names)

    # ── 组装回应文本 ────────────────────────────────────
    parts: list[str] = []

    # 1. 时间问候
    time_greet = random.choice(_TIME_GREETINGS.get(period, _TIME_GREETINGS["daytime"]))
    parts.append(time_greet.format(name=username))

    # 2. 心情回应
    main_mood = get_mood(mood_name)
    mood_reply = main_mood.pick_reply()
    parts.append(mood_reply)

    # 2.5 小狗的记忆 —— 引用最近几天的日记，让陪伴有连续性
    mem = _memory_line(username)
    if mem:
        parts.append(mem)

    # 3. 事件回应（选 1-2 条）
    event_replies: list[str] = []
    for en in event_names:
        ev = get_event(en)
        event_replies.append(ev.pick_reply())
    if event_replies:
        picked = random.sample(event_replies, min(2, len(event_replies)))
        parts.extend(picked)

    # 4. 日记文本回应
    if diary_text and len(diary_text.strip()) > 5:
        diary_replies = [
            f"谢谢{nick}把今天的故事写下来，小狗认真读了。",
            f"小狗看了{nick}的日记，觉得你今天真的很努力。",
            "日记里的小事都被小狗记住了。",
        ]
        parts.append(random.choice(diary_replies))

    # 5. 夜晚提醒
    if period == "night":
        parts.append(random.choice(_NIGHT_REMINDERS).format(name=username))

    dog_reply = "\n".join(parts)

    return {
        "dog_reply": dog_reply,
        "dog_state": dog_state,
    }


# ── 小狗的记忆 ────────────────────────────────────────────

def _memory_line(username: str) -> str | None:
    """翻看最近几天的日记，生成一句「小狗记得你」的话。"""
    from .database import get_diaries_since
    from datetime import date as _date
    try:
        recent = get_diaries_since(7)
    except Exception:
        return None
    today = _date.today().isoformat()
    past = [r for r in recent if r.get("date") and r["date"] < today]
    if not past:
        return None
    past_recent = past[-3:]
    moods = [r["mood"] for r in past_recent if r.get("mood")]
    if not moods:
        return None
    nick = username or "你"
    c = Counter(moods)
    top_mood, top_n = c.most_common(1)[0]
    if top_n >= 2:
        return random.choice([
            f"小狗记得这几天{nick}好像常常{top_mood}，今天有没有好一点点？",
            f"最近{top_mood}来过好几次，小狗都偷偷记在小本子上了。",
            f"小狗翻了翻这几天的日记，发现{nick}好像常常{top_mood}，想轻轻抱抱你。",
        ])
    return random.choice([
        f"小狗还记得上次{nick}{moods[-1]}的样子呢。",
        f"上次写日记时{nick}的心情是{moods[-1]}，小狗一直记着哦。",
    ])


# ── 小狗互动操作（纯文字回应，不改变任何数值）─────────────

def dog_action_pet(username: str = "") -> str:
    """摸摸小狗。"""
    nick = f"{username}，" if username else ""
    return random.choice([
        f"{nick}小狗开心地蹭了蹭你的手心。",
        "小狗眯起了眼睛，尾巴摇得很欢。",
        "小狗翻了个肚皮让你摸摸。",
        "小狗把脑袋拱到你手心里，暖暖的。",
    ])


def dog_action_feed(username: str = "") -> str:
    """喂小狗。"""
    nick = f"{username}，" if username else ""
    return random.choice([
        f"{nick}小狗认真吃完了饭，尾巴轻轻摇了摇。",
        "小狗把碗舔得干干净净，满意地打了个嗝。",
        f"{nick}谢谢你喂我，小狗叼着碗跑了一圈。",
    ])


def dog_action_walk(username: str = "") -> str:
    """带小狗散步。"""
    nick = f"{username}，" if username else ""
    return random.choice([
        f"{nick}小狗一路小跑，像一朵会摇尾巴的云。",
        "散步的时候小狗发现了好多有趣的味道。",
        f"{nick}和你一起散步，小狗跑跑停停，最后赖在地上不想走了。",
        "风吹过来的时候，小狗停下来闻了闻空气。",
    ])


def dog_action_chat(username: str = "") -> str:
    """和小狗聊天。"""
    nick = f"{username}，" if username else ""
    return random.choice([
        f"{nick}小狗虽然听不懂全部，但它一直认真看着你。",
        "小狗歪着头听你说话，偶尔嗯一声表示赞同。",
        f"{nick}和你聊完天，好像心里轻了一点。",
        "小狗把爪子搭在你手上，好像在说：我在听。",
    ])


def dog_action_sleep(username: str = "") -> str:
    """让小狗睡觉。"""
    return random.choice([
        "小狗窝成一团睡着了，梦里也在摇尾巴。",
        "小狗打了个大大的哈欠，很快就进入了梦乡。",
        "小狗把鼻子埋进毯子里，安心地闭上了眼睛。",
    ])


def dog_action_bath(username: str = "") -> str:
    """给小狗洗澡。"""
    nick = f"{username}，" if username else ""
    return random.choice([
        f"{nick}小狗乖乖地让你搓泡泡，尾巴还在偷偷摇。",
        "小狗抖了抖毛，水珠飞得到处都是！",
        "洗完澡的小狗蓬蓬的，像一朵会摇尾巴的小云。",
        f"{nick}小狗被你包进大毛巾里，暖呼呼的不想出来。",
    ])


# 所有互动操作映射
DOG_ACTIONS = {
    "摸摸小狗": dog_action_pet,
    "喂小狗": dog_action_feed,
    "带小狗散步": dog_action_walk,
    "和小狗聊天": dog_action_chat,
    "让小狗睡觉": dog_action_sleep,
    "给小狗洗澡": dog_action_bath,
}

# 互动按钮对应的 emoji
DOG_ACTION_EMOJI = {
    "摸摸小狗": "🤗",
    "喂小狗": "🍖",
    "带小狗散步": "🚶",
    "和小狗聊天": "💬",
    "让小狗睡觉": "💤",
    "给小狗洗澡": "🛁",
}
