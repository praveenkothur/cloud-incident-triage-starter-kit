import sys
import subprocess
import argparse
import json
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INCIDENT_DIR = ROOT / "sample_incident"
PROMPT_FILE = ROOT / "incident_triage_prompt.md"


def read_text(path):
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")
    return path.read_text(encoding="utf-8")


def load_incident():
    logs = read_text(INCIDENT_DIR / "application_logs.txt")
    metrics = read_text(INCIDENT_DIR / "metrics.json")
    deployments = read_text(INCIDENT_DIR / "deployment_history.json")
    instructions = read_text(PROMPT_FILE)

    return f"""
{instructions}

## Application Logs
{logs}

## Infrastructure Metrics
{metrics}

## Deployment History
{deployments}

Analyze this simulated incident. Separate confirmed evidence from hypotheses.
Do not invent metrics, events, or root causes.
Provide investigation steps, remediation options, rollback considerations,
and validation checks. Do not claim that any action was executed.
"""


def call_ollama(model, prompt):
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }

    request = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result.get("response", "").strip()

    except urllib.error.URLError as exc:
        raise RuntimeError(
            "Cannot connect to Ollama. Make sure Ollama is running "
            "and the model is installed."
        ) from exc


def main():
    parser = argparse.ArgumentParser(
        description="Local AI Cloud Incident Triage"
    )
    parser.add_argument(
        "--incident",
        default="sample_incident",
        help="Incident folder name"
    )
    parser.add_argument(
        "--model",
        default="qwen2.5:3b",
        help="Ollama model name"
    )
    args = parser.parse_args()

    global INCIDENT_DIR
    INCIDENT_DIR = ROOT / args.incident

    print("Loading incident data...")
    
    prompt = load_incident()

    evidence_summary = read_text(
        ROOT / "reports" / "evidence_summary.md"
    )

    prompt += "\n\n## Deterministic Evidence Validation\n"
    prompt += evidence_summary

    print(f"Sending incident to Ollama model: {args.model}")
    analysis = call_ollama(args.model, prompt)

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")	
    report = f"""# Cloud Incident Triage Report

Generated: {timestamp}
Model: {args.model}
Incident: {args.incident}

> This report is AI-generated from simulated incident data.
> Recommendations require human review. No infrastructure changes
> were executed.

---

{analysis}
"""

    output_dir = ROOT / "reports"
    output_dir.mkdir(exist_ok=True)
    output_file = output_dir / "incident_analysis.md"
    report += "\n\n## Deterministic Evidence Summary\n\n"
    report += evidence_summary
    report += "\n\n**Root cause: Not confirmed.**\n"
    report = report.replace(
        "for at least 24 hours",
        "for a monitoring duration determined by the service owner"
    )

    report = report.replace(
        "within 24 hours",
        "within a recovery window defined by the service owner"
    )

    output_file.write_text(report, encoding="utf-8")

    print("\nAnalysis completed.")
    print(f"Report saved to: {output_file}")

    print("\nRunning report validation...")
    validator = ROOT / "report_validator.py"

    if validator.exists():
        subprocess.run(
            [sys.executable, str(validator)],
            cwd=ROOT,
            check=False
        )
    else:
        print("WARNING: report_validator.py not found.")


if __name__ == "__main__":
    main()


