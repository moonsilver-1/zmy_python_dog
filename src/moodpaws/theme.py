"""昼夜主题系统 —— 根据当前时间自动切换主题。

时间分段：
- 清晨：06:00–10:59
- 白天：11:00–16:59
- 黄昏：17:00–19:59
- 夜晚：20:00–05:59

四套主题统一在「暖橘奶油·蜂蜜牛奶」的治愈暖色家族内，
仅背景温度与点缀做区分，保证整体温馨、统一。
"""

from dataclasses import dataclass
from datetime import datetime
import customtkinter as ctk


@dataclass
class Theme:
    """一个时段的视觉主题。

    既有字段保持兼容；新增字段（chip / nav / bubble / 圆角等）均带默认值，
    便于在不破坏旧引用的前提下统一设计语言。
    """
    name: str
    label: str
    greeting: str
    dog_emoji: str

    # 背景色
    bg_color: str = "#FBF3E9"
    sidebar_color: str = "#F5ECDD"
    card_color: str = "#FFFDF8"
    card_hover: str = "#FCF4E8"

    # 文字色
    text_primary: str = "#4A3B2A"
    text_secondary: str = "#8A7860"
    text_hint: str = "#B5A48C"

    # 强调色
    accent: str = "#E89B4C"
    accent_light: str = "#FBE3C4"
    accent_dark: str = "#C97B3E"

    # 按钮
    btn_primary: str = "#E89B4C"
    btn_primary_text: str = "#FFFFFF"
    btn_secondary: str = "#FBE3C4"
    btn_secondary_text: str = "#8A5A1E"
    btn_danger: str = "#E0806B"

    # 进度条
    progress_bg: str = "#EFE3CE"
    progress_fill: str = "#E89B4C"

    # 时间段标识
    period_key: str = "morning"

    # ── 新增设计令牌（暖系统一）──────────────────────────
    # 卡片柔和描边
    card_border: str = "#ECDDC6"
    # 药丸 chip（主/副心情、事件统一）
    chip_bg: str = "#F7EADB"
    chip_text: str = "#7A6244"
    chip_hover: str = "#F0DCC4"
    chip_selected_bg: str = "#E89B4C"
    chip_selected_text: str = "#FFFFFF"
    # 分隔线
    divider: str = "#ECDDC6"
    # 侧边栏导航
    nav_text: str = "#8A7860"
    nav_hover: str = "#F5ECDD"
    nav_active_bg: str = "#FBE3C4"
    nav_active_text: str = "#B5691E"
    # 小狗回应气泡
    bubble_bg: str = "#FFF6E8"
    bubble_border: str = "#F1D9B0"
    # 统一圆角
    radius_card: int = 18
    radius_chip: int = 14
    radius_btn: int = 12
    # 字体
    font_family: str = "Microsoft YaHei UI"


# ── 四个时段主题 · 暖橘奶油 ────────────────────────────────

THEME_MORNING = Theme(
    name="morning",
    label="清晨",
    greeting="早上好呀，小狗伸了个懒腰，准备陪你开始今天。",
    dog_emoji="🐕",
    bg_color="#FBF3E9",
    sidebar_color="#F5ECDD",
    card_color="#FFFDF8",
    card_hover="#FCF4E8",
    card_border="#ECDDC6",
    text_primary="#4A3B2A",
    text_secondary="#8A7860",
    text_hint="#B5A48C",
    accent="#E89B4C",
    accent_light="#FBE3C4",
    accent_dark="#C97B3E",
    btn_primary="#E89B4C",
    btn_primary_text="#FFFFFF",
    btn_secondary="#FBE3C4",
    btn_secondary_text="#8A5A1E",
    btn_danger="#E0806B",
    progress_bg="#EFE3CE",
    progress_fill="#E89B4C",
    period_key="morning",
    chip_bg="#F7EADB",
    chip_text="#7A6244",
    chip_hover="#F0DCC4",
    chip_selected_bg="#E89B4C",
    chip_selected_text="#FFFFFF",
    divider="#ECDDC6",
    nav_text="#8A7860",
    nav_hover="#F5ECDD",
    nav_active_bg="#FBE3C4",
    nav_active_text="#B5691E",
    bubble_bg="#FFF6E8",
    bubble_border="#F1D9B0",
)

