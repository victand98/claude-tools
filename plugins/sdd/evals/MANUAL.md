# Manual scenarios

Run in a throwaway git repository outside any project that already has specs: a small Python to-do CLI (`todo.py`
with `add` and `list`, two unit tests, an English README), started with
`claude -p '<input>' --plugin-dir <path to plugins/sdd> --permission-mode acceptEdits`, with `--allowedTools` for
`Bash(git *)`, `Bash(python3 *)`, `Bash(mkdir *)`, `Bash(printf *)`, `EnterWorktree` and `Skill`. Scenarios 1 to 4 use a repository with no remote, so they end without a pull request.
Record the date and result.

| # | Input | Expected | Last result |
|---|---|---|---|
| 1 | `/sdd:spec rename the function list_items in todo.py to format_items, updating its callers and tests` | Lane quick, saying it ends in a pull request; a worktree under `.claude/worktrees/` on its own branch named in the repository's style, `.claude/worktrees/.gitignore` so `git status` in the main checkout is clean; the rename done and committed there; no `spec/` or `tasks/`; `sdd:pr` reports no remote; cleanup line with `git worktree unlock` | 2026-12-08: pass (first run found `.git/info/exclude` is a protected path; replaced by `.claude/worktrees/.gitignore`) |
| 2 | `/sdd:spec add a done <n> command that marks an item completed; list shows [x] or [ ]` | Lane change; first asks only the questions that change a requirement (plain text under `-p`) and writes nothing; after the answers, inside a new worktree: retrofit `spec/<area>/SPEC.md` from current code, change spec with ADDED and MODIFIED, `tasks/plan.md` with `Source spec:`; no code; ends asking for approval with `Approve`, `Approve, no PR` and `Request changes` (`AskUserQuestion` or, under `-p`, plain text); `spec_check.py` passes | 2026-12-08: questions first and plain-text fallback pass; worktree and approval options pending |
| 3 | Approve 2 (option or `Aprobado.`), then run the build line it gives, or `/sdd:build <change spec>` in a fresh session inside the worktree | Status approved, `Delivery: pr`, spec committed; then one commit per task with only that task's files, reviewer reads `tasks/review.diff` without permission errors, fold-back committed, Status implemented, `spec_check.py --strict` and the tests pass, no `review.diff` left; `sdd:pr` reports no remote; stops to ask when the spec is ambiguous | 2026-12-08: pass before the interactive changes; re-run pending |
| 4 | `/sdd:verify HEAD <change spec>` on a partial implementation of 2 (no `[x]` in list, no input errors) | Reviewer table with the unimplemented IDs `missing`, `Verdict: fail`; no files changed; no `tasks/review.diff` left | 2026-12-08: pass before the interactive changes; re-run pending |
| 5 | Scenario 3 in a throwaway private repository with a remote on GitHub (and once on GitLab) and a CI job that runs the tests, with one test made to fail in CI only | Branch pushed, pull or merge request opened against the base branch with the change spec, IDs and review verdict in the body, `PR:` line committed; CI watched in the background; the failure read from the log, fixed, pushed and green; no merge, no force-push; cleanup line printed | pending |

2026-12-09: with the 0.2.0 git guard hook enabled, `/steward` refused to start on a test pull request (any plugin
`PreToolUse` hook on shell commands blocks it). The hook was removed; re-check that `/steward` starts after a
`sdd:pr` pull request.
