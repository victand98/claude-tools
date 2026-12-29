# Several changes

| Case | Worktree and branch | Approval | Builds | Pull request |
|---|---|---|---|---|
| Unrelated works in one request | one per work | one per work | at the same time, if wanted | one per work |
| Initiative: several areas | shared | one for all | one session per change spec, in a chain | one for all |
| Split change: one area, several parts | shared | one for all | one session per part, in a chain | one for all |

## Unrelated works

Two works are unrelated when either could ship without the other. Go on with the first in this session, and give one
line per remaining work, ready to paste in another session: `/sdd:spec <that work, with what the request said about
it>`. They can run at the same time, because each opens its own worktree. Open none of them yourself.

## Split change

Split a change that is too large to review in one sitting into parts that each leave the system working. Write and plan
all of them before the approval: `spec/<area>/changes/<slug>-<part>.md`, with a name for the part, not a number.

Each requirement appears in one part only, in its final form. A part cannot modify what another part adds:
`spec_check.py` rejects an ID that is in two open changes.

## Plans and build order

- One change spec: `tasks/plan.md` and `tasks/todo.md`. More than one: `tasks/<area>/<slug>/plan.md` and `todo.md` for
  each. A plan belongs to the change spec its `Source spec:` line names, wherever the file is.
- With more than one, every plan has the line `Build order: <n> of <total>` under `Source spec:`, in dependency order
  and without repeated numbers. The approval message shows that order.
- The next build is the change spec at `Status: approved` with the lowest number. A build that stops with open findings
  or a question without an answer stops the chain: nothing after it starts.
- Each build notes its result in its plan as `Review: <verdict> at <sha>`, because the last one writes the pull request
  for all of them and did not see the others.

## Changes open in other worktrees

`spec_check.py` compares the open change specs of this checkout with those of the other local worktrees, and warns:

- **`is also added by`**: the number is taken. Use the next one that is free in both.
- **`is also changed by`**: two changes to one requirement; the last one merged would undo the other. Ask the user,
  naming the other change and its worktree: `Wait for the other` (recommended) or `Go on`. To wait, leave this change
  at `Status: proposed` and stop; once the other is merged, bring the base branch in as below and write the change
  again from the new text. To go on, note it under `## Decisions` in the plan.
- **`also changes this area, in other requirements`**: say so in one line and go on.

It does not see the work of other people or machines until it reaches the base branch; the next section covers that.

## When the base branch changed the spec

Before the pull request, with a remote, run `git fetch origin <base>`; the base is then `origin/<base>`, or the local
`<base>` without a remote. For each area of the change specs:

```
git diff --name-only HEAD...<base> -- spec/<area>
```

No output for any area: change nothing. Otherwise:

1. Read what changed there: `git diff HEAD...<base> -- spec/<area>`. If the base branch changed or removed a
   requirement that this work also modifies or removes, ask the user which text stays, before merging.
2. Bring the base branch in with `git merge <base>`: no rebase and no force-push, because the branch may be pushed.
   Resolve the conflicts keeping both sides' requirements. A code conflict whose right answer the specs do not decide
   is a question for the user.
3. An ID that both added: the base branch keeps it, and this work takes the next free number. Change it in the change
   spec, `SPEC.md`, the tests and the plans; leave the commits already made as they are.
4. Run the project's checks and `spec_check.py --strict`, fix what fails and commit. If the merge changed code that a
   requirement of this work covers, invoke `sdd:verify` with the merged base branch as the base and settle its findings
   before the pull request.
