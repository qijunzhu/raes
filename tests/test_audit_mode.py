"""Exercise an installed Audit Mode against the original offline teaching case."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples/synthetic"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f)
    return path


class AuditModeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory(prefix="audit mode ")
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name)
        cls.replay = cls.root / "replay"
        cls.skill = cls.root / "raes"
        for cmd in ((ROOT / "tools/install_skill.py", "--destination", cls.root),
                    (DEMO / "reproduce.py", "--output", cls.replay)):
            subprocess.run([sys.executable, "-B", "-X", "utf8", *cmd], check=True,
                           cwd=cls.root, stdout=subprocess.PIPE)

    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=self.root)
        self.addCleanup(folder.cleanup)
        self.work = Path(folder.name)
        self.inventory = write(self.work / "inventory.json", {
            "materials": {
                "methods": {"state": "available", "evidence": "inputs/eligibility.json"},
                "data": {"state": "available", "evidence": "inputs/papers, all seven reports"},
                "sd": {"state": "partial", "evidence": "Two of three score studies give SDs"},
                "pooled": {"state": "missing", "evidence": "No pooled estimate in this example"},
                "queries": {"state": "unchecked", "evidence": "Search strategy not inspected"},
            },
            "checks": {"eligibility": ["methods", "data"], "sd_only": ["data", "sd"],
                       "pool": ["pooled"], "search": ["queries"]},
        })

    def invoke(self, *args, ok=True):
        command = [sys.executable, "-I", "-B", "-X", "utf8", self.skill / "scripts/audit.py", *args]
        p = subprocess.run(command, cwd=self.work, capture_output=True, encoding="utf-8")
        self.assertEqual(p.returncode, 0 if ok else 1, p.stderr)
        if not ok:
            self.assertFalse(p.stdout)
            return p.stderr
        return json.loads(p.stdout) if p.stdout else None

    def test_discovery_selects_nothing(self):
        report = self.invoke("scope", self.inventory)
        self.assertEqual(report["selected"], [])
        self.assertEqual({k: v["coverage"] for k, v in report["checks"].items()},
                         {"eligibility": "full", "sd_only": "partial", "pool": "unavailable",
                          "search": "unchecked"})
        self.assertEqual(report["inventory_sha256"], digest(self.inventory))

    def test_selected_scope_and_no_automatic_alternative(self):
        for scope in (["sd_only"], ["pool"], ["sd_only", "eligibility"]):
            report = self.invoke("scope", self.inventory, "--only", *scope)
            self.assertEqual(report["selected"], scope)
            self.assertEqual(list(report["checks"]), scope)
            self.assertNotIn("queries", json.dumps(report))
        self.invoke("scope", self.inventory, "--only", "unknown", ok=False)

    def test_unverified_inventory_cannot_pass(self):
        inventory = read(self.inventory)
        del inventory["materials"]["data"]["evidence"]
        self.invoke("scope", write(self.work / "bad.json", inventory), ok=False)

    def test_reconstruct_sd_from_reports_before_comparing_with_simulated_table(self):
        # The initial fictional coding stands in for the published table in this exercise.
        rows = []
        for source in sorted((DEMO / "inputs/papers").glob("*.md")):
            paper = source.read_text(encoding="utf-8")
            if "Version: journal" not in paper:
                continue
            study = re.search(r"Study-ID: (\S+)", paper)[1]
            for n, line in enumerate(paper.splitlines(), 1):
                match = re.match(r"(Treatment|Comparator):.*?; SD = ([^;]+);", line)
                if match:
                    arm, sd = match.groups()
                    record = {"unit": study + "." + arm.lower(), "field": "SD",
                              "source": f"{source.name}:L{n}"}
                    if sd == "not reported":
                        record["gap"] = sd
                    else:
                        record["value"] = float(sd)
                    rows.append(record)
        locked = write(self.work / "reconstruction.json", rows)
        stamp = digest(locked)
        values = []
        for r in read(self.replay / "coded_original.json"):
            if r["ES_Path"] != "means_sd":
                continue
            entry = {"unit": r["Study_ID"] + "." + r["Arm"], "field": "SD", "source": r["Row_UID"]}
            if r["sd"] is None:
                entry["gap"] = "missing in table"
            else:
                entry["value"] = r["sd"]
            values.append(entry)
        table = write(self.work / "table.json", list(reversed(values)))
        report = self.invoke("compare", locked, table, "--locked-sha256", stamp)
        self.assertEqual(report["counts"], {"match": 3, "different": 1, "only_published": 0,
                                            "only_reconstructed": 0, "unresolved": 2})
        changed, = [r for r in report["pairs"] if r["status"] == "different"]
        self.assertEqual(changed["reconstructed"]["unit"], "SYN001.treatment")
        self.assertEqual(changed["reconstructed"]["value"], 10.0)
        self.assertEqual(changed["published"]["value"], 1.58)
        self.assertEqual(digest(locked), stamp)
        self.assertEqual(report["published_sha256"], digest(table))
        self.assertEqual(read(self.replay / "runtime.json")["live_api_calls"], 0)

    def test_correct_blank_is_separate_from_numeric_agreement(self):
        report = DEMO / "inputs/papers/SYN003.md"
        self.assertIn("SD = not reported", report.read_text(encoding="utf-8").splitlines()[10])
        ref = {"unit": "SYN003.treatment", "source": "SYN003.md:L11"}
        expected = [dict(ref, field="sd", gap="not reported"),
                    dict(ref, field="sd_entry_present", value=False)]
        locked = write(self.work / "checks.json", expected)
        stamp = digest(locked)
        row, = [r for r in read(self.replay / "coded_original.json")
                if r["Study_ID"] == "SYN003" and r["Arm"] == "treatment"]
        self.assertIsNone(row["sd"])
        ref["source"] = row["Row_UID"]
        actual = [dict(ref, field="sd", gap="blank in table"),
                  dict(ref, field="sd_entry_present", value=row["sd"] is not None)]
        table = write(self.work / "table.json", actual)
        result = self.invoke("compare", locked, table, "--locked-sha256", stamp)
        self.assertEqual({r["reconstructed"]["field"]: r["status"] for r in result["pairs"]},
                         {"sd": "unresolved", "sd_entry_present": "match"})

    def test_selection_versions_compare_units_and_preserve_inputs(self):
        first, last = read(self.replay / "ft_rule_versions.json")

        def selection(version):
            return [{"unit": rid, "field": "included", "value": True, "source": version["version"]}
                    for rid in version["included"]]

        locked = write(self.work / "new.json", selection(last))
        baseline = write(self.work / "old.json", selection(first))
        target = self.work / "differences.json"
        args = ("compare", locked, baseline, "--locked-sha256", digest(locked), "--output", target)
        self.invoke(*args)
        report = read(target)
        self.assertEqual(report["counts"]["match"], 4)
        extra, = [r for r in report["pairs"] if r["status"] == "only_reconstructed"]
        self.assertEqual(extra["reconstructed"]["unit"], "REC008")
        self.invoke(*args, ok=False)
        self.assertEqual(report, read(target))
        reverse = self.invoke("compare", baseline, locked, "--locked-sha256", digest(baseline))
        self.assertEqual(reverse["counts"]["only_published"], 1)

    def test_bad_lock_stops_before_opening_comparator(self):
        locked = write(self.work / "draft.json", [])
        stamp = digest(locked)
        locked.write_bytes(locked.read_bytes() + b"\n")
        target = self.work / "out.json"
        reason = self.invoke("compare", locked, self.work / "absent.json", "--locked-sha256", stamp,
                             "--output", target, ok=False)
        self.assertIn("locked SHA-256", reason)
        self.assertFalse(target.exists())

    def test_scientific_notation_is_compared_as_decimal_to_integers(self):
        record = {"unit": "arm", "field": "amount", "source": "p. 4", "value": 1e23}
        left = write(self.work / "a.json", [record])
        for i, (value, status) in enumerate([(10**23, "match"), (int(1e23), "different")]):
            right = write(self.work / f"b{i}.json", [dict(record, value=value)])
            report = self.invoke("compare", left, right, "--locked-sha256", digest(left))
            self.assertEqual(report["pairs"][0]["status"], status)

    def test_ambiguous_values_duplicate_rows_and_keys_are_rejected(self):
        record = {"unit": "a", "field": "count", "source": "Table", "value": 1}
        left = write(self.work / "a.json", [record])
        right = write(self.work / "b.json", [dict(record, value=True)])
        args = ("compare", left, right, "--locked-sha256", digest(left))
        self.assertEqual(self.invoke(*args)["counts"]["different"], 1)
        for invalid in ([record, record], [dict(record, gap="absent")], [dict(record, value=None)],
                        [dict(record, value=float("nan"))], [dict(record, source="")]):
            right.write_text(json.dumps(invalid), encoding="utf-8")
            self.invoke(*args, ok=False)
        right.write_text('[{"unit":"1","field":"N","source":"s","value":0,"value":1}]', encoding="utf-8")
        self.invoke(*args, ok=False)
