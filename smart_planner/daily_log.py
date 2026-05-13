"""Daily JSON log persistence and summary rendering."""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from .models import BacklogItem, RuntimeBlock
from .printing import format_duration
from .time_utils import day_label


def logs_dir(config: dict[str, Any]) -> Path:
    return Path(str(config.get("logs_dir", "planner_logs")))


def block_to_log_dict(block: RuntimeBlock) -> dict[str, Any]:
    return {
        "start": block.start,
        "end": block.end,
        "name": block.name,
        "category": block.category,
        "project": block.project,
        "status": block.status,
        "duration_minutes": max(0, block.duration_minutes),
    }


def totals_by_category(blocks: list[RuntimeBlock]) -> dict[str, int]:
    totals: dict[str, int] = {}
    for block in blocks:
        if block.status == "skipped":
            continue
        totals[block.category] = totals.get(block.category, 0) + max(0, block.duration_minutes)
    return totals


def save_daily_log(
    config: dict[str, Any],
    target_day: date,
    blocks: list[RuntimeBlock],
    backlog_items: list[BacklogItem],
    final_note: str = "",
) -> Path:
    directory = logs_dir(config)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{target_day.isoformat()}.json"

    payload = {
        "date": target_day.isoformat(),
        "day": day_label(target_day),
        "saved_at": datetime.now().isoformat(timespec="seconds"),
        "blocks_completed": [block_to_log_dict(block) for block in blocks if block.status == "done"],
        "blocks_partial": [block_to_log_dict(block) for block in blocks if block.status == "partial"],
        "blocks_skipped": [block_to_log_dict(block) for block in blocks if block.status == "skipped"],
        "time_total_by_category": totals_by_category(blocks),
        "backlog_items_added": [asdict(item) for item in backlog_items],
        "final_note": final_note,
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def print_summary(config: dict[str, Any], target: str) -> None:
    if target == "today":
        target_day = date.today()
    elif target == "tomorrow":
        target_day = date.today() + timedelta(days=1)
    else:
        try:
            target_day = date.fromisoformat(target)
        except ValueError as exc:
            raise ValueError("Use --summary today, --summary tomorrow or --summary YYYY-MM-DD.") from exc

    path = logs_dir(config) / f"{target_day.isoformat()}.json"
    if not path.exists():
        print(f"No log found for {target_day.isoformat()} ({path}).")
        return

    payload = json.loads(path.read_text(encoding="utf-8"))
    print(f"\nSummary {payload.get('date')} ({payload.get('day')}):\n")
    print("Time per category:")
    for category, minutes in sorted(payload.get("time_total_by_category", {}).items()):
        print(f"- {category}: {format_duration(int(minutes))}")

    partial = payload.get("blocks_partial", [])
    skipped = payload.get("blocks_skipped", [])
    backlog = payload.get("backlog_items_added", [])
    print(f"\nCompleted: {len(payload.get('blocks_completed', []))}")
    print(f"Partial: {len(partial)}")
    print(f"Skipped: {len(skipped)}")
    print(f"Sent to backlog: {len(backlog)}")
    note = payload.get("final_note")
    if note:
        print(f"Final note: {note}")
