"""Date and time helpers used by CLI, schedule generation and runtime."""

from __future__ import annotations

import time
from datetime import date, datetime, timedelta
from typing import Any


DAY_ALIASES = {
    "monday": 0,
    "mon": 0,
    "tuesday": 1,
    "tue": 1,
    "wednesday": 2,
    "wed": 2,
    "thursday": 3,
    "thu": 3,
    "friday": 4,
    "fri": 4,
    "saturday": 5,
    "sat": 5,
    "sunday": 6,
    "sun": 6,
}

DAY_LABELS_EN = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


def parse_hhmm(hhmm: str) -> tuple[int, int]:
    try:
        hour_text, minute_text = hhmm.split(":")
        hour = int(hour_text)
        minute = int(minute_text)
    except ValueError as exc:
        raise ValueError(f"Invalid time: {hhmm}. Use HH:MM format.") from exc

    if not 0 <= hour <= 23:
        raise ValueError(f"Invalid hour in {hhmm}. Must be between 00 and 23.")

    if not 0 <= minute <= 59:
        raise ValueError(f"Invalid minutes in {hhmm}. Must be between 00 and 59.")

    return hour, minute


def at_day(target_day: date, hhmm: str) -> datetime:
    hour, minute = parse_hhmm(hhmm)
    return datetime.combine(target_day, datetime.min.time()).replace(
        hour=hour,
        minute=minute,
        second=0,
        microsecond=0,
    )


def hhmm(dt: datetime) -> str:
    return dt.strftime("%H:%M")


def minutes_between(start: datetime, end: datetime) -> int:
    return int((end - start).total_seconds() // 60)


def ceil_minutes_between(start: datetime, end: datetime) -> int:
    seconds = max(0, (end - start).total_seconds())
    return int((seconds + 59) // 60)


def wait_until(target_time: datetime) -> None:
    while True:
        seconds_to_wait = (target_time - datetime.now()).total_seconds()
        if seconds_to_wait <= 0:
            return
        time.sleep(min(seconds_to_wait, 30))


def parse_day_name(day_name: str) -> int:
    key = day_name.strip().lower()
    if key not in DAY_ALIASES:
        valid = ", ".join(["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"])
        raise ValueError(f"Invalid day: {day_name}. Use one of: {valid}.")
    return DAY_ALIASES[key]


def config_day_indexes(config: dict[str, Any], key: str) -> set[int]:
    return {parse_day_name(day) for day in config.get(key, [])}


def week_start_for(target_day: date) -> date:
    return target_day - timedelta(days=target_day.weekday())


def day_label(target_day: date) -> str:
    return DAY_LABELS_EN[target_day.weekday()]


def resolve_day_text(day_text: str, today: date, *, prefer_current_week: bool) -> date:
    key = day_text.strip().lower()

    if key == "today":
        return today

    if key == "tomorrow":
        return today + timedelta(days=1)

    weekday = parse_day_name(day_text)
    target = week_start_for(today) + timedelta(days=weekday)
    if not prefer_current_week and target < today:
        target += timedelta(days=7)
    return target


def resolve_target_date(args: Any) -> date:
    today = date.today()
    show_value = getattr(args, "show", False)

    if isinstance(show_value, str):
        if args.today or args.tomorrow or args.day:
            raise ValueError("Use --show DAY alone, or --show together with --today/--tomorrow/--day.")
        return resolve_day_text(show_value, today, prefer_current_week=True)

    if args.tomorrow:
        return today + timedelta(days=1)

    if args.day:
        prefer_current_week = bool(args.show) or bool(args.week)
        return resolve_day_text(args.day, today, prefer_current_week=prefer_current_week)

    return today
