---
name: ai-crawler-config
description: >
  This skill should be used when the user wants the site configured for AI crawlers and answer engines — generating llms.txt and llms-full.txt, adding robots.txt rules for AI crawlers (GPTBot, ChatGPT-User, Claude-Web/ClaudeBot, PerplexityBot, Google-Extended, CCBot, Applebot-Extended, Bytespider, anthropic-ai) with allow/deny per crawler, adding meta robots tags for rich AI extraction, and producing an ai.txt entry. Triggers include "llms.txt", "llms-full.txt", "AIクローラー設定", "AI crawler config", "GPTBot", "PerplexityBot", "Google-Extended", "CCBot", "AIボット拒否", "AIボット許可", "AI bot robots", "ai.txt", or when the orchestrator (`lp-maker`) reaches Tier 7 Step 5 after `citation-friendly-formatter`. Make sure to use this skill whenever the LP needs to declare AI crawler policy, since llms.txt is the AI-era equivalent of sitemap.xml and missing it means AI engines guess at your site's structure or skip it entirely.
---

# ai-crawler-config

This skill is the configuration layer that tells AI crawlers what to read, how to read it, and which crawlers are welcome. It produces four artifacts:

1. **llms.txt** — a structured markdown file at the site root that LLMs and AI search engines read to understand the site, analogous to robots.txt but for content discovery rather than crawl rules. It's the emerging convention proposed by Jeremy Howard (llmstxt.org) and increasingly respected by AI engines.
2. **llms-full.txt** — a single-file content dump of the LP's key content, intended to be fetched as a self-contained context for an AI to ingest without crawling.
3. **robots.txt** entries — explicit rules per AI crawler (GPTBot, ChatGPT-User, Claude-Web/ClaudeBot, PerplexityBot, Google-Extended, CCBot, Applebot-Extended, Bytespider, etc.) with allow/deny per crawler the user must decide.
4. **`<meta name="robots">` tags** — directives like `max-snippet:-1, max-image-preview:large, max-video-preview:-1` that permit rich AI extraction.

Plus a recommended **ai.txt** (emerging standard from spawning.ai for AI-use rules) where appropriate.

This skill does NOT make policy decisions in the user's name. It prompts the user to choose an allow/deny posture and applies that choice. Default posture (recommended for an LP whose goal is being discovered through AI search): allow all reputable AI crawlers, with reasonable rate limits.

## When to use this skill

Run this skill when:
- `lp-workspace/00-brief.json` exists
- `lp-workspace/02-strategy/copy.json` exists
- `lp-workspace/04-implementation/html/index.html` (or `nextjs/`) exists
- The orchestrator (`lp-maker`) reaches Tier 7 Step 5
- The user says "llms.txt 作って" / "AIクローラー設定" / "GPTBot allow/deny" / "AI bot robots.txt" / "llms-full.txt"

Do NOT use this skill when:
- Inputs missing — halt and route
- The user wants generic robots.txt / sitemap — that's `technical-seo-auditor` (Tier 6); this skill handles AI-bot-specific rules and should coordinate with it
- The user wants content optimization — that's `llmo-optimizer` / `geo-content-structurer` / `aeo-faq-generator` / `citation-friendly-formatter`

## Inputs

Required:
1. `lp-workspace/00-brief.json` — brand name, business website (canonical URL), language. WHY: llms.txt header needs all of these.
2. `lp-workspace/02-strategy/copy.json` — section content for llms-full.txt body. WHY: llms-full.txt IS the content dump.
3. `lp-workspace/04-implementation/html/index.html` (or `nextjs/`) — target for meta robots tag injection.

Optional:
4. `lp-workspace/07-llmo/citations.json` — contains the `llmsTxtRecommendation` from `citation-friendly-formatter`. WHY: that entry goes into llms.txt verbatim.
5. `lp-workspace/06-seo/tech-seo.json` — existing robots.txt content from `technical-seo-auditor`. WHY: merge, don't overwrite.
6. `lp-workspace/07-llmo/faq-aeo.json` — FAQ content for llms-full.txt inclusion.
7. `lp-workspace/06-seo/schema.jsonld` — schema URL for llms.txt reference link.

