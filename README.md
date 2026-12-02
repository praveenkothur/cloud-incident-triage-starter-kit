 # Cloud Incident Triage Starter Kit #

[![Python Tests](https://github.com/praveenkothur/cloud-incident-triage-starter-kit/actions/workflows/tests.yml/badge.svg)](https://github.com/praveenkothur/cloud-incident-triage-starter-kit/actions/workflows/tests.yml)

A lightweight AI-assisted incident triage toolkit for cloud, DevOps, SRE, and platform engineers.

This project uses application logs, metrics, and deployment history to generate an evidence-based incident analysis. It combines a local LLM with deterministic evidence summaries and rule-based report validation.

The goal is to help engineers investigate incidents more consistently while keeping human engineers responsible for conclusions and remediation decisions.

## Architecture

See [architecture.md](architecture.md) for the project workflow.

## Key Features

- AI-assisted incident analysis using Ollama
- Structured incident evidence from logs, metrics, and deployment history
- Evidence-based incident summaries
- Deterministic evidence summary generation
- Rule-based incident report validation
- Automated tests for report validation
- Human review before remediation
- No automatic production changes

## Project Structure

```text
cloud-incident-triage-starter-kit/
├── sample_incident/
│   ├── application_logs.txt
│   ├── deployment_history.json
│   └── metrics.json
├── sample_output/
│   └── incident_analysis.md
├── reports/
│   ├── evidence_summary.md
│   ├── incident_analysis.md
│   └── report_validation.md
├── tests/
│   └── test_report_validator.py
├── evidence_validator.py
├── report_validator.py
├── incident_input_template.json
├── incident_triage_prompt.md
├── safety_checklist.md
├── triage.py
├── README.md
└── LICENSE
```

## Requirements

- Python 3.10 or later
- Ollama installed locally
- A supported Ollama model

No GPU, Kubernetes cluster, or cloud account is required for the sample incident.

## Quick Start

### 1. Start Ollama

Install Ollama and download a model if you have not already done so.

```powershell
ollama pull qwen2.5:3b
```

Confirm that the model is available:

```powershell
ollama list
```

### 2. Run the incident analysis

From the project root:

```powershell
python triage.py --incident sample_incident --model qwen2.5:3b
```

The pipeline generates an incident analysis report and runs report validation.

### 3. Review the generated reports

Check the following files:

- `reports/incident_analysis.md` - AI-generated incident analysis
- `reports/evidence_summary.md` - deterministic summary of supplied evidence
- `reports/report_validation.md` - rule-based validation results

Review the report against the original incident data before using it to make operational decisions.

## Run Report Validation Separately

To validate the existing incident analysis:

```powershell
python report_validator.py
```

The validator checks for required incident metrics and verifies that the report clearly states that the root cause is unconfirmed.

It also flags selected unsupported claims, including:

- Incorrectly stating the incident start time
- Treating missing rollback evidence as proof
- Making definite rollback recommendations without confirmed effectiveness
- Claiming rollback completion without supporting evidence
- Introducing an unsupported 24-hour monitoring duration

The validator produces:

```text
reports/report_validation.md
```

## Run Automated Tests

Run the report validator tests:

```powershell
python -m unittest discover -s tests -v
```

The tests cover:

- A valid report passes
- A missing required metric is flagged
- A report that does not state root cause uncertainty is flagged
- An unsupported 24-hour monitoring claim is flagged

The tests temporarily use sample report content and restore the original report files afterward.

## Example Incident

The sample scenario uses a fictional checkout service.

Deployment `v2.4` changed payment gateway client timeout and retry configuration. Shortly afterward, the supplied evidence shows:

- HTTP 5xx rate increased to 18.5%, compared with a 0.3% baseline
- Payment dependency timeout rate reached 22%
- Checkout P95 latency increased to 4200 ms, compared with a 650 ms baseline
- CPU and memory utilization were not unusually high

The deployment occurred before the observed errors, making it a possible contributing factor. However, the supplied evidence does not establish the root cause.

The sample is simulated and does not represent a real production incident.

## Safety Principles

1. Evidence before conclusions.
2. Distinguish observed facts from hypotheses.
3. Do not invent missing metrics or incident details.
4. Require human review before infrastructure changes.
5. Do not expose credentials or confidential customer information.
6. Validate recovery instead of assuming a command succeeded.
7. Treat AI output as a recommendation, not an authoritative diagnosis.

This project does not automatically execute remediation or make production changes.

## Limitations

- The sample incident is fictional.
- The local LLM may produce inaccurate or incomplete analysis.
- Rule-based validation checks only the conditions explicitly implemented.
- A validation `PASS` does not prove factual correctness.
- The toolkit does not connect to live infrastructure or independently verify service recovery.
- Root cause determination remains the responsibility of the engineer reviewing the evidence.

## Contributions

Suggestions, additional anonymized incident examples, and improvements to the analysis workflow or validation rules are welcome.

## License

MIT. See `LICENSE`.
