"""noindex detection via meta tags and response headers."""

from __future__ import annotations

from bs4 import BeautifulSoup


def is_noindex(soup: BeautifulSoup, headers: dict[str, str]) -> tuple[bool, str]:
    for meta in soup.find_all("meta"):
        name = (meta.get("name") or meta.get("property") or "").lower()
        if name in ("robots", "googlebot", "bingbot"):
            content = (meta.get("content") or "").lower()
            if "noindex" in content:
                return True, f"meta {name}: {content.strip()}"

    header_value = ""
    for key, value in headers.items():
        if key.lower() == "x-robots-tag":
            header_value = value.lower()
            if "noindex" in header_value:
                return True, f"X-Robots-Tag: {value.strip()}"
    return False, ""
