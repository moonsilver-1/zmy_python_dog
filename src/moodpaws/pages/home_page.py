"""首页 —— 今日心情记录页。

大图选心情 + 事件分类折叠 + 心情强度滑块（真正算分）+ 照片 + 时光胶囊。
日记始终用现实日期；强度滑块联动 mood/stress/energy 三项分数。
"""

import customtkinter as ctk
from datetime import date
from pathlib import Path
from typing import Optional
from PIL import Image
from tkinter import filedialog
import shutil
import time

from ..theme import Theme, THEMES
from ..game_clock import CLOCK
from .. import ui
from .. import anim
from .. import fortune
from ..mood_library import MOOD_NAMES, MOOD_MAP, get_mood
from ..event_library import CATEGORY_ORDER, CATEGORY_EVENTS, EVENT_MAP, get_event
from ..dog_engine import generate_reply
from .. import pet_engine
from .. import achievements
from ..database import (
    save_diary, update_diary, get_today_diary, get_all_diaries,
    get_dog_status, get_setting,
)


from .. import paths
_PROJECT_ROOT = paths.bundle_root()

_mood_icon_cache: dict = {}
_event_icon_cache: dict = {}

_HOME_DOG_MAP = {
    "happy": "dog_happy", "calm": "dog_calm",
    "worried": "dog_worried", "sleepy": "dog_sleepy",
}

# 主心情 → 氛围粒子 emoji（心情天气）
MOOD_WEATHER = {
    "开心": ("🌸", "⭐", "💛"), "惊喜": ("✨", "🎉", "⭐"),
    "兴奋": ("🎉", "✨", "💫"), "满足": ("🍃", "✨", "💛"),
    "感动": ("💛", "✨", "🌸"), "期待": ("⭐", "✨", "🌙"),
    "平静": ("✨", "🌙", "🍃"),
    "难过": ("💧", "🌧️"), "委屈": ("💧", "🍃"),
    "孤独": ("🍂", "🌙"), "焦虑": ("🍂", "🍃"),
    "愤怒": ("⚡", "🔥"), "疲惫": ("💤", "🌙"),
    "无聊": ("🍃", "💤"),
}


def _get_mood_icon(name, size=28):
    key = f"{name}_{size}"
    if key in _mood_icon_cache:
        return _mood_icon_cache[key]
    mood = MOOD_MAP.get(name)
    if mood and mood.icon_exists:
        try:
            pil = Image.open(str(mood.icon_path))
            img = ctk.CTkImage(light_image=pil, dark_image=pil, size=(size, size))
            _mood_icon_cache[key] = img
            return img
        except Exception:
            pass
    return None


def _get_event_icon(name, size=18):
    key = f"{name}_{size}"
    if key in _event_icon_cache:
        return _event_icon_cache[key]
    ev = EVENT_MAP.get(name)
    if ev and ev.icon_exists:
        try:
            pil = Image.open(str(ev.icon_path))
            img = ctk.CTkImage(light_image=pil, dark_image=pil, size=(size, size))
            _event_icon_cache[key] = img
            return img
        except Exception:
            pass
    return None


_home_dog_cache: dict = {}


def _load_home_dog(state, size=(165, 165)):
    """加载首页狗狗图（按 (state, size) 缓存，避免自适应缩放时反复读盘）。"""
    key = (state, size)
    if key in _home_dog_cache:
        return _home_dog_cache[key]
    name = _HOME_DOG_MAP.get(state, "dog_calm")
    path = _PROJECT_ROOT / "assets" / "dogs" / f"{name}.png"
    if path.exists():
        try:
            img = ctk.CTkImage(light_image=Image.open(path),
                               dark_image=Image.open(path), size=size)
            _home_dog_cache[key] = img
            return img
        except Exception:
            pass
    return None


