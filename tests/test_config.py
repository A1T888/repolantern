import tempfile
import unittest
from pathlib import Path

from repolantern.scanner import ConfigError, load_config


class ConfigTests(unittest.TestCase):
    def test_missing_default_config_uses_defaults(self):
        with tempfile.TemporaryDirectory() as directory:
            config = load_config(Path(directory))
        self.assertEqual(config.exclude, frozenset())
        self.assertIsNone(config.fail_under)

    def test_valid_config(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".repolantern.toml").write_text(
                'exclude = ["release-automation"]\nfail_under = 85\n', encoding="utf-8"
            )
            config = load_config(root)
        self.assertEqual(config.exclude, frozenset({"release-automation"}))
        self.assertEqual(config.fail_under, 85.0)

    def test_unknown_check_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".repolantern.toml").write_text('exclude = ["imaginary"]\n', encoding="utf-8")
            with self.assertRaises(ConfigError):
                load_config(root)

    def test_unknown_key_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".repolantern.toml").write_text("threshold = 90\n", encoding="utf-8")
            with self.assertRaises(ConfigError):
                load_config(root)

    def test_out_of_range_threshold_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".repolantern.toml").write_text("fail_under = 101\n", encoding="utf-8")
            with self.assertRaises(ConfigError):
                load_config(root)


if __name__ == "__main__":
    unittest.main()
