"""Product specification richness heuristics.

The goal: tell extractable, machine-readable facts (material, dimensions,
weight, ingredients, certifications, care) apart from vague marketing prose.
Works fully offline; an optional LLM can refine the score in scorer.py.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from bs4 import BeautifulSoup

GROUP_MAX = 21.0
CONTAINER_POINTS = 2.0
VOLUME_POINTS = 2.0
MAX_SCORE = GROUP_MAX + CONTAINER_POINTS + VOLUME_POINTS

# group key -> (label, regex patterns)
ATTRIBUTE_GROUPS: dict[str, tuple[str, list[str]]] = {
    "materials": (
        "Materials & composition",
        [
            r"\bmaterial(s)?\b", r"\bfabric\b", r"\bcomposition\b",
            r"\b\d{1,3}%\s*(cotton|polyester|nylon|spandex|elastane|wool|linen|acrylic|viscose|rayon|modal)\b",
            r"\b(cotton|polyester|nylon|spandex|elastane|leather|suede|canvas|silicone|stainless steel|bamboo|ceramic|aluminum|aluminium|linen|wool|denim|rubber|glass|wood)\b",
        ],
    ),
    "dimensions": (
        "Dimensions & size",
        [
            r"\bdimension(s)?\b", r"\blength\b", r"\bwidth\b", r"\bheight\b",
            r"\bdepth\b", r"\bdiameter\b", r"\bmeasurements?\b",
            r"\b\d+(\.\d+)?\s*(cm|mm|m|in|inch|inches|ft|feet|\"|')\b",
        ],
    ),
    "weight": (
        "Weight",
        [r"\bweight\b", r"\b\d+(\.\d+)?\s*(kg|g|grams?|lbs?|pounds?|oz|ounces?)\b"],
    ),
    "ingredients": (
        "Ingredients / formula / volume",
        [
            r"\bingredients?\b", r"\bformula\b", r"\bactive ingredient",
            r"\b\d+(\.\d+)?\s*(ml|l|fl\.?\s*oz|fluid ounce)\b",
            r"\bnet\s+(wt|weight|volume)\b",
        ],
    ),
    "certifications": (
        "Certifications & compliance",
        [
            r"\bcertif(ied|ication|icate)\b", r"\bFDA\b", r"\bCE\b", r"\bRoHS\b",
            r"\bFSC\b", r"\bGOTS\b", r"\b[oO]eko[- ]?[tT]ex\b", r"\bUSDA\b",
            r"\bASTM\b", r"\bCPSC\b", r"\bBPA[- ]?free\b", r"\bnon[- ]?toxic\b",
            r"\bcruelty[- ]?free\b", r"\bGMP\b", r"\bUL listed\b",
        ],
    ),
    "care": (
        "Care & usage instructions",
        [
            r"\bcare instructions\b", r"\bcare\b", r"\bmachine wash\b",
            r"\bhand wash\b", r"\bhow to use\b", r"\bdirections?\b",
            r"\bassembly\b", r"\bdo not (bleach|tumble|iron|dry clean|freeze)\b",
            r"\bwashing temperature\b", r"\bstore below\b",
        ],
    ),
}

FLUFF_PATTERNS = [
    r"\bpremium\b", r"\bluxur(y|ious)\b", r"\bhigh[- ]quality\b",
    r"\bbest[- ]in[- ]class\b", r"\bcomfort(able)?\b", r"\bcomfy\b", r"\bcozy\b",
    r"\bultra[- ]soft\b", r"\bsuper[- ]soft\b", r"\bbreathable\b",
    r"\bskin[- ]friendly\b", r"\bperfect(ly)?\b", r"\bamazing\b",
    r"\belegant\b", r"\bstylish\b", r"\bdurable\b", r"\btop[- ]rated\b",
    r"\bfinest\b", r"\beffortless(ly)?\b", r"\bchic\b", r"\bdreamy\b",
    r"\bbuttery[- ]soft\b", r"\bgame[- ]changer\b", r"\bmust[- ]have\b",
]

SPEC_CONTAINER_RE = re.compile(
    r"(spec|specification|tech[- ]?spec|product[- ]detail|accordion)", re.I
)


@dataclass
class SpecResult:
    score: float
    groups_present: list[str]
    groups_missing: list[str]
    has_structured_container: bool
    word_count: int
    fluff_hits: list[str] = field(default_factory=list)
    signals: list[str] = field(default_factory=list)

    @property
    def pct(self) -> float:
        return round(100 * self.score / MAX_SCORE, 1)


def _visible_text(soup: BeautifulSoup) -> str:
    for tag in soup(["script", "style", "noscript", "template"]):
        tag.decompose()
    return re.sub(r"\s+", " ", soup.get_text(" ")).strip()


def _has_spec_container(soup: BeautifulSoup) -> bool:
    if soup.find("table") or soup.find("dl"):
        return True
    for element in soup.find_all(attrs={"class": True, "id": True}):
        ident = " ".join(
            [str(element.get("id", "")), " ".join(element.get("class", []))]
        )
        if SPEC_CONTAINER_RE.search(ident):
            return True
    return False


def analyze_specs(soup: BeautifulSoup) -> SpecResult:
    text = _visible_text(soup)
    lowered = text.lower()
    word_count = len(text.split())

    present: list[str] = []
    missing: list[str] = []
    signals: list[str] = []
    for key, (label, patterns) in ATTRIBUTE_GROUPS.items():
        matched = next(
            (p for p in patterns if re.search(p, text, flags=re.I)), None
        )
        if matched:
            present.append(key)
            example = re.search(matched, text, flags=re.I)
            snippet = example.group(0) if example else ""
            signals.append(f"✓ {label}: matched '{snippet}'")
        else:
            missing.append(key)
            signals.append(f"✗ {label}: no extractable signal")

    container = _has_spec_container(soup)
    score = GROUP_MAX * len(present) / len(ATTRIBUTE_GROUPS)
    if container:
        score += CONTAINER_POINTS
        signals.append("✓ Structured spec container present (table/dl/spec section).")
    if word_count >= 300:
        score += VOLUME_POINTS
        signals.append(f"✓ Substantial on-page text ({word_count} words).")

    fluff_hits: list[str] = []
    for pattern in FLUFF_PATTERNS:
        fluff_hits.extend(re.findall(pattern, text, flags=re.I))
    fluff_count = len(fluff_hits)
    if fluff_count >= 4 and len(present) <= 2:
        score -= 4
        signals.append(
            f"! {fluff_count} vague marketing claims with almost no hard facts (-4)."
        )
    elif fluff_count >= 6 and len(present) <= 3:
        score -= 2
        signals.append(
            f"! {fluff_count} marketing adjectives outweigh concrete specs (-2)."
        )

    score = max(0.0, min(MAX_SCORE, score))
    signals.append(
        f"Summary: {len(present)}/{len(ATTRIBUTE_GROUPS)} spec groups, "
        f"{fluff_count} fluff words, {word_count} words."
    )
    return SpecResult(
        score=round(score, 1),
        groups_present=present,
        groups_missing=missing,
        has_structured_container=container,
        word_count=word_count,
        fluff_hits=fluff_hits,
        signals=signals,
    )


def extract_llm_excerpt(soup: BeautifulSoup, max_chars: int = 6000) -> str:
    """Compact text excerpt sent to the optional LLM."""
    text = _visible_text(soup)
    return text[:max_chars]
