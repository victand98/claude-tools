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
