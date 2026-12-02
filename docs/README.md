# Docs

This folder holds the long-form guide and the screenshots used in the README and
landing page.

## Guide

- [`ai-search-explained.md`](ai-search-explained.md) — standalone, ready-to-post
  Markdown version of the "How AI search actually works" guide.

## Screenshots

All 12 images are tracked in this repository's local git history and included in
the distribution tarball. They are captured from the running web app.

| File | What it shows |
| --- | --- |
| `landing.png` | Plain-English landing page hero |
| `report.png` | Caraway plain-English report |
| `guide.png` | Education guide: stat cards and the start of the pipeline |
| `channels.png` | The channel-by-channel table and final chapter |
| `pipeline.png` | The five-step pipeline, second half |
| `sources.png` | Citation list and FAQ |
| `engines_chatgpt.png` | ChatGPT engine block |
| `engines_botmap.png` | The eleven-helper to brand mapping table |
| `provenance.png` | Data-source cards and the ChatGPT block |
| `nativepet_web.png` | Native Pet web report, score 85 / B |
| `caraway_web.png` | Caraway web report, score 68.5 / D |
| `mobile_guide.png` | Mobile view of the education section |

## Regenerating the screenshots

Run the app and capture the relevant viewport (the project uses a headless
Chrome via the Chrome DevTools Protocol):

```bash
uv run aidiscan web --host 127.0.0.1 --port 8000
# then open http://127.0.0.1:8000 and capture the page
```
