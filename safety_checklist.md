# Incident Triage Safety Checklist

## Before using AI

- [ ] Remove credentials, tokens, customer identifiers, and sensitive data.
- [ ] Confirm the AI system is approved for the data classification.
- [ ] Include timestamps and timezone.
- [ ] Include relevant deployment history and metric baselines.
- [ ] Keep source evidence available for verification.

## Reviewing the analysis

- [ ] Confirm every stated fact exists in the supplied evidence.
- [ ] Check that hypotheses are labeled as hypotheses.
- [ ] Review alternative explanations.
- [ ] Identify missing evidence before acting.
- [ ] Do not treat model confidence as a measured probability.

## Before remediation

- [ ] Human approval obtained from the authorized owner.
- [ ] Preconditions and expected impact are understood.
- [ ] Rollback plan is available and tested where appropriate.
- [ ] Change follows organizational change-management policy.
- [ ] No destructive action is based solely on AI output.

## After remediation

- [ ] Validate service health and customer-facing behavior.
- [ ] Compare metrics against baseline.
- [ ] Check dependent services for unintended impact.
- [ ] Record what changed and who approved it.
- [ ] Close only after the observation period is complete.
