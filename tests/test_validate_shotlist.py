"""Offline unit tests."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from contextlib import redirect_stdout
from decimal import Decimal
from io import StringIO
import json
import tempfile
import unittest

import validate_shotlist

SAMPLE = Path(__file__).resolve().parents[1] / "examples/sample_timeline.json"


class ShotlistTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(SAMPLE.read_text(encoding="utf-8"), parse_float=Decimal)

    def test_sample_passes_strict(self):
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(validate_shotlist.main([str(SAMPLE), "--strict", "--json"]), 0)
        report = json.loads(output.getvalue())
        self.assertEqual(report["expected_frames"], 240)
        self.assertEqual(report["total_frames"], 240)
        self.assertTrue(report["passed"])

    def test_wrong_frames(self):
        self.data["shots"][0]["frames"] = 49
        report = validate_shotlist.validate(self.data)
        self.assertEqual(report["total_frames"], 241)
        self.assertTrue(any("total frame mismatch" in item for item in report["errors"]))

    def test_gap(self):
        self.data["shots"][1]["start_s"] = Decimal("2.001")
        self.assertTrue(any("gap" in error for error in validate_shotlist.validate(self.data)["errors"]))

    def test_overlap(self):
        self.data["shots"][1]["start_s"] = Decimal("1.999")
        self.assertTrue(any("overlap" in error for error in validate_shotlist.validate(self.data)["errors"]))

    def test_static_and_missing_hook_fail_only_in_strict(self):
        data = json.loads(SAMPLE.read_text(encoding="utf-8"))
        data["shots"][1]["camera_move"] = "static"
        del data["shots"][0]["hook"]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "shots.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with redirect_stdout(StringIO()):
                self.assertEqual(validate_shotlist.main([str(path)]), 0)
            output = StringIO()
            with redirect_stdout(output):
                self.assertEqual(validate_shotlist.main([str(path), "--strict", "--json"]), 1)
        self.assertEqual(len(json.loads(output.getvalue())["warnings"]), 2)
