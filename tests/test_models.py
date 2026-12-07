import unittest

from repolantern.models import ScanReport, grade_for


class ModelTests(unittest.TestCase):
    def test_grade_boundaries(self):
        expected = {95: "A", 90: "A", 89.9: "B", 80: "B", 70: "C", 60: "D", 59.9: "F", 0: "F"}
        for score, grade in expected.items():
            with self.subTest(score=score):
                self.assertEqual(grade_for(score), grade)

    def test_empty_report_has_zero_score(self):
        report = ScanReport("empty", ())
        self.assertEqual(report.score, 0.0)
        self.assertEqual(report.grade, "F")
        self.assertEqual(report.to_dict()["schema_version"], 1)


if __name__ == "__main__":
    unittest.main()
