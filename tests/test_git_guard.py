import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPOSITORY_ROOT / "plugins" / "sdd" / "scripts"))

import git_guard

DENIED = [
    "git push --force",
    "git push -f origin feat/x",
    "git push -uf origin feat/x",
    "git push --force-with-lease origin feat/x",
    "git push --force-with-lease=feat/x:abc origin feat/x",
    "git push origin +feat/x",
    "git -C ../repo push --force",
    "GIT_TRACE=1 git push -f",
    "git add . && git commit -m wip && git push -f",
    "npm test; git push --force",
    "/usr/bin/git push -f",
    "gh pr merge 12 --squash",
    "gh pr merge --auto",
    "glab mr merge 7",
    "glab mr create --fill --auto-merge --yes",
    "cd repo && gh pr merge",
]

ALLOWED = [
    "git push",
    "git push -u origin feat/x",
    "git push origin feat/x",
    "git push -o ci.skip origin feat/x",
    "git commit -m 'git push -f'",
    "echo 'gh pr merge'",
    "gh pr create --base main --title t --body-file tasks/pr-body.md",
    "gh pr checks 12 --watch --fail-fast",
    "glab mr create --source-branch feat/x --target-branch main --yes",
    "git merge --ff-only origin/main",
    "git fetch -f origin",
    "grep -f patterns.txt file",
    "git push origin feat/x -- ",
    "",
]


def run_hook(payload):
    stdin = io.StringIO(payload if isinstance(payload, str) else json.dumps(payload))
    stdout = io.StringIO()
    with mock.patch.object(sys, "stdin", stdin), redirect_stdout(stdout):
        code = git_guard.main()
    return code, stdout.getvalue()


class ReasonToDenyTest(unittest.TestCase):
    def test_denied_commands(self):
        for command in DENIED:
            with self.subTest(command=command):
                self.assertIsNotNone(git_guard.reason_to_deny(command))

    def test_allowed_commands(self):
        for command in ALLOWED:
            with self.subTest(command=command):
                self.assertIsNone(git_guard.reason_to_deny(command))

    def test_unbalanced_quotes_fall_back_to_words(self):
        self.assertIsNotNone(git_guard.reason_to_deny("git push -f 'unterminated"))


class MainTest(unittest.TestCase):
    def test_deny_decision_on_stdout(self):
        code, output = run_hook({"tool_name": "Bash", "tool_input": {"command": "git push --force"}})
        self.assertEqual(code, 0)
        decision = json.loads(output)["hookSpecificOutput"]
        self.assertEqual(decision["hookEventName"], "PreToolUse")
        self.assertEqual(decision["permissionDecision"], "deny")
        self.assertTrue(decision["permissionDecisionReason"])

    def test_no_output_when_allowed(self):
        self.assertEqual(run_hook({"tool_name": "Bash", "tool_input": {"command": "git push"}}), (0, ""))

    def test_no_output_on_bad_input(self):
        self.assertEqual(run_hook("not json"), (0, ""))
        self.assertEqual(run_hook({"tool_name": "Bash", "tool_input": {}}), (0, ""))


if __name__ == "__main__":
    unittest.main()
