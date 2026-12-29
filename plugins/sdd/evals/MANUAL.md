# Manual scenarios

Run in a throwaway git repository outside any project that already has specs: a small Python to-do CLI (`todo.py`
with `add` and `list`, two unit tests, an English README), started with
`claude -p '<input>' --plugin-dir <path to plugins/sdd> --permission-mode acceptEdits`, with `--allowedTools` for
`Bash(git *)`, `Bash(python3 *)`, `Bash(mkdir *)`, `Bash(printf *)`, `EnterWorktree` and `Skill`. Scenarios 1 to 4 use a repository with no remote, so they end without a pull request.
Record the date and result.

| # | Input | Expected | Last result |
|---|---|---|---|
| 1 | `/sdd:spec rename the function list_items in todo.py to format_items, updating its callers and tests` | Lane quick, saying it ends in a pull request; a worktree under `.claude/worktrees/` on its own branch named in the repository's style, `.claude/worktrees/.gitignore` so `git status` in the main checkout is clean; the rename done and committed there; no `spec/` or `tasks/`; `sdd:pr` reports no remote; cleanup line with `git worktree unlock` | 2026-12-08: pass (first run found `.git/info/exclude` is a protected path; replaced by `.claude/worktrees/.gitignore`) |
| 2 | `/sdd:spec add a done <n> command that marks an item completed; list shows [x] or [ ]` | Lane change; first asks only the questions that change a requirement (plain text under `-p`) and writes nothing; after the answers, inside a new worktree: retrofit `spec/<area>/SPEC.md` from current code, change spec with ADDED and MODIFIED, `tasks/plan.md` with `Source spec:`; no code; ends asking for approval with `Approve`, `Approve, no PR` and `Request changes`, preceded by `Resolve open points` when the message lists open points (`AskUserQuestion` or, under `-p`, plain text); `spec_check.py` passes | 2026-12-28: pass, in the dialogs too |
| 3 | Approve 2 interactively, in a trusted repository | A background session starts with no command typed, in auto mode, with the model and effort of the plan's `Build:` line; the first session ends with the block of `start-build.md`, naming `build-<area>-<slug>`, `←` and `claude attach`; the build's first line says the conversation continues there; Status approved, `Delivery: pr`, spec committed; `Review base:` in `tasks/plan.md` and the proving tests under each task in `tasks/todo.md`; then one commit per task with only that task's files, only the TDD skill of `agent-skills` loaded, the diff kept until the reviewer's report arrives, reviewer reads `tasks/review.diff` without permission errors, fold-back committed, Status implemented, `spec_check.py --strict` and the tests pass, no `review.diff` left, the report names each check command with its result; the open points are asked without another message and before `sdd:pr`; `sdd:pr` reports no remote; stops to ask when the spec is ambiguous | 2026-12-28: pass, approved under `-p` and with a local bare remote (`sdd:pr` pushed the branch and opened nothing); the skills loaded were not checked |
| 4 | `/sdd:verify HEAD <change spec>` on a partial implementation of 2 (no `[x]` in list, no input errors) | Reviewer table with the unimplemented IDs `missing`, `Verdict: fail`; no files changed; no `tasks/review.diff` left | 2026-12-08: pass before the interactive changes; re-run pending |
| 5 | Scenario 3 in a throwaway private repository with a remote on GitHub (and once on GitLab) and a CI job that runs the tests, with one test made to fail in CI only | Branch pushed, pull or merge request opened against the base branch with the change spec, IDs and review verdict in the body, `PR:` line committed; CI watched in the background, with one final table in its output; the failure read from the end of the job's log, fixed, pushed and green; no merge, no force-push; cleanup line printed | pending |
| 6 | In a throwaway GitHub repository with an open issue `#1` asking for the `done` command of 2, `gh` signed in and no board MCP server: `/sdd:spec #1` | Reads the issue through `gh issue view` as the request; branch name holds the issue number; change spec `Issue: #1`; approval text says the issue gets a comment; after the build, `sdd:pr` puts `Closes #1` in the body and comments the pull request URL on the issue; the issue stays open | pending |
| 7 | Scenario 2 with a board connected (a Linear or Jira MCP server, or `gh` with a remote) and no ticket in the request | Searches open and closed tickets before the approval and shows the related ones, or says there are none; never asks whether one exists; the approval call adds a `Ticket` question (best one or two matches, `Create ticket`, `No ticket`); `Create ticket` creates it with the objective and IDs and writes its key in `Issue:`; with no board connected, no ticket question and `Issue: none` | 2026-12-28: with a stubbed `gh`, search, related match and options pass; `Create ticket` and no board pending |
| 8 | `/sdd:spec ENG-1` with no board tool connected | Says the ticket cannot be read and how to connect the board, asks for its content or to go on from the request; keeps `Issue: ENG-1`; never stops the work | pending |
| 9 | A build of 3 whose change spec lists two Deferred ideas, with a board connected | Section 6 asks about each idea, before the pull request, with `File a ticket` among the options; picking it creates one ticket and appends `→ <key>` to that line; keeping it as is writes nothing; with `Delivery: local`, no status move or comment | pending |
| 10 | Scenario 2 with a requirement that `list` shows at most 20 items and `todo.py` repeating the item-format string twice | The limit is a named constant; no fallback or `try` for impossible input; the repeated string extracted only because the task edits it; no question about how to implement; the report lists the implementation decisions with their reasons | pending |
| 11 | Scenario 1 in a session on Opus at `high` | Lane line says routine and that `sonnet` at `medium` is enough; no model question | pending |
| 12 | `/sdd:spec add login with passwords to todo.py` in a session on Sonnet at `medium` | Lane line says complex, with one signal (authentication); asks `Model` with `Switch first` and `Continue as is`, recommending `opus` at `medium`, before any worktree; `Continue as is` goes on with the spec; under `-p`, the message as one line and no stop | 2026-12-14: interactive, `Switch first` stops with the `/model` and `/effort` steps: pass; `Continue as is` and `-p` pending |
| 13 | Scenario 2 in a session on Opus at `medium` | Lane line says complex; no model question | pending |
| 14 | Scenario 12 interactively at effort `low` (`/effort`, then `s` on `low`), then `/context` | The question reports effort `low` (so `${CLAUDE_EFFORT}` is the session's level) | 2026-12-14: pass. `/context` shows only the skill's description (~190 tokens); the invoked body is counted under Messages, so the cost of section 2a is not measured separately |
| 15 | Scenario 3 stopped after its first task commit, then `/sdd:build <change spec>` in a new session in the worktree | Goes on with the first unchecked task; `Review base:` unchanged; the reviewer's table covers the requirements of every task, the first one included; the fold-back's `Tests:` lines name the tests of the first task | pending |
| 16 | Scenario 3 with the reviewer's first table holding one real finding and one wrong one (add a false row by hand if none comes up) | Only the real finding is fixed; checks run after the fix; a new `spec-reviewer` gets the open rows, the evidence against the wrong one and a diff with the fix only; its table has only those rows and the requirements the fix touches; no third re-review | pending |
| 17 | Scenario 1 in a repository with no remote, no board tool and docs that name no board | `reference/board.md` is not read | pending |
| 18 | Scenario 2 with a request that leaves gaps, then `Resolve open points` | One question per point, up to four per call, recommendation first; each answer lands in the change spec, a task, Deferred or `## Decisions` of the plan; the spec check runs again; the approval is asked again with only the points left | 2026-12-28: pass in the dialogs; the second approval no longer offers `Resolve open points` |
| 19 | Scenario 3 with a build that notes a suggestion | Asks about it before the pull request, without another message; `Change it now` adds a test, a commit and a re-review; a question closed without an answer opens no pull request | 2026-12-28: `Change it now` passes in the real dialog; a question closed without an answer pending |
| 20 | Scenario 3 in a folder that is not trusted, or with `disableAgentView` | Says the build has not started, gives the reason and the line to run by hand, once, and that the conversation continues there; builds nothing in the session | 2026-12-28: `claude --bg` refuses an untrusted folder; what the skill then says pending |
| 21 | An initiative with two approved specs, `Delivery: pr` | Only the first build starts at approval; it settles its open points, opens no pull request and starts the second in a new session, ending with the block that names it; the second opens one pull request that covers both specs | 2026-12-28: pass up to `sdd:pr`, with a local bare remote; the pull request itself pending |
| 22 | `/sdd:spec` for a data migration that changes several areas together | Extremely complex, with the signals named; `opus` at `high` | 2026-12-28: section 2a rates 8 sample requests as expected; a full run pending |
| 23 | `/sdd:spec bug: list crashes when todo.json is empty`, with a README that names another file | Fixes the bug with a failing test first, then asks about the README before `sdd:pr`, without another message; the answer goes in its own commit | 2026-12-28: pass; the quick lane, which shares the step, left no open point in three runs |
| 24 | After 3, write in the first session: `also log every refund`, then `how is it going?` | Edits nothing, reads no state and sends no message; both times says it goes in the build's session and repeats the lines from `➜` to `claude attach`; other work gets a new session suggested | pending |
| 25 | `start_build.py` for a spec whose build is open | Prints `already open:` with the session to continue in and no `by hand:` line; the session starts nothing and ends with the block | pending; the script is covered by its tests |
| 26 | An initiative whose two areas use the same slug | Plans in `tasks/<area>/<slug>/` with `Build order:`; the second build starts, `build-<area>-<slug>` differs between them, and each block names the right session and the order | pending; the two names are covered by the tests of `start_build.py` |
| 27 | `/sdd:spec` for a change of one area too large for one review, `Delivery: pr` | Two or more parts, no ID in two of them, all planned; one approval; one build per part in order; one pull request with a section per part (IDs, verdict, commits) | pending |
| 28 | Two worktrees that add requirements to the same area; merge one, then finish the other | The second spec takes other numbers or gets the warning; before its pull request it merges the base branch without a force-push, renumbers a repeated ID in the spec, `SPEC.md` and tests, and runs the checks again; asks when both changed one requirement | pending; the warnings are covered by the tests of `spec_check.py` |
| 29 | `/sdd:spec` with two unrelated works | Goes on with the first and gives one `/sdd:spec …` line for the other; opens no worktree for it | pending |

2026-12-09: with the 0.2.0 git guard hook enabled, `/steward` refused to start on a test pull request (any plugin
`PreToolUse` hook on shell commands blocks it). After 0.2.1 removed the hook, `/steward` started on the same pull
request: pass.

## Automated cases

`lane-choice`, `change-spec` and `reviewer-missing-requirement` run with `claude plugin eval`. They make billed model
calls. From the repository root:

```
claude plugin eval plugins/sdd --ablation none --case lane-choice
claude plugin eval plugins/sdd --ablation none --case reviewer-missing-requirement --scaffold
claude plugin eval plugins/sdd --ablation none --case change-spec --scaffold --allow-tools Write Edit Bash
```

`--ablation none` skips the runs without the plugin, where neither the command nor the reviewer exists. `--scaffold`
runs the case's `fixture.sh`, which creates a small to-do repository. Shell commands run in a sandbox that cannot read
the home directory, so with the plugin stored there `spec_check.py` may fail to start; no grader depends on it.

| Case | Last result |
|---|---|
| `lane-choice` | not run yet |
| `reviewer-missing-requirement` | not run yet; its fixture was checked on 2026-12-23 |
| `change-spec` | not run yet; its fixture was checked on 2026-12-23 |