THEME_DAYTIME = Theme(
    name="daytime",
    label="白天",
    greeting="今天也要慢慢来，小狗正在窗边摇尾巴。",
    dog_emoji="🐶",
    bg_color="#F6F2EA",
    sidebar_color="#EDE6D8",
    card_color="#FFFDF8",
    card_hover="#F8F1E5",
    card_border="#E5DAC6",
    text_primary="#463A2C",
    text_secondary="#84735E",
    text_hint="#ADA094",
    accent="#D9904A",
    accent_light="#F6DDC0",
    accent_dark="#B07536",
    btn_primary="#D9904A",
    btn_primary_text="#FFFFFF",
    btn_secondary="#F4E6D2",
    btn_secondary_text="#7E5828",
    btn_danger="#E0806B",
    progress_bg="#E7DCC9",
    progress_fill="#D9904A",
    period_key="daytime",
    chip_bg="#F2E9D9",
    chip_text="#756147",
    chip_hover="#EBDEC8",
    chip_selected_bg="#D9904A",
    chip_selected_text="#FFFFFF",
    divider="#E5DAC6",
    nav_text="#84735E",
    nav_hover="#EDE6D8",
    nav_active_bg="#F6DDC0",
    nav_active_text="#9C6A2C",
    bubble_bg="#FBF2E4",
    bubble_border="#EAD2AE",
)

THEME_DUSK = Theme(
    name="dusk",
    label="黄昏",
    greeting="傍晚啦，小狗趴在你旁边，听你讲今天发生的事。",
    dog_emoji="🐕‍🦺",
    bg_color="#FBEEE6",
    sidebar_color="#F3E1D5",
    card_color="#FFFDF8",
    card_hover="#FBEFE7",
    card_border="#ECD2C2",
    text_primary="#4D362B",
    text_secondary="#946F5E",
    text_hint="#BE9E8E",
    accent="#E0845C",
    accent_light="#FBD9C6",
    accent_dark="#C0653F",
    btn_primary="#E0845C",
    btn_primary_text="#FFFFFF",
    btn_secondary="#FBE0D2",
    btn_secondary_text="#8C4A30",
    btn_danger="#E0806B",
    progress_bg="#EFD9CC",
    progress_fill="#E0845C",
    period_key="dusk",
    chip_bg="#F6E3D6",
    chip_text="#80513C",
    chip_hover="#EFD7C6",
    chip_selected_bg="#E0845C",
    chip_selected_text="#FFFFFF",
    divider="#ECD2C2",
    nav_text="#946F5E",
    nav_hover="#F3E1D5",
    nav_active_bg="#FBD9C6",
    nav_active_text="#B0562F",
    bubble_bg="#FDEFE3",
    bubble_border="#F2CBB0",
)

THEME_NIGHT = Theme(
    name="night",
    label="夜晚",
    greeting="晚上好，小狗把小夜灯打开了，陪你安静写日记。",
    dog_emoji="🌙",
    # 夜晚：暖可可替代冷靛蓝，更像夜里的一盏小灯
    bg_color="#2B2620",
    sidebar_color="#241F1A",
    card_color="#36302A",
    card_hover="#3E3830",
    card_border="#4A4138",
    text_primary="#EDE4D6",
    text_secondary="#B5A48C",
    text_hint="#8A7B68",
    accent="#F2C94C",
    accent_light="#FBE3A0",
    accent_dark="#E0A93C",
    btn_primary="#F2C94C",
    btn_primary_text="#2B2620",
    btn_secondary="#423A30",
    btn_secondary_text="#F2C94C",
    btn_danger="#E0806B",
    progress_bg="#3E3830",
    progress_fill="#F2C94C",
    period_key="night",
    chip_bg="#3A332C",
    chip_text="#C9BBA4",
    chip_hover="#433B32",
    chip_selected_bg="#F2C94C",
    chip_selected_text="#2B2620",
    divider="#423A30",
    nav_text="#B5A48C",
    nav_hover="#332D27",
    nav_active_bg="#FBE3A0",
    nav_active_text="#2B2620",
    bubble_bg="#3E362D",
    bubble_border="#5C4E3C",
)

THEMES: dict[str, Theme] = {
    "morning": THEME_MORNING,
    "daytime": THEME_DAYTIME,
    "dusk": THEME_DUSK,
    "night": THEME_NIGHT,
}


# ╔══════════════════════════════════════════════════════════╗
# ║  内置画风（Art Styles）—— 用户可在设置里直接挑选          ║
# ║  每套画风是一个完整、彼此差异明显的调色板。               ║
# ╚══════════════════════════════════════════════════════════╝

THEME_SAGE = Theme(
    name="sage",
    label="森系",
    greeting="今天也要慢慢来，小狗在草地上等你。",
    dog_emoji="🌿",
    bg_color="#F3F1E9",
    sidebar_color="#E7E3D6",
    card_color="#FCFBF6",
    card_hover="#F1EFE4",
    card_border="#DCD6C5",
    text_primary="#3D4039",
    text_secondary="#6F7368",
    text_hint="#9DA094",
    accent="#7E9B6E",
    accent_light="#CFDCC2",
    accent_dark="#5E7A50",
    btn_primary="#7E9B6E",
    btn_primary_text="#FFFFFF",
    btn_secondary="#DDE5D2",
    btn_secondary_text="#46553A",
    btn_danger="#C98B7A",
    progress_bg="#E0DCCE",
    progress_fill="#7E9B6E",
    period_key="daytime",
    chip_bg="#E4E7D8",
    chip_text="#566047",
    chip_hover="#D8DEC9",
    chip_selected_bg="#7E9B6E",
    chip_selected_text="#FFFFFF",
    divider="#DCD6C5",
    nav_text="#6F7368",
    nav_hover="#E7E3D6",
    nav_active_bg="#CFDCC2",
    nav_active_text="#46603A",
    bubble_bg="#EEF1E6",
    bubble_border="#C6D4B6",
)

