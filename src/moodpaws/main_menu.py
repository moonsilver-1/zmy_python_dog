"""主菜单 —— 标题画面：新游戏 / 读取存档 / 退出。

splash 之后进入这里，由用户选择开始方式。
"""

import customtkinter as ctk
from typing import Callable

from .theme import THEME_MORNING as _T
from . import ui


class MainMenuView(ctk.CTkFrame):
    def __init__(self, master, on_new_game: Callable, on_load: Callable,
                 on_quit: Callable | None = None, **kw):
        super().__init__(master, fg_color=_T.bg_color, **kw)
        self._on_new = on_new_game
        self._on_load = on_load
        self._on_quit = on_quit
        self._build()

    def _build(self):
        t = _T

        center = ctk.CTkFrame(self, fg_color="transparent")
        center.place(relx=0.5, rely=0.40, anchor="center")

        ctk.CTkLabel(center, text="🐾", font=ctk.CTkFont(size=84)).pack(pady=(0, 4))
        ctk.CTkLabel(center, text="MoodPaws", font=ui.F(t, 42, "bold"),
                     text_color=t.accent_dark).pack()
        ctk.CTkLabel(center, text="小狗陪你写心情日记", font=ui.F(t, 14),
                     text_color=t.text_secondary).pack(pady=(2, 6))
        ctk.CTkLabel(center, text="— 治愈系养成 —", font=ui.F(t, 10),
                     text_color=t.text_hint).pack(pady=(0, 24))

        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.place(relx=0.5, rely=0.66, anchor="center")

        ctk.CTkButton(
            btns, text="🎮  新游戏", width=260, height=48,
            font=ui.F(t, 15, "bold"), fg_color=t.accent, text_color="#FFFFFF",
            hover_color=t.accent_dark, corner_radius=14,
            command=self._new,
        ).pack(pady=6)

        ctk.CTkButton(
            btns, text="📂  读取存档", width=260, height=44,
            font=ui.F(t, 14), fg_color=t.btn_secondary,
            text_color=t.btn_secondary_text, hover_color=t.accent_light,
            corner_radius=14, command=self._load,
        ).pack(pady=6)

        ctk.CTkButton(
            btns, text="🚪  退出", width=260, height=38,
            font=ui.F(t, 12), fg_color="transparent", text_color=t.text_hint,
            hover_color=t.chip_hover, corner_radius=14,
            command=self._quit,
        ).pack(pady=6)

        ctk.CTkLabel(self, text="MoodPaws · 本地存档 · 不依赖网络",
                     font=ui.F(t, 10), text_color=t.text_hint
                     ).place(relx=0.5, rely=0.95, anchor="center")

    def _new(self):
        self._on_new()

    def _load(self):
        self._on_load()

    def _quit(self):
        if self._on_quit:
            self._on_quit()
        else:
            try:
                self.winfo_toplevel().destroy()
            except Exception:
                pass
