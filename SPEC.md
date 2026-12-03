# Spec: prompt-optimizer plugin — V1

## Objective

A Claude Code plugin with one skill that turns raw text, written in any language, into an optimized English prompt for
Claude, ready to paste into Claude Code, a subagent, or the API.

- **User:** Víctor, when delegating work to Claude Code or subagents. Most inputs are one-off task requests; some are
  reusable prompts (system prompt, subagent definition, skill body).
- **Why:** raw thoughts produce prompts that miss context, success criteria and constraints, so the agent needs
  follow-up corrections. The skill applies Anthropic's official prompting guidance every time instead of from memory.
- **Success:** the generated prompt is understood by the receiving agent on the first try, without rewriting or
  follow-up clarification.

### User stories and acceptance criteria

1. **One-shot task prompt.** Given `/prompt-optimizer:optimize <raw text>` with a clear intent, the skill returns, after
   any questions from story 6:
   - one fenced code block containing the English prompt, and nothing else inside it;
   - after it, a short list of the assumptions made and gaps worth reviewing, written in the language of the raw text
     (omitted when there are none).
2. **Vague input.** When the raw text does not let the skill infer the goal or the deliverable, it asks 1–3 focused
   questions (in the raw text's language, with `AskUserQuestion` when available) before producing anything, then produces the prompt after the answers.
   Missing details become listed gaps, never invented facts. If the user dismisses these questions, it says what is
   missing and stops.
3. **Prompt type detection.** The skill classifies the input as one of `task` (default), `system-prompt`, `subagent`
   or `skill`, and uses that type's structure. The detected type is stated in one line above the code block. The user
   can force a type by saying so in the raw text.
4. **Output language.** The prompt is always English. When the receiving agent must answer the end user in another
   language, the prompt states it explicitly (e.g. "Respond in Spanish.").
5. **Faithfulness.** Every requirement, constraint, name, path and value in the raw text appears in the prompt;
   nothing is added that the raw text does not support, except standard structure and the most likely reading of
   ambiguous wording, listed as an assumption. No new values, defaults, requirements or deliverables.

6. **Gap resolution.** Before replying, the gaps that would change what the receiving agent does are asked in a single
   `AskUserQuestion` round (at most 4 questions), and the answers are applied to the prompt. Without the tool, or if
   the user dismisses it, the prompt is delivered with those gaps listed. This round can follow the one in story 2.

## Grounding: rules the skill applies

Sources (fetched 2026-12-03):
[Claude prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices),
[prompt engineering overview](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview),
[Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents),
[Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices),
[Claude Code skills](https://code.claude.com/docs/en/skills),
[Claude Code subagents](https://code.claude.com/docs/en/sub-agents).

Rules for the prompts the skill generates:

- Be explicit about the desired outcome and scope; state the action ("Change X"), not a suggestion ("Can you suggest…").
- Give the reason behind each constraint so Claude can generalize from it.
- Phrase instructions positively (what to do), and say what to do when the task is infeasible or ambiguous.
- Use numbered steps only when order or completeness matters; otherwise state goals and success criteria.
- Include concrete "done" criteria and how to verify them.
- Separate kinds of content with consistent, descriptive XML tags (`<context>`, `<task>`, `<constraints>`,
  `<examples>`, `<output_format>`) when the prompt mixes them; plain prose for short, single-purpose prompts.
- Put long pasted material first and the request last.
- Use calm, normal-case language: no `CRITICAL`/`MUST`/all-caps emphasis, no anti-laziness or "be thorough"
  boilerplate, which overtrigger on current models.
- Scope against overengineering when relevant: "Only make changes that are directly requested or clearly necessary."
- Keep it minimal: the smallest set of high-signal tokens; never pad with generic advice Claude already follows.
- Role: one sentence, only for `system-prompt` and `subagent` types.
- Examples: include only when the raw text supplies them or the output format is style-dependent.

Per-type structure:

| Type | Structure |
|---|---|
| `task` | context and why → task → constraints → done criteria / verification → output expected |
| `system-prompt` | role → background → behavior rules with reasons → tool/format guidance → examples if given |
| `subagent` | full file: YAML frontmatter (`name`, short `description` saying when to delegate, `tools` only if the raw text names them or limits behavior) + body as a focused system prompt that restates every needed rule, since subagents do not see the conversation |
| `skill` | full `SKILL.md`: frontmatter (`name` kebab-case, third-person `description` with what + when) + concise body |

## Tech Stack

Markdown only: a Claude Code plugin with one skill. No scripts, no dependencies.

## Commands

```
python3 scripts/marketplace.py new prompt-optimizer "Turns raw text in any language into an optimized English prompt for Claude"
claude --plugin-dir ./plugins/prompt-optimizer
python3 scripts/marketplace.py check
python3 -m unittest discover --start-directory tests
claude plugin validate ./plugins/prompt-optimizer
claude plugin eval ./plugins/prompt-optimizer --ablation none --no-publish --allow-tools Bash Write
```

## Project Structure

```
plugins/prompt-optimizer/
  .claude-plugin/plugin.json        manifest (generated by marketplace.py)
  README.md                          what it does, install, usage
  skills/optimize/
    SKILL.md                         workflow: detect language → vague? ask : continue → detect type → build → self-check → output
    reference/prompting-rules.md     the rules above, each with its reason and source link
    reference/prompt-types.md        per-type structure and one skeleton per type
    reference/examples.md            3–4 raw → optimized input/output pairs (ES and EN, task and reusable)
  evals/                             eval scenarios (see Testing Strategy)
```

The root `README.md` lists the plugin. `SKILL.md` stays under ~150 lines; references are one level deep.

## Code Style

Skill files follow the authoring guidance: concise, third-person `description` with trigger terms, no explanations of
things Claude already knows, consistent terminology, normal-case language.

```markdown
---
name: optimize
description: Turns raw text in any language into an optimized, ready-to-use English prompt for Claude (task, system prompt, subagent or skill). Use when the user asks to optimize, structure, improve or rewrite a prompt.
argument-hint: <raw text>
---

Raw text to optimize:

<raw_text>
$ARGUMENTS
</raw_text>
```

## Testing Strategy

- **Repository checks:** `marketplace.py check`, the unittest suite and `claude plugin validate` pass.
- **Behavioral evals:** `claude plugin eval` cases under `evals/`, plus the manual interactive scenarios in
  `evals/MANUAL.md`, since evals cannot answer `AskUserQuestion`. Core scenarios:
  1. Vague Spanish request ("haz que la app sea más rápida") → asks 1–3 questions in Spanish, no prompt yet.
  2. Clear but messy Spanish task with paths and constraints → `task` prompt in English, all facts preserved,
     assumptions in Spanish.
  3. English description of a reviewer subagent → `subagent` file with valid frontmatter.
  4. Request for a reusable system prompt that must answer users in Spanish → `system-prompt` with "Respond in
     Spanish."
- Each generated prompt is checked against the rule list (no all-caps emphasis, reasons present, done criteria present,
  faithfulness) and pasted into a fresh session for at least one scenario to confirm it is understood without
  follow-up.

## Boundaries

- **Always:** keep every fact from the raw text; list assumptions; output English prompts; follow CONTRIBUTING.md and
  Conventional Commits; run the checks before committing.
- **Ask first:** adding scripts, hooks or extra skills; changing the marketplace tooling; renaming the plugin or skill
  after approval.
- **Never:** invent requirements, names or values; edit `version`, `CHANGELOG.md` or `.release-please-manifest.json`
  by hand; reference files outside the plugin directory.

## Success Criteria

- `/prompt-optimizer:optimize <raw text>` works when the plugin is loaded with `claude --plugin-dir`.
- Every eval case and manual scenario meets its expected properties.
- At least one generated `task` prompt, pasted into a fresh Claude Code session, is executed without the agent asking
  for clarification about the intent.
- Repository checks pass.

## Out of Scope (Deferred)

- Adapting prompts to other models (GPT, Gemini, Cursor) — the target is Claude only.
- Saving, versioning or cataloguing generated prompts — chat output is enough for V1.
- Running the generated prompt and scoring its results automatically.
- Translating the agent's responses.
- Model-specific tuning (Haiku vs Opus) — revisit if a model shows a gap.

## Decisions

1. **Names:** plugin `prompt-optimizer`, skill `optimize` → `/prompt-optimizer:optimize`.
2. **Invocation:** both the slash command and automatic loading when the user asks to optimize a prompt in chat
   (default `disable-model-invocation: false`); the `description` carries precise trigger terms to limit false
   triggers.
3. **Evals:** `claude plugin eval` suites, verified to fit during planning; fall back to Markdown scenarios run by hand
   if they do not.

## Open Questions

None.
