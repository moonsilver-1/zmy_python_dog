"""MoodPaws 主应用入口。

启动流程：DPI → 窗口 → 数据库 → 启动画面(splash) →
（首次）开场剧情 + 命名 → 主界面（顶部状态栏 + 侧边栏 + 内容区）。
游戏时钟驱动小狗数值衰减与背景昼夜；日记始终用现实日期。
"""

import sys
import time
import customtkinter as ctk

from .database import init_db, get_setting, set_setting, update_dog_status
from .theme import apply_theme_to_ctk, ART_STYLES, PERIOD_STYLE
from .backgrounds import make_background_image
from .game_clock import CLOCK, SPEED_LABELS
from .bgm import BGM
from . import ui
from . import pet_engine
from .story import IntroView
from .splash import SplashView
from .pages.home_page import HomePage
from .pages.dog_page import DogPage
from .pages.diary_page import DiaryPage
from .pages.stats_page import StatsPage
from .pages.settings_page import SettingsPage
from .pages.achievements_page import AchievementsPage


# ── Windows DPI ─────────────────────────────────────────────
if sys.platform == "win32":
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


class MoodPawsApp(ctk.CTk):
    """MoodPaws 主窗口。"""

    WINDOW_WIDTH = 1100
    WINDOW_HEIGHT = 720
    SIDEBAR_WIDTH = 180
    UI_ZOOM = 1.5
    # 有效缩放上限：UI_ZOOM 会与系统 DPI 叠加（如 1.5×2.0=3.0），过高会让
    # 整个界面按 2~3 倍渲染而卡顿；过低又会让字太小、读不清。
    # _apply_scaling_cap 会把有效缩放压到这个值（2.2 ≈ 清晰与流畅的平衡点，
    # 相比原始 3.0 仍省约 46% 渲染量）。
    SCALING_CAP = 2.2
    GAME_TICK_MS = 500

    def __init__(self):
        super().__init__()

        ctk.set_widget_scaling(self.UI_ZOOM)
        ctk.set_window_scaling(self.UI_ZOOM)

        self.title("MoodPaws · 小狗陪你写心情日记")
        self.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}")
        self.minsize(820, 560)

        self.update_idletasks()
        self._apply_scaling_cap()
        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        ww = self.winfo_width() or self.WINDOW_WIDTH
        wh = self.winfo_height() or self.WINDOW_HEIGHT
        x = max(0, (sw - ww) // 2)
        y = max(0, (sh - wh) // 2)
        self.geometry(f"{self.WINDOW_WIDTH}x{self.WINDOW_HEIGHT}+{x}+{y}")

        init_db()

        self._theme_mode = get_setting("theme_mode", "auto")
        self._current_period = self._effective_period()
        self._theme = self._effective_theme()
        self._current_page_key = "home"
        self._main_built = False
        self._last_decay_hours = CLOCK.game_total_hours()

        ctk.set_default_color_theme("blue")
        apply_theme_to_ctk(self._theme)

        self._bg_image = None
        self._bg_resize_job = None
        self._bg_last_size = (0, 0)

        # 启动画面
        self._splash = SplashView(self, on_done=self._after_splash)
        self._splash.pack(fill="both", expand=True)

    def _apply_scaling_cap(self):
        """限制有效缩放上限，避免 UI_ZOOM 与系统 DPI 叠加后渲染过重而卡顿。

        CustomTkinter 的有效缩放 = 设定值 × 系统 DPI 分量。高 DPI 屏上
        1.5×2.0=3.0 会让每个控件都按近 3 倍渲染，列表滚动/切页明显卡顿。
        直接读 get_widget_scaling 拿到「真实有效缩放」（比 winfo_fpixels 探测
        DPI 更可靠，某些环境下二者对不上），据此反推并压到 SCALING_CAP。
        """
        try:
            effective = ctk.ScalingTracker.get_widget_scaling(self)
        except Exception:
            return
        if effective <= 0 or effective <= self.SCALING_CAP:
            return
        # DPI 分量 = 有效缩放 / 设定值；据此反推要设定的缩放，使有效 = CAP
        dpi_component = effective / self.UI_ZOOM
        s = self.SCALING_CAP / dpi_component
        ctk.set_widget_scaling(s)
        ctk.set_window_scaling(s)

    # ── 时段 / 画风 ─────────────────────────────────────
    def _effective_period(self) -> str:
        return CLOCK.game_period()

    def _effective_theme(self):
        mode = self._theme_mode
        if mode in ART_STYLES:
            return ART_STYLES[mode]
        return ART_STYLES[PERIOD_STYLE.get(CLOCK.game_period(), "honey")]

    # ── 启动流程 ────────────────────────────────────────
    def _after_splash(self):
        self._show_main_menu()

    def _show_main_menu(self):
        from .main_menu import MainMenuView
        self._main_menu = MainMenuView(
            self, on_new_game=self._new_game, on_load=self._show_load_dialog,
        )
        self._main_menu.pack(fill="both", expand=True)

    def _destroy_main_menu(self):
        mm = getattr(self, "_main_menu", None)
        if mm is not None:
            try:
                mm.destroy()
            except Exception:
                pass
            self._main_menu = None

    def _new_game(self):
        self._destroy_main_menu()
        self._show_intro()

    def _show_load_dialog(self):
        from .save_dialog import SaveDialog
        SaveDialog(self, mode="load", on_loaded=self._after_load)

    def _after_load(self):
        self._destroy_main_menu()
        self._theme_mode = get_setting("theme_mode", "auto")
        self._theme = self._effective_theme()
        apply_theme_to_ctk(self._theme)
        self._build_main_ui()

    def show_save_dialog(self):
        """供设置页等调用：弹出保存对话框。"""
        from .save_dialog import SaveDialog
        SaveDialog(self, mode="save")

    def _show_intro(self):
        self._intro = IntroView(self, on_finish=self._on_intro_done)
        self._intro.pack(fill="both", expand=True)

    def _on_intro_done(self, names: dict):
        set_setting("username", names["username"])
        set_setting("dog_name", names["dog_name"])
        set_setting("intro_seen", "true")
        update_dog_status(dog_name=names["dog_name"])
        self._build_main_ui()

    # ── 主界面构建 ──────────────────────────────────────
    def _build_main_ui(self):
        self._build_topbar()
        self._build_sidebar()
        self._build_content_area()

        self._pages = {}
        self._create_page("home", HomePage)
        self._create_page("dog", DogPage)
        self._create_page("diary", DiaryPage)
        self._create_page("stats", StatsPage)
        self._create_page("achievements", AchievementsPage)
        self._create_page("settings", SettingsPage)
        self._show_page("home")

        self._refresh_background()
        self._content.bind("<Configure>", self._on_content_resize)

        BGM.rescan()
        if BGM.has_tracks():
            BGM.play()

        self._main_built = True
        self._game_tick()

    def _build_topbar(self):
        t = self._theme
        bar = ctk.CTkFrame(self, fg_color=t.sidebar_color, height=46, corner_radius=0)
        bar.pack(side="top", fill="x")
        bar.pack_propagate(False)
        self._topbar = bar

        self._clock_label = ctk.CTkLabel(
            bar, text="🕐 " + CLOCK.game_time_str(),
            font=ui.F(t, 12, "bold"), text_color=t.text_primary,
        )
        self._clock_label.pack(side="left", padx=18)

        ctk.CTkLabel(bar, text="流速", font=ui.F(t, 11),
                     text_color=t.text_hint).pack(side="left", padx=(0, 6))
        self._speed_btn = ctk.CTkButton(
            bar, text=SPEED_LABELS[CLOCK.speed()], width=84, height=30,
            font=ui.F(t, 11, "bold"), fg_color=t.accent, text_color="#FFFFFF",
            hover_color=t.accent_dark, corner_radius=14,
            command=self._cycle_speed,
        )
        self._speed_btn.pack(side="left")

        self._bgm_name = ctk.CTkLabel(
            bar, text="🎵 " + BGM.current_name(), font=ui.F(t, 10),
            text_color=t.text_hint,
        )
        self._bgm_name.pack(side="right", padx=(6, 8))
        self._bgm_btn = ctk.CTkButton(
            bar, text=self._bgm_btn_text(), width=96, height=30,
            font=ui.F(t, 11), fg_color=t.btn_secondary,
            text_color=t.btn_secondary_text, hover_color=t.accent_light,
            corner_radius=14, command=self._toggle_bgm,
        )
        self._bgm_btn.pack(side="right", padx=18)

    def _bgm_btn_text(self) -> str:
        return "🔊 音乐 开" if BGM.is_enabled() else "🔇 音乐 关"

    def _cycle_speed(self):
        CLOCK.cycle_speed()
        self._speed_btn.configure(text=SPEED_LABELS[CLOCK.speed()])

    def _toggle_bgm(self):
        BGM.toggle()
        self._bgm_btn.configure(text=self._bgm_btn_text())
        self._bgm_name.configure(text="🎵 " + BGM.current_name())

    def _build_sidebar(self):
        t = self._theme
        self._sidebar = ctk.CTkFrame(self, width=self.SIDEBAR_WIDTH, corner_radius=0,
                                     fg_color=t.sidebar_color)
        self._sidebar.pack(fill="y", side="left")
        self._sidebar.pack_propagate(False)

        logo_frame = ctk.CTkFrame(self._sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", padx=18, pady=(20, 2))
        ctk.CTkLabel(logo_frame, text="🐾", font=ctk.CTkFont(size=22)
                     ).pack(side="left", padx=(0, 8))
        self._logo_label = ctk.CTkLabel(
            logo_frame, text="MoodPaws", font=ui.F(t, 19, "bold"),
            text_color=t.accent_dark,
        )
        self._logo_label.pack(side="left")

        ctk.CTkLabel(self._sidebar, text="小狗陪你写心情日记", font=ui.F(t, 10),
                     text_color=t.text_hint).pack(padx=18, anchor="w", pady=(0, 4))

        ui.divider(self._sidebar, t, 1).pack(fill="x", padx=18, pady=(0, 12))

        self._nav_buttons = {}
        for key, label in [
            ("home", "🏠  今日心情"),
            ("dog", "🐶  小狗小窝"),
            ("diary", "📖  历史日记"),
            ("stats", "📊  心情统计"),
            ("achievements", "🏆  成就"),
            ("settings", "⚙️  设置"),
        ]:
            btn = ctk.CTkButton(
                self._sidebar, text=label, anchor="w", font=ui.F(t, 14),
                fg_color="transparent", text_color=t.nav_text, hover_color=t.nav_hover,
                corner_radius=12, height=44,
                command=lambda k=key: self._show_page(k),
            )
            btn.pack(fill="x", padx=12, pady=3)
            self._nav_buttons[key] = btn

        ctk.CTkLabel(self._sidebar, text="🐾 v2.0 · 治愈养成",
                     font=ui.F(t, 10), text_color=t.text_hint).pack(side="bottom", pady=14)

    def _build_content_area(self):
        t = self._theme
        self._content = ctk.CTkFrame(self, fg_color=t.bg_color, corner_radius=0)
        self._content.pack(fill="both", expand=True, side="right")
        self._bg_label = ctk.CTkLabel(self._content, text="", fg_color="transparent")
        self._bg_label.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._page_container = ctk.CTkFrame(self._content, fg_color="transparent")
        self._page_container.place(relx=0, rely=0, relwidth=1, relheight=1)

    # ── 页面 ────────────────────────────────────────────
    def _create_page(self, key, page_class):
        self._pages[key] = page_class(self._page_container, self._theme)

    def _show_page(self, key: str):
        self._current_page_key = key
        t = self._theme
        for k, page in self._pages.items():
            page.pack_forget()
        if key in self._pages:
            self._pages[key].pack(fill="both", expand=True)
        for k, btn in self._nav_buttons.items():
            if k == key:
                btn.configure(fg_color=t.nav_active_bg, text_color=t.nav_active_text)
            else:
                btn.configure(fg_color="transparent", text_color=t.nav_text)
        if key == "stats":
            self._pages[key]._refresh_all()
        elif key == "achievements":
            if hasattr(self._pages[key], "refresh"):
                self._pages[key].refresh()
        elif key == "dog":
            if hasattr(self._pages[key], "refresh_status"):
                self._pages[key].refresh_status()
        elif key == "diary":
            self._pages[key].refresh_data()

    # ── 背景图 ──────────────────────────────────────────
    def _on_content_resize(self, event):
        w, h = event.width, event.height
        if abs(w - self._bg_last_size[0]) < 8 and abs(h - self._bg_last_size[1]) < 8:
            return
        if self._bg_resize_job is not None:
            self.after_cancel(self._bg_resize_job)
        self._bg_resize_job = self.after(150, self._refresh_background)

    def _refresh_background(self):
        self._bg_resize_job = None
        self.update_idletasks()
        w = max(1, self._content.winfo_width())
        h = max(1, self._content.winfo_height())
        if w < 2 or h < 2:
            self.after(200, self._refresh_background)
            return
        self._bg_last_size = (w, h)
        try:
            pil = make_background_image(self._current_period, w, h)
        except Exception:
            pil = None
        if pil is not None:
            ctk_img = ctk.CTkImage(light_image=pil, dark_image=pil, size=(w, h))
            self._bg_image = ctk_img
            self._bg_label.configure(image=ctk_img, text="")
        else:
            self._bg_label.configure(image=None, text="")

    # ── 游戏时钟 tick ───────────────────────────────────
    def _game_tick(self):
        if not self._main_built:
            return
        prev_hours = CLOCK.game_total_hours()
        period_change = CLOCK.tick(time.monotonic())
        new_hours = CLOCK.game_total_hours()
        delta = new_hours - prev_hours

        if delta >= 0.5:
            pet_engine.apply_decay_hours(delta)
            self._last_decay_hours = new_hours
            dog_page = self._pages.get("dog")
            if self._current_page_key == "dog" and hasattr(dog_page, "refresh_status"):
                dog_page.refresh_status()

        # 更新状态栏
        try:
            self._clock_label.configure(text="🕐 " + CLOCK.game_time_str())
            self._speed_btn.configure(text=SPEED_LABELS[CLOCK.speed()])
            self._bgm_name.configure(text="🎵 " + BGM.current_name())
            self._bgm_btn.configure(text=self._bgm_btn_text())
        except Exception:
            pass

        # 时段变化 → 换背景；auto 画风也跟着换
        if period_change is not None:
            self._current_period = CLOCK.game_period()
            if self._theme_mode not in ART_STYLES:
                self._theme = self._effective_theme()
                apply_theme_to_ctk(self._theme)
                self._apply_theme()
            else:
                self._refresh_background()

        self.after(self.GAME_TICK_MS, self._game_tick)

    # ── 主题应用 ────────────────────────────────────────
    def _restyle_chrome(self):
        t = self._theme
        try:
            self.configure(fg_color=t.bg_color)
            self._content.configure(fg_color=t.bg_color)
            self._sidebar.configure(fg_color=t.sidebar_color)
            self._logo_label.configure(text_color=t.accent_dark)
            self._topbar.configure(fg_color=t.sidebar_color)
            self._clock_label.configure(text_color=t.text_primary)
            self._speed_btn.configure(fg_color=t.accent, hover_color=t.accent_dark)
            self._bgm_btn.configure(fg_color=t.btn_secondary,
                                    text_color=t.btn_secondary_text,
                                    hover_color=t.accent_light)
            self._bgm_name.configure(text_color=t.text_hint)
            for btn in self._nav_buttons.values():
                btn.configure(text_color=t.nav_text, hover_color=t.nav_hover)
        except Exception:
            pass

    def _apply_theme(self):
        self._restyle_chrome()
        for page in self._pages.values():
            page.destroy()
        self._pages.clear()
        self._create_page("home", HomePage)
        self._create_page("dog", DogPage)
        self._create_page("diary", DiaryPage)
        self._create_page("stats", StatsPage)
        self._create_page("achievements", AchievementsPage)
        self._create_page("settings", SettingsPage)
        self._show_page(self._current_page_key)
        self._refresh_background()

    def apply_theme_from_settings(self):
        self._theme_mode = get_setting("theme_mode", "auto")
        self._current_period = self._effective_period()
        self._theme = self._effective_theme()
        apply_theme_to_ctk(self._theme)
        self._apply_theme()

    def replay_intro(self):
        """从设置页触发：销毁主界面，重新播放开场剧情。"""
        self._main_built = False
        for attr in ("_topbar", "_sidebar", "_content"):
            w = getattr(self, attr, None)
            if w is not None:
                try:
                    w.destroy()
                except Exception:
                    pass
        self._pages = {}
        from .story import IntroView
        intro = IntroView(self, on_finish=self._on_intro_done)
        intro.pack(fill="both", expand=True)


def main():
    app = MoodPawsApp()
    app.mainloop()


if __name__ == "__main__":
    main()
