# Architecture

RepoLantern uses a small pipeline with no runtime services:

```text
Filesystem → Repository → Check registry → ScanReport → Renderer → stdout/file
```

## Modules

| Module | Responsibility |
| --- | --- |
| `repository.py` | Read-only file discovery, bounded text reads, and common ignore rules. |
| `checks.py` | Deterministic evaluators and the weighted check registry. |
| `scanner.py` | TOML validation, exclusions, and check orchestration. |
| `models.py` | Immutable evidence, results, score calculation, and JSON-ready dictionaries. |
| `reports.py` | Terminal, JSON, Markdown, and standalone HTML rendering. |
| `cli.py` | Arguments, output handling, thresholds, and process exit codes. |

## Design decisions

### Local-first

The scanner needs no GitHub token and sends no repository data anywhere. This keeps adoption simple and makes results reproducible offline. The trade-off is that repository settings, deployment state, and activity metrics are out of scope.

### Immutable results

Checks return evidence rather than mutating a global score. `ScanReport` derives scores and summary counts from its results, reducing the chance of inconsistent output across formats.

### Strict registry invariants

Importing the registry validates unique identifiers and a total weight of 100. Tests verify these invariants as well as full, empty, excluded, and failing repositories.

### Read-only and bounded input

Symbolic links are skipped. Common generated directories are excluded. Secret scanning reads only likely text files up to 1 MiB. These choices bound exposure and resource use, but also define detection limits.

### Stable automation surface

The console command, JSON `schema_version`, check identifiers, and exit codes form the initial automation interface. Formatting changes that do not alter those contracts can be backward compatible.

## Adding a check

1. Add an evaluator that returns `Evidence` with a specific, non-sensitive detail string.
2. Register a `Check` with a stable identifier, category, weight, description, and remediation.
3. Rebalance existing weights so the registry remains exactly 100.
4. Document the observable signal and its limitations in `docs/checks.md`.
5. Add positive, negative, and edge-case tests.
6. Regenerate self-assessment reports and review the score change.

## Future extension points

SARIF output, per-check weight overrides, custom rules, and Git history analysis are roadmap candidates. They should be added without implying that simple local heuristics can replace dedicated security tooling.
