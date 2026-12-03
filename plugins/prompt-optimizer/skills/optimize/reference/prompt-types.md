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
Observable conditions and the command or check that verifies them.
</done_criteria>

<output_format>
What to report back.
</output_format>
```

## system-prompt

Standing instructions for an assistant that serves many conversations, so write behavior that holds for any of them.
Order: role (one sentence) → background → behavior rules with reasons, including when to hand off or decline → tool and
format guidance → examples, only if the raw text gives them.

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
- `description`: one or two sentences saying when to delegate to it.
- `tools`: only when the raw text names them or limits behavior ("read only", "do not fix anything"); for a behavior
  limit, pick the fewest tools the work needs and list that choice as an assumption, noting that `Bash` can still modify
  files. Omitted, the subagent inherits all tools.
- Quote a frontmatter value that contains `: `.
- Body: role (one sentence) → context → what to do → constraints with reasons → what to return.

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

- `name`: lowercase letters, numbers and hyphens, at most 64 characters, without the words "claude" or "anthropic".
- `description`: third person ("Writes…"), what it does and when to use it, with the words a user would say, at most
  1024 characters.
- Quote a frontmatter value that contains `: `.
- Body: concise instructions for what Claude cannot infer: the workflow, rules with reasons and the output format.
  No role.

```
---
name: <kebab-case-name>
description: <Does what. Use when …>
---

Steps or goals, rules with reasons, and the expected output.
```
