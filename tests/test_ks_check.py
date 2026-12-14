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


ALLOWED = [("K1", s) for s in ("S1", "S2", "S3", "S4")] + [("K2", s) for s in ("S1", "S2", "S3")] + \
          [("K3", s) for s in ("S1", "S2", "S3")]


def feature(tmp, name, k, s, guard="AGENTS.md, CI, tests, secret scan"):
    d = tmp / "specs" / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "spec.md").write_text("# Spec %s\n" % name)
    conf = hashlib.sha256(("# Spec %s\n" % name).encode()).hexdigest()[:12]
    p = d / "ks-kompass.md"
    p.write_text(TEMPLATE.format(k=k, s=s, guard=guard, who="Jane Doe", conf=conf))
    return p


class Guardrails(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.tmp = pathlib.Path(self._t.name)
        self.out = self.tmp / ".ks-kompass" / "guardrails"

    def tearDown(self):
        self._t.cleanup()

    def gen(self, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = ks_check.main(["guardrails", "--root", str(self.tmp)] + list(args))
        return rc, buf.getvalue()

    def check(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = ks_check.main(["--root", str(self.tmp), "--json"])
        return rc, json.loads(buf.getvalue())

    def load(self, name):
        return json.loads((self.out / name).read_text())

    def test_all_allowed_combinations(self):
        for k, s in ALLOWED:
            with self.subTest(k=k, s=s):
                self.tearDown()
                self.setUp()
                feature(self.tmp, "001-a", k, s)
                rc, out = self.gen()
                self.assertEqual(rc, 0, out)
                src = self.load("source.json")
                self.assertEqual((src["k"], src["s"]), (k, s))
                perm = self.load("claude-settings.json")["permissions"]
                self.assertIn("Bash(gh pr merge *)", perm["deny"])
                self.assertIn("Bash(git push * main)", perm["deny"])
                n = int(s[1])
                self.assertEqual("Edit" in perm["ask"], n <= 2)
                self.assertEqual("Edit(*)" in perm["allow"], n >= 3)
                self.assertEqual("Bash(git push *)" in perm["allow"], n == 4)
                rules = {r["type"]: r.get("parameters") for r in self.load("github-ruleset.json")["rules"]}
                self.assertIn("deletion", rules)
                self.assertIn("non_fast_forward", rules)
                pr = rules["pull_request"]
                self.assertEqual(pr["required_approving_review_count"], 0 if k == "K1" else 1)
                self.assertEqual(pr["require_code_owner_review"], k == "K3")
                self.assertEqual("required_status_checks" in rules, k == "K3")
                block = (self.out / "agents-block.md").read_text()
                self.assertIn("%s (" % k, block)
                self.assertIn("never merge a pull request", block)
                self.assertIn("name: ks-kompass", (self.out / "github-workflow.yml").read_text())
                self.assertEqual(self.check()[0], 0)

    def test_strictest_record_decides(self):
        feature(self.tmp, "001-a", "K1", "S4")
        feature(self.tmp, "002-b", "K3", "S2")
        self.assertEqual(self.gen()[0], 0)
        self.assertEqual((self.load("source.json")["k"], self.load("source.json")["s"]), ("K3", "S2"))

    def test_lowest_s_is_capped_by_highest_k(self):
        feature(self.tmp, "001-a", "K1", "S4")
        feature(self.tmp, "002-b", "K2", "S3")
        feature(self.tmp, "003-c", "K3", "S3")
        self.gen()
        self.assertEqual(self.load("source.json")["s"], "S3")
        self.tearDown()
        self.setUp()
        feature(self.tmp, "001-a", "K1", "S4")
        feature(self.tmp, "002-b", "K3", "S2")
        self.gen("--feature", "001-a")
        self.assertEqual(self.load("source.json")["k"], "K1")

    def test_test_command_from_s3(self):
        feature(self.tmp, "001-a", "K2", "S2")
        self.gen("--test-command", "npm test")
        self.assertNotIn("Bash(npm test *)", self.load("claude-settings.json")["permissions"]["allow"])
        self.tearDown()
        self.setUp()
        feature(self.tmp, "001-a", "K2", "S3")
        self.gen("--test-command", "npm test")
        self.assertIn("Bash(npm test *)", self.load("claude-settings.json")["permissions"]["allow"])

    def test_refuses_unconfirmed_records(self):
        record(self.tmp, who="pending")
        rc, _ = self.gen()
        self.assertEqual(rc, 1)
        self.assertFalse(self.out.exists())

    def test_never_overwrites(self):
        feature(self.tmp, "001-a", "K2", "S3")
        self.gen()
        self.out.joinpath("claude-settings.json").write_text("{}\n")
        rc, out = self.gen()
        self.assertEqual(rc, 0)
        self.assertIn("differs", out)
        self.assertIn("+++ proposed/claude-settings.json", out)
        self.assertEqual(self.out.joinpath("claude-settings.json").read_text(), "{}\n")

    def test_german_block(self):
        feature(self.tmp, "001-a", "K3", "S2")
        self.gen("--lang", "de")
        self.assertIn("KI-Delegation", (self.out / "agents-block.md").read_text())

    def test_ks010_stale_guardrails(self):
        feature(self.tmp, "001-a", "K1", "S4")
        self.gen()
        self.assertEqual(self.check()[0], 0)
        feature(self.tmp, "002-b", "K3", "S2")
        rc, data = self.check()
        self.assertEqual(rc, 1)
        found = [x for r in data["records"] for x in r["findings"] if x["code"] == "KS010"]
        self.assertEqual([x["severity"] for x in found], ["error"])

    def test_ks010_stricter_settings_only_warn(self):
        feature(self.tmp, "001-a", "K3", "S2")
        self.gen()
        (self.tmp / "specs" / "001-a" / "ks-kompass.md").unlink()
        feature(self.tmp, "002-b", "K1", "S4")
        rc, data = self.check()
        self.assertEqual(rc, 0)
        found = [x for r in data["records"] for x in r["findings"] if x["code"] == "KS010"]
        self.assertEqual([x["severity"] for x in found], ["warning"])


class MatrixSync(unittest.TestCase):
    def test_caps_match_matrix(self):
        text = (ROOT / "core/matrix.yaml").read_text()
        block = text.split("max_delegation:", 1)[1].split("\n  contracts:", 1)[0]
        for k, cap in ks_check.CAP.items():
            m = re.search(r"\n\s+%s: \"S(\d)" % k, block)
            self.assertIsNotNone(m, k)
            self.assertEqual(int(m.group(1)), cap, k)

    def test_guardrails_block_is_generated(self):
        g = ks_check.GUARDRAILS
        self.assertEqual(sorted(g["claude_code"]), ["S1", "S2", "S3", "S4", "always_deny", "tests_allowed_from"])
        self.assertEqual(sorted(k for k in g["github_ruleset"] if k.startswith("K")), ["K1", "K2", "K3"])
        self.assertIn("guardrails.yaml", (ROOT / "core/guardrails.yaml").name)

    def test_versions_match(self):
        ext = (ROOT / "spec-kit/extension.yml").read_text()
        self.assertIn('version: "%s"' % ks_check.VERSION, ext)


if __name__ == "__main__":
    unittest.main()
