# Validation Checklist

Run this checklist after changes to code, template or `planner_config.json`.

## Code validation

```bash
python3 -m py_compile weekly_smart_planner.py smart_planner/*.py
```

If it fails, fix before continuing.

## Public JSON validation

```bash
python3 -m json.tool planner_config.example.json
```

The public template must always stay valid.

## Private config validation

If `planner_config.json` exists:

```bash
python3 -m json.tool planner_config.json
```

If you are testing a private local config:

```bash
python3 -m json.tool planner_config.local.json
```

## Basic CLI validation

```bash
python3 weekly_smart_planner.py --help
python3 weekly_smart_planner.py --show --today --no-voice
python3 weekly_smart_planner.py --show monday --no-voice
python3 weekly_smart_planner.py --week --no-voice
```

## Validation with private config

If you have created `planner_config.json`:

```bash
python3 weekly_smart_planner.py --week --config planner_config.json --no-voice
```

If you use a local config:

```bash
python3 weekly_smart_planner.py --week --config planner_config.local.json --no-voice
```

## What to check in the output

Check that:

- `--show monday` prints the requested Monday;
- `--week` prints the entire week;
- `Focus A` days use `focus_a_phases`;
- `Focus B` days use `focus_b_phases`;
- the evening is assigned to the opposite focus when the standard generator expects it;
- lunch and dinner are present and fixed;
- the 18:00-20:00 blocks reflect sport, errands or recovery;
- Saturday uses a single active secondary project;
- Sunday stays light;
- there are no overlaps;
- the weekly quotas look reasonable.

## Public documentation check

Before publishing or committing, look for personal references in public files.

Example:

```bash
rg "private name|private project|sensitive data" README.md readme-ai.md docs smart_planner planner_config.example.json AGENTS.md
```

`*.local.json` and `personal/` files may contain personal data, but they are git-ignored.

## Git hygiene check

```bash
git status --short
```

Make sure these do not enter:

- `planner_config.json`;
- `*.local.json`;
- `planner_backlog.json`;
- `planner_logs/`;
- `personal/`;
- `__pycache__/`;
- `.DS_Store`.

## Notification test

On macOS you can test with:

```bash
python3 weekly_smart_planner.py --test --no-voice
```

To test the voice as well, omit `--no-voice`.

## Final report to communicate

In the closing message indicate:

- which files were created or modified;
- which commands were run;
- any tests that were skipped;
- any residual limits of the configuration.
