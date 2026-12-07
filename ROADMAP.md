# Roadmap

This roadmap communicates direction, not committed dates. Maintainer capacity, security fixes, and contributor feedback may change priorities.

## 0.1 — Local readiness foundation

- Twenty explainable local checks with a transparent 100-point model.
- Terminal, JSON, Markdown, and standalone HTML reports.
- TOML configuration, exclusions, and CI thresholds.
- Cross-platform tests, packaged build verification, and release artifacts.

## 0.2 — Better automation

- SARIF output for compatible code-scanning workflows.
- Optional per-check weight overrides with validation.
- A documented plugin interface for custom local checks.
- More language and framework test conventions.

## 0.3 — Deeper repository evidence

- Opt-in Git history secret scanning with strict redaction.
- Workflow permission and third-party action pinning checks.
- Dependency lockfile and reproducibility signals.
- Baseline files for reviewing only score changes.

## 1.0 — Stable interface

- Stabilise the JSON schema and command contracts.
- Document backward-compatibility and deprecation policies.
- Review accessibility, localisation, and large-repository performance.
- Publish adoption and contribution guidelines based on real usage.

## Good contribution opportunities

Additional check fixtures, false-positive reports, renderer accessibility improvements, and documentation translations are valuable. Open an issue before substantial scoring changes so the trade-offs can be discussed publicly.
