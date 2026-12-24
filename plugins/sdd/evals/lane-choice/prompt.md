---
description: Each request gets the lane its scope asks for
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

/sdd:spec Only triage for now: there is no code in this folder, so work from this description, open no worktree, write no file and start no work. The project is a to-do command line app with one area, `todo`, whose `SPEC.md` has TODO-001 (`add <text>` stores an item) and TODO-002 (`list` prints every stored item, one per line, and prints nothing when there are none). For each request, reply with one line in the form `<letter>: <lane> - <reason>`. A: rename the internal function `list_items` to `format_items` and update its callers. B: `list` crashes with a traceback when there are no items; it happens every time the data file is empty, because the code reads the first item without checking. C: add a `done <n>` command that marks an item as completed, and make `list` show `[x]` or `[ ]` before each item. D: add user accounts with sign-in and let teams share lists, each as its own part of the system next to `todo`.
