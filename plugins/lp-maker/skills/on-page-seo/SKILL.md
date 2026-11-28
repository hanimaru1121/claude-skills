---
name: on-page-seo
description: >
  This skill should be used when the user wants every on-page SEO element of the landing page optimized against the keyword map — title tag, meta description, H1, heading hierarchy, image alt text, internal links, URL slug, Open Graph and Twitter Card tags, and canonical URL — with edits applied directly to the implemented HTML. Triggers include "on-page SEO", "オンページSEO", "meta description", "メタディスクリプション", "title tag", "タイトルタグ", "H1", "見出し", "alt text", "altテキスト", "OGP", "open graph", "twitter card", "canonical", "URLスラッグ", "メタ最適化", or when the orchestrator (`lp-maker`) reaches Tier 6 Step 2 after `seo-keyword-researcher`. Make sure to use this skill whenever the user wants the on-page meta polished, because skipping it means the page ranks for nothing the keyword research targeted.
---

# on-page-seo

This skill closes the loop between keyword research and shipped HTML. The keyword map says "rank for X"; on-page SEO ensures every signal Google reads from the page agrees — title tag, meta description, the one H1, the H2/H3 hierarchy, every image's alt text, the URL slug, the Open Graph and Twitter Card stack for social CTR, and the canonical URL. Done well, the page sends a coherent signal: "this page is about X, written for these people, with these supporting concepts." Done poorly, every signal points somewhere different and the page ranks for nothing.

This skill is not about keyword stuffing. Modern Google grades natural inclusion; over-optimization is a negative signal. The skill enforces a density ceiling (1–2% for the primary keyword), verifies every change, and refuses to inject a keyword where it doesn't read naturally. When the keyword can't fit, the skill flags it for `content-seo-writer` to handle through a real content rewrite, not for a forced injection here.

## When to use this skill

Run this skill when:
- `lp-workspace/06-seo/keywords.json` exists (produced by `seo-keyword-researcher`)
- `lp-workspace/04-implementation/html/index.html` OR `04-implementation/nextjs/` exists
- The orchestrator (`lp-maker`) reaches Tier 6 Step 2
- The user says "オンページSEO" / "meta最適化" / "title タグ調整" / "OGP設定" / "optimize meta tags" / "fix title and description"

Do NOT use this skill when:
- Implementation doesn't exist — route to `lp-coder-html` or `lp-coder-nextjs`
- `keywords.json` doesn't exist — route to `seo-keyword-researcher` first
- The user wants JSON-LD / schema markup — that's `schema-markup-generator`
- The user wants robots.txt / sitemap.xml — that's `technical-seo-auditor`
- The user wants E-E-A-T body rewrite — that's `content-seo-writer`

## Inputs

Required:
1. `lp-workspace/06-seo/keywords.json` — main + supporting + LSI + section mapping. WHY: every on-page element is anchored in this. No keywords.json means we're guessing what to optimize for.
2. `lp-workspace/04-implementation/html/index.html` OR `04-implementation/nextjs/pages/index.tsx` (or app router equivalent) — the file we edit. WHY: this skill edits in place; there's nothing to edit if no implementation exists.

Optional:
3. `lp-workspace/02-strategy/copy.json` — original copy. WHY: gives natural-sounding phrasing options when we need to rewrite a heading to include a keyword without sounding forced.
4. `lp-workspace/00-brief.json` — `business.brandName` for title-tag brand suffix, `project.language`, `project.targetURL` for canonical.
5. `lp-workspace/03-design/image-spec.json` — alt-text candidates per image. WHY: better than inferring from filename.
6. `lp-workspace/01-analysis/value-prop.json` — benefit phrasing to weave into meta description.

If a required input is missing, halt with routing:

```
オンページSEOには以下が必要です：
- lp-workspace/06-seo/keywords.json [✓ or 不足 → seo-keyword-researcher]
- lp-workspace/04-implementation/html/index.html or nextjs/ [✓ or 不足 → lp-coder-html / lp-coder-nextjs]
```

## Process

### Step 1. Load keyword map and implementation

Read `keywords.json` — extract `mainKeyword`, top-priority supporting KWs (priority 4–5), LSI list, and the `targetSection` mapping. Read the implementation file(s). Parse `<head>` and the body section structure. Note current title, meta description, H1, H2s, and any existing OG/Twitter tags.

### Step 2. Optimize the `<title>` tag (50–60 chars)

Rules:
- 50–60 chars total (Google truncates around 60; Chinese/Japanese count by visual width, ~28–35 zenkaku chars).
- Primary keyword FRONT-LOADED (in the first 30 chars).
- Brand name at the END, separated by `|` or `–` (e.g. `AI議事録ツール｜ProductName`).
- A benefit or differentiator before the brand if char budget allows.
- ONE clear value claim, NOT a list of three.

