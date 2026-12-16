from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "extension/fablize/scripts/goals.py"


class GoalsTests(unittest.TestCase):
    def test_final_goal_requires_evidence_and_verification_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            def run(*args):
                return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=directory,
                                      capture_output=True, text=True, check=False)
            self.assertEqual(run("create", "--brief", "Test", "--goal", "Verify::Run check").returncode, 0)
            self.assertEqual(run("next").returncode, 0)
            missing = run("checkpoint", "--id", "G001", "--status", "complete", "--evidence", "observed")
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn("--verify-cmd", missing.stderr)
            complete = run("checkpoint", "--id", "G001", "--status", "complete", "--evidence", "test fixture",
                           "--verify-cmd", "fixture-only", "--verify-evidence", "fixture-only")
            self.assertEqual(complete.returncode, 0)
            self.assertIn("1/1 complete", run("status").stdout)


    def test_failed_and_blocked_goals_are_not_reported_complete(self):
        for status in ("failed", "blocked"):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as directory:
                def run(*args):
                    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=directory,
                                          capture_output=True, text=True, check=False)
                self.assertEqual(run("create", "--brief", "Test", "--goal", "Work::Do work").returncode, 0)
                self.assertEqual(run("next").returncode, 0)
                result = run("checkpoint", "--id", "G001", "--status", status, "--evidence", "blocked fixture")
                self.assertEqual(result.returncode, 0)
                self.assertNotIn("all stories complete", result.stdout)
                result = run("next")
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("unresolved", result.stderr)

if __name__ == "__main__":
    unittest.main()
