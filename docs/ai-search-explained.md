# How AI Search Actually Works — and What It Means for Your Online Store

*A plain-English guide for e-commerce sellers. Every statistic links to a source you can verify.*

## 1. The way people shop has already shifted

A few years ago, every purchase started with a row of blue links. Today, a fast-growing share starts with a question to an AI assistant.

- **47%** of online shoppers used AI somewhere in their most recent purchase journey, and **64%** expect to use an AI shopping agent within two years — [PYMNTS Global Digital Shopping Index, May 2026](https://www.pymnts.com/wp-content/uploads/2026/06/PYMNTS-Intelligence-Global-Digital-Shopping-Index-June-2026.pdf)
- **~74%** of shoppers now use AI during product discovery — [NielsenIQ, Aug 2026](https://nielseniq.com/global/en/news-center/2026/74-of-shoppers-use-ai-for-discovery-niq-showcases-what-that-means-for-the-consumer-purchase-journey-in-new-report/)
- ChatGPT's share of product research went from **2% to 30%** in two years — [PYMNTS](https://www.pymnts.com/wp-content/uploads/2026/06/PYMNTS-Intelligence-Global-Digital-Shopping-Index-June-2026.pdf)
- Google AI Overviews now appear in **85% of US e-commerce searches** and reach over **2.5 billion people a month** — [BrightEdge, Nov 2026](https://videos.brightedge.com/stagging-files/BrightEdge-Holiday-Shopping-AI-Search-Research-November-2026.pdf)
- ChatGPT handles **50 million shopping questions a day**; buyers it sends convert at **14.2% vs 2.8%** from regular Google clicks — [SellerApp, 2026](https://www.sellerapp.com/blog/your-listings-are-invisible-to-a-million-amazon-llm-search-shoppers-and-your-competitors-know-it/)
- **64–71%** of AI Overview sessions end without a click — being inside the answer is the new position #1 — [TideFlow, 2026](https://www.aigcmkt.com/en/google-ai-overviews-statistics.html)

A balanced view: an AlixPartners survey of 9,000+ US shoppers found only **10% currently begin** product search with AI. The shift is real but still early — which is why fixing things now is cheap and category answers are not yet locked up by big brands.

## 2. What happens in the seconds after a shopper asks a question

The method behind ChatGPT, Perplexity, Gemini and Claude has an academic name — **retrieval-augmented generation (RAG)**, first proposed in a 2020 research paper that later won a NeurIPS award: [Lewis et al., 2020](https://proceedings.neurips.cc/paper/2020/file/6b493230205f780e1bc26945df7481e5-Paper.pdf).

In plain terms, it is an **open-book exam**: the AI does the writing, but every fact comes from pages it is allowed to look at.

1. **Understand the real question.** The AI rewrites one casual question into several sub-questions (Google calls this "fan-out"). "A gift for my dog" becomes searches about size, safety, materials and budget.
2. **Go to its library, not the live internet.** The AI searches a pre-built library of pages its digital helpers have already visited. A page the helper was blocked from reading never enters the library.
3. **Pick the pages that truly answer.** Extracts are compared by how directly, factually and clearly they answer. Only about **15% of fetched pages** make the final cut.
4. **Write one original answer.** The AI writes a new, conversational answer from the chosen extracts and resolves contradictions.
5. **Show its sources.** Each claim is attached to the page it came from. Those citation links are the door through which a shopper walks to reach your store. No citation means no visit.

## 3. Each AI reads the web differently

Same plain-English answers, different sources and ranking logic behind the scenes.

| AI | Where facts come from | What it weighs most |
|---|---|---|
| **ChatGPT** | Bing's index plus OpenAI's own collection; only ~46% of questions trigger a live search; shopping data also via platform catalogs and direct merchant feeds | Stock, price, quality, whether the seller is the maker or primary seller; direct, current answers |
| **Perplexity** | Its own index of 200B+ pages plus Bing; live search on every question; pages split into separately scored passages | Direct answer to the exact question, then freshness, source trust, and corroboration across sources |
| **Claude** | A separate search tool supplies snippets; another tool reads full pages on request; runs chains of progressive searches | How well each snippet answers the current sub-question; citations on every claim |
| **Gemini** | Google's index, Knowledge Graph and Shopping Graph; one question fans out into parallel sub-searches | Classic SEO fundamentals, passage-level clarity, entity recognition, structured product data |
| **Apple Intelligence** | Apple's own helper feeds Siri, Spotlight and Safari | User engagement, relevance, link quality, approximate location, page design — no fixed order |
| **Common Crawl** | Not a consumer product; a free monthly archive of ~2B pages many models train on | How well-linked a page is; strictly respects site owners' rules |

The technical helpers map to brands like this: GPTBot, OAI-SearchBot and ChatGPT-User serve ChatGPT; PerplexityBot serves Perplexity; ClaudeBot and Claude-Web serve Claude; Google-Extended is the Gemini grounding/training control; Applebot-Extended controls Apple Intelligence training; CCBot builds Common Crawl; Amazonbot feeds Alexa; Bytespider is TikTok/ByteDance. Blocking one helper costs you that whole audience.

## 4. Why some stores get cited — the four things that matter

- The AI must be **allowed through the door** (not blocked).
- It must find a **complete hidden fact sheet** about the product.
- It must read **real specifics instead of adjectives** (material, size, weight, ingredients, certifications).
- It must recognize **one consistent brand name** across the page.

Fail any one of these and a competitor who passes gets the citation — often for months, because the same answer is shown to every shopper who asks the same question.

## 5. The honest picture on Amazon, Etsy, Walmart and TikTok Shop

AI does cite marketplaces — but each platform has made very different choices about who it lets in, and the technical settings belong to the platform, not the seller.

| Channel | Can AI cite it? | What you control | What you cannot control |
|---|---|---|---|
| **Your own store (DTC)** | Yes — every assistant | Door settings, hidden fact sheet, content, names, reviews | Nothing — it is yours |
| **Amazon** | Rarely in ChatGPT (0.1% of answers); more in Perplexity (17.4%) and Google AI Overviews (12.4%) | Listing content, images, price, reviews, ads | Amazon blocked 47 AI bots starting Nov 2025; its page template and door rules are its own |
| **Etsy** | Yes — a dedicated Etsy app inside ChatGPT, plus Copilot and Google | Listing quality, tags, photos, reviews | The app, feed and syndication are operated by Etsy |
| **Walmart** | Yes — its "Sparky" assistant is an app inside ChatGPT and a Google partner | Listings, content, pricing | Platform rules and app infrastructure |
| **TikTok Shop** | An in-app AI assistant (Oct 2026); discovery stays inside TikTok | Product feed, videos, creator partnerships | A closed loop; external AI assistants are not linked out |

The story behind the numbers: in the same week ChatGPT launched shopping research in late 2025, Amazon changed its settings to block OpenAI's helpers — in a sample of **391,073 AI citations**, Amazon appeared just **six times** in ChatGPT answers. Google and Bing still have long-standing access, which is why Amazon shows up there. Etsy went the opposite direction and became ChatGPT's first shopping partner ([Retail Dive](https://www.retaildive.com/news/etsy-debuts-chatgpt-app-ai-conversational-search/820083/)); Walmart built a branded app; TikTok chose to keep the conversation inside its own app ([Nudge](https://www.nudgenow.com/blogs/tiktok-ai-shopping-assistant-buy-direct)).

On every marketplace, your real lever is the quality of listings and feeds inside the seller portal — a different checklist from the technical audit on a page you own.

## 6. What this means in money and time

When two-thirds of AI answer sessions end without a click, the battle is no longer about ranking first among ten blue links — it is about being one of the few sources the AI actually names. NielsenIQ puts it plainly: **"visibility is the new availability."**

Shoppers AI sends have already been pre-sold during a research conversation, which is why they convert at several times the ordinary rate. Wait too long, and the category answer becomes settled around competitors who got there first.

## Sources

1. Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, NeurIPS 2020 — https://proceedings.neurips.cc/paper/2020/file/6b493230205f780e1bc26945df7481e5-Paper.pdf
2. OpenAI — Buy it in ChatGPT — https://openai.com/zh-Hans-CN/index/buy-it-in-chatgpt/
3. PYMNTS Intelligence — Global Digital Shopping Index, May 2026 — https://www.pymnts.com/wp-content/uploads/2026/06/PYMNTS-Intelligence-Global-Digital-Shopping-Index-June-2026.pdf
4. NielsenIQ — 74% of shoppers use AI for discovery, Aug 2026 — https://nielseniq.com/global/en/news-center/2026/74-of-shoppers-use-ai-for-discovery-niq-showcases-what-that-means-for-the-consumer-purchase-journey-in-new-report/
5. NielsenIQ Consumer Outlook, Oct 2026 — https://nielseniq.com/global/en/news-center/2026/consumer-outlook-55-percent-of-consumers-now-use-ai-during-product-discovery/
6. SellerApp — AI search and what buyers find, 2026 — https://www.sellerapp.com/blog/your-listings-are-invisible-to-a-million-amazon-llm-search-shoppers-and-your-competitors-know-it/
7. AI Search Tools — marketplace listings in ChatGPT — https://ai-search-tools.com/guides/ai-shopping-visibility-for-marketplace-sellers-can-amazon-and-etsy-listings-get-cited-in-chatgpt-in-2026
8. Suff Digital — which AI engines link to Amazon, Sep 2026 — https://www.suffdigital.com/resources/data-studies/ai-shopping-answers-link-amazon
9. Retail Dive — Etsy app in ChatGPT, May 2026 — https://www.retaildive.com/news/etsy-debuts-chatgpt-app-ai-conversational-search/820083/
10. Nudge — TikTok AI shopping assistant, 2026 — https://www.nudgenow.com/blogs/tiktok-ai-shopping-assistant-buy-direct
11. BrightEdge — holiday shopping AI research, Nov 2026 — https://videos.brightedge.com/stagging-files/BrightEdge-Holiday-Shopping-AI-Search-Research-November-2026.pdf
12. Botify — ACP vs UCP — https://www.botify.com/blog/acp-vs-ucp
13. Mihir Naik — how AI search generates answers — https://www.mihirnaik.com/guide/how-ai-search-generates-answers
14. The Wise Marketer — AI from search to purchase influence — https://thewisemarketer.com/snipp-research-says-ai-is-moving-from-product-search-to-purchase-influence/
