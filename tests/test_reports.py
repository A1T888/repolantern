import json
import tempfile
import unittest
from pathlib import Path

from repolantern.models import ScanReport
from repolantern.reports import render, render_html, render_json, render_markdown, render_terminal
from repolantern.scanner import scan_repository
from tests.helpers import make_complete_repo


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        root = Path(self.temporary_directory.name)
        make_complete_repo(root)
        self.report = scan_repository(root)

    def tearDown(self):
        self.temporary_directory.cleanup()

    def test_json_report_has_stable_schema(self):
        payload = json.loads(render_json(self.report))
        self.assertEqual(payload["schema_version"], 1)
        self.assertEqual(payload["score"], 100.0)
        self.assertEqual(len(payload["checks"]), 20)
        self.assertEqual(payload["summary"]["failed"], 0)

    def test_markdown_report_contains_evidence_and_disclaimer(self):
        rendered = render_markdown(self.report)
        self.assertIn("# RepoLantern report", rendered)
        self.assertIn("`secret-scan`", rendered)
        self.assertIn("not a security certification", rendered)

    def test_terminal_report_contains_category_summary(self):
        rendered = render_terminal(self.report)
        self.assertIn("Category       Score", rendered)
        self.assertIn("Score: 100.0/100 (A)", rendered)
        self.assertNotIn("\x1b[", rendered)

    def test_terminal_colour_is_optional(self):
        rendered = render_terminal(self.report, color=True)
        self.assertIn("\x1b[32m[PASS]", rendered)

    def test_html_escapes_target_and_has_no_remote_assets(self):
        report = ScanReport("<script>alert(1)</script>", self.report.results)
        rendered = render_html(report)
        self.assertIn("&lt;script&gt;", rendered)
        self.assertNotIn("<script>alert(1)</script>", rendered)
        self.assertNotIn("https://", rendered)

    def test_generic_renderer_supports_every_format(self):
        for output_format in ("terminal", "json", "markdown", "html"):
            with self.subTest(output_format=output_format):
                self.assertTrue(render(self.report, output_format))

    def test_unknown_format_is_rejected(self):
        with self.assertRaises(ValueError):
            render(self.report, "xml")


if __name__ == "__main__":
    unittest.main()
