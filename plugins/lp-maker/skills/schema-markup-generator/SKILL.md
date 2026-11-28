---
name: schema-markup-generator
description: >
  This skill should be used when the user wants Schema.org JSON-LD structured data generated and injected into the landing page to qualify for rich results, knowledge-panel inclusion, and AI answer-engine (AEO) citation. Triggers include "構造化データ", "structured data", "JSON-LD", "schema markup", "schema.org", "rich snippets", "rich results", "FAQ schema", "FAQPage", "Organization schema", "Product schema", "リッチリザルト", "構造化マークアップ", or when the orchestrator (`lp-maker`) reaches Tier 6 Step 3 after `on-page-seo`. Make sure to use this skill whenever the LP qualifies for rich results, because FAQPage and Product schema trigger SERP snippets that take 4x the real estate of plain snippets — measurable CTR lift even if rank doesn't change — and Organization+WebSite establish entity identity for Google's Knowledge Graph and LLM citation.
---

# schema-markup-generator

This skill takes everything the page already declares in HTML — what the business is, who runs it, what it sells, what the FAQs are, who endorsed it, where it operates — and re-declares it in the machine-readable form Google, Bing, and LLM crawlers actually trust. JSON-LD is the single highest-leverage SEO addition for a landing page: 30 lines of code can convert a one-line SERP snippet into a four-line rich result with FAQ accordion, star rating, price, and image. Same content, 4x the screen real estate, measurable CTR lift even when rank doesn't move.

It is also the foundation of AEO (Answer Engine Optimization) — the way ChatGPT, Perplexity, Claude, Gemini, and Google AI Overviews decide whether to cite your page. These systems prefer pages whose JSON-LD agrees with their visible HTML; agreement is a trust signal. A page with FAQPage schema is dramatically more likely to be quoted in an AI answer than the same content without it.

This skill generates only the types that are warranted by what's actually on the page — never invents content for the sake of a schema type. It validates against Schema.org's required fields, injects in `<head>`, and writes a standalone copy to the workspace for review.

## When to use this skill

Run this skill when:
- `lp-workspace/00-brief.json` exists
- `lp-workspace/02-strategy/copy.json` exists (provides the content that fills the schema)
- `lp-workspace/04-implementation/html/index.html` OR `04-implementation/nextjs/` exists
- The orchestrator (`lp-maker`) reaches Tier 6 Step 3
- The user says "構造化データ追加して" / "JSON-LD作って" / "schema markup" / "rich snippet対応" / "FAQ schema入れて"

Do NOT use this skill when:
- Implementation doesn't exist — route to `lp-coder-html` / `lp-coder-nextjs`
- The user only wants on-page meta — that's `on-page-seo`
- The user wants robots/sitemap — that's `technical-seo-auditor`
- The user wants llms.txt for AI bots — that's `ai-crawler-config` (Tier 7)

## Inputs

Required:
1. `lp-workspace/00-brief.json` — `business.brandName`, `business.industry`, `business.website`, `business.socialUrls`, `business.logoUrl`, `business.address`. WHY: every type starts with the Organization, which needs these fields.
2. `lp-workspace/02-strategy/copy.json` — all section content. WHY: FAQPage needs the questions and answers verbatim from copy.
3. `lp-workspace/02-strategy/ia.json` — section list including FAQ presence, pricing presence, testimonials presence. WHY: the type-selection decision tree (Step 2) consults this.
4. `lp-workspace/04-implementation/html/index.html` (or Next.js equivalent) — the file we inject into.

Optional:
5. `lp-workspace/02-strategy/objections.json` — sometimes adds extra FAQ entries.
6. `lp-workspace/01-analysis/personas.json` — for Person schema (founder profile).
7. `lp-workspace/03-design/image-spec.json` — image URLs for Product / Organization logo.

If a required input is missing, halt with routing:

