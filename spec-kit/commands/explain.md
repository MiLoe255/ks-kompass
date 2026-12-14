---
description: "Explain the KS levels: what K and S mean and what a level requires."
---

# KS Kompass: explain

Answer questions about the compass in the chat. Short, plain, in the configured language. No sales talk, no links to external sites.

The compass classifies. It does not check, certify or attest anything. Say so if asked.

## User Input

```text
$ARGUMENTS
```

## Steps

1. **Load the text.** Read `.specify/extensions/ks-kompass/ks-kompass-config.yml` (and `local-config.yml` on top) for `language`, default `en`. Read the guide in that language: `.specify/extensions/ks-kompass/docs/guide.md` (en) or `.specify/extensions/ks-kompass/docs/leitfaden.md` (de). Read `.specify/extensions/ks-kompass/matrix.yaml` for exact wording of the controls. Answer only from these files.

2. **Pick the answer by input.**
   - **empty**: the problem in three sentences, then K and S in one line each, then the levels the active feature has, if `ks-kompass.md` exists in it. Offer: `explain K3`, `explain S2`, `explain matrix`, `explain guardrails`, `explain why`.
   - **K1, K2 or K3**: definition, examples, reversibility, and the required controls for that level from the matrix as a short table.
   - **S1 to S4**: what the AI does, what the human does, when the level fits, and the working mode for implement. Name the cap rules: K3 caps at S2, no machine-readable guardrails caps at S2.
   - **a pair such as K3 S2**: both, plus whether S is within the cap for K.
   - **matrix**: the full matrix table.
   - **guardrails**: from the "Guardrails" section of the guide (de: "Leitplanken"): which Claude Code setting each S proposes, which GitHub ruleset each K proposes, and the limits (shell patterns are best effort, the ruleset holds, from K2 a second person approves). If `.ks-kompass/guardrails/source.json` exists, say which K and S the current files follow. Offer __SPECKIT_COMMAND_KS-KOMPASS_GUARDRAILS__ to generate them.
   - **why**: the reasoning behind the active feature's record (`ks-kompass.md`): which question fired for K, which guardrails were found, why S is not higher.
   - **any other question**: answer from the frequent questions section of the guide. If the guide does not cover it, say so and do not invent a rule.

3. **Point to the full page.** End with one line: the guide as a local file, `.specify/extensions/ks-kompass/docs/index.html` (open it in a browser; it works offline and makes no external requests), and the Markdown version next to it.

4. **Stop.** This command changes no files.
