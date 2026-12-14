# Changelog

## 0.5.0 (unreleased)

- Guardrails: `ks_check.py guardrails` proposes Claude Code permissions by S, a GitHub ruleset for the default branch by K, an `AGENTS.md` block and a workflow for the record check, generated from the strictest confirmed record (highest K, lowest S). It writes new files only, prints a diff for changed ones and applies nothing. Options `--feature`, `--lang`, `--test-command`.
- Spec Kit: new command `speckit.ks-kompass.guardrails`, offered after `plan`; `explain guardrails`.
- Record check: KS010 when the generated guardrails no longer match the strictest record (error if the files are looser than required).
- Guardrail content lives in `core/guardrails.yaml`; `scripts/build_docs.py` generates the data block in `ks_check.py` (which stays standard library only) and the guide section "Guardrails" / "Leitplanken".
- CI example in the README names the job `ks-kompass`, the status check name the K3 ruleset requires.

## 0.4.0 (2026-12-14)

- Record check `ks_check.py` (standard library only): validates K, S, the cap per K, guardrails above S2, a named confirmation and the spec hash, with stable finding codes KS001 to KS009, JSON output and exit codes for CI. Shipped in the Spec Kit package as `scripts/ks-check.py`; the gate runs it first and the hash is computed with it instead of `sha256sum`/`shasum`.
- GitHub Action (`uses: MiLoe255/ks-kompass@v0.4.0`) to make the record a required status check, for Spec Kit and OpenSpec. Closes the gap that OpenSpec only checks whether `classification.md` exists.
- Classify and the OpenSpec classification artifact keep the table field names unchanged in German records.
- CI for this repository: unit tests, docs check, package contents, install into a fresh Spec Kit project, the action on itself.
- SECURITY.md.
- Contact link in the report points to https://prostructive.de/ks-kompass.

## 0.3.0 (not released separately)

- Confirmation is bound to the spec: the record stores the first 12 characters of the SHA-256 of `spec.md` (Spec Kit) or `proposal.md` (OpenSpec) at confirmation. Gate and the OpenSpec confirm action ask for a new confirmation when the file changed since. Idea taken from the sizing extension's approval hashes.
- README: origin section.

## 0.2.1 (not released separately)

- Gate: reviews, spot checks and sign-offs by people count as "not checkable here" until someone is named; the gate no longer reports "all covered" while one is open. Found in a trial run on macOS.

## 0.2.0 (not released separately)

- Explanations from one source: `core/guide.en.md`, `core/guide.de.md` and `core/matrix.de.yaml` generate `docs/guide.md`, `docs/leitfaden.md` and `docs/index.html` (single local page, no external requests, colored K×S grid and level picker with cap warning) via `scripts/build_docs.py`.
- Spec Kit: new command `speckit.ks-kompass.explain`; classify gives a five-line introduction on first use, three lines on what the levels mean, and a rule for disagreement; the record gets a "What this means" section. The package ships `docs/`.
- OpenSpec: preset context explains S modes, caps and frequent questions; classification gets "What this means" and rules for questions and disagreement.

## 0.1.1 (not released separately)

- Calibrated criticality questions q1 and q2 after a trial run against a repository with human-confirmed levels: "access rights" and "external side effects" escalated two of three features to K3 that the team had confirmed as K1 and K2. q1 now covers changes to authentication or authorization logic itself, q2 only irreversible damage to data or money.

## 0.1.0 (not released separately)

- Core matrix and classification questions (en, de)
- Spec Kit extension: classify, gate, report
- OpenSpec preset and `ks-gated` schema built from spec-driven 2.4.1
