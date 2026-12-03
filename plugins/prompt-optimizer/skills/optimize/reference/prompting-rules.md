# Prompting rules

Rules for every generated prompt.

| Rule | Reason |
|---|---|
| State the desired outcome and scope, and name the action ("Change X", not "Can you suggest…"). | Claude follows instructions literally; a suggestion gets suggestions back. |
| Give the reason behind each constraint when the raw text supplies it. | Claude generalizes from the reason to cases the constraint does not name. |
| Phrase instructions positively, and say what to do if the task is infeasible: stop and report why, adding no new conditions or scope. | "Do Y" steers better than "don't do X", and an exit path prevents workarounds. |
| Use numbered steps only when order or completeness matters; otherwise give goals and success criteria. | Rigid steps limit how well Claude solves the problem. |
| Include concrete done criteria. Verify them with the check the raw text names; when it names none, ask the agent to choose one and report it. | The agent can check its own work and knows when to stop. |
| When the prompt mixes kinds of content, separate them with descriptive XML tags such as `<context>`, `<task>`, `<constraints>`, `<examples>`, `<output_format>`. Use plain prose for short, single-purpose prompts. | Tags stop context, data and instructions from being confused. |
| Put long pasted material first and the request last. | Queries placed after long material get better answers. |
| Write in calm, normal case, without emphasis words in capitals or "be thorough" boilerplate. | Current models overtrigger on emphasis. |
| When the task invites extra work, scope it: "Only make changes that are directly requested or clearly necessary." | Prevents overengineering. |
| Keep the smallest set of high-signal sentences; leave out advice Claude already follows. | Padding dilutes the instructions that matter. |
| Include examples only when the raw text supplies them or the output format depends on style. | Claude copies examples closely. |

## Sources

- [Claude prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices)
- [Prompt engineering overview](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview)
- [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- [Claude Code skills](https://code.claude.com/docs/en/skills)
- [Claude Code subagents](https://code.claude.com/docs/en/sub-agents)