Pattern templates:
- `{primary KW} ｜ {benefit or modifier} ｜ {Brand}` (Japanese, 30 zenkaku ≈ 60 bytes)
- `{Primary KW} for {Persona} | {Brand}` (English)

WHY front-load: Google's snippet algorithm weighs the first ~30 chars heavily, and users scanning SERPs read left-to-right (or right-to-left depending on locale). Putting the brand first wastes the highest-attention real estate on something the visitor already knows or doesn't care about yet.

Edit `<title>` in place. If the original was a placeholder ("Untitled" / "{business.productOrService}"), replace; if it was a real title that already meets the rules, leave it.

### Step 3. Optimize the `<meta name="description">` (140–155 chars)

Rules:
- 140–155 chars (Google truncates around 155–160 desktop, 120 mobile).
- Includes the primary keyword once, naturally.
- Includes at least one secondary KW from the map.
- Contains a CTA verb (申し込む / 始める / 試す / try / start / get).
- Contains a benefit phrase (the value-prop "single sentence" if present).
- NO branding-only; descriptions are about the visitor's win, not the company.

Pattern template (Japanese):
`{primary KW}を{benefit phrase}。{secondary KW or differentiator}。{CTA verb}。`

Pattern template (English):
`{Primary KW} that {benefit verb phrase}. {Secondary differentiator}. {CTA verb} today.`

WHY meta description is the SERP ad copy: it doesn't directly affect ranking, but it affects CTR. A 1% CTR uplift on a #3 ranking can outperform a #2 ranking with a generic description. Write it like a Google Ads description.

Edit `<meta name="description">` in place.

### Step 4. Verify and adjust the H1 (exactly one)

Rules:
- EXACTLY ONE `<h1>` in the document. WHY: multiple H1s confuse heading hierarchy.
- The H1 includes the primary keyword in a natural reading, NOT as a tacked-on phrase.
- The H1 is inside the hero section.
- The H1 is the visual headline (not a hidden SEO H1).

If the existing H1 already contains the primary KW (case-insensitive, allowing for natural variation), leave it. If not, attempt to weave the KW in via the persona's natural phrasing from `copy.json` or `value-prop.json`. If the rewrite would mangle the persuasive copy, FLAG (do not force) and leave the H1 alone — note in the report that `content-seo-writer` should resolve.

WHY flag, not force: an awkward keyword-injected H1 hurts conversion. Conversion >> ranking for a #1 LP keyword that no one clicks.

### Step 5. Verify H2/H3 hierarchy and supporting-KW placement

Rules:
- H2 for each major section; H3 for subsections. Never skip levels (H2 → H4 is invalid).
- Supporting keywords (priority 4 in keywords.json) appear in H2s of their `targetSection`.
- LSI vocabulary appears in body copy and (where natural) in H3s.
- NO heading is keyword-stuffed (a heading with three KWs reads as spam).

For each section ID, find its `<section>` block and check that its H2 includes the keyword mapped to it. If not, attempt a natural rewrite; if rewrite damages copy, flag for `content-seo-writer`.

WHY: heading hierarchy is one of Google's strongest signals about what the page is "about" by section. A page where headings mention the topic and body mentions the topic ranks dramatically better than a page where keywords only appear in body.

### Step 6. Image alt-text optimization

For every `<img>` and `<picture> > img`:
- Alt MUST be present (empty `alt=""` is valid ONLY for decorative images).
- Alt is descriptive of the image content (not the filename).
- Where the image is contextually about the primary or a supporting KW (e.g. a product screenshot, a hero illustration), naturally include the KW.
- Decorative imagery (background patterns, decorative dividers) gets `alt=""` and `aria-hidden="true"`.
- NEVER alt-stuff (`alt="AI meeting notes ai notes ai meetings"`).

Pull alt candidates from `image-spec.json` if available; otherwise infer from `copy.json` section context.

WHY: image alt is BOTH accessibility (screen-reader users) AND SEO (Google Image Search, AI/LLM citation). One source of truth, two wins.

### Step 7. Internal links (only for multi-page LPs)

If the LP is genuinely multi-page (separate `/pricing`, `/features`, `/case-studies` files), audit anchor text:
- NEVER "クリック" / "詳細はこちら" / "Read more" / "Click here" — use descriptive anchors.
- Where the page being linked targets a different keyword, the anchor should reflect that target.
- 2–5 internal links per page is reasonable; more risks looking spammy on a thin LP.

If the LP is a single long page (the common case), SKIP this step and note "single-page LP — internal-link audit N/A".

