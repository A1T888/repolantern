"""Test fixtures that model a complete repository without network access."""

from pathlib import Path


def write(root: Path, relative_path: str, content: str = "placeholder\n") -> None:
    path = root / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def make_complete_repo(root: Path) -> None:
    """Create every signal required by the built-in check registry."""

    write(
        root,
        "README.md",
        """# Example project

This is a deliberately complete example repository used to verify the scanner.
It contains enough explanatory text to represent a substantive project overview,
including the problem, audience, and the value provided to its contributors.

## Installation

Install the package with your standard package manager.

## Usage

Run the command and inspect the generated output.
""",
    )
    write(root, "LICENSE", "MIT License\n")
    write(root, "CONTRIBUTING.md", "# Contributing\n\nRun the tests before opening a pull request.\n")
    write(root, "CODE_OF_CONDUCT.md", "# Code of conduct\n\nBe constructive and respectful.\n")
    write(root, "SECURITY.md", "# Security\n\nReport vulnerabilities privately.\n")
    write(root, "ROADMAP.md", "# Roadmap\n\n- Improve the project.\n")
    write(root, "CHANGELOG.md", "# Changelog\n\n## 0.1.0\n\n- Initial release.\n")
    write(root, ".gitignore", "__pycache__/\n")
    write(root, ".editorconfig", "root = true\n")
    write(root, "Makefile", "test:\n\tpython -m unittest discover\n")
    write(root, "pyproject.toml", "[project]\nname = 'example'\nversion = '0.1.0'\n")
    write(root, "docs/guide.md", "# Guide\n\nDetailed project guidance.\n")
    write(root, ".github/ISSUE_TEMPLATE/bug.yml", "name: Bug report\ndescription: Report a bug\n")
    write(root, ".github/PULL_REQUEST_TEMPLATE.md", "## Summary\n\n## Verification\n")
    write(root, ".github/dependabot.yml", "version: 2\nupdates: []\n")
    write(
        root,
        ".github/workflows/ci.yml",
        "on: [push]\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - run: python -m unittest\n",
    )
    write(
        root,
        ".github/workflows/release.yml",
        "on:\n  release:\n    types: [published]\njobs:\n  release:\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo release\n",
    )
    write(root, "tests/test_example.py", "def test_example():\n    assert True\n")
