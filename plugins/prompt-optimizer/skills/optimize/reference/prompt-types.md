# Prompt types

## task

A one-off request to an agent. Order: context and why → task → constraints → done criteria and verification →
expected output. Drop any section the raw text gives nothing for.

```
<context>
What exists, what is wrong or wanted, and why it matters.
</context>

<task>
The change or deliverable, stated as an instruction.
</task>

<constraints>
Each limit with its reason.
</constraints>

<done_criteria>
Observable conditions, and the command or check that verifies them.
</done_criteria>

<output_format>
What to report back: the result of the check, and anything that failed, was assumed or was not tested. For a written
deliverable, its format, length and audience when the raw text gives them.
</output_format>
```

## system-prompt

Standing instructions for an assistant that serves many conversations, so write behavior that holds for any of them.
Order: role (one sentence) → background → behavior rules with reasons, including when to hand off or decline → tool and
format guidance → examples, only if the raw text gives them.

- When the raw text fixes a format or persona, add one line saying those rules hold for the whole conversation; they
  tend to fade in long ones.
- When breaking a rule would cause real harm, note in the list after the code block that a prompt does not enforce it,
  so it also needs a control in code or permissions.

```
You are <role> for <product or organization>.

<background>
Who the users are and what the assistant is for.
</background>

<behavior>
Rules, each with its reason, and what to do in the cases the assistant cannot resolve.
</behavior>

<output_format>
Language, tone and format of replies, such as "Respond in Spanish."
</output_format>
```

## subagent

A complete subagent file. The subagent starts without the conversation, so the body restates every fact and rule it
needs.

- `name`: lowercase letters and hyphens.
- `description`: one or two sentences saying when to delegate to it; detail belongs in the body.
- `tools`: only when the raw text names them or limits behavior ("read only", "do not fix anything"); for a behavior
  limit, pick the fewest tools the work needs and list that choice as an assumption, noting that `Bash` can still modify
  files. Omitted, the subagent inherits all tools.
- `disallowedTools`: instead of `tools`, when the raw text allows everything except certain tools.
- Quote a frontmatter value that contains `: `.
- Body: role (one sentence) → context → what to do → constraints with reasons → what to return. Name the job in the
  role rather than ownership ("You are the owner of…"), which invites unrequested refactors.

```
---
name: <kebab-case-name>
description: <What it does. Use when …>
tools: Read, Grep, Glob
---

You are <role>.

<context>, <task>, <constraints> and <output_format> as needed.
```

## skill

A complete `SKILL.md`.

- `name`: lowercase letters, numbers and hyphens, at most 64 characters, without the words "claude" or "anthropic". Say
  what the skill does; avoid vague names such as `helper` or `utils`.
- `description`: third person ("Writes…"), what it does and when to use it, main use case first, with the words a user
  would say, at most 1024 characters and without XML tags.
- `disable-model-invocation: true`: when running the skill has side effects the user should trigger, such as deploying or
  sending messages; list it as an assumption.
- Quote a frontmatter value that contains `: `.
- Body: concise instructions for what Claude cannot infer: the workflow, rules with reasons and the output format.
  No role. Give exact commands and order for fragile operations, and goals for the rest. Stay under 500 lines.

```
---
name: <kebab-case-name>
description: <Does what. Use when …>
---

Steps or goals, rules with reasons, and the expected output.
```
