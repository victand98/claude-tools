# Questions and decisions

- Resolve questions about how to build something yourself, from the code, tests, the project's docs and the official
  documentation of the tools involved. Record each such decision and its reason for the final report.
- Ask the user only what those sources cannot answer, and always when the answer would change a requirement: a
  requirement is never guessed.
- Ask with `AskUserQuestion`: two to four concrete options, your recommendation first and marked, up to four
  independent questions in one call, one at a time only when an answer changes the next question. Use plain text only
  when the options cannot be listed, or when `AskUserQuestion` is unavailable; then end the turn and wait.
- A question that closes without an answer is not an answer: never treat it as approval or as a decision.
- The model and effort question of `/sdd:spec` section 2a is the one exception: it changes no requirement, so an
  unanswered one means continue as is.
