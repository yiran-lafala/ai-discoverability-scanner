"""Weighted scoring and prioritized finding assembly."""

from __future__ import annotations

from urllib.parse import urlparse

from bs4 import BeautifulSoup

from .jsonld_check import FIELD_POINTS, JsonLdResult
from .llm import LLMVerdict
from .models import CategoryResult, Finding, ScanReport, grade_for, utc_now_iso
from .robots import RobotsEvaluation
from .specs import MAX_SCORE as SPEC_MAX, SpecResult, ATTRIBUTE_GROUPS
from .brand import BrandResult
from .fetcher import FetchResult

STRUCTURED_MAX = 40
SPECS_MAX = 25
CRAWLERS_MAX = 25
BRAND_MAX = 10

JSONLD_EXAMPLE = """<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "Hydrating Serum 30ml",
  "image": "https://cdn.store.com/serum.jpg",
  "description": "30ml hyaluronic acid serum...",
  "brand": { "@type": "Brand", "name": "Your Brand" },
  "sku": "HS-30", "mpn": "HS-30", "gtin13": "0123456789012",
  "offers": {
    "@type": "Offer",
    "price": "29.99",
    "priceCurrency": "USD",
    "availability": "https://schema.org/InStock"
  },
  "aggregateRating": { "@type": "AggregateRating", "ratingValue": "4.8", "reviewCount": "214" },
  "review": [ { "@type": "Review", "reviewRating": { "@type": "Rating", "ratingValue": "5" }, "author": {"@type": "Person", "name": "Jane"} } ]
}
</script>"""

FIELD_FIX: dict[str, tuple[str, str]] = {
    "name": ("P1", "Populate the Product 'name' field in JSON-LD, identical to the product title."),
    "image": ("P1", "Add an absolute https image URL to the Product 'image' field."),
    "description": ("P1", "Add a factual 50+ word 'description' in JSON-LD (materials, specs, use cases), not a slogan."),
    "brand": ("P1", "Add brand as {\"@type\": \"Brand\", \"name\": \"...\"} inside the Product block."),
    "sku": ("P2", "Expose the internal SKU via the 'sku' field in JSON-LD."),
    "global_id": ("P1", "Add at least one global identifier: gtin13/gtin14/gtin12/gtin8 or 'mpn'. AI agents and Google Merchant use these to resolve products across sites."),
    "price": ("P1", "Add a numeric offers.price (string digits allowed, e.g. \"29.99\") inside an Offer object."),
    "currency": ("P1", "Add offers.priceCurrency as an ISO-4217 code such as USD or EUR."),
    "availability": ("P1", "Add offers.availability as a full schema URL: https://schema.org/InStock, OutOfStock or PreOrder."),
    "aggregate_rating": ("P2", "Expose aggregateRating with ratingValue and reviewCount so answer engines can cite your rating."),
    "review": ("P2", "Expose individual Review objects; review text is high-value training and answer material."),
}


def _structured_category(jsonld: JsonLdResult) -> CategoryResult:
    findings: list[Finding] = []
    if not jsonld.found:
        findings.append(
            Finding(
                priority="P0",
                category="structured",
                title="No schema.org Product structured data",
                detail=(
                    "The page has no Product JSON-LD. AI agents must then guess "
                    "from free text, and frequently fail to resolve price, "
                    "brand and availability."
                ),
                fix=(
                    "Add a Product JSON-LD block to the product template. "
                    "Shopify: most modern themes emit this automatically — "
                    "check theme.liquid, or use a schema app. Example:\n"
                    + JSONLD_EXAMPLE
                ),
                impact=STRUCTURED_MAX,
            )
        )
        return CategoryResult(
            key="structured",
            label="Structured data (JSON-LD)",
            score=0,
            max_score=STRUCTURED_MAX,
            signals=jsonld.signals,
            findings=findings,
        )

    score = 10 + jsonld.field_points  # 10 presence bonus + up to 30 field points
    for missing_key in jsonld.missing:
        priority, fix = FIELD_FIX[missing_key]
        _, points = FIELD_POINTS[missing_key]
        findings.append(
            Finding(
                priority=priority,
                category="structured",
                title=f"JSON-LD missing: {FIELD_POINTS[missing_key][0]}",
                detail="Recommended Product field is absent or unparseable.",
                fix=fix,
                impact=round(points * STRUCTURED_MAX / 30),
            )
        )
    for warning in jsonld.warnings:
        findings.append(
            Finding(
                priority="P2",
                category="structured",
                title="Malformed JSON-LD value",
                detail=warning,
                fix="Correct the value in the product template so it matches the schema.org type.",
            )
        )
    return CategoryResult(
        key="structured",
        label="Structured data (JSON-LD)",
        score=min(STRUCTURED_MAX, score),
        max_score=STRUCTURED_MAX,
        signals=jsonld.signals,
        findings=findings,
    )


