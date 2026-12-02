
# Project Architecture

```mermaid
flowchart TD
    A[Incident Input] --> B[Load Logs, Metrics and Deployment History]
    B --> C[Evidence Validation]
    C --> D[Incident Data and Evidence Summary]
    D --> E[Local LLM: Ollama]
    E --> F[Incident Analysis Report]
    F --> G[Deterministic Evidence Summary]
    G --> H[Report Validation]
    H --> I[Validation Result]
    I --> J[Engineer Reviews Report]
    J --> K[Follow Safety Checklist]
    K --> L[Human-Approved Remediation]
    L --> M[Validate Recovery]
```
