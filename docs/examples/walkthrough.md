# Walkthrough: three features, three levels

Desk check of the classification rules on three typical features. It shows what the compass writes; it is not a record of a real team.

| Feature | Questions that fire | K | Guardrails found | S | Controls the gate asks for |
|---|---|---|---|---|---|
| Fix typos and add a FAQ page to the docs site | q3: undone in minutes, nobody notices | K1 | rules file, CI, tests, secret scan | S4 | smoke test (site builds), AI self-review plus spot check, secret scan |
| Monthly CSV export of orders for the sales team | q4: affects a business process, repairable | K2 | CI and tests, no secret scan | S2 (guardrail cap) | unit tests on the export logic, contract at the export module boundary, second-person review, requirement to spec to PR, secret scan, access and authentication check |
| Self-service password reset by e-mail | q1: credentials and access rights | K3 | rules file, CI, tests, secret scan | S2 (K3 cap) | contracts for interface, data and error behaviour; unit, integration and contract tests; second-person review plus independent AI review with fresh context; full two-way trace; named sign-off; dynamic testing, OWASP and encryption checks |

## What the gate typically finds

- **K2 export:** the plan has unit tests but no contract for the export format, and no task for the secret scan. The gate proposes two tasks and does not start implementing until they are added or a person accepts the gap.
- **K3 reset:** "named sign-off" and "second-person review" are **not checkable here**. They depend on people and on the merge rules of the repository. The leadership report lists them as open points instead of pretending they are covered.

## Why S drops even when the team is experienced

In the export case the team has worked with the AI on reports for months, so S3 would be plausible. The missing secret scan caps S at S2 until the guardrail exists. This rule is deliberate: autonomy needs guardrails a machine can check.
