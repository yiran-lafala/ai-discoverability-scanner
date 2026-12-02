"""Brand naming consistency across page signals."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from .jsonld_check import JsonLdResult

STOPWORDS = {
    "official", "store", "shop", "us", "inc", "llc", "co", "the",
    "online", "home", "brand", "products", "product",
}


@dataclass
class BrandResult:
    score: float
    signals: list[str] = field(default_factory=list)
    sources: dict[str, str] = field(default_factory=dict)


def _normalize(value: str | None) -> set[str]:
    if not value:
        return set()
    value = value.lower()
    value = re.sub(r"[^a-z0-9\s]", " ", value)
    return {token for token in value.split() if token and token not in STOPWORDS}


def _agree(left: set[str], right: set[str]) -> bool:
    if not left or not right:
        return False
    if left == right or left <= right or right <= left:
        return True
    # Substring match handles joined domain names ("chubbies" in "chubbiesshorts").
    joined_left = " ".join(sorted(left))
    joined_right = " ".join(sorted(right))
    if joined_left in joined_right or joined_right in joined_left:
        return True
    overlap = len(left & right)
    return overlap >= 0.5 * min(len(left), len(right))


def analyze_brand(
    soup: BeautifulSoup, url: str, jsonld: JsonLdResult
) -> BrandResult:
    host = urlparse(url).netloc.lower().removeprefix("www.")
    domain_tokens = _normalize(host.split(".")[0])

    title = soup.find("title")
    title_text = title.get_text(strip=True) if title else ""
    og_site = soup.find("meta", attrs={"property": "og:site_name"})
    og_site_name = og_site.get("content", "") if og_site else ""
    og_title_tag = soup.find("meta", attrs={"property": "og:title"})
    og_title = og_title_tag.get("content", "") if og_title_tag else ""

    ld_brand = jsonld.products[0].brand if jsonld.products else None
    ld_product_name = jsonld.products[0].name if jsonld.products else None

    title_tokens = _normalize(re.split(r"[|–—-]", title_text)[0])
    og_site_tokens = _normalize(og_site_name)
    ld_brand_tokens = _normalize(ld_brand)
    product_tokens = _normalize(ld_product_name or og_title)

    sources = {
        "domain": host,
        "title": title_text,
        "og:site_name": og_site_name,
        "json-ld brand": ld_brand or "",
    }
    signals: list[str] = []
    score = 0.0

    if ld_brand and og_site_name and _agree(ld_brand_tokens, og_site_tokens):
        score += 3
        signals.append("✓ JSON-LD brand matches og:site_name (+3).")
    elif ld_brand and og_site_name:
        signals.append("✗ JSON-LD brand and og:site_name disagree.")
    elif not og_site_name:
        signals.append("✗ og:site_name meta tag is missing.")
    else:
        signals.append("✗ JSON-LD brand is missing.")

    if ld_brand and _agree(ld_brand_tokens, domain_tokens):
        score += 2
        signals.append("✓ JSON-LD brand aligns with domain name (+2).")
    elif ld_brand:
        signals.append("✗ JSON-LD brand does not align with domain name.")

    if og_site_name and _agree(og_site_tokens, domain_tokens):
        score += 2
        signals.append("✓ og:site_name aligns with domain name (+2).")
    elif og_site_name:
        signals.append("✗ og:site_name does not align with domain name.")

    if product_tokens and title_text and _agree(product_tokens, title_tokens):
        score += 3
        signals.append("✓ Product name is reflected in the page title (+3).")
    else:
        signals.append("✗ Page title does not clearly contain the product name.")

    return BrandResult(score=score, signals=signals, sources=sources)
