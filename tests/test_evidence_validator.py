
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
VALIDATOR = ROOT / "evidence_validator.py"
REPORTS = ROOT / "reports"
OUTPUT = REPORTS / "evidence_summary.md"


class TestEvidenceValidator(unittest.TestCase):

    def run_evidence_validator(self):
        reports_dir_existed = REPORTS.exists()

        original_output = (
            OUTPUT.read_bytes()
            if OUTPUT.exists()
            else None
        )

        try:
            REPORTS.mkdir(parents=True, exist_ok=True)

            result = subprocess.run(
                [sys.executable, str(VALIDATOR)],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )

            self.assertEqual(
                result.returncode,
                0,
                msg=result.stdout + result.stderr,
            )

            self.assertTrue(
                OUTPUT.exists(),
                "Evidence summary was not created.",
            )

            return OUTPUT.read_text(encoding="utf-8")

        finally:
            if original_output is not None:
                OUTPUT.write_bytes(original_output)
            elif OUTPUT.exists():
                OUTPUT.unlink()

            if not reports_dir_existed and REPORTS.exists():
                try:
                    REPORTS.rmdir()
                except OSError:
                    pass

    def test_evidence_summary_is_created(self):
        summary = self.run_evidence_validator()

        self.assertIn(
            "# Deterministic Evidence Validation",
            summary,
        )

        self.assertIn("## Source facts", summary)
        self.assertIn("## Metrics from source file", summary)
        self.assertIn("## Validation findings", summary)

    def test_http_500_count_and_timeline_are_correct(self):
        summary = self.run_evidence_validator()

        self.assertIn(
            "Number of logged HTTP 500 errors: 3",
            summary,
        )

        self.assertIn(
            "First logged HTTP 500 error: "
            "2026-12-02T15:02:41+00:00",
            summary,
        )

        self.assertIn(
            "First error occurred 281 seconds "
            "after v2.4 deployment",
            summary,
        )

    def test_metrics_and_root_cause_uncertainty_are_included(self):
        summary = self.run_evidence_validator()

        self.assertIn("HTTP 5xx rate: 18.5%", summary)
        self.assertIn("HTTP 5xx baseline: 0.3%", summary)
        self.assertIn(
            "Payment dependency timeout rate: 22.0%",
            summary,
        )
        self.assertIn("Checkout P95 latency: 4200 ms", summary)
        self.assertIn("Checkout P95 baseline: 650 ms", summary)

        self.assertIn(
            "The data does not prove that v2.4 caused the incident.",
            summary,
        )

        self.assertIn(
            "Root cause is not confirmed by the supplied evidence.",
            summary,
        )


if __name__ == "__main__":
    unittest.main()
