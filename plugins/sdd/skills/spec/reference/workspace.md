# Workspace and conventions

The project decides; these are only the defaults. Look for each fact in this order and stop at the first source that
answers it:

1. `CLAUDE.md` or `AGENTS.md`.
2. `CONTRIBUTING` or the README.
3. The project's files: lockfiles and manifests, pull request templates, the git log, the remote.
4. The default below.

Nothing here assumes a language, package manager, git host, branching model or CI system.

## Base branch

The branch a change starts from and its pull request targets: the integration branch the project names (for example
`develop`), else the remote's default branch (`git symbolic-ref --short refs/remotes/origin/HEAD`, without `origin/`),
else `main` or `master`. Without a remote, the local default branch.

## Branch name

The project's convention, else one recent branch name read from `git branch -r` as a model, else `<type>/<slug>`,
where `<type>` is `feat`, `fix`, `chore` or `docs` and `<slug>` is the change spec's slug (`142-refunds`) or a short
kebab-case name for the task. With a ticket known when the worktree opens, the default slug starts with its key as the board writes it
(`feat/ENG-142-refunds`), so the board's git integration links the branch; see `board.md`.

## Commit messages

The project's convention, else the style of the last commits (`git log --oneline -20`), else Conventional Commits:
`<type>(<area>): <summary>` in the imperative, under 72 characters, with a body only when the reason is not obvious.
A commit holds one task: stage the files it changed by path, never `git add -A` or `git add .`. A failing pre-commit
hook is a failing check: fix the cause and commit again, never `--no-verify`. Never amend or rewrite commits that are
already pushed.

## Setup

A new worktree has the tracked files only: no installed dependencies and no ignored files such as `.env`. Run the
setup command the project names. If it names none, infer it from the lockfile or manifest present (for example
`package-lock.json` → `npm ci`, `pnpm-lock.yaml` → `pnpm install --frozen-lockfile`, `yarn.lock` → `yarn install
--frozen-lockfile`, `uv.lock` → `uv sync`, `poetry.lock` → `poetry install`, `Gemfile.lock` → `bundle install`),
say which in one line and run it; with none, install nothing. When the project needs ignored files in every worktree,
suggest listing them in a `.worktreeinclude` file (gitignore syntax), which Claude Code copies into new worktrees.

## Running checks

The output of every check stays in the context of the session, so prefer the quiet or failures-only option of the
project's command when it has one (for example `pytest -q` or `cargo test --quiet`). Never hide a failure to save
output: the error message and the exit code stay visible, so no `|| true`, no discarded error output and no pipe that
replaces the exit code. When a short output does not show the cause, run the failing check alone with its full output.

## Worktree

Each piece of work gets its own git worktree, so the main checkout stays untouched and several changes can run in
parallel. Create it before writing any file:

1. In the main checkout, run `git status --porcelain`. If there are uncommitted changes that look like part of this
   request, say that a new worktree will not contain them and ask whether to go on without them or stop so the user
   can commit them.
2. If `git check-ignore -q .claude/worktrees/probe` fails, run
   `mkdir -p .claude/worktrees && printf '*\n' > .claude/worktrees/.gitignore`. That file ignores the worktrees and
   itself, so it touches no tracked file and is never committed; Claude Code protects `.git` and most of `.claude`
   from writes, but not `.claude/worktrees/`.
3. `git fetch origin <base>` when there is a remote.
4. `EnterWorktree` with the name `<slug>`. If a worktree with that name already exists, pick another name: a worktree
   is never reused for other work.
5. Note the branch `EnterWorktree` created (`git branch --show-current`), run
   `git switch -c <branch> origin/<base>` (or `<base>` without a remote), then delete the noted branch with
   `git branch -D`. This starts the work from the right base whatever the branching model.
6. Run the setup above.

Fallbacks: without `EnterWorktree`, run `git switch -c <branch> <base>` in the current checkout when it has no
uncommitted changes, otherwise ask. Outside a git repository, work in place, with no branch, commits or pull request.

## Cleanup

A worktree created this way is not removed on its own. After the pull request is merged, the user runs:

```
cd <main checkout> && (git worktree unlock <worktree path> 2>/dev/null; git worktree remove <worktree path>) && git branch -D <branch>
```

`<main checkout>` is the first path in `git worktree list`. The unlock step covers worktrees that a session run with
`-p` leaves locked. Put the project's own teardown command, if it names one,
before `cd <main checkout>`.
