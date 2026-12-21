---
name: build
description: Builds an approved change spec end to end, task by task with tests first and one commit per task, then runs the independent spec review, folds the change back into the living SPEC.md, checks the spec files and, when the spec says Delivery pr, opens the pull or merge request and watches CI. Run it in a fresh session after /sdd:spec.
allowed-tools: Read Grep Glob Bash(git status *) Bash(git rev-parse *) Bash(git branch *) Bash(git switch -c *) Bash(git log *) Bash(git diff *) Bash(git add *) Bash(git commit *) Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/spec_check.py *)
argument-hint: <change spec path>
disable-model-invocation: true
---

Change spec to build: $ARGUMENTS

Run without pausing between tasks. **Asking the user.** Stop and ask only for the cases listed in step 2, for
`not-in-spec` findings and where a step below says to ask, as `${CLAUDE_PLUGIN_ROOT}/skills/spec/reference/asking.md`
describes.

Base branch, branch names, commit messages and setup follow `${CLAUDE_PLUGIN_ROOT}/skills/spec/reference/workspace.md`.

## 1. Start

1. Resolve the change spec: the path above, or else the only change spec under `spec/` with `Status: approved`. If
   there is none, or several, ask which one; if there is no spec at all, tell the user to run `/sdd:spec` and stop.
2. A change spec still at `Status: proposed` has not been approved: show its summary and ask for approval first, with
   the options and the effects described in section 5 of `/sdd:spec`.
3. Read the change spec, the area's `SPEC.md`, and from `${CLAUDE_PLUGIN_ROOT}/skills/spec/reference/` the spec
   format (`format.md`), the workspace reference, `asking.md` and the code rules (`code.md`). `CLAUDE.md` is already in
   context; do not read it again.
4. Read `Delivery:` in the change spec. If the line is missing, ask once whether to open a pull or merge request at
   the end, and write the answer as `Delivery: pr` or `Delivery: local`.
5. Use `tasks/plan.md` and `tasks/todo.md` (or `tasks/<area>/…`) only when the plan's `Source spec:` line names this
   change spec. If the plan is missing, write it as `/sdd:spec` describes and ask for approval once; on a mismatch, ask.
6. Check the workspace: `git branch --show-current`. On the base branch, create the change's branch with
   `git switch -c` as the workspace reference names it; the build never commits to the base branch. If the project's
   dependencies are not installed (a first check fails for that reason), run the setup from the workspace reference.
7. Run `git status --porcelain`. Changes outside the spec and `tasks/` files: ask how to handle them before starting,
   so per-task commits never take in unrelated work.
8. Note the base for the review: `git rev-parse HEAD`.

## 2. Build each task

In dependency order, for each unchecked task in the task list:

1. Write a failing test for each requirement the task covers, then the code that makes it pass, then refactor what
   the task touched to the code rules (`agent-skills:incremental-implementation`,
   `agent-skills:test-driven-development` and, within the code rules' scope, `agent-skills:code-simplification` when
   available). Requirements
   proven by `Verify:` get that check instead. When the project has no test runner, ask once whether to add one or to
   prove the requirements with `Verify:` checks, and propose the matching spec edit.
2. Run the project's checks (tests, type-check, lint, build as the project defines them) and fix failures.
3. Record which tests prove which requirement IDs, for the fold-back.
4. Check the task off in the task list and commit the task: only the files it changed, staged by path, plus the task
   list when `tasks/` is tracked, with a message in the project's convention. One task, one commit, so every task can
   be reverted on its own.

Build only what the change spec says. A new idea goes under the change spec's Deferred section, not into the code.
Stop and ask the user when:

- the change spec is ambiguous, wrong, or needs a decision it does not cover (propose the edit to the spec; build
  resumes after the user agrees);
- a step is irreversible or reaches outside the repository (data migrations, deletions, deploys, anything touching
  secrets or production). Pushing the branch and opening the pull or merge request through `sdd:pr` is not such a
  step when the spec says `Delivery: pr`: the approval covered it;
- a test or check still fails after a real debugging attempt (`agent-skills:debugging-and-error-recovery` when
  available) and a second opinion: a subagent on `model: opus` at `high` effort, asked for the root cause without
  editing files. It does not see this conversation, so its brief carries the failing command and its output, the
  attempts made and their results, the relevant files, the change spec path and the requirement IDs involved.

## 3. Independent review

Invoke the `sdd:verify` skill with the base from step 1 and the change spec path, and wait for its table and verdict.
Then act on the findings:

- `missing`, `partial` or `broken`: fix the code or tests.
- `not-in-spec`: ask the user whether to remove the behavior or add a requirement for it.

Commit the fixes and re-run the review. After two re-reviews that still fail, stop and report the open findings
instead of looping.

## 4. Fold back and check

1. Fold the change into `SPEC.md` as "Fold-back" in the format reference describes, using the tests recorded in step 2.
2. Run the spec check and fix every error:

   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_check.py" --strict
   ```

   Errors in other areas that this change did not touch are reported, not fixed. With `--spec-dir <dir>` the check
   follows a project that keeps specs elsewhere; it does not apply to other spec systems (OpenSpec, Spec Kit, Kiro).
3. Run the project's checks one last time.
4. Commit the fold-back (`SPEC.md`, the change spec at `Status: implemented`, `spec/README.md`).

## 5. Report

Reply with: tasks done, requirement IDs and the tests that prove them, the implementation decisions and their reasons,
the review verdict, the spec check result, the commits (`git log --oneline <base>..HEAD`), and anything skipped or still open. List the Deferred ideas, each one a candidate
for a later `/sdd:spec`.

When a board is available (`${CLAUDE_PLUGIN_ROOT}/skills/spec/reference/board.md`) and Deferred lists ideas, ask
with `AskUserQuestion` (header `Deferred`), options `File as tickets` and `Not now`. `File as tickets` creates one
ticket per idea, linked to the change's ticket when the board supports it, and writes each key after its line as
`→ <key>`; commit that edit. Then go on to section 6 without waiting for anything else.

## 6. Pull request

With `Delivery: pr` and a passing review and spec check, invoke the `sdd:pr` skill with the change spec path. With
`Delivery: local`, or when the build stopped with open findings, end here and say how to open it later
(`/sdd:pr <change spec>`).
