# Contributing to RepoLantern

Thank you for helping make repository readiness easier to understand. Contributions of code, fixtures, documentation, accessibility improvements, and thoughtful scoring critiques are welcome.

## Before you start

- Search existing issues and pull requests for related work.
- Open an issue before changing check weights, adding a dependency, or introducing a new output schema.
- Keep changes scoped. A small, well-tested pull request is easier to review.
- Do not submit real credentials, private repository contents, or personally identifying data in fixtures.

## Development setup

Requirements: Python 3.11 or newer and Git. The runtime and test suite use only the Python standard library.

```bash
# Run from a local clone of your fork
cd repolantern
python3 -m pip install -e ".[dev]"
make check
```

On systems without `make`:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m repolantern . --no-color
```

## Verification expectations

Every code change should include relevant tests. Before requesting review:

```bash
make test
make lint
make scan
python3 -m compileall -q src tests
```

If your change affects results or report rendering, run `make report` and review the generated diffs. Do not manually edit generated scores.

## Check design principles

A new check should be deterministic, read-only, explainable, and useful across multiple repositories. Document exactly what it observes and what it cannot prove. Avoid internet access, arbitrary code execution, subjective scoring, and high-noise heuristics.

Secret-related checks must never include matched credential values in output. Fixtures must construct token-like strings safely and must not use real secrets.

## Pull requests

Use the pull request template and include:

- the user problem and proposed behaviour;
- tests and commands used for verification;
- documentation and generated-report updates;
- any compatibility, performance, or false-positive trade-offs.

By contributing, you agree that your contribution is licensed under the repository's MIT license.

## Community

Participation is governed by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). For usage questions, see [SUPPORT.md](SUPPORT.md). For suspected vulnerabilities, use [SECURITY.md](SECURITY.md) rather than a public issue.