class HomePage(ctk.CTkFrame):
    """首页：今日心情记录——温柔的心情记录本。"""

    def __init__(self, master, theme: Theme, **kw):
        super().__init__(master, fg_color="transparent", **kw)
        self._theme = theme
        self._existing_id: Optional[int] = None
        self._photo_path = ""
        self._build_ui()
        self._load_today()
        self._weather_job = None
        self._start_weather()

    # ── 构建 ───────────────────────────────────────────
    def _build_ui(self):
        t = self._theme

        greet = ctk.CTkFrame(self, fg_color="transparent")
        greet.pack(fill="x", padx=22, pady=(12, 2))
        period = CLOCK.game_period()
        pt = THEMES.get(period, THEMES["daytime"])
        today_str = date.today().strftime("%Y 年 %m 月 %d 日")
        wdays = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
        weekday = wdays[date.today().weekday()]
        username = get_setting("username", "你")
        ctk.CTkLabel(greet, text=f"📅 {today_str}  ·  {weekday}",
                     font=ui.F(t, 15, "bold"), text_color=t.text_primary
                     ).pack(anchor="w")
        ctk.CTkLabel(greet, text=f"{pt.dog_emoji}  {username}，{pt.greeting}",
                     font=ui.F(t, 11), text_color=t.text_secondary,
                     wraplength=720, justify="left").pack(anchor="w", pady=(2, 0))
        ctk.CTkLabel(
            greet, text=f"🐾 今日爪爪签：{fortune.get_daily_fortune()}",
            font=ui.F(t, 11, "bold"), text_color=t.accent_dark,
            fg_color=t.accent_light, corner_radius=10, anchor="w", justify="left",
            wraplength=820, padx=12, pady=8,
        ).pack(fill="x", pady=(6, 0))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=22, pady=4)
        body.grid_columnconfigure(0, weight=2, minsize=250)
        body.grid_columnconfigure(1, weight=3)
        body.grid_rowconfigure(0, weight=1)

        self._build_left(body)
        self._build_right(body)

        self._reply_frame, self._label_reply = ui.speech_bubble(
            self, t, "小狗在等你记录今天的心情 🐾", wraplength=820,
        )
        self._reply_frame.pack(fill="x", padx=22, pady=(2, 12))

    def _build_left(self, parent):
        t = self._theme
        left_wrap = ctk.CTkFrame(parent, fg_color="transparent")
        left_wrap.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        # 小狗卡占据剩余高度（狗狗图自适应填满），时光胶囊用自然高度不再被拉空
        left_wrap.grid_rowconfigure(0, weight=1)

        # 小狗卡
        dog_card = ui.card(left_wrap, t)
        dog_card.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        dog = get_dog_status()
        dog_name = dog.get("dog_name", "Moon")
        state = dog.get("state") or pet_engine.compute_state(dog)

        # 顶部弹性留白：让狗狗内容垂直居中，避免高窗口下出现一大片空
        ctk.CTkFrame(dog_card, fg_color="transparent").pack(expand=True, fill="both")
        halo = ctk.CTkFrame(dog_card, fg_color=t.accent_light, corner_radius=100,
                            width=180, height=180)
        halo.pack(pady=(6, 4))
        halo.pack_propagate(False)
        self._halo_home = halo

        img = _load_home_dog(state, (165, 165))
        self._dog_image_label = ctk.CTkLabel(halo, image=img,
                                             text=("🐶" if img is None else ""),
                                             font=ctk.CTkFont(size=70))
        self._dog_image_label.place(relx=0.5, rely=0.5, anchor="center")
        self._breathe = anim.Breathe(self._dog_image_label, base_rely=0.5, amp=0.02)
        self._breathe.start()

        self._label_dog_name = ctk.CTkLabel(dog_card, text=dog_name,
                                            font=ui.F(t, 18, "bold"),
                                            text_color=t.text_primary)
        self._label_dog_name.pack(pady=(6, 0))
        self._label_dog_state = ctk.CTkLabel(dog_card, text=self._state_text(state),
                                             font=ui.F(t, 11),
                                             text_color=t.text_secondary)
        self._label_dog_state.pack(pady=(0, 4))
        self._label_dog_paw = ctk.CTkLabel(dog_card,
                                           text=f"🐾 {dog.get('paw_points', 0)} 爪爪积分",
                                           font=ui.F(t, 11, "bold"),
                                           text_color=t.accent_dark)
        self._label_dog_paw.pack(pady=(2, 16))
        # 底部弹性留白（与顶部对称），并把狗狗图绑定到卡片尺寸自适应
        ctk.CTkFrame(dog_card, fg_color="transparent").pack(expand=True, fill="both")
        self._dog_card = dog_card
        self._dog_state_key = state
        dog_card.bind("<Configure>", self._resize_home_dog)

        # 时光胶囊卡
        cap = ui.card(left_wrap, t)
        cap.grid(row=1, column=0, sticky="nsew")
        ctk.CTkFrame(cap, fg_color=t.accent, width=4, corner_radius=3
                     ).pack(side="left", fill="y", padx=(14, 0), pady=14)
        cbox = ctk.CTkFrame(cap, fg_color="transparent")
        cbox.pack(side="left", fill="both", expand=True, padx=(12, 14), pady=12)
        ctk.CTkLabel(cbox, text="🕰 时光胶囊", font=ui.F(t, 13, "bold"),
                     text_color=t.text_primary).pack(anchor="w", pady=(0, 4))
        self._label_capsule = ctk.CTkLabel(cbox, text="", font=ui.F(t, 11),
                                           text_color=t.text_secondary,
                                           wraplength=230, justify="left", anchor="w")
        self._label_capsule.pack(anchor="w")
        self._fill_capsule()

    def _resize_home_dog(self, _event=None):
        """让首页狗狗图随卡片大小自适应，填满左侧空间、避免大片留白。"""
        card = getattr(self, "_dog_card", None)
        if card is None:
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
        # 图片占满卡片的同时给名字/状态/积分留出空间，并量化以控制缓存条目
        size = max(130, min(int(min(wlog - 48, hlog - 110)), 340))
        size = max(130, round(size / 8) * 8)
        if getattr(self, "_dog_last_size", None) == size:
            return
        self._dog_last_size = size
        img = _load_home_dog(self._dog_state_key, (size, size))
        if img is not None:
            try:
                self._halo_home.configure(width=size + 18, height=size + 18)
                self._dog_image_label.configure(image=img)
            except Exception:
                pass

    def _fill_capsule(self):
        today = date.today()
        try:
            last_year = date(today.year - 1, today.month, today.day)
        except ValueError:
            last_year = None
        rec = get_today_diary(last_year.isoformat()) if last_year else None
        if rec:
            txt = (f"一年前的今天（{last_year.strftime('%m月%d日')}），"
                   f"你的心情是「{rec['mood']}」。")
            if rec.get("diary_text"):
                body = rec["diary_text"][:50]
                txt += "\n" + body + ("…" if len(rec["diary_text"]) > 50 else "")
        else:
            recent = get_all_diaries(limit=1)
            if recent:
                r = recent[0]
                txt = f"上次记录是在 {r['date']}，那时你的心情是「{r['mood']}」。"
            else:
                txt = "这是你和小狗的第一篇日记～以后这里会存着好多好多回忆。"
        self._label_capsule.configure(text=txt)

    def _build_right(self, parent):
        t = self._theme
        card = ui.card(parent, t)
        card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        scroll = ctk.CTkScrollableFrame(card, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=14, pady=(14, 8))

        # 主心情（大图按钮）
        ui.section_title(scroll, t, "今天的主心情", "选一个最像今天的").pack(
            anchor="w", pady=(2, 6))
        self._main_mood_var = ctk.StringVar(value="")
        self._mood_buttons: dict = {}
        mf = ctk.CTkFrame(scroll, fg_color="transparent")
        mf.pack(fill="x")
        for c in range(5):
            mf.grid_columnconfigure(c, weight=1, uniform="m")
        for i, name in enumerate(MOOD_NAMES):
            icon = _get_mood_icon(name, 28)
            btn = ctk.CTkButton(
                mf, text=name, image=icon, compound="top",
                font=ui.F(t, 10), fg_color=t.chip_bg, text_color=t.chip_text,
                hover_color=t.chip_hover, corner_radius=14, height=62,
                command=lambda n=name: self._select_main_mood(n),
            )
            btn.grid(row=i // 5, column=i % 5, padx=4, pady=4, sticky="nsew")
            self._mood_buttons[name] = btn

        # 副心情
        ui.section_title(scroll, t, "还有这些心情吗", "可多选").pack(
            anchor="w", pady=(10, 6))
        self._sub_mood_vars: dict = {}
        self._sub_mood_chips: dict = {}
        sf = ctk.CTkFrame(scroll, fg_color="transparent")
        sf.pack(fill="x")
        for c in range(6):
            sf.grid_columnconfigure(c, weight=1, uniform="s")
        for i, name in enumerate(MOOD_NAMES):
            var = ctk.BooleanVar(value=False)
            self._sub_mood_vars[name] = var
            chip = ui.Chip(sf, t, name, multi=True, height=32, font_size=11,
                           command=lambda n=name: self._toggle_sub_mood(n))
            chip.grid(row=i // 6, column=i % 6, padx=3, pady=3, sticky="ew")
            self._sub_mood_chips[name] = chip

        # 事件（分类折叠）—— 每个分类套一个固定 wrapper，chip 容器在 wrapper 内
        # pack/unpack，这样展开的标签紧跟标题，也不受 ScrollableFrame 动态 pack 影响
        ui.section_title(scroll, t, "今天发生了什么", "点击分类展开").pack(
            anchor="w", pady=(10, 4))
        self._event_vars: dict = {}
        self._event_chips: dict = {}
        self._event_cat_frames: dict = {}
        self._event_cat_headers: dict = {}
        self._event_expanded: dict = {}
        for cat in CATEGORY_ORDER:
            events_in = CATEGORY_EVENTS.get(cat, [])
            wrap = ctk.CTkFrame(scroll, fg_color="transparent")
            wrap.pack(fill="x", pady=(4, 0))

            header = ctk.CTkButton(
                wrap, text=f"📂  {cat}  · {len(events_in)}  ▶",
                font=ui.F(t, 11, "bold"), anchor="w",
                fg_color=t.chip_bg, text_color=t.accent_dark,
                hover_color=t.chip_hover, corner_radius=10, height=30,
                command=lambda c=cat: self._toggle_category(c),
            )
            header.pack(fill="x")
            self._event_cat_headers[cat] = header
            self._event_expanded[cat] = False

            cf = ctk.CTkFrame(wrap, fg_color="transparent")
            self._event_cat_frames[cat] = cf
            # 3 列：4 列时 7 字事件名（如「买到喜欢的东西」）会溢出被裁，
            # CTkButton 不支持换行，只能靠加宽列宽来容纳长中文。
            event_cols = 3
            for c in range(event_cols):
                cf.grid_columnconfigure(c, weight=1, uniform="e")
            for i, ename in enumerate(events_in):
                icon = _get_event_icon(ename, 16)
                var = ctk.BooleanVar(value=False)
                self._event_vars[ename] = var
                chip = ui.Chip(cf, t, ename, icon=icon, multi=True,
                               height=34, font_size=11,
                               command=lambda n=ename: self._toggle_event(n))
                chip.grid(row=i // event_cols, column=i % event_cols,
                          padx=4, pady=3, sticky="ew")
                self._event_chips[ename] = chip

        # 心情强度滑块
        ui.section_title(scroll, t, "心情强度", "越满越强烈").pack(
            anchor="w", pady=(12, 4))
        sf2 = ctk.CTkFrame(scroll, fg_color="transparent")
        sf2.pack(fill="x")
        self._intensity_var = ctk.DoubleVar(value=3.0)
        self._intensity_label = ctk.CTkLabel(sf2, text="⭐⭐⭐  3 / 5",
                                             font=ui.F(t, 12, "bold"),
                                             text_color=t.accent_dark)
        self._intensity_label.pack(side="left", padx=(0, 10))
        self._intensity_slider = ctk.CTkSlider(
            sf2, from_=1, to=5, number_of_steps=4,
            progress_color=t.accent, fg_color=t.chip_bg,
            button_color=t.accent, button_hover_color=t.accent_dark,
            command=self._on_intensity,
        )
        self._intensity_slider.set(3.0)
        self._intensity_slider.pack(side="left", fill="x", expand=True)

        # 日记 + 照片
        ui.section_title(scroll, t, "今天想写点什么").pack(anchor="w", pady=(12, 6))
        self._diary_text = ctk.CTkTextbox(
            scroll, height=80, font=ui.F(t, 12),
            fg_color=t.chip_bg, text_color=t.text_primary,
            border_width=1, border_color=t.card_border, corner_radius=10,
        )
        self._diary_text.pack(fill="x", pady=(0, 6))

        photo_row = ctk.CTkFrame(scroll, fg_color="transparent")
        photo_row.pack(fill="x", pady=(0, 6))
        ctk.CTkButton(photo_row, text="📷 添加照片", width=110, height=34,
                      font=ui.F(t, 11), fg_color=t.btn_secondary,
                      text_color=t.btn_secondary_text, hover_color=t.accent_light,
                      corner_radius=10, command=self._pick_photo).pack(side="left")
        self._photo_thumb = ctk.CTkLabel(photo_row, text="", fg_color="transparent")
        self._photo_thumb.pack(side="left", padx=10)

        ctk.CTkButton(
            scroll, text="💾  保存今日记录", font=ui.F(t, 14, "bold"),
            fg_color=t.btn_primary, text_color=t.btn_primary_text,
            hover_color=t.accent_dark, corner_radius=t.radius_btn, height=42,
            command=self._save,
        ).pack(fill="x", pady=(6, 8))

    # ── 选择逻辑 ───────────────────────────────────────
    def _select_main_mood(self, name):
        self._main_mood_var.set(name)
        t = self._theme
        for n, btn in self._mood_buttons.items():
            if n == name:
                btn.configure(fg_color=t.accent, text_color="#FFFFFF",
                              hover_color=t.accent_dark)
            else:
                btn.configure(fg_color=t.chip_bg, text_color=t.chip_text,
                              hover_color=t.chip_hover)

    def _toggle_sub_mood(self, name):
        var = self._sub_mood_vars.get(name)
        chip = self._sub_mood_chips.get(name)
        if var is None:
            return
        ns = not var.get()
        var.set(ns)
        if chip:
            chip.set_selected(ns)

    def _toggle_event(self, name):
        var = self._event_vars.get(name)
        chip = self._event_chips.get(name)
        if var is None:
            return
        ns = not var.get()
        var.set(ns)
        if chip:
            chip.set_selected(ns)

    def _toggle_category(self, cat):
        expanded = not self._event_expanded[cat]
        self._event_expanded[cat] = expanded
        header = self._event_cat_headers[cat]
        n = len(CATEGORY_EVENTS.get(cat, []))
        header.configure(text=f"📂  {cat}  · {n}  " + ("▼" if expanded else "▶"))
        frame = self._event_cat_frames[cat]
        if expanded:
            frame.pack(fill="x", padx=2, pady=(2, 4))
        else:
            frame.pack_forget()

    def _on_intensity(self, val):
        v = int(round(float(val)))
        self._intensity_var.set(v)
        self._intensity_label.configure(text="⭐" * v + f"  {v} / 5")

    def _pick_photo(self):
        path = filedialog.askopenfilename(
            title="选一张今天的照片",
            filetypes=[("图片", "*.png *.jpg *.jpeg *.gif *.bmp")],
        )
        if not path:
            return
        photos_dir = paths.photos_dir()
        ext = Path(path).suffix or ".png"
        fname = f"{int(time.time())}_{Path(path).stem}{ext}"
        dest = photos_dir / fname
        try:
            shutil.copy(path, dest)
        except Exception:
            return
        self._photo_path = fname
        self._show_photo_thumb(dest)

    def _show_photo_thumb(self, path):
        try:
            pil = Image.open(path).resize((64, 64))
            img = ctk.CTkImage(light_image=pil, dark_image=pil, size=(64, 64))
            self._photo_thumb.configure(image=img, text="")
            self._photo_thumb.image = img
        except Exception:
            self._photo_thumb.configure(text="📷", image="")

    @staticmethod
    def _state_text(state):
        return {
            "happy": "😊 小狗很开心", "worried": "😟 小狗有点担心你",
            "sleepy": "😴 小狗困了", "calm": "😌 小狗很平静",
        }.get(state, "😌 小狗很平静")

    @staticmethod
    def _compute_scores(main_mood, sub_moods, events, intensity):
        md = get_mood(main_mood)
        mult = 0.6 + intensity * 0.2
        mood = 50 + md.mood_score_delta * mult
        stress = 30 + md.stress_delta * mult
        energy = 60 + md.energy_delta * mult
        for sm in sub_moods:
            s = get_mood(sm)
            mood += s.mood_score_delta * 0.5
            stress += s.stress_delta * 0.5
            energy += s.energy_delta * 0.5
        for e in events:
            ev = get_event(e)
            mood += ev.mood_delta
            stress += ev.stress_delta
            energy += ev.energy_delta
        return (max(0, min(100, int(round(mood)))),
                max(0, min(100, int(round(stress)))),
                max(0, min(100, int(round(energy)))))

    # ── 加载今日 ───────────────────────────────────────
    def _load_today(self):
        record = get_today_diary(date.today().isoformat())
        if record is None:
            return
        self._existing_id = record["id"]
        self._select_main_mood(record["mood"])
        for sm in record.get("sub_moods", []):
            if sm in self._sub_mood_vars:
                self._sub_mood_vars[sm].set(True)
                self._sub_mood_chips[sm].set_selected(True)
        for ev in record.get("events", []):
            if ev in self._event_vars:
                self._event_vars[ev].set(True)
                self._event_chips[ev].set_selected(True)
        if record.get("diary_text"):
            self._diary_text.insert("1.0", record["diary_text"])
        if record.get("dog_reply"):
            self._label_reply.configure(text=record["dog_reply"])
        if record.get("photo_path"):
            self._photo_path = record["photo_path"]
            p = paths.photos_dir() / self._photo_path
            if p.exists():
                self._show_photo_thumb(p)

    # ── 保存 ───────────────────────────────────────────
    def _save(self):
        main_mood = self._main_mood_var.get()
        if not main_mood:
            self._label_reply.configure(text="🐶 请先选一个今天的主心情哦！")
            return
        sub_moods = [n for n, v in self._sub_mood_vars.items() if v.get()]
        events = [n for n, v in self._event_vars.items() if v.get()]
        diary_text = self._diary_text.get("1.0", "end-1c").strip()
        intensity = int(round(self._intensity_var.get()))
        period = CLOCK.game_period()
        username = get_setting("username", "")

        mood_score, stress_score, energy_score = self._compute_scores(
            main_mood, sub_moods, events, intensity
        )

        result = generate_reply(
            mood_name=main_mood, sub_moods=sub_moods, event_names=events,
            diary_text=diary_text, period=period, username=username,
        )

        today_str = date.today().isoformat()
        if self._existing_id:
            update_diary(
                diary_id=self._existing_id, mood=main_mood, sub_moods=sub_moods,
                events=events, diary_text=diary_text,
                mood_score=mood_score, stress_score=stress_score, energy_score=energy_score,
                dog_reply=result["dog_reply"], time_period=period, photo_path=self._photo_path,
            )
        else:
            rid = save_diary(
                date_str=today_str, time_period=period, mood=main_mood,
                sub_moods=sub_moods, events=events, diary_text=diary_text,
                mood_score=mood_score, stress_score=stress_score, energy_score=energy_score,
                dog_reply=result["dog_reply"], photo_path=self._photo_path,
            )
            self._existing_id = rid

        # 心情联动小狗数值 + 刷新显示
        pet_engine.apply_diary_influence(mood_score, energy_score)
        self._label_dog_state.configure(text=self._state_text(result["dog_state"]))
        dog = get_dog_status()
        self._label_dog_paw.configure(text=f"🐾 {dog.get('paw_points', 0)} 爪爪积分")

        self._label_reply.configure(text=result["dog_reply"])
        anim.burst_hearts(self._dog_image_label, relx=0.5, rely=0.5, count=4)

        # 成就检查
        newly = achievements.check_new_unlocks()
        if newly:
            _, _, name, desc = newly[0]
            anim.celebrate(self, relx=0.5, rely=0.4)
            self._label_reply.configure(text=f"🎉 解锁新成就：【{name}】\n{desc}")

        self._show_toast("✅ 今日记录已保存")

    def _start_weather(self):
        try:
            self._weather_job = self.winfo_toplevel().after(2500, self._weather_tick)
        except Exception:
            pass

    def _weather_tick(self):
        if not self.winfo_exists():
            return
        mood = self._main_mood_var.get()
        emojis = MOOD_WEATHER.get(mood, ("✨", "🐾", "🍃"))
        try:
            anim.burst_hearts(self._halo_home, relx=0.5, rely=0.5,
                              emojis=emojis, count=1, ms=1500)
        except Exception:
            pass
        try:
            self._weather_job = self.winfo_toplevel().after(2800, self._weather_tick)
        except Exception:
            pass

    def _show_toast(self, message: str):
        t = self._theme
        toast = ctk.CTkLabel(
            self, text=f"  {message}  ",
            font=ui.F(t, 14, "bold"),
            text_color=t.btn_primary_text, fg_color=t.accent,
            corner_radius=14,
        )
        toast.place(relx=0.5, rely=0.5, anchor="center")
        self.after(2200, toast.destroy)

    def refresh_theme(self, theme: Theme):
        self._theme = theme
