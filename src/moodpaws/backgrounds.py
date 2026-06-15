"""背景图系统 —— 实现自适应 cover 裁剪 + 暖色蒙版 + 柔和暗角。

根据当前昼夜时段加载对应的场景背景图，自动裁剪填满窗口，
叠加暖色蒙版保证内容可读，并用径向暗角增加纵深与「小窝」氛围。
"""

from pathlib import Path
from typing import Optional

from PIL import Image, ImageEnhance, ImageFilter

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

# 时段 → 背景图文件名
PERIOD_BG = {
    "morning": "bg_morning.png",
    "daytime": "bg_daytime.png",
    "dusk": "bg_dusk.png",
    "night": "bg_night.png",
}

# 源图缓存（原始未处理的 PIL 图）
_src_cache: dict[str, Image.Image] = {}


def _get_bg_path(period: str) -> Optional[Path]:
    """返回某时段的背景图路径。"""
    name = PERIOD_BG.get(period, "bg_daytime.png")
    p = _PROJECT_ROOT / "assets" / "backgrounds" / name
    return p if p.exists() else None


def _load_src(period: str) -> Optional[Image.Image]:
    """加载并缓存原始背景图。"""
    if period in _src_cache:
        return _src_cache[period]
    path = _get_bg_path(period)
    if path is None:
        return None
    try:
        img = Image.open(path).convert("RGB")
        _src_cache[period] = img
        return img
    except Exception:
        return None


def _cover_resize(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    """将图片按 cover 模式缩放裁剪（填满目标区域，不变形，多余部分裁掉）。"""
    src_w, src_h = img.size
    scale = max(target_w / src_w, target_h / src_h)
    new_w = max(1, int(round(src_w * scale)))
    new_h = max(1, int(round(src_h * scale)))
    resized = img.resize((new_w, new_h), Image.LANCZOS)
    # 居中裁剪
    left = (new_w - target_w) // 2
    top = (new_h - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h))


# 各时段蒙版与暗角参数（暖色家族）
_OVERLAY = {
    # color = 蒙版色；a0/a1 = 顶/底 alpha，自上而下渐变
    "morning": dict(color=(255, 248, 235), a0=120, a1=74),
    "daytime": dict(color=(252, 247, 237), a0=114, a1=72),   # 暖奶白（替代冷蓝白）
    "dusk":    dict(color=(255, 233, 220), a0=100, a1=60),
    "night":   dict(color=(30, 26, 22),   a0=152, a1=108),
}
# 暗角（vignette）：边缘暗下来的色与强度
_VIGNETTE = {
    "morning": dict(color=(96, 70, 44),  alpha=82),
    "daytime": dict(color=(92, 68, 44),  alpha=78),
    "dusk":    dict(color=(110, 64, 44), alpha=86),
    "night":   dict(color=(8, 6, 5),     alpha=96),
}


def make_background_image(period: str, w: int, h: int) -> Optional[Image.Image]:
    """生成一张指定尺寸的背景图（cover 裁剪 + 柔化 + 暖蒙版 + 暗角）。

    全程优先用 numpy 向量化；不可用时回退到纯 PIL 渐变。
    """
    src = _load_src(period)
    if src is None:
        return None

    w = max(1, w)
    h = max(1, h)
    bg = _cover_resize(src, w, h).convert("RGBA")

    # 1. 柔化 + 降低饱和度，让背景「退后」
    try:
        bg = bg.filter(ImageFilter.GaussianBlur(radius=2))
    except Exception:
        pass
    try:
        bg = ImageEnhance.Color(bg).enhance(0.78)
    except Exception:
        pass

    try:
        return _compose_numpy(bg, period, w, h)
    except Exception:
        return _compose_pil(bg, period, w, h)


def _compose_numpy(bg: Image.Image, period: str, w: int, h: int) -> Image.Image:
    """numpy 向量化合成（暖蒙版 + 暗角），速度快。"""
    import numpy as np

    arr = np.asarray(bg, dtype=np.float32)        # HxWx4
    ov = _OVERLAY.get(period, _OVERLAY["daytime"])
    vg = _VIGNETTE.get(period, _VIGNETTE["daytime"])

    # ── 暖蒙版（纵向渐变 alpha）──────────────────────
    ys = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]   # Hx1
    alpha_ov = (ov["a0"] + (ov["a1"] - ov["a0"]) * ys) / 255.0  # Hx1
    ao = alpha_ov[:, :, None]                                  # HxWx1 (broadcast)
    rgb = arr[:, :, :3]
    ov_rgb = np.array(ov["color"], dtype=np.float32)
    out = rgb * (1.0 - ao) + ov_rgb * ao

    # ── 暗角（径向 alpha，越往角落越暗）──────────────
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = (w - 1) / 2.0, (h - 1) / 2.0
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    maxr = float(np.hypot(cx, cy)) or 1.0
    ratio = np.clip(dist / maxr, 0.0, 1.0)
    av = (ratio ** 1.7 * vg["alpha"]) / 255.0
    av = av[:, :, None]
    vg_rgb = np.array(vg["color"], dtype=np.float32)
    out = out * (1.0 - av) + vg_rgb * av

    out_u8 = np.clip(out, 0, 255).astype(np.uint8)
    return Image.fromarray(out_u8, "RGB")


def _compose_pil(bg: Image.Image, period: str, w: int, h: int) -> Image.Image:
    """纯 PIL 回退合成（仅暖蒙版，无暗角）。"""
    from PIL import ImageDraw

    ov = _OVERLAY.get(period, _OVERLAY["daytime"])
    r, g, b = ov["color"]
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    for y in range(h):
        ratio = y / max(1, h - 1)
        alpha = int(ov["a0"] + (ov["a1"] - ov["a0"]) * ratio)
        draw.line([(0, y), (w, y)], fill=(r, g, b, alpha))
    bg = Image.alpha_composite(bg, overlay)
    return bg.convert("RGB")


def has_background(period: str) -> bool:
    """某时段是否有可用背景图。"""
    return _get_bg_path(period) is not None
