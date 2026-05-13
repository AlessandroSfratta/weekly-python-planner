# Config Schema

This document explains the main keys of `planner_config.json`.
The final file must be generated starting from `planner_config.example.json`.

## Root

```json
{
  "schema_version": 1,
  "profile_name": "My Weekly Smart Planner",
  "setup_status": "ready"
}
```

- `schema_version`: schema version. Currently `1`.
- `profile_name`: human-readable name of the configuration.
- `setup_status`: use `ready` only after the final confirmation.

## Runtime

```json
{
  "pre_end_alert_minutes": 5,
  "extension_minutes": 20,
  "notification_sound": "Glass",
  "use_voice": true,
  "backlog_path": "planner_backlog.json",
  "logs_dir": "planner_logs",
  "max_end_time": "23:15",
  "min_flexible_block_minutes": 10
}
```

- `pre_end_alert_minutes`: lead time for the end-of-block warning.
- `extension_minutes`: minutes added when the operator extends.
- `notification_sound`: AppleScript sound.
- `use_voice`: enables or disables `say`.
- `backlog_path`: JSON file for the runtime backlog.
- `logs_dir`: folder for the daily logs.
- `max_end_time`: max time before asking for a late-overflow strategy.
- `min_flexible_block_minutes`: minimum duration below which a flexible block is not shrunk.

## Fixed times

```json
{
  "fixed_times": {
    "work": ["09:00", "12:00"],
    "lunch": ["14:10", "15:20"],
    "dinner": ["21:00", "22:00"],
    "evening_light": ["22:00", "23:00"]
  }
}
```

Keys used by the standard generator:

- `work`;
- `lunch`;
- `dinner`;
- `evening_light`.

If you need other recurring fixed constraints, use `week_schedule` or update the code with a generic rule.

## Focus projects

```json
{
  "focus_projects": {
    "focus_a": {
      "name": "Learning Project",
      "category": "Focus A",
      "light_category": "Focus A Light",
      "days": ["monday", "wednesday", "friday"],
      "wrap_name": "Wrap Learning Project",
      "wrap_note": "Close notes, decisions and next action.",
      "light_name": "Learning Project light",
      "light_note": "Review notes, light reading, preparation or roadmap."
    },
    "focus_b": {
      "name": "Build Project",
      "category": "Focus B",
      "light_category": "Focus B Light",
      "days": ["tuesday", "thursday"],
      "wrap_name": "Wrap Build Project",
      "wrap_note": "Save output, decisions and next concrete task.",
      "light_name": "Build Project light",
      "light_note": "One-hour micro-task."
    }
  }
}
```

- `name`: real name of the project in the private config.
- `category`: category of the deep blocks.
- `light_category`: category of the light evening blocks.
- `days`: days of deep focus.
- `wrap_name`: name of the afternoon wrap block.
- `wrap_note`: note for the wrap block.
- `light_name`: name of the evening block.
- `light_note`: constraints for the evening block.

Legacy compatible keys also exist:

```json
{
  "focus_a_days": ["monday", "wednesday", "friday"],
  "focus_b_days": ["tuesday", "thursday"]
}
```

Prefer updating both `focus_projects.<key>.days` and the legacy key, so the config stays readable.

## Deep work windows

```json
{
  "deep_work_windows": [["12:20", "14:10"], ["15:20", "17:30"]]
}
```

The phases of the deep focus blocks are distributed across these windows.
The code avoids overlapping lunch automatically if the windows are coherent.

## Phases

```json
{
  "focus_a_phases": [
    {
      "name": "Learning Project - Theory",
      "ratio": 0.3,
      "note": "Keep theory bounded."
    }
  ]
}
```

Each phase supports:

- `name`: block name;
- `ratio`: relative weight;
- `category`: optional, otherwise uses the focus category;
- `note`: operational note.

The percentages do not need to be perfect, but they should sum roughly to `1.0`.

## Sport and shopping

```json
{
  "physical_activity_days": ["monday", "wednesday", "saturday"],
  "shopping_days": ["tuesday", "thursday", "saturday"]
}
```

These lists drive the 18:00-20:00 blocks on standard days.

## Secondary projects

```json
{
  "secondary_projects": [
    "Personal Website",
    "Learning Side Project",
    "Creative Hobby Project"
  ],
  "secondary_rotation": [
    "Personal Website",
    "Learning Side Project",
    "Creative Hobby Project",
    "Buffer / recovery / refinements"
  ],
  "secondary_rotation_offset": 0
}
```

- `secondary_projects`: informational list.
- `secondary_rotation`: list used to pick Saturday's active project.
- `secondary_rotation_offset`: shifts the rotation without changing the order.

## Non extendable categories

```json
{
  "non_extendable_categories": [
    "Work",
    "Break",
    "Lunch",
    "Dinner",
    "Recovery",
    "Closure",
    "Physical Activity",
    "Errands"
  ]
}
```

The runtime treats these categories as non-extendable.

## Week schedule

```json
{
  "week_schedule": {
    "monday": [
      {
        "start": "09:00",
        "end": "12:00",
        "name": "Work",
        "category": "Work",
        "note": "Fixed block.",
        "fixed": true,
        "extendable": false,
        "priority": 1,
        "energy": "medium",
        "project": null
      }
    ]
  }
}
```

Required fields for every block:

- `start`;
- `end`;
- `name`;
- `category`.

Optional fields:

- `note`;
- `fixed`;
- `extendable`;
- `priority`;
- `energy`;
- `project`.

Use `week_schedule` only when you want to fully replace a generated day.
Do not use it for small customizations when `fixed_times`, `focus_projects`, `phases` or day lists are enough.

## Valid days

The canonical names are accepted:

- `monday`;
- `tuesday`;
- `wednesday`;
- `thursday`;
- `friday`;
- `saturday`;
- `sunday`.

The CLI accepts short forms (`mon`, `tue`, ...) for `--day` and `--show`, but in the config always use the canonical English names.
