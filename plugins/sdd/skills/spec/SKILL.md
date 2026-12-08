---
name: spec
description: Starts spec-driven work on any task. Picks a lane by scope (quick, bug, change, initiative), then writes only the spec that lane needs, a change spec (delta) with requirement IDs against the area's living spec, and asks for one approval. Use when the user asks to spec, specify, plan or scope a feature, change or bug fix, to write or retrofit a SPEC.md, or to start work on an issue with a spec.
allowed-tools: Read Grep Glob Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/spec_check.py *)
argument-hint: <task, issue or idea>
effort: high
---

Request:

<request>
$ARGUMENTS
</request>

If the block above is empty, the request is the task the user's message describes.

Spec-driven work here is spec-anchored: each area of the system has one living `SPEC.md` that says what it does today,
every change to its requirements goes through a small change spec, and the change is folded back into `SPEC.md` when
it is built. Ceremony scales with scope: most work needs no spec file at all.

While this skill is active its lanes and gates replace the per-phase gates of other spec workflows (for example
`agent-skills:spec-driven-development`). Their planning, TDD and interview skills are still used where named below.

**Asking the user.** Ask only what the code, tests and docs cannot answer. Ask with `AskUserQuestion`: two to four
concrete options, your recommendation first and marked, up to four independent questions in one call, one at a time
only when an answer changes the next question. Use plain text only when the options cannot be listed, or when
`AskUserQuestion` is unavailable; then end the turn and wait. A question that closes without an answer is not an
answer: never treat it as approval or as a decision.

## 1. Read the project first

- Read `spec/README.md` if it exists, and any spec location or format named in `CLAUDE.md`. Format and location:
  [reference/format.md](reference/format.md) unless the project sets its own.
- If the project already uses another spec system (`openspec/`, `.specify/` or `specs/<feature>/spec.md`,
  `.kiro/specs/`), keep its artifacts and conventions; use only the lanes and gates from this skill.
- Find the area the request touches and its `SPEC.md`, and read the code and tests involved. Learn the project's
  check commands (tests, build, lint) from `CLAUDE.md`, the README or the build files.

## 2. Pick the lane

| Lane | When | Spec written | Human gates |
|---|---|---|---|
| quick | Adds, changes or removes no requirement: refactor, tooling, dependency update, copy edit | none | none |
| bug | Behavior contradicts a requirement or an obvious expectation | none, unless the fix reveals a missing or wrong requirement | none |
| change | Adds, changes or removes requirements in one existing area | change spec + plan | one approval |
| initiative | A new area, or requirements in several areas | interview, index rows, one change spec per area + plans | one approval |

Pick the lane yourself and state it in one line with the reason, before any other work. Size by scope, not by the
number of requirements: a redesign of one page can add many requirements and still be a change. The user only
corrects the lane. A request that bundles unrelated work becomes several pieces of work, each with its own lane.

## 3. Work the lane

**quick.** Write two to five acceptance criteria in the reply, then do the work (or stop there if the user asked only
for a spec). Mention when the area has no `SPEC.md`; do not write one.

**bug.** Write the current and expected behavior, and what must not change, in the reply. Reproduce the bug with a
failing test first (`agent-skills:test-driven-development` when available), fix it, then run the project's checks.
When the fix shows a requirement is missing or wrong, add or correct it in `SPEC.md` in the same change, with its
`Tests:` line.

**change.**

1. Before writing anything, resolve the ambiguities that would change a requirement, by asking the user. Assumptions
   that would not change one are listed at approval instead.
2. No `SPEC.md` for the area: retrofit it first from current code and tests, without asking, as described in the
   format reference. Add the area to `spec/README.md`.
3. Write the change spec in `spec/<area>/changes/<slug>.md` with `Status: proposed`.
4. Write the plan: `tasks/plan.md`, starting with the line `Source spec: <change spec path>`, and the task list in
   `tasks/todo.md`. Use `agent-skills:planning-and-task-breakdown` when available. Otherwise: tasks in dependency order,
   each a vertical slice that leaves the system working, with the requirement IDs it covers, its acceptance criteria and
   the command that verifies it. If `tasks/` already holds an unfinished plan for other work, ask before replacing it.
   `tasks/` is working state: commit it only if the project already does.
5. If the work would make a change too large to review in one sitting, split it into several change specs that each
   ship on their own, and plan the first.
6. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_check.py"` and fix every error in the files you wrote.
7. Ask for approval (section 4).

**initiative.**

1. Interview the user until the intent, users, boundaries and success criteria are clear (`agent-skills:interview-me`
   when installed), asking as described above.
2. Add one row per new area to `spec/README.md` with its prefix and dependencies; dependencies point one way.
3. Write one change spec per area (a new area gets a change spec with only ADDED; its `SPEC.md` is created at
   fold-back), and a plan per area in build order. Use `tasks/<area>/plan.md` and `tasks/<area>/todo.md` when there
   is more than one. Run the spec check as in the change lane.
4. Ask for one approval covering all of them.

Changes to how something looks or feels add to the approval a proposal that lists every visible change against the
current state, with a reference for the target (mockup, screenshot or description the user gave).

## 4. Approval

Reply with: the lane, the files written, a short summary of ADDED, MODIFIED and REMOVED requirements by ID, and the
assumptions made. Then ask with `AskUserQuestion` (header `Approval`), options `Approve` and `Request changes`, and
end the turn: no code before an approval.

An approval is the `Approve` option or an unambiguous yes. Requested edits are applied and shown again. Once approved,
set the change spec to `Status: approved` and give the user the line to start the build in a new session, so it starts
with a clean context, on Sonnet with Opus as advisor, and with the spec as its definition of done:

```
claude --model sonnet --advisor opus --effort medium "/sdd:build spec/<area>/changes/<slug>.md"
```

Add that `--model` and `--effort` apply to that session only, and that `/clear` then `/sdd:build <path>` in this
session also works, on this session's model.

## Requirements

Follow "Writing requirements" in [reference/format.md](reference/format.md). In short: one observable behavior per
ID in EARS, stable IDs never reused, each with `Tests:` or `Verify:`, nothing that `CLAUDE.md` already says, and no
guessed requirement: an unresolved ambiguity is a question for the user.
