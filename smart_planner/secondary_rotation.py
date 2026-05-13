"""Secondary-project weekly rotation."""

from __future__ import annotations

from datetime import date
from typing import Any


def active_secondary_project(target_day: date, config: dict[str, Any]) -> str:
    rotation = list(config.get("secondary_rotation") or [])
    if not rotation:
        rotation = list(config.get("secondary_projects") or [])
    if not rotation:
        return "Secondary project"

    week_number = target_day.isocalendar().week
    offset = int(config.get("secondary_rotation_offset", 0))
    index = (week_number - 1 + offset) % len(rotation)
    return str(rotation[index])
