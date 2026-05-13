"""Default configuration and optional JSON config loading."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

DEFAULT_CONFIG: dict[str, Any] = {
    "schema_version": 1,
    "profile_name": "Generic Weekly Smart Planner",
    "setup_confirmation_phrase": "i have nothing more to add create my weekly schedule",
    "pre_end_alert_minutes": 5,
    "extension_minutes": 20,
    "notification_sound": "Glass",
    "use_voice": True,
    "backlog_path": "planner_backlog.json",
    "logs_dir": "planner_logs",
    "max_end_time": "23:15",
    "min_flexible_block_minutes": 10,
    "secondary_rotation_offset": 0,
    "fixed_times": {
        "work": ["09:00", "12:00"],
        "lunch": ["14:10", "15:20"],
        "dinner": ["21:00", "22:00"],
        "evening_light": ["22:00", "23:00"],
    },
    "focus_projects": {
        "focus_a": {
            "name": "Learning Project",
            "category": "Focus A",
            "light_category": "Focus A Light",
            "days": ["monday", "wednesday", "friday"],
            "wrap_name": "Wrap Learning Project",
            "friday_wrap_suffix": "weekly review",
            "light_name": "Learning Project light",
            "light_note": "Review notes, light reading, exercise prep or roadmap. No heavy tasks.",
        },
        "focus_b": {
            "name": "Build Project",
            "category": "Focus B",
            "light_category": "Focus B Light",
            "days": ["tuesday", "thursday"],
            "wrap_name": "Wrap Build Project",
            "friday_light_suffix": "backlog closure",
            "light_name": "Build Project light",
            "light_note": "Micro-task closable within one hour: TODO, decision, flow, review or prep for next deep session.",
        },
    },
    "focus_a_days": ["monday", "wednesday", "friday"],
    "focus_b_days": ["tuesday", "thursday"],
    "physical_activity_days": ["monday", "wednesday", "saturday"],
    "shopping_days": ["tuesday", "thursday", "saturday"],
    "secondary_projects": [
        "Personal Website",
        "Learning Side Project",
        "Creative Hobby Project",
    ],
    "secondary_rotation": [
        "Personal Website",
        "Learning Side Project",
        "Creative Hobby Project",
        "Buffer / recovery / refinements",
    ],
    "deep_work_windows": [["12:20", "14:10"], ["15:20", "17:30"]],
    "focus_a_phases": [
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
    ],
    "focus_b_phases": [
        {
            "name": "Build Project - Task planning",
            "ratio": 0.15,
            "category": "Planning",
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
    ],
    "week_schedule": {},
    "non_extendable_categories": [
        "Work",
        "Break",
        "Lunch",
        "Dinner",
        "Recovery",
        "Closure",
        "Physical Activity",
        "Errands",
    ],
}

CONFIG_PATH = Path("planner_config.json")


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_config(path: Path = CONFIG_PATH) -> dict[str, Any]:
    config = copy.deepcopy(DEFAULT_CONFIG)
    if not path.exists():
        return config

    try:
        user_config = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid config JSON in {path}: {exc}") from exc

    if not isinstance(user_config, dict):
        raise ValueError(f"Invalid config in {path}: the JSON root must be an object.")

    return deep_merge(config, user_config)


def extension_minutes(config: dict[str, Any]) -> int:
    return int(config["extension_minutes"])


def non_extendable_categories(config: dict[str, Any]) -> set[str]:
    return set(config.get("non_extendable_categories", []))