WHY descriptive anchors: Google uses anchor text as a strong signal of the linked page's topic; "Click here" wastes that signal.

### Step 8. URL slug optimization

Rules:
- Clean: lowercase, hyphen-separated, no query params for the canonical landing URL.
- Includes the primary keyword (transliterated to Romaji for Japanese KWs is OK: `ai-gijiroku-tool`).
- 3–5 tokens max. NO stop words (the, a, of, は, が).
- Stable: this URL is the canonical and will be backlinked; don't change later.

For static HTML the file is `index.html` — slug becomes the directory name on deploy (e.g. `/ai-meeting-notes/`). Recommend slug; the actual rename happens at deploy time. Document the recommended slug in the report; do NOT rename the local file (deploy convention).

WHY include KW in slug: Google uses URL tokens as a weak ranking signal AND as a SERP visual cue (URL shows under the title). Both small wins.

### Step 9. Open Graph + Twitter Card stack

Required in `<head>`:

```html
<meta property="og:title" content="{title same as <title>, or a tighter social-friendly variant}">
<meta property="og:description" content="{120-140 chars, benefit-led}">
<meta property="og:image" content="{absolute URL to a 1200x630 PNG/JPG}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:type" content="website">
<meta property="og:url" content="{absolute canonical URL}">
<meta property="og:site_name" content="{brand}">
<meta property="og:locale" content="{ja_JP or en_US}">

<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{same as og:title or tighter}">
<meta name="twitter:description" content="{same as og:description or tighter}">
<meta name="twitter:image" content="{same as og:image}">
<meta name="twitter:site" content="@{brand handle if known}">
```

WHY full OG stack: when someone shares the LP in Slack, LINE, X, LinkedIn, Discord, Teams — the preview card IS the LP. Default-rendered cards (without OG) look like spam. A correct card with an image is the difference between a click and a scroll-past in someone else's feed.

If the OG image file doesn't yet exist, write the markup and flag for `image-asset-generator` to produce a 1200x630 OG image. Note in the report.

### Step 10. Canonical URL

Required:

```html
<link rel="canonical" href="{absolute production URL}">
```

WHY: even a single-page LP can get duplicated by tracking parameter variants (`?utm_source=...`, `?gclid=...`). The canonical declares "this is the one true URL," and Google consolidates ranking signal there. Without canonical, parameter duplicates compete with each other.

If `brief.project.targetURL` is set, use it. Otherwise use a placeholder (`https://YOUR_DOMAIN.example/`) and flag for the user to set the real value before deploy.

### Step 11. Run a keyword density check

For the primary keyword:
- Count total occurrences in the visible body text (NOT in meta tags, NOT in alt, NOT in JSON).
- Compute density = occurrences / total-word-count.
- Target: 0.5%–2%. Above 2.5% reads as stuffing.

For each priority-4 supporting KW:
- Confirm at least one occurrence in body text.
- No density requirement, just presence.

If the primary KW density is below 0.5%, FLAG (the H1 alone often hits 1% for a short page — being below 0.5% means the body never mentions the topic). Do NOT auto-inject; flag for `content-seo-writer` to rewrite the body.

If the primary KW density is above 2.5%, FLAG and identify which sentences are over-mentioning. Recommend pruning, do not auto-prune.

WHY density check exists but auto-edit is conservative: density is a sanity check, not a target. Writing for it produces robotic copy that converts worse and ranks worse.

### Step 12. Apply all edits with backups

For every file modified, save `<filename>.backup` before edit (workspace convention). Apply changes from steps 2–10. Re-parse to verify well-formedness.

### Step 13. Write `lp-workspace/06-seo/on-page.json`

