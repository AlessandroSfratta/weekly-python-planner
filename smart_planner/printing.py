"""Terminal rendering for day plans, runtime plans and week summaries."""

from __future__ import annotations

import os
import shutil
import sys
import textwrap
from datetime import date, datetime, timedelta
from typing import Any

from .models import Block, RuntimeBlock
from .schedule import build_schedule_for_date
from .time_utils import at_day, day_label, minutes_between
from .validation import validate_schedule


ANSI_CODES = {
    "reset": "\033[0m",
    "bold": "\033[1m",
    "dim": "\033[2m",
    "reverse": "\033[7m",
    "red": "\033[31m",
    "green": "\033[32m",
    "yellow": "\033[33m",
    "blue": "\033[34m",
    "magenta": "\033[35m",
    "cyan": "\033[36m",
    "white": "\033[37m",
    "bright_black": "\033[90m",
    "bright_red": "\033[91m",
    "bright_green": "\033[92m",
    "bright_yellow": "\033[93m",
    "bright_blue": "\033[94m",
    "bright_magenta": "\033[95m",
    "bright_cyan": "\033[96m",
}

CATEGORY_STYLES = {
    "Work": "bright_blue",
    "Focus A": "bright_cyan",
    "Focus A Light": "cyan",
    "Focus B": "bright_green",
    "Focus B Light": "green",
    "Secondary Project": "yellow",
    "Physical Activity": "bright_red",
    "Errands": "yellow",
    "Break": "bright_black",
    "Lunch": "bright_yellow",
    "Dinner": "bright_yellow",
    "Recovery": "bright_black",
    "Planning": "magenta",
    "Review": "bright_magenta",
    "Closure": "bright_black",
    "Buffer": "blue",
}


def terminal_width() -> int:
    return shutil.get_terminal_size((104, 20)).columns


def should_color() -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("TERM") == "dumb":
        return False
    return sys.stdout.isatty()


def paint(text: str, *styles: str) -> str:
    if not should_color():
        return text

    prefix = "".join(ANSI_CODES[style] for style in styles if style in ANSI_CODES)
    if not prefix:
        return text
    return f"{prefix}{text}{ANSI_CODES['reset']}"


def truncate(text: str, width: int) -> str:
    if len(text) <= width:
        return text
    if width <= 1:
        return text[:width]
    return text[: width - 1] + "…"


def category_badge(category: str) -> str:
    style = CATEGORY_STYLES.get(category, "white")
    return paint(f"[{category}]", style, "bold")


def print_box_header(title: str, subtitle: str = "") -> None:
    width = max(72, min(terminal_width(), 118))
    inner_width = width - 4
    title_text = truncate(title, inner_width)
    subtitle_text = truncate(subtitle, inner_width) if subtitle else ""

    print("")
    print(paint("╭" + "─" * (width - 2) + "╮", "cyan"))
    print(paint("│", "cyan") + f" {paint(title_text.ljust(inner_width), 'bold')} " + paint("│", "cyan"))
    if subtitle_text:
        print(paint("│", "cyan") + f" {paint(subtitle_text.ljust(inner_width), 'dim')} " + paint("│", "cyan"))
    print(paint("╰" + "─" * (width - 2) + "╯", "cyan"))


def planned_minutes(target_day: date, blocks: list[Block]) -> int:
    return sum(
        minutes_between(at_day(target_day, block.start), at_day(target_day, block.end))
        for block in blocks
    )


def infer_day_focus(blocks: list[Block]) -> str:
    deep_project = next((block.project for block in blocks if block.project and block.energy == "high"), None)
    if deep_project:
        return f"Deep focus: {deep_project}"
    secondary = next((block.project for block in blocks if block.category == "Secondary Project"), None)
    if secondary:
        return f"Secondary project: {secondary}"
    if any(block.category == "Review" for block in blocks):
        return "Light day: planning and recovery"
    return "Agenda"


def block_row(
    *,
    start: str,
    end: str,
    name: str,
    category: str,
    fixed: bool,
    status: str = "",
    current: bool = False,
    index: int | None = None,
) -> str:
    width = max(82, min(terminal_width(), 122))
    index_width = 4 if index is not None else 0
    name_width = max(28, min(54, width - index_width - 44))
    prefix = f"{index:>2}. " if index is not None else ""
    time_col = paint(f"{start}–{end}", "bold" if current else "white")
    name_col = truncate(name, name_width).ljust(name_width)
    if current:
        name_col = paint(name_col, "reverse", "bold")
    elif fixed:
        name_col = paint(name_col, "dim")
    tag_parts = [category_badge(category)]
    if fixed:
        tag_parts.append(paint("protected", "bright_black"))
    if status and status != "pending":
        tag_parts.append(paint(status, "yellow"))
    if current:
        tag_parts.append(paint("now", "reverse", "bold"))
    return f"{prefix}{time_col}  {name_col}  {' '.join(tag_parts)}"


def print_note(note: str, indent: str = "             ") -> None:
    if not note:
        return

    width = max(50, terminal_width() - len(indent) - 4)
    for index, line in enumerate(textwrap.wrap(note, width=width)):
        marker = "└─ " if index == 0 else "   "
        print(f"{indent}{paint(marker + line, 'dim')}")


