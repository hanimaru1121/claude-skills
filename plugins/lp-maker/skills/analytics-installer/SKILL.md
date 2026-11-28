---
name: analytics-installer
description: >
  This skill should be used when the user wants to install analytics and tracking scripts on a landing page — "analytics", "GA4", "Google Analytics", "GTM", "Google Tag Manager", "アナリティクス導入", "計測タグ設置", "Microsoft Clarity", "Hotjar", "Meta Pixel", "LinkedIn Insight Tag", "TikTok Pixel", "ヒートマップ導入", "Plausible", "Fathom", "cookie consent", "Cookiebot", "プライバシーポリシー対応の計測", "タグマネージャ設置". It generates the correct snippet for each tool, places them in the right location (`head` vs before `/body`), wires in cookie consent gates, and writes both the snippet file and an install report. Make sure to use this skill whenever a tier-4 implementation has shipped but no analytics tags are present yet, whenever the user mentions any of the supported analytics products, or whenever the orchestrator reaches Tier 8 Step 1 — because without analytics installed first, `conversion-tracking-setup`, `ab-test-planner`, and `heatmap-analyzer` have nothing to read from in production.
---

# analytics-installer

This skill installs the measurement layer of the landing page — the foundation every other CRO skill depends on. Without analytics on the page, every later decision (which CTA to A/B test, where users drop off, which sections users actually read) is a guess. Install the right tools, in the right place, in the right order — and make sure cookie consent is respected, because a beautifully tracked LP that violates 個人情報保護法 / GDPR is a liability, not an asset.

## When to use this skill

Run this skill when:
- `lp-workspace/04-implementation/html/index.html` (or `04-implementation/nextjs/`) exists
- `lp-workspace/08-cro/analytics-tags.html` does NOT exist yet (or the user wants to re-install)
- The orchestrator (`lp-maker`) reaches Tier 8 Step 1
- The user says "GA4入れて", "GTMセットアップして", "Clarity導入", "Meta Pixel貼って", "analytics install", "tracking setup"

