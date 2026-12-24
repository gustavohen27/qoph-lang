import tempfile
import unittest
from unittest.mock import patch

import blood_adapter


class BloodAdapterTests(unittest.TestCase):
    def test_requires_existing_project(self):
        with self.assertRaises(ValueError):
            blood_adapter.evaluate_blood_project("missing-qoph-project", "app.main", "42", "0.0.22")

    def test_requires_version_pin(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                blood_adapter.evaluate_blood_project(directory, "app.main", "42", "")

    @patch("blood_adapter.shutil.which", return_value=None)
    def test_missing_cli_is_reported_without_installing(self, which):
        with tempfile.TemporaryDirectory() as directory:
            result = blood_adapter.evaluate_blood_project(directory, "app.main", "42", "0.0.22")
        self.assertEqual(result["status"], "tool_missing")
        self.assertEqual(result["steps"], [])
        which.assert_called_once_with("blood")

    @patch("blood_adapter._run")
    @patch("blood_adapter.shutil.which", return_value="/usr/bin/blood")
    def test_rejects_version_mismatch_before_tests(self, which, run):
        run.return_value = {"command": [], "returncode": 0, "stdout": "blood 0.0.23",
            "stderr": "", "duration_ms": 1.0, "timed_out": False}
        with tempfile.TemporaryDirectory() as directory:
            result = blood_adapter.evaluate_blood_project(directory, "app.main", "42", "0.0.22")
        self.assertEqual(result["status"], "version_mismatch")
        self.assertEqual(run.call_count, 1)

    @patch("blood_adapter._run")
    @patch("blood_adapter.shutil.which", return_value="/usr/bin/blood")
    def test_runs_tests_then_entry_and_checks_stdout(self, which, run):
        run.side_effect = [
            {"command": [], "returncode": 0, "stdout": "blood 0.0.22 (#abc)",
             "stderr": "", "duration_ms": 1.0, "timed_out": False},
            {"command": [], "returncode": 0, "stdout": "ok", "stderr": "",
             "duration_ms": 2.0, "timed_out": False},
            {"command": [], "returncode": 0, "stdout": "42\\n", "stderr": "",
             "duration_ms": 3.0, "timed_out": False},
        ]
        with tempfile.TemporaryDirectory() as directory:
            result = blood_adapter.evaluate_blood_project(directory, "app.main", "42", "0.0.22")
        self.assertEqual(result["status"], "success")
        self.assertEqual(len(result["steps"]), 3)
        self.assertEqual(run.call_count, 3)

    @patch("blood_adapter._run")
    @patch("blood_adapter.shutil.which", return_value="/usr/bin/blood")
    def test_does_not_run_entry_when_tests_fail(self, which, run):
        run.side_effect = [
            {"command": [], "returncode": 0, "stdout": "blood 0.0.22",
             "stderr": "", "duration_ms": 1.0, "timed_out": False},
            {"command": [], "returncode": 1, "stdout": "", "stderr": "failed",
             "duration_ms": 2.0, "timed_out": False},
        ]
        with tempfile.TemporaryDirectory() as directory:
            result = blood_adapter.evaluate_blood_project(directory, "app.main", "42", "0.0.22")
        self.assertEqual(result["status"], "tests_failed")
        self.assertEqual(run.call_count, 2)


if __name__ == "__main__":
    unittest.main()
