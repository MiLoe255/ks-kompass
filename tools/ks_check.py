#!/usr/bin/env python3
"""KS Kompass record check.

Checks that every KS classification record in a repository is complete and
consistent: valid K and S, S within the cap for K, a named person confirmed it,
and the spec has not changed since confirmation.

It checks the record, not the code. It does not certify or attest anything.

Records it finds:
  specs/<feature>/ks-kompass.md               (Spec Kit, hash of spec.md)
  openspec/changes/<change>/classification.md (OpenSpec, hash of proposal.md)

Usage:
  ks_check.py [--root DIR] [--strict] [--json] [RECORD ...]
  ks_check.py --hash FILE      print the 12-character confirmation hash of FILE
  ks_check.py guardrails [--root DIR] [--out DIR] [--feature NAME] [--lang en|de]
                         [--test-command CMD] [RECORD ...]
                               propose tool settings for the strictest record;
                               writes new files only, prints a diff for changed ones

Exit codes: 0 no errors, 1 errors (or warnings with --strict), 2 usage error.
Standard library only, Python 3.8 or later.
"""
import argparse
import difflib
import hashlib
import json
import pathlib
import re
import sys

VERSION = "0.5.0"

# Cap per K, mirrored from core/matrix.yaml (max_delegation). A test keeps both in sync.
CAP = {"K1": 4, "K2": 3, "K3": 2}
# K3 allows S3 only with complete guardrails and a proven track record.
CONDITIONAL = {("K3", 3)}

PENDING = {"", "pending", "offen", "ausstehend", "-", "n/a", "tbd"}
PLACEHOLDER = re.compile(r"\{[^{}\n]{1,80}\}")
HEX12 = re.compile(r"^[0-9a-f]{12}$")

# Field names in English and German record templates.
FIELDS = {
    "criticality": ("criticality", "kritikalität", "kritikalitaet"),
    "delegation": ("ai delegation", "ki-delegation", "ki delegation", "delegation"),
    "guardrails": ("guardrails found", "gefundene leitplanken", "leitplanken"),
    "confirmed_by": ("confirmed-by", "bestätigt von", "bestaetigt von"),
    "confirmed_for": ("confirmed-for", "bestätigt für", "bestaetigt fuer"),
}


