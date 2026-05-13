# Setup Agent Guide

This file is kept for compatibility with previous versions of the documentation.
The full coding-agent flow now starts from:

```text
readme-ai.md
```

and continues in the folder:

```text
docs/agent/
```

## Correct path

Read in this order:

1. `AGENTS.md`
2. `readme-ai.md`
3. `docs/agent/00-reading-order.md`
4. `docs/agent/01-core-rules.md`
5. `docs/agent/02-interview-flow.md`
6. `docs/agent/03-question-bank.md`
7. `docs/agent/04-config-schema.md`
8. `docs/agent/05-build-config.md`
9. `docs/agent/06-validation.md`

## Main rule

Do not create, edit or overwrite `planner_config.json` until the operator writes exactly:

```text
i have nothing more to add create my weekly schedule
```

Before that phrase, only ask questions, summarize and keep a conceptual draft in the conversation.

## Short kickoff prompt

```text
I have read the planner documentation. I will not modify files until you write exactly:
"i have nothing more to add create my weekly schedule".

I will detect your language and ask you everything in that language.
I will ask at most 3 questions at a time and show you the full recap before creating planner_config.json.
Let's start with the planner's purpose and your main focus areas.
```
