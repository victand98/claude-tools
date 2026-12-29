import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPOSITORY_ROOT / "plugins" / "sdd" / "scripts"))

import spec_check

LIVING = """\
    # Spec: billing

    ## Requirements

    - **BILL-001** WHEN an invoice is paid THE SYSTEM SHALL mark it paid.
      Tests: `tests/test_invoice.py`
    - **BILL-002** WHEN an invoice is overdue THE SYSTEM SHALL email the customer.
      Tests: untested
    - **BILL-003** THE export SHALL be CSV.
      Verify: open the export in a spreadsheet
    - **BILL-004** Removed (changes/drop-fax.md)
    """

DELTA = """\
    # Change: billing — refunds

    Status: {status}

    ## ADDED

    - **BILL-005** WHEN a refund is issued THE SYSTEM SHALL credit the customer.

    ## MODIFIED

    - **BILL-002**
      - Old: WHEN an invoice is overdue THE SYSTEM SHALL email the customer.
      - New: WHEN an invoice is overdue THE SYSTEM SHALL email and text the customer.

    ## REMOVED

    - **BILL-003** Exports move to the reporting area.
    """


class SpecCheckTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.write("tests/test_invoice.py", "")
        self.write("spec/billing/SPEC.md", LIVING)

    def write(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(text), encoding="utf-8")

    def run_check(self, strict=False):
        return spec_check.check(self.root, "spec", strict)

    def test_valid_living_spec_passes(self):
        report = self.run_check()

        self.assertEqual(report.errors, [])

    def test_missing_test_path_and_trace_are_errors(self):
        self.write("spec/billing/SPEC.md", LIVING.replace("tests/test_invoice.py", "tests/missing.py")
                   + "    - **BILL-006** WHEN x THE SYSTEM SHALL y.\n")

        errors = "\n".join(self.run_check().errors)

        self.assertIn("test path does not exist: tests/missing.py", errors)
        self.assertIn("BILL-006 has no Tests: or Verify: line", errors)

    def test_test_selectors_resolve_to_the_file(self):
        living = LIVING.replace("`tests/test_invoice.py`", "`tests/test_invoice.py::test_paid`, `tests/test_invoice.py#L10`")
        self.write("spec/billing/SPEC.md", living + "    - **BILL-006** WHEN x THE SYSTEM SHALL y.\n"
                   "      Tests: `tests/missing.py::test_y`\n")

        errors = self.run_check().errors

        self.assertEqual(len(errors), 1)
        self.assertIn("test path does not exist: tests/missing.py", errors[0])

    def test_duplicate_id_is_an_error(self):
        self.write("spec/billing/SPEC.md", LIVING + "    - **BILL-001** WHEN y THE SYSTEM SHALL z.\n      Tests: untested\n")

        self.assertIn("BILL-001 is defined more than once", "\n".join(self.run_check().errors))

    def test_tests_base_resolves_relative_paths(self):
        self.write("src/billing/invoice_test.py", "")
        living = LIVING.replace("## Requirements", "Tests base: `src/billing/`\n\n    ## Requirements")
        self.write("spec/billing/SPEC.md", living.replace("tests/test_invoice.py", "invoice_test.py"))

        self.assertEqual(self.run_check().errors, [])

    def test_approved_change_warns_and_strict_fails(self):
        self.write("spec/billing/changes/refunds.md", DELTA.format(status="approved"))

        self.assertEqual(self.run_check().errors, [])
        self.assertEqual(len(self.run_check().warnings), 1)
        self.assertIn("not folded back yet", "\n".join(self.run_check(strict=True).errors))

    def test_pending_change_cannot_reuse_an_id(self):
        self.write("spec/billing/changes/refunds.md", DELTA.format(status="proposed").replace("BILL-005", "BILL-004"))

        self.assertIn("IDs are never reused", "\n".join(self.run_check().errors))

    def test_implemented_change_must_be_folded_back(self):
        self.write("spec/billing/changes/refunds.md", DELTA.format(status="implemented"))

        errors = "\n".join(self.run_check().errors)

        self.assertIn("BILL-005 (ADDED) is not folded back", errors)
        self.assertIn("BILL-003 (REMOVED) is still active", errors)

    def test_folded_back_change_passes(self):
        self.write("spec/billing/changes/refunds.md", DELTA.format(status="implemented"))
        folded = LIVING.replace(
            "    - **BILL-003** THE export SHALL be CSV.\n      Verify: open the export in a spreadsheet\n",
            "    - **BILL-003** Removed (changes/refunds.md)\n",
        ) + "    - **BILL-005** WHEN a refund is issued THE SYSTEM SHALL credit the customer.\n      Tests: untested\n"
        self.write("spec/billing/SPEC.md", folded)

        self.assertEqual(self.run_check(strict=True).errors, [])

    def test_new_area_with_only_a_change(self):
        self.write("spec/reports/changes/first.md", "# Change\n\nStatus: proposed\n\n## ADDED\n\n- **REP-001** THE SYSTEM SHALL x.\n")

        report = self.run_check()

        self.assertEqual(report.errors, [])

    def test_invalid_status_is_an_error(self):
        self.write("spec/billing/changes/refunds.md", DELTA.format(status="done"))

        self.assertIn("Status must be one of", "\n".join(self.run_check().errors))

    def test_prose_in_another_language_is_parsed(self):
        self.write("spec/billing/SPEC.md", "# Spec: facturación\n\n- **FAC-001** WHEN se paga una factura THE SYSTEM SHALL marcarla pagada.\n  Tests: untested\n")

        self.assertEqual(self.run_check().errors, [])

    def test_main_exit_codes(self):
        self.assertEqual(spec_check.main(["--root", str(self.root)]), 0)
        self.write("spec/billing/changes/refunds.md", DELTA.format(status="implemented"))
        self.assertEqual(spec_check.main(["--root", str(self.root)]), 1)

    def test_an_id_in_two_open_changes_of_one_checkout_is_an_error(self):
        self.write("spec/billing/changes/refunds.md", DELTA.format(status="approved"))
        self.write("spec/billing/changes/texts.md", "# Change\n\nStatus: proposed\n\n## MODIFIED\n\n- **BILL-002**\n")

        errors = self.run_check().errors

        self.assertEqual(len(errors), 1)
        self.assertIn("texts.md:7: error: BILL-002 is also in spec/billing/changes/refunds.md", errors[0])


