---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Optimize this prompt: make me a Claude Code skill for writing our release notes. take the merged PR titles since the
last git tag, group them into Features and Fixes, and skip anything starting with chore: because customers don't care.
