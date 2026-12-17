"""Offline evidence contract tests. No provider, agent or media calls."""
import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from jsonschema import ValidationError

from scripts import validate_evidence as ev

ART = ev.ROOT / "artifacts"
G12 = ART / "ova-bari-g12-verdict/EVIDENCE.json"


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.profile = self.root / "inspector.md"
        self.profile.write_text("---\nname: quality-inspector\nreadonly: true\n---\nInspect")
        profile_patch = patch.object(ev, "INSPECTOR", self.profile)
        profile_patch.start()
        self.addCleanup(profile_patch.stop)
        self.task = self.root / "artifacts/example"
        self.task.mkdir(parents=True)
        (self.task / "BRIEF.md").write_text("1. Timing")
        (self.task / "BRIEF.criteria.json").write_text('["1. Timing"]')
        self.row = dict(criterion="1. Timing", command="printf ok",
                        output_hash=hashlib.sha256(b"ok").hexdigest(), verdict="PASS")
        self.record = dict(task_id="example", seat="quality-inspector", engine="cursor",
                           brief_criteria=1, residual_risk="Timing precision",
                           verdict="PASS", rows=[self.row])

    def simulate(self, raw=b"ok", error=False):
        def fake(args, **kwargs):
            self.assertEqual(args[0], "agent")
            self.assertNotIn("--resume", args)
            run, = (self.task / "logs").glob("qi-*")
            if raw is not None:
                (run / "1.log").write_bytes(raw)
            output = json.dumps(dict(is_error=error, result=json.dumps(self.record)))
            return subprocess.CompletedProcess(args, 0, output)

        with patch.object(ev, "ROOT", self.root), patch.object(ev.subprocess, "run", fake):
            return ev.inspect("example", "mock")

    def test_archives(self):
        ev.validator.check_schema(ev.validator.schema)
        files = [G12, ART / "ova-bari-s01-wrist-thread/EVIDENCE.json",
                 ART / "ova-bari-s01-wrist-thread/G3/EVIDENCE.json"]
        files.extend((ART / "ova-bari-video-finishing").glob("EVIDENCE*.json"))
        self.assertGreaterEqual(len(files), 6)
        for path in files:
            ev.archive(path)

    def test_g12_withheld(self):
        data = ev.read(G12)
        self.assertFalse(data["verified_final_exists"])
        self.assertIn("G12", data["blocking_gates"])
        self.assertEqual(data["verdict"], "UNVERIFIED")
        sign = G12.with_name("SIGN-OFF.md").read_bytes()
        self.assertIn(b"WITHHELD", sign)
        self.assertEqual(data["rows"][0]["output_hash"], hashlib.sha256(sign).hexdigest())

    def test_unverified_cannot_pass(self):
        for value in ("FAIL", "PARTIAL", "UNVERIFIED", "SELF-CHECK"):
            with self.subTest(value=value), self.assertRaises(ValidationError):
                ev.check(dict(self.record, rows=[dict(self.row, verdict=value)]))

    def test_invalid_proof(self):
        for change in (dict(engine="unknown"), dict(seat="studio-director"),
                       dict(verdict_language="SELF-CHECK"), dict(blocking_gates=["G12"]),
                       dict(verified_final_exists=False), dict(unverified_items=["audio"]),
                       dict(rows=[]), dict(rows=[dict(self.row, command="  ")]),
                       dict(rows=[dict(self.row, output_hash="pending")])):
            with self.subTest(change=change), self.assertRaises(ValidationError):
                ev.check(dict(self.record, **change))

    def test_required_fields(self):
        for key in ("engine", "rows", "seat", "task_id", "verdict"):
            with self.assertRaises(ValidationError):
                ev.check({k: v for k, v in self.record.items() if k != key})

    def test_duplicate_keys(self):
        with self.assertRaises(ValueError):
            ev.parse('{"verdict":"FAIL","verdict":"PASS"}')

    def test_duplicate_criteria(self):
        with self.assertRaises(ValueError):
            ev.check(dict(self.record, brief_criteria=2, rows=[self.row, self.row]))

    def test_archive_cannot_authorize(self):
        path = self.task / "EVIDENCE.json"
        path.write_text(json.dumps(self.record))
        path.with_suffix(".md").write_text("PASS")
        with self.assertRaises(ValueError):
            ev.archive(path)

    def test_writable_inspector(self):
        self.profile.write_text("---\nname: quality-inspector\nreadonly: false\n---\nInspect")
        with self.assertRaises(ValueError):
            self.simulate()

    def test_shadow_inspector(self):
        shadow = self.root / ".cursor/agents/quality-inspector.md"
        shadow.parent.mkdir(parents=True)
        shadow.write_text("shadow")
        with self.assertRaises(ValueError):
            self.simulate()

    def test_wrong_task(self):
        self.record["task_id"] = "other"
        with self.assertRaises(ValueError):
            self.simulate()

    def test_missing_criterion_even_if_count_rewritten(self):
        (self.task / "BRIEF.criteria.json").write_text('["1. Timing","2. Audio"]')
        with self.assertRaises(ValueError):
            self.simulate()

    def test_failed_inspector(self):
        with self.assertRaises(ValueError):
            self.simulate(error=True)

    def test_wrong_hash(self):
        with self.assertRaises(ValueError):
            self.simulate(b"other")

    def test_missing_log(self):
        with self.assertRaises(ValueError):
            self.simulate(None)

    def test_non_pass_exit(self):
        self.record["verdict"] = self.row["verdict"] = "UNVERIFIED"
        self.assertEqual(self.simulate(), 1)

    def test_mock_independent_pass_does_not_sign_off(self):
        self.assertEqual(self.simulate(), 0)
        self.assertFalse((self.task / "SIGN-OFF.md").exists())
        self.assertFalse((self.task / "EVIDENCE.json").exists())
