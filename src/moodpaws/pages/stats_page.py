"""心情统计页 —— 记录回顾 + 成就墙。"""

import customtkinter as ctk
from PIL import Image as PILImage
from datetime import datetime

from ..theme import Theme
from .. import ui
from ..database import (
    get_diaries_in_month, get_consecutive_days, get_total_diary_count,
    get_unlocked_achievements,
)
from ..charts import (
    plot_mood_calendar_7days, plot_mood_heatmap_30days,
    plot_mood_distribution_month, plot_events_top10, plot_score_trend,
)
from ..achievements import ACHIEVEMENTS
from ..report import get_monthly_summary


class StatsPage(ctk.CTkFrame):
    """心情统计页——温柔地呈现记录与成长。"""

    def __init__(self, master, theme: Theme, **kw):
        super().__init__(master, fg_color="transparent", **kw)
        self._theme = theme
        self._chart_images = []
        self._build_ui()

    def _build_ui(self):
        t = self._theme

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(16, 8))
        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left")
        ctk.CTkLabel(title_box, text="📊", font=ctk.CTkFont(size=24)
                     ).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(title_box, text="心情记录回顾", font=ui.F(t, 20, "bold"),
                     text_color=t.text_primary).pack(side="left")
        ctk.CTkButton(header, text="🔄 刷新", width=84, height=32, font=ui.F(t, 12),
                      fg_color=t.btn_primary, text_color=t.btn_primary_text,
                      hover_color=t.accent_dark, corner_radius=16,
                      command=self._refresh_all).pack(side="right")

        # 概览数字
        stats_bar = ctk.CTkFrame(self, fg_color="transparent")
        stats_bar.pack(fill="x", padx=24, pady=(0, 12))
        total = get_total_diary_count()
        consecutive = get_consecutive_days()
        now = datetime.now()
        month_records = get_diaries_in_month(now.year, now.month)
        month_days = len(set(r["date"] for r in month_records)) if month_records else 0
        unlocked = get_unlocked_achievements()
        for label, value, emoji in [
            ("总记录天数", str(total), "📝"),
            ("连续记录", f"{consecutive} 天", "🔥"),
            ("本月记录", f"{month_days} 天", "📅"),
            ("已点亮成就", f"{len(unlocked)} 个", "🏆"),
        ]:
            self._stat_card(stats_bar, emoji, value, label).pack(
                side="left", padx=(0, 12), fill="x", expand=True)

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        grid = ctk.CTkFrame(scroll, fg_color="transparent")
        grid.pack(fill="both", expand=True)
        grid.grid_columnconfigure(0, weight=1, uniform="col")
        grid.grid_columnconfigure(1, weight=1, uniform="col")

        self._chart_widgets: dict = {}
        self._add_chart_card(grid, "mood7", "近 7 天心情", 0, 0)
        self._add_chart_card(grid, "heatmap30", "近 30 天记录", 0, 1)
        self._add_chart_card(grid, "mood_dist", "本月心情分布", 1, 0)
        self._add_chart_card(grid, "events_top", "常做的事 Top 10", 1, 1)
        self._add_chart_card(grid, "score_mood", "心情指数趋势", 2, 0)
        self._add_chart_card(grid, "score_stress", "压力指数趋势", 2, 1)

        self._build_achievements(grid, 3)

        # 月度总结
        summary_card = ui.card(grid, t)
        summary_card.grid(row=4, column=0, columnspan=2, padx=6, pady=10, sticky="nsew")
        ctk.CTkFrame(summary_card, fg_color=t.accent, width=5, corner_radius=3
                     ).pack(side="left", fill="y", padx=(18, 0), pady=18)
        text_box = ctk.CTkFrame(summary_card, fg_color="transparent")
        text_box.pack(side="left", fill="both", expand=True, padx=(15, 18), pady=16)
        ctk.CTkLabel(text_box, text="🐾 本月小狗想对你说", font=ui.F(t, 14, "bold"),
                     text_color=t.text_primary).pack(anchor="w", pady=(0, 6))
        self._label_summary = ctk.CTkLabel(text_box, text="", font=ui.F(t, 12),
                                           text_color=t.text_secondary,
                                           wraplength=720, justify="left", anchor="w")
        self._label_summary.pack(anchor="w")

        self._refresh_all()

    def _stat_card(self, parent, emoji, value, label):
        t = self._theme
        card = ui.card(parent, t)
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(pady=14, padx=8)
        ctk.CTkLabel(inner, text=emoji, font=ctk.CTkFont(size=22)).pack(pady=(0, 4))
        ctk.CTkLabel(inner, text=value, font=ui.F(t, 18, "bold"),
                     text_color=t.accent_dark).pack()
        ctk.CTkLabel(inner, text=label, font=ui.F(t, 10),
                     text_color=t.text_hint).pack(pady=(2, 0))
        return card

    def _add_chart_card(self, parent, key, title, row, col):
        t = self._theme
        card = ui.card(parent, t)
        card.grid(row=row, column=col, padx=6, pady=6, sticky="nsew")
        ctk.CTkLabel(card, text=title, font=ui.F(t, 13, "bold"),
                     text_color=t.text_primary).pack(pady=(14, 4))
        lbl = ctk.CTkLabel(card, text="")
        lbl.pack(padx=14, pady=(0, 14))
        self._chart_widgets[key] = lbl

    def _build_achievements(self, parent, row):
        t = self._theme
        card = ui.card(parent, t)
        card.grid(row=row, column=0, columnspan=2, padx=6, pady=10, sticky="nsew")

        head = ctk.CTkFrame(card, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(14, 8))
        ctk.CTkLabel(head, text="🏆 成就墙", font=ui.F(t, 14, "bold"),
                     text_color=t.text_primary).pack(side="left")
        unlocked = set(get_unlocked_achievements())
        ctk.CTkLabel(head, text=f"已点亮 {len(unlocked)} / {len(ACHIEVEMENTS)}",
                     font=ui.F(t, 11), text_color=t.text_hint).pack(side="right")

        grid = ctk.CTkFrame(card, fg_color="transparent")
        grid.pack(fill="x", padx=14, pady=(0, 14))
        cols = 4
        for c in range(cols):
            grid.grid_columnconfigure(c, weight=1, uniform="a")
        for i, (key, emoji, name, desc) in enumerate(ACHIEVEMENTS):
            is_locked = key not in unlocked
            badge = ctk.CTkFrame(
                grid,
                fg_color=(t.chip_bg if is_locked else t.accent_light),
                corner_radius=12,
            )
            badge.grid(row=i // cols, column=i % cols, padx=5, pady=5, sticky="nsew")
            ctk.CTkLabel(badge, text=("🔒" if is_locked else emoji),
                         font=ctk.CTkFont(size=24)).pack(pady=(10, 2))
            ctk.CTkLabel(badge, text=name, font=ui.F(t, 11, "bold"),
                         text_color=(t.text_hint if is_locked else t.accent_dark)
                         ).pack(pady=(0, 2))
            ctk.CTkLabel(badge, text=desc, font=ui.F(t, 9),
                         text_color=t.text_hint, wraplength=130, justify="center"
                         ).pack(pady=(0, 10))

    def _load_chart(self, chart_key, plot_fn, width=380):
        label = self._chart_widgets.get(chart_key)
        if label is None:
            return
        t = self._theme
        try:
            path = plot_fn()
            if path is None:
                label.configure(text="还没有数据\n记录几天后就能看到啦 🐾",
                                image=None, font=ui.F(t, 12),
                                text_color=t.text_hint, justify="center")
                return
            pil_img = PILImage.open(path)
            ratio = pil_img.size[1] / pil_img.size[0]
            img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img,
                               size=(width, int(width * ratio)))
            self._chart_images.append(img)
            label.configure(image=img, text="")
        except Exception:
            label.configure(text="图表生成失败", image=None, font=ui.F(t, 12),
                            text_color=t.text_hint, justify="center")

    def _refresh_all(self):
        self._chart_images.clear()
        self._load_chart("mood7", plot_mood_calendar_7days, width=400)
        self._load_chart("heatmap30", plot_mood_heatmap_30days, width=420)
        self._load_chart("mood_dist", plot_mood_distribution_month, width=380)
        self._load_chart("events_top", plot_events_top10, width=380)
        self._load_chart("score_mood",
                         lambda: plot_score_trend("mood_score", 30, "心情指数趋势", "#E89B4C"),
                         width=380)
        self._load_chart("score_stress",
                         lambda: plot_score_trend("stress_score", 30, "压力指数趋势", "#E0845C"),
                         width=380)
        self._label_summary.configure(text=get_monthly_summary())

    def refresh_theme(self, theme: Theme):
        self._theme = theme
