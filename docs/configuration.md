# Configuration

RepoLantern looks for `.repolantern.toml` in the scanned repository root. Use `--config /path/to/file.toml` to select a different file.

```toml
# Optional numeric threshold from 0 to 100.
fail_under = 85

# Optional array of identifiers shown by `repolantern --list-checks`.
exclude = ["release-automation"]
```

## Precedence

The command-line `--fail-under` value overrides `fail_under` from the configuration file. If neither is set, findings do not change the exit status.

## Exclusions and scoring

Excluded checks are omitted from both earned and possible weight. The remaining weight is normalised to a score out of 100, and excluded identifiers are listed in the report. Excluding every check produces a score of zero.

## Strict validation

RepoLantern rejects unknown top-level keys, unknown check identifiers, invalid value types, malformed TOML, and thresholds outside 0–100. This prevents configuration typos from silently weakening a CI gate.

## Exit codes

| Code | Meaning |
| ---: | --- |
| `0` | The scan completed and met the configured threshold, if any. |
| `1` | The scan completed but scored below the configured threshold. |
| `2` | Arguments, configuration, repository path, or report output were invalid. |

## CI example

```yaml
- name: Repository readiness
  run: |
    python -m pip install .
    repolantern . --format json --output readiness.json --fail-under 85
```

JSON schema version 1 is intended for automation. Treat the report as a snapshot of local signals, not a persistent assessment service.
