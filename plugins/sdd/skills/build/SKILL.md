---
name: build
description: Builds an approved change spec end to end, task by task with tests first, then runs the independent spec review, folds the change back into the living SPEC.md and checks the spec files. Run it in a fresh session after /sdd:spec.
allowed-tools: Read Grep Glob Bash(git status *) Bash(git rev-parse *) Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/spec_check.py *)
argument-hint: <change spec path>
disable-model-invocation: true
model: sonnet
effort: medium
---

Change spec to build: $ARGUMENTS

**Asking the user.** Stop and ask only for the cases listed in step 2 and for `not-in-spec` findings. Ask with
`AskUserQuestion`: two to four concrete options, your recommendation first and marked, related questions in one call.
Use plain text only when the options cannot be listed, or when `AskUserQuestion` is unavailable; then end the turn and
wait. A question that closes without an answer is not an answer: never treat it as approval or as a decision.

## 1. Start

1. Resolve the change spec: the path above, or else the only change spec under `spec/` with `Status: approved`. If
   there is none, or several, ask which one; if there is no spec at all, tell the user to run `/sdd:spec` and stop.
2. A change spec still at `Status: proposed` has not been approved: show its summary and ask for approval first.
3. Read the change spec, the area's `SPEC.md` and the spec format at
   `${CLAUDE_PLUGIN_ROOT}/skills/spec/reference/format.md`. `CLAUDE.md` is already in context; do not read it again.
4. Use `tasks/plan.md` and `tasks/todo.md` (or `tasks/<area>/…`) only when the plan's `Source spec:` line names this
   change spec. If the plan is missing, write it as `/sdd:spec` describes and ask for approval once; on a mismatch, ask.
5. Run `git status --porcelain`. Changes outside the spec and `tasks/` files: ask how to handle them before starting.
6. Note the base for the review: `git rev-parse HEAD`.

## 2. Build each task

In dependency order, for each unchecked task in the task list:

1. Write a failing test for each requirement the task covers, then the code that makes it pass
   (`agent-skills:incremental-implementation` and `agent-skills:test-driven-development` when available). Requirements
   proven by `Verify:` get that check instead. When the project has no test runner, ask once whether to add one or to
   prove the requirements with `Verify:` checks, and propose the matching spec edit.
2. Run the project's checks (tests, type-check, lint, build as the project defines them) and fix failures.
3. Record which tests prove which requirement IDs, for the fold-back.
4. Check the task off in the task list. Commit per task only when the project's instructions or the user ask for
   commits; otherwise leave the changes uncommitted.

Build only what the change spec says. A new idea goes under the change spec's Deferred section, not into the code.
Stop and ask the user when:

- the change spec is ambiguous, wrong, or needs a decision it does not cover (propose the edit to the spec; build
  resumes after the user agrees);
- a step is irreversible or outward-facing (data migrations, deletions, deploys, anything touching secrets or
  production);
- a test or check still fails after a real debugging attempt (`agent-skills:debugging-and-error-recovery` when
  available) and a second opinion: the advisor when the session has one, otherwise a subagent on `model: opus` asked
  for the root cause without editing files.

## 3. Independent review

Invoke the `sdd:verify` skill with the base from step 1 and the change spec path, and wait for its table and verdict.
Then act on the findings:

- `missing`, `partial` or `broken`: fix the code or tests.
- `not-in-spec`: ask the user whether to remove the behavior or add a requirement for it.

Re-run the review after the fixes. After two re-reviews that still fail, stop and report the open findings instead of
looping.

## 4. Fold back and check

1. Fold the change into `SPEC.md` as "Fold-back" in the format reference describes, using the tests recorded in step 2.
2. Run the spec check and fix every error:

   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_check.py" --strict
   ```

   Errors in other areas that this change did not touch are reported, not fixed. With `--spec-dir <dir>` the check
   follows a project that keeps specs elsewhere; it does not apply to other spec systems (OpenSpec, Spec Kit, Kiro).
3. Run the project's checks one last time.

## 5. Report

Reply with: tasks done, requirement IDs and the tests that prove them, the review verdict, the spec check result,
commits made (or that changes are uncommitted), and anything skipped or still open. List the Deferred ideas and ask
which, if any, to spec next. Mention that a pull request should carry the change spec and the updated `SPEC.md`
together.
