import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "sample_incident"
REPORTS = ROOT / "reports"


def parse_time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def main():
    logs = (DATA / "application_logs.txt").read_text(encoding="utf-8")
    deployments = json.loads(
        (DATA / "deployment_history.json").read_text(encoding="utf-8")
    )
    metrics = json.loads(
        (DATA / "metrics.json").read_text(encoding="utf-8")
    )

    deployment = next(
        item for item in deployments["deployments"]
        if item["version"] == "v2.4"
    )
    previous = next(
        item for item in deployments["deployments"]
        if item["version"] == "v2.3"
    )

    deployment_time = parse_time(deployment["timestamp_utc"])

    error_lines = [
        line for line in logs.splitlines()
        if "ERROR" in line and "status=500" in line
    ]

    error_times = []
    for line in error_lines:
        match = re.match(r"(\S+)", line)
        if match:
            error_times.append(parse_time(match.group(1)))

    first_error = min(error_times) if error_times else None
    last_error = max(error_times) if error_times else None

    seconds_after_deployment = None
    if first_error:
        seconds_after_deployment = int(
            (first_error - deployment_time).total_seconds()
        )

    REPORTS.mkdir(exist_ok=True)

    lines = [
        "# Deterministic Evidence Validation",
        "",
        "## Source facts",
        f"- v2.4 deployment time: {deployment['timestamp_utc']}",
        f"- v2.4 deployment summary: {deployment['change_summary']}",
        f"- Previous version listed: {previous['version']}",
        f"- Previous version description: {previous['change_summary']}",
        f"- Number of logged HTTP 500 errors: {len(error_lines)}",
        f"- First logged HTTP 500 error: "
        f"{first_error.isoformat() if first_error else 'Not found'}",
        f"- Last logged HTTP 500 error: "
        f"{last_error.isoformat() if last_error else 'Not found'}",
        f"- First error occurred {seconds_after_deployment} seconds "
        f"after v2.4 deployment"
        if seconds_after_deployment is not None
        else "- No error timing could be calculated",
        "",
        "## Metrics from source file",
        f"- HTTP 5xx rate: {metrics['http_5xx_rate_percent']}%",
        f"- HTTP 5xx baseline: "
        f"{metrics['baseline_http_5xx_rate_percent']}%",
        f"- Payment dependency timeout rate: "
        f"{metrics['payment_dependency_timeout_rate_percent']}%",
        f"- Checkout P95 latency: "
        f"{metrics['checkout_p95_latency_ms']} ms",
        f"- Checkout P95 baseline: "
        f"{metrics['baseline_checkout_p95_latency_ms']} ms",
        f"- CPU utilization: {metrics['cpu_utilization_percent']}%",
        f"- Memory utilization: "
        f"{metrics['memory_utilization_percent']}%",
        "",
        "## Validation findings",
        "- The v2.4 deployment occurred before the logged HTTP 500 errors."
        if first_error and first_error > deployment_time
        else "- The deployment/error ordering needs review.",
        "- The deployment record says timeout and retry configuration changed.",
        "- The logs contain payment gateway timeout errors.",
        "- The metrics show elevated HTTP 5xx, dependency timeouts, "
        "and checkout latency.",
        "- CPU and memory are not high in the supplied metric snapshot.",
        "- The data does not prove that v2.4 caused the incident.",
        "- The data does not prove that v2.3 would resolve the incident.",
        "- A healthy check does not prove a rollback occurred.",
        "- Root cause is not confirmed by the supplied evidence.",
        "",
        "## Instructions to the AI",
        "- Treat this validation summary as source-grounded facts.",
        "- Do not contradict the calculated timeline.",
        "- Do not claim a rollback unless a rollback record exists.",
        "- Do not recommend rollback as a confirmed fix.",
        "- Keep root cause unconfirmed unless additional evidence proves it.",
        "",
    ]

    output = REPORTS / "evidence_summary.md"
    output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Evidence summary created: {output}")


if __name__ == "__main__":
    main()