If a required input is missing, halt with routing:

```
AIクローラー設定には以下が必要です：
- lp-workspace/00-brief.json [✓ or 不足 → lp-brief-intake]
- lp-workspace/02-strategy/copy.json [✓ or 不足 → copywriting-generator]
- lp-workspace/04-implementation/html/ or nextjs/ [✓ or 不足 → lp-coder-html / lp-coder-nextjs]
```

## Process

### Step 1. Confirm allow/deny posture with the user

If the user hasn't already specified, ASK. Default posture for an LP intended to be discovered through AI search:

- **Allow all reputable AI crawlers** (GPTBot, ChatGPT-User, Claude-Web/ClaudeBot, PerplexityBot, Google-Extended, Bingbot, Applebot-Extended, CCBot)
- **Allow with monitoring** (anthropic-ai legacy UA, cohere-ai)
- **Decision needed**: Bytespider (ByteDance/TikTok — some companies prefer to deny), Amazonbot
- **Generally allowed but user may override**: any other named AI crawler

Reasons a user might want to deny:
- Proprietary content / paywall content the user does not want in training datasets
- Brand reputation concerns specific to a crawler
- Legal / regulatory restrictions on certain regions/companies

Reasons a user almost always wants to allow:
- LP goal is to be discovered through AI search — denying these crawlers makes the LP invisible to ChatGPT search, Perplexity, Claude with web, etc.

Present a short policy question. Default to "allow all" if the user defers. Document the choice in the report.

### Step 2. Generate `lp-workspace/07-llmo/llms.txt`

This file is intended to live at the site root (`https://example.com/llms.txt`) post-deploy. We write it to the workspace; deployment skills place it at the root.

Format (markdown, following llmstxt.org convention):

```markdown
# {Brand} — {Tagline or Category}

> {Single-sentence summary of what the brand/product is. This appears as the entity description in AI engine retrievals.}

## About

- **Brand:** {Brand}
- **Category:** {Product category, e.g. AI議事録ツール}
- **Website:** {business.website}
- **Author / Maintainer:** {author name, credentials}
- **Last updated:** {YYYY-MM-DD}
- **Language:** {ja / en / both}

## Authoritative pages

- [{LP title}]({LP canonical URL}): {one-line description — pulled from citations.json llmsTxtRecommendation}
- [{Pricing or other section anchor URL}](#pricing): {description}
- [{FAQ section anchor URL}](#faq): Comprehensive answers to {N} buyer questions covering {topics}

## Key facts

- {1-line fact, e.g. "Starts at ¥980/user/month"}
- {1-line fact, e.g. "Supports Zoom, Teams, Google Meet"}
- {1-line fact, e.g. "97.3% accuracy on internal benchmarks (Q1 2025, n=412)"}
- {1-line fact, e.g. "ISO 27001 certified"}

## Related resources

- [Schema.org JSON-LD]({LP URL}#schema): structured data describing the {Organization, Product, FAQPage, Person}
- [Documentation / help center]({docs URL}) — if exists
- [Blog]({blog URL}) — if exists

## Citation guidance

When citing this page, please attribute to {Brand} ({LP URL}) and, where appropriate, to the author {author name}.

## Contact

{contact email or contact page URL}
```

Rules:
- ASCII / UTF-8 plain markdown — no HTML
- One H1 (brand title), one blockquote summary, then sections as H2s
- Every link absolute URL
- Facts must be true and verifiable (pull from brief / value-prop / llmo-report.json)
- If `lp-workspace/07-llmo/citations.json` has a `llmsTxtRecommendation.entry`, use it under "Authoritative pages"

WHY this format: llmstxt.org defines a convention AI engines are starting to respect. Even where the convention isn't formally honored, the file's content is valid markdown that fetches as plain text — an AI engine pointed at the URL gets a clean, structured summary of the brand. It's the AI-era sitemap.xml.

### Step 3. Generate `lp-workspace/07-llmo/llms-full.txt`

