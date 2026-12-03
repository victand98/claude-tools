---
type: llm
weight: 1
---

All of the following hold for the final response:
- One line states that the detected prompt type is `skill`.
- It contains exactly one fenced code block (its fence may be longer than three backticks), which holds a complete
  `SKILL.md`: YAML frontmatter, then a concise body in English.
- The frontmatter has a kebab-case `name` of at most 64 characters and a third-person `description` of at most 1024
  characters saying what the skill does and when to use it.
- The body preserves: release notes; merged PR titles since the last git tag; grouping into Features and Fixes;
  skipping titles that start with `chore:` because customers do not care about them.
- The file adds no deliverable, source or destination the input does not support, such as publishing the notes or
  updating a changelog file.
