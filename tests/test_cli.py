import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from repolantern.cli import main
from tests.helpers import make_complete_repo


class CliTests(unittest.TestCase):
    def test_list_checks(self):
        output = io.StringIO()
        with redirect_stdout(output):
            exit_code = main(["--list-checks"])
        self.assertEqual(exit_code, 0)
        self.assertIn("20 checks; total weight: 100", output.getvalue())

    def test_json_stdout(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_complete_repo(root)
            output = io.StringIO()
            with redirect_stdout(output):
                exit_code = main([str(root), "--format", "json"])
        self.assertEqual(exit_code, 0)
        self.assertEqual(json.loads(output.getvalue())["score"], 100.0)

    def test_output_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_complete_repo(root)
            destination = root / "reports" / "result.md"
            output = io.StringIO()
            with redirect_stdout(output):
                exit_code = main([str(root), "--format", "markdown", "--output", str(destination)])
            self.assertTrue(destination.is_file())
            self.assertIn("# RepoLantern report", destination.read_text(encoding="utf-8"))
        self.assertEqual(exit_code, 0)

    def test_fail_under_returns_one(self):
        with tempfile.TemporaryDirectory() as directory:
            output = io.StringIO()
            errors = io.StringIO()
            with redirect_stdout(output), redirect_stderr(errors):
                exit_code = main([directory, "--no-color", "--fail-under", "90"])
        self.assertEqual(exit_code, 1)
        self.assertIn("below the required 90.0", errors.getvalue())

    def test_invalid_config_returns_two(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".repolantern.toml").write_text('exclude = ["nope"]\n', encoding="utf-8")
            errors = io.StringIO()
            with redirect_stderr(errors):
                exit_code = main([directory])
        self.assertEqual(exit_code, 2)
        self.assertIn("Unknown check", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
