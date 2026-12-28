"""Run through the documented CLI to verify strict JSON decoding."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASE = (ROOT / "examples" / "combined_board.json").read_text(encoding="utf-8")


class CliJsonKeyTests(unittest.TestCase):
    def run_cli(self, raw):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "synthetic.json"
            path.write_text(raw, encoding="utf-8")
            proc = subprocess.run([sys.executable, "-B", "-m", "character_board", str(path)],
                                  cwd=ROOT, capture_output=True, text=True, check=False)
        self.assertEqual(proc.stderr, "")
        result = json.loads(proc.stdout)
        self.assertIs(result["visual_verified"], False)
        return proc.returncode, result

    def duplicate_blocked(self, raw, key):
        code, result = self.run_cli(raw)
        self.assertEqual(code, 1)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn(f"duplicate JSON key: {key}", result["errors"])

    def test_valid_fixture_unchanged(self):
        code, result = self.run_cli(BASE)
        self.assertEqual(code, 0)
        self.assertEqual(result["status"], "PREFLIGHT_READY")
        self.assertEqual(result["errors"], [])

    def test_conflicting_nested_authorization(self):
        raw = BASE.replace('"authorized": true', '"authorized": false, "authorized": true', 1)
        self.assertNotEqual(raw, BASE)
        self.duplicate_blocked(raw, "authorized")

    def test_conflicting_nested_mask(self):
        raw = BASE.replace('"mask": "none"', '"mask": "white_head_interior", "mask": "none"', 1)
        self.assertNotEqual(raw, BASE)
        self.duplicate_blocked(raw, "mask")

    def test_duplicate_identical_parent_key(self):
        raw = BASE.replace('"schema": 1', '"schema": 1, "schema": 1', 1)
        self.assertNotEqual(raw, BASE)
        self.duplicate_blocked(raw, "schema")

    def test_malformed_json_contract_unchanged(self):
        code, result = self.run_cli('{"schema":')
        self.assertEqual(code, 1)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["errors"], ["invalid input JSON"])


if __name__ == "__main__":
    unittest.main()
