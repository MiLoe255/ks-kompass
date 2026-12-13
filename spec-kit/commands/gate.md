---
description: "Check plan and tasks against the controls required for the classified level."
---

# KS Kompass: gate

This gate is an instruction to the coding agent, not a lock. Binding enforcement belongs in CI or the merge rules of the repository. Say so if asked.

## User Input

```text
$ARGUMENTS
```

## Steps

0. **Run the record check.** If `python3` is available, run `python3 .specify/extensions/ks-kompass/scripts/ks-check.py specs/<feature>/ks-kompass.md` and use its findings for steps 2 and 3. It checks K, S, the cap, `Confirmed-by` and the hash deterministically. Its exit code 1 means stop. If `python3` is missing, do steps 2 and 3 by hand.

1. **Read the record.** Open `ks-kompass.md` in the active feature directory under `specs/`. If it does not exist, run __SPECKIT_COMMAND_KS-KOMPASS_CLASSIFY__ first and come back.

2. **Check confirmation.** If `Confirmed-by:` is empty or `pending`, stop. Show K and S and ask the user to confirm. Do not start implementing until a person is named. If `Confirmed-for` is set, compute the same hash of `spec.md` now: `python3 .specify/extensions/ks-kompass/scripts/ks-check.py --hash <file>` (without Python: `sha256sum <file> | cut -c1-12`, on macOS `shasum -a 256 <file> | cut -c1-12`). If it differs, the spec changed after confirmation: show what changed in one or two lines, check whether K or S still hold, and ask the person to confirm again; then update `Confirmed-by` and `Confirmed-for`. Do not reconfirm on the person's behalf.

3. **Check delegation.** If the stated S is above the cap for K in `.specify/extensions/ks-kompass/matrix.yaml`, lower it to the cap, tell the user, and update the record.

4. **Check controls.** Read `plan.md` and `tasks.md`. For every control listed in the record (contracts, tests, review, traceability, gate depth, security), decide one of:
   - **covered**: a task or plan section clearly delivers it; cite it
   - **missing**: nothing delivers it
   - **not checkable here**: it depends on people or settings outside the repository (for example who reviews, branch protection)

   A review, spot check or sign-off by a person is always **not checkable here** until the record or the pull request names who did it. A task that schedules it does not make it covered. Never write "all covered" while such an item is open.

5. **Report and act.** Print a short table with the three states. If anything is **missing**, propose the exact tasks to add to `tasks.md` and ask the user whether to add them. Do not proceed to implementation while a required control is missing, unless the user explicitly accepts the gap; record the acceptance with name and reason under `Accepted gaps` in `ks-kompass.md`.

6. **Set the working mode for implement** according to S:
   - **S1**: implement only what is specified, step by step, show every change before moving on
   - **S2**: draft per component, stop for feedback after each component
   - **S3**: implement within the spec, stop at module boundaries and before the final gate
   - **S4**: implement, test and self-review; stop only at the gate

   State the mode in one line, then continue with the command that triggered this hook.