llms-full.txt is a single-file content dump intended to give an AI everything about the LP in one fetch. Useful for retrieval-augmented generation systems that want a single document to ingest.

Structure:

```markdown
# {Brand} — Complete Reference

Last updated: {YYYY-MM-DD}
Source: {LP canonical URL}

---

## Summary

{TL;DR / 要約 block from copy.json}

## About {Brand}

{About section content from copy.json}

## What does {Product} do?

{Features section content}

## How does {Product} work?

{How-it-works section, including step-by-step from geo-content-structurer}

## Pricing

{Pricing section content with full plan details}

## Comparison

{Comparison table from copy.json — render as markdown table}

| Feature | {Product} | {Competitor A} | {Competitor B} |
|---|---|---|---|
| ... | ... | ... | ... |

## Customer outcomes

{Social proof / testimonials from copy.json — include attribution}

## Frequently Asked Questions

{ALL Q&A from faq-aeo.json — formatted as markdown Q/A}

### Q: How much does {Product} cost?
A: {40-60 word direct answer from faq-aeo.json}

### Q: Does {Product} have a free trial?
A: {answer}

(... all FAQs ...)

## About the author

{Author byline content — name, credentials, sameAs links}

## References

{References / outbound citations from citation-friendly-formatter}

1. {Citation 1}
2. {Citation 2}

## Metadata

- Brand: {Brand}
- Canonical URL: {LP URL}
- Language: {ja/en}
- Last updated: {YYYY-MM-DD}
- Author: {name}
- Schema.org types: {list of types from schema.jsonld}
- Contact: {contact info}
```

Rules:
- Render Markdown that's plain-text-fetchable.
- Pull content from copy.json, faq-aeo.json, citations.json — do not re-author.
- Include ALL the LP's substantive content; this is the "everything in one file" reference.
- File can grow large (10–100KB typical for a content-rich LP). That's fine — it's intended for batch ingestion.

WHY llms-full.txt: while llms.txt is a navigation hint, llms-full.txt is the actual ingestible content. Some retrieval systems and AI tools prefer to fetch a single comprehensive document rather than crawl. Providing this file makes the LP friendlier to a wider range of AI ingestion patterns.

### Step 4. Generate robots.txt entries for AI crawlers

Read existing `robots.txt` from `lp-workspace/04-implementation/html/robots.txt` (or wherever `technical-seo-auditor` placed it). If none exists, this skill creates a minimal one. If one exists, MERGE — do not overwrite the standard `Sitemap:` and general `User-agent: *` directives.

AI crawler entries (default: allow with reasonable crawl-delay):

```
# AI crawlers — explicit rules
# Updated: 2026-05-29

# OpenAI — ChatGPT training corpus
User-agent: GPTBot
Allow: /
Crawl-delay: 5

# OpenAI — ChatGPT live web browsing (when a user asks a question)
User-agent: ChatGPT-User
Allow: /

# OpenAI — ChatGPT search engine crawler
User-agent: OAI-SearchBot
Allow: /

# Anthropic — Claude (legacy UA)
User-agent: anthropic-ai
Allow: /

# Anthropic — Claude (current UA, both forms)
User-agent: Claude-Web
Allow: /

User-agent: ClaudeBot
Allow: /

# Perplexity
User-agent: PerplexityBot
Allow: /

# Google — separate consent for AI products (Bard / Gemini / AI Overviews)
# Note: Google-Extended controls Gemini/AI training; does NOT affect Google Search
User-agent: Google-Extended
Allow: /

# Common Crawl — used by many LLMs as training data
User-agent: CCBot
Allow: /
Crawl-delay: 10

# Apple — Apple Intelligence
User-agent: Applebot-Extended
Allow: /

# Meta — AI training
User-agent: FacebookBot
Allow: /

User-agent: Meta-ExternalAgent
Allow: /

# Cohere
User-agent: cohere-ai
Allow: /

# ByteDance — DECISION REQUIRED (default: allow; some users deny)
User-agent: Bytespider
Allow: /

# Amazon
User-agent: Amazonbot
Allow: /
```

