"""月度小报生成 —— 纯文字总结（无评分）。"""

import os
import tempfile
from datetime import datetime
from collections import Counter
from typing import Optional

from .database import get_diaries_in_month, get_dog_status


def _generate_monthly_text(year: int, month: int) -> str:
    """生成月度总结文字。"""
    records = get_diaries_in_month(year, month)
    dog = get_dog_status()
    dog_name = dog.get("dog_name", "Moon")

    if not records:
        return (
            f"{year} 年 {month} 月还没有记录。\n"
            "还没有写日记呢，小狗在等你回来哦。\n"
            f"{dog_name}会一直在这里的。"
        )

    total_days = len(set(r["date"] for r in records))

    # 心情统计
    mood_counter: Counter = Counter()
    event_counter: Counter = Counter()

    for r in records:
        mood_counter[r["mood"]] += 1
        for sm in r.get("sub_moods", []):
            mood_counter[sm] += 1
        for ev in r.get("events", []):
            event_counter[ev] += 1

    top_mood = mood_counter.most_common(1)[0][0] if mood_counter else "无"
    top_events = [e[0] for e in event_counter.most_common(5)]

    # 小狗评价（基于心情分布）
    positive_moods = {"开心", "惊喜", "兴奋", "满足", "充实", "自豪", "治愈", "安心", "温暖", "放松"}
    positive_count = sum(v for m, v in mood_counter.items() if m in positive_moods)
    total_mood_count = sum(mood_counter.values())

    if total_mood_count == 0:
        dog_comment = f"这个月{dog_name}陪着你，下个月也一起加油。"
    elif positive_count / total_mood_count > 0.5:
        dog_comment = f"这个月你笑了很多次，{dog_name}都记住了！你一直在认真生活。"
    elif positive_count / total_mood_count > 0.25:
        dog_comment = f"这个月有开心也有辛苦，但你一直在坚持。{dog_name}看得到你的努力。"
    else:
        dog_comment = f"这个月可能不太容易，但{dog_name}一直陪着你。下个月会更好的。"

    lines = [
        f"══════ {year} 年 {month} 月 · MoodPaws 月度小报 ══════",
        "",
        f"📅 本月记录天数：{total_days} 天",
        f"🌈 最常见心情：{top_mood}",
        f"🎯 常见事件：{'、'.join(top_events[:3])}",
        f"🐶 {dog_name}陪伴了你 {total_days} 天",
        f"🐾 {dog_name}想对你说：{dog_comment}",
        "",
        f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}",
    ]
    return "\n".join(lines)


def export_monthly_report_md(year: int, month: int) -> str:
    """导出月报为 Markdown。"""
    text = _generate_monthly_text(year, month)
    tmp = tempfile.gettempdir()
    path = os.path.join(tmp, f"moodpaws_report_{year}{month:02d}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def export_monthly_report_pdf(year: int, month: int) -> Optional[str]:
    """尝试导出 PDF，字体不支持则回退到 Markdown。"""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont

        font_name = None
        font_paths = [
            ("msyh", "C:/Windows/Fonts/msyh.ttc"),
            ("simhei", "C:/Windows/Fonts/simhei.ttf"),
            ("simsun", "C:/Windows/Fonts/simsun.ttc"),
        ]
        for fname, fpath in font_paths:
            if os.path.exists(fpath):
                try:
                    pdfmetrics.registerFont(TTFont(fname, fpath))
                    font_name = fname
                    break
                except Exception:
                    continue

        if font_name is None:
            return export_monthly_report_md(year, month)

        tmp = tempfile.gettempdir()
        pdf_path = os.path.join(tmp, f"moodpaws_report_{year}{month:02d}.pdf")

        c = canvas.Canvas(pdf_path, pagesize=A4)
        w, h = A4
        c.setFont(font_name, 18)
        c.drawCentredString(w / 2, h - 50, f"{year} 年 {month} 月 · MoodPaws 月度小报")

        lines = _generate_monthly_text(year, month).split("\n")
        c.setFont(font_name, 12)
        y = h - 100
        for line in lines:
            if y < 50:
                break
            c.drawString(40, y, line)
            y -= 22

        c.save()
        return pdf_path
    except Exception:
        return export_monthly_report_md(year, month)


def get_monthly_summary(year: int | None = None, month: int | None = None) -> str:
    """获取月度总结文字。"""
    now = datetime.now()
    return _generate_monthly_text(year or now.year, month or now.month)
