"""统计图表 —— 温柔风格的 matplotlib 图表。

图表背景透明，配色柔和，与卡片自然融合。
"""

import os
import tempfile
from datetime import datetime
from collections import Counter
from typing import Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

from .database import get_diaries_since, get_diaries_in_month


# ── 中文字体 ────────────────────────────────────────────────
def _setup_chinese_font():
    for fname in ["Microsoft YaHei", "Microsoft YaHei UI", "SimHei",
                   "PingFang SC", "Noto Sans CJK SC"]:
        try:
            fp = fm.findfont(fname, fallback_to_default=False)
            if fp and "last-resort" not in fp.lower():
                plt.rcParams["font.sans-serif"] = [fname]
                plt.rcParams["axes.unicode_minus"] = False
                return fname
        except Exception:
            continue
    plt.rcParams["axes.unicode_minus"] = False
    return None

_setup_chinese_font()

# 全局柔化：去掉顶部和右侧轴线，网格淡（蜂蜜奶油暖色）
plt.rcParams.update({
    "axes.edgecolor": "#E5DAC6",
    "axes.linewidth": 0.8,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "xtick.color": "#8A7860",
    "ytick.color": "#8A7860",
})

# ── 柔和暖色配色（蜂蜜奶油家族）────────────────────────────
_PASTEL = [
    "#E89B4C", "#F2B873", "#E0845C", "#F4CE8E", "#D9A86C",
    "#EAB07A", "#F6C992", "#CFA15F", "#E6A06A", "#F0D29A",
]
_TXT = "#4A3B2A"
_GRID = "#F0E6D4"


def _save(fig, filename: str) -> str:
    tmp = tempfile.gettempdir()
    path = os.path.join(tmp, f"moodpaws_{filename}")
    # 透明背景，让卡片颜色透出来
    fig.savefig(path, dpi=140, bbox_inches="tight", transparent=True)
    plt.close(fig)
    return path


def _style_axes(ax):
    """统一样式：去掉上/右框线，淡网格。"""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#E5DAC6")
    ax.spines["bottom"].set_color("#E5DAC6")
    ax.tick_params(colors="#8A7860", labelsize=9)
    ax.grid(True, alpha=0.5, linestyle="--", color=_GRID, linewidth=0.7)
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_color("#8A7860")


# ── 近 7 天心情（彩色圆点时间线）──────────────────────────

def plot_mood_calendar_7days() -> Optional[str]:
    records = get_diaries_since(7)
    if not records:
        return None

    from datetime import timedelta, date as _date
    today = _date.today()
    days, moods = [], []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        days.append(d.strftime("%m/%d"))
        day_mood = ""
        for r in records:
            if r["date"] == d.isoformat():
                day_mood = r["mood"]
                break
        moods.append(day_mood if day_mood else "—")

    fig, ax = plt.subplots(figsize=(5.4, 2.4))
    y_pos = [0.5] * 7

    colors = []
    for m in moods:
        if m == "—":
            colors.append("#EFE3CF")
        else:
            colors.append(_PASTEL[hash(m) % len(_PASTEL)])

    ax.scatter(range(7), y_pos, s=260, c=colors, zorder=3,
               edgecolors="white", linewidths=2.5)

    for i, (day, mood) in enumerate(zip(days, moods)):
        ax.text(i, 0.5, mood, ha="center", va="center", fontsize=8.5,
                fontweight="bold" if mood != "—" else "normal",
                color="#4A3B2A" if mood != "—" else "#C2B49C")
        ax.text(i, 0.12, day, ha="center", va="center", fontsize=8, color="#A89784")

    # 连接淡线
    ax.plot(range(7), y_pos, color="#EFE3CF", linewidth=1.5, zorder=1)

    ax.set_xlim(-0.5, 6.5)
    ax.set_ylim(-0.05, 0.95)
    ax.set_title("近 7 天心情", color=_TXT, pad=8)
    ax.axis("off")
    fig.tight_layout()
    return _save(fig, "mood_7days.png")


# ── 近 30 天记录热力条 ─────────────────────────────────────

def plot_mood_heatmap_30days() -> Optional[str]:
    records = get_diaries_since(30)
    if not records:
        return None

    from datetime import timedelta, date as _date
    today = _date.today()
    recorded = set(r["date"] for r in records)

    days, has_record = [], []
    for i in range(29, -1, -1):
        d = today - timedelta(days=i)
        days.append(d.day)
        has_record.append(1 if d.isoformat() in recorded else 0)

    fig, ax = plt.subplots(figsize=(5.6, 2.0))
    for i, (day, rec) in enumerate(zip(days, has_record)):
        color = "#E89B4C" if rec else "#F0E5D2"
        ax.barh(0, 0.92, left=i, height=0.7, color=color,
                edgecolor="white", linewidth=1.2)
        ax.text(i + 0.46, 0, str(day), ha="center", va="center",
                fontsize=6.5, color="#4A3B2A" if rec else "#C2B49C")

    ax.set_xlim(0, 30)
    ax.set_ylim(-0.4, 0.4)
    ax.set_title("近 30 天记录（橘色 = 有写日记）", color=_TXT, pad=8)
    ax.axis("off")
    fig.tight_layout()
    return _save(fig, "heatmap_30days.png")