class OtherWorktreesTest(unittest.TestCase):
    """Two worktrees of one repository, each with its own open change in the same area."""

    REFUNDS = "spec/billing/changes/refunds.md"
    TEXTS = "spec/billing/changes/texts.md"

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name).resolve()
        self.here = base / "project"
        self.other = base / "other tree"
        self.here.mkdir()
        self.git("init", "--quiet", "--initial-branch", "main")
        self.write(self.here, "tests/test_invoice.py", "")
        self.write(self.here, "spec/billing/SPEC.md", LIVING)
        self.git("add", ".")
        self.git(
            "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
            "commit", "--quiet", "--message", "init",
        )
        self.git("worktree", "add", "--quiet", "-b", "other", str(self.other))
        self.write(self.here, self.REFUNDS, DELTA.format(status="proposed"))

    def git(self, *arguments):
        subprocess.run(["git", *arguments], cwd=self.here, check=True, capture_output=True)

    def write(self, root, relative, text):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(text), encoding="utf-8")

    def other_change(self, section, requirement_id, status="approved", path=TEXTS):
        self.write(self.other, path, f"# Change\n\nStatus: {status}\n\n## {section}\n\n- **{requirement_id}** x\n")

    def warnings(self):
        report = spec_check.check(self.here, "spec", strict=False)
        self.assertEqual(report.errors, [])
        return [warning for warning in report.warnings if "not folded back yet" not in warning]

    def test_an_id_added_in_both_asks_for_another_number(self):
        for status in ("approved", "implemented"):
            with self.subTest(status=status):
                self.other_change("ADDED", "BILL-005", status)
                [warning] = self.warnings()
                self.assertIn(f"{self.REFUNDS}:7: warning: BILL-005 is also added by {self.other / self.TEXTS}", warning)

    def test_a_requirement_changed_in_both_is_reported(self):
        self.other_change("REMOVED", "BILL-002")

        [warning] = self.warnings()

        self.assertIn(f"{self.REFUNDS}:11: warning: BILL-002 is also changed by {self.other / self.TEXTS}", warning)

    def test_another_open_change_of_the_area_is_reported_once(self):
        self.other_change("ADDED", "BILL-006")

        [warning] = self.warnings()

        self.assertIn(f"{self.other / self.TEXTS} also changes this area", warning)

    def test_a_change_this_checkout_already_has_is_not_reported(self):
        self.other_change("ADDED", "BILL-005", "implemented", self.REFUNDS)

        self.assertEqual(self.warnings(), [])

    def test_other_areas_and_a_checkout_without_open_changes_are_not_reported(self):
        self.other_change("ADDED", "BILL-005", path="spec/reports/changes/texts.md")
        self.assertEqual(self.warnings(), [])

        self.other_change("ADDED", "BILL-005")
        (self.here / self.REFUNDS).unlink()
        self.assertEqual(self.warnings(), [])

    def test_a_worktree_deleted_from_disk_is_skipped(self):
        self.other.rename(self.other.with_name("gone"))

        self.assertEqual(self.warnings(), [])


if __name__ == "__main__":
    unittest.main()
