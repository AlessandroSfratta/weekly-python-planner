# Core Rules For Coding Agents

These rules are non-negotiable. If they conflict with a vague request from the operator, these rules win until the operator gives an explicit and safe instruction.

## Confirmation rule

Do not create, edit or overwrite `planner_config.json` until the operator writes exactly:

```text
i have nothing more to add create my weekly schedule
```

The phrase is case-sensitive in spirit but compared lowercase, with no punctuation. It is the **only** line that must stay in English even when the rest of the interview is in another language.

The following are **not** equivalent — keep waiting:

- "proceed";
- "ok";
- "you can save it";
- "go ahead";
- "looks good to me";
- "nothing else";
- the same phrase translated into another language.

In these cases reply that the exact English phrase is still missing.

## Language detection

Detect the operator's language from their first messages.
Run the entire interview in that language: questions, summaries, recap and clarifications.

Switch language only if the operator clearly switches first.

Never translate:

- the confirmation phrase;
- file names;
- JSON keys;
- command examples;
- code identifiers.

## Operator role

The operator describes their life, constraints, energy, priorities and preferences.
They must not modify JSON, Python files or templates.

You translate their answers into configuration only after the final confirmation.

## Agent role

The agent must:

- read the documentation;
- detect and adopt the operator's language;
- ask short questions;
- ask at most 3 questions per message;
- accept incomplete answers and keep moving;
- clarify contradictions;
- keep a draft in the conversation;
- show the final recap;
- create `planner_config.json` only after the exact phrase;
- validate the result.

## Public repository

Keep tracked files generic.

Do not add to public files:

- personal names;
- private project names;
- specific personal routines;
- sensitive data;
- unnecessary local paths;
- references to a single use case framed as universal.

Use generic names:

- `Focus A`;
- `Focus B`;
- `Learning Project`;
- `Build Project`;
- `Personal Project`;
- `Secondary Project`.

## Files not to commit

Never commit:

- `planner_config.json`;
- `planner_config.*.local.json`;
- `*.local.json`;
- `planner_backlog.json`;
- `planner_logs/`;
- `personal/`;
- `__pycache__/`;
- `.DS_Store`;
- virtual environments.

## Anti-overload

The planner must not fill every free slot.

Keep these rules:

- few main focus blocks in the same day;
- light evening;
- light Sunday;
- Saturday oriented around one secondary project at a time;
- protected blocks not moved automatically;
- incomplete tasks moved to the backlog;
- no infinite extensions past the max end-time without runtime confirmation.

## Protected blocks

Treat as protected the blocks with `fixed=true` and the categories in `non_extendable_categories`.

Typical non-extendable categories:

- `Work`;
- `Break`;
- `Lunch`;
- `Dinner`;
- `Recovery`;
- `Closure`;
- `Physical Activity`;
- `Errands`.

## Week schedule

Use `week_schedule` only when you need to fully replace the smart generation for one or more days.

If `week_schedule.monday` exists, the planner uses those blocks for Monday instead of the smart generator.
To keep the smart behavior, leave the day absent from `week_schedule`.

## Mandatory validation

After any relevant change, run at least:

```bash
python3 -m py_compile weekly_smart_planner.py smart_planner/*.py
python3 -m json.tool planner_config.example.json
python3 weekly_smart_planner.py --show --today --no-voice
python3 weekly_smart_planner.py --week --no-voice
```

If you have created `planner_config.json`, validate that file too.
