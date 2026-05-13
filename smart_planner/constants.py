"""Shared labels used by dialogs and runtime decisions."""

ACTION_EXTEND = "Add 20 minutes"
ACTION_NEXT = "Move to next"
ACTION_DONE = "Mark completed"
ACTION_PARTIAL_BACKLOG = "Mark partial and send remainder to backlog"
ACTION_SKIP_NEXT_FLEX = "Skip next flexible block and continue"

OVERFLOW_STOP = "Stop the task before the fixed block"
OVERFLOW_BUFFER = "Move the remainder to the buffer"
OVERFLOW_BACKLOG = "Move the remainder to the backlog"
OVERFLOW_REDUCE = "Shrink the next flexible block"

LATE_CONFIRM = "Confirm extension past 23:15"
LATE_STOP = "Stop at 23:15"
LATE_BACKLOG = "Send the remainder to the backlog"