# BEGIN GENERATED GUARDRAILS (scripts/build_docs.py from core/guardrails.yaml and core/matrix*.yaml)
GUARDRAILS = json.loads(r"""{
 "claude_code": {
  "S1": {
   "allow": [],
   "ask": [
    "Edit",
    "Bash"
   ]
  },
  "S2": {
   "allow": [],
   "ask": [
    "Edit",
    "Bash(git add *)",
    "Bash(git commit *)",
    "Bash(git push *)"
   ]
  },
  "S3": {
   "allow": [
    "Edit(*)",
    "Bash(git add *)",
    "Bash(git commit *)"
   ],
   "ask": [
    "Bash(git push *)"
   ]
  },
  "S4": {
   "allow": [
    "Edit(*)",
    "Bash(git add *)",
    "Bash(git commit *)",
    "Bash(git push *)"
   ],
   "ask": []
  },
  "always_deny": [
   "Bash(git push --force*)",
   "Bash(git push * --force*)",
   "Bash(git push -f*)",
   "Bash(git push * -f*)",
   "Bash(git push * main)",
   "Bash(git push * main *)",
   "Bash(git push *:main)",
   "Bash(git push *:main *)",
   "Bash(git push * master)",
   "Bash(git push * master *)",
   "Bash(git push *:master)",
   "Bash(git push *:master *)",
   "Bash(gh pr merge *)"
  ],
  "tests_allowed_from": "S3"
 },
 "github_ruleset": {
  "K1": {
   "require_code_owner_review": false,
   "require_last_push_approval": false,
   "required_approving_review_count": 0,
   "required_review_thread_resolution": false,
   "status_check": false
  },
  "K2": {
   "require_code_owner_review": false,
   "require_last_push_approval": true,
   "required_approving_review_count": 1,
   "required_review_thread_resolution": true,
   "status_check": false
  },
  "K3": {
   "require_code_owner_review": true,
   "require_last_push_approval": true,
   "required_approving_review_count": 1,
   "required_review_thread_resolution": true,
   "status_check": true
  },
  "status_check_context": "ks-kompass"
 },
 "levels": {
  "de": {
   "criticality": {
    "K1": "gering",
    "K2": "standard",
    "K3": "kritisch"
   },
   "delegation": {
    "S1": {
     "ai_role": "Setzt genau um, was spezifiziert ist, Zeile für Zeile.",
     "human_role": "Spezifiziert vollständig, prüft jede Zeile.",
     "label": "anweisen"
    },
    "S2": {
     "ai_role": "Entwirft und arbeitet eng an Rückmeldungen nach.",
     "human_role": "Enge Schleife, prüft jede Komponente.",
     "label": "coachen"
    },
    "S3": {
     "ai_role": "Setzt innerhalb der Spezifikation selbständig um.",
     "human_role": "Prüft an Modulgrenzen und am Gate.",
     "label": "unterstützen"
    },
    "S4": {
     "ai_role": "Arbeitet selbständig in Leitplanken, setzt um, testet und prüft sich selbst.",
     "human_role": "Prüft nur Ergebnis und Gates.",
     "label": "delegieren"
    }
   },
   "review": {
    "K1": "Selbstprüfung der KI plus Stichprobe durch einen Menschen",
    "K2": "eine zweite Person prüft; wer ändert, merged nicht selbst",
    "K3": "eine zweite Person prüft plus unabhängiges KI-Review mit frischem Kontext, ohne die Begründung des ersten Laufs"
   },
   "tests": {
    "K1": "Smoke-Test",
    "K2": "Unit-Tests der Kernlogik",
    "K3": "Unit-, Integrations- und Contract-Tests"
   }
  },
  "en": {
   "criticality": {
    "K1": "low",
    "K2": "standard",
    "K3": "critical"
   },
   "delegation": {
    "S1": {
     "ai_role": "Implements exactly what is specified, line by line.",
     "human_role": "Specifies completely, reviews every line.",
     "label": "direct"
    },
    "S2": {
     "ai_role": "Drafts, iterates closely on feedback.",
     "human_role": "Tight loop, reviews each component.",
     "label": "coach"
    },
    "S3": {
     "ai_role": "Implements independently within the spec.",
     "human_role": "Reviews at module boundaries and at the gate.",
     "label": "support"
    },
    "S4": {
     "ai_role": "Works autonomously within guardrails, implements, tests and self-reviews.",
     "human_role": "Reviews only the result and the gates.",
     "label": "delegate"
    }
   },
   "review": {
    "K1": "AI self-review plus spot check by a human",
    "K2": "second person reviews; the author does not merge their own change",
    "K3": "second person reviews plus an independent AI review with fresh context, without the first run's reasoning"
   },
   "tests": {
    "K1": "smoke test",
    "K2": "unit tests on the core logic",
    "K3": "unit, integration and contract tests"
   }
  }
 },
 "text": {
  "de": {
   "K1": "Pull Request Pflicht, keine Freigabe nötig",
   "K2": "eine Freigabe durch eine andere Person nach dem letzten Push, alle Review-Diskussionen erledigt",
   "K3": "wie K2, dazu Review durch Code Owner und die Record-Prüfung `ks-kompass` als Pflicht-Statusprüfung",
   "S1": "fragt vor jeder Dateiänderung und jedem Shell-Befehl",
   "S2": "fragt vor jeder Dateiänderung, jedem Commit und jedem Push",
   "S3": "ändert Dateien und committet selbst, fragt vor jedem Push",
   "S4": "ändert Dateien, committet und pusht Feature-Zweige selbst",
   "agents_ai": "Was die KI bei {s} tut: {ai_role}",
   "agents_git": "Nie auf den Hauptzweig pushen, nie Force-Push, nie einen Pull Request mergen. Pull Request öffnen; ein Mensch merged.",
   "agents_human": "Was der Mensch tut: {human_role}",
   "agents_levels": "Kritikalität {k} ({k_label}), KI-Delegation {s} ({s_label}). Quelle: {source}.",
   "agents_raise": "Herabstufen von S ist immer erlaubt. Heraufstufen braucht die Bestätigung eines Menschen in der Einstufung.",
   "agents_review": "Bevor eine Änderung bei {k} als fertig gilt: {review}. Tests: {tests}.",
   "agents_title": "KI-Delegation (KS Kompass)",
   "always": "Auf jeder S-Stufe: Kein Force-Push, kein Push auf main oder master, kein Merge von Pull Requests.",
   "files": "Dateien: `claude-settings.json` (in `.claude/settings.json` übernehmen), `github-ruleset.json` (Settings, Rules, Rulesets, New ruleset, Import a ruleset), `agents-block.md` (in `AGENTS.md` einfügen), `github-workflow.yml` (nach `.github/workflows/ks-kompass.yml` kopieren), `source.json` (woraus die Dateien erzeugt wurden).",
   "intro": "Der Kompass kann aus einer bestätigten Einstufung Vorschläge für Werkzeugeinstellungen machen. Er schreibt sie nach `.ks-kompass/guardrails/` und wendet nichts an. Ein Mensch prüft jede Datei und übernimmt sie. Maßgeblich ist die strengste Einstufung im Projekt: Höchstes K, niedrigstes S.",
   "k_always": "Auf jeder K-Stufe: Der Hauptzweig lässt sich weder löschen noch per Force-Push überschreiben.",
   "k_head": "GitHub-Ruleset nach K",
   "limits": "Shell-Muster in Claude Code wirken nach bestem Bemühen: Ein Befehl lässt sich so schreiben, dass ein Muster ihn verfehlt. Die Regel auf GitHub ist die Grenze, die hält. Ab K2 muss eine zweite Person freigeben; wer allein arbeitet, kann dann nicht allein mergen. Genau das ist gewollt. Die Code-Owner-Regel bei K3 braucht eine Datei `CODEOWNERS`; ohne sie wirkt sie nicht.",
   "s_head": "Claude-Code-Einstellungen nach S",
   "title": "Leitplanken"
  },
  "en": {
   "K1": "pull request required, no approval required",
   "K2": "one approval by another person after the last push, all review threads resolved",
   "K3": "as K2, plus code owner review and the `ks-kompass` record check as required status check",
   "S1": "asks before every file change and every shell command",
   "S2": "asks before every file change, commit and push",
   "S3": "changes files and commits alone, asks before every push",
   "S4": "changes files, commits and pushes feature branches alone",
   "agents_ai": "What the AI does at {s}: {ai_role}",
   "agents_git": "Never push to the default branch, never force-push, never merge a pull request. Open a pull request; a person merges it.",
   "agents_human": "What the person does: {human_role}",
   "agents_levels": "Criticality {k} ({k_label}), AI delegation {s} ({s_label}). Source: {source}.",
   "agents_raise": "Lowering S is always allowed. Raising S needs a person's confirmation in the classification record.",
   "agents_review": "Before a change counts as done at {k}: {review}. Tests: {tests}.",
   "agents_title": "AI delegation (KS Kompass)",
   "always": "At every S: no force-push, no push to main or master, no merging pull requests.",
   "files": "Files: `claude-settings.json` (merge into `.claude/settings.json`), `github-ruleset.json` (Settings, Rules, Rulesets, New ruleset, Import a ruleset), `agents-block.md` (paste into `AGENTS.md`), `github-workflow.yml` (copy to `.github/workflows/ks-kompass.yml`), `source.json` (what the files were generated from).",
   "intro": "The compass can turn a confirmed classification into proposed tool settings. It writes them to `.ks-kompass/guardrails/` and applies nothing. A person reviews each file and takes it over. The strictest record in the project decides: highest K, lowest S.",
   "k_always": "At every K: the default branch cannot be deleted or force-pushed.",
   "k_head": "GitHub ruleset by K",
   "limits": "Shell patterns in Claude Code are best effort: a command can be written in ways a pattern does not catch. The ruleset on GitHub is the boundary that holds. At K2 and K3 a second person must approve; a team of one cannot merge alone, which is the point. The code owner rule at K3 needs a `CODEOWNERS` file; without one it has no effect.",
   "s_head": "Claude Code settings by S",
   "title": "Guardrails"
  }
 }
}""")
# END GENERATED GUARDRAILS

