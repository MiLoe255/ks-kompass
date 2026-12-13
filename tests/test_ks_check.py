"""Tests for tools/ks_check.py. Run: python3 -m unittest discover -s tests"""
import hashlib
import io
import json
import pathlib
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import ks_check  # noqa: E402

TEMPLATE = """# KS classification: demo

| Field | Value |
|---|---|
| Criticality | {k} (critical) |
| AI delegation | {s} (coach) |
| Delegation cap for this K | S2 |
| Guardrails found | {guard} |
| Proposed by | agent |
| Confirmed-by | {who} |
| Confirmed-for | {conf} |
| Date | 2026-12-13 |

## Rationale

- **K:** payments
"""


def record(tmp, k="K3", s="S2", guard="AGENTS.md, CI", who="Jane Doe", conf="auto",
           spec_text="# Spec\n", kind="speckit"):
    if kind == "speckit":
        d = tmp / "specs" / "001-demo"
        name, spec_name = "ks-kompass.md", "spec.md"
    else:
        d = tmp / "openspec" / "changes" / "add-demo"
        name, spec_name = "classification.md", "proposal.md"
    d.mkdir(parents=True, exist_ok=True)
    (d / spec_name).write_text(spec_text)
    if conf == "auto":
        conf = hashlib.sha256(spec_text.encode()).hexdigest()[:12]
    p = d / name
    p.write_text(TEMPLATE.format(k=k, s=s, guard=guard, who=who, conf=conf))
    return p


def codes(result):
    return sorted(x["code"] for x in result["findings"])


class RecordChecks(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.tmp = pathlib.Path(self._t.name)

    def tearDown(self):
        self._t.cleanup()

    def test_clean_record_passes(self):
        self.assertEqual(codes(ks_check.check_record(record(self.tmp))), [])

    def test_openspec_record_hashes_proposal(self):
        self.assertEqual(codes(ks_check.check_record(record(self.tmp, kind="openspec"))), [])

    def test_invalid_levels(self):
        self.assertEqual(codes(ks_check.check_record(record(self.tmp, k="K5", s="S9"))), ["KS001", "KS002"])

    def test_cap_exceeded(self):
        self.assertEqual(codes(ks_check.check_record(record(self.tmp, k="K2", s="S4"))), ["KS003"])

    def test_k3_s3_is_conditional_warning(self):
        r = ks_check.check_record(record(self.tmp, k="K3", s="S3"))
        self.assertEqual([(x["code"], x["severity"]) for x in r["findings"]], [("KS003", "warning")])

    def test_no_guardrails_caps_at_s2(self):
        self.assertEqual(codes(ks_check.check_record(record(self.tmp, k="K1", s="S3", guard="none"))), ["KS004"])

    def test_pending_confirmation(self):
        for who in ("pending", "", "{name, or \"pending\"}", "offen"):
            self.assertIn("KS005", codes(ks_check.check_record(record(self.tmp, who=who))))

    def test_spec_changed_after_confirmation(self):
        p = record(self.tmp)
        (p.parent / "spec.md").write_text("# Spec\nnew requirement\n")
        self.assertEqual(codes(ks_check.check_record(p)), ["KS007"])

    def test_missing_hash_is_warning(self):
        r = ks_check.check_record(record(self.tmp, conf=""))
        self.assertEqual([(x["code"], x["severity"]) for x in r["findings"]], [("KS006", "warning")])

    def test_malformed_hash_is_error(self):
        self.assertEqual(codes(ks_check.check_record(record(self.tmp, conf="xyz"))), ["KS006"])

    def test_german_field_names(self):
        p = record(self.tmp)
        text = (p.read_text().replace("Criticality", "Kritikalität").replace("AI delegation", "KI-Delegation")
                .replace("Confirmed-by", "Bestätigt von").replace("Confirmed-for", "Bestätigt für"))
        p.write_text(text)
        self.assertEqual(codes(ks_check.check_record(p)), [])


class Cli(unittest.TestCase):
    def run_cli(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = ks_check.main(list(args))
        return rc, buf.getvalue()

    def test_discovery_exit_codes_and_json(self):
        with tempfile.TemporaryDirectory() as t:
            tmp = pathlib.Path(t)
            record(tmp)
            rc, out = self.run_cli("--root", t)
            self.assertEqual(rc, 0, out)
            record(tmp, kind="openspec", who="pending")
            rc, out = self.run_cli("--root", t, "--json")
            self.assertEqual(rc, 1)
            data = json.loads(out)
            self.assertEqual(len(data["records"]), 2)
            self.assertFalse(data["passed"])

    def test_strict_fails_on_warning(self):
        with tempfile.TemporaryDirectory() as t:
            record(pathlib.Path(t), conf="")
            self.assertEqual(self.run_cli("--root", t)[0], 0)
            self.assertEqual(self.run_cli("--root", t, "--strict")[0], 1)

    def test_hash_matches_sha256sum_prefix(self):
        with tempfile.TemporaryDirectory() as t:
            f = pathlib.Path(t) / "spec.md"
            f.write_bytes(b"abc\n")
            rc, out = self.run_cli("--hash", str(f))
            self.assertEqual(out.strip(), hashlib.sha256(b"abc\n").hexdigest()[:12])


class MatrixSync(unittest.TestCase):
    def test_caps_match_matrix(self):
        text = (ROOT / "core/matrix.yaml").read_text()
        block = text.split("max_delegation:", 1)[1].split("\n  contracts:", 1)[0]
        for k, cap in ks_check.CAP.items():
            m = re.search(r"\n\s+%s: \"S(\d)" % k, block)
            self.assertIsNotNone(m, k)
            self.assertEqual(int(m.group(1)), cap, k)

    def test_versions_match(self):
        ext = (ROOT / "spec-kit/extension.yml").read_text()
        self.assertIn('version: "%s"' % ks_check.VERSION, ext)


if __name__ == "__main__":
    unittest.main()
