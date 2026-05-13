"""Focus B deep-block generation."""

from __future__ import annotations

from datetime import date
from typing import Any

from .block_helpers import split_phase_blocks
from .models import Block


DEFAULT_WINDOWS = [["12:20", "14:10"], ["15:20", "17:30"]]

DEFAULT_PHASES = [
    {
        "name": "Build Project - Task planning",
        "ratio": 0.15,
        "category": "Organizzazione",
        "note": "Choose one concrete output before producing.",
    },
    {
        "name": "Build Project - Deep production",
        "ratio": 0.60,
        "note": "Produce a concrete artifact: document, design, UI, API, flow, prompt or updated TODO.",
    },
    {
        "name": "Build Project - Decisions / problem solving",
        "ratio": 0.15,
        "note": "Resolve one blocker or decision without opening too many branches.",
    },
    {
        "name": "Build Project - TODO closure",
        "ratio": 0.10,
        "category": "Review",
        "note": "Formula: today I produced X, Y remains open, next task is Z.",
    },
]


def build_focus_b_deep_blocks(target_day: date, config: dict[str, Any] | None = None) -> list[Block]:
    config = config or {}
    focus_config = config.get("focus_projects", {}).get("focus_b", {})
    windows = config.get("deep_work_windows", DEFAULT_WINDOWS)
    phases = focus_config.get("phases") or config.get("focus_b_phases", DEFAULT_PHASES)

    return split_phase_blocks(
        target_day,
        windows,
        phases,
        default_category=str(focus_config.get("category", "Focus B")),
        project=str(focus_config.get("name", "Build Project")),
    )
