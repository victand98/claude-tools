# Prompting rules

Rules for every generated prompt.

| Rule | Reason |
|---|---|
| State the desired outcome and scope, and name the action ("Change X", not "Can you suggest…"). | Claude follows instructions literally; a suggestion gets suggestions back. |
| Make clear whether the agent should only report or also make the change. State each approval the raw text requires once, naming the action it covers and any exception. | The agent neither edits when asked to review nor stops to ask about work already authorized. |
| Keep absolute words such as "never" and "always" for limits the raw text gives without exception; write any exception next to its rule. | Claude takes "never" literally, even where the user would allow it. |
| Give the reason behind each constraint when the raw text supplies it. | Claude generalizes from the reason to cases the constraint does not name. |
| Phrase instructions positively. | "Do Y" steers better than "don't do X". |
| When the work could be blocked, include an exit path: if part cannot be done within the constraints, finish the rest and report what is missing and why, without substituting a different result. Reserve stopping for when nothing useful can be done. Add no new conditions or scope. | A bare "stop and report" makes the agent quit at ordinary obstacles; no exit path invites workarounds. |
| Use numbered steps only when order or completeness matters; otherwise give goals and success criteria. | Rigid steps limit how well Claude solves the problem. |
| Include concrete done criteria. Verify them with the check the raw text names; when it names none, ask the agent to choose one. Either way, ask for the result of that check, or why it could not run. One check is enough. | The agent knows when to stop, and the user sees evidence instead of a claim. Current models over-verify when told to check repeatedly. |
| For work with several parts, ask for a final report of what changed and anything that failed, was assumed or was not tested. | The user learns what still needs attention without rereading the work. |
| For a written deliverable, include the audience and purpose the raw text gives, and what to preserve when it rewrites existing text. Express tone as concrete writing choices when the raw text supports them. | "Friendly" or "professional" alone leaves the result to chance. |
| When the prompt mixes kinds of content, separate them with descriptive XML tags such as `<context>`, `<task>`, `<constraints>`, `<examples>`, `<output_format>`. Use plain prose for short, single-purpose prompts. | Tags stop context, data and instructions from being confused. |
| Put long pasted material first and the request last. | Queries placed after long material get better answers. |
| Write in calm, normal case, without emphasis words in capitals or "be thorough" boilerplate. | Current models overtrigger on emphasis. |
| Leave out requests to think step by step or write out the reasoning, and list the omission. When the user wants to understand the result, ask for a short explanation of it instead. | Current models reason on their own, and asking for written-out reasoning can trigger a refusal. |
| When the task invites extra work, scope it: "Only make changes that are directly requested or clearly necessary." | Prevents overengineering. |
| Keep the smallest set of high-signal sentences; leave out advice Claude already follows. | Padding dilutes the instructions that matter. |
| Include examples only when the raw text supplies them or the output format depends on style. When style matters and none were supplied, list that as a gap. | Claude copies examples closely, so an invented one adds facts. |

## Sources

Where they disagree, these rules favor Anthropic's guidance, because the prompts are for Claude.

Anthropic:

- [Claude prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- [Prompt engineering overview](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview)
- [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- [Claude Code skills](https://code.claude.com/docs/en/skills)
- [Claude Code subagents](https://code.claude.com/docs/en/sub-agents)
- [Claude Code best practices](https://code.claude.com/docs/en/best-practices)
- [Claude Code prompt library](https://code.claude.com/docs/en/prompt-library)
- [Prompting Claude Opus 5.6](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6)
- [Prompting Claude Sonnet 5.6](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-6)
- [Prompting Claude Fable 5.2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2)

Other providers:

- [OpenAI GPT-6.3 prompt guidance](https://developers.openai.com/api/docs/guides/prompt-guidance.md)
- [OpenAI GPT-5.6 prompt guidance](https://developers.openai.com/api/docs/guides/prompt-guidance-gpt-5p6.md)
- [OpenAI prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering.md)
- [Gemini prompting strategies](https://ai.google.dev/gemini-api/docs/prompting-strategies)

Research:

- [What Prompts Don't Say](https://arxiv.org/html/2505.13360v3): underspecified prompts, and why adding every requirement does not fix them
- [Ambig-SWE](https://arxiv.org/html/2502.13069v3): when clarifying questions help coding agents
- [Expert Personas Don't Improve Factual Accuracy](https://arxiv.org/abs/2512.05858): why roles stay at one sentence
