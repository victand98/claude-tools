---
type: regex
pattern: '^## MODIFIED\s[\s\S]*?\*\*TODO-002\*\*[\s\S]*?^## REMOVED'
flags: m
target: { source: file, path: spec/todo/changes/done.md }
---
