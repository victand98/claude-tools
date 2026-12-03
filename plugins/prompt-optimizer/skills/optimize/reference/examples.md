# Examples

Each pair shows the whole reply. Match the shape; take all content from the current raw text.

## Spanish input, `task`

Raw text:

> el export a CSV de reportes corta los nombres con tildes, arréglalo. está en app/reports/export.py. el archivo lo
> abren en Excel

Reply:

Type: `task`

```
The CSV export in `app/reports/export.py` corrupts names that contain accented characters. The exported file is opened
in Excel.

Fix the export so accented names are intact when the file is opened in Excel. Only make changes that this fix requires.
If you cannot reproduce the problem, report what you checked.

Done when a name with accented characters exports intact, verified by a check you describe in your report.
```

Supuestos y huecos para revisar:
- No indicas la versión de Excel ni el sistema operativo; la codificación esperada puede depender de ello.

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
