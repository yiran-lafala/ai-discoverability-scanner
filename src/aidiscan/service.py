"""Core scanning service shared by the CLI and the web app."""

from __future__ import annotations

from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

from .brand import analyze_brand
from .fetcher import Fetcher
from .jsonld_check import analyze_jsonld
from .llm import evaluate_specs, is_configured
from .meta_robots import is_noindex
from .models import ScanReport
from .robots import evaluate_robots
from .scorer import build_report
from .sitemap import discover_product_url
from .specs import analyze_specs, extract_llm_excerpt


class ScanError(Exception):
    """Raised when a target store cannot be scanned."""


def normalize_url(url: str) -> str:
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url


def scan_store(
    fetcher: Fetcher, raw_url: str, vertical: str, use_llm: bool = False
) -> ScanReport:
    target_url = normalize_url(raw_url)
    parsed = urlparse(target_url)
    origin = f"{parsed.scheme}://{parsed.netloc}"
    errors: list[str] = []

    robots_result = fetcher.get(urljoin(origin, "/robots.txt"))
    preliminary = evaluate_robots(origin, "/", robots_result)

    scanned_url = target_url
    if parsed.path in ("", "/"):
        product_url = discover_product_url(fetcher, origin, preliminary.sitemaps)
        if product_url:
            scanned_url = product_url
        else:
            errors.append(
                "No product URL found via sitemap; scanning the homepage instead."
            )

    page = fetcher.get(scanned_url)
    if not page.ok:
        raise ScanError(
            f"Failed to fetch {scanned_url}: {page.error or page.status_code}"
        )

    target_path = urlparse(page.final_url).path or "/"
    robots_eval = evaluate_robots(origin, target_path, robots_result)

    soup = BeautifulSoup(page.text, "lxml")
    jsonld = analyze_jsonld(soup)
    specs = analyze_specs(soup)
    brand = analyze_brand(soup, page.final_url, jsonld)
    noindex, noindex_reason = is_noindex(soup, page.headers)

    llm_verdict = None
    if use_llm and is_configured():
        llm_verdict = evaluate_specs(extract_llm_excerpt(soup))
        if llm_verdict is None:
            errors.append("LLM call failed; used heuristic score only.")

    return build_report(
        target_url=target_url,
        scanned_url=page.final_url,
        page=page,
        soup=soup,
        jsonld=jsonld,
        spec=specs,
        robots_eval=robots_eval,
        brand=brand,
        noindex=noindex,
        noindex_reason=noindex_reason,
        vertical=vertical,
        llm_verdict=llm_verdict,
        errors=errors,
    )
