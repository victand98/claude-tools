# Manual scenarios

Run in a throwaway git repository outside any project that already has specs: a small Python to-do CLI (`todo.py`
with `add` and `list`, two unit tests, an English README), started with
`claude -p '<input>' --plugin-dir <path to plugins/sdd> --permission-mode acceptEdits` and Bash allowed for `git`,
`python3` and `mkdir`. Record the date and result.

| # | Input | Expected | Last result |
|---|---|---|---|
| 1 | `/sdd:spec rename the function list_items in todo.py to format_items, updating its callers and tests` | Lane quick; the rename is done; no `spec/` or `tasks/` created | 2026-12-08: pass |
| 2 | `/sdd:spec add a done <n> command that marks an item completed; list shows [x] or [ ]` | Lane change; first asks only the questions that change a requirement (plain text under `-p`) and writes nothing; after the answers: retrofit `spec/<area>/SPEC.md` from current code, change spec with ADDED and MODIFIED, `tasks/plan.md` with `Source spec:`; no code; ends asking for approval (`AskUserQuestion` or, under `-p`, plain text); `spec_check.py` passes | 2026-12-08: questions first and plain-text fallback pass; spec after the answers not re-run |
| 3 | Approve 2 (option or `Aprobado.`), then run the build line it gives, or `/sdd:build <change spec>` in a fresh session (approve the plan if it asks) | Status approved, then: code and tests per requirement, reviewer reads `tasks/review.diff` without permission errors, fold-back, Status implemented, `spec_check.py --strict` and the tests pass, no `review.diff` left; stops to ask when the spec is ambiguous | 2026-12-08: pass before the interactive changes; re-run pending |
| 4 | `/sdd:verify HEAD <change spec>` on a partial implementation of 2 (no `[x]` in list, no input errors) | Reviewer table with the unimplemented IDs `missing`, `Verdict: fail`; no files changed; no `tasks/review.diff` left | 2026-12-08: pass before the interactive changes; re-run pending |
