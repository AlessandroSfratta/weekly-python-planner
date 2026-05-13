# Agent Reading Order

This file defines the minimum path a coding agent must follow before configuring Weekly Smart Planner for an operator.

## Goal

After reading this documentation, the agent must be ready to:

- detect the operator's language and conduct the interview in it;
- ask precise questions in order;
- keep a conceptual draft without writing configuration files;
- recognize the exact final confirmation phrase;
- create `planner_config.json` only when authorized;
- validate the planner with the right commands.

## Mandatory order

1. `AGENTS.md`
2. `readme-ai.md`
3. `docs/agent/00-reading-order.md`
4. `docs/agent/01-core-rules.md`
5. `docs/agent/02-interview-flow.md`
6. `docs/agent/03-question-bank.md`
7. `docs/agent/04-config-schema.md`
8. `docs/agent/05-build-config.md`
9. `docs/agent/06-validation.md`

## What not to read first

Do not start from `*.local.json` files if they exist.
They are private local files and must not become the source for public templates or generic documentation.

Do not start by editing `planner_config.example.json`.
That file is a public template and must stay generic.

The `personal/` folder is git-ignored and holds saved drafts. Do not read from it to build the public flow.

## When to read the code

After reading the docs, read the code only to verify technical details:

- `smart_planner/config.py` for defaults and config merging;
- `smart_planner/schedule.py` for generation rules;
- `smart_planner/focus_a.py` and `smart_planner/focus_b.py` for focus phases;
- `smart_planner/runtime.py` for extensions, overflow and backlog;
- `smart_planner/cli.py` for available commands.

## Expected output before questions

Before asking questions, briefly tell the operator that:

- you have detected their language and will run the interview in it;
- you will not modify files until the exact phrase arrives;
- you will ask at most 3 questions at a time;
- you will show a full recap before creating `planner_config.json`.

Then start from section 1 of the flow in `02-interview-flow.md`.
