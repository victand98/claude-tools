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


if __name__ == "__main__":
    unittest.main()
