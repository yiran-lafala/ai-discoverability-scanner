# AI Discoverability Scanner (`aidiscan`)

A free CLI that takes a store URL and, in seconds, returns an **AI Discoverability
Score (0–100)** plus a **prioritized fix list** showing how well that product page
can be found and cited by AI answer engines — ChatGPT, Perplexity, Claude, Gemini
and the crawlers behind them.

It is deliberately a small, cheap MVP: an acquisition and demand-validation hook
for a paid monitoring product. Merchants run it, see accurate results, leave an
email, and convert downstream.

---

## What it checks

| Category | Weight | What is measured |
| --- | --- | --- |
| **Structured data (JSON-LD)** | 40 | `schema.org/Product` block existence and completeness: `brand`, `sku`, `gtin`/`mpn`, `offers.price`, `priceCurrency`, `availability`, `aggregateRating`, `review` |
| **Specification richness** | 25 | Concrete, extractable facts — materials, dimensions, weight, ingredients/volume, certifications, care instructions — vs vague prose ("premium", "luxurious", "ultra-soft") |
| **AI crawler accessibility** | 25 | `robots.txt` rules for GPTBot, OAI-SearchBot, PerplexityBot, ClaudeBot, Google-Extended, Applebot-Extended, CCBot, Amazonbot, Bytespider; sitemap declaration; `noindex` detection |
| **Brand consistency** | 10 | Canonical naming across title, `og:site_name`, JSON-LD brand and domain |

Every finding is labeled **P0–P3**, explains the impact, and gives a concrete fix
(including a copy-pasteable JSON-LD example). Scores are compared against a
category benchmark.

---

## Quick start

Requirements: [uv](https://docs.astral.sh/uv/) and Python 3.11+.

```bash
# from the project root
uv sync

# scan a store root — sitemap is parsed and a representative product page is picked
uv run aidiscan scan https://example-store.com --vertical beauty

# or scan one specific product URL
uv run aidiscan scan https://example-store.com/products/serum --vertical beauty
```

### Outputs

```bash
# machine-readable JSON
uv run aidiscan scan https://example-store.com --json > report.json

# terminal report plus a Markdown file
uv run aidiscan scan https://example-store.com --md report.md
```

### Web version (shareable page with email capture)

```bash
# serve the landing page locally
uv run aidiscan web --host 0.0.0.0 --port 8000
# open http://127.0.0.1:8000
```

The page offers a URL input (with vertical selector), renders the full report
in-browser, and collects emails into `leads.csv`. Prefilled links are supported:
`/?url=store.com&vertical=beauty`. To turn this into a public Reddit link,
follow [DEPLOY.md](DEPLOY.md) (free Render/Railway/Fly deployment via Docker).

The page also includes a long-form **"How AI search actually works"** education
section: consumer adoption statistics, the five-step retrieval-augmented
generation pipeline in plain English, and an honest channel-by-channel table
covering Amazon, Etsy, Walmart and TikTok Shop (what AI can cite, what sellers
control, and what the platforms control). A dedicated **"Each AI reads the web
differently"** section explains, per engine (ChatGPT, Perplexity, Claude, Gemini,
Apple Intelligence, Common Crawl), where its facts come from and what it weighs
when choosing sources, and maps all eleven technical helpers to their consumer
brands. A **"Where our numbers come from"** section documents the four source
types (official docs, independent research, citation audits, our own live scans)
and states plainly that third-party percentages are dated estimates, not official
formulas. All long-form content is written as short bullets and cards for quick
scanning rather than paragraphs. Every statistic links to a real, verifiable source. A standalone
Markdown version ready for posting lives in
[`docs/ai-search-explained.md`](docs/ai-search-explained.md).

### Batch scan (the 20-store validation)

```bash
# input file: each line is "vertical,url" (or just a URL); # comments allowed
uv run aidiscan batch examples/sample_sites.csv --out batch_out
```

Produces, per store, a full JSON report, plus `batch_summary.csv` and
`batch_summary.md` for ranking and posting. Every batch run updates the local
benchmark with real observations.

### Benchmark

```bash
uv run aidiscan benchmark
```

The shipped seed values are labeled reference estimates. Real observations are
persisted in `~/.aidiscan/benchmark.json` and merged on top, so the benchmark
becomes your own dataset after the first batch.

---

## Optional LLM enrichment

The spec-richness engine works fully offline with keyword heuristics. If an
OpenAI-compatible endpoint is configured, the LLM score is blended 50/50 with the
heuristic and its reasons are attached.

```bash
export LLM_API_KEY="sk-..."
export LLM_BASE_URL="https://api.openai.com/v1"   # or Ark / vLLM / any compatible gateway
export LLM_MODEL="gpt-4o-mini"
uv run aidiscan scan https://example-store.com
```

Fallback `OPENAI_API_KEY` / `OPENAI_BASE_URL` are also honored. Any failure
silently falls back to heuristics; disable with `--no-llm`.

---

## Scoring details

- **Structured data (40):** 10 points for any valid Product block, plus up to 30
  for field completeness (weighted by how strongly answer engines use each field).
- **Specifications (25):** six attribute groups, each worth 3.5 points; 2 points
  for a structured spec container (table/dl/spec section); 2 points for meaningful
  content volume; fluff-heavy thin pages are penalized.
- **Crawlers (25):** major AI bots 3 points each, secondary bots 1 point each;
  2 points for a declared sitemap; 2 points for not being `noindex`.
- **Brand (10):** pairwise agreement across the four naming sources, with
  substring matching for joined domain names.

Grades: **A** ≥ 90 · **B** ≥ 80 · **C** ≥ 70 · **D** ≥ 50 · **F** < 50.
The `scan` command exits `2` for scores below 50, which makes it usable in CI.

---

## Project layout

```
src/aidiscan/
├── cli.py            # click commands: scan / batch / benchmark
├── fetcher.py        # httpx client (redirects, retries, compression handling)
├── sitemap.py        # sitemap index parsing + product URL discovery
├── robots.py         # robots.txt parser + AI bot registry
├── jsonld_check.py   # Product JSON-LD detection and field completeness
├── specs.py          # offline spec-richness heuristics
├── llm.py            # optional OpenAI-compatible LLM enrichment
├── brand.py          # naming consistency
├── meta_robots.py    # noindex meta/header detection
├── scorer.py         # weighted scoring + finding assembly
├── service.py        # core scan pipeline shared by CLI and web
├── benchmark.py      # seed + user benchmark store
├── report.py         # rich terminal / JSON / Markdown rendering
├── web/              # FastAPI app + single-page frontend (input, report, leads)
└── data/             # seed benchmark data
tests/                # offline tests on local fixtures (no network)
examples/             # 20-store candidate list and batch demo
```

Run the tests:

```bash
uv run pytest
```

---

## Validation plan and next steps

1. Run the 20 real stores in `examples/sample_sites.csv` (beauty / pet / home)
   and confirm the score separates strong pages from weak ones.
2. Post the anonymized findings to r/shopify and r/dropship with real data;
   watch for sellers asking "how do I test my store?".
3. If inbound requests appear, build the minimal web version (input box + report
   + email capture). If not, pivot — the cost is one to two weeks.
4. Only after validation, build the paid continuous-monitoring module.