Do NOT use this skill when:
- Implementation files don't exist — halt and route the user to `lp-coder-html` or `lp-coder-nextjs` first
- The user wants to define CV events themselves (that's `conversion-tracking-setup` — runs AFTER this)
- The user wants to analyze heatmap data already collected (that's `heatmap-analyzer`)

## Inputs

Required:
1. `lp-workspace/04-implementation/html/index.html` OR `lp-workspace/04-implementation/nextjs/` — the LP code that will receive the tags. WHY: without an HTML target you have nowhere to embed snippets.
2. `lp-workspace/00-brief.json` — pulls `business.uniqueValue` (for tool naming), `constraints.regulatoryDomain` (drives consent requirement), `goal.trafficSource` (drives which ad pixels are needed). WHY: regulatory domain decides whether tags must fire pre-consent or post-consent; traffic source decides which pixels are mandatory.

Optional but valuable:
- `lp-workspace/02-strategy/strategy.json` — `trafficAssumptions.primarySource` informs which ad pixels to default to.
- `lp-workspace/02-strategy/conversion-flow.json` — informs which CTAs need pixel events later (handoff context for `conversion-tracking-setup`).

If implementation files are missing, halt:

```
analyticsインストールには実装ファイルが必要です。
lp-coder-html もしくは lp-coder-nextjs を先に実行してください。
```

## Process

### Step 1. Read inputs and confirm tool selection

Read the brief, strategy, and implementation paths. Then ask the user which analytics stack to install. Default suggestion (free, comprehensive baseline):

- **GA4** — universal measurement standard. WHY default: industry-standard event model, every marketer can read it, free.
- **GTM (Google Tag Manager)** — tag container. WHY default: lets the marketing team add/update tags WITHOUT a dev deploy. Every tag update through a dev round-trip is ~2 days of latency; GTM collapses that to minutes.
- **Microsoft Clarity** — free heatmap + session recording. WHY default: zero-cost behavioural data with negligible performance overhead (≈30KB async). Captures dead clicks, rage clicks, and recordings out of the box.

Then ask about ad-channel pixels based on `strategy.trafficAssumptions.primarySource` and `brief.goal.trafficSource`:

- **Meta Pixel** — install if Facebook or Instagram ads are in the channel mix. WHY: without Pixel + CAPI, Meta's bidding cannot optimize for the LP's CV.
- **LinkedIn Insight Tag** — install if LinkedIn ads are present (mostly B2B).
- **TikTok Pixel** — install if TikTok ads.
- **X (Twitter) Pixel** — install if X ads.

Also ask about heatmap upgrade and privacy alternatives:

- **Hotjar** — paid alternative to Clarity. Recommend ONLY if the user explicitly wants Hotjar's funnel/feedback features. WHY not default: Clarity is free and covers ~80% of Hotjar's value.
- **Plausible / Fathom** — privacy-focused analytics. Recommend INSTEAD OF GA4 when `brief.constraints.regulatoryDomain` includes GDPR/EU traffic AND the brand has a privacy-first positioning. WHY: cookieless, no consent banner required in most jurisdictions, lighter weight (≈1KB).

Confirm the final list with the user before generating snippets.

### Step 2. Collect required IDs

For each selected tool, ask the user for its identifier. Do NOT fabricate or use placeholders that look real (e.g. NEVER write `G-XXXXXXXXXX` unchanged into the live HTML — leave a clearly marked `<!-- TODO: replace with real GA4 measurement ID -->` instead, or halt and ask).

- GA4: `G-XXXXXXXXXX` (Measurement ID)
- GTM: `GTM-XXXXXXX` (Container ID)
- Clarity: project ID
- Hotjar: site ID + version
- Meta Pixel: pixel ID (15-16 digit numeric)
- LinkedIn Insight Tag: partner ID
- TikTok Pixel: pixel code
- X Pixel: pixel ID
- Plausible: domain name + (optional) custom script URL for self-hosted
- Fathom: site ID

WHY ask explicitly: an LP shipped with a placeholder ID logs ZERO data and is invisible to the marketing team for as long as nobody notices.

### Step 3. Decide cookie-consent strategy

Read `brief.constraints.regulatoryDomain`:

- If it includes **GDPR / ePrivacy / EU traffic** → mandatory consent gate. Recommend Cookiebot or CookieYes (CMP — Consent Management Platform). WHY: in the EU, dropping a `_ga` cookie before consent is a violation; the fine for getting this wrong dwarfs any analytics benefit.
- If it includes only **個人情報保護法 (Japan)** without EU traffic → consent is not strictly required for measurement cookies, but a privacy policy link must reference the analytics tools used. Recommend a soft "cookieバナー" (notice + dismiss) pattern.
- If neither applies (pure JP, no PII, simple LP) → consent banner is optional; still link to プライバシーポリシー.

For the consent-required case, generate Consent Mode v2 wiring for GA4 and Meta:

```html
<!-- Default consent denied — fires BEFORE any analytics tag -->
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('consent', 'default', {
    'ad_storage': 'denied',
    'ad_user_data': 'denied',
    'ad_personalization': 'denied',
    'analytics_storage': 'denied',
    'wait_for_update': 500
  });
</script>
```

WHY Consent Mode v2 specifically: as of 2024, Google requires v2 for EEA ads to function. Tags still fire (so you get modeled conversions) but no cookies are written until consent is granted. This is the only way to comply AND keep ad bidding working.

### Step 4. Generate snippets in correct placement

Placement rules (WHY each matters):

| Tool | Location | Why |
|---|---|---|
| GTM (head part) | Top of `<head>`, BEFORE other scripts | GTM must initialize first so other tags can pipe through it |
| GTM (noscript) | Immediately after `<body>` open | Fallback for users with JS disabled |
| GA4 (gtag.js) | In `<head>`, after Consent Mode default | Earliest possible to capture page view, but after consent default |
| Consent Mode default | First in `<head>` before any Google tag | Must run before any other Google tag reads consent state |
| Microsoft Clarity | In `<head>`, async | Loads lazily; doesn't block render |
| Hotjar | In `<head>`, async | Same as Clarity |
| Meta Pixel | In `<head>`, after Consent Mode | Fire PageView automatically; needs consent context |
| LinkedIn Insight | Before `</body>` | LinkedIn's own placement recommendation |
| TikTok Pixel | In `<head>` | Standard placement |
| X Pixel | In `<head>` | Standard placement |
| Plausible | In `<head>` with `defer` | Lightweight, single script, defer is fine |
| Fathom | In `<head>` with `defer` | Same |

Use `async` for Clarity/Hotjar and `defer` for Plausible/Fathom — these are not critical-path and should NEVER block render. GA4's gtag.js is also async by default; never remove that attribute.

WHY GTM-first when both GTM and GA4 are present: best practice is to fire GA4 THROUGH GTM rather than directly with gtag.js, so the marketing team can adjust the GA4 config without touching code. In that case, do NOT install standalone GA4 — install GTM, and write a note in the report that GA4 should be added as a tag inside the GTM container.

### Step 5. Write snippets to `analytics-tags.html`

Create `lp-workspace/08-cro/` directory if missing. Write all snippets to `lp-workspace/08-cro/analytics-tags.html` with clear section headers:

```html
<!-- ==================== CONSENT MODE DEFAULT ==================== -->
<!-- Placement: FIRST script in <head>, before any Google tag -->
<script>...</script>

<!-- ==================== GTM HEAD ==================== -->
<!-- Placement: Top of <head>, immediately after consent default -->
<script>...</script>

<!-- ==================== GTM BODY (noscript) ==================== -->
<!-- Placement: Immediately after opening <body> tag -->
<noscript>...</noscript>

<!-- ==================== GA4 (skip if firing via GTM) ==================== -->
...
```

Each snippet block MUST include a comment indicating: (a) placement location, (b) consent dependency, (c) the replacement ID to swap in if templated.

### Step 6. Inject into implementation

Modify `lp-workspace/04-implementation/html/index.html` (or the equivalent Next.js entry — `_document.tsx` for pages router, `app/layout.tsx` for app router) to insert each snippet at its correct location.

For Next.js, use the `<Script>` component with the correct `strategy`:
- `strategy="beforeInteractive"` for consent default and GTM head
- `strategy="afterInteractive"` for GA4, Clarity, Hotjar, pixels
- `strategy="lazyOnload"` only for non-critical tags

WHY use `<Script>` not raw `<script>` in Next.js: Next's Script component handles hydration ordering correctly and avoids the double-execution bug that plain `<script>` tags trigger during client-side navigation.

Back up the original implementation files to `*.backup` before editing (workspace-schema rule).

### Step 7. Wire cookie consent (if required)

If consent is required, generate the consent banner integration:

- Add a placeholder div: `<div id="cookie-consent-root"></div>` immediately after `<body>`
- Provide the user with explicit instructions on integrating Cookiebot or CookieYes (account creation, domain group ID, embed snippet placement)
- Include the consent update bridge:

```html
<script>
  // Fires when user grants/denies consent — updates Google tags
  window.addEventListener('CookiebotOnAccept', function () {
    gtag('consent', 'update', {
      'ad_storage': Cookiebot.consent.marketing ? 'granted' : 'denied',
      'ad_user_data': Cookiebot.consent.marketing ? 'granted' : 'denied',
      'ad_personalization': Cookiebot.consent.marketing ? 'granted' : 'denied',
      'analytics_storage': Cookiebot.consent.statistics ? 'granted' : 'denied'
    });
  });
</script>
```

WHY a bridge is mandatory: without it, even after the user clicks "Accept", the consent state never updates and tags stay denied — silent measurement failure.

### Step 8. Write the install report

Write `lp-workspace/08-cro/analytics-install-report.json`:

```json
{
  "installedTools": [
    {
      "name": "GA4",
      "id": "G-XXXXXXXXXX",
      "placement": "head, after consent default",
      "consentGated": true,
      "loadStrategy": "async",
      "firesVia": "direct gtag.js"
    },
    {
      "name": "GTM",
      "id": "GTM-XXXXXXX",
      "placement": "head top + body noscript",
      "consentGated": true,
      "loadStrategy": "async",
      "firesVia": "container"
    }
  ],
  "consentStrategy": {
    "required": true,
    "regulation": "GDPR + 個人情報保護法",
    "cmpRecommended": "Cookiebot",
    "consentModeVersion": "v2"
  },
  "pendingIds": ["LinkedIn partner ID — user to provide"],
  "performanceImpact": {
    "estimatedKB": 65,
    "blocksRender": false
  },
  "nextSteps": [
    "conversion-tracking-setup — wire CV events",
    "Verify in GA4 DebugView before going live"
  ]
}
```

### Step 9. Report back

Tell the user:
- File written: `lp-workspace/08-cro/analytics-tags.html`
- Implementation file(s) updated (with `.backup` saved)
- Install report: `lp-workspace/08-cro/analytics-install-report.json`
- List of installed tools with IDs
- Any pending IDs the user must supply
- Verification steps (GA4 DebugView, GTM Preview Mode, Meta Pixel Helper)
- Recommended next skill: `conversion-tracking-setup`

## Output

**Files written:**
- `lp-workspace/08-cro/analytics-tags.html` — all snippets, sectioned and commented
- `lp-workspace/08-cro/analytics-install-report.json` — what was installed, IDs, consent strategy, performance impact, pending items
- Modified `lp-workspace/04-implementation/{html|nextjs}/...` files with `.backup` siblings

## Quality checks

Before declaring done:
- [ ] Every installed tag uses `async` or `defer` (no synchronous tags blocking render)
- [ ] Consent Mode default fires BEFORE any Google tag (verify script order in source HTML)
- [ ] GTM head and noscript blocks both present if GTM is installed
- [ ] No fabricated IDs in the live HTML — placeholders are clearly marked TODO
- [ ] Cookie consent bridge present if `consentStrategy.required === true`
- [ ] Performance impact estimate < 100KB total (warn if exceeded)
- [ ] Implementation files have `.backup` siblings
- [ ] Report JSON parses and lists every installed tool
- [ ] If GTM is installed, the report notes that GA4/Meta/etc. should be configured as GTM tags rather than inline scripts (to give marketing autonomy)
- [ ] Verification instructions are concrete (specific tool names: GA4 DebugView, GTM Preview, Meta Pixel Helper, Clarity Live)

If any check fails, do NOT report success.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/conversion-tracking-setup/SKILL.md` — immediate downstream consumer
- `skills/ab-test-planner/SKILL.md` — depends on GA4/Clarity being installed
- `skills/heatmap-analyzer/SKILL.md` — depends on Clarity/Hotjar being installed
- `skills/legal-compliance-checker/SKILL.md` — verifies consent strategy aligns with 個情法 obligations
- GA4 Setup Assistant: https://support.google.com/analytics/answer/9304153
- GTM Quick Start: https://developers.google.com/tag-platform/tag-manager/web
- Microsoft Clarity Install: https://clarity.microsoft.com
- Google Consent Mode v2: https://developers.google.com/tag-platform/security/guides/consent