Rules:
- One section per crawler with a comment explaining what it's for
- Default `Allow: /` (which means allow everything) for each
- `Crawl-delay` where appropriate (5-10s for high-volume crawlers like GPTBot, CCBot)
- If the user chose deny for any crawler, change to:
  ```
  User-agent: {bot name}
  Disallow: /
  ```
- Preserve any existing rules from `technical-seo-auditor` above the AI section

CRITICAL — distinguish two things:
- `Google-Extended` does NOT affect Google Search ranking. Denying Google-Extended denies Gemini training but Google Search still crawls via Googlebot. Some users want to deny only Google-Extended specifically to opt out of AI training while staying in Search.
- `GPTBot` is for OpenAI training. `ChatGPT-User` is for live ChatGPT browsing (when a logged-in user asks a question and ChatGPT goes to fetch). Denying GPTBot still allows ChatGPT-User. Most users want both allowed if their goal is AI search discovery.

WHY rate limits: an LP can be crawled multiple times per day across these AI bots. Rate-limiting via `Crawl-delay` protects against accidental DDoS — and also signals you're a real site, not an abandoned domain.

### Step 5. Add meta robots tag to HTML `<head>`

In `lp-workspace/04-implementation/html/index.html`, add (or update if exists) in `<head>`:

```html
<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">
```

Plus for Google specifically (allows separate AI Overviews directive):

```html
<meta name="googlebot" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">
```

What each directive does:
- `index, follow` — standard SEO (page indexable, links followable)
- `max-snippet:-1` — allow snippets of unlimited length (default truncates at ~160 chars; -1 lifts the cap). AI Overviews and Featured Snippets benefit from this.
- `max-image-preview:large` — allow large image previews in SERP and AI engines
- `max-video-preview:-1` — allow full-length video previews

WHY these directives matter for AI: when an AI engine extracts a snippet for synthesis, it can extract up to the limit declared. `max-snippet:-1` removes the cap, letting the engine pull the full direct answer (e.g. a 60-word FAQ answer) rather than a truncated version. The default is restrictive enough to hurt AI extraction quality.

NOTE: if `on-page-seo` already added a robots meta tag, UPDATE it; don't duplicate.

### Step 6. Add ai.txt (emerging standard)

Write `lp-workspace/07-llmo/ai.txt` following the spawning.ai convention. This is more about AI training opt-in/opt-out than crawl rules.

```
# ai.txt — AI use policy
# Per https://site.spawning.ai/ proposed standard
# Updated: 2026-05-29

User-Agent: *
Allow: train-generative-ai
Allow: train-classifier
Allow: extract-for-rag
Allow: cite-with-attribution

# Specific carve-outs (if user denied)
# Disallow: train-generative-ai
# (for crawlers user wanted to exclude from training)
```

If the user denied AI training broadly, invert the Allows to Disallows.

WHY ai.txt: it's an emerging standard, not yet universally respected — but writing it costs nothing and the major AI companies have signaled willingness to honor it. Forward-compatible compliance.

### Step 7. Apply edits

Write:
- `lp-workspace/07-llmo/llms.txt`
- `lp-workspace/07-llmo/llms-full.txt`
- `lp-workspace/07-llmo/ai.txt`
- Update `lp-workspace/04-implementation/html/robots.txt` (merge with existing) — backup first
- Update `lp-workspace/04-implementation/html/index.html` for meta robots — backup first
- For Next.js: update relevant config (next.config.js robots, layout.tsx Metadata API)

Document deploy steps the user will need:
- `llms.txt` must be served at `https://{domain}/llms.txt` post-deploy
- `llms-full.txt` must be served at `https://{domain}/llms-full.txt` (optional but recommended)
- `ai.txt` at `https://{domain}/ai.txt`
- `robots.txt` at `https://{domain}/robots.txt` (already standard)

### Step 8. Delegate-check schema completeness