def format_duration(minutes: int) -> str:
    hours, remainder = divmod(minutes, 60)
    if hours and remainder:
        return f"{hours}h {remainder}m"
    if hours:
        return f"{hours}h"
    return f"{remainder}m"


def print_plan(target_day: date, blocks: list[Block], *, show_notes: bool = True) -> None:
    title = f"Agenda · {day_label(target_day)} {target_day.strftime('%d/%m/%Y')}"
    subtitle = (
        f"{infer_day_focus(blocks)} · {len(blocks)} blocks · "
        f"{format_duration(planned_minutes(target_day, blocks))} planned"
    )
    print_box_header(title, subtitle)
    now = datetime.now()

    for block in blocks:
        start_dt = at_day(target_day, block.start)
        end_dt = at_day(target_day, block.end)
        current = start_dt <= now < end_dt
        print(
            block_row(
                start=block.start,
                end=block.end,
                name=block.name,
                category=block.category,
                fixed=block.fixed,
                current=current,
            )
        )
        if show_notes:
            print_note(block.note)


def print_runtime_plan(
    blocks: list[RuntimeBlock],
    title: str = "Updated agenda",
    from_index: int = 0,
) -> None:
    print_box_header(title, f"Runtime view from block #{from_index + 1}")
    for index, block in enumerate(blocks[from_index:], start=from_index + 1):
        print(
            block_row(
                start=block.start,
                end=block.end,
                name=block.name,
                category=block.category,
                fixed=block.fixed,
                status=block.status,
                index=index,
            )
        )
    print("")


def focus_summary_names(config: dict[str, Any]) -> tuple[str, str]:
    focus_projects = config.get("focus_projects", {})
    focus_a = focus_projects.get("focus_a", {})
    focus_b = focus_projects.get("focus_b", {})
    return str(focus_a.get("name", "Focus A")), str(focus_b.get("name", "Focus B"))


def print_week_plan(config: dict[str, Any], start_day: date) -> None:
    print_box_header(
        f"Week · {start_day.strftime('%d/%m/%Y')}–{(start_day + timedelta(days=6)).strftime('%d/%m/%Y')}",
        "Focus rotation, cross light evening, protected blocks",
    )
    all_blocks: list[tuple[date, Block]] = []

    for offset in range(7):
        target_day = start_day + timedelta(days=offset)
        blocks = build_schedule_for_date(target_day, config)
        validate_schedule(blocks, target_day)
        print_plan(target_day, blocks, show_notes=False)
        all_blocks.extend((target_day, block) for block in blocks)

    print_week_summary(config, all_blocks)


def print_week_summary(config: dict[str, Any], day_blocks: list[tuple[date, Block]]) -> None:
    focus_a_name, focus_b_name = focus_summary_names(config)
    work = 0
    focus_a_deep = 0
    focus_a_light = 0
    focus_b_deep = 0
    focus_b_light = 0
    secondary = 0
    physical_sessions = 0

    for target_day, block in day_blocks:
        duration = minutes_between(at_day(target_day, block.start), at_day(target_day, block.end))
        if block.category == "Work":
            work += duration
        elif block.project == focus_a_name and block.energy == "low":
            focus_a_light += duration
        elif block.project == focus_b_name and block.energy == "low":
            focus_b_light += duration
        elif block.project == focus_a_name and block.energy == "high":
            focus_a_deep += duration
        elif block.project == focus_b_name and block.energy == "high":
            focus_b_deep += duration
        elif block.category == "Secondary Project":
            secondary += duration
        elif block.category == "Physical Activity":
            physical_sessions += 1
        elif target_day.weekday() == 5 and "physical activity" in normalize_text(block.name):
            physical_sessions += 1

    rows = [
        ("Work", format_duration(work), "target 15h"),
        (f"{focus_a_name} deep", format_duration(focus_a_deep), "target 12h+"),
        (f"{focus_a_name} light", format_duration(focus_a_light), "evening"),
        (f"{focus_b_name} deep", format_duration(focus_b_deep), "target 8h+"),
        (f"{focus_b_name} light", format_duration(focus_b_light), "evening"),
        ("Secondary projects", format_duration(secondary), "Saturday vertical"),
        ("Physical activity", f"{physical_sessions} sessions", "target 2-3"),
    ]

    print_box_header("Week summary", "Planned quotas per category")
    label_width = max(len(label) for label, _, _ in rows)
    value_width = max(len(value) for _, value, _ in rows)
    for label, value, hint in rows:
        style = CATEGORY_STYLES.get(label, "white")
        label_text = paint(label.ljust(label_width), style, "bold")
        value_text = paint(value.rjust(value_width), "bold")
        print(f"{label_text}  {value_text}  {paint(hint, 'dim')}")


def normalize_text(text: str) -> str:
    return (
        text.lower()
        .replace("à", "a")
        .replace("è", "e")
        .replace("é", "e")
        .replace("ì", "i")
        .replace("ò", "o")
        .replace("ù", "u")
    )