# ── 心情分布（水平圆角条）──────────────────────────────────

def plot_mood_distribution_month(year=None, month=None) -> Optional[str]:
    now = datetime.now()
    y, m = year or now.year, month or now.month
    records = get_diaries_in_month(y, m)
    if not records:
        return None

    mood_counts: Counter = Counter()
    for r in records:
        mood_counts[r["mood"]] += 1
        for sm in r.get("sub_moods", []):
            mood_counts[sm] += 1

    top = mood_counts.most_common(12)
    if not top:
        return None

    labels, values = zip(*top)
    colors = [_PASTEL[i % len(_PASTEL)] for i in range(len(labels))]

    fig, ax = plt.subplots(figsize=(5, 3.6))
    bars = ax.barh(labels, values, color=colors, height=0.62,
                   edgecolor="white", linewidth=1.5)
    # 数值标签
    for bar, v in zip(bars, values):
        ax.text(v + 0.15, bar.get_y() + bar.get_height() / 2,
                str(v), va="center", fontsize=9, color="#8A7860")

    ax.set_title(f"{y} 年 {m} 月心情分布", color=_TXT, pad=10)
    ax.invert_yaxis()
    ax.set_xlim(0, max(values) * 1.25)
    _style_axes(ax)
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, fontsize=10)
    fig.tight_layout()
    return _save(fig, "mood_dist.png")


# ── 事件 Top 10 ─────────────────────────────────────────────

def plot_events_top10() -> Optional[str]:
    records = get_diaries_since(90)
    if not records:
        return None

    event_counts: Counter = Counter()
    for r in records:
        for ev in r.get("events", []):
            event_counts[ev] += 1

    top = event_counts.most_common(10)
    if not top:
        return None

    labels, values = zip(*top)
    # 蜂蜜金渐变
    base = ["#E89B4C", "#ECA85F", "#F0B673", "#F3C587", "#F6D49B"]
    colors = [base[i % len(base)] for i in range(len(labels))]

    fig, ax = plt.subplots(figsize=(5, 3.8))
    bars = ax.barh(labels, values, color=colors, height=0.6,
                   edgecolor="white", linewidth=1.5)
    for bar, v in zip(bars, values):
        ax.text(v + 0.1, bar.get_y() + bar.get_height() / 2,
                str(v), va="center", fontsize=9, color="#8A7860")

    ax.set_title("最常出现的事件 Top 10", color=_TXT, pad=10)
    ax.invert_yaxis()
    ax.set_xlim(0, max(values) * 1.25)
    _style_axes(ax)
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, fontsize=10)
    fig.tight_layout()
    return _save(fig, "events_top10.png")


# ── 心情指数 / 压力 / 能量 趋势折线（近 N 天）──────────────

def plot_score_trend(field: str = "mood_score", days: int = 30,
                     title: str = "心情指数", color: str = "#E89B4C") -> Optional[str]:
    """画某项分数（mood_score / stress_score / energy_score）的近 N 天折线。"""
    records = get_diaries_since(days)
    if not records:
        return None
    from datetime import timedelta, date as _date
    today = _date.today()

    xs, ys = [], []
    for i in range(days - 1, -1, -1):
        d = today - timedelta(days=i)
        day_recs = [r for r in records if r["date"] == d.isoformat()]
        if day_recs:
            xs.append(i)
            ys.append(day_recs[-1].get(field, 0))
    if not xs:
        return None

    fig, ax = plt.subplots(figsize=(5.4, 2.6))
    ax.plot(xs, ys, color=color, linewidth=2.4, zorder=3)
    ax.fill_between(xs, ys, 0, color=color, alpha=0.14, zorder=2)
    ax.scatter(xs, ys, s=28, color="white", edgecolors=color, linewidth=2, zorder=4)
    ax.set_ylim(0, 100)
    ax.set_xlim(-0.5, days - 0.5)

    tick_pos = list(range(0, days, max(1, days // 5)))
    ax.set_xticks(tick_pos)
    ax.set_xticklabels(
        [(today - timedelta(days=days - 1 - p)).strftime("%m/%d") for p in tick_pos]
    )
    ax.set_title(title, color=_TXT, pad=8)
    _style_axes(ax)
    fig.tight_layout()
    return _save(fig, f"{field}_trend.png")
