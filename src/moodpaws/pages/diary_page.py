"""历史日记页 —— 查看、搜索、删除日记记录。"""

import customtkinter as ctk
from pathlib import Path
from typing import Optional
from PIL import Image

from ..theme import Theme
from .. import ui
from ..mood_library import MOOD_NAMES
from ..database import get_all_diaries, delete_diary, get_diary_by_id


_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


class DiaryPage(ctk.CTkFrame):
    """历史日记页。"""

    def __init__(self, master, theme: Theme, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._theme = theme
        self._diary_list: list[dict] = []
        self._build_ui()

    def _build_ui(self):
        t = self._theme

        # ── 顶部：标题和搜索 ─────────────────────────────
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(fill="x", padx=22, pady=(16, 4))

        ctk.CTkLabel(
            top_frame,
            text="📖  历史日记",
            font=ui.F(t, 20, "bold"),
            text_color=t.text_primary,
        ).pack(side="left")

        search_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        search_frame.pack(side="right")

        self._search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 搜索关键词...",
            width=200,
            font=ui.F(t, 12),
            fg_color=t.card_color,
            text_color=t.text_primary,
            border_color=t.card_border,
            corner_radius=10,
        )
        self._search_entry.pack(side="left", padx=(0, 8))
        self._search_entry.bind("<Return>", lambda e: self._do_search())

        ctk.CTkButton(
            search_frame,
            text="搜索",
            width=64, height=32,
            font=ui.F(t, 12),
            fg_color=t.btn_primary,
            text_color=t.btn_primary_text,
            hover_color=t.accent_dark,
            corner_radius=10,
            command=self._do_search,
        ).pack(side="left")

        # 筛选行
        filter_frame = ctk.CTkFrame(self, fg_color="transparent")
        filter_frame.pack(fill="x", padx=22, pady=(2, 4))

        ctk.CTkLabel(
            filter_frame,
            text="按心情筛选：",
            font=ui.F(t, 12),
            text_color=t.text_secondary,
        ).pack(side="left")

        self._mood_filter_var = ctk.StringVar(value="全部")
        filter_options = ["全部"] + MOOD_NAMES
        self._mood_filter_menu = ctk.CTkOptionMenu(
            filter_frame,
            variable=self._mood_filter_var,
            values=filter_options,
            width=130, height=30,
            font=ui.F(t, 11),
            text_color=t.text_primary,
            fg_color=t.card_color,
            button_color=t.accent,
            button_hover_color=t.accent_dark,
            command=self._do_search,
        )
        self._mood_filter_menu.pack(side="left", padx=5)

        # ── 日记列表 ─────────────────────────────────────
        self._list_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self._list_frame.pack(fill="both", expand=True, padx=22, pady=6)

        # ── 详情弹窗占位 ─────────────────────────────────
        self._detail_window: Optional[ctk.CTkToplevel] = None

        # 加载数据
        self._do_search()

    def _do_search(self, *args):
        """搜索并刷新日记列表。"""
        t = self._theme
        keyword = self._search_entry.get().strip() or None
        mood = self._mood_filter_var.get()
        mood_filter = mood if mood != "全部" else None

        self._diary_list = get_all_diaries(
            mood_filter=mood_filter,
            keyword=keyword,
        )

        # 清空列表
        for widget in self._list_frame.winfo_children():
            widget.destroy()

        if not self._diary_list:
            ctk.CTkLabel(
                self._list_frame,
                text="还没有日记记录\n去首页写第一篇吧 🐾",
                font=ui.F(t, 14),
                text_color=t.text_hint, justify="center",
            ).pack(pady=40)
            return

        for record in self._diary_list:
            card = ui.card(self._list_frame, t, corner_radius=14, cursor="hand2")
            card.pack(fill="x", pady=5)

            # 顶部：日期 / 心情标签 / 删除
            header = ctk.CTkFrame(card, fg_color="transparent")
            header.pack(fill="x", padx=16, pady=(12, 3))

            ctk.CTkLabel(
                header,
                text=f"📅 {record['date']}",
                font=ui.F(t, 13, "bold"),
                text_color=t.text_primary,
            ).pack(side="left")

            # 心情标签（小药丸）
            ctk.CTkLabel(
                header,
                text=f"  {record['mood']}  ",
                font=ui.F(t, 11, "bold"),
                text_color=t.accent_dark,
                fg_color=t.accent_light,
                corner_radius=8,
            ).pack(side="left", padx=(10, 0))

            if record.get("photo_path"):
                ctk.CTkLabel(header, text="📷", font=ctk.CTkFont(size=13)
                             ).pack(side="left", padx=(8, 0))

            ctk.CTkButton(
                header,
                text="🗑️",
                width=30, height=26,
                font=ctk.CTkFont(size=12),
                fg_color=t.btn_danger,
                text_color="#FFFFFF",
                hover_color="#C6554A",
                corner_radius=8,
                command=lambda rid=record["id"]: self._delete_diary(rid),
            ).pack(side="right")

            # 事件标签
            events = record.get("events", [])
            if events:
                event_text = "  ".join(f"🏷️ {e}" for e in events[:6])
                if len(events) > 6:
                    event_text += f"  等{len(events)}个"
                ctk.CTkLabel(
                    card,
                    text=event_text,
                    font=ui.F(t, 11),
                    text_color=t.text_hint,
                    wraplength=720, justify="left",
                ).pack(fill="x", padx=16, pady=(0, 2))

            # 日记摘要
            diary_text = record.get("diary_text", "")
            if diary_text:
                summary = diary_text[:80] + ("..." if len(diary_text) > 80 else "")
                ctk.CTkLabel(
                    card,
                    text=summary,
                    font=ui.F(t, 12),
                    text_color=t.text_secondary,
                    wraplength=720, justify="left",
                ).pack(fill="x", padx=16, pady=(0, 2))

            # 小狗回应
            dog_reply = record.get("dog_reply", "")
            if dog_reply:
                short = dog_reply.split("\n")[0]
                ctk.CTkLabel(
                    card,
                    text=f"🐾 {short}",
                    font=ui.F(t, 11),
                    text_color=t.text_hint,
                    wraplength=720, justify="left",
                ).pack(fill="x", padx=16, pady=(0, 10))
            else:
                ctk.CTkLabel(card, text="").pack(pady=(0, 4))

            # 点击查看详情
            card.bind("<Button-1>", lambda e, rid=record["id"]: self._show_detail(rid))
            for child in card.winfo_children():
                child.bind("<Button-1>", lambda e, rid=record["id"]: self._show_detail(rid))
                for grand in child.winfo_children():
                    grand.bind("<Button-1>", lambda e, rid=record["id"]: self._show_detail(rid))

    def _show_detail(self, diary_id: int):
        """弹出详情窗口。"""
        t = self._theme
        record = get_diary_by_id(diary_id)
        if record is None:
            return

        # 如果已有窗口，先关闭
        if self._detail_window and self._detail_window.winfo_exists():
            self._detail_window.destroy()

        win = ctk.CTkToplevel(self)
        win.title(f"日记 - {record['date']}")
        win.geometry("540x600")
        win.resizable(False, False)
        win.attributes("-topmost", True)
        win.configure(fg_color=t.bg_color)
        self._detail_window = win

        ctk.CTkLabel(
            win,
            text=f"📅 {record['date']}",
            font=ui.F(t, 16, "bold"),
            text_color=t.text_primary,
        ).pack(pady=(20, 4), padx=22, anchor="w")

        ctk.CTkLabel(
            win,
            text=f"  {record['mood']}  ",
            font=ui.F(t, 12, "bold"),
            text_color=t.accent_dark,
            fg_color=t.accent_light,
            corner_radius=8,
        ).pack(padx=22, anchor="w")

        # 副心情
        sub_moods = record.get("sub_moods", [])
        if sub_moods:
            ctk.CTkLabel(
                win,
                text=f"副心情：{'、'.join(sub_moods)}",
                font=ui.F(t, 12),
                text_color=t.text_secondary,
            ).pack(padx=22, anchor="w", pady=(6, 0))

        # 事件
        events = record.get("events", [])
        if events:
            ctk.CTkLabel(
                win,
                text=f"事件：{'、'.join(events)}",
                font=ui.F(t, 12),
                text_color=t.text_secondary,
                wraplength=490, justify="left",
            ).pack(padx=22, anchor="w", pady=(3, 0))

        # 分数
        ctk.CTkLabel(
            win,
            text=f"心情分：{record.get('mood_score', 50)}   ·   "
                 f"压力值：{record.get('stress_score', 30)}   ·   "
                 f"能量值：{record.get('energy_score', 60)}",
            font=ui.F(t, 11),
            text_color=t.text_hint,
        ).pack(padx=22, anchor="w", pady=(5, 0))

        ui.divider(win, t, 1).pack(fill="x", padx=22, pady=10)

        # 日记内容
        ctk.CTkLabel(
            win, text="日记内容",
            font=ui.F(t, 13, "bold"),
            text_color=t.text_primary,
        ).pack(padx=22, anchor="w")

        diary_text = record.get("diary_text", "（无内容）")
        tb = ctk.CTkTextbox(
            win, height=130,
            font=ui.F(t, 12),
            fg_color=t.chip_bg,
            text_color=t.text_primary,
            border_width=1, border_color=t.card_border,
            corner_radius=10,
        )
        tb.pack(fill="x", padx=22, pady=5)
        tb.insert("1.0", diary_text)
        tb.configure(state="disabled")

        # 照片
        photo_name = record.get("photo_path")
        if photo_name:
            p = _PROJECT_ROOT / "data" / "photos" / photo_name
            if p.exists():
                try:
                    pil = Image.open(p)
                    ratio = pil.height / pil.width
                    nw = 420
                    pil2 = pil.resize((nw, max(1, int(nw * ratio))))
                    pimg = ctk.CTkImage(light_image=pil2, dark_image=pil2,
                                        size=(nw, pil2.height))
                    ctk.CTkLabel(win, image=pimg, text=""
                                 ).pack(padx=22, pady=6, anchor="w")
                    win._photo_keepalive = pimg
                except Exception:
                    pass

        # 小狗回应
        ctk.CTkLabel(
            win, text="🐾 小狗回应",
            font=ui.F(t, 13, "bold"),
            text_color=t.text_primary,
        ).pack(padx=22, anchor="w", pady=(10, 2))

        bubble, lbl = ui.speech_bubble(win, t, record.get("dog_reply", "（无回应）"), wraplength=470)
        bubble.pack(fill="x", padx=22, pady=(0, 16))

    def _delete_diary(self, diary_id: int):
        """删除日记（二次确认）。"""
        t = self._theme
        win = ctk.CTkToplevel(self)
        win.title("确认删除")
        win.geometry("340x180")
        win.resizable(False, False)
        win.attributes("-topmost", True)
        win.configure(fg_color=t.bg_color)

        ctk.CTkLabel(
            win,
            text="⚠️ 确定要删除这条日记吗？",
            font=ui.F(t, 14, "bold"),
            text_color=t.text_primary,
        ).pack(pady=(28, 6))

        ctk.CTkLabel(
            win,
            text="删除后无法恢复哦",
            font=ui.F(t, 12),
            text_color=t.text_hint,
        ).pack(pady=(0, 16))

        btn_frame = ctk.CTkFrame(win, fg_color="transparent")
        btn_frame.pack()

        ctk.CTkButton(
            btn_frame, text="取消", width=96, height=34,
            font=ui.F(t, 12),
            fg_color=t.btn_secondary, text_color=t.btn_secondary_text,
            corner_radius=10, command=win.destroy,
        ).pack(side="left", padx=10)

        def confirm():
            delete_diary(diary_id)
            win.destroy()
            self._do_search()

        ctk.CTkButton(
            btn_frame, text="删除", width=96, height=34,
            font=ui.F(t, 12),
            fg_color=t.btn_danger, text_color="#FFFFFF",
            corner_radius=10, command=confirm,
        ).pack(side="left", padx=10)

    def refresh_data(self):
        """外部调用刷新列表。"""
        self._do_search()

    def refresh_theme(self, theme: Theme):
        self._theme = theme
