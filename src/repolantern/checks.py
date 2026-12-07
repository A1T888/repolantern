"""The built-in check registry.

Checks are intentionally deterministic and local. Presence is not treated as
proof of quality; each check documents the narrow signal it can verify.
"""

from __future__ import annotations

import re
from pathlib import PurePosixPath

from .models import Check, Evidence
from .repository import Repository

README_FILES = ("README.md", "README.rst", "README.txt", "README")
LICENSE_FILES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "COPYING.md")
MANIFEST_FILES = (
    "Cargo.toml",
    "Package.swift",
    "build.gradle",
    "build.gradle.kts",
    "composer.json",
    "environment.yml",
    "Gemfile",
    "go.mod",
    "package.json",
    "pom.xml",
    "pyproject.toml",
    "requirements.txt",
    "setup.py",
)


def _community_file(repository: Repository, filename: str) -> str | None:
    return repository.first_file((filename, f".github/{filename}", f"docs/{filename}"))


def _readme(repository: Repository) -> Evidence:
    path = repository.first_file(README_FILES)
    if path is None:
        return Evidence(False, "No README found at the repository root.")
    length = len(repository.read_text(path).strip())
    if length < 200:
        return Evidence(False, f"{path} has only {length} characters; add a useful project overview.")
    return Evidence(True, f"{path} provides a substantive project overview ({length} characters).")


def _readme_onboarding(repository: Repository) -> Evidence:
    path = repository.first_file(README_FILES)
    text = repository.read_text(path)
    install = re.search(r"^#{1,6}\s+.*(?:install|quickstart|getting started)", text, re.I | re.M)
    usage = re.search(r"^#{1,6}\s+.*(?:usage|quickstart|getting started|example)", text, re.I | re.M)
    if install and usage:
        return Evidence(True, "README contains both installation and usage guidance.")
    missing = []
    if not install:
        missing.append("installation")
    if not usage:
        missing.append("usage")
    return Evidence(False, f"README needs a clearly labelled {' and '.join(missing)} section.")


def _license(repository: Repository) -> Evidence:
    path = repository.first_file(LICENSE_FILES)
    if path and repository.read_text(path).strip():
        return Evidence(True, f"License terms are declared in {path}.")
    return Evidence(False, "No non-empty LICENSE or COPYING file found.")


def _contributing(repository: Repository) -> Evidence:
    path = _community_file(repository, "CONTRIBUTING.md")
    if path and repository.read_text(path).strip():
        return Evidence(True, f"Contribution guidance is available in {path}.")
    return Evidence(False, "No CONTRIBUTING.md found in a supported community-health location.")


def _code_of_conduct(repository: Repository) -> Evidence:
    path = _community_file(repository, "CODE_OF_CONDUCT.md")
    if path and repository.read_text(path).strip():
        return Evidence(True, f"Community expectations are documented in {path}.")
    return Evidence(False, "No CODE_OF_CONDUCT.md found in a supported community-health location.")


def _issue_templates(repository: Repository) -> Evidence:
    templates = [
        path
        for path in repository.files
        if path.startswith(".github/ISSUE_TEMPLATE/")
        and PurePosixPath(path).name != "config.yml"
        and PurePosixPath(path).suffix.lower() in {".md", ".yml", ".yaml"}
    ]
    if templates:
        return Evidence(True, f"Found {len(templates)} issue template(s) in .github/ISSUE_TEMPLATE.")
    return Evidence(False, "No issue templates found in .github/ISSUE_TEMPLATE.")


def _pull_request_template(repository: Repository) -> Evidence:
    candidates = (
        "PULL_REQUEST_TEMPLATE.md",
        ".github/PULL_REQUEST_TEMPLATE.md",
        "docs/PULL_REQUEST_TEMPLATE.md",
    )
    path = repository.first_file(candidates)
    directory_templates = [
        item
        for item in repository.files
        if item.startswith(".github/PULL_REQUEST_TEMPLATE/") and item.endswith(".md")
    ]
    if path or directory_templates:
        location = path or ".github/PULL_REQUEST_TEMPLATE/"
        return Evidence(True, f"Pull request guidance is provided by {location}.")
    return Evidence(False, "No pull request template found.")


def _security_policy(repository: Repository) -> Evidence:
    path = _community_file(repository, "SECURITY.md")
    if path and repository.read_text(path).strip():
        return Evidence(True, f"Vulnerability reporting guidance is available in {path}.")
    return Evidence(False, "No SECURITY.md found; reporters need a private disclosure route.")


def _tests(repository: Repository) -> Evidence:
    test_files = []
    for path in repository.files:
        name = PurePosixPath(path).name
        if (
            name.startswith("test_")
            or name.endswith(("_test.py", "_test.go", "_test.rb"))
            or ".test." in name
            or ".spec." in name
            or "/src/test/" in f"/{path}"
        ):
            test_files.append(path)
    if test_files:
        return Evidence(True, f"Found {len(test_files)} file(s) following common test naming conventions.")
    return Evidence(False, "No test files detected using common language conventions.")


