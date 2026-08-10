import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "checkpoint.py"


class CheckpointTests(unittest.TestCase):
    def run_cli(self, state_dir: Path, *args: str, expected: int = 0):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--state-dir", str(state_dir), *args],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, expected, result.stderr)
        return result

    def test_missing_checkpoint_is_read_only(self):
        with tempfile.TemporaryDirectory() as temp:
            state_dir = Path(temp) / "state"
            result = self.run_cli(state_dir, "get", "--repo", "owner/repo", "--kind", "issues")
            self.assertEqual(json.loads(result.stdout)["checked_at"], None)
            self.assertFalse(state_dir.exists())

    def test_mark_and_get_checkpoint(self):
        with tempfile.TemporaryDirectory() as temp:
            state_dir = Path(temp) / "state"
            timestamp = "2026-08-10T10:20:30+08:00"
            marked = self.run_cli(
                state_dir,
                "mark",
                "--repo",
                "owner/repo",
                "--kind",
                "issues",
                "--at",
                timestamp,
            )
            self.assertEqual(json.loads(marked.stdout)["checked_at"], "2026-08-10T02:20:30Z")
            fetched = self.run_cli(state_dir, "get", "--repo", "owner/repo", "--kind", "issues")
            self.assertEqual(json.loads(fetched.stdout)["checked_at"], "2026-08-10T02:20:30Z")
            self.assertEqual((state_dir / "state.sqlite3").stat().st_mode & 0o777, 0o600)

    def test_rejects_bad_repo_and_naive_time(self):
        with tempfile.TemporaryDirectory() as temp:
            state_dir = Path(temp) / "state"
            self.run_cli(state_dir, "get", "--repo", "not-a-repo", "--kind", "issues", expected=2)
            result = self.run_cli(
                state_dir,
                "mark",
                "--repo",
                "owner/repo",
                "--kind",
                "pulls",
                "--at",
                "2026-08-10T10:20:30",
                expected=1,
            )
            self.assertIn("timezone", result.stderr)

    def test_checkpoint_cannot_move_backward(self):
        with tempfile.TemporaryDirectory() as temp:
            state_dir = Path(temp) / "state"
            common = ("--repo", "owner/repo", "--kind", "issues", "--at")
            self.run_cli(state_dir, "mark", *common, "2026-08-10T10:00:00Z")
            result = self.run_cli(
                state_dir,
                "mark",
                *common,
                "2026-08-10T09:59:59Z",
                expected=1,
            )
            self.assertIn("cannot move backward", result.stderr)


if __name__ == "__main__":
    unittest.main()
