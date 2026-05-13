"""Command-line interface for Weekly Smart Planner."""

from __future__ import annotations

import argparse
from pathlib import Path

from .backlog import print_backlog
from .config import CONFIG_PATH, load_config
from .daily_log import print_summary
from .printing import print_plan, print_week_plan
from .runtime import run_planner, test_notification
from .schedule import build_schedule_for_date
from .time_utils import resolve_target_date, week_start_for
from .validation import validate_schedule, validate_week


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Weekly Smart Planner")
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--today", action="store_true", help="Use today's date.")
    target.add_argument("--tomorrow", action="store_true", help="Use tomorrow's date.")
    target.add_argument("--day", help="Day of the week: monday, tuesday, ... (short forms accepted).")

    parser.add_argument("--week", action="store_true", help="Print the full week.")
    parser.add_argument(
        "--show",
        nargs="?",
        const=True,
        default=False,
        metavar="DAY",
        help="Print the agenda without starting the runtime. Optional: --show monday.",
    )
    parser.add_argument("--backlog", action="store_true", help="Print the runtime backlog.")
    parser.add_argument("--summary", nargs="?", const="today", help="Show log: today, tomorrow or YYYY-MM-DD.")
    parser.add_argument("--test", action="store_true", help="Test the macOS notification.")
    parser.add_argument("--config", default=str(CONFIG_PATH), help="Optional path to a JSON config.")
    parser.add_argument("--no-voice", action="store_true", help="Disable the say voice for this run.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        config_path = Path(args.config)

        config = load_config(config_path)
        if args.no_voice:
            config["use_voice"] = False

        target_day = resolve_target_date(args)

        if args.test:
            test_notification(config)
            return 0

        if args.backlog:
            print_backlog(config)
            return 0

        if args.summary:
            print_summary(config, args.summary)
            return 0

        if args.week:
            start_day = week_start_for(target_day)
            validate_week(config, start_day)
            print_week_plan(config, start_day)
            return 0

        planned_blocks = build_schedule_for_date(target_day, config)
        validate_schedule(planned_blocks, target_day)

        if args.show:
            print_plan(target_day, planned_blocks)
            return 0

        run_planner(config, target_day)
        return 0

    except KeyboardInterrupt:
        print("\nPlanner interrupted manually.")
        return 130
    except ValueError as error:
        print(f"\nPlanner configuration error:\n{error}")
        return 1
