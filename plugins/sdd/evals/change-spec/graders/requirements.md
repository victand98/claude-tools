---
type: llm
focus: { source: file, path: spec/todo/changes/done.md }
---

PASS when all of these hold, whatever the wording or the order; otherwise FAIL:
- The requirements under ADDED and MODIFIED cover: `done <n>` marks item n as completed; `list` shows `[x]` or `[ ]`;
  a number with no item prints `No item <n>`, exits with code 1 and changes nothing; marking a completed item again
  changes nothing and exits with code 0; items stored earlier count as not completed.
- They describe behavior a user can observe, not function names or internal data structures.
- They add no behavior the list above does not contain, such as an `undone` command, dates or a file format version.
