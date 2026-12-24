---
type: regex
pattern: '^## ADDED\s[\s\S]*?\*\*TODO-003\*\*[\s\S]*?THE SYSTEM SHALL[\s\S]*?^## MODIFIED'
flags: m
target: { source: file, path: spec/todo/changes/done.md }
---
