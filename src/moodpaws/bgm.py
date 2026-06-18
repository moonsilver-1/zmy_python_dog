"""BGM 背景音乐管理 —— 基于 pygame.mixer。

启动时扫描 assets/bgm/ 下的音频文件，支持循环播放、音量、上一首/下一首、开关。
没有 pygame 或没有音频文件时静默降级，绝不抛错。
"""

from pathlib import Path

from . import paths

try:
    import pygame
    _HAS_PYGAME = True
except Exception:
    _HAS_PYGAME = False


_AUDIO_EXTS = (".mp3", ".ogg", ".wav")

# 文件名 stem → 顶栏显示名（去掉歌手前缀 / 版本后缀，更干净）
_DISPLAY_NAMES = {
    "成磊 - 夜幕星空_H": "夜幕星空",
}


def _bgm_dir() -> Path:
    return paths.resource("assets", "bgm")


class BGMManager:
    def __init__(self):
        self._init_ok = False
        self._tracks: list[Path] = []
        self._idx = 0
        self._enabled = False
        self._volume = 0.4
        self._scan()

    def _ensure_init(self) -> bool:
        if not _HAS_PYGAME:
            return False
        if self._init_ok:
            return True
        try:
            pygame.mixer.init()
            self._init_ok = True
        except Exception:
            self._init_ok = False
        return self._init_ok

    def rescan(self):
        """重新扫描音乐目录（下载完音乐后调用）。"""
        self._scan()

    def _scan(self):
        d = _bgm_dir()
        if d.exists():
            self._tracks = sorted(
                p for p in d.iterdir() if p.suffix.lower() in _AUDIO_EXTS
            )
        else:
            self._tracks = []

    # ── 查询 ───────────────────────────────────────────
    def has_tracks(self) -> bool:
        return bool(self._tracks)

    def track_count(self) -> int:
        return len(self._tracks)

    def current_name(self) -> str:
        if not self._tracks:
            return "暂无音乐"
        stem = self._tracks[self._idx % len(self._tracks)].stem
        return _DISPLAY_NAMES.get(stem, stem)

    def is_enabled(self) -> bool:
        return self._enabled

    def volume(self) -> float:
        return self._volume

    # ── 控制 ───────────────────────────────────────────
    def play(self):
        if not self._ensure_init() or not self._tracks:
            return
        try:
            track = self._tracks[self._idx % len(self._tracks)]
            pygame.mixer.music.load(str(track))
            pygame.mixer.music.set_volume(self._volume)
            pygame.mixer.music.play(loops=-1)
            self._enabled = True
        except Exception:
            self._enabled = False

    def stop(self):
        if not self._ensure_init():
            self._enabled = False
            return
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        self._enabled = False

    def toggle(self):
        self.stop() if self._enabled else self.play()

    def next_track(self):
        if not self._tracks:
            return
        self._idx = (self._idx + 1) % len(self._tracks)
        if self._enabled:
            self.play()

    def set_volume(self, v: float):
        self._volume = max(0.0, min(1.0, float(v)))
        if self._ensure_init() and self._enabled:
            try:
                pygame.mixer.music.set_volume(self._volume)
            except Exception:
                pass


# 模块级单例
BGM = BGMManager()
