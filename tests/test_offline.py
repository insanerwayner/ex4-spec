from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
sys.path.insert(0, str(TOOLS))

from common import (  # noqa: E402
    DuplicateKeyError,
    address_value,
    checksum,
    definition_reference_set,
    definition_rows,
    load_data,
    normalized_definitions,
)
from validate import validate_against_schema, validate_definitions, validate_evidence  # noqa: E402


class OfflineSpecTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modules = {load_data(path)["kind"]: load_data(path) for path in sorted((ROOT / "spec").glob("*.yaml"))}

    def test_all_json_compatible_yaml_modules_parse(self):
        modules = [load_data(path) for path in sorted((ROOT / "spec").glob("*.yaml"))]
        self.assertGreaterEqual(len(modules), 13)
        self.assertTrue(all(module["schema_version"] == "1.0" for module in modules))

    def test_duplicate_keys_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.yaml"
            path.write_text('{"a": 1, "a": 2}', encoding="utf-8")
            with self.assertRaises(DuplicateKeyError):
                load_data(path)

    def test_field_level_normalization_and_evidence_join(self):
        rows = definition_rows(self.modules)
        normalized = normalized_definitions(self.modules)
        self.assertEqual(len(normalized), len(rows))
        self.assertIn("memory:ROUTING DIVIDER CODE", definition_reference_set(self.modules))
        structure = next(row for row in normalized if row["id"] == "memory:STRUCTURE")
        self.assertEqual(structure["interpretation"]["status"], "contradicted")
        self.assertFalse(structure["interpretation"]["authoritative"])
        self.assertEqual(structure["interpretation"]["superseded_by"], "routing.layout_code")
        rate = next(row for row in normalized if row["id"] == "effect:TREMOLO:RATE")
        self.assertEqual(rate["evidence_refs"][0]["finding"], "F-0020")

    def test_address_arithmetic_and_checksum(self):
        self.assertEqual(address_value("30 00 00 00"), 0x30 * 128**3)
        self.assertEqual(address_value("00 7F 7F 7F") + 1, address_value("01 00 00 00"))
        rq1_body = [0x30, 0x02, 0x00, 0x06, 0, 0, 0, 0x02]
        dt1_body = [0x30, 0x02, 0x00, 0x06, 0x07, 0x04]
        self.assertEqual(checksum(rq1_body), 0x46)
        self.assertEqual(checksum(dt1_body), 0x3D)
        self.assertEqual((sum(rq1_body) + checksum(rq1_body)) % 128, 0)
        self.assertEqual((sum(dt1_body) + checksum(dt1_body)) % 128, 0)

    def test_synthetic_frame_examples_are_complete(self):
        example = load_data(ROOT / "examples" / "read-frame.json")
        for key in ("rq1", "dt1"):
            frame = [int(part, 16) for part in example[key]["frame"].split()]
            self.assertEqual(frame[0], 0xF0)
            self.assertEqual(frame[-1], 0xF7)
            self.assertTrue(all(byte < 0x80 for byte in frame[1:-1]))
        self.assertEqual(example["rq1"]["checksum"], "46")
        self.assertEqual(example["dt1"]["checksum"], "3D")

    def test_negative_schema_and_semantic_cases(self):
        schema = load_data(ROOT / "schema" / "normalized.schema.json")
        errors = []
        validate_against_schema({"kind": "wrong"}, schema, "bad", errors)
        self.assertTrue(errors)
        bad = {"effects": {"fx_params": {"X": {"A": {"offset": 0, "length": 1}, "B": {"offset": 0, "length": 1}}}}}
        errors = []
        validate_definitions({"effects": bad["effects"]}, errors)
        self.assertTrue(any("duplicate offset" in error for error in errors))

    def test_evidence_and_condition_references(self):
        errors = []
        validate_evidence(self.modules, errors)
        self.assertEqual(errors, [])
        self.assertEqual(load_data(ROOT / "research" / "unknowns.yaml")["items"][-1]["id"], "U-PERSIST-001")

    def test_validation_command(self):
        result = subprocess.run([sys.executable, "-S", str(TOOLS / "validate.py")], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("not claimed", result.stdout)

    def test_generation_is_deterministic_across_processes(self):
        first = subprocess.run([sys.executable, "-S", str(TOOLS / "generate.py"), "json"], cwd=ROOT, text=True, capture_output=True, check=True)
        second = subprocess.run([sys.executable, "-S", str(TOOLS / "generate.py"), "json"], cwd=ROOT, text=True, capture_output=True, check=True)
        self.assertEqual(first.stdout, second.stdout)
        data = json.loads(first.stdout)
        self.assertEqual(data["kind"], "developer-mapping")
        self.assertEqual(len(data["definitions"]), len(definition_rows(self.modules)))
        self.assertIn("evidence", data)
        self.assertIn("qualification_summary", data)
        schema_errors = []
        validate_against_schema(data, load_data(ROOT / "schema" / "normalized.schema.json"), "generated", schema_errors)
        self.assertEqual(schema_errors, [])

    def test_generation_check_command(self):
        result = subprocess.run([sys.executable, "-S", str(TOOLS / "generate.py"), "check"], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
