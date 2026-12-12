"""Bài nâng cao C — đo latency tự động cho từng lượt.

Latency một lượt = từ lúc người dùng **thật sự ngừng nói** đến lúc bot **bắt đầu nói**:

    ngừng nói = VADUserStoppedSpeakingFrame.timestamp - stop_secs   (VAD phải chờ stop_secs im lặng)
    bot nói   = lúc observer thấy BotStartedSpeakingFrame đầu tiên sau đó

Ngoài ra ghi ``from_turn_end_s`` = từ UserStoppedSpeakingFrame (lúc aggregator chốt hết lượt)
đến lúc bot nói, để tách phần chờ VAD/turn khỏi phần STT/LLM/TTS.

Logic tính toán (``LatencyTracker``, ``summarize``) thuần Python để test offline;
``TurnLatencyObserver`` chỉ là lớp mỏng nối vào ``pipecat.observers``.
"""

from __future__ import annotations

import contextlib
import glob
import math
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path

from .transcript import read_transcript

LATENCY_ROLE = "latency"


@dataclass(frozen=True)
class TurnLatency:
    latency_s: float  # ngừng nói -> bot bắt đầu nói (con số dùng cho bảng tuning)
    from_turn_end_s: float | None  # UserStoppedSpeakingFrame -> bot bắt đầu nói
    vad_stop_secs: float

    def as_record(self) -> dict[str, object]:
        return {
            "latency_s": round(self.latency_s, 3),
            "from_turn_end_s": (
                None if self.from_turn_end_s is None else round(self.from_turn_end_s, 3)
            ),
            "vad_stop_secs": self.vad_stop_secs,
        }


class LatencyTracker:
    """Máy trạng thái: chờ người dùng ngừng nói, rồi chờ bot nói lần đầu.

    - Người dùng nói tiếp trước khi bot kịp nói: bỏ mốc cũ, chờ lần ngừng mới.
    - Bot nói khi không có lượt người dùng nào đang chờ (câu chào, frame lặp): bỏ qua.
    """

    def __init__(self) -> None:
        self._silence_start: float | None = None
        self._vad_stop_secs = 0.0
        self._turn_end: float | None = None

    def user_started(self) -> None:
        self._silence_start = None
        self._turn_end = None

    def vad_stopped(self, timestamp: float, stop_secs: float) -> None:
        self._silence_start = timestamp - stop_secs
        self._vad_stop_secs = stop_secs
        self._turn_end = None

    def turn_ended(self, timestamp: float) -> None:
        if self._silence_start is not None and self._turn_end is None:
            self._turn_end = timestamp

    def bot_started(self, timestamp: float) -> TurnLatency | None:
        if self._silence_start is None:
            return None
        result = TurnLatency(
            latency_s=timestamp - self._silence_start,
            from_turn_end_s=None if self._turn_end is None else timestamp - self._turn_end,
            vad_stop_secs=self._vad_stop_secs,
        )
        self._silence_start = None
        self._turn_end = None
        return result


def make_observer(on_turn: Callable[[TurnLatency], None], clock: Callable[[], float] = time.time):
    """Tạo observer Pipecat. Import Pipecat ở đây để module dùng offline không cần nó."""
    from pipecat.frames.frames import (
        BotStartedSpeakingFrame,
        UserStoppedSpeakingFrame,
        VADUserStartedSpeakingFrame,
        VADUserStoppedSpeakingFrame,
    )
    from pipecat.observers.base_observer import BaseObserver, FramePushed

    class TurnLatencyObserver(BaseObserver):
        def __init__(self) -> None:
            super().__init__()
            self.tracker = LatencyTracker()
            self._seen: set[int] = set()  # một frame đi qua nhiều processor -> chỉ xử lý 1 lần

        async def on_push_frame(self, data: FramePushed) -> None:
            frame = data.frame
            if frame.id in self._seen:
                return
            if isinstance(frame, VADUserStartedSpeakingFrame):
                self.tracker.user_started()
            elif isinstance(frame, VADUserStoppedSpeakingFrame):
                self.tracker.vad_stopped(frame.timestamp, frame.stop_secs)
            elif isinstance(frame, UserStoppedSpeakingFrame):
                self.tracker.turn_ended(clock())
            elif isinstance(frame, BotStartedSpeakingFrame):
                turn = self.tracker.bot_started(clock())
                if turn is not None:
                    on_turn(turn)
            else:
                return
            self._seen.add(frame.id)
            if len(self._seen) > 10_000:
                self._seen.clear()

    return TurnLatencyObserver()


# ------------------------------------------------------------------- báo cáo
@dataclass(frozen=True)
class LatencySummary:
    turns: int
    mean_s: float
    p50_s: float
    p90_s: float
    max_s: float
    user_turns: int
    bot_turns: int
    interrupted: int


def percentile(values: list[float], q: float) -> float:
    """Percentile kiểu nearest-rank (q trong [0, 100])."""
    if not values:
        raise ValueError("không có giá trị")
    ordered = sorted(values)
    rank = max(1, math.ceil(q / 100 * len(ordered)))
    return ordered[rank - 1]


def summarize(records: Iterable[dict]) -> LatencySummary:
    records = list(records)
    values = [float(r["latency_s"]) for r in records if r.get("role") == LATENCY_ROLE]
    if not values:
        raise ValueError("transcript không có dòng latency (chạy bằng bản có observer chưa?)")
    return LatencySummary(
        turns=len(values),
        mean_s=sum(values) / len(values),
        p50_s=percentile(values, 50),
        p90_s=percentile(values, 90),
        max_s=max(values),
        user_turns=sum(r.get("role") == "user" for r in records),
        bot_turns=sum(r.get("role") == "assistant" and not r.get("greeting") for r in records),
        interrupted=sum(
            r.get("role") == "assistant" and bool(r.get("interrupted")) for r in records
        ),
    )


def expand_paths(patterns: Iterable[str]) -> list[Path]:
    """PowerShell không tự mở rộng ``*`` nên tự glob ở đây."""
    paths: list[Path] = []
    for pattern in patterns:
        matched = sorted(glob.glob(pattern))
        paths.extend(Path(m) for m in (matched or [pattern]))
    return paths


def format_summary(name: str, s: LatencySummary) -> str:
    return (
        f"{name}: {s.turns} lượt | TB {s.mean_s:.2f}s | p50 {s.p50_s:.2f}s | "
        f"p90 {s.p90_s:.2f}s | max {s.max_s:.2f}s | bị ngắt {s.interrupted}/{s.bot_turns}"
    )


def report(patterns: Iterable[str]) -> list[str]:
    lines: list[str] = []
    every: list[dict] = []
    paths = expand_paths(patterns)
    for path in paths:
        records = read_transcript(path)
        every.extend(records)
        try:
            lines.append(format_summary(path.name, summarize(records)))
        except ValueError as exc:
            lines.append(f"{path.name}: {exc}")
    if len(paths) > 1:
        with contextlib.suppress(ValueError):
            lines.append(format_summary("TỔNG", summarize(every)))
    return lines
