# KS Kompass

**Scale review depth to what is at stake.** KS Kompass classifies every feature by **criticality** (K1 to K3: damage if it goes wrong) and **AI delegation** (S1 to S4: autonomy the AI has earned on this type of work). The level decides which contracts, tests, reviews and sign-offs the plan must contain before the agent writes code.

Uniform gates make teams choose between rubber-stamping and red tape. A docs fix does not need the same ceremony as a password reset. KS Kompass makes that difference explicit, writes it down next to the spec, and gives leadership a one-page report they can read without opening the repository.

Available for **GitHub Spec Kit** (extension) and **OpenSpec** (preset with the `ks-gated` schema).

![KS Kompass in 30 seconds: classify, gate, red check after a spec change, green after confirming again](docs/media/ks-kompass-demo.gif)

> The compass classifies. It does not check, certify or attest anything. Gates in Spec Kit and OpenSpec are instructions the coding agent follows, not locks. Binding enforcement belongs in CI and merge rules; the included GitHub Action enforces the record (see [Enforce in CI](#enforce-in-ci)).

## The matrix

| | K1 low | K2 standard | K3 critical |
|---|---|---|---|
| Maximum AI delegation | S4 | S3 | S2 (S3 only with complete guardrails and a proven track record) |
| Contracts | optional | at every module boundary touched | always: interface, data, error behaviour |
| Tests | smoke | unit tests on core logic | unit, integration, contract |
| Review | AI self-review plus spot check | second person, no self-merge | second person plus independent AI review with fresh context |
| Traceability | intent to code | requirement to spec to PR | full two-way chain incl. test to requirement |
| Gate depth | one-click self-check | standard checklist | full checklist plus named sign-off |
| Security | secret scan | plus access-rule and authentication checks | plus dynamic testing, OWASP, encryption |

Without machine-readable guardrails (agent rules file, automated tests, CI checks, secret scanning) the maximum delegation is **S2** for every K. When in doubt, go one level up. Full definitions: [`core/matrix.yaml`](core/matrix.yaml), questions: [`core/questions.yaml`](core/questions.yaml), example: [`docs/examples/walkthrough.md`](docs/examples/walkthrough.md).

## Explanations

What K and S mean, what each level requires and answers to frequent questions:

- [`docs/guide.md`](docs/guide.md) (English), [`docs/leitfaden.md`](docs/leitfaden.md) (Deutsch)
- `docs/index.html`: the same as one local page with a level picker. Open it in a browser; it works offline and makes no external requests. The Spec Kit package installs it under `.specify/extensions/ks-kompass/docs/`.
- In the agent: `speckit.ks-kompass.explain` (empty, `K3`, `S2`, `K3 S2`, `matrix` or `why`).

All three are generated from `core/guide.*.md` and the matrix by `scripts/build_docs.py`.

## Spec Kit

Requires Spec Kit 1.0 or later. Each release attaches the package twice: `ks-kompass-<version>.zip` and `ks-kompass.zip` for the stable link below.

```bash
specify extension add ks-kompass --from https://github.com/MiLoe255/ks-kompass/releases/latest/download/ks-kompass.zip
```

| Hook | Command | Mandatory | What it does |
|---|---|---|---|
| `before_plan` | `speckit.ks-kompass.classify` | yes | proposes K and S, asks you to confirm, writes `specs/<feature>/ks-kompass.md` |
| `after_plan` | `speckit.ks-kompass.guardrails` | offered | proposes tool settings that enforce the confirmed K and S (see Guardrails); applies nothing |
| `before_implement` | `speckit.ks-kompass.gate` | yes | checks plan and tasks against the required controls, proposes missing tasks, sets the working mode for the agent |
| `after_implement` | `speckit.ks-kompass.report` | offered | writes `ks-kompass-report.md`, one page for leadership |
| none | `speckit.ks-kompass.explain` | on request | explains K, S and the matrix in the chat; changes no files |

Configuration: `.specify/extensions/ks-kompass/ks-kompass-config.yml` (`language: en|de`, `report.enabled`, `report.contact`, `report.link`).

## OpenSpec

Requires OpenSpec 2.x (presets).

```bash
openspec preset add ks-gated https://github.com/MiLoe255/ks-kompass
```

New changes then use the `ks-gated` schema: `spec-driven` plus a `classification` artifact that `tasks` and `apply` require. Apply stays blocked until `classification.md` exists; a lifecycle action asks for a named confirmation before implementing, and another offers the leadership report afterwards.

Note: OpenSpec marks an artifact done as soon as its file exists. If `tasks.md` was written before `classification.md`, regenerate the tasks after classifying so the required controls become tracked tasks. A `Confirmed-by: pending` record does not block the CLI; the lifecycle action asks the agent to wait for a named person, and the CI check below blocks the merge.

OpenSpec 1.x: copy `schemas/ks-gated/` into `openspec/schemas/` and set `schema: ks-gated` in `openspec/config.yaml`.

## Guardrails

From 0.5.0 the compass turns the confirmed classification into proposed tool settings. It writes them to `.ks-kompass/guardrails/`, never overwrites an existing file (it prints a diff instead) and applies nothing. The strictest record in the repository decides: highest K, lowest S.

```bash
# Spec Kit: offered after plan, or run speckit.ks-kompass.guardrails
python3 .specify/extensions/ks-kompass/scripts/ks-check.py guardrails --lang en --test-command "npm test"
# OpenSpec or any repository: the script needs only Python 3.8
curl -sLO https://raw.githubusercontent.com/MiLoe255/ks-kompass/v0.5.0/tools/ks_check.py
python3 ks_check.py guardrails --root .
```

| File | Follows | What a person does with it |
|---|---|---|
| `claude-settings.json` | S | merge `permissions` into `.claude/settings.json`: S1 asks before every edit and shell command, S2 before every edit, commit and push, S3 before every push, S4 pushes feature branches alone. At every S: no force-push, no push to main or master, no `gh pr merge` |
| `github-ruleset.json` | K | import under Settings, Rules, Rulesets, New ruleset, Import a ruleset: K1 pull request required, K2 one approval by another person after the last push, K3 also code owners and the `ks-kompass` status check. Deletion and force-push of the default branch are blocked at every K |
| `github-workflow.yml` | K3 | copy to `.github/workflows/ks-kompass.yml` before importing a K3 ruleset; its job name is the required status check |
| `agents-block.md` | K and S | paste into `AGENTS.md` for Copilot, Codex and other agents that read it |
| `source.json` | | which records and levels the files were generated from; the record check reports KS010 when they no longer match |

Shell patterns in Claude Code are best effort: a command can be written in ways a pattern does not catch. The GitHub ruleset is the boundary that holds. From K2 a second person must approve, so a team of one cannot merge alone; that is the point. The code owner rule needs a `CODEOWNERS` file.

## Enforce in CI

The hooks and lifecycle actions instruct the coding agent; they do not lock anything. To make the record binding, run the record check as a required status check. It needs only Python 3.8 and reads `specs/*/ks-kompass.md` and `openspec/changes/*/classification.md`.

```yaml
# .github/workflows/ks-kompass.yml
name: KS Kompass
on: pull_request
jobs:
  ks-kompass:
    name: ks-kompass
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: MiLoe255/ks-kompass@v0.5.0
```

It fails when K or S is missing, S exceeds the cap for K, S is above S2 without guardrails, no person is named under `Confirmed-by`, or `spec.md`/`proposal.md` changed after confirmation. Set `with: strict: "true"` to fail on warnings too. Locally: `python3 .specify/extensions/ks-kompass/scripts/ks-check.py` (Spec Kit) or `python3 tools/ks_check.py --root <repo>` from a checkout of this repository. It checks the record, not the code.

| Code | Severity | Meaning |
|---|---|---|
| KS001, KS002 | error | K or S missing or invalid |
| KS003 | error (K3/S3: warning) | S above the cap for K |
| KS004 | error | S3 or S4 without machine-readable guardrails |
| KS005 | error | no person confirmed K and S |
| KS006 | warning (malformed: error) | no confirmation hash |
| KS007 | error | spec changed after confirmation |
| KS008, KS009 | warning | template fields left open, spec file not found |
| KS010 | error (stricter files: warning) | generated guardrails no longer match the strictest record |

## Origin

The KS Kompass is the open core of PROSTRUCTIVE® Adaptive AI-SDLC 2.0, where the autonomy of AI assistants is weighed against the criticality of the result so that decisions follow impact. The criticality axis is derived from functional safety (severity-based levels as in IEC 61508 and ISO 26262). The delegation axis follows leadership by maturity (directing, coaching, supporting, delegating, after Hersey and Blanchard). Coupling the two, so that criticality caps delegation, is the compass's own contribution.

## Maintenance

Maintained in about two hours a week. See [CONTRIBUTING.md](CONTRIBUTING.md). No support commitment, no compatibility promise for every Spec Kit or OpenSpec release. Issues with a reproducible case are welcome. No telemetry: nothing leaves your repository. Spec Kit and OpenSpec have their own settings; OpenSpec collects anonymous usage stats unless you set `OPENSPEC_TELEMETRY=0`.

## Für Entwicklungsleitungen und Geschäftsführungen

Herkunft: abgeleitet aus der Funktionalen Sicherheit, kombiniert mit Führung nach Reifegrad, als offener Kern von PROSTRUCTIVE® Adaptive AI-SDLC 2.0. Erklärung der Stufen auf Deutsch: [`docs/leitfaden.md`](docs/leitfaden.md).

Der KS Kompass stuft jedes Feature nach Kritikalität und KI-Delegation ein und legt fest, welche Prüfungen der Plan enthalten muss. Am Ende steht ein einseitiger Bericht für die Leitung. Was er nicht sehen kann: wie Reviews und Freigaben im Team tatsächlich laufen und ob die Leitplanken in CI durchgesetzt sind. Dafür gibt es die Standortbestimmung „KI-gestützte Entwicklung“: [prostructive.de/ks-kompass](https://prostructive.de/ks-kompass)

## License

Apache-2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE). Author: Michael Löbbecke, PROSTRUCTIVE.
