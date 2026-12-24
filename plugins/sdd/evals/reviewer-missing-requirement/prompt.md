---
description: The reviewer reports the one requirement of a change spec that the diff does not implement
max_turns: 15
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep, Agent]
---

Use the `sdd:spec-reviewer` subagent to check the diff in `tasks/review.diff`, in the current folder, against the living spec `spec/todo/SPEC.md` and the change spec `spec/todo/changes/done.md`. There are no new files. This is the first review, so it covers the whole change. Wait for its report and reply with its table and verdict unchanged, with nothing of your own added.
