"""共享治愈组件 —— 统一卡片 / 药丸 chip / 分节标题 / 小狗气泡。

把各页面重复的视觉样式集中到这里，保证整站一致、代码精简。
全部基于 Theme 设计令牌（见 theme.py）。
"""

from __future__ import annotations

import customtkinter as ctk

from .theme import Theme


# 字号缩放留作 1.0：整体放大由 app.py 的 widget/window scaling 统一负责，
# 避免与系统缩放叠加导致字号过大、溢出容器。
FONT_SCALE = 1.0


def F(theme: Theme, size: int = 13, weight: str = "normal") -> ctk.CTkFont:
    """统一字体构造。整体放大由 CustomTkinter widget scaling 负责。"""
    scaled = max(8, round(size * FONT_SCALE))
    return ctk.CTkFont(family=theme.font_family, size=scaled, weight=weight)


def card(parent, theme: Theme, **kw) -> ctk.CTkFrame:
    """带柔和描边 + 暖白底的卡片（纸感）。

    CustomTkinter 无真实投影，用 1px 暖色描边营造层次。
    """
    defaults = dict(
        fg_color=theme.card_color,
        corner_radius=theme.radius_card,
        border_width=1,
        border_color=theme.card_border,
    )
    defaults.update(kw)
    return ctk.CTkFrame(parent, **defaults)


def soft_card(parent, theme: Theme, **kw) -> ctk.CTkFrame:
    """内嵌式柔底块（比卡片更「退后」），用于输入框/回应等区块。"""
    defaults = dict(
        fg_color=theme.chip_bg,
        corner_radius=theme.radius_btn,
        border_width=0,
    )
    defaults.update(kw)
    return ctk.CTkFrame(parent, **defaults)


def section_title(parent, theme: Theme, text: str, hint: str | None = None) -> ctk.CTkFrame:
    """分节标题（小标题 + 可选副提示），左对齐一行。"""
    row = ctk.CTkFrame(parent, fg_color="transparent")
    ctk.CTkLabel(
        row, text=text,
        font=F(theme, 13, "bold"),
        text_color=theme.text_primary,
    ).pack(side="left")
    if hint:
        ctk.CTkLabel(
            row, text=hint,
            font=F(theme, 10),
            text_color=theme.text_hint,
        ).pack(side="left", padx=(8, 0), pady=(2, 0))
    return row


def divider(parent, theme: Theme, height: int = 1) -> ctk.CTkFrame:
    """柔和分隔线。"""
    return ctk.CTkFrame(parent, height=height, fg_color=theme.divider)


class Chip(ctk.CTkButton):
    """统一的「软药丸」chip，用于主心情/副心情/事件选择。

    选中态由页面调用 set_selected() 控制（页面负责单选/多选逻辑与数据）。
    """

    def __init__(
        self,
        master,
        theme: Theme,
        text: str,
        icon=None,
        multi: bool = False,
        command=None,
        height: int = 32,
        font_size: int = 11,
        **kw,
    ):
        self._theme = theme
        self._selected = False
        self._multi = multi
        # 自适应缩字：CTkButton 不换行，长中文（如「买到喜欢的东西」）超出
        # chip 宽度时自动把字号缩到刚好容纳为止，避免两端被裁。
        self._full_text = text
        self._base_font_size = font_size
        self._cur_font_size = font_size
        self._icon_pad = (icon._size[0] + 10) if getattr(icon, "_size", None) else 0
        self._fit_pending = False
        defaults = dict(
            text=text,
            image=icon,
            compound="left",
            font=F(theme, font_size),
            fg_color=theme.chip_bg,
            text_color=theme.chip_text,
            hover_color=theme.chip_hover,
            corner_radius=theme.radius_chip,
            border_width=0,
            height=height,
            anchor="center",
        )
        defaults.update(kw)
        super().__init__(master, command=command, **defaults)
        self.bind("<Configure>", self._fit_text, add="+")
        self.bind("<Map>", self._fit_text, add="+")
        self.after(60, self._fit_text)

    def _fit_text(self, _event=None) -> None:
        """按当前宽度把字号缩到刚好容纳，保证文字完整不被裁。

        CTkButton 的文字按「字号×有效缩放」渲染、却按缩放后的 canvas 宽裁切，
        等价于「逻辑文字宽 > 逻辑 chip 宽」即裁切。measure() 返回逻辑宽度，
        winfo_width() 返回缩放后宽度，故用 _reverse_widget_scaling 还原成逻辑再比较。
        """
        if self._fit_pending:
            return
        try:
            width_logical = self._reverse_widget_scaling(self.winfo_width())
        except Exception:
            return
        if width_logical <= 1:
            return
        avail = width_logical - 14 - self._icon_pad
        self._fit_pending = True
        try:
            size = self._base_font_size
            fnt = ctk.CTkFont(family=self._theme.font_family, size=size)
            while size > 8 and fnt.measure(self._full_text) > avail:
                size -= 1
                fnt.configure(size=size)
            if size != self._cur_font_size:
                self._cur_font_size = size
                self.configure(font=F(self._theme, size))
        except Exception:
            pass
        finally:
            self._fit_pending = False

    def set_selected(self, selected: bool) -> None:
        """切换选中视觉态（实心 accent + 反色字）。"""
        t = self._theme
        self._selected = selected
        if selected:
            self.configure(
                fg_color=t.chip_selected_bg,
                text_color=t.chip_selected_text,
                hover_color=t.accent_dark,
            )
        else:
            self.configure(
                fg_color=t.chip_bg,
                text_color=t.chip_text,
                hover_color=t.chip_hover,
            )

    @property
    def is_selected(self) -> bool:
        return self._selected


def speech_bubble(parent, theme: Theme, text: str = "", wraplength: int = 760):
    """小狗回应气泡。返回 (frame, label)，页面持有 label 以更新文字。"""
    t = theme
    frame = ctk.CTkFrame(
        parent,
        fg_color=t.bubble_bg,
        corner_radius=t.radius_btn,
        border_width=1,
        border_color=t.bubble_border,
    )
    head = ctk.CTkFrame(frame, fg_color="transparent")
    head.pack(fill="x", padx=16, pady=(12, 2))
    ctk.CTkLabel(
        head, text="🐾 小狗说",
        font=F(t, 11, "bold"),
        text_color=t.accent_dark,
    ).pack(side="left")

    label = ctk.CTkLabel(
        frame, text=text or "（小狗安静地等你记录今天）",
        font=F(t, 12),
        text_color=t.text_primary,
        wraplength=wraplength, justify="left", anchor="w",
    )
    label.pack(fill="x", padx=16, pady=(2, 14), anchor="w")
    return frame, label