GUARDRAILS_DIR = pathlib.Path(".ks-kompass/guardrails")


def short_hash(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()[:12]


def parse_table(text):
    rows = {}
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or set(cells[0]) <= {"-", ":", " "}:
            continue
        key = cells[0].strip("*` ").lower()
        rows.setdefault(key, cells[1].strip("` "))
    out = {}
    for name, aliases in FIELDS.items():
        for alias in aliases:
            if alias in rows:
                out[name] = rows[alias]
                break
    return out


def level(value, prefix):
    m = re.search(r"\b" + prefix + r"\s*([1-4])\b", value or "", re.I)
    return int(m.group(1)) if m else None


def spec_for(record):
    name = "proposal.md" if record.name == "classification.md" else "spec.md"
    return record.parent / name


def check_record(record):
    findings = []

    def add(severity, code, message):
        findings.append({"severity": severity, "code": code, "message": message})

    text = record.read_text(encoding="utf-8", errors="replace")
    f = parse_table(text)

    k = level(f.get("criticality"), "K")
    s = level(f.get("delegation"), "S")
    if k is None or k > 3:
        add("error", "KS001", "Criticality is not K1, K2 or K3")
    if s is None:
        add("error", "KS002", "AI delegation is not S1, S2, S3 or S4")
    if k and k <= 3 and s:
        kk = "K%d" % k
        if (kk, s) in CONDITIONAL:
            add("warning", "KS003", "K3 with S3 needs complete guardrails and a proven track record")
        elif s > CAP[kk]:
            add("error", "KS003", "S%d exceeds the cap S%d for %s" % (s, CAP[kk], kk))

    guard = (f.get("guardrails") or "").strip().lower()
    if s and s > 2 and guard in {"none", "keine", "-", ""}:
        add("error", "KS004", "S%d without machine-readable guardrails; the maximum is S2" % s)

    who = (f.get("confirmed_by") or "").strip()
    if who.lower() in PENDING or PLACEHOLDER.search(who):
        add("error", "KS005", "No person has confirmed K and S (Confirmed-by)")

    spec = spec_for(record)
    conf = (f.get("confirmed_for") or "").strip().lower()
    if not conf or PLACEHOLDER.search(conf):
        add("warning", "KS006", "Confirmed-for is missing; changes to %s after confirmation go unnoticed" % spec.name)
    elif not HEX12.match(conf):
        add("error", "KS006", "Confirmed-for is not a 12-character sha256 prefix")
    elif not spec.exists():
        add("warning", "KS009", "%s not found next to the record; cannot compare the hash" % spec.name)
    elif short_hash(spec) != conf:
        add("error", "KS007", "%s changed after confirmation (%s, now %s); confirm K and S again"
            % (spec.name, conf, short_hash(spec)))

    head = text.split("\n## ", 1)[0]
    left = sorted(set(PLACEHOLDER.findall(head)))
    if left:
        add("warning", "KS008", "Unfilled template fields: " + ", ".join(left[:5]))

    return {"record": str(record), "k": "K%d" % k if k else None, "s": "S%d" % s if s else None,
            "findings": findings}


def discover(root):
    found = sorted(root.glob("specs/*/ks-kompass.md"))
    found += sorted(p for p in root.glob("openspec/changes/*/classification.md")
                    if p.parent.name != "archive")
    return found


def strictest(results):
    """Highest K and lowest S over all records. None if no record has both."""
    ks = [r["k"] for r in results if r["k"]]
    ss = [r["s"] for r in results if r["s"]]
    if not ks or not ss:
        return None
    return max(ks), min(ss)


def check_guardrails(root, results):
    """KS010: generated guardrails no longer match the strictest record."""
    src = root / GUARDRAILS_DIR / "source.json"
    if not src.is_file():
        return []
    try:
        made = json.loads(src.read_text(encoding="utf-8"))
        gk, gs = made["k"], made["s"]
    except (ValueError, KeyError):
        return [{"severity": "error", "code": "KS010", "message": "%s is unreadable" % src}]
    now = strictest(results)
    if now is None or (gk, gs) == now:
        return []
    nk, ns = now
    looser = nk > gk or ns < gs
    return [{"severity": "error" if looser else "warning", "code": "KS010",
             "message": "Guardrails were generated for %s/%s, the strictest record is now %s/%s; "
                        "run ks_check.py guardrails again%s"
                        % (gk, gs, nk, ns, " (current settings are too loose)" if looser else "")}]


def claude_settings(s, test_command=None):
    cc = GUARDRAILS["claude_code"]
    allow = list(cc[s]["allow"])
    if test_command and int(s[1]) >= int(cc["tests_allowed_from"][1]):
        allow.append("Bash(%s *)" % test_command.strip())
    return {"$schema": "https://json.schemastore.org/claude-code-settings.json",
            "permissions": {"allow": allow, "ask": list(cc[s]["ask"]), "deny": list(cc["always_deny"])}}


def github_ruleset(k):
    g = GUARDRAILS["github_ruleset"]
    p = g[k]
    rules = [{"type": "deletion"}, {"type": "non_fast_forward"},
             {"type": "pull_request", "parameters": {
                 "required_approving_review_count": p["required_approving_review_count"],
                 "dismiss_stale_reviews_on_push": p["required_approving_review_count"] > 0,
                 "require_last_push_approval": p["require_last_push_approval"],
                 "require_code_owner_review": p["require_code_owner_review"],
                 "required_review_thread_resolution": p["required_review_thread_resolution"],
                 "allowed_merge_methods": ["merge", "squash", "rebase"]}}]
    if p["status_check"]:
        rules.append({"type": "required_status_checks", "parameters": {
            "strict_required_status_checks_policy": False,
            "required_status_checks": [{"context": g["status_check_context"]}]}})
    return {"name": "KS Kompass %s" % k, "target": "branch", "enforcement": "active",
            "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
            "bypass_actors": [], "rules": rules}


def agents_block(k, s, lang, source):
    t = GUARDRAILS["text"][lang]
    lv = GUARDRAILS["levels"][lang]
    d = lv["delegation"][s]
    v = {"k": k, "s": s, "k_label": lv["criticality"][k], "s_label": d["label"], "source": source,
         "ai_role": d["ai_role"], "human_role": d["human_role"],
         "review": lv["review"][k], "tests": lv["tests"][k]}
    lines = ["<!-- ks-kompass guardrails %s/%s, generated by ks_check %s; edit the classification, not this block -->"
             % (k, s, VERSION), "## " + t["agents_title"], ""]
    for key in ("agents_levels", "agents_ai", "agents_human", "agents_review", "agents_git", "agents_raise"):
        lines.append("- " + t[key].format(**v))
    return "\n".join(lines) + "\n"


def github_workflow():
    ctx = GUARDRAILS["github_ruleset"]["status_check_context"]
    return ("name: KS Kompass\n\non:\n  pull_request:\n\npermissions:\n  contents: read\n\njobs:\n"
            "  %s:\n    # The job name is the status check name the ruleset requires.\n    name: %s\n"
            "    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n"
            "      - uses: MiLoe255/ks-kompass@v%s\n" % (ctx, ctx, VERSION))


def guardrails_main(argv):
    ap = argparse.ArgumentParser(prog="ks_check.py guardrails",
                                 description="Propose tool settings for the strictest KS record. Applies nothing.")
    ap.add_argument("records", nargs="*", type=pathlib.Path)
    ap.add_argument("--root", type=pathlib.Path, default=pathlib.Path("."))
    ap.add_argument("--out", type=pathlib.Path, help="default: <root>/.ks-kompass/guardrails")
    ap.add_argument("--feature", help="use only the record in this feature or change directory")
    ap.add_argument("--lang", choices=("en", "de"), default="en")
    ap.add_argument("--test-command", help="test command the agent may run from S3, e.g. \"npm test\"")
    a = ap.parse_args(argv)

    records = a.records or discover(a.root)
    if a.feature:
        records = [r for r in records if r.parent.name == a.feature]
    missing = [str(r) for r in records if not r.is_file()]
    if missing:
        print("not found: " + ", ".join(missing), file=sys.stderr)
        return 2
    if not records:
        print("ks_check: no KS record found; classify first", file=sys.stderr)
        return 1
    results = [check_record(r) for r in records]
    bad = [(r["record"], x) for r in results for x in r["findings"] if x["severity"] == "error"]
    if bad:
        for rec, x in bad:
            print("FAIL %s  %s %s" % (rec, x["code"], x["message"]), file=sys.stderr)
        print("ks_check: guardrails need complete, confirmed records; nothing written", file=sys.stderr)
        return 1
    k, s = strictest(results)
    # The record with the highest K is within its cap, so the lowest S is too.
    source = ", ".join(sorted(pathlib.Path(r["record"]).as_posix() for r in results))
    out = a.out or a.root / GUARDRAILS_DIR
    files = {
        "claude-settings.json": json.dumps(claude_settings(s, a.test_command), indent=2) + "\n",
        "github-ruleset.json": json.dumps(github_ruleset(k), indent=2) + "\n",
        "agents-block.md": agents_block(k, s, a.lang, source),
        "github-workflow.yml": github_workflow(),
        "source.json": json.dumps({"generator": "ks_check " + VERSION, "k": k, "s": s,
                                   "records": [{"record": pathlib.Path(r["record"]).as_posix(), "k": r["k"],
                                                "s": r["s"]} for r in results]}, indent=2) + "\n",
    }
    out.mkdir(parents=True, exist_ok=True)
    changed = 0
    print("ks_check %s guardrails for %s/%s from %d record(s) -> %s" % (VERSION, k, s, len(results), out))
    for name, content in files.items():
        path = out / name
        if not path.exists():
            path.write_text(content, encoding="utf-8")
            print("  new        %s" % name)
        elif path.read_text(encoding="utf-8") == content:
            print("  unchanged  %s" % name)
        else:
            changed += 1
            print("  differs    %s (kept; proposed version below)" % name)
            sys.stdout.writelines(difflib.unified_diff(
                path.read_text(encoding="utf-8").splitlines(True), content.splitlines(True),
                "current/" + name, "proposed/" + name))
    if changed:
        print("ks_check: %d file(s) differ. Review the diff, then delete the old file and run again to take it over."
              % changed)
    print("Nothing was applied. A person reviews these files and takes them over.")
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["guardrails"]:
        return guardrails_main(argv[1:])
    ap = argparse.ArgumentParser(description="Check KS Kompass classification records.")
    ap.add_argument("records", nargs="*", type=pathlib.Path)
    ap.add_argument("--root", type=pathlib.Path, default=pathlib.Path("."))
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--hash", metavar="FILE", type=pathlib.Path, help="print the confirmation hash of FILE")
    ap.add_argument("--version", action="version", version="ks_check " + VERSION)
    a = ap.parse_args(argv)

    if a.hash:
        if not a.hash.is_file():
            print("not a file: %s" % a.hash, file=sys.stderr)
            return 2
        print(short_hash(a.hash))
        return 0

    records = a.records or discover(a.root)
    missing = [str(r) for r in records if not r.is_file()]
    if missing:
        print("not found: " + ", ".join(missing), file=sys.stderr)
        return 2
    results = [check_record(r) for r in records]
    if not a.records:
        extra = check_guardrails(a.root, results)
        if extra:
            results.append({"record": str(a.root / GUARDRAILS_DIR / "source.json"), "k": None, "s": None,
                            "findings": extra})
    errors = sum(1 for r in results for x in r["findings"] if x["severity"] == "error")
    warnings = sum(1 for r in results for x in r["findings"] if x["severity"] == "warning")
    failed = errors > 0 or (a.strict and warnings > 0)

    if a.json:
        print(json.dumps({"version": VERSION, "records": results, "errors": errors,
                          "warnings": warnings, "passed": not failed}, indent=2))
    else:
        if not results:
            print("ks_check: no KS records found under %s" % a.root.resolve())
        for r in results:
            state = "ok" if not r["findings"] else ("FAIL" if any(
                x["severity"] == "error" for x in r["findings"]) else "warn")
            print("%-4s %s  %s/%s" % (state, r["record"], r["k"] or "?", r["s"] or "?"))
            for x in r["findings"]:
                print("     %s %s %s" % (x["severity"], x["code"], x["message"]))
        print("ks_check %s: %d record(s), %d error(s), %d warning(s). Checks the record, not the code."
              % (VERSION, len(results), errors, warnings))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
