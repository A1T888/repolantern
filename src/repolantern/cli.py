"""Command-line interface for RepoLantern."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from ._version import __version__
from .checks import CHECKS
from .reports import render
from .scanner import ConfigError, load_config, scan_repository


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="repolantern",
        description="Audit local repository readiness with 20 explainable, offline checks.",
    )
    parser.add_argument(
        "path", nargs="?", default=".", help="repository working tree (default: current directory)"
    )
    parser.add_argument(
        "--format",
        choices=("terminal", "json", "markdown", "html"),
        default="terminal",
        help="report format (default: terminal)",
    )
    parser.add_argument("--output", type=Path, help="write the report to a file instead of stdout")
    parser.add_argument(
        "--fail-under",
        type=float,
        metavar="SCORE",
        help="exit with status 1 when the normalised score is below SCORE (0-100)",
    )
    parser.add_argument("--config", type=Path, help="path to a TOML configuration file")
    parser.add_argument("--list-checks", action="store_true", help="list built-in checks and exit")
    parser.add_argument("--no-color", action="store_true", help="disable ANSI colour in terminal reports")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def _list_checks() -> None:
    print("ID                       CATEGORY       WEIGHT  DESCRIPTION")
    print("-----------------------  -------------  ------  -----------")
    for check in CHECKS:
        print(f"{check.id:<23}  {check.category:<13}  {check.weight:>6}  {check.description}")
    print(f"\n{len(CHECKS)} checks; total weight: {sum(check.weight for check in CHECKS)}")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.list_checks:
        _list_checks()
        return 0
    if args.fail_under is not None and not 0 <= args.fail_under <= 100:
        parser.error("--fail-under must be between 0 and 100")

    root = Path(args.path).expanduser().resolve()
    try:
        config = load_config(root, args.config)
        report = scan_repository(root, config)
    except (ConfigError, ValueError) as exc:
        print(f"repolantern: {exc}", file=sys.stderr)
        return 2

    color = args.format == "terminal" and not args.no_color and sys.stdout.isatty()
    rendered = render(report, args.format, color=color)
    if args.output:
        try:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered, encoding="utf-8")
        except OSError as exc:
            print(f"repolantern: could not write {args.output}: {exc}", file=sys.stderr)
            return 2
        print(f"RepoLantern: {report.score:.1f}/100 ({report.grade}); report written to {args.output}")
    else:
        sys.stdout.write(rendered)

    threshold = args.fail_under if args.fail_under is not None else config.fail_under
    if threshold is not None and report.score < threshold:
        print(
            f"repolantern: score {report.score:.1f} is below the required {threshold:.1f}",
            file=sys.stderr,
        )
        return 1
    return 0
