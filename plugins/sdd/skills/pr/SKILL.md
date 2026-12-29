---
name: pr
description: Opens the pull request (GitHub) or merge request (GitLab) for spec-driven work, watches CI and fixes failures caused by the change, up to three times; never merges. Pushes the branch only, with a command to finish by hand, on other hosts or without their CLI. Use after /sdd:build or a quick or bug lane of /sdd:spec, or when the user asks to open a pull or merge request for a change spec.
allowed-tools: Read Grep Glob Bash(git status *) Bash(git log *) Bash(git diff *) Bash(git rev-parse *) Bash(git symbolic-ref *) Bash(git remote get-url *) Bash(git worktree list *) Bash(git add *) Bash(git commit *) Bash(gh auth status *) Bash(gh pr view *) Bash(gh pr checks *) Bash(gh run view *) Bash(glab auth status *) Bash(glab mr view *) Bash(glab ci status *) Bash(glab ci trace *) Bash(gh issue view *) Bash(glab issue view *) Bash(python3 ${CLAUDE_PLUGIN_ROOT}/scripts/spec_check.py *)
argument-hint: [change spec path]
---

Arguments: $ARGUMENTS

Base branch, branch names, commit messages, how to run checks and cleanup follow
`${CLAUDE_PLUGIN_ROOT}/skills/spec/reference/workspace.md`. Tickets follow
`${CLAUDE_PLUGIN_ROOT}/skills/spec/reference/board.md`: read it only when the work has a ticket or the project's docs
name a board or require tickets.

**Never** force-push, push to the base branch, merge, approve or turn on auto-merge: the merge is the user's.

## 1. Authorization

Go on without asking when any of these holds: the change spec says `Delivery: pr`; this follows a quick or bug lane
of `/sdd:spec`; or the user asked in this conversation to open the pull or merge request. A change spec with
`Delivery: local`, or none of the above: ask once with `AskUserQuestion` (options `Open it`, `Not now`). The same
authorization covers moving the ticket and commenting on it.

## 2. Prepare

1. Resolve the inputs: the change spec (the path given, else the change spec this branch adds or modifies under
   `spec/`, else none for quick and bug work); the ticket (the change spec's `Issue:` line, else the one the quick or
   bug work started from, else none); the base branch; the current branch. On the base branch, stop: the work
   belongs on its own branch (`/sdd:spec` or `/sdd:build` creates it). An initiative or a split change has several
   change specs on its branch: the request covers all of them, in its body, its `PR:` lines and their tickets. If one
   of them is not at `Status: implemented`, say so and ask before going on.
2. `git status --porcelain` must show nothing outside `tasks/`. Uncommitted changes that belong to this work: commit
   them in the project's convention. Anything else: ask.
3. When this skill runs on its own rather than right after `/sdd:build` or a lane, run the project's checks and, if
   `spec/` exists, `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/spec_check.py" --strict`. A failure: report it and stop.
4. When this branch changes `spec/`, check whether the base branch changed the same areas meanwhile, and bring it in if
   it did, as "When the base branch changed the spec" in
   `${CLAUDE_PLUGIN_ROOT}/skills/spec/reference/several-changes.md` describes.

## 3. Find the host

From `git remote get-url origin`:

- GitHub: the host is `github.com`, or `gh auth status` lists it. Use `gh`.
- GitLab: the host is `gitlab.com`, or `glab auth status` lists it. Use `glab`.
- No remote: stop and say the work is committed locally on its branch.
- Any other host, or the matching CLI missing or not signed in: push the branch (section 4) and give the user the
  link the push prints, or the command to install and sign in to the CLI. Stop there.

## 4. Open the pull or merge request

1. If one is already open for this branch (`gh pr view --json url,number` or `glab mr view`), reuse it and go to
   section 5 after pushing.
2. Title: the project's convention for pull request titles (some projects lint them), else the convention for commit
   messages, summarizing the whole change. With a ticket, include its key where the convention allows, so the
   board's git integration links it.
