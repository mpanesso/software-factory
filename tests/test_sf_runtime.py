import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from sf_runtime import GATES, run_gates, validate_policy

class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.root = self.base / "repo"
        self.root.mkdir()
        for args in (["init"], ["-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                                "commit", "--allow-empty", "-m", "base"]):
            subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)
        self.policy = {g: [{"id": "check", "argv": [sys.executable, "-c", "pass"], "timeout": 10}] for g in GATES}
        self.path = self.base / "policy.json"
        self.out = self.base / "evidence"

    def run_policy(self):
        self.path.write_text(json.dumps(self.policy), encoding="utf-8")
        return run_gates(self.root, self.path, self.out)

    def test_success(self):
        self.assertTrue(self.run_policy())
        report = json.loads((self.out / "report.json").read_text())
        self.assertEqual(report["status"], "PASSED")
        self.assertEqual(set(report["gates"]), set(GATES))

    def test_failure_stops(self):
        self.policy["G1"][0]["argv"] = [sys.executable, "-c", "raise SystemExit(7)"]
        self.assertFalse(self.run_policy())
        report = json.loads((self.out / "report.json").read_text())
        self.assertEqual(report["gates"]["G1"]["checks"][0]["exit_code"], 7)
        self.assertNotIn("G2", report["gates"])

    def test_dirty_checkout_blocked(self):
        (self.root / "dirty").write_text("dirty")
        with self.assertRaises(ValueError):
            self.run_policy()

    def test_empty_gate_blocked(self):
        self.policy["G0"] = []
        with self.assertRaises(ValueError):
            validate_policy(self.policy)

    def test_checkout_mutation_blocks(self):
        self.policy["G0"][0]["argv"] = [sys.executable, "-c", "open('dirty','w').close()"]
        self.assertFalse(self.run_policy())

    def test_missing_command_blocks(self):
        self.policy["G0"][0]["argv"] = [str(self.base / "nonexistent")]
        self.assertFalse(self.run_policy())

if __name__ == "__main__":
    unittest.main()
