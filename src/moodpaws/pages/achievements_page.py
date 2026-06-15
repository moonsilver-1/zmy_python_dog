"""成就页 —— 所有成就、解锁状态、获取方式，一眼看全。"""

import customtkinter as ctk
from datetime import datetime

from ..theme import Theme
from .. import ui
from ..achievements import ACHIEVEMENTS
from ..database import get_unlocked_achievements_with_time


class AchievementsPage(ctk.CTkFrame):
    """成就墙：大徽章网格，解锁的高亮，未解锁的说明获取方式。"""

    def __init__(self, master, theme: Theme, **kw):
        super().__init__(master, fg_color="transparent", **kw)
        self._theme = theme
        self._build_ui()

    def _build_ui(self):
        t = self._theme
        unlocked = get_unlocked_achievements_with_time()

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(16, 4))
        ctk.CTkLabel(header, text="🏆", font=ctk.CTkFont(size=24)
                     ).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(header, text="成就墙", font=ui.F(t, 20, "bold"),
                     text_color=t.text_primary).pack(side="left")
        ctk.CTkLabel(
            header, text=f"已点亮 {len(unlocked)} / {len(ACHIEVEMENTS)}",
            font=ui.F(t, 13, "bold"), text_color=t.accent_dark,
        ).pack(side="right")

        ctk.CTkLabel(
            self,
            text="✨ 多记录心情、多陪小狗，就会慢慢点亮这些小徽章～未解锁的会告诉你怎么拿到它。",
            font=ui.F(t, 11), text_color=t.text_hint, wraplength=860, justify="left",
        ).pack(padx=24, anchor="w", pady=(0, 8))

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=24, pady=(0, 16))

        grid = ctk.CTkFrame(scroll, fg_color="transparent")
        grid.pack(fill="both", expand=True)
        cols = 2
        for c in range(cols):
            grid.grid_columnconfigure(c, weight=1, uniform="a")

        for i, (key, emoji, name, desc) in enumerate(ACHIEVEMENTS):
            is_locked = key not in unlocked
            self._badge(grid, i, emoji, name, desc, is_locked, unlocked.get(key))

    def _badge(self, parent, i, emoji, name, desc, is_locked, unlocked_at):
        t = self._theme
        badge = ctk.CTkFrame(
            parent,
            fg_color=(t.chip_bg if is_locked else t.accent_light),
            corner_radius=14,
            border_width=(0 if is_locked else 2),
            border_color=t.accent,
        )
        badge.grid(row=i // 2, column=i % 2, padx=8, pady=8, sticky="nsew")

        ctk.CTkLabel(
            badge, text=("🔒" if is_locked else emoji),
            font=ctk.CTkFont(size=40),
        ).pack(pady=(16, 4))

        ctk.CTkLabel(
            badge, text=name, font=ui.F(t, 14, "bold"),
            text_color=(t.text_hint if is_locked else t.accent_dark),
            wraplength=240, justify="center",
        ).pack(pady=(0, 4), fill="x")

        ctk.CTkLabel(
            badge, text=desc, font=ui.F(t, 11),
            text_color=t.text_secondary, wraplength=240, justify="center",
        ).pack(pady=(0, 8), padx=10, fill="x")

        if is_locked:
            ctk.CTkLabel(badge, text="未解锁", font=ui.F(t, 9, "bold"),
                         text_color=t.text_hint).pack(pady=(0, 12))
        else:
            when = ""
            if unlocked_at:
                try:
                    when = datetime.fromisoformat(unlocked_at).strftime("%m-%d %H:%M")
                except Exception:
                    when = ""
            ctk.CTkLabel(
                badge, text=f"✅ 已解锁 · {when}",
                font=ui.F(t, 9, "bold"), text_color=t.accent_dark,
            ).pack(pady=(0, 12))

    def refresh(self):
        """切回本页时刷新（解锁状态可能已变）。"""
        for w in self.winfo_children():
            w.destroy()
        self._build_ui()

    def refresh_theme(self, theme: Theme):
        self._theme = theme
