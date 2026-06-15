"""开场剧情 —— SLG 风格的分镜对话 + 命名。

首次进入时展示：清晨 → 敲门 → 开门 → 盒子 → 一只小狗 → 命名 → 故事开始。
打字机逐字显示台词，点击推进。命名步骤让玩家输入自己的名字（默认 silver）
和小狗的名字（默认 Moon）。
"""

import customtkinter as ctk
from pathlib import Path
from PIL import Image
from typing import Optional, Callable

from .theme import THEME_MORNING as _T
from . import ui
from . import anim


_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def _load_dog(img_name: str, size=(200, 200)) -> Optional[ctk.CTkImage]:
    p = _PROJECT_ROOT / "assets" / "dogs" / f"{img_name}.png"
    if p.exists():
        try:
            im = Image.open(p)
            return ctk.CTkImage(light_image=im, dark_image=im, size=size)
        except Exception:
            pass
    return None


# 开场分镜。type=dialogue 走打字机；type=input 走命名输入。
INTRO_SCENES = [
    {"deco": "🌅", "speaker": "", "text": "清晨的阳光透过窗帘的缝隙，悄悄洒在你的床头。"},
    {"deco": "🌅", "speaker": "", "text": "你迷迷糊糊地翻了个身，总觉得……今天好像有什么不一样。"},
    {"deco": "🚪", "speaker": "叮咚——", "text": "门外传来一阵轻轻的、带着点犹豫的敲门声。"},
    {"deco": "🚪", "speaker": "你", "text": "「这么早，会是谁呢？」你披上外套，慢慢走向门口。"},
    {"deco": "🚪", "speaker": "", "text": "你拉开门——门外却空无一人。"},
    {"deco": "📦", "speaker": "", "text": "只有一个系着蝴蝶结的小纸盒，安安静静地坐在门口。"},
    {"deco": "📦", "speaker": "你", "text": "你把它小心翼翼地捧进屋里，轻轻掀开了盖子……"},
    {"dog": "dog_lookup", "deco": "📦",
     "speaker": "？", "text": "盒子里，蜷着一只毛茸茸的小家伙。它抬起头，用湿漉漉的眼睛望着你。"},
    {"dog": "dog_paw", "deco": "📦",
     "speaker": "？", "text": "「汪……」它轻轻叫了一声，用小爪子扒了扒盒子边缘，像在跟你打招呼。"},
    {"dog": "dog_lookup", "deco": "💛",
     "speaker": "", "text": "它的尾巴尖，试探性地、慢慢地，摇了一下。"},
    {"dog": "dog_lookup", "deco": "💛",
     "speaker": "", "text": "好像……它是特意来找你的。"},
    {"type": "input"},
    {"dog": "dog_wagtail", "deco": "🎉",
     "speaker": "{dog}", "text": "「汪！」{dog}开心地摇着尾巴，正式成为了你的家人。"},
    {"dog": "dog_happy", "deco": "🐾",
     "speaker": "",
     "text": "就这样，在这样一个平凡的清晨，你和一个毛茸茸的小生命，开始了属于你们的故事。"},
    {"dog": "dog_happy", "deco": "✨", "speaker": "",
     "text": "—— MoodPaws · 故事开始 ——"},
]


def _interp(s: str, names: dict) -> str:
    return (s or "").replace("{dog}", names["dog_name"]).replace("{user}", names["username"])


