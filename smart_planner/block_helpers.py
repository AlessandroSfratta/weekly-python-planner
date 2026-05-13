"""Helpers for creating blocks and splitting phase-based work windows."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

from .models import Block, RuntimeBlock
from .time_utils import at_day, hhmm, minutes_between


def make_block(
    start: str,
    end: str,
    name: str,
    category: str,
    note: str = "",
    *,
    fixed: bool = False,
    extendable: bool = True,
    priority: int = 3,
    energy: str = "medium",
    project: str | None = None,
) -> Block:
    if fixed:
        extendable = False
    return Block(
        start=start,
        end=end,
        name=name,
        category=category,
        note=note,
        fixed=fixed,
        extendable=extendable,
        priority=priority,
        energy=energy,
        project=project,
    )


def make_runtime_block(block: Block, target_day: date) -> RuntimeBlock:
    return RuntimeBlock(
        source=block,
        start_dt=at_day(target_day, block.start),
        end_dt=at_day(target_day, block.end),
    )


def build_runtime_schedule(blocks: list[Block], target_day: date) -> list[RuntimeBlock]:
    return [make_runtime_block(block, target_day) for block in blocks]


def split_phase_blocks(
    target_day: date,
    windows: list[tuple[str, str]],
    phases: list[dict[str, Any]],
    *,
    default_category: str,
    project: str,
    priority: int = 2,
    energy: str = "high",
) -> list[Block]:
    total_minutes = sum(
        minutes_between(at_day(target_day, start), at_day(target_day, end))
        for start, end in windows
    )
    phase_minutes = allocate_phase_minutes(total_minutes, [float(phase["ratio"]) for phase in phases])
    raw_blocks: list[dict[str, Any]] = []
    phase_index = 0
    phase_remaining = phase_minutes[0]

    for window_start, window_end in windows:
        cursor = at_day(target_day, window_start)
        end_dt = at_day(target_day, window_end)

        while cursor < end_dt and phase_index < len(phases):
            portion = min(phase_remaining, minutes_between(cursor, end_dt))
            if portion <= 0:
                break

            phase = phases[phase_index]
            raw_blocks.append(
                {
                    "phase_index": phase_index,
                    "start": hhmm(cursor),
                    "end": hhmm(cursor + timedelta(minutes=portion)),
                    "name": str(phase["name"]),
                    "category": str(phase.get("category", default_category)),
                    "note": str(phase.get("note", "")),
                }
            )
            cursor += timedelta(minutes=portion)
            phase_remaining -= portion

            if phase_remaining == 0:
                phase_index += 1
                if phase_index < len(phases):
                    phase_remaining = phase_minutes[phase_index]

    counts: dict[int, int] = {}
    for block in raw_blocks:
        counts[block["phase_index"]] = counts.get(block["phase_index"], 0) + 1

    seen: dict[int, int] = {}
    result: list[Block] = []
    for raw in raw_blocks:
        idx = int(raw["phase_index"])
        seen[idx] = seen.get(idx, 0) + 1
        name = str(raw["name"])
        if counts[idx] > 1:
            name = f"{name} part {seen[idx]}"

        result.append(
            make_block(
                str(raw["start"]),
                str(raw["end"]),
                name,
                str(raw["category"]),
                str(raw["note"]),
                fixed=False,
                extendable=True,
                priority=priority,
                energy=energy,
                project=project,
            )
        )

    return result


def allocate_phase_minutes(total_minutes: int, ratios: list[float]) -> list[int]:
    if not ratios:
        return []

    minutes = [max(10, int(round((total_minutes * ratio) / 10.0)) * 10) for ratio in ratios]
    diff = total_minutes - sum(minutes)
    largest_index = max(range(len(ratios)), key=lambda index: ratios[index])
    minutes[largest_index] += diff

    if minutes[largest_index] < 10:
        raise ValueError("The percentages produce blocks that are too small.")

    return minutes
