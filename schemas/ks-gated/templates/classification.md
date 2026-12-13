# KS classification: {change}

| Field | Value |
|---|---|
| Criticality | {K1 / K2 / K3} ({label}) |
| AI delegation | {S1 / S2 / S3 / S4} ({label}) |
| Delegation cap for this K | {cap from matrix} |
| Guardrails found | {e.g. AGENTS.md, CI workflow, unit tests, secret scan; or "none"} |
| Proposed by | {agent / person} |
| Confirmed-by | {name, or "pending"} |
| Confirmed-for | {proposal.md sha256, first 12 characters, at confirmation} |
| Date | {YYYY-MM-DD} |

## Rationale

- **K:** {two lines: which question fired, what damage a defect could cause, how reversible it is}
- **S:** {two lines: guardrail cap, track record on this type of work, why not higher}

## What this means

- **AI at {S}:** {what the AI does, from the matrix}
- **Person at {S}:** {what the person does, from the matrix}
- **Strictest control at {K}:** {one line, usually review or gate depth}
- **Disagreement:** {none, or both views and who decided}

Explanation of all levels: the KS Kompass guide (`docs/index.html` in the ks-kompass repository or package)

## Required controls for {K}

| Control | Requirement |
|---|---|
| Contracts | {from matrix} |
| Tests | {from matrix} |
| Review | {from matrix} |
| Traceability | {from matrix} |
| Gate depth | {from matrix} |
| Security | {from matrix} |

## Accepted gaps

{none, or: control, accepted by (name), reason, date}

---
*Classified with KS Kompass. The compass classifies; it does not check, certify or attest.*