```
構造化データ生成には以下が必要です：
- lp-workspace/00-brief.json [✓ or 不足 → lp-brief-intake]
- lp-workspace/02-strategy/copy.json [✓ or 不足 → copywriting-generator]
- lp-workspace/02-strategy/ia.json [✓ or 不足 → lp-information-architect]
- lp-workspace/04-implementation/html/ or nextjs/ [✓ or 不足 → lp-coder-html / lp-coder-nextjs]
```

## Process

### Step 1. Load inputs

Read brief, copy, IA, implementation. Note `ia.sections[]` types — these drive the type decision.

### Step 2. Decide which Schema.org types apply

Two types ALWAYS apply:
- **Organization** — represents the business entity. WHY: this is the foundational schema that Google links to a Knowledge Panel. Even a single-page LP benefits from declaring the entity.
- **WebSite** — represents the site as an information resource. WHY: enables Sitelinks Searchbox (the in-SERP search input on the brand result).

Then add types conditionally based on what's actually on the page (consult `ia.sections[].type`):

| Type | Trigger | Why it matters |
|---|---|---|
| **BreadcrumbList** | If breadcrumb nav exists | Replaces URL display in SERP with crumb trail — higher info-scent |
| **Product** | If `pricing` or `product-detail` section + has price/sku | Shows price + rating + availability under SERP title — top CTR booster |
| **Service** | If LP sells a service (not a product) and brief.business.type indicates service | AI answer engines preferentially cite Service-typed pages for "how to hire / X service" |
| **FAQPage** | If `faq` section exists with ≥3 Q/A pairs | TRIGGERS the FAQ accordion in SERP — 4x SERP real estate; #1 AEO trigger |
| **Review / AggregateRating** | If `testimonials` section has ratings (stars/numbers) | Star rating in SERP |
| **Person** | If `founder` / `team` / `about-author` section | Establishes E-E-A-T author entity |
| **LocalBusiness** | If brief.target.geography is local + has address | Google Business Profile alignment |
| **Event** | If `event` / `webinar` section with date | Event rich results with date + location |
| **HowTo** | If `how-it-works` / `process` section with ordered steps | HowTo rich result with step images |
| **VideoObject** | If `demo` / `video` section with a video element | Video thumbnail in SERP |

