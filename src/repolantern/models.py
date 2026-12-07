"""Core result models and score calculation."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING

from ._version import __version__

if TYPE_CHECKING:
    from .repository import Repository


class Status(StrEnum):
    """A check either earns its full weight or identifies a concrete gap."""

    PASS = "pass"
    FAIL = "fail"


@dataclass(frozen=True)
class Evidence:
    """The observable outcome of running one check."""

    passed: bool
    detail: str


@dataclass(frozen=True)
class Check:
    """A weighted, deterministic repository check."""

    id: str
    title: str
    category: str
    weight: int
    description: str
    recommendation: str
    evaluate: Callable[[Repository], Evidence]


@dataclass(frozen=True)
class CheckResult:
    """A check paired with the evidence collected for one repository."""

    check: Check
    evidence: Evidence

    @property
    def status(self) -> Status:
        return Status.PASS if self.evidence.passed else Status.FAIL

    @property
    def earned_weight(self) -> int:
        return self.check.weight if self.evidence.passed else 0

    def to_dict(self) -> dict[str, object]:
        return {
            "id": self.check.id,
            "title": self.check.title,
            "category": self.check.category,
            "weight": self.check.weight,
            "earned_weight": self.earned_weight,
            "status": self.status.value,
            "detail": self.evidence.detail,
            "recommendation": self.check.recommendation,
        }


@dataclass(frozen=True)
class ScanReport:
    """An immutable snapshot of a repository scan."""

    target: str
    results: tuple[CheckResult, ...]
    excluded: tuple[str, ...] = ()

    @property
    def earned_weight(self) -> int:
        return sum(result.earned_weight for result in self.results)

    @property
    def possible_weight(self) -> int:
        return sum(result.check.weight for result in self.results)

    @property
    def score(self) -> float:
        if not self.possible_weight:
            return 0.0
        return round(100 * self.earned_weight / self.possible_weight, 1)

    @property
    def grade(self) -> str:
        return grade_for(self.score)

    @property
    def passed_count(self) -> int:
        return sum(result.status is Status.PASS for result in self.results)

    @property
    def failed_count(self) -> int:
        return sum(result.status is Status.FAIL for result in self.results)

    def to_dict(self) -> dict[str, object]:
        return {
            "schema_version": 1,
            "tool": {"name": "RepoLantern", "version": __version__},
            "target": self.target,
            "score": self.score,
            "grade": self.grade,
            "earned_weight": self.earned_weight,
            "possible_weight": self.possible_weight,
            "summary": {
                "passed": self.passed_count,
                "failed": self.failed_count,
                "total": len(self.results),
                "excluded": list(self.excluded),
            },
            "checks": [result.to_dict() for result in self.results],
        }


def grade_for(score: float) -> str:
    """Convert a percentage score to a deliberately simple letter grade."""

    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "F"
