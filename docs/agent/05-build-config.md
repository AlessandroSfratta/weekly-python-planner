# Build Config Procedure

Follow this procedure only after the operator has written exactly:

```text
i have nothing more to add create my weekly schedule
```

Before that phrase, do not create or modify `planner_config.json`.

## 1. Start from the template

Use `planner_config.example.json` as a conceptual base.
Do not modify the public template to insert operator data.

Create instead:

```text
planner_config.json
```

This file is git-ignored.

## 2. Set status and profile

In the final file set:

```json
{
  "schema_version": 1,
  "profile_name": "Name chosen by the operator",
  "setup_status": "ready"
}
```

Keep `setup_confirmation_phrase` unchanged unless the operator explicitly and knowingly asks otherwise.

## 3. Translate the answers

Map the collected answers into these sections:

- runtime and notifications;
- `fixed_times`;
- `focus_projects`;
- `focus_a_days` and `focus_b_days`;
- `deep_work_windows`;
- `focus_a_phases`;
- `focus_b_phases`;
- `physical_activity_days`;
- `shopping_days`;
- `secondary_projects`;
- `secondary_rotation`;
- `non_extendable_categories`;
- optional `week_schedule`.

## 4. Keep duplicate keys consistent

For focus days, update both forms:

```json
{
  "focus_projects": {
    "focus_a": {
      "days": ["monday", "wednesday"]
    }
  },
  "focus_a_days": ["monday", "wednesday"]
}
```

Do the same for `focus_b`.

## 5. Phase rules

Every phase must have:

- `name`;
- `ratio`;
- `note`.

`category` is optional.

Good practice:

- use 3-5 phases per focus;
- make ratios sum to roughly `1.0`;
- assign the final phase to `Review` when it is a synthesis or closing;
- avoid vague phases like "work on the project".

## 6. Evening rules

The evening must stay light.

In `light_note` specify:

- allowed activities;
- forbidden activities;
- duration constraint;
- small output, if useful.

Do not turn the evening block into deep work.

## 7. Weekend rules

On a standard Saturday the code uses one secondary project active from the rotation.

Configure:

```json
{
  "secondary_rotation": [
    "Project 1",
    "Project 2",
    "Project 3",
    "Buffer / recovery / refinements"
  ]
}
```

Use `secondary_rotation_offset` to start the rotation from a different point.

Keep Sunday light unless explicitly requested otherwise.

## 8. When to use week_schedule

Use `week_schedule` if:

- a day has hours very different from the standard schema;
- the operator wants to control every block of a day;
- a completely different weekend is needed.

Do not use it if:

- you only need to change focus names;
- you only need to change focus days;
- you only need to change phases;
- you only need to change lunch, dinner or evening times.

## 9. Checks before saving

Before considering the file ready:

- verify every time is `HH:MM`;
- verify `start < end` in every custom block;
- verify days are canonical English;
- verify lunch and dinner are protected;
- verify Sunday is not full of deep work unless explicitly requested;
- verify there is no unnecessary sensitive data.

## 10. After saving

After creating `planner_config.json`, go to `06-validation.md`.