class IntroView(ctk.CTkFrame):
    """开场剧情全屏视图。完成后调用 on_finish({'username','dog_name'})。"""

    def __init__(self, master, on_finish: Callable[[dict], None], **kw):
        super().__init__(master, fg_color=_T.bg_color, **kw)
        self._on_finish = on_finish
        self._idx = 0
        self._typing = False
        self._typing_full = ""
        self._typing_pos = 0
        self._typing_job = None
        self._names = {"username": "silver", "dog_name": "Moon"}
        self._build()
        self._render_scene()

    # ── 构建 ───────────────────────────────────────────
    def _build(self):
        t = _T
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=24, pady=(18, 0))
        ctk.CTkLabel(top, text="🐾 MoodPaws", font=ui.F(t, 15, "bold"),
                     text_color=t.accent_dark).pack(side="left")
        ctk.CTkLabel(top, text="点击屏幕继续", font=ui.F(t, 10),
                     text_color=t.text_hint).pack(side="right")

        # 立绘舞台
        self._stage = ctk.CTkFrame(self, fg_color="transparent")
        self._stage.pack(fill="both", expand=True)
        self._stage.pack_propagate(False)

        self._deco_label = ctk.CTkLabel(self._stage, text="🌅", font=ctk.CTkFont(size=72))
        self._deco_label.place(relx=0.5, rely=0.16, anchor="center")

        self._halo = ctk.CTkFrame(self._stage, fg_color=t.accent_light, corner_radius=120,
                                  width=240, height=240)
        self._halo.place(relx=0.5, rely=0.52, anchor="center")
        self._halo.pack_propagate(False)

        self._dog_label = ctk.CTkLabel(self._halo, text="🐶", font=ctk.CTkFont(size=90),
                                       fg_color="transparent")
        self._dog_label.place(relx=0.5, rely=0.5, anchor="center")
        self._breathe = anim.Breathe(self._dog_label, base_rely=0.5, amp=0.03)
        self._breathe.start()

        # 对话框
        self._dialog = ctk.CTkFrame(self, fg_color=t.card_color, corner_radius=18,
                                    border_width=1, border_color=t.card_border)
        self._dialog.pack(fill="x", padx=24, pady=(0, 24))

        self._speaker_var = ctk.CTkLabel(self._dialog, text="", font=ui.F(t, 13, "bold"),
                                         text_color=t.accent_dark)
        self._speaker_var.pack(anchor="w", padx=18, pady=(14, 2))

        self._line = ctk.CTkLabel(self._dialog, text="", font=ui.F(t, 14),
                                  text_color=t.text_primary, wraplength=920,
                                  justify="left", anchor="w", height=56)
        self._line.pack(fill="x", padx=18, pady=(0, 6))

        self._hint = ctk.CTkLabel(self._dialog, text="点击继续 ▼",
                                  font=ui.F(t, 10), text_color=t.text_hint)
        self._hint.pack(anchor="e", padx=18, pady=(0, 12))

        self._bind_advance()

    def _bind_advance(self):
        targets = [self, self._stage, self._deco_label, self._halo,
                   self._dog_label, self._dialog, self._speaker_var,
                   self._line, self._hint]
        for w in targets:
            try:
                w.bind("<Button-1>", lambda e: self._on_advance())
            except Exception:
                pass

    # ── 渲染一帧 ───────────────────────────────────────
    def _render_scene(self):
        scene = INTRO_SCENES[self._idx]
        if scene.get("type") == "input":
            self._show_input()
            return

        deco = scene.get("deco")
        if deco:
            self._deco_label.configure(text=deco)

        dog_img_name = scene.get("dog")
        if dog_img_name:
            img = _load_dog(dog_img_name, (200, 200))
            self._dog_label.configure(image=(img or None), text=("" if img else "🐶"))

        sp = _interp(scene.get("speaker", ""), self._names)
        text = _interp(scene.get("text", ""), self._names)
        self._speaker_var.configure(text=sp if sp else "　")
        self._hint.configure(text="点击继续 ▼")
        self._type(text)

    def _type(self, full: str):
        if self._typing_job is not None:
            try:
                self.after_cancel(self._typing_job)
            except Exception:
                pass
        self._typing_full = full
        self._typing_pos = 0
        self._typing = True
        self._line.configure(text="")
        self._tick_type()

    def _tick_type(self):
        if self._typing_pos >= len(self._typing_full):
            self._typing = False
            self._typing_job = None
            return
        self._typing_pos += 1
        self._line.configure(text=self._typing_full[:self._typing_pos])
        self._typing_job = self.after(38, self._tick_type)

    # ── 推进 ───────────────────────────────────────────
    def _on_advance(self):
        scene = INTRO_SCENES[self._idx]
        if scene.get("type") == "input":
            return  # 输入步骤由按钮推进
        if self._typing:
            if self._typing_job is not None:
                try:
                    self.after_cancel(self._typing_job)
                except Exception:
                    pass
            self._typing_pos = len(self._typing_full)
            self._line.configure(text=self._typing_full)
            self._typing = False
            return
        self._idx += 1
        if self._idx >= len(INTRO_SCENES):
            self._finish()
        else:
            self._render_scene()

    def _show_input(self):
        t = _T
        self._speaker_var.configure(text="　")
        self._line.configure(text="给这只小家伙起个名字吧，也告诉它你叫什么～")
        self._hint.pack_forget()

        img = _load_dog("dog_lookup", (200, 200))
        self._dog_label.configure(image=(img or None), text=("" if img else "🐶"))

        panel = ctk.CTkFrame(self._dialog, fg_color="transparent")
        panel.pack(fill="x", padx=18, pady=(4, 8))

        for label_text, key, default in (("你的名字", "username", "silver"),
                                          ("小狗名字", "dog_name", "Moon")):
            row = ctk.CTkFrame(panel, fg_color="transparent")
            row.pack(fill="x", pady=3)
            ctk.CTkLabel(row, text=label_text, font=ui.F(t, 12),
                         text_color=t.text_secondary, width=90, anchor="w"
                         ).pack(side="left")
            entry = ctk.CTkEntry(row, font=ui.F(t, 13), fg_color=t.chip_bg,
                                 text_color=t.text_primary, border_color=t.card_border,
                                 corner_radius=10)
            entry.pack(side="left", fill="x", expand=True, padx=4)
            entry.insert(0, default)
            entry.bind("<Return>", lambda _: self._confirm_names())
            if key == "username":
                self._entry_user = entry
            else:
                self._entry_dog = entry

        ctk.CTkButton(
            panel, text="这就是我们故事的开头 💛", font=ui.F(t, 14, "bold"),
            fg_color=t.btn_primary, text_color=t.btn_primary_text,
            hover_color=t.accent_dark, corner_radius=t.radius_btn, height=42,
            command=self._confirm_names,
        ).pack(fill="x", pady=(8, 4))

    def _confirm_names(self):
        u = self._entry_user.get().strip() or "silver"
        d = self._entry_dog.get().strip() or "Moon"
        self._names = {"username": u, "dog_name": d}
        # 点一下确认就直接进入主界面，不再继续后续剧情点击
        self._finish()

    def _finish(self):
        try:
            self._breathe.stop()
        except Exception:
            pass
        cb = self._on_finish
        names = dict(self._names)
        try:
            self.destroy()
        except Exception:
            pass
        cb(names)
