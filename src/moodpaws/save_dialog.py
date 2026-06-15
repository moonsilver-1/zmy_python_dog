"""存档槽对话框 —— 用于保存或读取存档。

mode="save"：每个槽一个「保存」按钮（空槽直接存、已有槽覆盖）。
mode="load"：仅已有槽显示「读取」按钮。
"""

import customtkinter as ctk
from typing import Callable, Optional

from .theme import THEME_MORNING as _T
from . import ui
from . import save_manager


class SaveDialog(ctk.CTkToplevel):
    def __init__(self, master, mode: str = "save",
                 on_loaded: Optional[Callable] = None, **kw):
        super().__init__(master, **kw)
        self._mode = mode
        self._on_loaded = on_loaded
        t = _T
        self.title("💾 保存存档" if mode == "save" else "📂 读取存档")
        self.geometry("460x470")
        self.resizable(False, False)
        self.attributes("-topmost", True)
        self.configure(fg_color=t.bg_color)
        self._build()

    def _build(self):
        t = _T
        ctk.CTkLabel(
            self,
            text="💾 选一个槽位保存" if self._mode == "save" else "📂 选要读取的存档",
            font=ui.F(t, 16, "bold"), text_color=t.text_primary,
        ).pack(pady=(18, 10))

        for info in save_manager.list_slots():
            self._slot_row(info)

        ctk.CTkButton(
            self, text="关闭", width=120, height=36,
            font=ui.F(t, 12), fg_color=t.btn_secondary,
            text_color=t.btn_secondary_text, corner_radius=10,
            command=self.destroy,
        ).pack(side="bottom", pady=14)

    def _slot_row(self, info: dict):
        t = _T
        row = ctk.CTkFrame(self, fg_color=t.card_color, corner_radius=12,
                           border_width=1, border_color=t.card_border)
        row.pack(fill="x", padx=22, pady=5)

        slot = info["slot"]
        if info["exists"]:
            text = (f"槽位 {slot}　·　{info['username']} 与 {info['dog_name']}\n"
                    f"记录 {info['days']} 天　·　🐾 {info['paw']}　·　{info['saved_at']}")
        else:
            text = f"槽位 {slot}　·　【空槽位】"

        ctk.CTkLabel(
            row, text=text, font=ui.F(t, 12),
            text_color=t.text_primary, justify="left", anchor="w",
        ).pack(side="left", padx=14, pady=10)

        if self._mode == "save":
            label = "覆盖" if info["exists"] else "保存"
            ctk.CTkButton(
                row, text=label, width=64, height=30,
                font=ui.F(t, 11), fg_color=t.accent, text_color="#FFFFFF",
                corner_radius=8, command=lambda s=slot: self._do_save(s),
            ).pack(side="right", padx=10, pady=10)
        elif info["exists"]:
            ctk.CTkButton(
                row, text="读取", width=64, height=30,
                font=ui.F(t, 11), fg_color=t.accent, text_color="#FFFFFF",
                corner_radius=8, command=lambda s=slot: self._do_load(s),
            ).pack(side="right", padx=10, pady=10)
        else:
            ctk.CTkLabel(row, text="—", font=ui.F(t, 11),
                         text_color=t.text_hint).pack(side="right", padx=14)

    def _do_save(self, slot: int):
        save_manager.save_to_slot(slot)
        self.destroy()

    def _do_load(self, slot: int):
        save_manager.load_from_slot(slot)
        self.destroy()
        if self._on_loaded:
            self._on_loaded()
