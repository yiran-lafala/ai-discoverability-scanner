"""Category benchmark store with seed reference data.

Seed values are labeled reference estimates shipped in the package. Real
observations from `aidiscan batch` are persisted under ~/.aidiscan and merged
on top, so the benchmark quickly becomes your own real dataset.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from importlib import resources

from .models import ScanReport, BenchmarkPercentile

USER_DIR = Path.home() / ".aidiscan"
USER_FILE = USER_DIR / "benchmark.json"
CATEGORY_KEYS = ["structured", "specs", "crawlers", "brand"]


@dataclass
class VerticalStats:
    sample_size: int
    avg_total: float
    avg_categories: dict[str, float]
    seed_size: int


class BenchmarkStore:
    def __init__(self) -> None:
        self.data: dict[str, dict[str, list[float]]] = self._load_seed()
        self._user_sample_counts: dict[str, int] = {}
        self._merge_user()

    def _load_seed(self) -> dict[str, dict[str, list[float]]]:
        with resources.files("aidiscan").joinpath(
            "data/seed_benchmark.json"
        ).open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
        return payload["verticals"]

    def _merge_user(self) -> None:
        if not USER_FILE.exists():
            return
        try:
            user_payload = json.loads(USER_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return
        for vertical, buckets in user_payload.get("verticals", {}).items():
            target = self.data.setdefault(
                vertical, {k: [] for k in ["total", *CATEGORY_KEYS]}
            )
            for key, values in buckets.items():
                target.setdefault(key, []).extend(values)
            self._user_sample_counts[vertical] = len(buckets.get("total", []))

    def record(self, report: ScanReport) -> None:
        vertical = report.vertical
        user_payload: dict[str, dict[str, list[float]]] = {}
        if USER_FILE.exists():
            try:
                user_payload = json.loads(USER_FILE.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                user_payload = {}
        verticals = user_payload.setdefault("verticals", {})
        buckets = verticals.setdefault(
            vertical, {k: [] for k in ["total", *CATEGORY_KEYS]}
        )
        buckets.setdefault("total", []).append(round(report.total_score, 1))
        for category in report.categories:
            buckets.setdefault(category.key, []).append(category.pct)

        USER_DIR.mkdir(parents=True, exist_ok=True)
        USER_FILE.write_text(
            json.dumps(user_payload, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        # Keep in-memory view in sync.
        live = self.data.setdefault(
            vertical, {k: [] for k in ["total", *CATEGORY_KEYS]}
        )
        live.setdefault("total", []).append(round(report.total_score, 1))
        for category in report.categories:
            live.setdefault(category.key, []).append(category.pct)
        self._user_sample_counts[vertical] = (
            self._user_sample_counts.get(vertical, 0) + 1
        )

    def stats(self, vertical: str) -> VerticalStats | None:
        buckets = self.data.get(vertical)
        if not buckets or not buckets.get("total"):
            return None
        seed_size = len(self._load_seed().get(vertical, {}).get("total", []))
        return VerticalStats(
            sample_size=len(buckets["total"]),
            avg_total=round(sum(buckets["total"]) / len(buckets["total"]), 1),
            avg_categories={
                key: round(sum(buckets[key]) / len(buckets[key]), 1)
                for key in CATEGORY_KEYS
                if buckets.get(key)
            },
            seed_size=seed_size,
        )

    def compare(self, report: ScanReport) -> BenchmarkPercentile | None:
        vertical = report.vertical
        buckets = self.data.get(vertical)
        if not buckets or not buckets.get("total"):
            return None
        totals = sorted(buckets["total"])
        beaten = sum(1 for value in totals if value < report.total_score)
        rank = round(100 * beaten / len(totals), 0)
        return BenchmarkPercentile(
            category=vertical,
            sample_size=len(totals),
            avg_total=round(sum(totals) / len(totals), 1),
            rank_pct=rank,
        )

    def all_stats(self) -> list[tuple[str, VerticalStats, int]]:
        rows = []
        for vertical in sorted(self.data):
            stats = self.stats(vertical)
            if stats:
                rows.append(
                    (vertical, stats, self._user_sample_counts.get(vertical, 0))
                )
        return rows