def _workflow_files(repository: Repository) -> list[str]:
    return [
        path
        for path in repository.files
        if path.startswith(".github/workflows/") and PurePosixPath(path).suffix.lower() in {".yml", ".yaml"}
    ]


def _continuous_integration(repository: Repository) -> Evidence:
    valid = []
    for path in _workflow_files(repository):
        text = repository.read_text(path)
        if re.search(r"^jobs\s*:", text, re.M) and re.search(r"^(?:on|\x22on\x22|'on')\s*:", text, re.M):
            valid.append(path)
    if valid:
        return Evidence(True, f"Found {len(valid)} GitHub Actions workflow(s) with triggers and jobs.")
    return Evidence(False, "No GitHub Actions workflow with both a trigger and jobs was detected.")


def _dependency_manifest(repository: Repository) -> Evidence:
    found = [name for name in MANIFEST_FILES if (repository.root / name).is_file()]
    if found:
        return Evidence(True, f"Dependency or build metadata found: {', '.join(found[:4])}.")
    return Evidence(False, "No recognised dependency or build manifest found at the repository root.")


def _dependency_updates(repository: Repository) -> Evidence:
    path = repository.first_file(
        (
            ".github/dependabot.yml",
            ".github/dependabot.yaml",
            ".github/renovate.json",
            "renovate.json",
            ".renovaterc.json",
        )
    )
    if path:
        return Evidence(True, f"Automated dependency updates are configured in {path}.")
    return Evidence(False, "No Dependabot or Renovate configuration found.")


def _gitignore(repository: Repository) -> Evidence:
    if (repository.root / ".gitignore").is_file():
        return Evidence(True, ".gitignore is present at the repository root.")
    return Evidence(False, "No root .gitignore found.")


SECRET_PATTERNS = (
    ("private key", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,255}|github_pat_[A-Za-z0-9_]{30,255})\b")),
    ("AWS access key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
)


def _secrets(repository: Repository) -> Evidence:
    findings: list[str] = []
    for path, text in repository.iter_text_files():
        for line_number, line in enumerate(text.splitlines(), start=1):
            for label, pattern in SECRET_PATTERNS:
                if pattern.search(line):
                    findings.append(f"{path}:{line_number} ({label})")
    if findings:
        suffix = "" if len(findings) <= 3 else f"; plus {len(findings) - 3} more"
        return Evidence(
            False, f"Potential secret material at {'; '.join(findings[:3])}{suffix}. Values were not copied."
        )
    return Evidence(
        True, "No high-confidence private key or common token patterns detected in scanned text files."
    )


def _changelog(repository: Repository) -> Evidence:
    path = repository.first_file(("CHANGELOG.md", "CHANGELOG.rst", "CHANGELOG", "HISTORY.md"))
    if path and repository.read_text(path).strip():
        return Evidence(True, f"Change history is recorded in {path}.")
    return Evidence(False, "No CHANGELOG file found.")


def _release_automation(repository: Repository) -> Evidence:
    for path in _workflow_files(repository):
        text = repository.read_text(path)
        if re.search(r"release|publish|goreleaser|semantic-release", text, re.I):
            return Evidence(True, f"Release or publishing automation detected in {path}.")
    return Evidence(False, "No release or publishing workflow detected.")


def _editorconfig(repository: Repository) -> Evidence:
    if (repository.root / ".editorconfig").is_file():
        return Evidence(True, "Editor formatting defaults are declared in .editorconfig.")
    return Evidence(False, "No .editorconfig found.")


def _documentation(repository: Repository) -> Evidence:
    documents = [path for path in repository.files if path.startswith("docs/") and path.endswith(".md")]
    if documents:
        return Evidence(True, f"Found {len(documents)} supplementary Markdown document(s) in docs/.")
    return Evidence(False, "No supplementary Markdown documentation found in docs/.")


def _development_setup(repository: Repository) -> Evidence:
    path = repository.first_file(
        ("Makefile", "justfile", "Justfile", "Taskfile.yml", ".devcontainer/devcontainer.json")
    )
    if path:
        return Evidence(True, f"Repeatable development tasks are defined in {path}.")
    return Evidence(False, "No Makefile, justfile, Taskfile, or development container found.")


def _roadmap(repository: Repository) -> Evidence:
    path = repository.first_file(("ROADMAP.md", "docs/ROADMAP.md", ".github/ROADMAP.md"))
    if path and repository.read_text(path).strip():
        return Evidence(True, f"Project direction is documented in {path}.")
    return Evidence(False, "No ROADMAP.md found.")


