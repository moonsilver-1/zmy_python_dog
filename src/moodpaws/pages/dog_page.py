"""小狗小窝页 —— 虚拟宠物养成。

五项数值（亲密度/快乐/饱食/体力/清洁）会随互动和时间变化，
爪爪积分持续累积。互动有呼吸动画、弹跳、飘字、爱心粒子，
数值过低时小狗会温柔提醒，解锁成就时还会有庆祝特效。
"""

import customtkinter as ctk
from pathlib import Path
from PIL import Image

from ..theme import Theme
from .. import ui
from .. import anim
from ..database import get_dog_status, get_setting
from ..dog_engine import DOG_ACTIONS, DOG_ACTION_EMOJI
from .. import pet_engine
from .. import achievements
from .. import paths


_PROJECT_ROOT = paths.bundle_root()

_STATE_IMAGE_MAP = {
    "happy": "dog_happy",
    "calm": "dog_calm",
    "worried": "dog_worried",
    "sleepy": "dog_sleepy",
}
_ACTION_IMAGE_MAP = {
    "摸摸小狗": "dog_wagtail",
    "喂小狗": "dog_eating",
    "带小狗散步": "dog_walking",
    "和小狗聊天": "dog_chatting",
    "让小狗睡觉": "dog_sleeping",
    "给小狗洗澡": "dog_bath",
}
_STATE_DESC = {
    "happy": "😊 小狗开心得尾巴摇成了小风扇",
    "worried": "😟 小狗有点挂念你，安静地靠过来",
    "sleepy": "😴 小狗困绵绵的，打着小哈欠",
    "calm": "😌 小狗很安心，蹭着你的手心",
}


_dog_img_cache: dict = {}


def _load_dog_image_by_name(img_name, size=(190, 190)):
    """加载狗狗立绘（按 (名字, 尺寸) 缓存，自适应缩放时避免反复读盘）。"""
    key = (img_name, size)
    if key in _dog_img_cache:
        return _dog_img_cache[key]
    p = _PROJECT_ROOT / "assets" / "dogs" / f"{img_name}.png"
    if p.exists():
        try:
            img = ctk.CTkImage(light_image=Image.open(p), dark_image=Image.open(p), size=size)
            _dog_img_cache[key] = img
            return img
        except Exception:
            pass
    return None


