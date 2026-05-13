"""Mutable runtime planner, extension handling and notifications."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

from .backlog import add_backlog_item
from .block_helpers import build_runtime_schedule, make_block
from .config import extension_minutes
from .constants import (
    ACTION_DONE,
    ACTION_EXTEND,
    ACTION_PARTIAL_BACKLOG,
    ACTION_SKIP_NEXT_FLEX,
    LATE_BACKLOG,
    LATE_CONFIRM,
    OVERFLOW_BACKLOG,
    OVERFLOW_BUFFER,
    OVERFLOW_REDUCE,
)
from .daily_log import save_daily_log
from .models import BacklogItem, RuntimeBlock
from .notifications import (
    mac_choose_block_action,
    mac_choose_late_strategy,
    mac_choose_overflow_strategy,
    mac_notify,
)
from .printing import print_plan, print_runtime_plan
from .schedule import build_schedule_for_date
from .time_utils import at_day, ceil_minutes_between, hhmm, minutes_between, wait_until
from .validation import is_extendable_block, validate_schedule


def find_first_relevant_block_index(blocks: list[RuntimeBlock], now: datetime) -> int | None:
    for index, block in enumerate(blocks):
        if block.status in {"skipped", "moved"}:
            continue
        if block.start_dt <= now < block.end_dt:
            return index
        if now < block.start_dt:
            return index
    return None


def next_active_block(blocks: list[RuntimeBlock], current_index: int) -> RuntimeBlock | None:
    for block in blocks[current_index + 1 :]:
        if block.status not in {"skipped", "moved"} and block.duration_minutes > 0:
            return block
    return None


def runtime_schedule_end(blocks: list[RuntimeBlock]) -> datetime:
    active_blocks = [block for block in blocks if block.status not in {"skipped", "moved"}]
    return max((block.end_dt for block in active_blocks), default=datetime.now())


def should_create_pre_end_alert(config: dict[str, Any], block: RuntimeBlock) -> bool:
    pre_end = int(config["pre_end_alert_minutes"])
    return block.duration_minutes > pre_end + 5


def notify_block_start(config: dict[str, Any], block: RuntimeBlock, now: datetime) -> None:
    duration = block.duration_minutes
    if block.start_dt <= now < block.end_dt:
        elapsed = minutes_between(block.start_dt, now)
        remaining = ceil_minutes_between(now, block.end_dt)
        title = f"In progress: {block.name}"
        message = (
            f"{block.start}–{block.end} | {duration} min | {block.category}\n"
            f"Elapsed: {elapsed} min. Remaining: {remaining} min.\n"
            f"{block.note}"
        )
    else:
        title = f"Starting: {block.name}"
        message = f"{block.start}–{block.end} | {duration} min | {block.category}\n{block.note}"

    block.started_notified = True
    mac_notify(config, title, message)


def notify_pre_end(config: dict[str, Any], block: RuntimeBlock) -> None:
    pre_end = int(config["pre_end_alert_minutes"])
    delta = extension_minutes(config)
    title = f"Closing in {pre_end} min: {block.name}"
    message = (
        f"Current deadline: {block.end}.\n"
        f"At the deadline you can add {delta} min, mark completed, mark partial "
        "or send the remainder to the backlog."
    )
    block.pre_end_notified = True
    mac_notify(config, title, message)


def shift_following_until_fixed(
    blocks: list[RuntimeBlock],
    current_index: int,
    delta: timedelta,
) -> int | None:
    fixed_index: int | None = None
    for index in range(current_index + 1, len(blocks)):
        block = blocks[index]
        if block.status in {"skipped", "moved"}:
            continue
        if block.fixed:
            fixed_index = index
            break
        block.start_dt += delta
        block.end_dt += delta
        block.pre_end_notified = False
    return fixed_index


def reduce_blocks_before_fixed(
    blocks: list[RuntimeBlock],
    current_index: int,
    fixed_index: int,
    overflow: int,
    config: dict[str, Any],
    *,
    include_current: bool = False,
) -> int:
    minimum = int(config.get("min_flexible_block_minutes", 10))
    remaining = overflow
    first_index = current_index if include_current else current_index + 1

    for index in range(fixed_index - 1, first_index - 1, -1):
        block = blocks[index]
        if block.fixed or block.status in {"skipped", "moved"}:
            continue
        reducible = max(0, block.duration_minutes - minimum)
        if reducible <= 0:
            continue
        reduction = min(remaining, reducible)
        block.end_dt -= timedelta(minutes=reduction)
        block.pre_end_notified = False
        remaining -= reduction
        if remaining == 0:
            break

    return remaining


def insert_overflow_buffer_block(
    blocks: list[RuntimeBlock],
    current_index: int,
    original_block: RuntimeBlock,
    minutes: int,
) -> bool:
    for index in range(current_index + 1, len(blocks)):
        block = blocks[index]
        if block.category != "Buffer" or block.fixed or block.status in {"skipped", "moved"}:
            continue
        if block.duration_minutes < minutes + 10:
            continue

        overflow_start = block.start_dt
        overflow_end = overflow_start + timedelta(minutes=minutes)
        overflow_source = make_block(
            hhmm(overflow_start),
            hhmm(overflow_end),
            f"Overflow recovery: {original_block.name}",
            original_block.category,
            f"Remainder moved from {original_block.start}–{original_block.end}.",
            fixed=False,
            extendable=True,
            priority=original_block.priority,
            energy=original_block.energy,
            project=original_block.project,
        )
        overflow_block = RuntimeBlock(overflow_source, overflow_start, overflow_end)

        block.start_dt = overflow_end
        blocks.insert(index, overflow_block)
        return True

    return False


def handle_fixed_overflow(
    config: dict[str, Any],
    blocks: list[RuntimeBlock],
    current_index: int,
    fixed_index: int,
    overflow: int,
    target_day: date,
    backlog_added: list[BacklogItem],
) -> bool:
    current = blocks[current_index]
    fixed_block = blocks[fixed_index]
    strategy = mac_choose_overflow_strategy(current, fixed_block, overflow)

    if strategy == OVERFLOW_REDUCE:
        remaining = reduce_blocks_before_fixed(blocks, current_index, fixed_index, overflow, config)
        if remaining == 0:
            return True
        strategy = mac_choose_overflow_strategy(current, fixed_block, remaining)
        overflow = remaining

    if strategy == OVERFLOW_BUFFER:
        if insert_overflow_buffer_block(blocks, current_index, current, overflow):
            current.end_dt = min(current.end_dt, fixed_block.start_dt)
            current.pre_end_notified = False
            return True
        mac_notify(
            config,
            "Buffer not available",
            "Could not find a buffer large enough. Moving the remainder to the backlog.",
            use_voice=False,
        )
        strategy = OVERFLOW_BACKLOG

    if strategy == OVERFLOW_BACKLOG:
        current.end_dt = min(current.end_dt, fixed_block.start_dt)
        current.pre_end_notified = False
        item = add_backlog_item(config, current, overflow, "overflow", target_day)
        backlog_added.append(item)
        return True

    current.end_dt = min(current.end_dt, fixed_block.start_dt)
    current.pre_end_notified = False
    return True


def handle_late_overflow(
    config: dict[str, Any],
    blocks: list[RuntimeBlock],
    current_index: int,
    overflow: int,
    target_day: date,
    backlog_added: list[BacklogItem],
) -> bool:
    current = blocks[current_index]
    strategy = mac_choose_late_strategy(current, overflow)
    max_end = at_day(target_day, str(config.get("max_end_time", "23:15")))

    if strategy == LATE_CONFIRM:
        return True

    if strategy == LATE_BACKLOG:
        item = add_backlog_item(config, current, overflow, "overflow", target_day)
        backlog_added.append(item)

    current.end_dt = min(current.end_dt, max_end)
    current.pre_end_notified = False
    return True


def extend_current_block(
    config: dict[str, Any],
    blocks: list[RuntimeBlock],
    current_index: int,
    target_day: date,
    backlog_added: list[BacklogItem],
) -> bool:
    delta_minutes = extension_minutes(config)
    delta = timedelta(minutes=delta_minutes)
    current = blocks[current_index]
    current.end_dt += delta
    current.pre_end_notified = False

    fixed_index = shift_following_until_fixed(blocks, current_index, delta)
    if fixed_index is not None:
        fixed_block = blocks[fixed_index]
        previous_block = blocks[fixed_index - 1] if fixed_index > 0 else current
        overflow = max(0, minutes_between(fixed_block.start_dt, previous_block.end_dt))
        if current.end_dt > fixed_block.start_dt:
            overflow = max(overflow, minutes_between(fixed_block.start_dt, current.end_dt))

        if overflow > 0:
            remaining = reduce_blocks_before_fixed(blocks, current_index, fixed_index, overflow, config)
            if remaining > 0:
                handle_fixed_overflow(
                    config,
                    blocks,
                    current_index,
                    fixed_index,
                    remaining,
                    target_day,
                    backlog_added,
                )

    max_end = at_day(target_day, str(config.get("max_end_time", "23:15")))
    end_dt = runtime_schedule_end(blocks)
    if end_dt > max_end:
        overflow = minutes_between(max_end, end_dt)
        handle_late_overflow(config, blocks, current_index, overflow, target_day, backlog_added)

    return True


def skip_next_flexible_block(
    config: dict[str, Any],
    blocks: list[RuntimeBlock],
    current_index: int,
) -> RuntimeBlock | None:
    current = blocks[current_index]
    for index in range(current_index + 1, len(blocks)):
        candidate = blocks[index]
        if candidate.status in {"skipped", "moved"}:
            continue
        if not is_extendable_block(config, candidate):
            if candidate.fixed:
                return None
            continue
        if candidate.start_dt > current.end_dt:
            return None

        current.end_dt = candidate.end_dt
        current.pre_end_notified = False
        candidate.status = "skipped"
        return candidate

    return None


def run_single_block(
    config: dict[str, Any],
    blocks: list[RuntimeBlock],
    index: int,
    target_day: date,
    backlog_added: list[BacklogItem],
) -> None:
    block = blocks[index]
    if block.status in {"skipped", "moved"} or block.duration_minutes <= 0:
        return

    while True:
        now = datetime.now()

        if now < block.start_dt:
            wait_until(block.start_dt)
            now = datetime.now()

        if not block.started_notified:
            notify_block_start(config, block, now)

        if should_create_pre_end_alert(config, block) and not block.pre_end_notified:
            pre_end_dt = block.end_dt - timedelta(minutes=int(config["pre_end_alert_minutes"]))
            if datetime.now() < pre_end_dt:
                wait_until(pre_end_dt)
            if datetime.now() < block.end_dt:
                notify_pre_end(config, block)

        wait_until(block.end_dt)

        if not is_extendable_block(config, block):
            block.status = "done"
            mac_notify(config, f"Done: {block.name}", "Protected block finished. Moving on.")
            return

        next_block = next_active_block(blocks, index)
        mac_notify(
            config,
            f"Time up: {block.name}",
            "Block is over. Choose to extend, complete, mark partial or reclaim time.",
            use_voice=False,
        )
        action = mac_choose_block_action(config, block, next_block)

        if action == ACTION_EXTEND:
            extend_current_block(config, blocks, index, target_day, backlog_added)
            print_runtime_plan(
                blocks,
                title=f"Agenda updated after +{extension_minutes(config)} min on '{block.name}'",
                from_index=index,
            )
            mac_notify(
                config,
                "Agenda updated",
                f"New deadline: {block.end}. Fixed blocks remain protected.",
                use_voice=False,
            )
            continue

        if action == ACTION_PARTIAL_BACKLOG:
            residual = max(extension_minutes(config), block.duration_minutes // 2)
            item = add_backlog_item(config, block, residual, "partial", target_day)
            backlog_added.append(item)
            block.status = "partial"
            mac_notify(config, "Saved to backlog", f"{item.name} | estimated remainder: {item.estimated_minutes} min.")
            return

        if action == ACTION_SKIP_NEXT_FLEX:
            skipped_block = skip_next_flexible_block(config, blocks, index)
            if skipped_block:
                item = add_backlog_item(
                    config,
                    skipped_block,
                    skipped_block.duration_minutes,
                    "skipped",
                    target_day,
                )
                backlog_added.append(item)
                mac_notify(config, "Next flexible block skipped", f"Continuing on: {block.name}.")
                print_runtime_plan(blocks, title="Updated agenda", from_index=index)
                continue
            mac_notify(
                config,
                "No skippable flexible block",
                "Moving to the next available block.",
                use_voice=False,
            )
            block.status = "done"
            return

        block.status = "done"
        message = "Marked completed." if action == ACTION_DONE else "Moving to the next block."
        mac_notify(config, f"Closed: {block.name}", message)
        return


def run_planner(config: dict[str, Any], target_day: date) -> None:
    planned_blocks = build_schedule_for_date(target_day, config)
    validate_schedule(planned_blocks, target_day)
    print_plan(target_day, planned_blocks)

    blocks = build_runtime_schedule(planned_blocks, target_day)
    now = datetime.now()
    start_index = find_first_relevant_block_index(blocks, now)

    if start_index is None:
        print("No more blocks to run for this agenda.")
        return

    first_block = blocks[start_index]
    if now < first_block.start_dt:
        mac_notify(
            config,
            "Planner started",
            f"Agenda active for {target_day.strftime('%d/%m/%Y')}.\n"
            f"Next block: {first_block.start_dt.strftime('%d/%m %H:%M')} - "
            f"{first_block.name} ({first_block.duration_minutes} min).",
        )
    else:
        mac_notify(config, "Planner started", f"Hooking into the current block: {first_block.name}.")

    backlog_added: list[BacklogItem] = []
    index = start_index
    while index < len(blocks):
        run_single_block(config, blocks, index, target_day, backlog_added)
        index += 1

    wait_until(runtime_schedule_end(blocks))
    mac_notify(config, "Day complete", "Plan closed. Wrap up calmly.")

    final_note = ""
    try:
        final_note = input("Optional final note for the daily log: ").strip()
    except (EOFError, KeyboardInterrupt):
        final_note = ""

    log_path = save_daily_log(config, target_day, blocks, backlog_added, final_note)
    print(f"Log saved at {log_path}.")


def test_notification(config: dict[str, Any]) -> None:
    mac_notify(
        config,
        "Weekly planner notification test",
        "If you see this notification, the macOS channel works. Otherwise the terminal fallback is active.",
    )