Decision rule: include the type ONLY if the page actually contains the content to back it. WHY: false schema (claiming FAQs that don't exist on the page) is a Google guideline violation and risks manual action.

### Step 3. Generate Organization JSON-LD (always)

```json
{
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "{business.brandName}",
  "url": "{business.website}",
  "logo": "{business.logoUrl}",
  "description": "{value-prop single-sentence}",
  "sameAs": [
    "{business.socialUrls.twitter}",
    "{business.socialUrls.linkedin}",
    "{business.socialUrls.facebook}",
    "{business.socialUrls.youtube}"
  ],
  "contactPoint": {
    "@type": "ContactPoint",
    "telephone": "{contact.phone}",
    "contactType": "customer support",
    "areaServed": "{geography ISO code}",
    "availableLanguage": ["Japanese", "English"]
  }
}
```

Drop fields that the brief doesn't have. WHY drop instead of stub: Schema.org validators tolerate missing optional fields but treat empty-string values as errors. Better silent than wrong.

WHY `sameAs`: this is how Google links your Organization entity to its Knowledge Graph and to LLM training data. Without `sameAs` to authoritative profiles (LinkedIn, Crunchbase, Wikipedia), the entity floats unanchored.

### Step 4. Generate WebSite JSON-LD (always)

```json
{
  "@context": "https://schema.org",
  "@type": "WebSite",
  "name": "{brand} | {tagline}",
  "url": "{business.website}",
  "potentialAction": {
    "@type": "SearchAction",
    "target": {
      "@type": "EntryPoint",
      "urlTemplate": "{business.website}/search?q={search_term_string}"
    },
    "query-input": "required name=search_term_string"
  }
}
```

If the LP doesn't have a search endpoint, omit `potentialAction`. WHY: claiming a SearchAction that doesn't work fails validation.

### Step 5. Generate FAQPage JSON-LD (CRITICAL for AEO if FAQ exists)

For every Q/A pair in the FAQ section of `copy.json`:

```json
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "{question text verbatim}",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "{answer text verbatim, HTML stripped or basic only}"
      }
    }
  ]
}
```

Rules:
- Question and answer text MUST match what's visible on the page verbatim. WHY: Google validates by string match; mismatches trigger violations.
- 3–10 FAQ entries is the sweet spot. Fewer than 3 rarely triggers the rich result; more than 10 looks suspicious.
- Answer should be 50–300 chars — concise enough to be cited as-is, comprehensive enough to be useful.
- HTML in the answer is allowed but limited (Google strips most). Plain text is safer.

WHY FAQPage is the single highest-leverage schema type:
1. Triggers an accordion in SERP — average ~4x the visual real estate of a plain blue link.
2. Each Q is a separate landing-grade snippet — direct-answer to long-tail queries.
3. AI answer engines (ChatGPT, Perplexity, Gemini, Google AI Overviews) heavily prefer FAQPage-marked answers; this schema is the #1 AEO citation trigger.
4. Costs nothing; pays compounding.

If `copy.json` doesn't have FAQ but the page would benefit, FLAG for `aeo-faq-generator` (Tier 7) to generate one. Don't fabricate FAQs here.

### Step 6. Generate Product JSON-LD (if pricing section exists)

```json
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "{product name}",
  "description": "{short product description}",
  "image": "{product image URL}",
  "brand": {"@type": "Brand", "name": "{brand}"},
  "sku": "{sku if any}",
  "offers": {
    "@type": "Offer",
    "url": "{LP canonical URL}",
    "priceCurrency": "JPY",
    "price": "{price as number, no commas}",
    "priceValidUntil": "{date if promo}",
    "availability": "https://schema.org/InStock",
    "itemCondition": "https://schema.org/NewCondition"
  },
  "aggregateRating": {
    "@type": "AggregateRating",
    "ratingValue": "{average rating}",
    "reviewCount": "{count}"
  }
}
```

Include `aggregateRating` ONLY if real ratings exist on-page (don't fabricate).

WHY Product schema: triggers price + star rating + availability directly under the SERP title. For commercial-intent searches, this is the single biggest CTR delta in the result set.

### Step 7. Generate Service JSON-LD (if service LP)

```json
{
  "@context": "https://schema.org",
  "@type": "Service",
  "serviceType": "{service category}",
  "provider": {"@type": "Organization", "name": "{brand}"},
  "areaServed": "{geography}",
  "description": "{value-prop description}",
  "offers": {
    "@type": "Offer",
    "url": "{LP URL}",
    "priceCurrency": "JPY",
    "price": "{price or starts-at}"
  }
}
```

### Step 8. Generate BreadcrumbList (if breadcrumb present)

For each breadcrumb level in nav:

```json
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "ホーム", "item": "https://example.com/"},
    {"@type": "ListItem", "position": 2, "name": "サービス", "item": "https://example.com/service/"},
    {"@type": "ListItem", "position": 3, "name": "{LP title}", "item": "{LP URL}"}
  ]
}
```

### Step 9. Generate Review / AggregateRating (if testimonials with stars)

If `copy.json.sections.testimonials[]` has rating numbers, generate per-review entries:

```json
{
  "@context": "https://schema.org",
  "@type": "Review",
  "itemReviewed": {"@type": "Product", "name": "{product}"},
  "reviewRating": {
    "@type": "Rating",
    "ratingValue": "{1-5}",
    "bestRating": "5"
  },
  "author": {"@type": "Person", "name": "{reviewer name}"},
  "reviewBody": "{quote text}"
}
```

Plus aggregate (mean of all on-page reviews). If individual ratings aren't published, skip — fabricating ratings is a manual-action trigger.

### Step 10. Generate Person (if founder/author section)

```json
{
  "@context": "https://schema.org",
  "@type": "Person",
  "name": "{founder name}",
  "jobTitle": "{title}",
  "worksFor": {"@type": "Organization", "name": "{brand}"},
  "image": "{photo URL}",
  "sameAs": ["{linkedin}", "{twitter}", "{github}"],
  "description": "{bio}"
}
```

WHY Person: directly supports the Expertise / Experience axes of E-E-A-T. AI answer engines like to attribute citations to a named expert.

### Step 11. Generate LocalBusiness (if local service)

```json
{
  "@context": "https://schema.org",
  "@type": "LocalBusiness",
  "name": "{business name}",
  "image": "{photo}",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "{street}",
    "addressLocality": "{city}",
    "addressRegion": "{prefecture}",
    "postalCode": "{postal}",
    "addressCountry": "JP"
  },
  "geo": {"@type": "GeoCoordinates", "latitude": "{lat}", "longitude": "{lng}"},
  "telephone": "{phone}",
  "openingHoursSpecification": [...],
  "priceRange": "¥¥"
}
```

WHY: LocalBusiness aligns the LP with the brand's Google Business Profile and is the single biggest local-pack signal.

### Step 12. Generate Event (if event/webinar section)

```json
{
  "@context": "https://schema.org",
  "@type": "Event",
  "name": "{event name}",
  "startDate": "{ISO 8601}",
  "endDate": "{ISO 8601}",
  "eventStatus": "https://schema.org/EventScheduled",
  "eventAttendanceMode": "https://schema.org/OnlineEventAttendanceMode",
  "location": {"@type": "VirtualLocation", "url": "{join URL}"},
  "organizer": {"@type": "Organization", "name": "{brand}"},
  "offers": {"@type": "Offer", "url": "{LP URL}", "price": "0", "priceCurrency": "JPY"}
}
```

### Step 13. Generate HowTo (if how-it-works / process section with ordered steps)

```json
{
  "@context": "https://schema.org",
  "@type": "HowTo",
  "name": "{process title}",
  "totalTime": "PT{min}M",
  "step": [
    {
      "@type": "HowToStep",
      "position": 1,
      "name": "{step 1 title}",
      "text": "{step 1 description}",
      "image": "{step 1 image URL}"
    }
  ]
}
```

### Step 14. Generate VideoObject (if demo video present)

```json
{
  "@context": "https://schema.org",
  "@type": "VideoObject",
  "name": "{video title}",
  "description": "{description}",
  "thumbnailUrl": "{thumbnail URL}",
  "uploadDate": "{ISO 8601}",
  "duration": "PT{min}M{sec}S",
  "contentUrl": "{video file URL or YouTube embed URL}",
  "embedUrl": "{YouTube embed URL}"
}
```

### Step 15. Validate every block

For each generated block:
- `@context` is `"https://schema.org"` (not `http://`)
- `@type` is one valid value
- Required fields per Schema.org spec are present and non-empty
- URLs are absolute (start with `https://`)
- Dates are ISO 8601
- No PII or placeholder text leaked

If a block fails validation, drop it from the output and log in the report rather than ship broken JSON-LD. WHY: bad JSON-LD is worse than no JSON-LD because Google may distrust the entire page.

### Step 16. Write `lp-workspace/06-seo/schema.jsonld`

Write the combined JSON-LD as an array (multiple Schema types in one file) or as separate `<script>` blocks. Recommended: one combined JSON `@graph` block:

```json
{
  "@context": "https://schema.org",
  "@graph": [
    { "@type": "Organization", ... },
    { "@type": "WebSite", ... },
    { "@type": "FAQPage", ... }
  ]
}
```

WHY `@graph`: keeps one script tag in HTML (cleaner), and allows references between types via `@id`.

### Step 17. Inject into HTML `<head>`

In `lp-workspace/04-implementation/html/index.html` (or Next.js equivalent), insert AT THE END of `<head>` (after meta tags):

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [ ... ]
}
</script>
```

If injection point already has a JSON-LD block, replace it (and save `.backup`). If multiple JSON-LD blocks are warranted (e.g. FAQ and Product as separate types Google scans), prefer the single `@graph` form.

For Next.js, inject via `<Head>` (Pages Router) or via `app/layout.tsx` Metadata API for App Router. Document the chosen mechanism in the report.

### Step 18. Provide a validation hint

In the report, include the Rich Results Test URL:

```
https://search.google.com/test/rich-results?url=YOUR_DEPLOYED_URL
```

WHY: actual validation requires the deployed URL. Tell the user to run it post-deploy.

### Step 19. Report back

```
構造化データを生成・注入しました：
生成タイプ: [Organization, WebSite, FAQPage(3 Q), Product, AggregateRating, Person]
スキップ: [LocalBusiness (no address), Event (no event section), VideoObject (no video)]

注入先: lp-workspace/04-implementation/html/index.html の <head> 末尾
形式: 単一 @graph (推奨)

JSON-LD単体ファイル: lp-workspace/06-seo/schema.jsonld
バックアップ: index.html.backup

検証推奨 (デプロイ後):
  https://search.google.com/test/rich-results
  https://validator.schema.org/

引継:
- aeo-faq-generator (Tier 7): FAQ entries [N] 件 → AI回答エンジン向け追加最適化
- ai-crawler-config (Tier 7): llms.txt 追加

次のステップ: technical-seo-auditor
```

## Output

**Files modified:** `lp-workspace/04-implementation/html/index.html` (or Next.js equivalent) — JSON-LD `<script>` injected in `<head>`, with `.backup`.

**File written:** `lp-workspace/06-seo/schema.jsonld` — the JSON-LD as a standalone file for review and re-injection.

## Quality checks

Before declaring done:
- [ ] Organization and WebSite blocks always present
- [ ] Every conditional type is included ONLY when its page section actually exists
- [ ] FAQPage Q/A text matches visible HTML verbatim
- [ ] No fabricated content (no fake ratings, no claimed FAQs not on page)
- [ ] `@context` is `https://schema.org` (not `http://`)
- [ ] All URLs in schema are absolute and start with `https://`
- [ ] Dates are ISO 8601
- [ ] All required Schema.org fields per type are present
- [ ] JSON-LD parses as valid JSON (no trailing commas, balanced braces)
- [ ] Combined into `@graph` form for cleanliness
- [ ] Injected at end of `<head>` (after meta tags)
- [ ] `.backup` of the HTML file exists
- [ ] Report lists which types were generated and which were skipped (with reason)
- [ ] Rich Results Test URL included in report for user verification

If any check fails, do NOT report success — fix it.

## References

- Schema.org type definitions (https://schema.org/docs/full.html) — canonical type specs
- Google Search Central / Structured data (https://developers.google.com/search/docs/appearance/structured-data) — which types Google supports and their required fields
- Google Rich Results Test (https://search.google.com/test/rich-results) — post-deploy validation
- Schema.org Validator (https://validator.schema.org/) — syntax validation
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/lp-brief-intake/SKILL.md` — upstream; brand/social/address fields
- `skills/copywriting-generator/SKILL.md` — upstream; FAQ Q/A text
- `skills/lp-information-architect/SKILL.md` — upstream; section types
- `skills/on-page-seo/SKILL.md` — sibling; runs before this
- `skills/aeo-faq-generator/SKILL.md` — downstream (Tier 7); refines FAQ for AI answer engines
- `skills/ai-crawler-config/SKILL.md` — downstream (Tier 7); llms.txt + ai bot config
