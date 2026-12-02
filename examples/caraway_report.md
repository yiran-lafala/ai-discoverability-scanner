# AI Discoverability Report — carawayhome.com

- **Score:** 68.5 / 100 (Grade **D**)
- **Scanned URL:** https://carawayhome.com/products/cookware-sets
- **Vertical:** home
- **Scanned at (UTC):** 2026-12-01T08:33:46+00:00
- **Benchmark:** home average 66.2 (n=10); this store beats **60%** of the sample.

## Category scores

| Category | Score | % |
| --- | --- | --- |
| Structured data (JSON-LD) | 20.0/40 | 50.0% |
| Specification richness | 21.5/25 | 86.0% |
| AI crawler accessibility | 25.0/25 | 100.0% |
| Brand consistency | 2.0/10 | 20.0% |

## Prioritized fix list

### [P1] JSON-LD missing: gtin or mpn global identifier

Recommended Product field is absent or unparseable.

**Fix:** Add at least one global identifier: gtin13/gtin14/gtin12/gtin8 or 'mpn'. AI agents and Google Merchant use these to resolve products across sites.

_Potential upside: ~5 points_

### [P1] JSON-LD missing: brand

Recommended Product field is absent or unparseable.

**Fix:** Add brand as {"@type": "Brand", "name": "..."} inside the Product block.

_Potential upside: ~5 points_

### [P1] JSON-LD missing: offers.price

Recommended Product field is absent or unparseable.

**Fix:** Add a numeric offers.price (string digits allowed, e.g. "29.99") inside an Offer object.

_Potential upside: ~4 points_

### [P1] JSON-LD missing: offers.availability

Recommended Product field is absent or unparseable.

**Fix:** Add offers.availability as a full schema URL: https://schema.org/InStock, OutOfStock or PreOrder.

_Potential upside: ~4 points_

### [P1] JSON-LD missing: offers.priceCurrency

Recommended Product field is absent or unparseable.

**Fix:** Add offers.priceCurrency as an ISO-4217 code such as USD or EUR.

_Potential upside: ~3 points_

### [P2] Specification groups missing

Missing: Ingredients / formula / volume

**Fix:** Add labeled rows for the missing facts to the specifications table.

_Potential upside: ~6 points_

### [P2] JSON-LD missing: sku / productID

Recommended Product field is absent or unparseable.

**Fix:** Expose the internal SKU via the 'sku' field in JSON-LD.

_Potential upside: ~4 points_

### [P2] JSON-LD missing: review

Recommended Product field is absent or unparseable.

**Fix:** Expose individual Review objects; review text is high-value training and answer material.

_Potential upside: ~1 points_

### [P3] Naming signal mismatch

✗ JSON-LD brand is missing.

**Fix:** Align the name across title, og:site_name, JSON-LD brand and domain; use one canonical spelling everywhere.

### [P3] Naming signal mismatch

✗ Page title does not clearly contain the product name.

**Fix:** Align the name across title, og:site_name, JSON-LD brand and domain; use one canonical spelling everywhere.

## Detection signals

**Structured data (JSON-LD)**

- Found 1 Product entity/entities across 5 JSON-LD script block(s).
- Fields present: aggregateRating, image, name, description

**Specification richness**

- ✓ Materials & composition: matched 'Materials'
- ✓ Dimensions & size: matched 'Dimensions'
- ✓ Weight: matched 'Weight'
- ✗ Ingredients / formula / volume: no extractable signal
- ✓ Certifications & compliance: matched 'Certified'
- ✓ Care & usage instructions: matched 'Care'
- ✓ Structured spec container present (table/dl/spec section).
- ✓ Substantial on-page text (1153 words).
- Summary: 5/6 spec groups, 8 fluff words, 1153 words.

**AI crawler accessibility**

- GPTBot: allowed
- OAI-SearchBot: allowed
- ChatGPT-User: allowed
- PerplexityBot: allowed
- ClaudeBot: allowed
- Claude-Web: allowed
- Google-Extended: allowed
- Applebot-Extended: allowed
- CCBot: allowed
- Amazonbot: allowed
- Bytespider: allowed

**Brand consistency**

- ✗ JSON-LD brand is missing.
- ✓ og:site_name aligns with domain name (+2).
- ✗ Page title does not clearly contain the product name.
