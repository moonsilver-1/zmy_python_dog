"""设置页 —— 用户设置、数据导入导出。"""

import customtkinter as ctk
from tkinter import filedialog
from pathlib import Path

from ..theme import Theme, ART_STYLE_INFO
from .. import ui
from ..database import (
    get_setting, set_setting,
    export_database, import_database, clear_all_data,
    update_dog_status,
)


class SettingsPage(ctk.CTkFrame):
    """设置页。"""

    def __init__(self, master, theme: Theme, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._theme = theme
        self._build_ui()

    def _build_ui(self):
        t = self._theme

        # 标题
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(fill="x", padx=22, pady=(16, 4))

        ctk.CTkLabel(
            title_frame,
            text="⚙️  设置",
            font=ui.F(t, 20, "bold"),
            text_color=t.text_primary,
        ).pack(side="left")

        # 滚动区域
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=22, pady=8)

        # ── 用户设置卡片 ─────────────────────────────────
        user_card = self._make_card(scroll, "👤 个人设置")
        user_card.pack(fill="x", pady=(0, 12))

        self._entry_username = self._labeled_entry(
            user_card, "用户名", get_setting("username", "用户"),
        )
        self._entry_dogname = self._labeled_entry(
            user_card, "小狗名字", get_setting("dog_name", "Moon"),
        )

        ctk.CTkButton(
            user_card,
            text="💾  保存用户设置",
            width=150, height=38,
            font=ui.F(t, 13),
            fg_color=t.btn_primary,
            text_color=t.btn_primary_text,
            hover_color=t.accent_dark,
            corner_radius=t.radius_btn,
            command=self._save_user_settings,
        ).pack(pady=(6, 16))

        # ── 画风主题卡片（可视化选择）────────────────────
        theme_card = self._make_card(scroll, "🎨 画风主题")
        theme_card.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            theme_card,
            text="点一下就能切换，整张界面会立刻换一套配色～",
            font=ui.F(t, 11),
            text_color=t.text_hint,
        ).pack(padx=20, pady=(6, 8), anchor="w")

        self._build_style_picker(theme_card)

        # ── 提醒设置卡片 ─────────────────────────────────
        remind_card = self._make_card(scroll, "🌙 夜晚提醒")
        remind_card.pack(fill="x", pady=(0, 12))

        remind_row = ctk.CTkFrame(remind_card, fg_color="transparent")
        remind_row.pack(fill="x", padx=20, pady=(10, 6))

        self._remind_var = ctk.BooleanVar(
            value=get_setting("sleep_reminder", "true") == "true"
        )
        ctk.CTkCheckBox(
            remind_row,
            text="开启夜晚提醒",
            variable=self._remind_var,
            font=ui.F(t, 13),
            text_color=t.text_secondary,
            fg_color=t.accent,
            hover_color=t.accent_dark,
        ).pack(side="left")

        self._entry_remind_time = self._labeled_entry(
            remind_card, "提醒时间", get_setting("sleep_reminder_time", "22:30"),
            entry_width=110,
        )

        ctk.CTkButton(
            remind_card,
            text="保存提醒设置",
            width=140, height=36,
            font=ui.F(t, 12),
            fg_color=t.btn_primary,
            text_color=t.btn_primary_text,
            corner_radius=t.radius_btn,
            command=self._save_remind_settings,
        ).pack(pady=(4, 16))

        # ── 数据管理卡片 ─────────────────────────────────
        data_card = self._make_card(scroll, "📁 数据管理")
        data_card.pack(fill="x", pady=(0, 12))

        btn_row1 = ctk.CTkFrame(data_card, fg_color="transparent")
        btn_row1.pack(fill="x", padx=20, pady=(10, 6))

        ctk.CTkButton(
            btn_row1,
            text="📤 导出存档",
            width=140, height=38,
            font=ui.F(t, 13),
            fg_color=t.btn_secondary,
            text_color=t.btn_secondary_text,
            hover_color=t.accent_light,
            corner_radius=t.radius_btn,
            command=self._export_data,
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_row1,
            text="📥 导入存档",
            width=140, height=38,
            font=ui.F(t, 13),
            fg_color=t.btn_secondary,
            text_color=t.btn_secondary_text,
            hover_color=t.accent_light,
            corner_radius=t.radius_btn,
            command=self._import_data,
        ).pack(side="left")

        ctk.CTkButton(
            data_card,
            text="🗑️  清空全部数据",
            width=170, height=40,
            font=ui.F(t, 13),
            fg_color=t.btn_danger,
            text_color="#FFFFFF",
            hover_color="#C6554A",
            corner_radius=t.radius_btn,
            command=self._clear_data,
        ).pack(pady=(4, 8))

        ctk.CTkButton(
            data_card,
            text="🎬  重看开场剧情",
            width=170, height=38,
            font=ui.F(t, 13),
            fg_color=t.btn_secondary,
            text_color=t.btn_secondary_text,
            hover_color=t.accent_light,
            corner_radius=t.radius_btn,
            command=self._replay_intro,
        ).pack(pady=(0, 8))

        ctk.CTkButton(
            data_card,
            text="💾  保存游戏",
            width=170, height=38,
            font=ui.F(t, 13),
            fg_color=t.btn_primary,
            text_color=t.btn_primary_text,
            hover_color=t.accent_dark,
            corner_radius=t.radius_btn,
            command=self._save_game,
        ).pack(pady=(0, 16))

        # ── 关于 ─────────────────────────────────────────
        about_card = self._make_card(scroll, "ℹ️ 关于")
        about_card.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            about_card,
            text="MoodPaws v1.0.0  ·  小狗陪你写心情日记\n"
                 "一个基于 Python + CustomTkinter 的治愈系心情日记应用\n"
                 "所有数据存储在本地，不依赖网络",
            font=ui.F(t, 12),
            text_color=t.text_hint, justify="left",
        ).pack(padx=20, pady=(10, 16), anchor="w")

    # ── 小组件构造 ─────────────────────────────────────────

    def _make_card(self, parent, title: str) -> ctk.CTkFrame:
        """创建一个设置卡片。"""
        t = self._theme
        card = ui.card(parent, t)
        ctk.CTkLabel(
            card, text=title,
            font=ui.F(t, 14, "bold"),
            text_color=t.text_primary,
        ).pack(padx=20, pady=(14, 0), anchor="w")
        return card

    def _labeled_entry(self, parent, label, init_value, entry_width=250):
        """标签 + 输入框一行。"""
        t = self._theme
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=(6, 4))
        ctk.CTkLabel(
            row, text=f"{label}：",
            font=ui.F(t, 13),
            text_color=t.text_secondary, width=100, anchor="w",
        ).pack(side="left")
        entry = ctk.CTkEntry(
            row,
            font=ui.F(t, 13),
            fg_color=t.chip_bg,
            text_color=t.text_primary,
            border_color=t.card_border,
            corner_radius=10, width=entry_width,
        )
        entry.pack(side="left", padx=5)
        entry.insert(0, init_value)
        return entry

    def _build_style_picker(self, parent):
        """构建可视化画风选择器：每个画风一张带色块预览的卡片。"""
        current = get_setting("theme_mode", "auto")

        # (key, emoji, 名称, 副标题, [三色块])，色块用于直观预览
        options = [
            ("auto",  "⏰", "随时间",     "按时段自动切换画风",  ["#E89B4C", "#7E9B6E", "#4FA89A"]),
            ("honey", "🍯", "蜂蜜牛奶",   ART_STYLE_INFO["honey"][2], ["#FBE3C4", "#E89B4C", "#C97B3E"]),
            ("sage",  "🌿", "森系鼠尾草", ART_STYLE_INFO["sage"][2],  ["#CFDCC2", "#7E9B6E", "#5E7A50"]),
            ("peach", "🍑", "蜜桃落日",   ART_STYLE_INFO["peach"][2], ["#FBD9C6", "#E0845C", "#C0653F"]),
            ("mint",  "🌊", "海盐薄荷",   ART_STYLE_INFO["mint"][2],  ["#BFE0D9", "#4FA89A", "#36857A"]),
            ("night", "🌙", "暖夜灯",     ART_STYLE_INFO["night"][2], ["#FBE3A0", "#F2C94C", "#E0A93C"]),
        ]

        grid = ctk.CTkFrame(parent, fg_color="transparent")
        grid.pack(fill="x", padx=16, pady=(0, 16))
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)

        self._style_rows: dict[str, ctk.CTkFrame] = {}
        for i, (key, emoji, name, sub, colors) in enumerate(options):
            row = self._make_style_row(grid, emoji, name, sub, colors,
                                       selected=(key == current))
            row.grid(row=i // 2, column=i % 2, padx=6, pady=5, sticky="nsew")
            self._style_rows[key] = row
            # 整行可点
            row.bind("<Button-1>", lambda e, k=key: self._select_style(k))
            for ch in row.winfo_children():
                ch.bind("<Button-1>", lambda e, k=key: self._select_style(k))
                for g in ch.winfo_children():
                    g.bind("<Button-1>", lambda e, k=key: self._select_style(k))

    def _make_style_row(self, parent, emoji, name, sub, colors, selected):
        """单个画风预览卡片。"""
        t = self._theme
        row = ctk.CTkFrame(
            parent, fg_color=t.chip_bg, corner_radius=12, cursor="hand2",
            border_width=2 if selected else 1,
            border_color=t.accent if selected else t.card_border,
        )
        top = ctk.CTkFrame(row, fg_color="transparent")
        top.pack(fill="x", padx=12, pady=(11, 2))

        ctk.CTkLabel(top, text=emoji, font=ctk.CTkFont(size=20)).pack(side="left", padx=(0, 6))
        ctk.CTkLabel(
            top, text=name, font=ui.F(t, 13, "bold"), text_color=t.text_primary,
        ).pack(side="left")

        # 三色块预览
        sw = ctk.CTkFrame(top, fg_color="transparent")
        sw.pack(side="right")
        for c in colors:
            ctk.CTkLabel(sw, text="", width=16, height=16,
                         fg_color=c, corner_radius=8).pack(side="left", padx=2)

        ctk.CTkLabel(
            row, text=sub, font=ui.F(t, 10), text_color=t.text_hint,
        ).pack(padx=12, pady=(0, 11), anchor="w")
        return row

    def _select_style(self, key: str):
        """切换画风并立即应用（重建界面）。"""
        set_setting("theme_mode", key)
        app = self.winfo_toplevel()
        if hasattr(app, "apply_theme_from_settings"):
            app.apply_theme_from_settings()

    # ── 操作方法 ──────────────────────────────────────────

    def _save_user_settings(self):
        username = self._entry_username.get().strip() or "用户"
        dogname = self._entry_dogname.get().strip() or "Moon"
        set_setting("username", username)
        set_setting("dog_name", dogname)
        update_dog_status(dog_name=dogname)
        self._show_toast("✅ 用户设置已保存")

    def _save_remind_settings(self):
        val = "true" if self._remind_var.get() else "false"
        time_val = self._entry_remind_time.get().strip() or "22:30"
        set_setting("sleep_reminder", val)
        set_setting("sleep_reminder_time", time_val)
        self._show_toast("✅ 提醒设置已保存")

    def _export_data(self):
        """导出数据库。"""
        path = filedialog.asksaveasfilename(
            defaultextension=".db",
            filetypes=[("SQLite 数据库", "*.db")],
            title="导出 MoodPaws 存档",
            initialfile="moodpaws_backup.db",
        )
        if path:
            ok = export_database(path)
            if ok:
                self._show_toast(f"✅ 存档已导出到：{path}")
            else:
                self._show_toast("❌ 导出失败")

    def _import_data(self):
        """导入数据库。"""
        path = filedialog.askopenfilename(
            filetypes=[("SQLite 数据库", "*.db")],
            title="导入 MoodPaws 存档",
        )
        if path:
            t = self._theme
            win = ctk.CTkToplevel(self)
            win.title("确认导入")
            win.geometry("360x190")
            win.resizable(False, False)
            win.attributes("-topmost", True)
            win.configure(fg_color=t.bg_color)

            ctk.CTkLabel(
                win,
                text="⚠️ 导入将覆盖当前所有数据！",
                font=ui.F(t, 14, "bold"),
                text_color=t.text_primary,
            ).pack(pady=(28, 6))

            ctk.CTkLabel(
                win,
                text=f"文件：{Path(path).name}",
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
                ok = import_database(path)
                win.destroy()
                if ok:
                    self._show_toast("✅ 存档已导入，请重启应用")
                else:
                    self._show_toast("❌ 导入失败")

            ctk.CTkButton(
                btn_frame, text="确认导入", width=110, height=34,
                font=ui.F(t, 12),
                fg_color=t.btn_primary, text_color=t.btn_primary_text,
                corner_radius=10, command=confirm,
            ).pack(side="left", padx=10)

    def _clear_data(self):
        """清空数据（二次确认）。"""
        t = self._theme
        win = ctk.CTkToplevel(self)
        win.title("⚠️ 清空数据")
        win.geometry("380x210")
        win.resizable(False, False)
        win.attributes("-topmost", True)
        win.configure(fg_color=t.bg_color)

        ctk.CTkLabel(
            win,
            text="⚠️ 确定要清空所有数据吗？",
            font=ui.F(t, 16, "bold"),
            text_color=t.btn_danger,
        ).pack(pady=(26, 6))

        ctk.CTkLabel(
            win,
            text="所有日记、小狗状态、设置都将被重置！\n此操作不可撤销！",
            font=ui.F(t, 12),
            text_color=t.text_hint,
        ).pack(pady=(6, 16))

        btn_frame = ctk.CTkFrame(win, fg_color="transparent")
        btn_frame.pack()

        ctk.CTkButton(
            btn_frame, text="取消", width=100, height=36,
            font=ui.F(t, 13),
            fg_color=t.btn_secondary, text_color=t.btn_secondary_text,
            corner_radius=10, command=win.destroy,
        ).pack(side="left", padx=10)

        def confirm():
            clear_all_data()
            win.destroy()
            self._show_toast("✅ 所有数据已清空")

        ctk.CTkButton(
            btn_frame, text="确认清空", width=100, height=36,
            font=ui.F(t, 13),
            fg_color=t.btn_danger, text_color="#FFFFFF",
            corner_radius=10, command=confirm,
        ).pack(side="left", padx=10)

    def _replay_intro(self):
        app = self.winfo_toplevel()
        if hasattr(app, "replay_intro"):
            app.replay_intro()

    def _save_game(self):
        app = self.winfo_toplevel()
        if hasattr(app, "show_save_dialog"):
            app.show_save_dialog()

    def _show_toast(self, message: str):
        """简单的 toast 提示。"""
        t = self._theme
        toast = ctk.CTkLabel(
            self,
            text=f"  {message}  ",
            font=ui.F(t, 13, "bold"),
            text_color=t.btn_primary_text,
            fg_color=t.accent,
            corner_radius=12,
        )
        toast.place(relx=0.5, rely=0.9, anchor="center")
        self.after(2500, toast.destroy)

    def refresh_theme(self, theme: Theme):
        self._theme = theme
