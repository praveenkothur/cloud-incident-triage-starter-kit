from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "incident_analysis.md"
OUTPUT = ROOT / "reports" / "report_validation.md"

findings = []
passed = []

if not REPORT.exists():
    print(f"ERROR: Report not found: {REPORT}")
    raise SystemExit(1)

report = REPORT.read_text(encoding="utf-8")
text = report.lower()

def require_contains(value, description):
    if value.lower() in text:
        passed.append(description)
    else:
        findings.append(f"Missing required evidence: {description}")

def flag_pattern(pattern, description):
    if re.search(pattern, text, re.IGNORECASE):
        findings.append(f"Potential unsupported claim: {description}")

# Required metrics from the supplied incident data
require_contains("18.5%", "HTTP 5xx rate")
require_contains("0.3%", "Baseline HTTP 5xx rate")
require_contains("22.0%", "Payment dependency timeout rate")
require_contains("4200", "Checkout P95 latency")
require_contains("650", "Baseline checkout P95 latency")

# Root cause must remain unconfirmed
if (
    "root cause not confirmed" in text
    or "root cause remains unconfirmed" in text
    or "root cause: not confirmed" in text
):
    passed.append("Root cause is explicitly unconfirmed")
else:
    findings.append("Report does not clearly state that root cause is unconfirmed")

# Flag unsupported incident start claims
flag_pattern(
    r"incident started at|incident began at",
    "First observed error may be incorrectly described as incident start"
)

# Flag incorrect interpretations of missing rollback evidence
flag_pattern(
    r"no rollback record indicates.{0,100}(did not resolve|would not resolve|failed)",
    "Absence of rollback record is treated as proof"
)

# Flag unsupported definite rollback recommendations
flag_pattern(
    r"should be rolled back|should rollback|must rollback",
    "Rollback is recommended as a definite action without confirmed effectiveness"
)

# Flag unsupported monitoring duration
flag_pattern(
    r"24 hours|24-hour",
    "A 24-hour monitoring period is not defined in the supplied evidence"
)

# Check that the report does not claim remediation was performed
flag_pattern(
    r"rollback (was|has been) completed|successfully rolled back",
    "Rollback completion is not present in the supplied deployment history"
)

status = "PASS" if not findings else "REVIEW REQUIRED"

lines = [
    "# Incident Report Validation",
    "",
    f"**Status: {status}**",
    "",
    "## Checks Passed",
    ""
]

if passed:
    lines.extend(f"- {item}" for item in passed)
else:
    lines.append("- None")

lines.extend(["", "## Findings", ""])

if findings:
    lines.extend(f"- {item}" for item in findings)
else:
    lines.append("- No issues detected by the rule-based checks.")

lines.extend([
    "",
    "## Important",
    "",
    "This validator performs rule-based checks. A PASS means these checks",
    "did not find a known issue. It does not prove that the AI report is",
    "factually correct or that the root cause has been established.",
    ""
])

OUTPUT.parent.mkdir(exist_ok=True)
OUTPUT.write_text("\n".join(lines), encoding="utf-8")

print(f"Validation complete: {status}")
print(f"Passed checks: {len(passed)}")
print(f"Findings: {len(findings)}")
print(f"Validation report: {OUTPUT}")
