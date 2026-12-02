"""Sitemap discovery: find a representative product URL from a store root."""

from __future__ import annotations

from urllib.parse import urljoin, urlparse

from lxml import etree

from .fetcher import Fetcher

NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
MAX_CHILD_SITEMAPS = 6
MAX_CANDIDATES = 400


def _extract_locs(xml_bytes: bytes) -> tuple[list[str], bool]:
    """Return (loc urls, is_index)."""
    try:
        root = etree.fromstring(xml_bytes)
    except etree.XMLSyntaxError:
        return [], False
    tag = etree.QName(root).localname
    locs = [
        (loc.text or "").strip()
        for loc in root.findall(".//sm:loc", NS)
        if loc.text
    ]
    return locs, tag == "sitemapindex"


def _is_product_url(url: str) -> bool:
    path = urlparse(url).path.lower()
    # Gift cards/codes/certificates are not representative catalog products.
    if "gift" in path and any(
        token in path for token in ("card", "code", "certificate", "voucher", "egift")
    ):
        return False
    if "/products/" in path:
        # Shopify product URLs look like /products/slug.
        return True
    if path.rstrip("/").count("/") == 1 and any(
        k in path for k in ("/product/", "/item/", "/p/")
    ):
        return True
    return False


def discover_product_url(
    fetcher: Fetcher, base_url: str, robots_sitemaps: list[str] | None = None
) -> str | None:
    candidates: list[str] = [
        urljoin(base_url, "/sitemap.xml"),
        urljoin(base_url, "/sitemap_index.xml"),
    ]
    for sm in robots_sitemaps or []:
        if sm not in candidates:
            candidates.insert(0, sm)

    visited = 0
    product_urls: list[str] = []
    while candidates and visited < MAX_CHILD_SITEMAPS:
        sitemap_url = candidates.pop(0)
        visited += 1
        result = fetcher.get(sitemap_url)
        if not result.ok:
            continue
        locs, is_index = _extract_locs(result.text.encode("utf-8", "ignore"))
        if is_index:
            for loc in locs:
                if loc not in candidates:
                    candidates.append(loc)
            continue
        for loc in locs:
            if _is_product_url(loc):
                product_urls.append(loc)
                if len(product_urls) >= MAX_CANDIDATES:
                    break
        if product_urls:
            break

    # Keep sitemap order: the first real product is a fine representative.
    return product_urls[0] if product_urls else None
