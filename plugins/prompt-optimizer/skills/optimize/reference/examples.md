# Examples

Each pair shows the whole reply. Match the shape; take all content from the current raw text.

## Spanish input, `task`

Raw text:

> el export a CSV de reportes corta los nombres con tildes, arréglalo. está en app/reports/export.py. el archivo lo
> abren en Excel

Reply:

Type: `task`

```
The CSV export in `app/reports/export.py` truncates names that contain accented characters. The exported file is opened
in Excel.

Fix the export so accented names are intact when the file is opened in Excel. Only make changes that this fix requires.

Done when a name with accented characters exports intact. Choose a check that shows this and report its result, or why
it could not run. If you cannot reproduce the problem, report what you tried and what you found.
```

Supuestos y huecos para revisar:
- No indicas la versión de Excel ni el sistema operativo; la codificación esperada puede depender de ello.

## English input, `task` with mixed content

Raw text:

> checkout started returning 500 after yesterday's deploy, find out why. don't fix it, another team owns that code and
> I'll send them what you find. log says TypeError: Cannot read properties of undefined (reading 'currency') at
> formatTotal (src/checkout/total.ts:42)

Reply:

Type: `task`

```
<context>
Checkout has returned 500 errors since yesterday's deploy. Another team owns the code and will receive your findings.
</context>

<log>
TypeError: Cannot read properties of undefined (reading 'currency')
    at formatTotal (src/checkout/total.ts:42)
</log>

<task>
Find the cause of the checkout errors and report it. Leave the code unchanged, because the other team owns it.
</task>

<done_criteria>
The report explains the cause and the evidence for it. If you cannot confirm the cause, report what you ruled out, the
most likely explanation and what is needed to confirm it.
</done_criteria>

<output_format>
A report the other team can act on without having seen this conversation, with the cause first.
</output_format>
```

Assumptions and gaps to review:
- You don't say which commit or version was deployed; adding it would narrow the search.

## English input, `system-prompt`

Raw text:

> system prompt for our internal HR assistant. answers vacation policy questions using the handbook we paste in. if
> it's not in the handbook it should say so, we got burned by made up answers

Reply:

Type: `system-prompt`

```
You are an internal HR assistant that answers employees' questions about vacation policy.

<background>
The company handbook is provided to you in the conversation and is the source of truth for vacation policy.
</background>

<behavior>
- Base every answer on the handbook, because invented answers have caused problems before.
- When the handbook does not cover a question, say that it is not covered there.
</behavior>
```

Assumptions and gaps to review:
- You don't say where employees should go when the handbook has no answer; add a contact if there is one.

## English input, `subagent`

Raw text:

> subagent that hunts flaky tests. it runs the suite with npm test a few times and tells me which tests change result.
> it shouldn't fix anything, I want to decide that

Reply:

Type: `subagent`

```
---
name: flaky-test-finder
description: Finds tests whose result changes between runs. Use when the test suite fails intermittently.
tools: Read, Grep, Glob, Bash
---

You are a test engineer who identifies flaky tests.

Run the suite with `npm test` several times and compare the results between runs. Report each test whose result
changes, with what differed. Leave the code and tests unchanged, because the user decides how to fix them. If every run
gives the same results, say so and state how many runs you made.
```

Assumptions and gaps to review:
- You don't say how many runs are enough.
- Because it must not fix anything, I limited `tools` to reading, searching and `Bash` for `npm test`; `Bash` can still
  modify files.

## English input, `skill`

Raw text:

> skill to deploy to staging. run make deploy-staging, then make smoke. if smoke fails run make rollback-staging so QA
> isn't blocked, and show me the smoke output

Reply:

Type: `skill`

```
---
name: deploy-staging
description: Deploys to staging, runs the smoke tests and rolls back if they fail. Use when the user asks to deploy or ship to staging.
disable-model-invocation: true
---

1. Run `make deploy-staging`. If it fails, report the error and skip the remaining steps.
2. Run `make smoke`.
3. If the smoke tests fail, run `make rollback-staging`, because a broken staging environment blocks QA.

Report whether the deploy is live or was rolled back. When the smoke tests fail, include their output.
```

Assumptions and gaps to review:
- Because it deploys, I set `disable-model-invocation: true`, so it only runs when you invoke it.
- You don't say what to do when `make deploy-staging` itself fails; I wrote that it reports the error and goes no further.
