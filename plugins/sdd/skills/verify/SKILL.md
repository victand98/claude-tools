---
name: verify
description: Checks a diff against its spec with an independent, read-only reviewer that did not write the code, and returns one row per requirement (met, partial, missing, broken, not-in-spec) with file:line evidence and a pass or fail verdict. Use when the user asks to verify, check or review changes against a spec, change spec or SPEC.md, or before folding a change back.
allowed-tools: Read Grep Glob Bash(git diff --output=tasks/review.diff *) Bash(git ls-files *) Bash(git merge-base *) Bash(git symbolic-ref *) Bash(mkdir -p tasks) Bash(rm tasks/review.diff)
argument-hint: [base ref] [change spec or SPEC.md path]
---

Arguments: $ARGUMENTS

1. Resolve the inputs:
   - Base ref: the argument, else `git merge-base HEAD <base branch>`, with the base branch as "Base branch" in
     `${CLAUDE_PLUGIN_ROOT}/skills/spec/reference/workspace.md` defines it (the integration branch the project names,
     else the remote's default branch from `git symbolic-ref --short refs/remotes/origin/HEAD`, else `main` or
     `master`).
   - Spec: the path given, else the change specs under `spec/` that are not `Status: implemented` and that the diff's
     files belong to, plus the `SPEC.md` of each area involved. If none can be found, ask the user for the spec or the
     acceptance criteria to check against.
   - Re-review: only when the caller asks for one, after fixing the findings of an earlier review. The base is the
     commit that review covered, and the caller also gives the open rows of its table, if any, and the evidence for
     the rows it disputes.
2. Write the diff to `tasks/review.diff`, the working-state folder. The reviewer can read only files inside the
   project, so use exactly this path:

   ```
   mkdir -p tasks
   git diff --output=tasks/review.diff <base> -- . ':(exclude)tasks'
   ```

   This covers committed and uncommitted changes to tracked files. List new files with
   `git ls-files --others --exclude-standard -- . ':(exclude)tasks'`.
3. Spawn a new `sdd:spec-reviewer` subagent, also for a re-review. Its brief states: the absolute path of the diff
   file, the list of new files, each spec path (living spec and change spec), and the expected output format. For a
   re-review it also says so, and carries the open rows and the evidence for the disputed ones. The reviewer does not
   see this conversation, so the brief carries everything it needs.
4. Wait for its report. The subagent may run in the background: then the report arrives as a notification in a later
   turn, so end the turn and wait for it. Until it arrives, do not delete the diff, edit code or give a verdict.
5. Delete the diff with `rm tasks/review.diff`, then relay the reviewer's table and verdict unchanged. Do not fix
   anything here: fixing belongs to the caller (`/sdd:build`) or the user.

Why a separate reviewer: an agent grading its own work reliably skews positive; a reviewer with a clean context and
no write access judges only what the code proves.
