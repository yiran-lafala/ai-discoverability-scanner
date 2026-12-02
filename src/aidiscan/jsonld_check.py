"""Schema.org Product JSON-LD detection and completeness checks."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from bs4 import BeautifulSoup

PRODUCT_TYPES = {"Product", "ProductGroup", "IndividualProduct", "ProductModel"}

# field key -> (label, points)
FIELD_POINTS: dict[str, tuple[str, int]] = {
    "name": ("name", 3),
    "image": ("image", 3),
    "description": ("description", 3),
    "brand": ("brand", 4),
    "sku": ("sku / productID", 3),
    "global_id": ("gtin or mpn global identifier", 4),
    "price": ("offers.price", 3),
    "currency": ("offers.priceCurrency", 2),
    "availability": ("offers.availability", 3),
    "aggregate_rating": ("aggregateRating", 1),
    "review": ("review", 1),
}

GLOBAL_ID_KEYS = ("gtin13", "gtin14", "gtin12", "gtin8", "gtin", "mpn", "isbn")


@dataclass
class NormalizedProduct:
    name: str | None = None
    brand: str | None = None
    sku: str | None = None
    global_id: str | None = None
    price: str | None = None
    currency: str | None = None
    availability: str | None = None
    has_rating: bool = False
    has_review: bool = False
    image: str | None = None
    description: str | None = None
    warnings: list[str] = field(default_factory=list)


@dataclass
class JsonLdResult:
    found: bool
    product_count: int
    script_count: int
    products: list[NormalizedProduct]
    present: set[str] = field(default_factory=set)
    missing: set[str] = field(default_factory=set)
    warnings: list[str] = field(default_factory=list)
    signals: list[str] = field(default_factory=list)

    @property
    def field_points(self) -> int:
        return sum(FIELD_POINTS[k][1] for k in self.present if k in FIELD_POINTS)


def _iter_ld_json(soup: BeautifulSoup) -> list[Any]:
    nodes: list[Any] = []
    for tag in soup.find_all("script", attrs={"type": "application/ld+json"}):
        raw = tag.string or tag.get_text()
        if not raw or not raw.strip():
            continue
        try:
            nodes.append(json.loads(raw))
        except json.JSONDecodeError:
            # Some themes inject broken JSON; record and skip.
            continue
    return nodes


def _flatten(node: Any) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    if isinstance(node, list):
        for item in node:
            out.extend(_flatten(item))
    elif isinstance(node, dict):
        graph = node.get("@graph")
        if isinstance(graph, list):
            for item in graph:
                out.extend(_flatten(item))
        out.append(node)
        for key in ("mainEntity", "item"):
            nested = node.get(key)
            if isinstance(nested, dict):
                out.extend(_flatten(nested))
    return out


def _is_product(node: dict[str, Any]) -> bool:
    node_type = node.get("@type")
    if isinstance(node_type, list):
        return any(t in PRODUCT_TYPES for t in node_type)
    return node_type in PRODUCT_TYPES


def _first_offer(node: dict[str, Any]) -> dict[str, Any] | None:
    offers = node.get("offers")
    if isinstance(offers, list):
        for offer in offers:
            if isinstance(offer, dict) and offer.get("price") is not None:
                return offer
        return offers[0] if offers and isinstance(offers[0], dict) else None
    return offers if isinstance(offers, dict) else None


def _brand_name(value: Any) -> str | None:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return value.get("name")
    if isinstance(value, list) and value:
        return _brand_name(value[0])
    return None


def _normalize(node: dict[str, Any]) -> NormalizedProduct:
    product = NormalizedProduct(
        name=node.get("name"),
        description=node.get("description"),
        sku=node.get("sku") or node.get("productID") or node.get("identifier"),
    )
    image = node.get("image")
    if isinstance(image, list):
        image = image[0] if image else None
    if isinstance(image, dict):
        image = image.get("url")
    product.image = image

    product.brand = _brand_name(node.get("brand"))
    for key in GLOBAL_ID_KEYS:
        if node.get(key):
            product.global_id = str(node[key])
            break

    offer = _first_offer(node)
    if offer:
        product.price = str(offer.get("price")) if offer.get("price") is not None else None
        product.currency = offer.get("priceCurrency")
        product.availability = offer.get("availability")
        if product.price is not None:
            try:
                float(product.price)
            except ValueError:
                product.warnings.append(
                    f"offers.price '{product.price}' is not numeric"
                )
        if product.availability and not str(product.availability).startswith(
            ("https://", "http://")
        ):
            product.warnings.append(
                "offers.availability should be a full schema.org URL such as "
                "https://schema.org/InStock"
            )

    rating = node.get("aggregateRating")
    product.has_rating = bool(
        isinstance(rating, dict) and rating.get("ratingValue") is not None
    )
    reviews = node.get("review")
    if isinstance(reviews, list):
        product.has_review = any(isinstance(r, dict) for r in reviews)
    else:
        product.has_review = isinstance(reviews, dict)
    return product


def analyze_jsonld(soup: BeautifulSoup) -> JsonLdResult:
    raw_nodes = _iter_ld_json(soup)
    flat: list[dict[str, Any]] = []
    for node in raw_nodes:
        flat.extend(_flatten(node))

    product_nodes = [n for n in flat if _is_product(n)]
    products = [_normalize(n) for n in product_nodes]

    result = JsonLdResult(
        found=bool(products),
        product_count=len(products),
        script_count=len(raw_nodes),
        products=products,
    )

    if not products:
        result.signals.append("No schema.org Product JSON-LD block found on the page.")
        result.missing = set(FIELD_POINTS)
        return result

    # Merge evidence across all product blocks (stores sometimes split data).
    for product in products:
        if product.name:
            result.present.add("name")
        if product.image:
            result.present.add("image")
        if product.description and len(str(product.description)) >= 20:
            result.present.add("description")
        if product.brand:
            result.present.add("brand")
        if product.sku:
            result.present.add("sku")
        if product.global_id:
            result.present.add("global_id")
        if product.price is not None:
            result.present.add("price")
        if product.currency:
            result.present.add("currency")
        if product.availability:
            result.present.add("availability")
        if product.has_rating:
            result.present.add("aggregate_rating")
        if product.has_review:
            result.present.add("review")
        result.warnings.extend(product.warnings)

    result.missing = set(FIELD_POINTS) - result.present
    result.signals.append(
        f"Found {len(products)} Product entity/entities across "
        f"{len(raw_nodes)} JSON-LD script block(s)."
    )
    if result.field_points:
        present_labels = [FIELD_POINTS[k][0] for k in result.present if k in FIELD_POINTS]
        result.signals.append("Fields present: " + ", ".join(present_labels))
    return result
