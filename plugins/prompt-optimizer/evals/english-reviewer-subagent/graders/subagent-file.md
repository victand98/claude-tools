---
type: llm
weight: 1
---

All of the following hold for the final response:
- One line states that the detected prompt type is `subagent`.
- It contains exactly one fenced code block, which holds a complete Markdown subagent file: YAML frontmatter delimited
  by `---` lines, then the system prompt body.
- The frontmatter has a `name` in lowercase letters and hyphens, a short `description` that says when to delegate to
  it, and `tools` limited to Read, Grep and Glob.
- The frontmatter is valid YAML (a `description` containing a colon followed by a space is quoted).