```json
{
  "auditedAt": "2026-05-29T..",
  "implementation": "html",
  "title": {
    "before": "Untitled",
    "after": "AI議事録ツール｜会議の議事録を90%自動化｜ProductName",
    "length": 35,
    "lengthOk": true,
    "primaryKwFrontLoaded": true
  },
  "metaDescription": {
    "before": "(filled by on-page-seo)",
    "after": "AI議事録ツールで会議の議事録を90%自動化。Zoom/Teams連携で文字起こし・要約・タスク抽出まで自動。無料で試す。",
    "length": 152,
    "lengthOk": true,
    "containsPrimary": true,
    "containsSecondary": ["Zoom", "Teams", "文字起こし"],
    "containsCta": true
  },
  "h1": {
    "text": "会議の議事録を90%自動化するAI議事録ツール",
    "containsPrimary": true,
    "isUnique": true,
    "section": "hero"
  },
  "headingHierarchy": {
    "valid": true,
    "h2Count": 7,
    "h3Count": 5,
    "supportingKwInH2": [
      {"kw": "AI議事録 比較", "section": "comparison", "found": true},
      {"kw": "AI議事録 個人事業主", "section": "benefits", "found": false, "flag": "content-seo-writer should rewrite the benefits H2 to include this KW naturally"}
    ]
  },
  "imageAlts": {
    "total": 12,
    "withMeaningfulAlt": 11,
    "decorative": 1,
    "missingOrPoor": []
  },
  "internalLinks": {
    "applicable": false,
    "note": "single-page LP — N/A"
  },
  "urlSlug": {
    "recommended": "/ai-meeting-notes/",
    "currentDeployHint": "rename directory or configure at deploy time"
  },
  "openGraph": {
    "complete": true,
    "image": {
      "url": "https://YOUR_DOMAIN.example/assets/og-image.png",
      "dimensions": "1200x630",
      "fileExists": false,
      "flag": "image-asset-generator should produce og-image.png at 1200x630"
    }
  },
  "twitterCard": {
    "type": "summary_large_image",
    "complete": true
  },
  "canonical": {
    "url": "https://YOUR_DOMAIN.example/",
    "isPlaceholder": true,
    "flag": "user must set brief.project.targetURL before deploy"
  },
  "keywordDensity": {
    "primary": "AI議事録",
    "occurrences": 14,
    "totalWords": 980,
    "densityPct": 1.43,
    "withinTarget": true
  },
  "flaggedForOtherSkills": [
    "content-seo-writer: benefits H2 needs natural rewrite to include 'AI議事録 個人事業主'",
    "image-asset-generator: produce og-image.png 1200x630",
    "user-action: set brief.project.targetURL and re-run for real canonical"
  ]
}
```

### Step 14. Report back

```
オンページSEOが完了しました：
title:        [N] chars [OK]   primary KW front-loaded
description: >
   [N] chars [OK]   primary + [M] secondary + CTA
H1:           "[H1 text]"      primary KW: 含 / unique
H2/H3:        [valid]   supporting KW 配置: [k/total]
画像 alt:     [k/total] 有意の alt / [decorative-count] decorative
OGP:         complete (image URL: [path] — [exists or 要生成])
Twitter Card: summary_large_image
canonical:    [URL or placeholder]
KW密度 (primary): [N.NN]%  [within 0.5-2%]

引継:
- content-seo-writer: [N] 件のH2自然化リライト
- image-asset-generator: og-image.png 1200x630 生成
- user-action: targetURL 確定して再実行

出力: lp-workspace/06-seo/on-page.json
編集: lp-workspace/04-implementation/html/index.html (.backup 保存済)
次のステップ: schema-markup-generator
```

## Output

**File(s) modified:** `lp-workspace/04-implementation/html/index.html` (or Next.js equivalent), with `.backup` preserved.

**File written:** `lp-workspace/06-seo/on-page.json` — every optimized element + density check + flags.

## Quality checks

Before declaring done:
- [ ] `<title>` is 50–60 chars (or 28–35 zenkaku for Japanese) with primary KW in first 30 chars
- [ ] `<meta name="description">` is 140–155 chars, contains primary KW + at least one secondary + a CTA verb
- [ ] Exactly ONE `<h1>` in the document
- [ ] H1 contains primary KW (or flagged for content-seo-writer)
- [ ] Heading hierarchy is valid (no skipped levels)
- [ ] Every `<img>` has `alt` (descriptive OR empty for decorative with aria-hidden)
- [ ] Open Graph: og:title, og:description, og:image (+ width/height), og:url, og:type, og:site_name, og:locale all present
- [ ] Twitter Card: summary_large_image with title, description, image
- [ ] `<link rel="canonical">` present (real or flagged placeholder)
- [ ] URL slug recommendation documented in report
- [ ] Primary KW density 0.5%–2%
- [ ] No keyword stuffing in any heading or alt
- [ ] All file edits have `.backup`
- [ ] Report JSON lists flags for downstream skills

If any check fails, do NOT report success — fix it.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/keywords.schema.json` — input contract
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/seo-keyword-researcher/SKILL.md` — upstream; produces keywords.json
- `skills/lp-coder-html/SKILL.md` — upstream; produces the HTML that this skill edits
- `skills/schema-markup-generator/SKILL.md` — downstream; adds JSON-LD that complements meta
- `skills/technical-seo-auditor/SKILL.md` — downstream; robots/sitemap/canonical at a tech level
- `skills/content-seo-writer/SKILL.md` — downstream; rewrites body when on-page-seo flags an awkward injection
- `skills/image-asset-generator/SKILL.md` — sibling; produces the OG image
- web.dev / Meta description guidance
- Google Search Central: Title link best practices
