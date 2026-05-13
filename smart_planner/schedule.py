"""Weekly schedule generation rules."""

from __future__ import annotations

from datetime import date
from typing import Any

from .block_helpers import make_block
from .focus_a import build_focus_a_deep_blocks
from .focus_b import build_focus_b_deep_blocks
from .models import Block
from .secondary_rotation import active_secondary_project
from .time_utils import config_day_indexes, parse_hhmm


CANONICAL_DAY_KEYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def focus_settings(config: dict[str, Any], focus_key: str) -> dict[str, Any]:
    return dict(config.get("focus_projects", {}).get(focus_key, {}))


def focus_name(config: dict[str, Any], focus_key: str) -> str:
    fallback = "Learning Project" if focus_key == "focus_a" else "Build Project"
    return str(focus_settings(config, focus_key).get("name", fallback))


def focus_category(config: dict[str, Any], focus_key: str) -> str:
    fallback = "Focus A" if focus_key == "focus_a" else "Focus B"
    return str(focus_settings(config, focus_key).get("category", fallback))


def focus_days(config: dict[str, Any], focus_key: str) -> set[int]:
    settings = focus_settings(config, focus_key)
    days = settings.get("days")
    if not days:
        days = config.get(f"{focus_key}_days", [])
    return {day for day in config_day_indexes({focus_key: days}, focus_key)}


def build_schedule_for_date(target_day: date, config: dict[str, Any]) -> list[Block]:
    custom_schedule = build_json_day_schedule(target_day, config)
    if custom_schedule is not None:
        return custom_schedule

    weekday = target_day.weekday()
    focus_a_days = focus_days(config, "focus_a")
    focus_b_days = focus_days(config, "focus_b")

    if weekday in focus_a_days:
        return build_workday_schedule(target_day, config, focus_key="focus_a")

    if weekday in focus_b_days:
        return build_workday_schedule(target_day, config, focus_key="focus_b")

    if weekday == 5:
        return build_saturday_schedule(target_day, config)

    if weekday == 6:
        return build_sunday_schedule(config)

    return build_sunday_schedule(config)


def build_json_day_schedule(target_day: date, config: dict[str, Any]) -> list[Block] | None:
    week_schedule = config.get("week_schedule") or config.get("custom_days") or {}
    if not isinstance(week_schedule, dict):
        raise ValueError("The JSON key 'week_schedule' must be an object mapping days to block lists.")

    day_key = CANONICAL_DAY_KEYS[target_day.weekday()]
    raw_blocks = week_schedule.get(day_key)
    if raw_blocks is None:
        return None

    if not isinstance(raw_blocks, list):
        raise ValueError(f"week_schedule.{day_key} must be a list of blocks.")

    blocks = [block_from_json(raw_block, day_key, index) for index, raw_block in enumerate(raw_blocks, start=1)]
    return sort_blocks(blocks)


def block_from_json(raw_block: Any, day_key: str, index: int) -> Block:
    if not isinstance(raw_block, dict):
        raise ValueError(f"week_schedule.{day_key}[{index}] must be an object.")

    required = ["start", "end", "name", "category"]
    missing = [key for key in required if key not in raw_block]
    if missing:
        joined = ", ".join(missing)
        raise ValueError(f"week_schedule.{day_key}[{index}] is missing required fields: {joined}.")

    return make_block(
        str(raw_block["start"]),
        str(raw_block["end"]),
        str(raw_block["name"]),
        str(raw_block["category"]),
        str(raw_block.get("note", "")),
        fixed=bool(raw_block.get("fixed", False)),
        extendable=bool(raw_block.get("extendable", True)),
        priority=int(raw_block.get("priority", 3)),
        energy=str(raw_block.get("energy", "medium")),
        project=raw_block.get("project"),
    )


def sort_blocks(blocks: list[Block]) -> list[Block]:
    return sorted(blocks, key=lambda block: parse_hhmm(block.start))


