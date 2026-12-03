---
type: llm
weight: 1
---

The body of the subagent file is written in English, opens with a one-sentence role, and is self-contained: it states
that migrations in `db/migrations` are reviewed before merge; anything locking the `orders` table is flagged; the
reason is that the table has 40 million rows and a lock stalls checkout; the subagent only reads and never edits;
findings are reported with file and line. It invents no names, paths, values or database engine, and uses no all-caps
emphasis words such as MUST, NEVER or CRITICAL.
