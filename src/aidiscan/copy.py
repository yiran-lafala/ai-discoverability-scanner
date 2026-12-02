"""Plain-English copy layer.

Merchants are business owners, not engineers. Every technical concept gets a
plain label, a "why you should care" explanation and an analogy. The raw
technical wording is preserved separately as a developer note.
"""

from __future__ import annotations

from .models import Finding, ScanReport

# --- Categories -------------------------------------------------------------

CATEGORY_COPY: dict[str, dict[str, str]] = {
    "structured": {
        "label": "Your hidden fact sheet for AI",
        "explain": (
            "Every web page can carry a hidden fact sheet that AI assistants read "
            "first — think of it as the nutrition label on food. It tells AI exactly "
            "what the product is, its brand, price and whether it is in stock. "
            "We check whether this sheet exists and whether it is filled in."
        ),
    },
    "specs": {
        "label": "The real facts shoppers ask about",
        "explain": (
            "Shoppers ask AI specific questions: what is it made of, how big is it, "
            "how much does it weigh, what are the ingredients. AI can only quote "
            "facts it can actually find — vague words like 'premium' or 'ultra-soft' "
            "cannot be verified. We check how many real, quotable facts your page contains."
        ),
    },
    "crawlers": {
        "label": "Can AI assistants walk through your door?",
        "explain": (
            "Every AI company sends a digital helper to read online stores. One "
            "innocent setting can accidentally lock the door on ChatGPT or Claude. "
            "We test the helpers from all the major AI companies and tell you, by "
            "name, exactly who is allowed in and who is turned away."
        ),
    },
    "brand": {
        "label": "One consistent name everywhere",
        "explain": (
            "AI gets confused when your name is spelled differently in the browser "
            "tab, on the page and in the hidden fact sheet. We check that your brand "
            "says the same thing everywhere, so AI knows it is really you."
        ),
    },
}

# --- Priorities -------------------------------------------------------------

PRIORITY_COPY: dict[str, str] = {
    "P0": "Fix this now",
    "P1": "Fix this week",
    "P2": "Worth fixing soon",
    "P3": "Small polish",
}

# --- Spec groups ------------------------------------------------------------

GROUP_COPY: dict[str, str] = {
    "materials": "what it is made of",
    "dimensions": "exact size and measurements",
    "weight": "how much it weighs",
    "ingredients": "ingredients, formula and volume",
    "certifications": "certifications and safety claims",
    "care": "care and usage instructions",
}

# --- AI helpers mapped to consumer brands -----------------------------------

BOT_COPY: dict[str, dict[str, str]] = {
    "GPTBot": {"brand": "ChatGPT", "company": "OpenAI", "detail": "the world's most-used AI assistant"},
    "OAI-SearchBot": {"brand": "ChatGPT Search", "company": "OpenAI", "detail": "ChatGPT's search mode that answers with shopping links"},
    "ChatGPT-User": {"brand": "ChatGPT", "company": "OpenAI", "detail": "when a ChatGPT user asks it to open a specific page"},
    "PerplexityBot": {"brand": "Perplexity", "company": "Perplexity", "detail": "the answer engine that cites and links stores"},
    "ClaudeBot": {"brand": "Claude", "company": "Anthropic", "detail": "Anthropic's AI assistant"},
    "Claude-Web": {"brand": "Claude", "company": "Anthropic", "detail": "Claude's built-in web reader"},
    "Google-Extended": {"brand": "Gemini", "company": "Google", "detail": "Google's AI, powering Gemini and AI overviews"},
    "Applebot-Extended": {"brand": "Apple Intelligence", "company": "Apple", "detail": "Siri and Apple Intelligence on iPhone and Mac"},
    "CCBot": {"brand": "Common Crawl", "company": "Independent", "detail": "the public data library many AI models learn from"},
    "Amazonbot": {"brand": "Amazon Alexa", "company": "Amazon", "detail": "Amazon's AI and Alexa answers"},
    "Bytespider": {"brand": "ByteDance AI", "company": "ByteDance", "detail": "the company behind TikTok"},
}

# --- Brand signal wording (raw signals come from brand.py) ------------------

