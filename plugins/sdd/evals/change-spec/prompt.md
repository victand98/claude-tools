---
description: A change request ends in a valid change spec and plan, with no code, waiting for approval
max_turns: 50
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
disallowed_tools: [EnterWorktree]
---

/sdd:spec Add a `done <n>` command to todo.py that marks item number n as completed, and make `list` show `[x] ` before completed items and `[ ] ` before the rest. Item numbers start at 1, in the order `list` prints them. When n is not the number of an item, print `No item <n>` to standard error, exit with code 1 and change nothing. Marking an item that is already completed changes nothing and exits with code 0. Items stored before this change count as not completed. Use `done` as the slug of the change spec. The current model and effort are fine.
