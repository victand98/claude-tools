# Tasks: prompt-optimizer plugin — V1

Source: `SPEC.md`, `tasks/plan.md`.

## Task 1: Scaffold the plugin and make the `task` path work

**Description:** Create the plugin with `marketplace.py new`, replace the example skill with `skills/optimize/`, and
write the workflow for the default `task` type: read raw text → detect language → build the English prompt using the
rules → self-check → output (type line, one code block, assumptions in the input language). List the plugin in both
READMEs.

**Acceptance criteria:**
- [x] `/prompt-optimizer:optimize <clear Spanish task>` returns a type line, one fenced English prompt, then
      assumptions in Spanish
- [x] Every fact in the raw input (names, paths, values, constraints) appears in the prompt
- [x] A negative request ("optimize this SQL query") does not load the skill

**Verification:**
- [x] `python3 scripts/marketplace.py check` and `python3 -m unittest discover --start-directory tests` pass
- [x] `claude plugin validate ./plugins/prompt-optimizer` passes
- [x] Manual: `claude --plugin-dir ./plugins/prompt-optimizer` with one positive and one negative prompt

**Dependencies:** None

**Files likely touched:**
- `plugins/prompt-optimizer/skills/optimize/SKILL.md`
- `plugins/prompt-optimizer/skills/optimize/reference/prompting-rules.md`
- `plugins/prompt-optimizer/skills/optimize/reference/prompt-types.md` (task section)
- `plugins/prompt-optimizer/README.md`, `README.md`
- generated: `plugin.json`, `.claude-plugin/marketplace.json`, release-please files

**Estimated scope:** M

## Task 2: Eval suite for the `task` path

**Description:** Add the eval case for scenario 2 (clear, messy Spanish task with paths and constraints) with LLM
graders for format, language, faithfulness and rule compliance, plus a `tool_used: Skill` grader. Ignore eval results
in git.

**Acceptance criteria:**
- [x] `evals/clear-spanish-task/` exists with `prompt.md` and graders
- [x] The case passes with the plugin and the report shows the skill fired
- [x] `plugins/*/evals/results/` is git-ignored

**Verification:**
- [x] `claude plugin eval ./plugins/prompt-optimizer --runs 1 --no-publish` exits 0
- [x] `git status` shows no results files

**Dependencies:** Task 1

**Files likely touched:**
- `plugins/prompt-optimizer/evals/clear-spanish-task/prompt.md`
- `plugins/prompt-optimizer/evals/clear-spanish-task/graders/*.md`
- `.gitignore`

**Estimated scope:** S

## Checkpoint: Task path
- [x] All repository checks pass
- [x] Task-path eval passes
- [ ] Review with Víctor before proceeding (skipped: autonomous run)

## Task 3: Ask 1–3 questions when the raw text is too vague

**Description:** Add the vagueness gate to the workflow: if the goal or the deliverable cannot be inferred, ask 1–3
focused questions in the input's language and produce nothing else; otherwise proceed and list assumptions. Add eval
scenario 1 ("haz que la app sea más rápida").

**Acceptance criteria:**
- [x] Vague input yields 1–3 questions in Spanish and no prompt code block
- [x] The clear-task eval from Task 2 still produces a prompt without questions

**Verification:**
- [x] `claude plugin eval ./plugins/prompt-optimizer --runs 1 --no-publish` passes both cases

**Dependencies:** Task 2

**Files likely touched:**
- `plugins/prompt-optimizer/skills/optimize/SKILL.md`
- `plugins/prompt-optimizer/evals/vague-spanish-request/prompt.md` + graders

**Estimated scope:** S

## Task 4: `system-prompt` type

**Description:** Add type detection to the workflow and the `system-prompt` structure (role → background → rules with
reasons → format guidance → examples if given), with one skeleton and one raw → optimized example. Add eval scenario 4
(reusable system prompt that must answer users in Spanish).

**Acceptance criteria:**
- [x] The type line reads `system-prompt`; the prompt has a one-sentence role and "Respond in Spanish."
- [x] The user can force a type in the raw text
- [x] Earlier evals still pass

**Verification:**
- [x] `claude plugin eval ./plugins/prompt-optimizer --runs 1 --no-publish` passes all cases

**Dependencies:** Task 3

**Files likely touched:**
- `plugins/prompt-optimizer/skills/optimize/SKILL.md`
- `plugins/prompt-optimizer/skills/optimize/reference/prompt-types.md`
- `plugins/prompt-optimizer/skills/optimize/reference/examples.md`
- `plugins/prompt-optimizer/evals/spanish-system-prompt/` + graders

**Estimated scope:** M

## Task 5: `subagent` and `skill` types

**Description:** Add both file-producing types: `subagent` (frontmatter `name`, short `description`, `tools` only if
limited; body restates every rule) and `skill` (`name` kebab-case, third-person `description` with what + when, concise
body). Add eval scenario 3 (English reviewer subagent).

**Acceptance criteria:**
- [x] Subagent output is a complete Markdown file with valid YAML frontmatter
- [x] Skill output follows the authoring constraints (name ≤ 64 chars, lowercase/hyphens; description ≤ 1024 chars)
- [x] Earlier evals still pass

**Verification:**
- [x] `claude plugin eval ./plugins/prompt-optimizer --runs 1 --no-publish` passes all cases
- [x] Manual: save a generated subagent to a scratch `.claude/agents/` and confirm Claude Code lists it

**Dependencies:** Task 4

**Files likely touched:**
- `plugins/prompt-optimizer/skills/optimize/reference/prompt-types.md`
- `plugins/prompt-optimizer/skills/optimize/reference/examples.md`
- `plugins/prompt-optimizer/evals/english-reviewer-subagent/` + graders

**Estimated scope:** S

## Task 6: Resolve vague input and gaps with `AskUserQuestion`

**Description:** Use selectable questions for vague input, and after the first reply ask one round about the gaps that
matter, then regenerate (SPEC stories 2 and 6).

**Acceptance criteria:**
- [x] Interactive: a clear task with relevant gaps asks at most 4 questions, then returns one resolved prompt
- [x] Interactive: dismissing the questions still returns the prompt with the gaps listed
- [x] Interactive: vague input asks 1–3 questions through the tool
- [x] Without the tool, earlier evals still pass

**Verification:**
- [x] Headless run with a permission host that answers the questions
- [x] `claude plugin eval ./plugins/prompt-optimizer --no-publish` passes all cases

**Dependencies:** Task 5

## Checkpoint: Complete
- [ ] `claude plugin eval ./plugins/prompt-optimizer --ablation none --no-publish --allow-tools Bash Write` passes all cases
- [x] Scenarios in `plugins/prompt-optimizer/evals/MANUAL.md` pass
- [x] One generated `task` prompt executed in a fresh session without clarification about intent
- [x] Repository checks pass; README lists the plugin
- [ ] Ready for review / PR
