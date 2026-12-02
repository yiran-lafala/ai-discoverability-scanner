"""Data models shared across scanner engines."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Any, Literal

Priority = Literal["P0", "P1", "P2", "P3"]


@dataclass
class Finding:
    """A single actionable issue discovered during the scan."""

    priority: Priority
    category: str
    title: str
    detail: str
    fix: str
    impact: int = 0  # weighted points potentially recoverable

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CategoryResult:
    key: str
    label: str
    score: float
    max_score: int
    signals: list[str] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)

    @property
    def pct(self) -> float:
        return round(100 * self.score / self.max_score, 1) if self.max_score else 0.0


@dataclass
class BenchmarkPercentile:
    category: str
    sample_size: int
    avg_total: float
    rank_pct: float  # 0-100, percentage of benchmark stores this scan beats

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ScanReport:
    target_url: str
    scanned_url: str
    store_host: str
    scanned_at: str
    vertical: str
    total_score: float
    grade: str
    categories: list[CategoryResult]
    findings: list[Finding]
    benchmark: BenchmarkPercentile | None = None
    llm_used: bool = False
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "target_url": self.target_url,
            "scanned_url": self.scanned_url,
            "store_host": self.store_host,
            "scanned_at": self.scanned_at,
            "vertical": self.vertical,
            "total_score": round(self.total_score, 1),
            "grade": self.grade,
            "categories": [
                {
                    "key": c.key,
                    "label": c.label,
                    "score": round(c.score, 1),
                    "max_score": c.max_score,
                    "pct": c.pct,
                    "signals": c.signals,
                    "findings": [f.to_dict() for f in c.findings],
                }
                for c in self.categories
            ],
            "findings": [f.to_dict() for f in self.findings],
            "benchmark": self.benchmark.to_dict() if self.benchmark else None,
            "llm_used": self.llm_used,
            "errors": self.errors,
        }


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def grade_for(score: float) -> str:
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 50:
        return "D"
    return "F"
