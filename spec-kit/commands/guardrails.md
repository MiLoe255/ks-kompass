---
description: "Propose Claude Code settings, a GitHub ruleset and an AGENTS.md block that enforce the confirmed levels. Applies nothing."
---

# KS Kompass: guardrails

Turn the confirmed classification into proposed tool settings. The compass proposes; a person reviews and applies. Never change `.claude/settings.json`, `AGENTS.md`, `.github/` or any repository setting yourself.

## User Input

```text
$ARGUMENTS
```

## Steps

1. **Load the language.** Read `.specify/extensions/ks-kompass/ks-kompass-config.yml` (and `local-config.yml` on top) for `language`, default `en`.

2. **Generate.** Run from the repository root:
   `python3 .specify/extensions/ks-kompass/scripts/ks-check.py guardrails --lang <language>`
   Add `--feature <feature directory name>` if the user named a single feature. Add `--test-command "<command>"` if the user named the command that runs the tests, or if the project clearly has exactly one (for example `npm test` in `package.json`); ask if unsure. If the script reports FAIL, show the findings, say that guardrails need complete, confirmed records, and stop.

3. **Report.** Show which K and S the files follow and why (strictest record: highest K, lowest S). For each file, one line on what it does, from the "Guardrails" section of `.specify/extensions/ks-kompass/docs/guide.md` (de: `leitfaden.md`, section "Leitplanken"). If the script printed a diff for an existing file, show it and say the old file was kept.

4. **Hand over.** List what the person does, in this order:
   - Merge `permissions` from `.ks-kompass/guardrails/claude-settings.json` into `.claude/settings.json`. Rules from all settings files combine; deny wins over ask, ask wins over allow.
   - Copy `github-workflow.yml` to `.github/workflows/ks-kompass.yml` before importing the ruleset at K3, otherwise the required status check never reports and blocks every merge.
   - Import `github-ruleset.json` on GitHub: Settings, Rules, Rulesets, New ruleset, Import a ruleset. Check the result before saving.
   - Paste `agents-block.md` into `AGENTS.md` (replace an older block of the same kind).
   Say once: shell patterns in Claude Code are best effort; the GitHub ruleset is the boundary that holds. From K2 a second person must approve.

5. **Stop.** Continue with the command that triggered this hook, if any.
