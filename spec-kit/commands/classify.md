---
description: "Classify the current feature by criticality K1-K3 and AI delegation S1-S4."
---

# KS Kompass: classify

The compass classifies. It does not check, certify or attest anything. Say so if asked.

## User Input

```text
$ARGUMENTS
```

## Steps

0. **First use only.** If no `ks-kompass.md` exists anywhere under `specs/`, start with this five-line introduction in the configured language, then continue:
   - The KS Kompass gives this feature two levels before planning.
   - K is criticality: what a defect would cost (K1 low, K2 standard, K3 critical).
   - S is AI delegation: how much autonomy the AI has earned on this type of work (S1 direct to S4 delegate).
   - The level decides review depth, tests and sign-off. You confirm; the agent only proposes.
   - It classifies and checks nothing. More: __SPECKIT_COMMAND_KS-KOMPASS_EXPLAIN__ or `.specify/extensions/ks-kompass/docs/index.html`.

1. **Locate the feature.** Find the active feature directory under `specs/` (the one `/speckit.specify` just created or the user named in the input). Read `spec.md`. If a classification record `ks-kompass.md` already exists there and the user did not ask to reclassify, show it, ask whether it still holds, and stop.

2. **Load the rules.** Read `.specify/extensions/ks-kompass/matrix.yaml` and `.specify/extensions/ks-kompass/questions.yaml`. Read `.specify/extensions/ks-kompass/ks-kompass-config.yml` if it exists, and `local-config.yml` on top of it; default `language` is `en`.

3. **Propose criticality K.** Work through the criticality questions in order, answering each from the spec. Stop at the first rule that fires. Apply the classification rules: damage if it goes wrong, not effort; when in doubt, one level up.

4. **Propose delegation S.** Check the repository for machine-readable guardrails (an agent rules file such as `AGENTS.md` or `CLAUDE.md`, linter or formatter config, automated tests, CI workflow files, secret scanning config). Name what you found. If any of tests, CI or secret scanning is missing, the cap is S2. Then take the lowest of: the guardrail cap, the matrix cap for the proposed K, and your honest estimate of the AI track record on this type of work in this codebase.

5. **Ask, do not decide.** Present K and S with a two-line rationale each and the list of guardrails found. Add three lines on what the levels mean for this feature: what the AI will do and what the person will do at this S, and the strictest control the K requires. Close with: "More: __SPECKIT_COMMAND_KS-KOMPASS_EXPLAIN__ S<n>". Ask the user to confirm or change them. Never confirm K3 or any raise above S2 on your own. If the user disagrees, take their level unless it breaks a cap or lowers K while a K3 effect cannot be ruled out; in that case keep the higher level and write both views under the rationale. If the user is not available, write the record with `Confirmed-by: pending` and tell them the gate will stop at implement.

6. **Write the record.** Fill `.specify/extensions/ks-kompass/templates/classification.md` (or the template override, if the project has one) in the configured language and save it as `ks-kompass.md` in the feature directory. When a person confirms, record the first 12 characters of the SHA-256 of `spec.md` under `Confirmed-for`: `python3 .specify/extensions/ks-kompass/scripts/ks-check.py --hash <file>` (without Python: `sha256sum <file> | cut -c1-12`, on macOS `shasum -a 256 <file> | cut -c1-12`). Keep the field names in the first table column exactly as in the template, also when writing in German; the record check reads them. Copy the required controls for the confirmed K from the matrix verbatim into the record. Fill "What this means" from the matrix and the delegation entry for the confirmed S.

7. **Hand over.** Tell the user in one line which controls `plan` and `tasks` must now contain. Then continue with the command that triggered this hook.
