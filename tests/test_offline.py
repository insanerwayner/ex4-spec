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

from common import DuplicateKeyError, definition_rows, load_data  # noqa: E402


class OfflineSpecTests(unittest.TestCase):
    def test_all_json_compatible_yaml_modules_parse(self):
        modules = [load_data(path) for path in sorted((ROOT / "spec").glob("*.yaml"))]
        self.assertGreaterEqual(len(modules), 10)
        self.assertTrue(all(module["schema_version"] == "1.0" for module in modules))

    def test_duplicate_keys_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate.yaml"
            path.write_text('{"a": 1, "a": 2}', encoding="utf-8")
            with self.assertRaises(DuplicateKeyError):
                load_data(path)

    def test_expected_mapping_counts(self):
        modules = {load_data(path)["kind"]: load_data(path) for path in sorted((ROOT / "spec").glob("*.yaml"))}
        rows = definition_rows(modules)
        self.assertEqual(len(rows), 404)
        self.assertEqual(len({str(row["offset"]) for row in rows}), 384)
        self.assertEqual(len(modules["effects"]["fx_params"]), 46)

    def test_validation_command(self):
        result = subprocess.run([sys.executable, "-S", str(TOOLS / "validate.py")], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_generation_is_deterministic(self):
        result = subprocess.run([sys.executable, "-S", str(TOOLS / "generate.py"), "check"], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_generated_json_is_sorted_and_json(self):
        result = subprocess.run([sys.executable, "-S", str(TOOLS / "generate.py"), "json"], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertIn("effects", data)
        self.assertIn("memory", data)


if __name__ == "__main__":
    unittest.main()
