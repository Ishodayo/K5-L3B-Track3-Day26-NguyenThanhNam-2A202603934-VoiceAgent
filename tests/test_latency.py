"""Bài nâng cao C: observer đo latency từng lượt + lệnh voice-agent latency."""

from __future__ import annotations

import json

import pytest

from voice_agent.cli import main
from voice_agent.latency import (
    LatencyTracker,
    make_observer,
    percentile,
    summarize,
)


def test_tracker_measures_from_real_end_of_speech():
    t = LatencyTracker()
    t.user_started()
    t.vad_stopped(timestamp=100.6, stop_secs=0.6)  # người dùng ngừng nói lúc 100.0
    t.turn_ended(100.9)
    turn = t.bot_started(101.5)
    assert turn.latency_s == pytest.approx(1.5)
    assert turn.from_turn_end_s == pytest.approx(0.6)
    assert turn.vad_stop_secs == 0.6


def test_tracker_ignores_greeting_and_duplicate_bot_frames():
    t = LatencyTracker()
    assert t.bot_started(5.0) is None  # câu chào: chưa có lượt người dùng
    t.vad_stopped(10.2, 0.2)
    assert t.bot_started(11.0) is not None
    assert t.bot_started(11.0) is None  # BotStartedSpeaking phát cả upstream lẫn downstream


def test_tracker_resets_when_user_keeps_talking():
    t = LatencyTracker()
    t.vad_stopped(10.2, 0.2)
    t.user_started()  # người dùng nói tiếp trước khi bot kịp trả lời
    assert t.bot_started(10.5) is None
    t.vad_stopped(12.2, 0.2)
    assert t.bot_started(13.0).latency_s == pytest.approx(1.0)


def test_percentile_nearest_rank():
    values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]
    assert percentile(values, 50) == 5.0
    assert percentile(values, 90) == 9.0
    assert percentile([2.5], 90) == 2.5


def _transcript(path, latencies, interrupted=0):
    rows = [{"role": "assistant", "text": "chào", "greeting": True}]
    for i, lat in enumerate(latencies):
        rows.append({"role": "user", "text": f"câu {i}"})
        rows.append({"role": "latency", "text": f"{lat}s", "latency_s": lat})
        rows.append({"role": "assistant", "text": "đáp", "interrupted": i < interrupted})
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows), encoding="utf-8")


def test_summarize_counts_turns_and_interruptions(tmp_path):
    path = tmp_path / "transcript-a.jsonl"
    _transcript(path, [1.0, 2.0, 3.0], interrupted=1)
    from voice_agent.transcript import read_transcript

    s = summarize(read_transcript(path))
    assert (s.turns, s.user_turns, s.bot_turns, s.interrupted) == (3, 3, 3, 1)
    assert s.mean_s == pytest.approx(2.0)
    assert s.p90_s == 3.0


def test_summarize_without_latency_rows_is_an_error():
    with pytest.raises(ValueError):
        summarize([{"role": "user", "text": "x"}])


def test_cli_latency_expands_glob(tmp_path, capsys):
    _transcript(tmp_path / "transcript-a.jsonl", [1.0, 1.4])
    _transcript(tmp_path / "transcript-b.jsonl", [2.0])
    assert main(["latency", str(tmp_path / "transcript-*.jsonl")]) == 0
    out = capsys.readouterr().out
    assert "transcript-a.jsonl: 2 lượt" in out
    assert "TỔNG: 3 lượt | TB 1.47s" in out


async def test_observer_records_one_turn_from_pipecat_frames():
    from pipecat.frames.frames import (
        BotStartedSpeakingFrame,
        UserStoppedSpeakingFrame,
        VADUserStartedSpeakingFrame,
        VADUserStoppedSpeakingFrame,
    )
    from pipecat.observers.base_observer import FramePushed
    from pipecat.processors.frame_processor import FrameDirection

    turns = []
    clock = iter([49.0, 50.5, 51.2])
    observer = make_observer(turns.append, clock=lambda: next(clock))

    async def push(frame):
        data = FramePushed(
            source=None,
            destination=None,
            frame=frame,
            direction=FrameDirection.DOWNSTREAM,
            timestamp=0,
        )
        await observer.on_push_frame(data)
        await observer.on_push_frame(data)  # cùng frame đi qua processor kế tiếp

    await push(BotStartedSpeakingFrame())  # câu chào -> không có lượt chờ, bỏ qua
    await push(VADUserStartedSpeakingFrame())
    await push(VADUserStoppedSpeakingFrame(stop_secs=0.2, timestamp=50.2))
    await push(UserStoppedSpeakingFrame())
    await push(BotStartedSpeakingFrame())
    assert len(turns) == 1
    assert turns[0].latency_s == pytest.approx(1.2)
    assert turns[0].from_turn_end_s == pytest.approx(0.7)


async def test_observer_works_inside_a_real_pipecat_pipeline():
    """Chạy pipeline Pipecat thật (không mạng): frame đi qua processor -> observer ghi lượt."""
    import asyncio

    from pipecat.frames.frames import (
        BotStartedSpeakingFrame,
        EndFrame,
        UserStoppedSpeakingFrame,
        VADUserStoppedSpeakingFrame,
    )
    from pipecat.pipeline.pipeline import Pipeline
    from pipecat.pipeline.worker import PipelineParams, PipelineWorker
    from pipecat.processors.frame_processor import FrameProcessor
    from pipecat.workers.runner import WorkerRunner

    class PassThrough(FrameProcessor):
        async def process_frame(self, frame, direction):
            await super().process_frame(frame, direction)
            await self.push_frame(frame, direction)

    turns = []
    worker = PipelineWorker(
        Pipeline([PassThrough(), PassThrough()]),
        params=PipelineParams(),
        observers=[make_observer(turns.append)],
    )
    import time

    await worker.queue_frames(
        [
            VADUserStoppedSpeakingFrame(stop_secs=0.2, timestamp=time.time()),
            UserStoppedSpeakingFrame(),
            BotStartedSpeakingFrame(),
            EndFrame(),
        ]
    )
    runner = WorkerRunner(handle_sigint=False)
    await runner.add_workers(worker)
    await asyncio.wait_for(runner.run(), timeout=10)
    assert len(turns) == 1
    assert 0.2 <= turns[0].latency_s < 2.0