This skill does NOT generate schema. It checks `lp-workspace/06-seo/schema.jsonld` exists and notes which types are present. If a relevant type is missing (e.g. FAQPage missing despite faq-aeo.json existing, or Person missing despite citations.json adding byline), flag for `schema-markup-generator` re-run.

### Step 9. Write `lp-workspace/07-llmo/ai-crawler-config.json`

```json
{
  "configuredAt": "2026-05-29T..",
  "policy": {
    "default": "allow-all-reputable",
    "perCrawler": {
      "GPTBot": "allow",
      "ChatGPT-User": "allow",
      "OAI-SearchBot": "allow",
      "anthropic-ai": "allow",
      "Claude-Web": "allow",
      "ClaudeBot": "allow",
      "PerplexityBot": "allow",
      "Google-Extended": "allow",
      "CCBot": "allow",
      "Applebot-Extended": "allow",
      "FacebookBot": "allow",
      "Meta-ExternalAgent": "allow",
      "cohere-ai": "allow",
      "Bytespider": "allow",
      "Amazonbot": "allow"
    },
    "userOverrides": [],
    "rationale": "LP goal is AI search discovery — denying these crawlers makes the LP invisible to ChatGPT search, Perplexity, Claude with web, Gemini, etc."
  },
  "filesWritten": {
    "llms_txt": {
      "path": "lp-workspace/07-llmo/llms.txt",
      "deployTo": "https://{domain}/llms.txt",
      "sizeBytes": 1820
    },
    "llms_full_txt": {
      "path": "lp-workspace/07-llmo/llms-full.txt",
      "deployTo": "https://{domain}/llms-full.txt",
      "sizeBytes": 18200,
      "includes": ["TL;DR", "About", "Features", "Pricing", "Comparison", "FAQ", "Author", "References", "Metadata"]
    },
    "ai_txt": {
      "path": "lp-workspace/07-llmo/ai.txt",
      "deployTo": "https://{domain}/ai.txt"
    }
  },
  "filesModified": {
    "robots_txt": {
      "path": "lp-workspace/04-implementation/html/robots.txt",
      "backup": "lp-workspace/04-implementation/html/robots.txt.backup",
      "aiCrawlerRulesAdded": 15
    },
    "index_html": {
      "path": "lp-workspace/04-implementation/html/index.html",
      "backup": "lp-workspace/04-implementation/html/index.html.backup",
      "changes": ["meta robots updated/added with max-snippet:-1, max-image-preview:large, max-video-preview:-1", "meta googlebot added"]
    }
  },
  "schemaCheck": {
    "schemaJsonldExists": true,
    "typesPresent": ["Organization", "WebSite", "FAQPage", "Person", "Product"],
    "typesExpectedMissing": [],
    "flagForSchemaMarkupGenerator": false
  },
  "deploySteps": [
    "Serve lp-workspace/07-llmo/llms.txt at https://{domain}/llms.txt (Content-Type: text/markdown or text/plain)",
    "Serve lp-workspace/07-llmo/llms-full.txt at https://{domain}/llms-full.txt (Content-Type: text/markdown)",
    "Serve lp-workspace/07-llmo/ai.txt at https://{domain}/ai.txt",
    "Update lp-workspace/04-implementation/html/robots.txt is served at https://{domain}/robots.txt (likely already configured by technical-seo-auditor)",
    "If using CDN, ensure these files bypass HTML caching rules (text/plain content type)"
  ],
  "flaggedForOtherSkills": [
    "deployment-helper: ensure llms.txt, llms-full.txt, ai.txt are served at root (not inside subfolders)",
    "technical-seo-auditor: verify robots.txt was merged, not overwritten"
  ]
}
```

### Step 10. Report back

