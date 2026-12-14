# KS Kompass guide

## The problem in three sentences

AI agents now write a large share of the code, but most teams still review every change the same way. That wastes attention on harmless changes and leaves too little for the ones that can cost money, data or trust. The KS Kompass gives each feature two levels, criticality K and AI delegation S, and scales review, tests and sign-off to match.

The compass classifies. It does not check, certify or attest anything.

## Axis K: criticality

K is a property of the result. Ask: what happens if this goes wrong, and can we undo it?

{{levels_k}}

Classify by damage, not by effort. When in doubt, go one level up. It is a one-minute decision, not an assessment.

## Axis S: AI delegation

S is a property of the task. It describes how much autonomy the AI has earned on this type of work in this codebase. The picture is a team lead with a new colleague: first you direct, then you coach, then you support, and only with a proven record you delegate.

{{levels_s}}

Autonomy is earned, not assumed. Lowering S is always allowed. Without machine-readable guardrails (agent rules file, contracts, automated tests, CI checks, secret scanning) the maximum is S2, whatever the K.

## The matrix: what each K requires

Each level includes the requirements of the levels below it.

{{matrix}}

## Guardrails

{{guardrails}}

## Frequent questions

### Why S2 when we are experienced?

S measures the AI's track record on this type of work, not the team's experience. An experienced team without tests, CI or secret scanning still has no machine check that catches an agent's mistakes. Add the guardrails, collect a few reliable results, then raise S.

### May I lower the level?

You may always lower S; it needs no justification. Lowering K is allowed if the damage really is smaller than proposed. Write the reason into the record. A K3 effect that cannot be ruled out stays K3.

### What if we disagree?

Take the higher level for now and write both views into the record under the rationale. The person who signs off decides. Disagreement about K usually means the spec does not yet say who and what is affected; fix the spec first.

### Does this replace a review?

No. The compass decides how deep the review must be and who has to do it. The review itself stays with people and, at K3, with an independent second AI review.

### What does the compass not see?

It reads the spec and the repository. It does not see your contracts with customers, your regulatory duties, runtime settings, branch protection on the server or the actual skills of the reviewers. Controls it cannot see are listed as "not checkable here", never as covered.

## For engineering leadership: reading the report

The one-page report lists, per feature, the level (K and S), each required control as covered, missing or not checkable here, and who accepted a gap. Read it in this order:

1. **Level.** Is K plausible for what the feature touches? Is S at or below the cap?
2. **Missing.** Each missing control needs a task or a named person who accepted the gap.
3. **Not checkable here.** These need a look outside the repository, for example branch protection or a second reviewer.
4. **Pending confirmations.** A record with `Confirmed-by: pending` has not been confirmed by a person yet.

The report classifies and lists. It does not check, certify or attest.
