"""启动画面 —— 游戏启动时的 Logo 加载页。

进度条 + 「正在叫醒小狗…」的点点动画，点击任意处可跳过。
"""

import customtkinter as ctk
from .theme import THEME_MORNING as _T
from . import ui


class SplashView(ctk.CTkFrame):
    def __init__(self, master, on_done, duration_ms=2000, **kw):
        super().__init__(master, fg_color=_T.bg_color, **kw)
        self._on_done = on_done
        self._duration = duration_ms
        self._elapsed = 0
        self._step = 0
        self._done = False
        self._tick_after = None
        self._build()
        self._tick()

    def _build(self):
        t = _T
        center = ctk.CTkFrame(self, fg_color="transparent")
        center.place(relx=0.5, rely=0.46, anchor="center")

        ctk.CTkLabel(center, text="🐾", font=ctk.CTkFont(size=96)).pack(pady=(0, 6))
        ctk.CTkLabel(center, text="MoodPaws", font=ui.F(t, 32, "bold"),
                     text_color=t.accent_dark).pack()
        ctk.CTkLabel(center, text="小狗陪你写心情日记", font=ui.F(t, 13),
                     text_color=t.text_secondary).pack(pady=(2, 20))

        self._progress = ctk.CTkProgressBar(center, width=280,
                                            progress_color=t.accent, fg_color=t.chip_bg)
        self._progress.set(0.0)
        self._progress.pack()

        self._status = ctk.CTkLabel(self, text="正在叫醒小狗", font=ui.F(t, 11),
                                    text_color=t.text_hint)
        self._status.place(relx=0.5, rely=0.63, anchor="center")

        ctk.CTkLabel(self, text="点击任意位置可跳过", font=ui.F(t, 9),
                     text_color=t.text_hint).place(relx=0.5, rely=0.92, anchor="center")

        self._bind_skip(self)

    def _bind_skip(self, widget):
        try:
            widget.bind("<Button-1>", lambda e: self._finish())
        except Exception:
            pass
        for ch in widget.winfo_children():
            self._bind_skip(ch)

    def _tick(self):
        if self._done or not self.winfo_exists():
            return
        self._elapsed += 60
        ratio = min(1.0, self._elapsed / self._duration)
        try:
            self._progress.set(ratio)
            dots = "." * (self._step % 4)
            self._status.configure(text=f"正在叫醒小狗{dots}")
        except Exception:
            return
        self._step += 1
        if self._elapsed >= self._duration:
            self._finish()
            return
        self._tick_after = self.after(60, self._tick)

    def _finish(self):
        if self._done:
            return
        self._done = True
        # 取消还没跑完的 tick，避免销毁后报 invalid command name
        if self._tick_after is not None:
            try:
                self.after_cancel(self._tick_after)
            except Exception:
                pass
            self._tick_after = None
        cb = self._on_done
        try:
            self.destroy()
        except Exception:
            pass
        cb()
