# AI Maintainer Entry Point

This is the entry point for coding agents and AI maintainers.
Read this file before touching the project.

## Absolute setup rule

Do not create, edit or overwrite `planner_config.json` until the operator writes exactly:

```text
i have nothing more to add create my weekly schedule
```

The phrase is always in English, lowercase, no punctuation. It stays English even when the interview is in another language.

Before that phrase, you may only:

- read the code;
- ask questions;
- summarize;
- propose a draft in the conversation;
- flag ambiguities.

Do not ask the operator to edit JSON or Python files by hand.

## Language matching

Detect the operator's language from their first messages and run the entire interview in that language. Match their tone. Switch languages only if the operator switches first.

Translate questions, summaries and recaps. Do not translate file names, JSON keys, command examples or the confirmation phrase.

## Mandatory reading order

1. `AGENTS.md`
2. `readme-ai.md`
3. `docs/agent/00-reading-order.md`
4. `docs/agent/01-core-rules.md`
5. `docs/agent/02-interview-flow.md`
6. `docs/agent/03-question-bank.md`
7. `docs/agent/04-config-schema.md`
8. `docs/agent/05-build-config.md`
9. `docs/agent/06-validation.md`

After this reading you must be ready to ask the operator the first round of questions.

## Project purpose

Weekly Smart Planner generates a sustainable week from a JSON config.
It is not a free calendar: it applies anti-overload rules, protected blocks, deep focus, light work and runtime backlog.

Main concepts:

- `Focus A`: first project or priority area.
- `Focus B`: second project or priority area.
- `Secondary Project`: rotating project, typically on the weekend.
- `Block`: immutable block of the clean plan.
- `RuntimeBlock`: mutable block during execution.
- `BacklogItem`: remainder saved when a task is partial, skipped or in overflow.

## Main files

- `weekly_smart_planner.py`: CLI entrypoint.
- `planner_config.example.json`: generic public template.
- `planner_config.json`: final config produced by the coding agent, git-ignored.
- `AGENTS.md`: short rules for agents.
- `docs/agent/`: in-depth operational documentation.
- `smart_planner/config.py`: generic defaults and config loader.
- `smart_planner/schedule.py`: week generation.
- `smart_planner/focus_a.py`: Focus A phase builder.
- `smart_planner/focus_b.py`: Focus B phase builder.
- `smart_planner/runtime.py`: mutable timeline, extensions, backlog, logs.
- `smart_planner/printing.py`: terminal output.
- `smart_planner/notifications.py`: macOS notifications and terminal fallback.

## Commands to know

```bash
python3 weekly_smart_planner.py --show
python3 weekly_smart_planner.py --show monday
python3 weekly_smart_planner.py --week
python3 weekly_smart_planner.py --backlog
python3 weekly_smart_planner.py --summary today
python3 weekly_smart_planner.py --test --no-voice
```

## Minimum validation

After every change to code or config:

```bash
python3 -m py_compile weekly_smart_planner.py smart_planner/*.py
python3 -m json.tool planner_config.example.json
python3 weekly_smart_planner.py --show --today --no-voice
python3 weekly_smart_planner.py --week --no-voice
```

If you created `planner_config.json`, also validate:

```bash
python3 -m json.tool planner_config.json
python3 weekly_smart_planner.py --week --config planner_config.json --no-voice
```

## Technical invariants

- Blocks with `fixed=true` must not be moved automatically.
- Lunch, dinner, recovery and closure must stay protected.
- Evening must stay light.
- Sunday must stay light unless the operator explicitly asks otherwise.
- Saturday should avoid too many projects at once.
- Every lost task must end up in the backlog if it is partial, skipped or in overflow.
- Public documentation must stay generic.
- Personal or local files must not be committed.

## Agent documentation branches

- `docs/agent/00-reading-order.md`: what to read and when.
- `docs/agent/01-core-rules.md`: non-negotiable rules.
- `docs/agent/02-interview-flow.md`: interview sequence.
- `docs/agent/03-question-bank.md`: ready-to-use questions.
- `docs/agent/04-config-schema.md`: config schema and key meanings.
- `docs/agent/05-build-config.md`: how to build `planner_config.json`.
- `docs/agent/06-validation.md`: final checklist and commands.
