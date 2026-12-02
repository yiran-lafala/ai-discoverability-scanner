"""Optional LLM enrichment for specification richness.

Any OpenAI-compatible endpoint works (OpenAI, Azure-compatible gateways,
Volcengine Ark, local vLLM, etc.). Configuration via environment variables:

    LLM_API_KEY      (fallback: OPENAI_API_KEY)
    LLM_BASE_URL     (fallback: OPENAI_BASE_URL, default OpenAI)
    LLM_MODEL        (default: gpt-4o-mini)

If anything is missing or fails, callers silently fall back to heuristics.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass

import httpx

SYSTEM_PROMPT = (
    "You are an e-commerce SEO auditor evaluating whether a product page "
    "contains concrete, machine-extractable product facts (materials, "
    "dimensions, weight, ingredients, certifications, care instructions) "
    "versus vague marketing adjectives. Respond with strict JSON only."
)

USER_TEMPLATE = """Product page text:
\"\"\"
{excerpt}
\"\"\"

Score specification richness from 0 to 100. Penalize pages that only say
things like "premium", "luxurious", "ultra-soft" without hard facts.
Return exactly this JSON shape:
{{"score": <int 0-100>, "reasons": ["..."], "missing_attributes": ["..."]}}"""


@dataclass
class LLMVerdict:
    score: int
    reasons: list[str]
    missing_attributes: list[str]


def is_configured() -> bool:
    return bool(os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY"))


def evaluate_specs(excerpt: str, timeout: float = 25.0) -> LLMVerdict | None:
    api_key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    base_url = (
        os.getenv("LLM_BASE_URL")
        or os.getenv("OPENAI_BASE_URL")
        or "https://api.openai.com/v1"
    ).rstrip("/")
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")

    payload = {
        "model": model,
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_TEMPLATE.format(excerpt=excerpt)},
        ],
    }
    try:
        with httpx.Client(timeout=timeout) as client:
            resp = client.post(
                f"{base_url}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}"},
                json=payload,
            )
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
            data = json.loads(content)
        score = int(data["score"])
        if not 0 <= score <= 100:
            return None
        return LLMVerdict(
            score=score,
            reasons=[str(r) for r in data.get("reasons", [])][:5],
            missing_attributes=[
                str(m) for m in data.get("missing_attributes", [])
            ][:6],
        )
    except (httpx.HTTPError, KeyError, ValueError, json.JSONDecodeError):
        return None
