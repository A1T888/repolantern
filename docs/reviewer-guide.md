# Five-minute reviewer guide

This guide is the fastest route to evaluating RepoLantern's implementation, design decisions, and repository discipline. No credentials, API tokens, or external services are needed.

## 1. Run the verification suite

Requirements: Python 3.11+ and Git. Ruff is needed only for lint checks.

```bash
python3 -m pip install -e ".[dev]"
make check
```

Expected baseline: all unit tests pass, Ruff reports no issues, and the repository scores 100/100 against its own configured checks. The score is a readiness signal, not an independent quality or security certification.

Without development dependencies:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m repolantern . --no-color
```

## 2. Try the product

```bash
repolantern --list-checks
repolantern . --format html --output /tmp/repolantern-review.html
repolantern . --format json --fail-under 95
```

The first command exposes the scoring contract. The second produces a standalone report with inline CSS and no scripts or remote assets. The third demonstrates machine-readable output and CI gating.

For a failing example, run RepoLantern against an empty temporary directory and inspect the evidence and recommended next steps.

## 3. Inspect the highest-value paths

| Path | What to assess |
| --- | --- |
| `src/repolantern/checks.py` | Check correctness, scope, evidence quality, and scoring weights |
| `src/repolantern/repository.py` | Read-only traversal, bounded input, symlink handling, and generated-directory exclusions |
| `src/repolantern/scanner.py` | Strict configuration validation and deterministic orchestration |
| `src/repolantern/reports.py` | Output consistency, HTML escaping, accessibility, and absence of remote assets |
| `src/repolantern/cli.py` | Argument handling, output errors, thresholds, and exit codes |
| `tests/` | Positive, negative, edge-case, configuration, renderer, and CLI coverage |
| `.github/workflows/ci.yml` | Cross-platform tests, linting, self-audit, package checks, and source-archive verification |
| `docs/checks.md` | Whether observable signals and limitations are stated honestly |

## 4. Review the design, not just the score

Useful review questions include:

- Are any checks misleading, easy to game, or weighted disproportionately?
- Do failure messages help users act without exposing sensitive values?
- Are filesystem edge cases and large repositories handled predictably?
- Is the JSON schema coherent enough for automation?
- Do the HTML and terminal reports remain usable across platforms and accessibility settings?
- Are the documented limitations sufficient to prevent overclaiming?
- Does the release process follow least privilege and avoid accidental package publication?

## 5. Examine the committed evidence

- [Self-assessment](self-assessment.md)
- [JSON example](../examples/report.json)
- [HTML example](../examples/report.html)
- [Architecture](architecture.md)
- [Check rationale and limitations](checks.md)
- [Publishing checklist](github-setup.md)

The committed reports are generated with `make report`, not manually scored. No independent security audit, performance benchmark, user research study, or production adoption claim is asserted.
