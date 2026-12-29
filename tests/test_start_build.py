import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
PLUGIN_ROOT = REPOSITORY_ROOT / "plugins" / "sdd"
sys.path.insert(0, str(PLUGIN_ROOT / "scripts"))

import start_build

SPEC = "spec/billing/changes/refunds.md"

# Records each call and answers like the real CLI; FAKE_CLAUDE sets what it answers.
FAKE_CLAUDE = """\
#!{python}
import json, os, sys
answers = json.loads(os.environ["FAKE_CLAUDE"])
arguments = sys.argv[1:]
with open(answers["log"], "a") as log:
    log.write(json.dumps({{"arguments": arguments, "cwd": os.getcwd()}}) + "\\n")
if arguments[0] == "agents":
    print(json.dumps(answers["sessions"]))
elif arguments[0] == "plugin":
    print(json.dumps(answers["plugins"]))
elif answers["error"]:
    print(answers["error"], file=sys.stderr)
    sys.exit(1)
else:
    print("backgrounded \\u00b7 9f8fc6d5 \\u00b7 refunds\\n  claude attach 9f8fc6d5")
"""


class StartBuildTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name).resolve()
        self.log = base / "calls.jsonl"
        self.checkout = base / "project"
        self.worktree = base / "work tree"
        binaries = base / "bin"
        binaries.mkdir()
        fake = binaries / "claude"
        fake.write_text(FAKE_CLAUDE.format(python=sys.executable), encoding="utf-8")
        fake.chmod(0o755)

        self.checkout.mkdir()
        self.git(self.checkout, "init", "--quiet", "--initial-branch", "main")
        self.write_spec(self.checkout, "approved")
        self.git(self.checkout, "add", ".")
        self.git(
            self.checkout, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
            "commit", "--quiet", "--message", "init",
        )
        self.git(self.checkout, "worktree", "add", "--quiet", "-b", "feat/refunds", str(self.worktree))

        self.answers = {"log": str(self.log), "sessions": [{"id": "9f8fc6d5"}], "plugins": [], "error": ""}
        self.path = f"{binaries}{os.pathsep}{os.environ['PATH']}"
        pause = mock.patch.object(start_build, "LIST_PAUSE_SECONDS", 0)
        pause.start()
        self.addCleanup(pause.stop)

    def git(self, cwd, *arguments):
        subprocess.run(["git", *arguments], cwd=cwd, check=True, capture_output=True)

    def write_spec(self, root, status, spec=SPEC):
        path = root / spec
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"# Change: billing\n\nStatus: {status}\n\n## ADDED\n", encoding="utf-8")

    def start(self, *extra, cwd=None, spec=SPEC, model="opus", effort="medium"):
        environment = {"PATH": self.path, "FAKE_CLAUDE": json.dumps(self.answers)}
        output = io.StringIO()
        with mock.patch.dict(os.environ, environment), contextlib.chdir(cwd or self.worktree):
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                code = start_build.main([spec, "--model", model, "--effort", effort, *extra])
        return code, output.getvalue()

    def launches(self):
        if not self.log.exists():
            return []
        calls = [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]
        return [call for call in calls if call["arguments"][0] == "--bg"]

    def assert_not_started(self, result, reason):
        code, output = result
        self.assertEqual(code, 1, output)
        self.assertIn(reason, output)
        self.assertEqual(self.launches(), [])

    def test_starts_one_background_session_in_auto_mode(self):
        code, output = self.start(model="sonnet")
        self.assertEqual(code, 0, output)
        self.assertIn("continue in: build-billing-refunds\n", output)
        self.assertIn("open it: claude attach 9f8fc6d5\n", output)
        self.assertNotIn("warning", output)
        [call] = self.launches()
        self.assertEqual(call["cwd"], str(self.worktree))
        self.assertEqual(
            call["arguments"],
            [
                "--bg", "--name", "build-billing-refunds", "--permission-mode", "auto", "--model", "sonnet",
                "--effort", "medium", "--plugin-dir", str(PLUGIN_ROOT), f"/sdd:build {SPEC}",
            ],
        )

    def test_names_the_plugin_only_when_the_worktree_does_not_load_this_copy(self):
        self.answers["plugins"] = [{"id": "sdd@victor-tools", "enabled": True, "installPath": str(PLUGIN_ROOT)}]
        self.start()
        self.assertNotIn("--plugin-dir", self.launches()[0]["arguments"])

    def test_works_from_a_subdirectory(self):
        code, output = self.start(cwd=self.worktree / "spec")
        self.assertEqual(code, 0, output)
        self.assertEqual(self.launches()[0]["cwd"], str(self.worktree))

    def test_refuses_a_spec_that_is_not_approved(self):
        for status in ("proposed", "implemented"):
            with self.subTest(status=status):
                self.write_spec(self.worktree, status)
                self.assert_not_started(self.start(), "is not at `Status: approved`")

    def test_refuses_a_missing_spec_and_one_outside_the_worktree(self):
        self.assert_not_started(self.start(spec="spec/none.md"), "there is no change spec")
        self.assert_not_started(self.start(spec=str(self.checkout / SPEC)), "there is no change spec")

    def test_refuses_the_main_checkout(self):
        self.assert_not_started(self.start(cwd=self.checkout), "main checkout")

    def test_refuses_the_base_branch(self):
        self.git(self.checkout, "switch", "--quiet", "--create", "other")
        self.git(self.worktree, "switch", "--quiet", "main")
        self.assert_not_started(self.start(), "base branch `main`")

    def test_points_at_the_open_build_of_the_same_spec_without_a_way_to_start_another(self):
        self.answers["sessions"] = [
            {"id": "aaaaaaaa", "name": "build-billing-refunds", "cwd": str(self.worktree), "state": "working"}
        ]
        result = self.start()
        self.assert_not_started(result, "already open: ")
        self.assertIn("continue in: build-billing-refunds\nopen it: claude attach aaaaaaaa\n", result[1])
        self.assertNotIn("by hand:", result[1])

    def test_starts_the_same_slug_of_another_area_while_the_first_build_is_open(self):
        self.answers["sessions"] = [
            {"id": "aaaaaaaa", "name": "build-billing-refunds", "cwd": str(self.worktree), "state": "working"},
            {"id": "9f8fc6d5"},
        ]
        reports = "spec/reports/changes/refunds.md"
        self.write_spec(self.worktree, "approved", reports)
        code, output = self.start(spec=reports)
        self.assertEqual(code, 0, output)
        self.assertIn("build-reports-refunds", self.launches()[0]["arguments"])

    def test_names_a_spec_outside_the_usual_layout_after_its_file(self):
        self.write_spec(self.worktree, "approved", "refunds.md")
        code, output = self.start(spec="refunds.md")
        self.assertEqual(code, 0, output)
        self.assertIn("continue in: build-refunds\n", output)

    def test_starts_again_after_the_earlier_build_ended(self):
        self.answers["sessions"] = [
            {"id": "aaaaaaaa", "name": "build-billing-refunds", "cwd": str(self.worktree), "state": "stopped"},
            {"id": "9f8fc6d5"},
        ]
        code, output = self.start()
        self.assertEqual(code, 0, output)

    def test_a_failed_launch_gives_the_reason_and_the_command_to_run_by_hand(self):
        self.answers["error"] = "Workspace not trusted."
        code, output = self.start(effort="high")
        self.assertEqual(code, 1)
        self.assertIn("not started: Workspace not trusted.", output)
        self.assertIn(f"by hand: cd '{self.worktree}' && claude --permission-mode auto --model opus", output)
        self.assertIn(f"'/sdd:build {SPEC}'", output)
        self.assertEqual(len(self.launches()), 1)

    def test_warns_when_the_session_is_not_listed(self):
        self.answers["sessions"] = []
        code, output = self.start()
        self.assertEqual(code, 0)
        self.assertIn("claude logs 9f8fc6d5", output)

    def test_passes_no_other_flag_through(self):
        for flag in ("--dangerously-skip-permissions", "--permission-mode=bypassPermissions"):
            with self.subTest(flag=flag), self.assertRaises(SystemExit) as stopped:
                self.start(flag)
            self.assertEqual(stopped.exception.code, 2)
        self.assertEqual(self.launches(), [])


class SkillSizeTest(unittest.TestCase):
    """After compaction Claude Code keeps only the first 5,000 tokens of each skill."""

    TOKEN_LIMIT = 5000
    CHARACTERS_PER_TOKEN = 3.5  # low for English Markdown, so the estimate errs on the long side

    def test_every_skill_survives_compaction_whole(self):
        skills = sorted(PLUGIN_ROOT.glob("skills/*/SKILL.md"))
        self.assertTrue(skills)
        for skill in skills:
            with self.subTest(skill=skill.parent.name):
                tokens = len(skill.read_text(encoding="utf-8")) / self.CHARACTERS_PER_TOKEN
                self.assertLess(tokens, self.TOKEN_LIMIT, textwrap.shorten(str(skill), 120))


if __name__ == "__main__":
    unittest.main()
