import json
from pathlib import Path


def read_validation_status(validation_file):
    path = Path(validation_file)

    if not path.exists():
        return "NOT RUN"

    content = path.read_text(encoding="utf-8").lower()

    if "**status: pass**" in content:
        return "PASS"

    if "**status: review required**" in content:
        return "REVIEW REQUIRED"

    return "UNKNOWN"


def build_structured_report(
    incident_id,
    model,
    analysis,
    metrics,
    deployments,
    generated_at,
    validation_status,
    markdown_report_path,
):
    deployment_list = deployments.get("deployments", [])

    current_deployment = next(
        (
            item for item in deployment_list
            if item.get("version") == "v2.4"
        ),
        None,
    )

    previous_deployment = next(
        (
            item for item in deployment_list
            if item.get("version") == "v2.3"
        ),
        None,
    )

    return {
        "incident_id": incident_id,
        "generated_at": generated_at,
        "model": model,
        "validation_status": validation_status,
        "root_cause": {
            "status": "unconfirmed",
            "statement": (
                "Root cause is not confirmed by the supplied evidence."
            ),
        },
        "metrics": {
            "http_5xx_rate_percent": metrics.get(
                "http_5xx_rate_percent"
            ),
            "baseline_http_5xx_rate_percent": metrics.get(
                "baseline_http_5xx_rate_percent"
            ),
            "payment_dependency_timeout_rate_percent": metrics.get(
                "payment_dependency_timeout_rate_percent"
            ),
            "checkout_p95_latency_ms": metrics.get(
                "checkout_p95_latency_ms"
            ),
            "baseline_checkout_p95_latency_ms": metrics.get(
                "baseline_checkout_p95_latency_ms"
            ),
            "cpu_utilization_percent": metrics.get(
                "cpu_utilization_percent"
            ),
            "memory_utilization_percent": metrics.get(
                "memory_utilization_percent"
            ),
        },
        "deployment": {
            "current": current_deployment,
            "previous": previous_deployment,
        },
        "remediation": {
            "executed": False,
            "requires_human_approval": True,
        },
        "analysis": analysis,
        "markdown_report": markdown_report_path,
    }


def write_json_report(report, output_path):
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    return path
