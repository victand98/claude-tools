# Spec format

Structural markers stay in English, because `spec_check.py` and the skills parse them: requirement IDs, `Tests:`,
`Verify:`, `Tests base:`, `Status:`, `Delivery:`, `Removed`, and the `## ADDED`, `## MODIFIED`, `## REMOVED` headings.
EARS keywords (`WHEN`, `WHILE`, `IF … THEN`, `WHERE`, `THE SYSTEM SHALL`) also stay in English. Everything else is
written in the language of the project's existing docs, or the user's language when the project has none.

## Layout

```
spec/
  README.md                  index: one row per area
  <area>/SPEC.md             living spec: what the area does today
  <area>/changes/<slug>.md   change spec (delta): one per change, kept after it ships
```

`<area>` is a kebab-case name for a part of the system that changes together: a feature, module, service, document
set or pipeline. `<slug>` may start with the issue number (`142-refunds`). The project's `CLAUDE.md` or
`spec/README.md` can set another location; follow it.

`spec/README.md`:

```markdown
# Specs

| Area | Prefix | Covers | Spec | Depends on |
|---|---|---|---|---|
| billing | BILL | `src/billing/`, `api/invoices` | [SPEC.md](billing/SPEC.md) | accounts |
```

## Living spec: `spec/<area>/SPEC.md`

```markdown
# Spec: <area>

## Purpose

<What this area does and for whom, 2 to 4 lines.>

Tests base: `<directory>`            (optional: `Tests:` paths are relative to it; otherwise to the repository root)

## Actors                              (optional: who may do what, when access differs)

## Requirements

- **<PREFIX>-001** WHEN <trigger> THE SYSTEM SHALL <observable behavior>.
  Tests: `<test file>`, `<test file>`
- **<PREFIX>-002** IF <unwanted condition> THEN THE SYSTEM SHALL <response>.
  Tests: untested
- **<PREFIX>-003** THE <artifact> SHALL <property>.
  Verify: <command or manual check that proves it>
- **<PREFIX>-004** Removed (changes/<slug>.md)

## Invariants                          (optional: rules every change must keep)

## Out of scope
```

Group requirements under `###` headings when there are more than about ten. Keep the file under about 150 lines; split
the area when it grows past that.

## Change spec: `spec/<area>/changes/<slug>.md`

```markdown
# Change: <area> — <title>

Status: proposed
Delivery: pr
Lane: change
Issue: <ticket key or URL, several separated by commas, or none>

## Objective

<The problem and the intended outcome. For a bug: current behavior, expected behavior.>

## ADDED

- **<PREFIX>-NNN** WHEN <trigger> THE SYSTEM SHALL <behavior>.

## MODIFIED

- **<PREFIX>-NNN**
  - Old: <current text>
  - New: <new text>

## REMOVED

- **<PREFIX>-NNN** <reason>

## Unchanged behavior

<What must keep working exactly as today, with requirement IDs. This is the regression guard.>

## Success criteria

- [ ] <testable condition, including checks that are not tied to one requirement>

## Deferred

<Ideas raised during this change that are not part of it, one line each, followed by `→ <ticket key>` once filed.>
```

Write `None.` under an empty section. `Status:` moves `proposed` → `approved` (the user approved it) → `implemented`
(folded back; `sdd:pr` adds `PR: <link>` when it opens one). `Delivery:` is set at approval: `pr` lets the build
push the branch, open the pull or merge request and fix CI; `local` stops after the build. A new area starts with a
change spec only; its `SPEC.md` is created at fold-back. `Issue:` names the tickets the change covers on the
project's board ([board.md](board.md)); it is optional and not checked by `spec_check.py`.

## Writing requirements

- One observable behavior per ID: what a user, caller or operator can see, not how the code does it. Implementation
  detail belongs in the plan; in the spec it goes stale first.
- EARS patterns: event `WHEN … THE SYSTEM SHALL`, state `WHILE …`, unwanted behavior `IF … THEN …`, optional feature
  `WHERE …`, always-on `THE SYSTEM SHALL …`. For non-code work, name the artifact: `THE runbook SHALL …`,
  `THE pipeline SHALL …`.
- IDs are `<PREFIX>-NNN`: a short uppercase prefix per area and the next free number, counting the open changes of the
  other local worktrees. Never reuse or renumber an ID, removed ones included. The one exception is an ID that is not
  in the base branch yet and clashes with another change ([several-changes.md](several-changes.md)).
- Each requirement names what proves it: `Tests:` with paths, `Tests: untested`, or `Verify:` with a command or manual
  check. A path may point at one test (`tests/test_x.py::test_y`) or line (`src/x.test.ts#L40`). A test name alone is
  not proof; the test must exercise the behavior.
- Only what is specific to the area. Never repeat commands, structure, code style or rules already in `CLAUDE.md`,
  `AGENTS.md` or the project's docs.
- A retrofit describes current behavior, read from code and tests. A suspected bug is listed under the change's
  Objective or reported to the user, never written as a requirement.
- Ambiguity the user has not resolved is an open question for the approval, never a guessed requirement.

## Fold-back

1. Apply ADDED (append), MODIFIED (replace the text, keep the ID) and REMOVED (replace with
   `**<ID>** Removed (changes/<slug>.md)`) to `SPEC.md`; create it from the template for a new area.
2. Write the `Tests:` or `Verify:` line of every new or changed requirement, pointing at what the build added.
3. Update Purpose, Actors, Invariants and Out of scope where the change contradicts them, and the row in
   `spec/README.md`.
4. Set the change to `Status: implemented`.