BRAND_SIGNAL_PLAIN: dict[str, str] = {
    "JSON-LD brand and og:site_name disagree.":
        "The brand name used behind the scenes doesn't match the name shown when your store is shared.",
    "JSON-LD brand does not align with domain name.":
        "The brand name used behind the scenes doesn't match your store's web address.",
    "og:site_name does not align with domain name.":
        "The name shown when your store is shared doesn't match your web address.",
    "Page title does not clearly contain the product name.":
        "The text shown in the browser tab doesn't clearly mention the product.",
    "og:site_name meta tag is missing.":
        "Your store doesn't specify a name to show when links are shared.",
    "JSON-LD brand is missing.":
        "The behind-the-scenes summary doesn't name your brand.",
}

# --- Finding translation ----------------------------------------------------

_FIELD_PLAIN: dict[str, tuple[str, str]] = {
    "name": (
        "Your product name",
        "Add the exact product name to the hidden fact sheet, identical to the headline on the page.",
    ),
    "image": (
        "Your product photo",
        "Add the main product photo to the hidden fact sheet using its full web address.",
    ),
    "description": (
        "A real product description",
        "Write a few factual sentences in the hidden fact sheet — materials, specs and how it is used — not a slogan.",
    ),
    "brand": (
        "Your brand name",
        "Add your brand name to the hidden fact sheet so AI knows who makes the product.",
    ),
    "sku": (
        "Your internal product code",
        "Add the internal code you use to track the product (the SKU) to the hidden fact sheet.",
    ),
    "global_id": (
        "The universal product ID",
        "Add the product's universal ID (the barcode number or manufacturer part number). AI and Google use it to recognize the same product across every store.",
    ),
    "price": (
        "Your price",
        "Add the current selling price to the hidden fact sheet.",
    ),
    "currency": (
        "Which currency",
        "State the currency of the price, for example USD or EUR.",
    ),
    "availability": (
        "In stock or out of stock",
        "Say clearly whether the product is in stock, out of stock or available to pre-order.",
    ),
    "aggregate_rating": (
        "Your star rating",
        "Include your average star rating and how many reviews it is based on.",
    ),
    "review": (
        "Your customer reviews",
        "Include individual customer reviews — review text is exactly the kind of honest detail AI loves to quote.",
    ),
}


def _field_key_from_title(title: str) -> str | None:
    # Titles look like "JSON-LD missing: offers.price"
    if not title.startswith("JSON-LD missing:"):
        return None
    label = title.split(":", 1)[1].strip()
    inverse = {v[0]: k for k, v in _FIELD_PLAIN.items()}
    # Match against the raw labels used in scorer.FIELD_POINTS.
    from .jsonld_check import FIELD_POINTS

    for key, (raw_label, _pts) in FIELD_POINTS.items():
        if raw_label == label:
            return key
    return inverse.get(label)