def build_workday_schedule(target_day: date, config: dict[str, Any], *, focus_key: str) -> list[Block]:
    fixed_times = config["fixed_times"]
    blocks: list[Block] = []
    is_friday = target_day.weekday() == 4
    current_focus_name = focus_name(config, focus_key)
    current_focus_settings = focus_settings(config, focus_key)

    blocks.append(
        make_block(
            fixed_times["work"][0],
            fixed_times["work"][1],
            "Work",
            "Work",
            "Fixed block. Do not extend or move automatically.",
            fixed=True,
            priority=1,
            energy="medium",
        )
    )
    blocks.append(
        make_block(
            "12:00",
            "12:20",
            "Post-work reset",
            "Recovery",
            "Break, water, breathe. Avoids entering deep work still in work mode.",
            fixed=True,
            priority=2,
            energy="low",
        )
    )

    if focus_key == "focus_a":
        blocks.extend(build_focus_a_deep_blocks(target_day, config))
        default_wrap_name = str(current_focus_settings.get("wrap_name", f"Wrap {current_focus_name}"))
        friday_suffix = str(current_focus_settings.get("friday_wrap_suffix", "weekly review"))
        wrap_name = f"{default_wrap_name} + {friday_suffix}" if is_friday else default_wrap_name
        wrap_note = str(
            current_focus_settings.get(
                "wrap_note",
                "Close notes, decisions and next action. Do not start a new deep task.",
            )
        )
    else:
        blocks.extend(build_focus_b_deep_blocks(target_day, config))
        wrap_name = str(current_focus_settings.get("wrap_name", f"Wrap {current_focus_name}"))
        wrap_note = str(
            current_focus_settings.get(
                "wrap_note",
                "Save output, decisions and next concrete task. Close the scope.",
            )
        )

    blocks.append(
        make_block(
            fixed_times["lunch"][0],
            fixed_times["lunch"][1],
            "Lunch",
            "Lunch",
            "Protected block.",
            fixed=True,
            priority=1,
            energy="low",
        )
    )

    blocks.append(
        make_block(
            "17:30",
            "18:00",
            wrap_name,
            "Review",
            wrap_note,
            fixed=False,
            extendable=True,
            priority=2,
            energy="medium",
            project=current_focus_name,
        )
    )
    blocks.extend(build_evening_flex_blocks(target_day, config))
    blocks.append(
        make_block(
            "20:00",
            "21:00",
            "Decompression / dinner prep / light buffer",
            "Buffer",
            "Light buffer. Useful to tidy notes or absorb small delays, without starting big tasks.",
            fixed=False,
            extendable=True,
            priority=4,
            energy="low",
        )
    )
    blocks.append(
        make_block(
            fixed_times["dinner"][0],
            fixed_times["dinner"][1],
            "Dinner",
            "Dinner",
            "Protected block.",
            fixed=True,
            priority=1,
            energy="low",
        )
    )

    evening_focus_key = "focus_b" if focus_key == "focus_a" else "focus_a"
    blocks.append(build_light_evening_block(config, evening_focus_key, fixed_times["evening_light"], is_friday=is_friday))
    blocks.append(
        make_block(
            "23:00",
            "23:10",
            "End of day",
            "Closure",
            "Write down what is still open and prepare a single next action.",
            fixed=True,
            priority=1,
            energy="low",
        )
    )

    return sort_blocks(blocks)


def build_evening_flex_blocks(target_day: date, config: dict[str, Any]) -> list[Block]:
    weekday = target_day.weekday()
    physical_days = config_day_indexes(config, "physical_activity_days")
    shopping_days = config_day_indexes(config, "shopping_days")

    if weekday in physical_days and weekday != 5:
        return [
            make_block(
                "18:00",
                "19:30",
                "Physical activity",
                "Physical Activity",
                "Priority session. Protected unless explicitly overridden at runtime.",
                fixed=True,
                priority=1,
                energy="medium",
            ),
            make_block(
                "19:30",
                "20:00",
                "Shower / post-activity recovery",
                "Recovery",
                "Real break before the evening.",
                fixed=True,
                priority=2,
                energy="low",
            ),
        ]

    if weekday in shopping_days:
        return [
            make_block(
                "18:00",
                "19:15",
                "Errands",
                "Errands",
                "Protected practical block: errands, shopping or logistics.",
                fixed=True,
                priority=2,
                energy="medium",
            ),
            make_block(
                "19:15",
                "20:00",
                "Recovery / decompression",
                "Recovery",
                "Do not slot in heavy tasks.",
                fixed=True,
                priority=2,
                energy="low",
            ),
        ]

    return [
        make_block(
            "18:00",
            "20:00",
            "Recovery / light activity",
            "Recovery",
            "Friday: recovery, walk, decompression or light activity.",
            fixed=True,
            priority=2,
            energy="low",
        )
    ]