class DogPage(ctk.CTkFrame):
    """小狗小窝页——看得见的陪伴。"""

    def __init__(self, master, theme: Theme, **kw):
        super().__init__(master, fg_color="transparent", **kw)
        self._theme = theme
        self._breathe = None
        self._last_intimacy = get_dog_status().get("intimacy", 50)
        self._build_ui()
        self.refresh_status()

    def _build_ui(self):
        t = self._theme
        dog = get_dog_status()
        dog_name = dog.get("dog_name", "Moon")
        state = dog.get("state", "calm")

        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(fill="x", padx=22, pady=(14, 2))
        ctk.CTkLabel(title_frame, text=f"{dog_name}的小窝",
                     font=ui.F(t, 20, "bold"), text_color=t.text_primary).pack(side="left")
        ctk.CTkLabel(title_frame, text="🏠", font=ctk.CTkFont(size=20)
                     ).pack(side="left", padx=(8, 0))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=22, pady=6)
        body.grid_columnconfigure(0, weight=2, minsize=300)
        body.grid_columnconfigure(1, weight=3)
        body.grid_rowconfigure(0, weight=1)

        # 左卡：立绘 + 数值
        left = ui.card(body, t)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # 顶部弹性留白：把狗狗立绘推到垂直居中
        ctk.CTkFrame(left, fg_color="transparent").pack(expand=True, fill="both")
        self._halo = ctk.CTkFrame(left, fg_color=t.accent_light, corner_radius=120,
                                  width=200, height=200)
        self._halo.pack(pady=(6, 4))
        self._halo.pack_propagate(False)

        self._dog_label = ctk.CTkLabel(self._halo, text="🐶", font=ctk.CTkFont(size=90),
                                       fg_color="transparent")
        self._dog_label.place(relx=0.5, rely=0.5, anchor="center")
        self._breathe = anim.Breathe(self._dog_label, base_rely=0.5, amp=0.025)
        self._breathe.start()
        self._left_card = left
        self._dog_img_name = _STATE_IMAGE_MAP.get(state, "dog_calm")
        left.bind("<Configure>", self._resize_dog)

        self._label_name = ctk.CTkLabel(left, text=dog_name, font=ui.F(t, 20, "bold"),
                                        text_color=t.text_primary)
        self._label_name.pack(pady=(8, 0))
        self._label_state = ctk.CTkLabel(left, text=_STATE_DESC.get(state, _STATE_DESC["calm"]),
                                         font=ui.F(t, 12), text_color=t.text_secondary)
        self._label_state.pack(pady=(0, 4))
        rel_name, rel_emoji = pet_engine.relationship_level(dog.get("intimacy", 50))
        self._label_relation = ctk.CTkLabel(
            left, text=f"{rel_emoji} 你们是：{rel_name}",
            font=ui.F(t, 12, "bold"), text_color=t.accent_dark,
        )
        self._label_relation.pack(pady=(0, 6))
        # 底部弹性留白（与顶部对称）：狗狗居中、五项数值贴底
        ctk.CTkFrame(left, fg_color="transparent").pack(expand=True, fill="both")

        # 五项数值进度条
        stats_box = ctk.CTkFrame(left, fg_color="transparent")
        stats_box.pack(fill="x", padx=22, pady=(4, 2))
        self._stat_bars: dict[str, ctk.CTkProgressBar] = {}
        self._stat_vals: dict[str, ctk.CTkLabel] = {}
        for field in pet_engine.STAT_FIELDS:
            label, emoji = pet_engine.STAT_LABELS[field]
            row = ctk.CTkFrame(stats_box, fg_color="transparent")
            row.pack(fill="x", pady=2)
            ctk.CTkLabel(row, text=f"{emoji} {label}", font=ui.F(t, 11),
                         text_color=t.text_secondary, width=78, anchor="w"
                         ).pack(side="left")
            bar = ctk.CTkProgressBar(row, progress_color=t.accent, fg_color=t.chip_bg,
                                     height=10, corner_radius=6)
            bar.pack(side="left", fill="x", expand=True, padx=6)
            val = ctk.CTkLabel(row, text="70", font=ui.F(t, 10, "bold"),
                               text_color=t.text_hint, width=26)
            val.pack(side="left")
            self._stat_bars[field] = bar
            self._stat_vals[field] = val

        self._label_paw = ctk.CTkLabel(left, text="🐾 0 爪爪积分",
                                       font=ui.F(t, 13, "bold"), text_color=t.accent_dark)
        self._label_paw.pack(pady=(8, 18))

        # 右卡：互动 + 回应
        right = ui.card(body, t)
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        ui.section_title(right, t, "和小狗互动").pack(anchor="w", padx=22, pady=(18, 10))

        btn_frame = ctk.CTkFrame(right, fg_color="transparent")
        btn_frame.pack(fill="x", padx=22)
        for c in range(2):
            btn_frame.grid_columnconfigure(c, weight=1)
        for i, action in enumerate(DOG_ACTIONS.keys()):
            emoji = DOG_ACTION_EMOJI.get(action, "🐾")
            ctk.CTkButton(
                btn_frame, text=f"{emoji}  {action}", font=ui.F(t, 13),
                fg_color=t.btn_secondary, text_color=t.btn_secondary_text,
                hover_color=t.accent_light, corner_radius=14, height=46,
                command=lambda a=action: self._do_action(a),
            ).grid(row=i // 2, column=i % 2, padx=7, pady=6, sticky="nsew")

        self._reply_card, self._label_reply = ui.speech_bubble(
            right, t, f"{dog_name}在等你来陪它玩 🐾", wraplength=440,
        )
        self._reply_card.pack(fill="x", padx=22, pady=(12, 20))

    # ── 互动 ───────────────────────────────────────────
    def _do_action(self, action_name: str):
        username = get_setting("username", "")
        text_fn = DOG_ACTIONS.get(action_name)
        reply = text_fn(username=username) if text_fn else "…"

        # 哄睡时，小狗可能梦到以前写过的日记
        if action_name == "让小狗睡觉":
            dream = self._dog_dream()
            if dream:
                reply += f"\n💤 {dream}"

        result = pet_engine.apply_action(action_name)
        achievements.record_action(action_name)

        msg = reply
        if result.get("hint"):
            msg += "\n" + result["hint"]

        # 关系升级检测
        new_intimacy = result["stats"].get("intimacy", 50)
        old_level = pet_engine.relationship_level(self._last_intimacy)
        new_level = pet_engine.relationship_level(new_intimacy)
        if new_level != old_level and new_intimacy > self._last_intimacy:
            anim.celebrate(self, relx=0.5, rely=0.35)
            msg = f"💞 你们的关系升级啦！现在是【{new_level[0]}】{new_level[1]}\n" + msg
            self._label_relation.configure(text=f"{new_level[1]} 你们是：{new_level[0]}")
        self._last_intimacy = new_intimacy

        self._label_reply.configure(text=msg)

        # 切换互动立绘（按当前卡片大小自适应加载）
        img_name = _ACTION_IMAGE_MAP.get(action_name)
        if img_name:
            self._dog_img_name = img_name
            self._resize_dog()

        # 弹跳 + 飘字 + 粒子
        try:
            self._breathe.stop()
            anim.bounce(self._dog_label, base_rely=0.5, ms=70,
                        on_done=self._breathe.start)
        except Exception:
            pass
        anim.float_text(self._halo, f"+{result.get('paw_gained', 0)} 🐾",
                        relx=0.5, rely=0.15, color=self._theme.accent_dark, size=18)
        anim.burst_hearts(self._halo, relx=0.5, rely=0.5, count=5)

        self._apply_stats(result["stats"])

        # 成就检查
        newly = achievements.check_new_unlocks()
        if newly:
            _, _, name, desc = newly[0]
            anim.celebrate(self, relx=0.5, rely=0.35)
            self._label_reply.configure(text=f"🎉 解锁新成就：【{name}】\n{desc}")

    def _dog_dream(self):
        import random
        from ..database import get_all_diaries
        try:
            diaries = get_all_diaries(limit=60)
        except Exception:
            return None
        texts = [d.get("diary_text", "") for d in diaries if d.get("diary_text")]
        if not texts:
            return None
        t = random.choice(texts).strip()
        if "。" in t:
            sentence = t.split("。")[0] + "。"
        else:
            sentence = t[:30] + ("…" if len(t) > 30 else "")
        return f"小狗梦里好像在念叨：{sentence}"

    def _resize_dog(self, _event=None):
        """让狗狗立绘随左卡大小自适应，配合留白居中显示。"""
        card = getattr(self, "_left_card", None)
        if card is None or not hasattr(self, "_dog_img_name"):
            return
        try:
            w = card.winfo_width()
            h = card.winfo_height()
        except Exception:
            return
        if w < 2 or h < 2:
            return
        try:
            wlog = card._reverse_widget_scaling(w)
            hlog = card._reverse_widget_scaling(h)
        except Exception:
            wlog, hlog = w, h
        # 立绘约占卡片高度 4 成，同时给名字/状态/五项数值留出空间
        size = max(150, min(int(min(wlog - 60, hlog * 0.42)), 240))
        size = max(150, round(size / 8) * 8)
        name = self._dog_img_name
        if getattr(self, "_dog_last", None) == (name, size):
            return
        self._dog_last = (name, size)
        img = _load_dog_image_by_name(name, (size, size))
        if img is not None:
            try:
                self._halo.configure(width=size + 20, height=size + 20)
                self._dog_label.configure(image=img, text="")
            except Exception:
                pass

    # ── 刷新 ───────────────────────────────────────────
    def refresh_status(self):
        dog = get_dog_status()
        dog_name = dog.get("dog_name", "Moon")
        state = dog.get("state") or pet_engine.compute_state(dog)
        self._label_name.configure(text=dog_name)
        self._label_state.configure(text=_STATE_DESC.get(state, _STATE_DESC["calm"]))
        if hasattr(self, "_label_relation"):
            rel_name, rel_emoji = pet_engine.relationship_level(dog.get("intimacy", 50))
            self._label_relation.configure(text=f"{rel_emoji} 你们是：{rel_name}")
        self._dog_img_name = _STATE_IMAGE_MAP.get(state, "dog_calm")
        self._resize_dog()
        self._apply_stats(dog)

    def _apply_stats(self, stats: dict):
        for field in pet_engine.STAT_FIELDS:
            v = max(0, min(100, int(stats.get(field, 70))))
            if field in self._stat_bars:
                self._stat_bars[field].set(v / 100.0)
                self._stat_vals[field].configure(text=str(v))
        self._label_paw.configure(text=f"🐾 {stats.get('paw_points', 0)} 爪爪积分")

    def refresh_theme(self, theme: Theme):
        self._theme = theme
