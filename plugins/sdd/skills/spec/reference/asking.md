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

## Open points

An open point is something the user may want to decide although the work can go on without it. A different answer must
change the spec, the plan or the code; never invent one to have something to ask. Label each as:

- **question**: only the user knows the answer;
- **doubt**: something the code or the docs left unclear;
- **suggestion**: something worth doing that the request did not ask for;
- **assumption**: something taken as true without proof.

A question whose answer would change a requirement does not wait for this list: ask it before writing the spec.

**List them** as one numbered list, most consequential first: the label, the point, what it affects, and what happens
if the user leaves it as it is.

**Go through them** with `AskUserQuestion`, up to four points per call:

1. One question per point. Say why it matters in one sentence, in the question itself: the user may see only the
   dialog. The options are the real alternatives, your recommendation first and marked.
2. Ask first the points whose answer decides another one. Drop a point that an earlier answer settled.
3. Record each answer where the calling skill says before the next call, so nothing is lost if the session ends.
4. Go on until no point is left or the user asks to stop. What is left stays as the list says.

A note or a question the user writes with an answer is answered or applied before going on.

## Scan before the approval

Read the draft of the change spec once against this list, and keep only the gaps that would change the build or its
tests. A gap that changes a requirement is asked at once; any other becomes an open point. With no gap, say nothing.

- Scope: what is left out, and who uses it.
- Data: new fields, limits, existing records, retention.
- Errors and edge cases: empty, repeated, concurrent or invalid input.
- Non-functional needs: speed, security, privacy, accessibility, when the area has them.
- Integrations: what other systems or areas send, receive or expect.
- Conflicts: two requirements, or a requirement and `SPEC.md`, that cannot both hold.
- Success: every requirement can be proven by a test or a check.