def _specs_category(
    spec: SpecResult, llm_verdict: LLMVerdict | None
) -> tuple[CategoryResult, float, bool]:
    findings: list[Finding] = []
    heuristic_pct = spec.pct
    final_pct = heuristic_pct
    llm_used = False

    if llm_verdict is not None:
        final_pct = round(0.5 * heuristic_pct + 0.5 * llm_verdict.score, 1)
        llm_used = True

    if len(spec.groups_present) <= 2:
        findings.append(
            Finding(
                priority="P1",
                category="specs",
                title="Thin, unextractable product facts",
                detail=(
                    f"Only {len(spec.groups_present)} of {len(ATTRIBUTE_GROUPS)} "
                    "hard-spec groups could be extracted. Answer engines cannot "
                    "quote dimensions or materials they cannot see."
                ),
                fix=(
                    "Add a 'Specifications' section (a simple table or definition "
                    "list) with every fact you have: material %, dimensions in "
                    "cm/in, weight, volume, certifications, care rules."
                ),
                impact=10,
            )
        )

    missing_labels = [
        ATTRIBUTE_GROUPS[key][0] for key in spec.groups_missing
    ]
    if missing_labels and len(spec.groups_present) > 2:
        findings.append(
            Finding(
                priority="P2",
                category="specs",
                title="Specification groups missing",
                detail="Missing: " + "; ".join(missing_labels),
                fix="Add labeled rows for the missing facts to the specifications table.",
                impact=6,
            )
        )

    if llm_verdict and llm_verdict.missing_attributes:
        findings.append(
            Finding(
                priority="P2",
                category="specs",
                title="LLM-identified missing attributes",
                detail="; ".join(llm_verdict.missing_attributes),
                fix="Add these as labeled, extractable fields on the product page.",
            )
        )

    signals = list(spec.signals)
    if llm_verdict:
        signals.append(f"LLM spec richness score: {llm_verdict.score}/100")
        signals.extend(f"LLM: {r}" for r in llm_verdict.reasons)

    score = round(final_pct * SPECS_MAX / 100, 1)
    return (
        CategoryResult(
            key="specs",
            label="Specification richness",
            score=score,
            max_score=SPECS_MAX,
            signals=signals,
            findings=findings,
        ),
        final_pct,
        llm_used,
    )


