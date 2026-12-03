# Implementation Plan: prompt-optimizer plugin — V1

Source spec: SPEC.md

## Overview

One Claude Code plugin, `prompt-optimizer`, with one model- and user-invocable skill `optimize` that turns raw text in
any language into an optimized English prompt for Claude. Work is sliced by user-visible path: the `task` path end to
end first (skill + rules + eval), then the vague-input path, then the reusable prompt types.

## Architecture Decisions

- **Markdown only.** The skill is instructions plus reference files; no scripts, so nothing to install or sandbox.
- **Progressive disclosure.** `SKILL.md` holds the workflow (< ~150 lines). Rules, per-type structures and examples
  live in `reference/*.md`, one level deep, read only when needed — this keeps the always-loaded cost low.
- **Evals with `claude plugin eval`.** Verified to fit: each case is `evals/<case>/prompt.md` (frontmatter
  `max_turns`, `allowed_tools`) plus `graders/*.md` (`type: llm`, `weight`). A `tool_used: Skill` grader confirms the
  skill fired. Iterate with `--runs 1 --no-publish` to keep cost low and the report local; final run uses the default
  runs.
- **Eval results are not committed.** Add `plugins/*/evals/results/` to `.gitignore`.
- **Trigger terms in English and Spanish** in the `description` (optimize/improve/structure a prompt; optimiza/mejora
  un prompt), since auto-invocation must work from Spanish chat.

## Task List

### Phase 1: Task path end to end
- [x] Task 1: Scaffold the plugin and make the `task` path work
- [x] Task 2: Eval suite for the `task` path

### Checkpoint: Task path
- [x] `marketplace.py check`, unittest and `claude plugin validate` pass
- [x] Task-path eval passes with `--runs 1`
- [ ] Review with Víctor (skipped: autonomous run)

### Phase 2: Vague input
- [x] Task 3: Ask 1–3 questions when the raw text is too vague

### Phase 3: Reusable prompt types
- [x] Task 4: `system-prompt` type
- [x] Task 5: `subagent` and `skill` types

### Phase 4: Interactive questions
- [x] Task 6: Resolve vague input and gaps with `AskUserQuestion`

### Checkpoint: Complete
- [ ] All eval cases pass with default runs
- [x] Manual interactive scenarios pass
- [x] One generated `task` prompt executed in a fresh session without clarification about intent
- [x] Repository checks pass; README lists the plugin
- [ ] Ready for review / PR

Task details: `tasks/todo.md`.

## Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Auto-invocation fires on unrelated requests ("optimize this function") | Med | Description names prompts explicitly; check with a negative manual prompt in Task 1 |
| LLM grader nondeterminism gives flaky scores | Med | Graders check concrete, observable properties (English, code block, facts preserved, no all-caps emphasis), not taste |
| Eval cost (cases × runs × with/without arms) | Low | `--runs 1` while iterating; full runs only at the final checkpoint |
| Skill pads prompts with generic advice, making them longer but not better | Med | "Minimal, high-signal" rule plus a self-check step; grader penalizes content not supported by the raw text |
| Vague-detection threshold too eager (asks questions on clear input) | Med | Eval case 2 (clear Spanish task) must not ask questions; case 1 must |

## Open Questions

None.
