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

Exit codes: 0 no errors, 1 errors (or warnings with --strict), 2 usage error.
Standard library only, Python 3.8 or later.
"""
import argparse
import hashlib
import json
import pathlib
import re
import sys

VERSION = "0.4.0"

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


def main(argv=None):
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
