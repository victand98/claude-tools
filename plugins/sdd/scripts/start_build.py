#!/usr/bin/env python3
"""Start the build of an approved change spec in a Claude Code background session.

Run it from the worktree that holds the spec. It launches `claude --bg` in auto mode and nothing else: the spec must
be approved, the checkout must be a linked worktree on its own branch, and no other flag can be passed through.

Exit codes: 0 started; 1 not started, with the reason and either the command to run by hand or, when the build is
already open, the session to continue in; 2 wrong arguments.
"""
import argparse
import json
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

from spec_check import CHANGES_DIR, parse_delta

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
PLUGIN_NAME = "sdd"
MODELS = ("sonnet", "opus")
EFFORTS = ("medium", "high")
DEFAULT_BASE_BRANCHES = ("main", "master")
LAUNCH_TIMEOUT_SECONDS = 60
LIST_ATTEMPTS = 5
LIST_PAUSE_SECONDS = 1
ENDED_STATES = ("done", "failed", "stopped")

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
LAUNCHED = re.compile(r"^backgrounded\s+\S+\s+(?P<id>[0-9a-f]{6,})\b", re.MULTILINE)


class NotStarted(Exception):
    """The build was not started; the message says why."""


class AlreadyOpen(Exception):
    """A session for this build is open; the message is its id."""


def run(command, cwd, timeout=LAUNCH_TIMEOUT_SECONDS):
    return subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=timeout)


def git(cwd, *arguments):
    result = run(["git", *arguments], cwd)
    return result.stdout.strip() if result.returncode == 0 else None


def find_worktree(cwd):
    root = git(cwd, "rev-parse", "--show-toplevel")
    if root is None:
        raise NotStarted("this directory is not in a git repository")
    return Path(root)


def check_worktree(root):
    git_dir = git(root, "rev-parse", "--path-format=absolute", "--git-dir")
    common_dir = git(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if git_dir == common_dir:
        raise NotStarted("this is the main checkout, not the worktree of the change")
    branch = git(root, "branch", "--show-current")
    if not branch:
        raise NotStarted("no branch is checked out")
    remote_head = git(root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    base_branches = (remote_head.split("/", 1)[1],) if remote_head else DEFAULT_BASE_BRANCHES
    if branch in base_branches:
        raise NotStarted(f"the base branch `{branch}` is checked out")


def check_spec(root, spec):
    path = Path(spec)
    path = (path if path.is_absolute() else root / path).resolve()
    if not path.is_file() or not path.is_relative_to(root.resolve()):
        raise NotStarted(f"there is no change spec at {spec} in this worktree")
    status, _ = parse_delta(path)
    if status is None or status[0] != "approved":
        raise NotStarted(f"{spec} is not at `Status: approved`")
    return path.relative_to(root.resolve())


def session_name(spec):
    """Name the area too: two areas of one worktree can use the same slug."""
    area = spec.parent.parent.name if spec.parent.name == CHANGES_DIR else ""
    return "-".join(part for part in ("build", area, spec.stem) if part)


def list_sessions(root):
    try:
        result = run(["claude", "agents", "--json", "--all"], root)
        return json.loads(result.stdout)
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
        return []


def check_not_running(root, name):
    for session in list_sessions(root):
        same_build = session.get("name") == name and session.get("cwd") == str(root)
        if same_build and session.get("state") not in ENDED_STATES:
            raise AlreadyOpen(session.get("id"))


def plugin_flags(root):
    """A session started elsewhere may not load this plugin (local scope, --plugin-dir): then name it."""
    try:
        plugins = json.loads(run(["claude", "plugin", "list", "--json"], root).stdout)
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
        plugins = []
    for plugin in plugins:
        if plugin.get("enabled") and plugin.get("id", "").split("@")[0] == PLUGIN_NAME:
            if Path(plugin.get("installPath", "")).resolve() == PLUGIN_ROOT:
                return []
    return ["--plugin-dir", str(PLUGIN_ROOT)]


def session_arguments(spec, model, effort, extra):
    flags = ["--permission-mode", "auto", "--model", model, "--effort", effort, *extra]
    return [*flags, f"/sdd:build {spec.as_posix()}"]


def launch(root, name, arguments):
    try:
        result = run(["claude", "--bg", "--name", name, *arguments], root)
    except FileNotFoundError:
        raise NotStarted("the `claude` command is not on the PATH") from None
    except subprocess.TimeoutExpired:
        raise NotStarted("the launch did not answer; look in `claude agents` before starting it by hand") from None
    output = ANSI.sub("", result.stdout + result.stderr).strip()
    started = LAUNCHED.search(output)
    if result.returncode != 0 or started is None:
        raise NotStarted(output or f"`claude --bg` ended with exit code {result.returncode}")
    return started.group("id")


def is_listed(root, session_id):
    for attempt in range(LIST_ATTEMPTS):
        if attempt:
            time.sleep(LIST_PAUSE_SECONDS)
        if any(session.get("id") == session_id for session in list_sessions(root)):
            return True
    return False


def print_where_to_continue(name, session_id):
    print(f"continue in: {name}")
    print(f"open it: claude attach {session_id}")


def parse_arguments(argv):
    parser = argparse.ArgumentParser(description="Start the build of an approved change spec in the background.")
    parser.add_argument("spec", help="path of the change spec, relative to the worktree")
    parser.add_argument("--model", choices=MODELS, required=True)
    parser.add_argument("--effort", choices=EFFORTS, required=True)
    return parser.parse_args(argv)


def main(argv=None):
    options = parse_arguments(argv)
    by_hand = None
    try:
        root = find_worktree(Path.cwd())
        spec = check_spec(root, options.spec)
        arguments = session_arguments(spec, options.model, options.effort, plugin_flags(root))
        by_hand = f"cd {shlex.quote(str(root))} && {shlex.join(['claude', *arguments])}"
        check_worktree(root)
        name = session_name(spec)
        check_not_running(root, name)
        session_id = launch(root, name, arguments)
    except AlreadyOpen as open_session:
        print(f"already open: {spec.as_posix()} has a build in this worktree")
        print_where_to_continue(name, open_session)
        return 1
    except NotStarted as reason:
        print(f"not started: {reason}")
        if by_hand:
            print(f"by hand: {by_hand}")
        return 1
    print(f"started: {session_id} ({options.model} at {options.effort}, auto mode)")
    print_where_to_continue(name, session_id)
    if not is_listed(root, session_id):
        print(f"warning: `claude agents` does not list it yet; check it with: claude logs {session_id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
