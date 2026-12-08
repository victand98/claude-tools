# sdd

Spec-driven development for any task: living specs, delta specs, lanes sized by scope and an independent spec review.

Each area of a project keeps one living `SPEC.md` that says what it does today, in requirements with stable IDs that
name the tests proving them. A change to those requirements is written as a small change spec (ADDED, MODIFIED,
REMOVED, unchanged behavior), approved once, built in a fresh session, checked by a read-only reviewer and folded back
into `SPEC.md`. Work that changes no requirement gets no spec file.

It works in any project and for any kind of task (code, docs, infrastructure, data). Specs are written in the
project's or user's language; the markers the check script reads stay in English. When a project already uses
OpenSpec, Spec Kit or Kiro, their files and format are kept.

It needs `git` and, for the spec check, `python3` (standard library only). It uses no external services or
credentials and stores nothing outside the project: specs go in `spec/`, working plans and the review diff in
`tasks/`. Skills from the `agent-skills` plugin are used for planning, TDD and interviews when installed; without it,
short built-in instructions apply.

## Install

```
/plugin marketplace add victand98/claude-tools
/plugin install sdd@victor-tools
```

## Quick start

1. Ask for the work: `/sdd:spec add partial refunds to invoices`, or ask in chat to spec it. The agent reads the
   project, picks a lane and says why. A quick change or a bug is done right there; a change or an initiative goes on.
2. Answer the questions it asks with options, only for what the code cannot tell it.
3. Review the files it writes (`spec/<area>/SPEC.md`, the change spec, `tasks/plan.md`, `tasks/todo.md`) and pick
   `Approve` or `Request changes`.
4. Paste the line it gives into a terminal to build in a new session:

   ```
   claude --model sonnet --advisor opus --effort medium "/sdd:build spec/billing/changes/142-refunds.md"
   ```

   It builds task by task with tests first, runs the reviewer, fixes what it finds, folds the change into `SPEC.md`,
   runs the spec check and reports. It stops only for an ambiguous spec, an irreversible step or a failure it cannot
   fix.
5. Open a pull request with the code, the change spec and the updated `SPEC.md`.

Run `/sdd:verify [base] [spec]` at any time to check a diff against its spec without changing files.

## Usage

| Command | What it does |
|---|---|
| `/sdd:spec <task or issue>` | Picks the lane, writes the spec that lane needs and asks for one approval |
| `/sdd:build <change spec>` | In a fresh session: builds task by task with tests first, reviews with `verify`, folds back, checks |
| `/sdd:verify [base] [spec]` | Runs the read-only `spec-reviewer` on the diff and returns a verdict per requirement |

`spec` and `verify` also load when you ask in chat to spec a change or to check work against its spec.

### Lanes

| Lane | When | Spec | Gates |
|---|---|---|---|
| quick | No requirement changes | Acceptance criteria in the reply | None |
| bug | Contradicts a requirement or an obvious expectation | Failing test first; `SPEC.md` edited only if a requirement was missing | None |
| change | Requirements in one existing area | Change spec + plan | One approval |
| initiative | New area or several areas | Interview, change spec per area + plans | One approval |

The agent picks the lane and says why; correct it if it is wrong.

When the agent needs a decision (an ambiguity, the approval, a blocker during the build) it asks with multiple-choice
questions; a question that times out never counts as approval.

### Models and effort

| Step | Model | Effort |
|---|---|---|
| `spec` | the session's model | `high` for the turn it runs in |
| `build` | `sonnet`, with `opus` as advisor when started from the approval line | `medium` |
| `spec-reviewer` | `sonnet` | `high` |

After approval, `spec` gives a line that starts the build in a new session:
`claude --model sonnet --advisor opus --effort medium "/sdd:build <change spec>"`. The flags apply to that session only.
A skill's `model` and `effort` apply only to the turn it runs in, so `/sdd:build` typed in an existing session runs its
first turn on Sonnet and later turns on the session's model. When a build is stuck after debugging, it asks the advisor
or an Opus subagent for the root cause before asking you.

### Files

```
spec/README.md                  index of areas
spec/<area>/SPEC.md             living spec
spec/<area>/changes/<slug>.md   change spec, Status: proposed → approved → implemented
tasks/plan.md, tasks/todo.md    working plan for the change being built
```

Format and writing rules: [skills/spec/reference/format.md](skills/spec/reference/format.md).

### Spec check

`scripts/spec_check.py` checks the spec files without a model: unique IDs never reused, a `Tests:` or `Verify:` line
on every requirement, test paths that exist, valid `Status:` values, and implemented changes folded back into
`SPEC.md`. `--strict` also fails on changes not yet implemented, which suits a pull request check. Copy it into a
project to run it in CI:

```
python3 spec_check.py [--root <repo>] [--spec-dir spec] [--strict]
```
