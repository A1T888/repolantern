"""Configuration loading and deterministic check execution."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from .checks import CHECKS, CHECKS_BY_ID
from .models import CheckResult, Evidence, ScanReport
from .repository import Repository

DEFAULT_CONFIG_FILE = ".repolantern.toml"


class ConfigError(ValueError):
    """Raised when a configuration file is invalid."""


@dataclass(frozen=True)
class ScanConfig:
    """User-controlled scan options stored in .repolantern.toml."""

    exclude: frozenset[str] = field(default_factory=frozenset)
    fail_under: float | None = None


def load_config(root: Path, config_path: Path | None = None) -> ScanConfig:
    """Load and strictly validate TOML configuration."""

    path = config_path or root / DEFAULT_CONFIG_FILE
    if config_path is None and not path.exists():
        return ScanConfig()
    try:
        with path.open("rb") as handle:
            data = tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise ConfigError(f"Could not load {path}: {exc}") from exc

    unknown_keys = set(data) - {"exclude", "fail_under"}
    if unknown_keys:
        raise ConfigError(f"Unknown configuration key(s): {', '.join(sorted(unknown_keys))}")

    raw_exclude = data.get("exclude", [])
    if not isinstance(raw_exclude, list) or not all(isinstance(item, str) for item in raw_exclude):
        raise ConfigError("exclude must be an array of check identifiers")
    unknown_checks = set(raw_exclude) - set(CHECKS_BY_ID)
    if unknown_checks:
        raise ConfigError(f"Unknown check identifier(s): {', '.join(sorted(unknown_checks))}")

    raw_threshold = data.get("fail_under")
    if raw_threshold is not None:
        if isinstance(raw_threshold, bool) or not isinstance(raw_threshold, (int, float)):
            raise ConfigError("fail_under must be a number from 0 to 100")
        if not 0 <= raw_threshold <= 100:
            raise ConfigError("fail_under must be a number from 0 to 100")

    return ScanConfig(
        exclude=frozenset(raw_exclude),
        fail_under=float(raw_threshold) if raw_threshold is not None else None,
    )


def scan_repository(path: str | Path = ".", config: ScanConfig | None = None) -> ScanReport:
    """Scan a local working tree without modifying it or accessing the network."""

    root = Path(path).expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Repository path is not a directory: {root}")
    config = config or load_config(root)
    repository = Repository(root)
    results = []
    for check in CHECKS:
        if check.id in config.exclude:
            continue
        try:
            evidence = check.evaluate(repository)
        except OSError as exc:
            evidence = Evidence(False, f"The check could not read repository data: {exc}")
        results.append((check, evidence))

    excluded = tuple(check.id for check in CHECKS if check.id in config.exclude)
    return ScanReport(
        target=root.name or str(root),
        results=tuple(CheckResult(check, evidence) for check, evidence in results),
        excluded=excluded,
    )
