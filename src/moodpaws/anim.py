"""可爱动画小工具 —— 呼吸、弹跳、飘字、爱心粒子。

全部基于 tkinter 的 after 循环 + place，不依赖 alpha 通道，
保证在 CustomTkinter 下稳定运行。
"""

import math
import random
import customtkinter as ctk


class Breathe:
    """让一个 place 布局的 widget 持续轻微上下浮动（像在呼吸/发呆）。

    要求目标 widget 用 place 布局（relx/rely），动画通过改 rely 实现。
    """

    def __init__(self, widget, base_rely=0.5, amp=0.02, period_ms=2400, step_ms=45):
        self._w = widget
        self._base = base_rely
        self._amp = amp
        self._period = period_ms
        self._step = step_ms
        self._t = 0.0
        self._running = False
        self._job = None

    def start(self):
        if self._running:
            return
        self._running = True
        self._tick()

    def stop(self):
        self._running = False
        if self._job is not None:
            try:
                self._w.after_cancel(self._job)
            except Exception:
                pass
            self._job = None

    def _tick(self):
        if not self._running:
            return
        try:
            self._t += self._step / self._period * 2 * math.pi
            self._w.place_configure(rely=self._base + self._amp * math.sin(self._t))
        except Exception:
            self._running = False
            return
        self._job = self._w.after(self._step, self._tick)


def bounce(widget, base_rely=0.5, steps=(0.40, 0.56, 0.46, 0.5),
           ms=75, on_done=None):
    """让 widget 跳一下（互动反馈）。结束后恢复 base_rely 并回调 on_done。"""
    queue = list(steps)

    def _step():
        if not queue:
            try:
                widget.place_configure(rely=base_rely)
            except Exception:
                pass
            if on_done:
                on_done()
            return
        rely = queue.pop(0)
        try:
            widget.place_configure(rely=rely)
        except Exception:
            if on_done:
                on_done()
            return
        widget.after(ms, _step)

    _step()


def float_text(parent, text, relx=0.5, rely=0.28, color="#E89B4C",
               size=20, ms=950):
    """在 parent 上飘起一行字（如 +8 ❤️），上升 + 缩小后消失。"""
    lbl = ctk.CTkLabel(
        parent, text=text,
        font=ctk.CTkFont(size=size, weight="bold"),
        text_color=color, fg_color="transparent",
    )
    lbl.place(relx=relx, rely=rely, anchor="center")

    frames = 16
    start_rely, end_rely = rely, rely - 0.16

    def _step(i):
        if i > frames:
            try:
                lbl.place_forget()
                lbl.destroy()
            except Exception:
                pass
            return
        p = i / frames
        try:
            lbl.place_configure(rely=start_rely + (end_rely - start_rely) * p)
            lbl.configure(font=ctk.CTkFont(size=max(9, int(size - 9 * p)), weight="bold"))
        except Exception:
            return
        parent.after(int(ms / frames), lambda: _step(i + 1))

    _step(0)


def burst_hearts(parent, relx=0.5, rely=0.5,
                 emojis=("💕", "✨", "💛", "🐾", "🌟"), count=5, ms=950):
    """从 (relx, rely) 向四周飞散几个 emoji 粒子，可爱反馈。"""

    def _spawn(emoji):
        lbl = ctk.CTkLabel(
            parent, text=emoji,
            font=ctk.CTkFont(size=24),
            fg_color="transparent",
        )
        angle = random.uniform(0, 2 * math.pi)
        dist = random.uniform(0.10, 0.22)
        erlx = relx + math.cos(angle) * dist
        erly = rely + math.sin(angle) * dist - 0.10
        lbl.place(relx=relx, rely=rely, anchor="center")
        frames = 16

        def _step(i):
            if i > frames:
                try:
                    lbl.place_forget()
                    lbl.destroy()
                except Exception:
                    pass
                return
            p = i / frames
            try:
                lbl.place_configure(
                    relx=relx + (erlx - relx) * p,
                    rely=rely + (erly - rely) * p,
                )
                lbl.configure(font=ctk.CTkFont(size=max(8, int(24 - 12 * p))))
            except Exception:
                return
            parent.after(int(ms / frames), lambda: _step(i + 1))

        _step(0)

    for _ in range(count):
        _spawn(random.choice(emojis))


def celebrate(parent, relx=0.5, rely=0.4, text="🎉", ms=1300):
    """更隆重的庆祝（解锁成就用）：大字 + 满屏粒子。"""
    burst_hearts(parent, relx=relx, rely=rely,
                 emojis=("🎉", "🎊", "✨", "⭐", "💛", "🐾"), count=10, ms=ms)
    float_text(parent, text, relx=relx, rely=rely - 0.05,
               color="#E0845C", size=30, ms=ms)
