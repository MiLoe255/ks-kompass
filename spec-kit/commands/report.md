---
description: "Write a one-page report for engineering leadership."
---

# KS Kompass: report

## User Input

```text
$ARGUMENTS
```

## Steps

1. Read `.specify/extensions/ks-kompass/ks-kompass-config.yml` (and `local-config.yml`). If `report.enabled` is `false`, say so and stop.

2. Read `ks-kompass.md`, `spec.md`, `plan.md` and `tasks.md` in the active feature directory.

3. Fill the report template in the configured language: `templates/report.md` for `en`, `templates/report.de.md` for `de` (under `.specify/extensions/ks-kompass/`). Keep it to one page. Write for a head of engineering or managing director who has not read the spec: plain words, no tool jargon.

4. For each required control, state **covered**, **missing** or **not checkable here**, and name the evidence (task, test, file). Never write that the work is compliant, certified, approved or safe. The report describes what was planned and done.

5. If `report.contact` is `false`, remove the section "Independent review" (de: "Unabhängige Einordnung"). Otherwise replace the contact placeholder with `report.link` from the configuration.

6. Save as `ks-kompass-report.md` in the feature directory and tell the user it is meant to be forwarded.
