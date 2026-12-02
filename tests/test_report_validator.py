
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "reports" / "incident_analysis.md"
VALIDATION_REPORT = ROOT / "reports" / "report_validation.md"
VALIDATOR = ROOT / "report_validator.py"


class TestReportValidator(unittest.TestCase):

    def run_validator_with_report(self, report_text):
        original_report = (
            REPORT.read_bytes()
            if REPORT.exists()
            else None
        )

        original_validation = (
            VALIDATION_REPORT.read_bytes()
            if VALIDATION_REPORT.exists()
            else None
        )

        try:
            REPORT.parent.mkdir(parents=True, exist_ok=True)
            REPORT.write_text(report_text, encoding="utf-8")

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

            return VALIDATION_REPORT.read_text(encoding="utf-8")

        finally:
            if original_report is not None:
                REPORT.write_bytes(original_report)
            elif REPORT.exists():
                REPORT.unlink()

            if original_validation is not None:
                VALIDATION_REPORT.write_bytes(original_validation)
            elif VALIDATION_REPORT.exists():
                VALIDATION_REPORT.unlink()

    def make_valid_report(self):
        return """
        HTTP 5xx rate: 18.5%
        Baseline HTTP 5xx rate: 0.3%
        Payment dependency timeout rate: 22.0%
        Checkout P95 latency: 4200 ms
        Baseline checkout P95 latency: 650 ms
        Root cause: Not confirmed.
        """

    def test_valid_report_passes(self):
        result = self.run_validator_with_report(
            self.make_valid_report()
        )

        self.assertIn("**Status: PASS**", result)

    def test_missing_metric_is_flagged(self):
        report = self.make_valid_report().replace(
            "Baseline checkout P95 latency: 650 ms",
            "",
        )

        result = self.run_validator_with_report(report)

        self.assertIn("**Status: REVIEW REQUIRED**", result)
        self.assertIn("Baseline checkout P95 latency", result)

    def test_unconfirmed_root_cause_is_required(self):
        report = self.make_valid_report().replace(
            "Root cause: Not confirmed.",
            "Root cause: Confirmed.",
        )

        result = self.run_validator_with_report(report)

        self.assertIn("**Status: REVIEW REQUIRED**", result)
        self.assertIn(
            "Report does not clearly state that root cause is unconfirmed",
            result,
        )

    def test_unsupported_24_hour_claim_is_flagged(self):
        report = self.make_valid_report() + """
        Monitor the service for at least 24 hours.
        """

        result = self.run_validator_with_report(report)

        self.assertIn("**Status: REVIEW REQUIRED**", result)
        self.assertIn("24-hour monitoring period", result)


if __name__ == "__main__":
    unittest.main()
