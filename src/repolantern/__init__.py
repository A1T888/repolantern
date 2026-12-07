"""RepoLantern: explainable repository readiness checks."""

from ._version import __version__
from .scanner import ScanConfig, scan_repository

__all__ = ["ScanConfig", "__version__", "scan_repository"]
