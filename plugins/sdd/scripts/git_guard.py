#!/usr/bin/env python3
"""PreToolUse hook: deny force-pushes, pull or merge request merges and auto-merge in Bash commands.

The sdd skills push only feature branches and leave the merge to a person. This hook makes that a rule instead of an
instruction. It reads the hook input on stdin and prints a deny decision, or nothing to leave the normal permission
flow in charge.
"""
import json
import re
import shlex
import sys

OPERATORS = {"&&", "||", ";", "|", "&", "\n", "(", ")"}
GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
FORCE_LONG = ("--force", "--force-with-lease", "--force-if-includes")
MERGE_COMMANDS = {("gh", "pr", "merge"), ("glab", "mr", "merge")}
AUTO_MERGE_FLAGS = {"--auto-merge"}
WRAPPERS = {"env", "command", "sudo", "nohup", "time"}
ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")


def segments(command):
    """Split a shell command into simple commands, each a list of words."""
    try:
        lexer = shlex.shlex(command, posix=True, punctuation_chars=";&|()")
        lexer.whitespace_split = True
        lexer.commenters = ""
        tokens = list(lexer)
    except ValueError:
        tokens = command.split()
    current = []
    for token in tokens:
        if token in OPERATORS or set(token) <= set(";&|()"):
            if current:
                yield current
            current = []
        else:
            current.append(token)
    if current:
        yield current


def program_index(words):
    """Index of the program in a simple command, skipping VAR=value prefixes and wrappers."""
    index = 0
    while index < len(words) and (ASSIGNMENT.match(words[index]) or words[index] in WRAPPERS):
        index += 1
    return index


def git_subcommand(words, start):
    """Return (subcommand, index) for a git command line, skipping global options."""
    index = start + 1
    while index < len(words):
        word = words[index]
        if word in GIT_OPTIONS_WITH_VALUE:
            index += 2
            continue
        if word.startswith("-"):
            index += 1
            continue
        return word, index
    return None, index


def is_force_push(arguments):
    for word in arguments:
        if word == "--":
            break
        if word.startswith("--"):
            if word.split("=", 1)[0] in FORCE_LONG:
                return True
            continue
        if word.startswith("-") and len(word) > 1 and "f" in word[1:] and not word.startswith("-o"):
            return True
        if word.startswith("+") and len(word) > 1:
            return True
    return False


def reason_to_deny(command):
    for words in segments(command):
        start = program_index(words)
        if start >= len(words):
            continue
        program = words[start].rsplit("/", 1)[-1]
        if program == "git":
            subcommand, index = git_subcommand(words, start)
            if subcommand == "push" and is_force_push(words[index + 1:]):
                return "Force-pushing is blocked by the sdd plugin: push a new commit instead."
        if (program, *words[start + 1:start + 3]) in MERGE_COMMANDS:
            return "Merging a pull or merge request is left to a person by the sdd plugin."
        if program == "glab" and words[start + 1:start + 3] == ["mr", "create"] and AUTO_MERGE_FLAGS & set(words):
            return "Turning on auto-merge is left to a person by the sdd plugin."
    return None


def main():
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    command = (payload.get("tool_input") or {}).get("command")
    if not isinstance(command, str):
        return 0
    reason = reason_to_deny(command)
    if reason:
        json.dump(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                }
            },
            sys.stdout,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
