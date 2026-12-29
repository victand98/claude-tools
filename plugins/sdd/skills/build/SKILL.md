---
name: build
description: Builds an approved change spec end to end, task by task with tests first and one commit per task, then runs the independent spec review, folds the change back into the living SPEC.md, checks the spec files, resolves the open points with the user and, when the spec says Delivery pr, opens the pull or merge request and watches CI. /sdd:spec starts it in a background session on approval; type it to resume a build.
allowed-tools: Read Grep Glob Bash(git status *) Bash(git rev-parse *) Bash(git merge-base *) Bash(git branch *) Bash(git switch -c *) Bash(git log *) Bash(git diff *) Bash(git add *) Bash(git commit *) Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/spec_check.py *) Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/start_build.py *)
argument-hint: <change spec path>
disable-model-invocation: true
---

Change spec to build: $ARGUMENTS

Run without pausing between tasks. **Asking the user.** Stop and ask only for the cases listed in step 2, for
`not-in-spec` findings, for the open points of section 6 and where a step below says to ask, as `${CLAUDE_PLUGIN_ROOT}/skills/spec/reference/asking.md`
describes.

Base branch, branch names, commit messages, setup and how to run checks follow
`${CLAUDE_PLUGIN_ROOT}/skills/spec/reference/workspace.md`.

## 1. Start

Begin by telling the user, in one line, which change spec this session builds and that the conversation about it
continues here.

1. Resolve the change spec: the path above, or else the change spec under `spec/` with `Status: approved`; with
   several, the one with the lowest `Build order:` in its plan. If there is none, or several without that line, ask
   which one; if there is no spec at all, tell the user to run `/sdd:spec` and stop.
2. A change spec still at `Status: proposed` has not been approved: show its summary and ask for approval first, with
   the options and the effects described in section 5 of `/sdd:spec`. Once approved, build it in this session: do not
   start another.
3. Read the change spec, the area's `SPEC.md`, and from `${CLAUDE_PLUGIN_ROOT}/skills/spec/reference/` the
   workspace reference, `asking.md` and the code rules (`code.md`). `CLAUDE.md` is already in context; do not read it
   again.
4. Read `Delivery:` in the change spec. If the line is missing, ask once whether to open a pull or merge request at
   the end, and write the answer as `Delivery: pr` or `Delivery: local`.
5. Use the plan whose `Source spec:` line names this change spec, and the `todo.md` next to it: `tasks/plan.md`, or
   `tasks/<area>/<slug>/plan.md` with several change specs. If no plan names it, write one as `/sdd:spec` describes and
   ask for approval once; ask before replacing a plan of other work. Follow the plan's `## Decisions`.
6. Check the workspace: `git branch --show-current`. On the base branch, create the change's branch with
   `git switch -c` as the workspace reference names it; the build never commits to the base branch. If the project's
   dependencies are not installed (a first check fails for that reason), run the setup from the workspace reference.
7. Run `git status --porcelain`. Changes outside the spec and `tasks/` files: ask how to handle them before starting,
   so per-task commits never take in unrelated work.
8. Set the base for the review: the `Review base: <sha>` line of the plan file when it has one, because an earlier
   session already started this build. Otherwise add that line under `Source spec:` with the output of
   `git rev-parse HEAD`, or of `git merge-base HEAD <base branch>` when some tasks are already checked off. Use the
   merge base too, and update the line, when `git merge-base --is-ancestor <sha> HEAD` fails (the branch was rebased).

## 2. Build each task

In dependency order, for each unchecked task in the task list:

1. Write a failing test for each requirement the task covers, then the code that makes it pass, then refactor what
   the task touched to the code rules. Use `agent-skills:test-driven-development` when available; these steps and the
   code rules already cover incremental delivery and simplification, so load no other skill for them unless the user
   or `CLAUDE.md` asks for it. Requirements proven by `Verify:` get that check instead. When the project has no test
   runner, ask once whether to add one or to prove the requirements with `Verify:` checks, and propose the matching
   spec edit.
2. Run the project's checks (tests, type-check, lint, build as the project defines them) and fix failures.
3. Under the task in the task list, note the tests or the `Verify:` check that prove each requirement ID
   (`BILL-004: tests/test_refunds.py::test_partial`). The review and the fold-back read them there, also when another
   session resumes the build.
4. Check the task off in the task list and commit the task: only the files it changed, staged by path, plus the plan
   and the task list when `tasks/` is tracked, with a message in the project's convention. One task, one commit, so
   every task can be reverted on its own.

Build only what the change spec says. A new idea goes under the change spec's Deferred section, not into the code. Keep
every question, doubt, suggestion and assumption that does not stop the work as an open point for section 6: note it
under `## Open points` in the plan when it appears, so it outlives a compaction or a new session.

Stop and ask the user when:

- the change spec is ambiguous, wrong, or needs a decision it does not cover (propose the edit to the spec; build
  resumes after the user agrees);
