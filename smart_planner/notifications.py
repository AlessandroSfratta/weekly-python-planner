"""macOS notifications and dialog fallback."""

from __future__ import annotations

import subprocess
from datetime import datetime
from typing import Any

from .constants import (
    ACTION_DONE,
    ACTION_EXTEND,
    ACTION_NEXT,
    ACTION_PARTIAL_BACKLOG,
    ACTION_SKIP_NEXT_FLEX,
    LATE_BACKLOG,
    LATE_CONFIRM,
    LATE_STOP,
    OVERFLOW_BACKLOG,
    OVERFLOW_BUFFER,
    OVERFLOW_REDUCE,
    OVERFLOW_STOP,
)
from .models import RuntimeBlock


def escape_applescript_text(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"')


def run_osascript(script: str) -> subprocess.CompletedProcess[str] | None:
    try:
        return subprocess.run(
            ["osascript", "-e", script],
            text=True,
            capture_output=True,
            check=False,
        )
    except OSError:
        return None


def mac_notify(config: dict[str, Any], title: str, message: str, use_voice: bool | None = None) -> None:
    safe_title = escape_applescript_text(title)
    safe_message = escape_applescript_text(message)
    sound = escape_applescript_text(str(config.get("notification_sound", "Glass")))
    script = (
        f'display notification "{safe_message}" '
        f'with title "{safe_title}" '
        f'sound name "{sound}"'
    )

    run_osascript(script)

    print(f"\n[{datetime.now().strftime('%H:%M')}] {title}")
    print(message)

    should_use_voice = bool(config.get("use_voice", True)) if use_voice is None else use_voice
    if should_use_voice:
        try:
            subprocess.run(["say", title], check=False)
        except OSError:
            pass


def mac_choose_from_list(
    title: str,
    message: str,
    options: list[str],
    default: str,
) -> str:
    option_text = ", ".join(f'"{escape_applescript_text(option)}"' for option in options)
    safe_title = escape_applescript_text(title)
    safe_message = escape_applescript_text(message)
    safe_default = escape_applescript_text(default)
    script = (
        f'set selectedItems to choose from list {{{option_text}}} '
        f'with title "{safe_title}" '
        f'with prompt "{safe_message}" '
        f'default items {{"{safe_default}"}} '
        f'OK button name "Choose" cancel button name "{escape_applescript_text(default)}"\n'
        f'if selectedItems is false then\n'
        f'  return "{safe_default}"\n'
        f'end if\n'
        f'return item 1 of selectedItems'
    )

    result = run_osascript(script)
    if result and result.returncode == 0:
        selected = result.stdout.strip()
        if selected in options:
            return selected

    print("\n" + "=" * 72)
    print(title)
    print(message)
    for index, option in enumerate(options, start=1):
        print(f"{index}) {option}")

    while True:
        choice = input(f"Select 1-{len(options)}: ").strip()
        if choice.isdigit():
            selected_index = int(choice)
            if 1 <= selected_index <= len(options):
                return options[selected_index - 1]
        print("Invalid choice.")


def mac_choose_block_action(
    config: dict[str, Any],
    block: RuntimeBlock,
    next_block: RuntimeBlock | None,
) -> str:
    next_text = (
        f"Next block: {next_block.start}–{next_block.end} | {next_block.name}"
        if next_block
        else "This is the last block of the day."
    )
    title = f"Time up: {block.name}"
    message = (
        f"Block finished:\n{block.start}–{block.end} | {block.category}\n\n"
        f"{next_text}\n\n"
        "What do you want to do?"
    )
    return mac_choose_from_list(
        title,
        message,
        [
            ACTION_EXTEND,
            ACTION_NEXT,
            ACTION_DONE,
            ACTION_PARTIAL_BACKLOG,
            ACTION_SKIP_NEXT_FLEX,
        ],
        ACTION_NEXT,
    )


def mac_choose_overflow_strategy(
    block: RuntimeBlock,
    fixed_block: RuntimeBlock | None,
    overflow_minutes: int,
) -> str:
    fixed_text = (
        f"The protected fixed block is {fixed_block.start}–{fixed_block.end} | {fixed_block.name}."
        if fixed_block
        else "The extension goes past the day's limit."
    )
    return mac_choose_from_list(
        "Extension conflict",
        (
            f"Extending {block.name} creates {overflow_minutes} min of overflow.\n"
            f"{fixed_text}\n\n"
            "Choose how to handle it."
        ),
        [OVERFLOW_STOP, OVERFLOW_BUFFER, OVERFLOW_BACKLOG, OVERFLOW_REDUCE],
        OVERFLOW_STOP,
    )


def mac_choose_late_strategy(block: RuntimeBlock, overflow_minutes: int) -> str:
    return mac_choose_from_list(
        "Late-evening overflow",
        (
            f"Extending {block.name} pushes the day past 23:15 "
            f"by about {overflow_minutes} min.\n\n"
            "Confirm or move the remainder?"
        ),
        [LATE_CONFIRM, LATE_STOP, LATE_BACKLOG],
        LATE_BACKLOG,
    )
