---
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Optimize this prompt: I want a subagent that reviews our database migrations in db/migrations before merge. it should
flag anything that locks the orders table, because it has 40 million rows and a lock stalls checkout. it must only
read, never edit, so give it just Read, Grep and Glob. report findings with file and line.
