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
