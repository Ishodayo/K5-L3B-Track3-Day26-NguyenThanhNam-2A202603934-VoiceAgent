"""Bài nâng cao B — tool thứ hai ``get_deadline_status``: dữ liệu thay đổi theo thời gian.

``search_knowledge`` chỉ biết quy định tĩnh ("hạn 23h59 ngày làm lab"). Tool này đọc
``knowledge/schedule.json`` (ngày lab, giờ hạn, gia hạn tối đa) và **giờ hiện tại**, rồi
tính còn bao lâu đến hạn. Logic thuần Python, ``now`` truyền vào được để test offline.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .config import PROJECT_ROOT

GET_DEADLINE_STATUS = "get_deadline_status"
SCHEDULE_PATH = PROJECT_ROOT / "knowledge" / "schedule.json"


class ScheduleError(ValueError):
    pass


def load_schedule(path: Path = SCHEDULE_PATH) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    for key in ("lab_date", "utc_offset_hours", "deadline_time", "max_extension_hours"):
        if key not in data:
            raise ScheduleError(f"schedule.json thiếu trường {key!r}")
    return data


def _spoken_duration(delta: timedelta) -> str:
    """Ví dụ: '5 giờ 12 phút' — viết để TTS đọc được, không ký hiệu."""
    minutes = int(delta.total_seconds() // 60)
    days, rest = divmod(minutes, 24 * 60)
    hours, mins = divmod(rest, 60)
    parts = []
    if days:
        parts.append(f"{days} ngày")
    if hours:
        parts.append(f"{hours} giờ")
    if mins or not parts:
        parts.append(f"{mins} phút")
    return " ".join(parts)


def _spoken_time(moment: datetime) -> str:
    return f"{moment.hour} giờ {moment.minute:02d} phút ngày {moment.day}/{moment.month}"


def deadline_status(schedule: dict[str, Any], now: datetime | None = None) -> dict[str, Any]:
    """Trạng thái hạn nộp tại thời điểm ``now`` (mặc định: bây giờ)."""
    tz = timezone(timedelta(hours=float(schedule["utc_offset_hours"])))
    now = (now or datetime.now(UTC)).astimezone(tz)
    hour, minute = (int(x) for x in str(schedule["deadline_time"]).split(":"))
    deadline = datetime.fromisoformat(str(schedule["lab_date"])).replace(
        hour=hour, minute=minute, tzinfo=tz
    )
    extended = deadline + timedelta(hours=float(schedule["max_extension_hours"]))
    remaining = deadline - now
    if remaining.total_seconds() > 0:
        phase, remaining_text = "before_deadline", _spoken_duration(remaining)
    elif now < extended:
        phase, remaining_text = "extension_window", _spoken_duration(extended - now)
    else:
        phase, remaining_text = "closed", "0 phút"
    return {
        "now": _spoken_time(now),
        "deadline": _spoken_time(deadline),
        "latest_with_extension": _spoken_time(extended),
        "phase": phase,
        "remaining": remaining_text,
        "minutes_left": max(0, int(remaining.total_seconds() // 60)),
        "note": {
            "before_deadline": "Còn trong hạn nộp chính thức.",
            "extension_window": "Đã quá hạn chính thức; chỉ nộp được nếu coach gia hạn.",
            "closed": "Đã quá cả thời gian gia hạn tối đa.",
        }[phase],
    }


def deadline_tool_schema():
    from pipecat.adapters.llm.schemas.function_schema import FunctionSchema

    return FunctionSchema(
        name=GET_DEADLINE_STATUS,
        description=(
            "Lấy giờ hiện tại và còn bao lâu đến hạn nộp bài lab. Gọi khi người dùng hỏi "
            "bây giờ là mấy giờ, còn bao nhiêu thời gian, đã quá hạn chưa."
        ),
        # Gemini không nhận object rỗng, nên có một tham số tuỳ chọn.
        properties={
            "topic": {
                "type": "string",
                "description": "Người dùng muốn biết gì: giờ hiện tại, thời gian còn lại, gia hạn.",
            }
        },
        required=[],
    )


def make_deadline_handler(path: Path = SCHEDULE_PATH):
    from loguru import logger

    async def handler(params) -> None:
        result = deadline_status(load_schedule(path))
        logger.info(
            "tool={} phase={} remaining={!r}",
            GET_DEADLINE_STATUS,
            result["phase"],
            result["remaining"],
        )
        await params.result_callback(result)

    return handler
