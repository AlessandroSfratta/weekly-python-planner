"""Runtime backlog persistence."""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import date, datetime
from pathlib import Path
from typing import Any

from .models import BacklogItem, RuntimeBlock


def backlog_path(config: dict[str, Any]) -> Path:
    return Path(str(config.get("backlog_path", "planner_backlog.json")))


def load_backlog(config: dict[str, Any]) -> list[BacklogItem]:
    path = backlog_path(config)
    if not path.exists():
        return []

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid backlog JSON in {path}: {exc}") from exc

    if not isinstance(raw, list):
        raise ValueError(f"Invalid backlog in {path}: the JSON root must be a list.")

    return [BacklogItem(**item) for item in raw]


def save_backlog(config: dict[str, Any], items: list[BacklogItem]) -> None:
    path = backlog_path(config)
    path.write_text(
        json.dumps([asdict(item) for item in items], indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def add_backlog_item(
    config: dict[str, Any],
    block: RuntimeBlock,
    estimated_minutes: int,
    reason: str,
    original_day: date,
) -> BacklogItem:
    items = load_backlog(config)
    item = BacklogItem(
        name=block.name,
        category=block.category,
        project=block.project,
        estimated_minutes=max(5, int(estimated_minutes)),
        original_day=original_day.isoformat(),
        reason=reason,
        created_at=datetime.now().isoformat(timespec="seconds"),
    )
    items.append(item)
    save_backlog(config, items)
    return item


def print_backlog(config: dict[str, Any]) -> None:
    items = load_backlog(config)
    if not items:
        print("Backlog empty.")
        return

    print("\nPlanner backlog:\n")
    for index, item in enumerate(items, start=1):
        project = f" | project: {item.project}" if item.project else ""
        print(
            f"{index:>2}. {item.name} [{item.category}] "
            f"{item.estimated_minutes} min | day: {item.original_day} | reason: {item.reason}{project}"
        )