- a step is irreversible or reaches outside the repository (data migrations, deletions, deploys, anything touching
  secrets or production). Pushing the branch and opening the pull or merge request through `sdd:pr` is not such a
  step when the spec says `Delivery: pr`: the approval covered it;
- a test or check still fails after a real debugging attempt (`agent-skills:debugging-and-error-recovery` when
  available) and a second opinion: a subagent one step above this session (`model: opus` at `medium` effort from
  Sonnet, `model: opus` at `high` effort from Opus), asked for the root cause without editing files. It does
  not see this conversation, so its brief carries the failing command and its output, the attempts made and their
  results, the relevant files, the change spec path and the requirement IDs involved. Wait for its report, also when it arrives as a notification in a later turn, before changing more code.

## 3. Independent review

Note the commit under review (`git rev-parse HEAD`), invoke the `sdd:verify` skill with the review base from section 1
and the change spec path, and wait for its table and verdict. This first review covers the whole change. On
`Verdict: pass`, go on to section 4.

On `Verdict: fail`, check each finding against the code before acting on it, because a reviewer can be wrong:

- `missing`, `partial` or `broken`, and the code confirms it: fix the code or tests.
- `not-in-spec`, and the code confirms it: ask the user whether to remove the behavior or add a requirement for it.
- The code contradicts the finding: change nothing, and keep the evidence (`file:line` and why). The next review
  decides, not you.

Run the project's checks after the fixes, commit them, and invoke `sdd:verify` again as a re-review: the base is the
commit the last review covered, with the change spec path, the open rows and the evidence for each row you dispute.
After two re-reviews that still fail, stop and report the open findings instead of looping.

Note the last verdict in the plan as `Review: <verdict> at <sha>`.

## 4. Fold back and check

1. Read `${CLAUDE_PLUGIN_ROOT}/skills/spec/reference/format.md` and fold the change into `SPEC.md` as its "Fold-back"
   section describes, using the tests noted in the task list.
2. Run the spec check and fix every error:

   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_check.py" --strict
   ```

   Errors in other areas that this change did not touch are reported, not fixed. Another change spec of this
   worktree that is still waiting for its build is expected here: it does not count as a failed check. With
   `--spec-dir <dir>` the check follows a project that keeps specs elsewhere; it does not apply to other spec systems
   (OpenSpec, Spec Kit, Kiro).
3. Run the project's checks again only if a file other than the spec files and `tasks/` changed since their last
   passing run, or if they also check Markdown files.
4. Commit the fold-back (`SPEC.md`, the change spec at `Status: implemented`, `spec/README.md`).

## 5. Report

Reply with: tasks done, requirement IDs and the tests that prove them, the implementation decisions and their reasons,
the review verdict, the check commands run and the final result of each, the spec check result, the commits
(`git log --oneline <review base>..HEAD`), anything skipped or unfinished, and the open points, listed as `asking.md`
describes: those noted in the plan and the Deferred ideas this build added. Say that changes to this work are asked for
in this session. Then go on to section 6 in the same turn.

## 6. Open points

With no open points, go on to section 7. Otherwise go through them with the user now, as "Open points" in `asking.md`
describes, without waiting to be asked and before any pull request. As each answer arrives, move its point in the plan
from `## Open points` to `## Decisions` with the answer, so a resumed build does not ask it again. Offer the options
that fit each point:

- `Keep as built`: nothing changes.
- `Change it now`: only when it stays inside the approved requirements.
- `New spec`: it changes a requirement. Keep it under Deferred, as a candidate for a later `/sdd:spec`.
- `File a ticket`: only when `${CLAUDE_PLUGIN_ROOT}/skills/spec/reference/board.md` finds a board. Create one ticket
  per point, linked to the change's ticket when the board supports it, and write its key after the Deferred line as
  `→ <key>`.
- `Drop it`: remove its Deferred line, if it has one.

Make the changes picked with `Change it now` as in section 2 (test first, checks, one commit each) and invoke
`sdd:verify` on them as a re-review, with the commit the last review covered as the base. Commit the edits to Deferred.
Report in a few lines what changed. If a question closes without an answer, ask nothing more: list the points still
open and end the turn without a pull request, saying that a reply resumes here.

## 7. Next spec

When the build stopped with open findings or a question without an answer, end here: say what is open, which spec
waits for it, if any, and how to open the pull request later (`/sdd:pr <change spec>`).

When another change spec of this worktree is at `Status: approved` and has its plan, this build opens no pull request:
the last one opens a single one for all of them. Start the one with the lowest `Build order:`, without asking, with the
model and effort of its plan's `Build:` line. Follow `${CLAUDE_PLUGIN_ROOT}/skills/spec/reference/start-build.md`,
whose closing block now points at that next session, then end: two builds never work in one worktree at once.

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/start_build.py" <next change spec> --model <model> --effort <effort>
```

## 8. Pull request

With no spec left to build, `Delivery: pr` and a passing review and spec check, invoke the `sdd:pr` skill with the
change spec path. With `Delivery: local`, the work ends here, on its branch.
