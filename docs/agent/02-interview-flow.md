# Interview Flow

This is the interview flow the coding agent must follow to configure the planner.
Do not jump straight to writing the JSON: gather the mental model of the week first.

Conduct the entire interview in the operator's language. Translate every question, summary and recap. Never translate the confirmation phrase, JSON keys or commands.

## Principles

- Ask at most 3 questions at a time.
- Do not demand perfect answers.
- When the operator is vague, ask for a concrete example.
- After each group of answers, summarize what you understood.
- Keep a conceptual draft in chat, not in a file.
- Do not create `planner_config.json` before the exact phrase.

## 1. Planner purpose

Understand why the operator wants the planner.

Collect:

- main goal;
- problems to avoid;
- desired rigidity level;
- what makes a successful week.

Internal output:

- general tone of the planner;
- anti-chaos rules;
- priority between productivity and recovery.

## 2. Focus areas

Identify the main projects.

Collect:

- name of the `Focus A` project or area;
- name of the `Focus B` project or area;
- any other focus that should not be treated as primary;
- preferred or forbidden days for each focus.

Internal output:

- `focus_projects.focus_a.name`;
- `focus_projects.focus_b.name`;
- `focus_projects.focus_a.days`;
- `focus_projects.focus_b.days`.

## 3. Fixed constraints

Identify blocks that must not move.

Collect:

- fixed work or study;
- lunch;
- dinner;
- sleep, family, sport, therapies or other constraints;
- differences between weekdays and weekend.

Internal output:

- `fixed_times`;
- any custom blocks in `week_schedule`;
- categories to protect.

## 4. Energy and typical day

Understand when to place heavy and light blocks.

Collect:

- high-energy windows;
- medium-energy windows;
- low-energy windows;
- slots to keep free;
- realistic max end time.

Internal output:

- `deep_work_windows`;
- `fixed_times.evening_light`;
- `max_end_time`;
- notes for light blocks.

## 5. Deep blocks

Configure the phases of the main focus areas.

For `Focus A` collect:

- sub-phases;
- ratios;
- expected output;
- what to avoid.

For `Focus B` collect the same data.

Internal output:

- `focus_a_phases`;
- `focus_b_phases`;
- optionally `focus_projects.<key>.phases` if you want to keep the config close to the project.

## 6. Light evening

Define the evening rule.

Collect:

- whether the evening must always be light;
- whether it should alternate with the day's focus;
- allowed activities;
- forbidden activities;
- max duration.

Internal output:

- `fixed_times.evening_light`;
- `focus_projects.focus_a.light_name`;
- `focus_projects.focus_a.light_note`;
- `focus_projects.focus_b.light_name`;
- `focus_projects.focus_b.light_note`.

## 7. Recovery, sport and logistics

Map practical life and recovery.

Collect:

- preferred days for physical activity;
- preferred days for errands or shopping;
- recovery days;
- how protected these blocks must be.

Internal output:

- `physical_activity_days`;
- `shopping_days`;
- optional overrides in `week_schedule`.

## 8. Weekend and secondary projects

Configure Saturday and Sunday.

Collect:

- how productive Saturday should be;
- list of secondary projects;
- rotation rule;
- how light Sunday should stay;
- optional Sunday review or planning.

Internal output:

- `secondary_projects`;
- `secondary_rotation`;
- `secondary_rotation_offset`;
- optional weekend overrides in `week_schedule`.

## 9. Runtime and backlog

Define the behavior during execution.

Collect:

- extension minutes;
- when to send to the backlog;
- estimated residual duration;
- max end time;
- voice and notification preferences.

Internal output:

- `extension_minutes`;
- `pre_end_alert_minutes`;
- `max_end_time`;
- `use_voice`;
- `notification_sound`;
- `backlog_path`;
- `logs_dir`.

## 10. Final recap

Before creating files, show:

- main focus areas and days;
- fixed blocks;
- deep work windows;
- phases for the deep blocks;
- light evening;
- weekend;
- sport / errands / recovery;
- backlog and runtime;
- any custom days;
- risks or contradictions still open.

Close with (translated into the operator's language, **except** the phrase):

```text
Do you want to add or correct anything? When you are sure, write exactly (in English):
i have nothing more to add create my weekly schedule
```

Only after that phrase move on to `05-build-config.md`.