def translate_finding(finding: Finding) -> dict[str, str]:
    title = finding.title
    plain_title = title
    plain_why = finding.detail
    plain_fix = finding.fix

    # 1. Missing fields on the hidden fact sheet.
    field_key = _field_key_from_title(title)
    if field_key and field_key in _FIELD_PLAIN:
        noun, fix = _FIELD_PLAIN[field_key]
        plain_title = f"The hidden fact sheet is missing {noun}"
        plain_why = (
            "AI assistants rely on this detail to answer shoppers confidently. "
            "When it is missing, they either skip the detail or recommend a store "
            "that provides it."
        )
        plain_fix = fix

    # 2. No hidden fact sheet at all.
    elif title == "No schema.org Product structured data":
        plain_title = "AI has no hidden fact sheet for this product"
        plain_why = (
            "When an AI assistant lands here it only sees marketing text. It has to "
            "guess your brand, price and stock status — and when AI is unsure, it "
            "recommends a competitor instead."
        )
        plain_fix = (
            "Ask your developer or SEO app to add the hidden fact sheet. On Shopify "
            "most modern themes include it automatically, so it is often just a "
            "setting or a free app. The technical note below contains a ready-to-use example."
        )

    # 3. Malformed value.
    elif title == "Malformed JSON-LD value":
        plain_title = "One detail in the hidden fact sheet is written in a format AI cannot read"
        plain_why = finding.detail
        plain_fix = (
            "Show the technical note to your developer; it is a small formatting fix "
            "in the product template."
        )

    # 4. Thin content.
    elif title == "Thin, unextractable product facts":
        plain_title = "Your page does not answer the questions shoppers ask AI"
        plain_why = (
            "We found only a couple of the basic facts shoppers ask about — materials, "
            "size, weight, ingredients, certifications and care. When AI cannot find "
            "the answer on your page, it finds a page that has it."
        )
        plain_fix = (
            "Add a simple 'Specifications' section with every fact you have — an "
            "ordinary table is perfect. The missing items are listed below."
        )

    # 5. Missing spec groups.
    elif title == "Specification groups missing":
        plain_title = "Some useful facts are missing from your page"
        plain_why = finding.detail
        plain_fix = (
            "Add the missing facts as clearly labeled rows in your specifications section."
        )

    elif title == "LLM-identified missing attributes":
        plain_title = "Useful details shoppers may be looking for"
        plain_why = finding.detail
        plain_fix = "Add these as clearly labeled, easy-to-find details on the page."

    # 6. Crawler problems.
    elif title == "Major AI crawlers blocked in robots.txt":
        plain_title = "Your store is turning away major AI assistants"
        plain_why = finding.detail
        plain_fix = (
            "This usually comes down to a few lines in one settings file. The "
            "technical note shows the exact lines; a developer can fix it in minutes, "
            "or a free SEO app can do it."
        )

    elif title == "Secondary AI crawlers blocked":
        plain_title = "Some AI assistants are being turned away"
        plain_why = finding.detail
        plain_fix = (
            "Decide deliberately whether you want these assistants to read your "
            "store; the technical note shows how to allow them."
        )

    elif title == "No sitemap declared in robots.txt":
        plain_title = "AI is not given a map of your store"
        plain_why = (
            "Without a store map, AI takes longer to discover your products and can "
            "miss some of them entirely."
        )
        plain_fix = (
            "Point AI to your store map (the sitemap). Most store platforms generate "
            "one automatically; your developer just needs to reference it."
        )

    elif title == "Product page is set to noindex":
        plain_title = "This page is quietly telling every AI and search engine to ignore it"
        plain_why = (
            "A hidden 'please ignore me' sign is switched on. If that is accidental, "
            "shoppers cannot find this page through Google or any AI assistant."
        )
        plain_fix = (
            "Remove the 'ignore me' setting from the product page template — your "
            "developer or SEO app can check this immediately."
        )

    elif title == "robots.txt unreachable":
        plain_title = "Your store has no public 'welcome rules' page"
        plain_why = finding.detail
        plain_fix = (
            "Publish a simple welcome-rules file even if it only points AI to your store map."
        )

    # 7. Brand mismatches.
    elif title == "Naming signal mismatch":
        plain_title = "Your brand name is inconsistent across the page"
        raw_signal = finding.detail.removeprefix("✗ ")
        plain_why = BRAND_SIGNAL_PLAIN.get(raw_signal, raw_signal)
        plain_fix = (
            "Pick one official spelling of your brand and use it in the browser tab, "
            "social labels and the hidden fact sheet."
        )

    return {
        "priority_words": PRIORITY_COPY.get(finding.priority, finding.priority),
        "plain_title": plain_title,
        "plain_why": plain_why,
        "plain_fix": plain_fix,
        "developer_note": finding.fix,
    }


def translate_report(report: ScanReport) -> dict:
    data = report.to_dict()
    for raw_category, live_category in zip(data["categories"], report.categories):
        copy = CATEGORY_COPY.get(raw_category["key"], {})
        raw_category["plain_label"] = copy.get("label", raw_category["label"])
        raw_category["plain_explain"] = copy.get("explain", "")
        raw_category["plain_findings"] = [
            translate_finding(f) for f in live_category.findings
        ]
    data["findings_plain"] = [translate_finding(f) for f in report.findings]
    data["priority_words"] = [
        PRIORITY_COPY.get(f.priority, f.priority) for f in report.findings
    ]
    data["bots"] = [
        {
            "user_agent": ua,
            "brand": info["brand"],
            "company": info["company"],
            "detail": info["detail"],
        }
        for ua, info in BOT_COPY.items()
    ]
    data["groups_plain"] = GROUP_COPY
    return data