THEME_MINT = Theme(
    name="mint",
    label="海盐",
    greeting="吹一阵凉凉的风，小狗在海边等你。",
    dog_emoji="🌊",
    bg_color="#F0F5F3",
    sidebar_color="#E2ECE8",
    card_color="#FCFEFD",
    card_hover="#EFF6F4",
    card_border="#CFE0DA",
    text_primary="#2F443E",
    text_secondary="#5C7770",
    text_hint="#93ACA4",
    accent="#4FA89A",
    accent_light="#BFE0D9",
    accent_dark="#36857A",
    btn_primary="#4FA89A",
    btn_primary_text="#FFFFFF",
    btn_secondary="#D5E8E3",
    btn_secondary_text="#2E6B62",
    btn_danger="#C98B7A",
    progress_bg="#DDE7E3",
    progress_fill="#4FA89A",
    period_key="daytime",
    chip_bg="#DFEBE7",
    chip_text="#356B62",
    chip_hover="#D2E2DC",
    chip_selected_bg="#4FA89A",
    chip_selected_text="#FFFFFF",
    divider="#CFE0DA",
    nav_text="#5C7770",
    nav_hover="#E2ECE8",
    nav_active_bg="#BFE0D9",
    nav_active_text="#2A7568",
    bubble_bg="#E8F3EF",
    bubble_border="#B0D6CC",
)

# 画风 key → Theme
ART_STYLES: dict[str, Theme] = {
    "honey": THEME_MORNING,   # 🍯 蜂蜜牛奶
    "sage":  THEME_SAGE,      # 🌿 森系鼠尾草
    "peach": THEME_DUSK,      # 🍑 蜜桃落日
    "mint":  THEME_MINT,      # 🌊 海盐薄荷
    "night": THEME_NIGHT,     # 🌙 暖夜灯
}

# 画风展示信息（供设置页 picker 使用）：(emoji, 中文名, 副标题)
ART_STYLE_INFO: dict[str, tuple[str, str, str]] = {
    "honey": ("🍯", "蜂蜜牛奶", "暖橘金 · 奶油底"),
    "sage":  ("🌿", "森系鼠尾草", "鼠尾草绿 · 暖米"),
    "peach": ("🍑", "蜜桃落日", "蜜桃橘 · 杏奶"),
    "mint":  ("🌊", "海盐薄荷", "薄荷青 · 清凉"),
    "night": ("🌙", "暖夜灯", "暖可可 · 夜灯金"),
}

# 「跟随时间」自动模式：把一天四个时段映射到不同画风，
# 这样白天到黑夜能明显感到氛围变化。
PERIOD_STYLE: dict[str, str] = {
    "morning": "honey",
    "daytime": "sage",
    "dusk": "peach",
    "night": "night",
}


def get_time_period(now: datetime | None = None) -> str:
    """根据时间返回时间段 key。"""
    if now is None:
        now = datetime.now()
    h = now.hour
    if 6 <= h <= 10:
        return "morning"
    elif 11 <= h <= 16:
        return "daytime"
    elif 17 <= h <= 19:
        return "dusk"
    else:
        return "night"


def get_theme(mode: str | None = None) -> Theme:
    """获取 UI 画风主题对象。

    mode:
      - None / "auto": 跟随时间，按时段映射到不同画风
      - "honey" / "sage" / "peach" / "mint" / "night": 固定画风
      （旧的 morning/daytime/dusk/night 仍兼容，映射到对应画风）

    注意：此处返回的是「UI 画风」；背景图始终按真实时段加载。
    """
    if mode is None or mode == "auto":
        return ART_STYLES[PERIOD_STYLE[get_time_period()]]
    if mode in ART_STYLES:
        return ART_STYLES[mode]
    if mode in PERIOD_STYLE:           # 兼容旧 key（morning/daytime/...）
        return ART_STYLES[PERIOD_STYLE[mode]]
    return ART_STYLES["honey"]


def is_night_theme(theme: Theme) -> bool:
    """判断是否为夜晚主题（需要浅色文字）。"""
    return theme.name == "night"


def apply_theme_to_ctk(theme: Theme):
    """将主题应用到 CustomTkinter 全局外观。"""
    if is_night_theme(theme):
        ctk.set_appearance_mode("dark")
    else:
        ctk.set_appearance_mode("light")
