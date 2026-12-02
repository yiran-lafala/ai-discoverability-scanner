# AI Discoverability Report — nativepet.com

- **Score:** 85.0 / 100 (Grade **B**)
- **Scanned URL:** https://nativepet.com/products/probiotics
- **Vertical:** pet
- **Scanned at (UTC):** 2026-12-01T08:31:07+00:00
- **Benchmark:** pet average 58.0 (n=8); this store beats **100%** of the sample.

## Category scores

| Category | Score | % |
| --- | --- | --- |
| Structured data (JSON-LD) | 36.0/40 | 90.0% |
| Specification richness | 18.0/25 | 72.0% |
| AI crawler accessibility | 25.0/25 | 100.0% |
| Brand consistency | 6.0/10 | 60.0% |

## Prioritized fix list

### [P2] Specification groups missing

Missing: Materials & composition; Dimensions & size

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

### [P2] Malformed JSON-LD value

offers.availability should be a full schema.org URL such as https://schema.org/InStock

**Fix:** Correct the value in the product template so it matches the schema.org type.

### [P3] Naming signal mismatch

✗ JSON-LD brand does not align with domain name.

**Fix:** Align the name across title, og:site_name, JSON-LD brand and domain; use one canonical spelling everywhere.

### [P3] Naming signal mismatch

✗ og:site_name does not align with domain name.

**Fix:** Align the name across title, og:site_name, JSON-LD brand and domain; use one canonical spelling everywhere.

## Detection signals

**Structured data (JSON-LD)**

- Found 1 Product entity/entities across 1 JSON-LD script block(s).
- Fields present: name, image, offers.availability, offers.priceCurrency, description, brand, aggregateRating, gtin or mpn global identifier, offers.price

**Specification richness**

- ✗ Materials & composition: no extractable signal
- ✗ Dimensions & size: no extractable signal
- ✓ Weight: matched 'weight'
- ✓ Ingredients / formula / volume: matched 'ingredient'
- ✓ Certifications & compliance: matched 'certified'
- ✓ Care & usage instructions: matched 'care'
- ✓ Structured spec container present (table/dl/spec section).
- ✓ Substantial on-page text (2546 words).
- Summary: 4/6 spec groups, 3 fluff words, 2546 words.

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

- ✓ JSON-LD brand matches og:site_name (+3).
- ✗ JSON-LD brand does not align with domain name.
- ✗ og:site_name does not align with domain name.
- ✓ Product name is reflected in the page title (+3).
