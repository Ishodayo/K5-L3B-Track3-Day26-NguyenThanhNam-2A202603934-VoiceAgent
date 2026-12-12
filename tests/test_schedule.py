"""Bài nâng cao B: tool get_deadline_status (dữ liệu thay đổi theo giờ hiện tại)."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta

import pytest

from voice_agent.config import load_config
from voice_agent.schedule import (
    GET_DEADLINE_STATUS,
    SCHEDULE_PATH,
    ScheduleError,
    deadline_status,
    deadline_tool_schema,
    load_schedule,
    make_deadline_handler,
)

SCHEDULE = {
    "lab_date": "2026-12-12",
    "utc_offset_hours": 7,
    "deadline_time": "23:59",
    "max_extension_hours": 48,
}


def vn(hour, minute, day=12):
    """Giờ Việt Nam (GMT+7) -> datetime UTC."""
    return datetime(2026, 12, day, hour, minute, tzinfo=UTC) - timedelta(hours=7)


def test_before_deadline_counts_down_in_spoken_form():
    r = deadline_status(SCHEDULE, now=vn(16, 30))
    assert r["phase"] == "before_deadline"
    assert r["remaining"] == "7 giờ 29 phút"
    assert r["minutes_left"] == 449
    assert r["now"] == "16 giờ 30 phút ngày 12/12"
    assert r["deadline"] == "23 giờ 59 phút ngày 12/12"


def test_after_deadline_inside_extension_window():
    r = deadline_status(SCHEDULE, now=vn(1, 0, day=13))
    assert r["phase"] == "extension_window"
    assert r["minutes_left"] == 0
    assert r["remaining"] == "1 ngày 22 giờ 59 phút"
    assert "gia hạn" in r["note"]


def test_after_max_extension_is_closed():
    r = deadline_status(SCHEDULE, now=vn(9, 0, day=15))
    assert r["phase"] == "closed"


def test_result_changes_with_time():
    early = deadline_status(SCHEDULE, now=vn(9, 0))
    late = deadline_status(SCHEDULE, now=vn(23, 0))
    assert early["minutes_left"] > late["minutes_left"] == 59


def test_repo_schedule_file_is_valid():
    data = load_schedule(SCHEDULE_PATH)
    assert data["deadline_time"] == "23:59"
    assert data["max_extension_hours"] == 48


def test_missing_field_is_reported(tmp_path):
    path = tmp_path / "s.json"
    path.write_text(json.dumps({"lab_date": "2026-12-12"}), encoding="utf-8")
    with pytest.raises(ScheduleError, match="utc_offset_hours"):
        load_schedule(path)


def test_schema_is_gemini_compatible():
    from pipecat.adapters.llm.schemas.tools_schema import ToolsSchema
    from pipecat.adapters.llm.services.gemini_adapter import GeminiLLMAdapter

    schema = deadline_tool_schema()
    assert schema.name == GET_DEADLINE_STATUS
    tools = GeminiLLMAdapter().to_provider_tools_format(ToolsSchema(standard_tools=[schema]))
    params = tools[0]["function_declarations"][0]["parameters"]
    assert params["properties"], "Gemini từ chối object không có properties"


async def test_handler_returns_status(tmp_path):
    path = tmp_path / "s.json"
    path.write_text(json.dumps(SCHEDULE), encoding="utf-8")
    captured = {}

    class Params:
        arguments = {}

        @staticmethod
        async def result_callback(result):
            captured.update(result)

    await make_deadline_handler(path)(Params())
    assert captured["phase"] in {"before_deadline", "extension_window", "closed"}


def test_both_tools_register_on_llm(base_env):
    from voice_agent.prompts import build_system_prompt
    from voice_agent.services import build_llm

    cfg = load_config(base_env)
    llm = build_llm(cfg, build_system_prompt(cfg))
    llm.register_function(GET_DEADLINE_STATUS, make_deadline_handler())
    assert llm.has_function(GET_DEADLINE_STATUS)
    assert GET_DEADLINE_STATUS in build_system_prompt(cfg)
