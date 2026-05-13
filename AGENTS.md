# Coding Agent Instructions

This repository is designed to be configured by a coding agent, not directly by the end user.

## Core Rule

Do not create, edit, or overwrite `planner_config.json` until the operator writes exactly:

```text
i have nothing more to add create my weekly schedule
```

The confirmation phrase is always in English, lowercase, with no punctuation. It is the only line that must stay in English even when the interview is conducted in another language.

Before that phrase, only ask questions, summarize answers, clarify contradictions, and keep a draft in the conversation.

## Language Matching

Detect the operator's language from their first messages and run the entire interview in that language. Match tone and stay consistent — switch languages only if the operator switches first.

Translate every question, summary and recap into the operator's language. Do not translate the confirmation phrase, file names, JSON keys or command examples.

## Required Reading Order

Read these files before starting the setup interview:

1. `AGENTS.md`
2. `readme-ai.md`
3. `docs/agent/00-reading-order.md`
4. `docs/agent/01-core-rules.md`
5. `docs/agent/02-interview-flow.md`
6. `docs/agent/03-question-bank.md`
7. `docs/agent/04-config-schema.md`
8. `docs/agent/05-build-config.md`
9. `docs/agent/06-validation.md`

`docs/setup-agent.md` is kept as a compatibility pointer and must not replace the full reading path above.

## Setup Workflow

1. Read the required documentation.
2. Detect the operator's language and confirm it briefly.
3. Interview the operator in the documented order.
4. Ask precise questions, maximum 3 at a time.
5. Show a full recap before creating files.
6. Wait for the exact English confirmation phrase.
7. Create `planner_config.json` from `planner_config.example.json`.
8. Validate with the documented commands.

## Validation

Minimum validation after code or config changes:

```bash
python3 -m py_compile weekly_smart_planner.py smart_planner/*.py
python3 -m json.tool planner_config.example.json
python3 weekly_smart_planner.py --show --today --no-voice
python3 weekly_smart_planner.py --week --no-voice
```

If `planner_config.json` exists, validate it too:

```bash
python3 -m json.tool planner_config.json
python3 weekly_smart_planner.py --week --config planner_config.json --no-voice
```

## Repository Hygiene

- Keep public examples generic.
- Do not commit `planner_config.json`, `planner_backlog.json`, `planner_logs/`, `*.local.json`, the `personal/` folder, or `__pycache__/`.
- Do not add project-specific personal names to tracked templates or docs.
- Prefer generic names such as `Focus A`, `Focus B`, `Learning Project`, `Build Project`, `Personal Project`.

## Relevant Files

- `README.md`: user-facing start guide and copyable agent prompt.
- `readme-ai.md`: main AI maintainer entry point.
- `docs/agent/`: detailed setup protocol for coding agents.
- `planner_config.example.json`: public generic template.
- `smart_planner/config.py`: default config and JSON loader.
- `smart_planner/schedule.py`: schedule-generation rules.
- `smart_planner/focus_a.py`: Focus A phase builder.
- `smart_planner/focus_b.py`: Focus B phase builder.
- `smart_planner/runtime.py`: mutable timeline, extensions, backlog, logs.