CHECKS: tuple[Check, ...] = (
    Check(
        "readme",
        "Substantive README",
        "Documentation",
        10,
        "A root README explains the project with more than a placeholder.",
        "Add a clear problem statement, project overview, and next steps.",
        _readme,
    ),
    Check(
        "readme-onboarding",
        "Installation and usage",
        "Documentation",
        6,
        "The README has labelled installation and usage sections.",
        "Add Installation and Usage sections with copyable examples.",
        _readme_onboarding,
    ),
    Check(
        "license",
        "Open-source license",
        "Documentation",
        10,
        "A non-empty license file declares usage terms.",
        "Choose an OSI-approved license and add its full text to LICENSE.",
        _license,
    ),
    Check(
        "contributing",
        "Contribution guide",
        "Community",
        6,
        "Contributors can find development and pull request guidance.",
        "Add CONTRIBUTING.md with setup, test, and review instructions.",
        _contributing,
    ),
    Check(
        "code-of-conduct",
        "Code of conduct",
        "Community",
        4,
        "Expected community behaviour and reporting guidance are documented.",
        "Adopt a code of conduct and maintain a private reporting route.",
        _code_of_conduct,
    ),
    Check(
        "issue-templates",
        "Issue templates",
        "Community",
        4,
        "Structured issue templates help reporters supply useful context.",
        "Add bug and feature templates under .github/ISSUE_TEMPLATE.",
        _issue_templates,
    ),
    Check(
        "pull-request-template",
        "Pull request template",
        "Community",
        3,
        "A pull request template prompts for scope and verification.",
        "Add .github/PULL_REQUEST_TEMPLATE.md with concise review prompts.",
        _pull_request_template,
    ),
    Check(
        "security-policy",
        "Security policy",
        "Security",
        8,
        "A security policy explains private vulnerability reporting.",
        "Add SECURITY.md with supported versions and a private reporting route.",
        _security_policy,
    ),
    Check(
        "tests",
        "Test suite",
        "Engineering",
        8,
        "Files matching common test conventions are present.",
        "Add automated tests for core behaviour and edge cases.",
        _tests,
    ),
    Check(
        "continuous-integration",
        "Continuous integration",
        "Engineering",
        8,
        "A GitHub Actions workflow has both triggers and jobs.",
        "Add CI that installs the project and runs its tests on proposed changes.",
        _continuous_integration,
    ),
    Check(
        "dependency-manifest",
        "Dependency manifest",
        "Engineering",
        4,
        "Build or dependency metadata is present at the repository root.",
        "Declare the project's build system and dependencies in its standard manifest.",
        _dependency_manifest,
    ),
    Check(
        "dependency-updates",
        "Dependency update automation",
        "Security",
        4,
        "Dependabot or Renovate is configured.",
        "Configure automated updates for packages and GitHub Actions.",
        _dependency_updates,
    ),
    Check(
        "gitignore",
        "Ignore rules",
        "Engineering",
        3,
        "A root .gitignore helps keep generated files out of version control.",
        "Add language-appropriate ignore rules for secrets, caches, and build output.",
        _gitignore,
    ),
    Check(
        "secret-scan",
        "No obvious committed secrets",
        "Security",
        8,
        "High-confidence private key and common token patterns are absent from scanned text.",
        "Remove exposed credentials, rotate them, and use a secret manager; history may also need cleaning.",
        _secrets,
    ),
    Check(
        "changelog",
        "Changelog",
        "Releases",
        3,
        "A changelog records user-visible changes.",
        "Add CHANGELOG.md and keep releases organised by version.",
        _changelog,
    ),
    Check(
        "release-automation",
        "Release automation",
        "Releases",
        3,
        "A workflow supports repeatable release or publishing tasks.",
        "Add a least-privilege release workflow triggered by a reviewed release event.",
        _release_automation,
    ),
    Check(
        "editorconfig",
        "Editor configuration",
        "Engineering",
        2,
        "Shared editor defaults reduce formatting noise.",
        "Add .editorconfig with charset, indentation, and final-newline settings.",
        _editorconfig,
    ),
    Check(
        "documentation",
        "Supplementary documentation",
        "Documentation",
        2,
        "Additional Markdown documentation lives in docs/.",
        "Move detailed architecture, configuration, and operating guidance into docs/.",
        _documentation,
    ),
    Check(
        "development-setup",
        "Repeatable development setup",
        "Engineering",
        2,
        "Common development tasks are captured in a task file or development container.",
        "Add a Makefile, justfile, Taskfile, or devcontainer for setup and verification.",
        _development_setup,
    ),
    Check(
        "roadmap",
        "Project roadmap",
        "Community",
        2,
        "A roadmap communicates priorities and possible contribution areas.",
        "Add a concise ROADMAP.md without promising dates you cannot control.",
        _roadmap,
    ),
)

CHECKS_BY_ID = {check.id: check for check in CHECKS}

if len(CHECKS_BY_ID) != len(CHECKS):
    raise RuntimeError("Check identifiers must be unique")
if sum(check.weight for check in CHECKS) != 100:
    raise RuntimeError("Built-in check weights must total 100")
