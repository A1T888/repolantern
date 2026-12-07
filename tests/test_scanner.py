import tempfile
import unittest
from pathlib import Path

from repolantern.checks import CHECKS
from repolantern.scanner import ScanConfig, scan_repository
from tests.helpers import make_complete_repo, write


class ScannerTests(unittest.TestCase):
    def test_registry_has_unique_ids_and_full_weight(self):
        self.assertEqual(len(CHECKS), 20)
        self.assertEqual(len({check.id for check in CHECKS}), len(CHECKS))
        self.assertEqual(sum(check.weight for check in CHECKS), 100)

    def test_complete_repository_earns_full_score(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_complete_repo(root)
            report = scan_repository(root)
        self.assertEqual(report.score, 100.0)
        self.assertEqual(report.passed_count, 20)
        self.assertEqual(report.failed_count, 0)

    def test_empty_repository_only_passes_secret_scan(self):
        with tempfile.TemporaryDirectory() as directory:
            report = scan_repository(directory)
        self.assertEqual(report.score, 8.0)
        self.assertEqual(report.passed_count, 1)
        self.assertEqual(report.failed_count, 19)
        self.assertEqual(report.results[0].check.id, "readme")

    def test_short_readme_does_not_pass(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write(root, "README.md", "# Tiny\n")
            report = scan_repository(root)
        result = next(item for item in report.results if item.check.id == "readme")
        self.assertEqual(result.status.value, "fail")
        self.assertIn("only", result.evidence.detail)

    def test_secret_scan_reports_location_without_value(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            token = "ghp_" + "A" * 36
            write(root, "config.txt", f"credential={token}\n")
            report = scan_repository(root)
            result = next(item for item in report.results if item.check.id == "secret-scan")
            self.assertEqual(result.status.value, "fail")
            self.assertIn("config.txt:1", result.evidence.detail)
            self.assertNotIn(token, result.evidence.detail)

    def test_secret_scan_ignores_binary_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            payload = b"\x00" + ("ghp_" + "A" * 36).encode()
            (root / "credential.txt").write_bytes(payload)
            report = scan_repository(root)
            result = next(item for item in report.results if item.check.id == "secret-scan")
            self.assertEqual(result.status.value, "pass")

    def test_exclusions_normalise_remaining_weight(self):
        with tempfile.TemporaryDirectory() as directory:
            report = scan_repository(directory, ScanConfig(exclude=frozenset({"secret-scan"})))
        self.assertEqual(report.score, 0.0)
        self.assertEqual(report.possible_weight, 92)
        self.assertEqual(report.excluded, ("secret-scan",))

    def test_generated_package_metadata_is_ignored(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            token = "ghp_" + "B" * 36
            write(root, "example.egg-info/PKG-INFO", f"credential={token}\n")
            report = scan_repository(root)
            result = next(item for item in report.results if item.check.id == "secret-scan")
            self.assertEqual(result.status.value, "pass")

    def test_missing_directory_is_rejected(self):
        with self.assertRaises(ValueError):
            scan_repository("/path/that/does/not/exist")


if __name__ == "__main__":
    unittest.main()
