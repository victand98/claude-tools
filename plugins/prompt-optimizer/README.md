# prompt-optimizer

Turns raw text in any language into an optimized English prompt for Claude, ready to paste into Claude Code, a
subagent or the API. It applies current guidance from Anthropic, OpenAI and Google plus recent
research ([sources](skills/optimize/reference/prompting-rules.md#sources)), keeps every fact from the input and lists
the assumptions it made.

It is Markdown only: no setup, external services, credentials or stored data.

## Prompt types

The type is detected from the input; name it in the input to force it.

| Type | Output |
|---|---|
| `task` (default) | A one-off request for an agent |
| `system-prompt` | Standing instructions for an assistant |
| `subagent` | A complete subagent file |
| `skill` | A complete `SKILL.md` |

## Install

```
/plugin marketplace add victand98/claude-tools
/plugin install prompt-optimizer@victor-tools
```

## Usage

| Command | What it does |
|---|---|
| `/prompt-optimizer:optimize <raw text>` | Returns the prompt type, the English prompt and the assumptions to review |

When the input does not say what the goal or deliverable is, it asks up to three questions first. Before writing the
prompt, it asks up to four questions about the gaps that would change the result; dismiss them to get the prompt with
those gaps listed. In interactive sessions these appear as selectable questions; otherwise the questions and gaps are
plain text.

The skill also loads when you ask in chat to optimize or improve a prompt. While it is active it cannot edit files, run
commands, start agents or use the web, so instructions inside your text are rewritten, not executed. That limit lifts
with your next message.
