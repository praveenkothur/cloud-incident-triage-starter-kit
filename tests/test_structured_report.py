
import json
import tempfile
import unittest
from pathlib import Path

from structured_report import (
    build_structured_report,
    read_validation_status,
    write_json_report,
)


class TestStructuredReport(unittest.TestCase):

    def setUp(self):
        self.metrics = {
            "http_5xx_rate_percent": 18.5,
            "baseline_http_5xx_rate_percent": 0.3,
            "payment_dependency_timeout_rate_percent": 22.0,
            "checkout_p95_latency_ms": 4200,
            "baseline_checkout_p95_latency_ms": 650,
            "cpu_utilization_percent": 42,
            "memory_utilization_percent": 58,
        }

        self.deployments = {
            "deployments": [
                {
                    "version": "v2.4",
                    "timestamp_utc": "2026-12-02T14:58:00Z",
                    "change_summary": "Changed timeout and retry configuration",
                },
                {
                    "version": "v2.3",
                    "timestamp_utc": "2026-12-02T13:20:00Z",
                    "change_summary": "Previous stable version",
                },
            ]
        }

    def create_report(self):
        return build_structured_report(
            incident_id="sample_incident",
            model="qwen2.5:3b",
            analysis="Sample analysis text",
            metrics=self.metrics,
            deployments=self.deployments,
            generated_at="2026-12-02T15:30:00-06:00",
            validation_status="PASS",
            markdown_report_path="reports/incident_analysis.md",
        )

    def test_report_contains_required_fields(self):
        report = self.create_report()

        self.assertEqual(
            report["incident_id"],
            "sample_incident",
        )

        self.assertEqual(
            report["validation_status"],
            "PASS",
        )

        self.assertEqual(
            report["root_cause"]["status"],
            "unconfirmed",
        )

    def test_metrics_match_source_values(self):
        report = self.create_report()

        self.assertEqual(
            report["metrics"]["http_5xx_rate_percent"],
            18.5,
        )

        self.assertEqual(
            report["metrics"]["checkout_p95_latency_ms"],
            4200,
        )

    def test_remediation_is_not_claimed_as_executed(self):
        report = self.create_report()

        self.assertFalse(
            report["remediation"]["executed"]
        )

        self.assertTrue(
            report["remediation"]["requires_human_approval"]
        )

    def test_json_file_is_valid(self):
        report = self.create_report()

        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "report.json"

            write_json_report(report, output)

            loaded = json.loads(
                output.read_text(encoding="utf-8")
            )

            self.assertEqual(
                loaded["incident_id"],
                "sample_incident",
            )

    def test_validation_status_is_read(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            validation_file = Path(temp_dir) / "validation.md"

            validation_file.write_text(
                "# Validation\n\n**Status: PASS**",
                encoding="utf-8",
            )

            self.assertEqual(
                read_validation_status(validation_file),
                "PASS",
            )


if __name__ == "__main__":
    unittest.main()
