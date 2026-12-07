# RepoLantern

**Know what your repository is missing before your contributors do.**

RepoLantern is a local-first repository readiness auditor. It runs 20 deterministic checks across documentation, community health, engineering, security, and release hygiene, then explains exactly where points were earned or lost.

**Reviewing this project? Start with the [five-minute reviewer guide](docs/reviewer-guide.md).**

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Runtime dependencies: none](https://img.shields.io/badge/runtime%20dependencies-none-success)](pyproject.toml)

## Why RepoLantern?

A repository can contain excellent code and still be difficult to evaluate, use, or contribute to. RepoLantern provides a fast preflight check before launch, review, or handover.

- **Offline and read-only analysis:** scans without tokens or API calls and never modifies source files; it writes only a report you explicitly request.
- **Explainable:** every check has a documented weight, evidence string, and remediation.
- **Automation-ready:** JSON, Markdown, and standalone HTML reports plus configurable exit codes.
- **Easy to adopt:** Python 3.11+ and no runtime dependencies.
- **Honest by design:** readiness signals are not presented as proof of code quality or security.

## Quickstart

```bash
# Run from your local clone of this repository
cd repolantern
python3 -m pip install .
repolantern . --fail-under 90
```

To run directly from a source checkout without installing:

```bash
PYTHONPATH=src python3 -m repolantern . --no-color
```

Example output from this repository's self-assessment:

```text
RepoLantern 0.1.0
Target: repolantern
Score: 100.0/100 (A)
Checks: 20 passed, 0 failed, 0 excluded
```

See the [complete self-assessment](docs/self-assessment.md) or open the [standalone HTML report](examples/report.html).

## Usage

```bash
# Human-readable terminal report
repolantern /path/to/repository

# Machine-readable output
repolantern . --format json --output repolantern-report.json

# Pull request summary
repolantern . --format markdown --output repolantern-report.md

# Self-contained report with no scripts or remote assets
repolantern . --format html --output repolantern-report.html

# Fail CI when the score drops below 85
repolantern . --fail-under 85

# Inspect every check and its weight
repolantern --list-checks
```

### Configuration

Add `.repolantern.toml` to the repository root:

```toml
fail_under = 85
exclude = ["release-automation"]
```

Excluding a check removes its weight from both the earned and possible totals. RepoLantern then normalises the remaining weight to 100. Unknown keys and unknown check identifiers are rejected rather than silently ignored.

See [configuration details](docs/configuration.md).

### GitHub Actions

```yaml
- name: Install RepoLantern
  run: python -m pip install .

- name: Check repository readiness
  run: repolantern . --format markdown --output repolantern-report.md --fail-under 85
```

This repository's own [CI workflow](.github/workflows/ci.yml) tests Python 3.11–3.14, checks packaged builds, and runs a self-audit.

### Python API

```python
from repolantern import scan_repository

report = scan_repository(".")
print(report.score)
for result in report.results:
    print(result.check.id, result.status.value, result.evidence.detail)
```

## What is checked?

| Category | Signals |
| --- | --- |
| Documentation | README substance and onboarding, license, supplementary docs |
| Community | Contributing guide, code of conduct, issue and pull request templates, roadmap |
| Engineering | Tests, CI, dependency manifest, ignore rules, editor defaults, repeatable setup |
| Security | Security policy, dependency update automation, high-confidence secret patterns |
| Releases | Changelog and release automation |

The full [check catalogue](docs/checks.md) documents all 20 checks and their weights.

## What the score does not mean

A 100/100 score means the configured local signals were present when the scan ran. It does **not** mean that:

- the code is correct, maintainable, or well tested;
- tests pass or provide meaningful coverage;
- dependencies are free from vulnerabilities;
- no secret exists anywhere in files or Git history;
- GitHub settings such as branch protection are correctly configured;
- the project has an active or healthy community.

RepoLantern complements human review, comprehensive secret scanning, SAST, dependency analysis, and tools such as OpenSSF Scorecard. Its [limitations and check rationale](docs/checks.md) are part of the product, not fine print.

## Development

```bash
make test     # Standard-library unit tests
make lint     # Ruff lint and formatting checks (requires the dev extra)
make scan     # Audit this repository
make report   # Regenerate committed self-assessment reports
make check    # Tests, lint, and self-audit
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [the architecture guide](docs/architecture.md), and [ROADMAP.md](ROADMAP.md).

## Support and security

Use [SUPPORT.md](SUPPORT.md) for help. Follow [SECURITY.md](SECURITY.md) for private vulnerability reporting; do not disclose suspected vulnerabilities in a public issue.

## License

[MIT](LICENSE). Copyright 2026 RepoLantern contributors.
