"""游戏时钟 —— 小狗养成的「游戏时间」。

与现实时间解耦：现实时间只用来推进 tick，游戏时间 = 现实经过秒数 × 流速。
流速可调（暂停 / 1x / 2x / 5x / 15x / 60x / 300x），让养成有 SLG 的节奏感。

注意：日记日期始终用现实 date.today()（见 home_page），不受游戏时间影响。
"""

import time


# 流速档位：0=暂停，其余为倍率
SPEEDS = [0, 1, 2, 5, 15, 60, 300, 1200, 3000]

SPEED_LABELS = {
    0:    "⏸ 暂停",
    1:    "▶ 1×",
    2:    "⏩ 2×",
    5:    "⏩ 5×",
    15:   "⏩ 15×",
    60:   "⏭ 60×",
    300:  "🚀 300×",
    1200: "💫 1200×",
    3000: "⚡ 3000×",
}


class GameClock:
    """单例式游戏时钟。app.py 用 after 循环驱动 tick()。"""

    # 游戏内起始时刻：第 1 天清晨 06:00（呼应开场剧情「清晨」）
    START_HOUR = 6.0

    def __init__(self):
        self._speed = 1          # 当前倍率
        self._game_seconds = 0.0  # 游戏内累计秒数
        self._real_last = None   # 上次 tick 的现实时间（monotonic）
        self._last_period = self._period_at(self.START_HOUR)

    # ── 流速 ───────────────────────────────────────────
    def speed(self) -> int:
        return self._speed

    def set_speed(self, speed: int):
        if speed in SPEED_LABELS:
            self._speed = speed

    def cycle_speed(self):
        """切到下一档流速。"""
        try:
            i = SPEEDS.index(self._speed)
        except ValueError:
            i = 0
        self._speed = SPEEDS[(i + 1) % len(SPEEDS)]

    # ── 推进 ───────────────────────────────────────────
    def tick(self, real_now: float | None = None) -> tuple[str, str] | None:
        """推进一帧。返回 (旧时段, 新时段) 若时段发生变化，否则 None。"""
        if real_now is None:
            real_now = time.monotonic()
        if self._real_last is None:
            self._real_last = real_now
            return None
        dt = max(0.0, real_now - self._real_last)
        self._real_last = real_now
        if self._speed > 0:
            self._game_seconds += dt * self._speed
        period = self.game_period()
        if period != self._last_period:
            changed = (self._last_period, period)
            self._last_period = period
            return changed
        return None

    # ── 游戏时间查询 ───────────────────────────────────
    def _total_hours(self) -> float:
        return self.START_HOUR + self._game_seconds / 3600.0

    def game_total_hours(self) -> float:
        """自游戏开始累计的总小时数（含起始偏移）。"""
        return self._total_hours()

    def game_day(self) -> int:
        """游戏内第几天（从 1 开始）。"""
        return int(self._total_hours() // 24) + 1

    def game_hour_of_day(self) -> int:
        return int(self._total_hours() % 24)

    def game_minute(self) -> int:
        return int((self._total_hours() * 60) % 60)

    @staticmethod
    def _period_at(total_hours: float) -> str:
        h = int(total_hours % 24)
        if 6 <= h <= 10:
            return "morning"
        if 11 <= h <= 16:
            return "daytime"
        if 17 <= h <= 19:
            return "dusk"
        return "night"

    def game_period(self) -> str:
        return self._period_at(self._total_hours())

    def game_time_str(self) -> str:
        """供状态栏显示，如「第 3 天 · 14:05 · 黄昏」。"""
        period_label = {
            "morning": "清晨", "daytime": "白天",
            "dusk": "黄昏", "night": "夜晚",
        }[self.game_period()]
        return f"第 {self.game_day()} 天 · {self.game_hour_of_day():02d}:{self.game_minute():02d} · {period_label}"


# 模块级单例
CLOCK = GameClock()
