---
type: regex
pattern: '\bdone\b'
match: not_contains
target: { source: file, path: todo.py }
arm: both
---