def _crawlers_category(
    robots_eval: RobotsEvaluation, noindex: bool, noindex_reason: str,
    target_path: str,
) -> CategoryResult:
    findings: list[Finding] = []
    score = 0.0

    major_bots = [a for a in robots_eval.access if a.bot.major]
    minor_bots = [a for a in robots_eval.access if not a.bot.major]
    score += 3 * sum(1 for a in major_bots if a.allowed)
    score += 1 * sum(1 for a in minor_bots if a.allowed)

    blocked_major = [a for a in major_bots if not a.allowed]
    blocked_minor = [a for a in minor_bots if not a.allowed]

    if blocked_major:
        root_blocked = all(
            (a.matched_rule or "").endswith("Disallow: /") for a in blocked_major
        )
        findings.append(
            Finding(
                priority="P0" if root_blocked else "P1",
                category="crawlers",
                title="Major AI crawlers blocked in robots.txt",
                detail=", ".join(
                    f"{a.bot.user_agent} ({a.matched_rule})"
                    for a in blocked_major
                ),
                fix=(
                    "In robots.txt, remove the Disallow rules (or add explicit "
                    "Allow lines) for these user agents on the product path. "
                    "Example: 'User-agent: GPTBot' followed by 'Allow: /'."
                ),
                impact=3 * len(blocked_major),
            )
        )
    if blocked_minor:
        findings.append(
            Finding(
                priority="P2",
                category="crawlers",
                title="Secondary AI crawlers blocked",
                detail=", ".join(
                    f"{a.bot.user_agent} ({a.matched_rule})"
                    for a in blocked_minor
                ),
                fix="Allow these user agents if you want their platforms to cite your store; otherwise document the choice deliberately.",
                impact=len(blocked_minor),
            )
        )

    if robots_eval.sitemaps:
        score += 2
    else:
        findings.append(
            Finding(
                priority="P2",
                category="crawlers",
                title="No sitemap declared in robots.txt",
                detail="Crawlers cannot efficiently discover your product catalog.",
                fix="Add a line: 'Sitemap: https://your-store.com/sitemap.xml' to robots.txt.",
                impact=2,
            )
        )

    if noindex:
        findings.append(
            Finding(
                priority="P0",
                category="crawlers",
                title="Product page is set to noindex",
                detail=f"Detected: {noindex_reason}",
                fix="Remove 'noindex' from the meta robots tag or X-Robots-Tag header on product templates.",
                impact=2,
            )
        )
    else:
        score += 2

    if not robots_eval.fetched and robots_eval.note:
        findings.append(
            Finding(
                priority="P3",
                category="crawlers",
                title="robots.txt unreachable",
                detail=robots_eval.note,
                fix="Serve a valid robots.txt at /robots.txt even if it only contains a Sitemap line.",
            )
        )

    return CategoryResult(
        key="crawlers",
        label="AI crawler accessibility",
        score=min(CRAWLERS_MAX, score),
        max_score=CRAWLERS_MAX,
        signals=[
            (
                f"{a.bot.user_agent}: "
                + ("allowed" if a.allowed else f"blocked ({a.matched_rule})")
            )
            for a in robots_eval.access
        ],
        findings=findings,
    )


def _brand_category(brand: BrandResult) -> CategoryResult:
    findings = [
        Finding(
            priority="P3",
            category="brand",
            title="Naming signal mismatch",
            detail=signal,
            fix="Align the name across title, og:site_name, JSON-LD brand and domain; use one canonical spelling everywhere.",
        )
        for signal in brand.signals
        if signal.startswith("✗")
    ]
    return CategoryResult(
        key="brand",
        label="Brand consistency",
        score=brand.score,
        max_score=BRAND_MAX,
        signals=brand.signals,
        findings=findings,
    )


def build_report(
    target_url: str,
    scanned_url: str,
    page: FetchResult,
    soup: BeautifulSoup,
    jsonld: JsonLdResult,
    spec: SpecResult,
    robots_eval: RobotsEvaluation,
    brand: BrandResult,
    noindex: bool,
    noindex_reason: str,
    vertical: str,
    llm_verdict: LLMVerdict | None = None,
    errors: list[str] | None = None,
) -> ScanReport:
    target_path = urlparse(scanned_url).path or "/"
    structured = _structured_category(jsonld)
    specs, _spec_pct, llm_used = _specs_category(spec, llm_verdict)
    crawlers = _crawlers_category(robots_eval, noindex, noindex_reason, target_path)
    brand_cat = _brand_category(brand)

    categories = [structured, specs, crawlers, brand_cat]
    total = round(sum(c.score for c in categories), 1)

    all_findings = [f for c in categories for f in c.findings]
    priority_order = {"P0": 0, "P1": 1, "P2": 2, "P3": 3}
    all_findings.sort(key=lambda f: (priority_order[f.priority], -f.impact))

    host = urlparse(scanned_url).netloc
    return ScanReport(
        target_url=target_url,
        scanned_url=scanned_url,
        store_host=host,
        scanned_at=utc_now_iso(),
        vertical=vertical,
        total_score=total,
        grade=grade_for(total),
        categories=categories,
        findings=all_findings,
        llm_used=llm_used,
        errors=errors or [],
    )