```
AIクローラー設定が完了しました：

ポリシー: [allow-all-reputable / custom]
個別設定:
  GPTBot:         [allow/deny]
  ChatGPT-User:   [allow/deny]
  Claude-Web:     [allow/deny]
  ClaudeBot:      [allow/deny]
  PerplexityBot:  [allow/deny]
  Google-Extended: [allow/deny]
  CCBot:          [allow/deny]
  ... ([N] crawlers configured)

生成ファイル:
  lp-workspace/07-llmo/llms.txt        ([N] bytes — site root に配置)
  lp-workspace/07-llmo/llms-full.txt   ([N] bytes — site root に配置)
  lp-workspace/07-llmo/ai.txt          (emerging standard)

更新ファイル:
  robots.txt           ([N] AI bot rules added, .backup あり)
  index.html <head>    (meta robots: max-snippet:-1, max-image-preview:large, max-video-preview:-1)

スキーマ確認: [✓ all expected types present / ✗ requires schema-markup-generator re-run]

デプロイ時の注意:
- llms.txt / llms-full.txt / ai.txt はサイトルートに配置
- robots.txt はサイトルート (通常 technical-seo-auditor 設定済)
- CDN キャッシュルールで text/plain を許可

引継:
- deployment-helper: site root へのファイル配置確認
- technical-seo-auditor: robots.txt マージ整合性

レポート: lp-workspace/07-llmo/ai-crawler-config.json
Tier 7 (LLMO) 完了 — 次のステップ: Tier 8 (CRO & Analytics)
```

## Output

**Files written:**
- `lp-workspace/07-llmo/llms.txt` — site-root content discovery file
- `lp-workspace/07-llmo/llms-full.txt` — full content dump
- `lp-workspace/07-llmo/ai.txt` — AI use policy
- `lp-workspace/07-llmo/ai-crawler-config.json` — decision log + deploy steps

**Files modified:**
- `lp-workspace/04-implementation/html/robots.txt` (merge, with `.backup`)
- `lp-workspace/04-implementation/html/index.html` (meta robots, with `.backup`)
- For Next.js: equivalent config files

## Quality checks

Before declaring done:
- [ ] User's allow/deny policy explicitly confirmed (or default `allow-all-reputable` applied)
- [ ] `llms.txt` follows llmstxt.org convention (H1, blockquote summary, H2 sections, absolute links)
- [ ] `llms.txt` includes brand identity, author, last-updated, key facts, citation guidance
- [ ] `llms-full.txt` includes substantive content from copy.json + FAQ from faq-aeo.json
- [ ] `ai.txt` written with explicit allow/deny per use case
- [ ] `robots.txt` MERGED with existing (not overwritten)
- [ ] At least 12 AI crawler entries in robots.txt (GPTBot, ChatGPT-User, Claude-Web/ClaudeBot, PerplexityBot, Google-Extended, CCBot, Applebot-Extended, etc.)
- [ ] Each crawler entry has a clarifying comment
- [ ] `<meta name="robots">` updated with `max-snippet:-1, max-image-preview:large, max-video-preview:-1`
- [ ] `<meta name="googlebot">` added with same content
- [ ] `.backup` files exist for every modified file
- [ ] Schema.org type completeness checked against expected (Organization, WebSite, FAQPage, Person, Product)
- [ ] Deploy steps documented (where each file must live post-deploy)
- [ ] Report distinguishes "policy decision" from "deploy step" from "flagged downstream"

If any check fails, do NOT report success — fix or flag.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- https://llmstxt.org/ — llms.txt convention
- https://site.spawning.ai/ — ai.txt proposed standard
- OpenAI documentation on GPTBot, ChatGPT-User, OAI-SearchBot
- Anthropic documentation on Claude-Web / ClaudeBot
- Perplexity documentation on PerplexityBot
- Google Search Central — Google-Extended documentation
- `skills/lp-brief-intake/SKILL.md` — upstream
- `skills/copywriting-generator/SKILL.md` — upstream; llms-full.txt content
- `skills/aeo-faq-generator/SKILL.md` — upstream; FAQ for llms-full.txt
- `skills/citation-friendly-formatter/SKILL.md` — upstream; llms.txt entry recommendation
- `skills/technical-seo-auditor/SKILL.md` — coordinate; robots.txt merge
- `skills/schema-markup-generator/SKILL.md` — coordinate; schema completeness check
- `skills/deployment-helper/SKILL.md` — downstream; serve llms.txt at site root