def build_light_evening_block(config: dict[str, Any], focus_key: str, window: list[str], *, is_friday: bool = False) -> Block:
    settings = focus_settings(config, focus_key)
    project = focus_name(config, focus_key)
    name = str(settings.get("light_name", f"{project} light"))
    if is_friday and focus_key == "focus_b":
        friday_suffix = str(settings.get("friday_light_suffix", "backlog closure"))
        name = f"{name} / {friday_suffix}"

    return make_block(
        window[0],
        window[1],
        name,
        str(settings.get("light_category", f"{focus_category(config, focus_key)} Light")),
        str(
            settings.get(
                "light_note",
                "Light work only: review, reading, small TODO, decision or preparation for the next deep session.",
            )
        ),
        fixed=False,
        extendable=True,
        priority=3,
        energy="low",
        project=project,
    )


def build_saturday_schedule(target_day: date, config: dict[str, Any]) -> list[Block]:
    project = active_secondary_project(target_day, config)
    fixed_times = config["fixed_times"]

    return [
        make_block(
            "09:30",
            "10:00",
            "Saturday setup",
            "Planning",
            "Pick one secondary project and a verifiable closure.",
            fixed=False,
            extendable=True,
            priority=2,
            energy="medium",
        ),
        make_block(
            "10:00",
            "12:00",
            f"{project} - deep block",
            "Secondary Project",
            "Focus vertically on a single project. No rotation across three fronts.",
            fixed=False,
            extendable=True,
            priority=2,
            energy="high",
            project=project,
        ),
        make_block(
            "12:00",
            "12:20",
            "Break",
            "Break",
            "Protected break.",
            fixed=True,
            priority=1,
            energy="low",
        ),
        make_block(
            "12:20",
            "13:30",
            f"{project} - task closure",
            "Secondary Project",
            "Close an output, update notes and leave the next action ready.",
            fixed=False,
            extendable=True,
            priority=2,
            energy="medium",
            project=project,
        ),
        make_block(
            fixed_times["lunch"][0],
            fixed_times["lunch"][1],
            "Lunch",
            "Lunch",
            "Protected block.",
            fixed=True,
            priority=1,
            energy="low",
        ),
        make_block(
            "15:30",
            "17:00",
            f"{project} - polish / buffer",
            "Secondary Project",
            "Polish or buffer. If you are low energy, use this slot to close, not to expand.",
            fixed=False,
            extendable=True,
            priority=3,
            energy="medium",
            project=project,
        ),
        make_block(
            "18:00",
            "20:00",
            "Errands / outing / physical activity / recovery",
            "Errands",
            "Flexible but protected block for practical life and recovery.",
            fixed=True,
            priority=2,
            energy="medium",
        ),
        make_block(
            fixed_times["dinner"][0],
            fixed_times["dinner"][1],
            "Dinner",
            "Dinner",
            "Protected block.",
            fixed=True,
            priority=1,
            energy="low",
        ),
        make_block(
            "22:00",
            "22:30",
            "Light review",
            "Review",
            "Light review only. No new fronts.",
            fixed=False,
            extendable=True,
            priority=4,
            energy="low",
        ),
    ]


def build_sunday_schedule(config: dict[str, Any]) -> list[Block]:
    fixed_times = config["fixed_times"]

    return [
        make_block(
            "10:30",
            "11:00",
            "Weekly planning",
            "Planning",
            "Plan without filling Sunday.",
            fixed=False,
            extendable=True,
            priority=2,
            energy="low",
        ),
        make_block(
            "11:00",
            "11:30",
            "Backlog review",
            "Review",
            "Review backlog and pick what to recover during the week.",
            fixed=False,
            extendable=True,
            priority=3,
            energy="low",
        ),
        make_block(
            fixed_times["lunch"][0],
            fixed_times["lunch"][1],
            "Lunch",
            "Lunch",
            "Protected block.",
            fixed=True,
            priority=1,
            energy="low",
        ),
        make_block(
            "18:00",
            "20:00",
            "Rest / outing / family / recovery",
            "Recovery",
            "Light Sunday. Do not turn it into a full day.",
            fixed=True,
            priority=1,
            energy="low",
        ),
        make_block(
            fixed_times["dinner"][0],
            fixed_times["dinner"][1],
            "Dinner",
            "Dinner",
            "Protected block.",
            fixed=True,
            priority=1,
            energy="low",
        ),
    ]
