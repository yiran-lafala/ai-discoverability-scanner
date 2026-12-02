"""Offline tests using local HTML/robots fixtures (no network required)."""

from pathlib import Path

from bs4 import BeautifulSoup

from aidiscan.brand import analyze_brand
from aidiscan.fetcher import FetchResult
from aidiscan.jsonld_check import analyze_jsonld
from aidiscan.meta_robots import is_noindex
from aidiscan.models import grade_for
from aidiscan.robots import Robots, evaluate_robots
from aidiscan.scorer import build_report
from aidiscan.specs import analyze_specs

FIXTURES = Path(__file__).parent / "fixtures"


def _soup(name: str) -> BeautifulSoup:
    return BeautifulSoup((FIXTURES / name).read_text(encoding="utf-8"), "lxml")


def test_robots_blocks_and_allows() -> None:
    robots = Robots((FIXTURES / "robots.txt").read_text())

    allowed, _ = robots.allowed("GPTBot", "/")
    assert allowed is False
    allowed, _ = robots.allowed("GPTBot", "/products/anything")
    assert allowed is False

    # No specific group: falls back to wildcard Allow.
    allowed, _ = robots.allowed("ClaudeBot", "/products/anything")
    assert allowed is True

    allowed, _ = robots.allowed("PerplexityBot", "/products/secret")
    assert allowed is False
    allowed, _ = robots.allowed("PerplexityBot", "/products/other")
    assert allowed is True

    assert robots.sitemaps == ["https://example.com/sitemap.xml"]


def test_evaluate_robots_summary() -> None:
    robots_fetch = FetchResult(
        url="https://example.com/robots.txt",
        final_url="https://example.com/robots.txt",
        status_code=200,
        text=(FIXTURES / "robots.txt").read_text(),
        headers={},
        elapsed_ms=5,
    )
    evaluation = evaluate_robots(
        "https://example.com", "/products/x", robots_fetch
    )
    gpt = next(a for a in evaluation.access if a.bot.user_agent == "GPTBot")
    assert gpt.allowed is False
    claude = next(a for a in evaluation.access if a.bot.user_agent == "ClaudeBot")
    assert claude.allowed is True


def test_jsonld_good_page_complete() -> None:
    result = analyze_jsonld(_soup("good.html"))
    assert result.found is True
    assert result.product_count == 1
    assert result.field_points == 30
    assert result.missing == set()
    assert result.products[0].brand == "GlowLab"


def test_jsonld_bad_page_absent() -> None:
    result = analyze_jsonld(_soup("bad.html"))
    assert result.found is False
    assert result.field_points == 0


def test_specs_good_beats_bad() -> None:
    good = analyze_specs(_soup("good.html"))
    bad = analyze_specs(_soup("bad.html"))
    assert good.score > bad.score
    assert len(good.groups_present) >= 5
    assert len(bad.groups_present) <= 2
    assert len(bad.fluff_hits) >= 10


def test_noindex_detection() -> None:
    bad_flag, reason = is_noindex(_soup("bad.html"), {})
    assert bad_flag is True
    assert "noindex" in reason
    good_flag, _ = is_noindex(_soup("good.html"), {})
    assert good_flag is False


def test_grade_mapping() -> None:
    assert grade_for(95) == "A"
    assert grade_for(82) == "B"
    assert grade_for(71) == "C"
    assert grade_for(55) == "D"
    assert grade_for(30) == "F"


def _build(name: str):
    html = (FIXTURES / name).read_text(encoding="utf-8")
    soup = BeautifulSoup(html, "lxml")
    page = FetchResult(
        url="https://example.com/products/demo",
        final_url="https://example.com/products/demo",
        status_code=200,
        text=html,
        headers={},
        elapsed_ms=10,
    )
    robots_fetch = FetchResult(
        url="https://example.com/robots.txt",
        final_url="https://example.com/robots.txt",
        status_code=200,
        text=(FIXTURES / "robots.txt").read_text(),
        headers={},
        elapsed_ms=5,
    )
    robots_eval = evaluate_robots(
        "https://example.com", "/products/demo", robots_fetch
    )
    return build_report(
        target_url="https://example.com/products/demo",
        scanned_url=page.final_url,
        page=page,
        soup=soup,
        jsonld=analyze_jsonld(soup),
        spec=analyze_specs(soup),
        robots_eval=robots_eval,
        brand=analyze_brand(soup, page.final_url, analyze_jsonld(soup)),
        noindex=is_noindex(soup, {})[0],
        noindex_reason="",
        vertical="beauty",
    )


def test_full_pipeline_separates_good_from_bad() -> None:
    good = _build("good.html")
    bad = _build("bad.html")

    assert good.total_score > 80
    assert good.grade in ("A", "B")
    assert bad.total_score < 40
    assert bad.grade == "F"
    assert any(f.priority == "P0" for f in bad.findings)
    assert good.total_score > bad.total_score
