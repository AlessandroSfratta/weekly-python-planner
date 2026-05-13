"""Focus A deep-block generation."""

from __future__ import annotations

from datetime import date
from typing import Any

from .block_helpers import split_phase_blocks
from .models import Block


DEFAULT_WINDOWS = [["12:20", "14:10"], ["15:20", "17:30"]]

DEFAULT_PHASES = [
    {
        "name": "Learning Project - Theory",
        "ratio": 0.30,
        "note": "Theory, lessons or reading. Keep this bounded so it does not consume the whole deep block.",
    },
    {
        "name": "Learning Project - Practice",
        "ratio": 0.45,
        "note": "Main section: exercises, implementation, drills or concrete application.",
    },
    {
        "name": "Learning Project - Research",
        "ratio": 0.20,
        "note": "Documentation, examples, articles and comparison with real cases.",
    },
    {
        "name": "Learning Project - Final synthesis",
        "ratio": 0.05,
        "category": "Review",
        "note": "Formula: today I learned X, applied Y, next I need to do Z.",
    },
]


def build_focus_a_deep_blocks(target_day: date, config: dict[str, Any] | None = None) -> list[Block]:
    config = config or {}
    focus_config = config.get("focus_projects", {}).get("focus_a", {})
    windows = config.get("deep_work_windows", DEFAULT_WINDOWS)
    phases = focus_config.get("phases") or config.get("focus_a_phases", DEFAULT_PHASES)

    return split_phase_blocks(
        target_day,
        windows,
        phases,
        default_category=str(focus_config.get("category", "Focus A")),
        project=str(focus_config.get("name", "Learning Project")),
    )
