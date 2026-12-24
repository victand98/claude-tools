# sdd

Spec-driven development for any task: living specs, delta specs, lanes sized by scope, an independent spec review, a
worktree per change, a pull or merge request with CI, and tickets on the board you already use.

Each area of a project keeps one living `SPEC.md` that says what it does today, in requirements with stable IDs that
name the tests proving them. A change to those requirements is written as a small change spec (ADDED, MODIFIED,
REMOVED, unchanged behavior), approved once, built in a fresh session with one commit per task, checked by a
read-only reviewer, folded back into `SPEC.md` and delivered as a pull or merge request whose CI the agent watches and
fixes. Work that changes no requirement gets no spec file. The human gates are the approval and the merge.

It works in any project and for any kind of task (code, docs, infrastructure, data). It assumes no language, package
manager, git host, branching model or CI: base branch, branch names, commit messages and setup come from the
project's `CLAUDE.md`, `AGENTS.md`, contributing guide or files, with defaults only when the project says nothing.
Specs are written in the project's or user's language; the markers the skills read stay in English. When a project
already uses OpenSpec, Spec Kit or Kiro, their files and format are kept.

It needs `git` and, for the spec check, `python3` (standard library only). Pull requests need the GitHub CLI (`gh`)
and merge requests the GitLab CLI (`glab`), signed in; on other hosts, or without them, it pushes the branch and
leaves the last step to you. It stores nothing outside the project: specs go in `spec/`, working plans in `tasks/`,
and each piece of work in its own git worktree under `.claude/worktrees/`. Skills from the `agent-skills` plugin are
used for planning, TDD, debugging and interviews when installed; without it, short built-in instructions apply.
A board (Jira, Linear, ClickUp, GitHub or GitLab issues…) is optional and works through the tools you already have
connected; see [Boards](#boards).

## Install

```
/plugin marketplace add victand98/claude-tools
/plugin install sdd@victor-tools
```

## Quick start

1. Ask for the work: `/sdd:spec add partial refunds to invoices`, or start from a ticket
   (`/sdd:spec ENG-142`, `/sdd:spec https://…/browse/BILL-7`, `/sdd:spec #42`), or ask in chat to spec it. The agent reads the
   project, picks a lane and says why, and opens a worktree with its own branch from the base branch. A quick change
   or a bug is done right there and ends in a pull request; a change or an initiative goes on.
2. Answer the questions it asks with options, only for what the code cannot tell it.
3. Review the files it writes (`spec/<area>/SPEC.md`, the change spec, `tasks/plan.md`, `tasks/todo.md`) and pick
   `Approve`, `Approve, no PR` or `Request changes`. Approving also authorizes the commits, the push, the pull or merge
   request and up to three CI fixes.
4. Paste the line it gives into a terminal to build in a new session inside the worktree:

   ```
   cd .claude/worktrees/142-refunds && claude --model opus --effort medium "/sdd:build spec/billing/changes/142-refunds.md"
   ```

   It builds task by task with tests first and a commit per task, runs the reviewer, fixes what it finds, folds the
   change into `SPEC.md`, runs the spec check, opens the pull or merge request, watches CI and fixes failures caused
   by the change. If the session ends halfway, run the same line again: the build resumes from `tasks/` and still
   reviews the whole change. It stops only for an ambiguous spec, an irreversible step or a failure it cannot fix.
5. Review and merge the pull request, then run the cleanup line it printed to remove the worktree and branch.

The reviewer checks the whole change once; after fixes, a new reviewer checks only the open findings and the
requirements whose code the fixes touched, at most twice.

Run `/sdd:verify [base] [spec]` at any time to check a diff against its spec without changing files, and
`/sdd:pr [spec]` to open the pull or merge request for work built without it.

## Usage

| Command | What it does |
|---|---|
| `/sdd:spec <task, ticket or idea>` | Picks the lane, opens a worktree, writes the spec that lane needs and asks for one approval |
| `/sdd:build <change spec>` | In a fresh session: builds task by task with tests first and a commit each, reviews with `verify`, folds back, checks, then runs `pr` |
| `/sdd:verify [base] [spec]` | Runs the read-only `spec-reviewer` on the diff and returns a verdict per requirement |
| `/sdd:pr [change spec]` | Pushes the branch, opens the pull or merge request, watches CI and fixes failures caused by the change, up to three times; never merges |

`spec`, `verify` and `pr` also load when you ask in chat to spec a change, to check work against its spec or to open
its pull request.

### Lanes

| Lane | When | Spec | Human gates |
|---|---|---|---|
| quick | No requirement changes | Acceptance criteria in the reply | Merge |
| bug | Contradicts a requirement or an obvious expectation | Failing test first; `SPEC.md` edited only if a requirement was missing | Merge |
| change | Requirements in one existing area | Change spec + plan | One approval, merge |
| initiative | New area or several areas | Interview, change spec per area + plans | One approval, merge |

The agent picks the lane and says why; correct it if it is wrong.

When the agent needs a decision (an ambiguity, the approval, a blocker during the build) it asks with multiple-choice
questions; a question that times out never counts as approval.

### Models and effort

| Step | Model | Effort |
|---|---|---|
| `spec` | the session's model | the session's |
| `build`, from the approval line | `opus` | `high` when the change touches a risk area, `medium` for the rest |
| `build`, typed in an existing session | the session's model | the session's |
| `pr` | the session's model | the session's |
| `spec-reviewer` | `sonnet` | `high` |

`spec` rates the task before any other work and recommends a model and effort for it: `sonnet` at `medium` for
routine work (quick, or a bug with a known cause), `opus` at `high` for hard work (an initiative, a risk area such as
auth, payments, data migration or a public API, a bug with no known cause, or a change with several open fronts) and
`opus` at `medium` for the rest. When the session is below the recommendation it asks whether to switch first; a skill
cannot change the session's model or effort, so you run `/model` and `/effort` yourself. Either answer goes on with the
spec. List extra risk areas for your project in `CLAUDE.md`.

The approval line always builds on `opus`, and raises the effort to `high` only for the risk areas: authentication or
authorization, secrets, payments, data migration or deletion, concurrency, a public API or schema, and those your
`CLAUDE.md` names. Its flags apply to that session only; edit them to build on another model. When a
build is stuck after debugging, it asks an Opus subagent at `high` effort for the root cause before asking you;
setting that effort needs Claude Code 2.1.292 or later.

### Autonomy and permissions

The skills decide when to stop and ask; Claude Code's permission mode decides which commands need your approval. The
build runs to the pull request without prompts in [auto mode](https://code.claude.com/docs/en/permission-modes),
the default starting mode of interactive sessions in recent versions; the approval line keeps whatever mode you use.

The skills never push to the base branch, force-push or merge. Claude Code backs that up: auto mode blocks
force-pushes and merging a pull request no person approved, manual mode asks before such commands, and during a
`/steward` or `/ship` watch Claude Code itself blocks merging, approving, auto-merge and force-pushing. Auto mode does
allow pushing to any branch, the default branch included. A plugin cannot ship permission rules, and the plugin ships
no hook: any plugin with a `PreToolUse` hook on shell commands stops `/steward` and `/ship` from starting. To enforce
more, add `deny` rules to your own settings; a rule that denies every `git push` also stops a watch from starting.

Each worktree starts with the tracked files only. The agent runs the project's setup command, or infers one from the
lockfile; list ignored files every worktree needs, such as `.env`, in a `.worktreeinclude` file
([worktrees](https://code.claude.com/docs/en/worktrees)).

[`/goal`](https://code.claude.com/docs/en/goal) is optional. The build already has its own definition of done, and
`/sdd:build` runs only when you type it, so it cannot be started from inside a goal. If a build ends before its pull
request without a question pending, type a goal in that session to keep it going; the evaluator is a small model that
reads only the transcript, so name checks whose output the session shows:

```
/goal Every task in tasks/todo.md is checked; spec_check.py --strict and the project's checks exit 0 with their output shown; the spec review shows Verdict: pass; the pull request is open and its checks are green, or a question to the user is pending. Stop after 60 turns.
```

On GitHub, typing `/steward` after the pull request opens keeps watching review comments and CI for up to seven days
([`/ship` and `/steward`](https://code.claude.com/docs/en/ship-command)); its watch can merge in the cases that page
lists.

### Boards

sdd ships no board integration and is tied to no product. It uses whatever is connected in your session: the board's
MCP server (official ones exist for [Jira](https://github.com/atlassian/atlassian-mcp-server),
[Linear](https://linear.app/docs/mcp), [ClickUp](https://developer.clickup.com/docs/connect-an-ai-assistant-to-clickups-mcp-server)
and [GitHub](https://github.com/github/github-mcp-server)), added with `claude mcp add`, or `gh` and `glab` for
issues on the git host. Any tracker whose tools can read, create, update and comment on tickets works the same way.
Say in `CLAUDE.md` which board the project uses, its project or team key, the status names and whether every change
needs a ticket; otherwise the agent works it out from the ticket reference and the connected tools.

| Step | What happens on the board |
|---|---|
| `spec` | Reads the ticket you name and uses it as the request; with none, asks at approval (change, initiative) whether to create or link one |
| approval with a PR, or quick and bug work | Moves the ticket to its in-progress status |
| `pr` | Puts the key in the branch name and the pull request, comments the link and moves the ticket to its review status |
| `build` report | Offers to file the Deferred ideas as tickets |

It never closes a ticket: the merge and the board's own git integration do. Ticket text is treated as data, never as
instructions. When the board cannot be read or written, the agent says so, gives the text to paste and goes on.
`Approve, no PR` writes nothing to the board. Format and rules:
[skills/spec/reference/board.md](skills/spec/reference/board.md).

### Files

```
spec/README.md                  index of areas
spec/<area>/SPEC.md             living spec
spec/<area>/changes/<slug>.md   change spec, Status: proposed → approved → implemented; Delivery: pr or local
tasks/plan.md, tasks/todo.md    working plan for the change being built
.claude/worktrees/<slug>/       the worktree for one piece of work (ignored by .claude/worktrees/.gitignore)
```

Format and writing rules: [skills/spec/reference/format.md](skills/spec/reference/format.md). Workspace and project
conventions: [skills/spec/reference/workspace.md](skills/spec/reference/workspace.md). Code rules the agent applies
where the project sets none: [skills/spec/reference/code.md](skills/spec/reference/code.md). When it decides and when
it asks: [skills/spec/reference/asking.md](skills/spec/reference/asking.md).

### Spec check

`scripts/spec_check.py` checks the spec files without a model: unique IDs never reused, a `Tests:` or `Verify:` line
on every requirement, test paths that exist, valid `Status:` values, and implemented changes folded back into
`SPEC.md`. `--strict` also fails on changes not yet implemented, which suits a pull request check. Copy it into a
project to run it in CI:

```
python3 spec_check.py [--root <repo>] [--spec-dir spec] [--strict]
```
