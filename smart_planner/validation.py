"""Schedule and runtime-block validation helpers."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

from .config import non_extendable_categories
from .models import Block, RuntimeBlock
from .schedule import build_schedule_for_date
from .time_utils import at_day


def validate_schedule(blocks: list[Block], target_day: date) -> None:
    previous_end: datetime | None = None

    for index, block in enumerate(blocks, start=1):
        if not block.name.strip():
            raise ValueError(f"Block #{index}: empty task name.")
        if not block.category.strip():
            raise ValueError(f"Block #{index}: empty category.")

        start_dt = at_day(target_day, block.start)
        end_dt = at_day(target_day, block.end)

        if end_dt <= start_dt:
            raise ValueError(f"Block #{index} '{block.name}': end before start.")

        if previous_end and start_dt < previous_end:
            raise ValueError(f"Block #{index} '{block.name}': overlaps the previous block.")

        previous_end = end_dt


def validate_week(config: dict[str, Any], start_day: date) -> None:
    for offset in range(7):
        target_day = start_day + timedelta(days=offset)
        validate_schedule(build_schedule_for_date(target_day, config), target_day)


def is_extendable_block(config: dict[str, Any], block: RuntimeBlock) -> bool:
    if block.fixed or not block.extendable:
        return False
    return block.category not in non_extendable_categories(config)