3. Body, written to `tasks/pr-body.md`: the project's template when there is one (`.github/pull_request_template.md`,
   `.github/PULL_REQUEST_TEMPLATE.md`, `.github/PULL_REQUEST_TEMPLATE/`, `.gitlab/merge_request_templates/`), filled
   in. With a ticket, its key or URL as the board reference's "Linking" describes. Otherwise: the objective; the lane;
   the change spec path; ADDED, MODIFIED and REMOVED requirement IDs; the review verdict; the checks run and their
   results; the Deferred ideas. With several change specs, one section for each in build order,
   so it can be reviewed part by part: its path, its requirement IDs, its verdict (the `Review:` line of its plan) and
   its commits (from the `Review base:` of its plan to that of the next). For quick and bug work: what changed, why, and
   the checks run.
4. Push the branch: `git push -u origin <branch>`.
5. Create it:
   - GitHub: `gh pr create --base <base> --head <branch> --title "<title>" --body-file tasks/pr-body.md`
   - GitLab: `glab mr create --source-branch <branch> --target-branch <base> --title "<title>" --description-file tasks/pr-body.md --yes`
6. Delete `tasks/pr-body.md`.
7. With a change spec, add `PR: <url>` under its `Status:` line, commit it and push.
8. With a ticket, comment the pull or merge request URL on it and move it to `in review`, as the board reference
   describes. A failure there is reported and does not stop this skill.

## 5. Watch CI

Run the watch with Bash `run_in_background` and wait for it to end; do not poll.

- GitHub: `sleep 20 && gh pr checks <number> --watch --fail-fast --interval 30 > /dev/null; gh pr checks <number>`.
  The pause lets the checks register. The watch prints the whole table on every refresh, so its output is discarded
  and the second command prints the final table once; its exit code is 0 only when every check passed.
- GitLab: `sleep 20 && glab ci status --branch <branch> --wait`.

No checks or pipeline reported: say the project has no CI for this change and go to section 7. When the session
cannot wait for a background command (for example under `-p`), give the user the watch command and stop.

## 6. When CI fails

Read the end of each failed job's log first: on GitHub `gh run view --job <job id> --log-failed | tail -n 100`, with
the job ID from the failing check's link (`gh pr checks <number> --json name,state,link`); on GitLab
`glab ci trace <job> | tail -n 100`. Read more of the log only when the cause is not there. A check that is not a CI
job (an external service): report its link. Then:

- **Caused by the change** (a test, lint, type, build or spec check failure in code this branch touches): reproduce it
  locally with the same command, fix the root cause as `${CLAUDE_PLUGIN_ROOT}/skills/spec/reference/code.md`
  describes (`agent-skills:debugging-and-error-recovery` when available) and run the project's checks. If the
  fix changes behavior a requirement covers, invoke `sdd:verify` before committing it, as a re-review with `HEAD` as
  the base, the spec path and no open rows, and settle any finding first. Commit, push and watch again.
- **Not caused by the change** (it also fails on the base branch, or it is infrastructure, a timeout, a flaky test, a
  missing secret or permission): change no code. Report the evidence and ask whether to re-run the failed jobs.
- **Fixing it would mean** changing a requirement, weakening, skipping or deleting a test or check, or editing the CI
  configuration: stop and ask.

After three pushed fixes that still fail, stop and report the failing checks with the relevant log lines.

## 7. Report

Reply with: the pull or merge request URL, the CI result per check, the fixes pushed, the ticket and its status (or
the comment and status to set by hand when the board could not be written; for quick and bug work with no ticket on a
board, that one can be created), and anything still open. Say that changes to the request are asked for in this
session. When the work is in a linked worktree, give the cleanup line from the workspace reference, to run after the
merge. On GitHub, mention that typing `/steward` keeps watching review comments and CI for up to seven days, and that
its watch can merge in the cases its documentation lists.
