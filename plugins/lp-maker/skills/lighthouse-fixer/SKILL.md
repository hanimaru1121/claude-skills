---
name: lighthouse-fixer
description: >
  This skill should be used when the user wants the landing page to score 90+ across ALL four Lighthouse categories — Performance, Accessibility, Best Practices, SEO — through static analysis that catches the audits Lighthouse almost certainly would flag, with fixes applied directly to the code. Triggers include "Lighthouse", "Lighthouseスコア", "Lighthouse fix", "Lighthouse 90", "PageSpeed Insights", "PSI", "Lighthouse audit", "best practices", "SEOチェック", or when the orchestrator (`lp-maker`) reaches Tier 5 Step 2 after `performance-optimizer`. Note that this skill does deterministic static analysis on Lighthouse audit patterns and does NOT run headless Chrome itself; the user runs actual Lighthouse afterwards. Make sure to use this skill AFTER `performance-optimizer` so easy Performance wins are already in place before the broader 4-category sweep.
---

# lighthouse-fixer

This skill predicts and fixes the Lighthouse audit failures that are deterministically detectable from source — the ~60% of Lighthouse's audit catalog that does not require runtime instrumentation. The remaining ~40% (network throttled timings, runtime CPU profiling, screenshot diff) only Chrome itself can score; this skill prepares the page so Chrome's measurements come in green when the user runs it.

Lighthouse scores in four categories: Performance, Accessibility, Best Practices, SEO. Each is calibrated to 0–100, and 90+ is the "Good" threshold in the green band. Hitting 90 in all four is the conventional bar for a production LP — Vercel and Cloudflare both surface Lighthouse scores in their dashboards. Three of the four categories are mostly static-analyzable; Performance is partially static (already optimized by `performance-optimizer`) and partially dynamic (this skill polishes the static remainder).

This skill does NOT run Chrome. It does deterministic source analysis and applies fixes against the published Lighthouse audit catalog. The report says `predicted` and `recommendedRun` — the user should run real Lighthouse afterwards.

## When to use this skill

Run this skill when:
- `lp-workspace/04-implementation/html/index.html` OR `04-implementation/nextjs/` exists
- `performance-optimizer` has already run (the report at `05-optimization/perf-report.json` exists) — this skill assumes the LCP/INP/CLS fundamentals are in place
- The orchestrator (`lp-maker`) reaches Tier 5 Step 2
- The user says "Lighthouse" / "Lighthouseスコア" / "PageSpeed Insights" / "PSI" / "Lighthouse 90" / "audit"

Do NOT use this skill when:
- Implementation doesn't exist — route to `lp-coder-html` or `lp-coder-nextjs`
- `performance-optimizer` hasn't run — route there first; otherwise this skill will redundantly find Performance issues that the prior skill is purpose-built to fix
- The user wants only a11y fixes — route to `a11y-auditor`
- The user wants only SEO meta/keyword work — route to `on-page-seo` (Tier 6) which is the canonical owner

## Inputs

Required:
1. `lp-workspace/04-implementation/html/` OR `04-implementation/nextjs/` — files to audit and edit. WHY: Lighthouse audits run against rendered HTML/CSS/JS; we analyze the source.
2. `lp-workspace/05-optimization/perf-report.json` — confirms `performance-optimizer` ran. WHY: avoids duplicate Performance fixes and lets this skill focus on the residual.

Optional:
3. `lp-workspace/05-optimization/a11y-report.json` — accessibility pre-pass log; complements Lighthouse's a11y category.
4. `lp-workspace/03-design/image-spec.json` — for image dimensions / formats used in "properly sized images" and "modern formats" audits.
5. `lp-workspace/00-brief.json` — `project.language` for `<html lang>` audit and hreflang.

If implementation or `perf-report.json` is missing, halt:

```
Lighthouse対応には以下が必要です：
- lp-workspace/04-implementation/html/ or nextjs/ [✓ or 不足 → lp-coder-html / lp-coder-nextjs]
- lp-workspace/05-optimization/perf-report.json [✓ or 不足 → performance-optimizer を先に実行]
```

## Process

### Step 1. Detect platform and load context

Read the implementation, the perf report, the a11y report (if present), the brief. Build a working set of every HTML/CSS/JS file and the meta tags currently in `<head>`.

### Step 2. Performance category — residual fixes

`performance-optimizer` handled the big wins. This skill adds the Lighthouse-named audits that the prior skill might not have touched:

**P-1. Properly sized images** (`uses-responsive-images`)
Check: for each `<img>`, the natural file dimensions are not more than ~2x the rendered dimensions on the largest viewport.
WHY: a 4000×3000 image rendered at 400×300 costs ~10x the bytes for no visible benefit on most displays. Lighthouse flags >25KB wasted bytes.
Fix: emit `srcset` with multiple sizes and a `sizes` attribute, OR document the resize as a task for `asset-optimizer`:

```html
<img src="/assets/images/hero-800.webp"
     srcset="/assets/images/hero-400.webp 400w,
             /assets/images/hero-800.webp 800w,
             /assets/images/hero-1600.webp 1600w"
     sizes="(max-width: 768px) 100vw, 800px"
     width="800" height="600" alt="...">
```

If the source files themselves are oversized, log the issue and let `asset-optimizer` resize them.

**P-2. Modern image formats** (`uses-webp-images`, `modern-image-formats`)
Check: are there `.jpg` or `.png` references? Are there matching `.webp` / `.avif` versions available?
WHY: WebP averages 30% smaller than JPEG at equivalent quality; AVIF ~50% smaller. Both are supported by >95% of modern browsers.
Fix: convert `<img>` to `<picture>` with format fallbacks:

```html
<picture>
  <source type="image/avif" srcset="/assets/images/hero.avif">
  <source type="image/webp" srcset="/assets/images/hero.webp">
  <img src="/assets/images/hero.jpg" alt="..." width="800" height="600">
</picture>
```

If `.webp`/`.avif` files don't yet exist, leave the markup ready and let `asset-optimizer` generate them. Log the dependency in the report.

**P-3. Text compression** (`uses-text-compression`)
Lighthouse flags this when CSS/JS/HTML/SVG over ~1.4KB is served without gzip/brotli. We cannot set HTTP headers, but document the hosting requirement:

```
# Hosting must enable Brotli (preferred) or gzip for: text/html, text/css, application/javascript, image/svg+xml, application/json
```

WHY: Brotli ~20% smaller than gzip for text. Vercel/Cloudflare enable Brotli by default — explicit confirmation just removes ambiguity.

**P-4. Unused CSS / JS** (`unused-css-rules`, `unused-javascript`)
Check: are there `<link rel="stylesheet">` or `<script>` tags loading large libraries (e.g. full jQuery, Bootstrap, GSAP) used only marginally?
WHY: a 100KB unused JS bundle still costs parse+compile+execution time even if nothing calls it.
Fix: flag for `asset-optimizer` to handle tree-shaking. If the implementation uses compiled Tailwind, verify `purge`/`content` paths are correct. If a JS library is loaded but no calls to it exist in `main.js`, log and recommend removal.

**P-5. Render-blocking resources** (`render-blocking-resources`)
Re-verify `performance-optimizer`'s work: no synchronous `<link rel="stylesheet">` or sync `<script>` in `<head>`. If any slipped through (e.g. an analytics tag that loads sync), fix or flag.

**P-6. Cumulative layout shift score** (`cumulative-layout-shift`) — re-verify all media has dimensions.

**P-7. Avoid an excessive DOM size** (`dom-size`)
Check: total DOM elements > 1500 or any single parent with > 60 children.
WHY: each element costs memory and slows style recalc.
Fix: flag for review. Long lists should virtualize; deeply nested wrappers should flatten.

### Step 3. Accessibility category — Lighthouse-specific items

`a11y-auditor` handled the core. This skill adds the few Lighthouse-specific audits that overlap or extend it:

**A-1. `[accesskey]` values are unique** — check across the page; rare but Lighthouse audits it.
**A-2. ARIA attributes are valid** — `role="button"` on something that's also a `<button>` is redundant; `aria-labelledby` pointing to a missing id is broken. Validate all ARIA references.
**A-3. ARIA roles are valid** — no `role="buton"` typos, no obsolete roles.
**A-4. Buttons have accessible names** — re-verify icon buttons have `aria-label`.
**A-5. `<dl>` lists are properly structured** — if any `<dl>` exists, ensure `<dt>` + `<dd>` pairing.
**A-6. `<th>` elements and elements with `[role=columnheader/rowheader]`** — if any table exists, verify scope/role.
**A-7. Touch targets — minimum size** — re-verify `min-h-[44px]` / `min-w-[44px]` on small interactive elements.

If `a11y-auditor` already addressed these, the report just notes "passed by upstream skill".

### Step 4. Best Practices category — the audits

**B-1. Uses HTTPS** (`is-on-https`)
Check: every external resource URL starts with `https://`. Find any `http://` references in `<script src>`, `<link href>`, `<img src>`, `<iframe src>`, CSS `url()`.
WHY: HTTP resources on an HTTPS page are mixed content; modern browsers block them outright.
Fix: rewrite to `https://`. If a third-party doesn't support HTTPS, flag for replacement.

**B-2. No browser errors logged to console** (`errors-in-console`)
We can't run the page, but we can scan for code patterns that produce console errors:
- `console.log` / `console.error` / `console.warn` calls in `main.js` (remove from production)
- Reference to undefined globals (e.g. `jQuery` used but not loaded)
- `JSON.parse` without try/catch on untrusted input
- `fetch` without `.catch`
Log warnings for each; recommend a test run.

**B-3. No deprecated APIs** (`deprecations`)
Scan for:
- `document.write` — never use
- `window.event` — non-standard
- `Application Cache` / `appcache` manifest — removed
- `<meta charset>` not in first 1024 bytes
- `unload` event listener — deprecated for back-forward cache reasons; use `pagehide` instead
- `webkit-` prefixed properties without modern equivalent
Fix where deterministic; flag where the user owns the call.

**B-4. Valid source maps** (`valid-source-maps`)
If `main.js.map` is referenced but doesn't exist, or maps reference paths that don't resolve, flag. Production builds typically ship source maps for error reporting tools (Sentry); recommend confirming the deploy step writes them.

**B-5. Images have correct aspect ratio** (`image-aspect-ratio`)
Check: where `<img>` has both `width`/`height` attributes AND CSS dimensions, the ratios match.
WHY: mismatched ratios stretch the image.
Fix: align attribute ratios with CSS, or remove CSS dimension forcing.

**B-6. Image elements appear at natural aspect ratio when no styles are applied** (`image-size-responsive`)
Check: `<img>` has either explicit dimensions OR responsive CSS (`max-width: 100%; height: auto;`).
Fix: add the responsive defaults to base CSS if missing.

**B-7. Page has the HTML doctype** (`doctype`)
Check: `<!doctype html>` is the very first thing in the file (no BOM, no whitespace before).

**B-8. Charset declaration** (`charset`)
Check: `<meta charset="utf-8">` is in the first 1024 bytes.

**B-9. No vulnerable libraries** (`no-vulnerable-libraries`)
If any explicit library version is referenced (`jquery@1.x`, old `axios@0.20`), flag based on common CVE knowledge. Recommend upgrading.

**B-10. Permissions Policy / Referrer Policy** — modern Best Practices includes:

```html
<meta name="referrer" content="strict-origin-when-cross-origin">
```

WHY: avoids leaking full URL to third-party resources. Reasonable default.

**B-11. Trusted Types / CSP** — beyond LP scope; note as optional hardening.

### Step 5. SEO category — the audits

(`on-page-seo` later does the deep SEO pass; this category covers Lighthouse-flagged items.)

**S-1. Meta description present and meaningful** (`meta-description`)
Check: `<meta name="description" content="...">` exists, content is 50–160 chars, not empty, not placeholder ("Lorem ipsum", "(filled by on-page-seo)").
Fix: if placeholder remains, log for `on-page-seo`. If absent entirely, generate a stub from `copy.json` hero subhead.

**S-2. Viewport meta** (`viewport`)
Check: `<meta name="viewport" content="width=device-width, initial-scale=1">`. No `maximum-scale=1` or `user-scalable=no`.

**S-3. `<title>` element present** (`document-title`)
Check: non-empty `<title>` in `<head>`.

**S-4. Robots not blocking** (`is-crawlable`)
Check: no `<meta name="robots" content="noindex">` accidentally left from staging. No `X-Robots-Tag` header recommendation (HTTP, not HTML).
WHY: a stray `noindex` in production is the single most common SEO disaster.
Fix: if found, REPLACE with `<meta name="robots" content="index, follow">` and FLAG LOUDLY in the report.

**S-5. Links have descriptive text** (`link-text`)
Re-verify `a11y-auditor`'s pass on "Read more" / "詳細はこちら". Lighthouse audits the same.

**S-6. Links are crawlable** (`crawlable-anchors`)
Check: every `<a>` has a real `href` (not `href="#"` or `href="javascript:void(0)"`). JS-only "links" should be `<button>`.
WHY: a fake `href` is invisible to Google's crawler.

**S-7. `hreflang` valid for multi-language** (`hreflang`)
Check: only if the brief or implementation indicates multi-language. Verify codes are valid ISO (e.g. `ja`, `en-US`).
Fix: add or correct. If single-language, skip this audit.

**S-8. `<html lang>` set** (`html-has-lang`, `html-lang-valid`)
Re-verify `a11y-auditor`'s pass. Lighthouse audits the same value.

**S-9. Tap targets sized** (`tap-targets`)
Mobile-specific: interactive elements ≥ 48×48 with adequate spacing. Re-verify.

**S-10. Structured data** (`structured-data`)
Lighthouse only checks presence (not correctness). If no `<script type="application/ld+json">` exists, flag for `schema-markup-generator` (Tier 6).

### Step 6. Apply fixes; flag what cannot be fixed here

For each fix, edit the file. For each issue that requires another skill (e.g. SEO meta, schema markup, image regeneration), flag in the report with the owning skill name. Create `.backup` of every file before edit if not already created by `performance-optimizer`.

### Step 7. Predict per-category scores

Per category, count predicted-failing audits weighted by Lighthouse's published weights (Performance audits are heavily weighted; SEO audits roughly equal). Express predicted score as a band:

- `predicted-90-plus`: no predicted-failing audits remain in the category
- `predicted-80-90`: 1–2 minor flagged items remain (e.g. structured data not yet generated)
- `predicted-below-80`: critical issue remains (e.g. render-blocking still present, no meta description)

These are bands, not numbers. The actual numbers come from the user's real Lighthouse run.

### Step 8. Write `lp-workspace/05-optimization/lighthouse.json`

```json
{
  "auditedAt": "2026-05-29T..",
  "implementation": "html",
  "note": "Static-analysis predictions of Lighthouse audit results. Run actual Lighthouse (Chrome DevTools / PageSpeed Insights / CLI) for measured scores.",
  "categories": {
    "performance": {
      "predictedBand": "predicted-90-plus",
      "appliedFixes": ["P-1", "P-2", "P-5", "P-6"],
      "remainingFlags": ["P-2 awaits asset-optimizer to generate .webp/.avif files"]
    },
    "accessibility": {
      "predictedBand": "predicted-90-plus",
      "appliedFixes": ["A-2", "A-7"],
      "remainingFlags": []
    },
    "bestPractices": {
      "predictedBand": "predicted-90-plus",
      "appliedFixes": ["B-1", "B-3", "B-7", "B-8", "B-10"],
      "remainingFlags": ["B-9: confirm library versions before deploy"]
    },
    "seo": {
      "predictedBand": "predicted-80-90",
      "appliedFixes": ["S-2", "S-3", "S-4", "S-6", "S-8"],
      "remainingFlags": ["S-1: meta description still placeholder — on-page-seo will fill", "S-10: no JSON-LD yet — schema-markup-generator will add"]
    }
  },
  "predictedIssues": [
    {
      "id": "issue-001",
      "category": "performance",
      "audit": "uses-webp-images",
      "severity": "medium",
      "file": "lp-workspace/04-implementation/html/index.html",
      "status": "markup-prepared",
      "note": "Switched to <picture> with avif/webp/jpg fallbacks. .webp and .avif files do not yet exist — asset-optimizer will generate."
    },
    {
      "id": "issue-007",
      "category": "bestPractices",
      "audit": "errors-in-console",
      "severity": "low",
      "file": "lp-workspace/04-implementation/html/scripts/main.js",
      "status": "fixed",
      "before": "3 console.log calls present",
      "after": "all console.log removed; one console.warn for misconfig retained"
    },
    {
      "id": "issue-012",
      "category": "seo",
      "audit": "is-crawlable",
      "severity": "critical-if-not-caught",
      "file": "lp-workspace/04-implementation/html/index.html",
      "status": "fixed",
      "before": "<meta name='robots' content='noindex'> (likely staging leftover)",
      "after": "<meta name='robots' content='index, follow'>",
      "note": "Verify intended — noindex was present; replaced. If staging copy, revert before staging deploy."
    }
  ],
  "appliedFixes": 23,
  "flaggedForOtherSkills": 5,
  "recommendedRun": "After all Tier 5 skills complete, run: npx lighthouse https://YOUR_DEPLOY_URL --view"
}
```

### Step 9. Report back

```
Lighthouse対応 (静的解析ベース) が完了しました：
カテゴリ予測:
  Performance: predicted-90-plus
  Accessibility: predicted-90-plus
  Best Practices: predicted-90-plus
  SEO: predicted-80-90 (meta description / JSON-LD 待ち)

適用修正: [N] 件 / 他Skillへ引継: [M] 件

主な修正:
- <picture> with avif/webp/jpg fallback マークアップ準備 (asset-optimizer が生成)
- console.log / 古い API 呼び出しを除去
- HTTPS のみ / referrer policy / charset / doctype 正規化
- robots noindex (staging残骸の可能性) を index に修正 -- 要確認
- meta description / viewport / title / hreflang 確認

引継:
- on-page-seo: 本物の meta description 充足
- schema-markup-generator: JSON-LD 追加
- asset-optimizer: webp/avif 生成 + 画像リサイズ

レポート: lp-workspace/05-optimization/lighthouse.json

重要: これは静的解析の予測です。実機 Lighthouse を必ず実行してください:
  npx lighthouse https://YOUR_URL --view
  または Chrome DevTools > Lighthouse タブ
  または PageSpeed Insights (https://pagespeed.web.dev/)
```

## Output

**Files modified:** `lp-workspace/04-implementation/html/*` or `04-implementation/nextjs/**/*` (direct edits, with `.backup`).

**File written:** `lp-workspace/05-optimization/lighthouse.json` — predicted-issues + applied-fixes per category.

## Quality checks

Before declaring done:
- [ ] No `http://` URLs in `<script src>`, `<link href>`, `<img src>`, `<iframe src>`, CSS `url()`
- [ ] No `console.log` in shipped `scripts/main.js` (warn/error are OK if intentional)
- [ ] No `document.write` / `unload` event / appcache reference
- [ ] `<!doctype html>` is first line of every HTML file; `<meta charset="utf-8">` in first 1024 bytes
- [ ] `<meta name="viewport">` correct (no user-scalable=no)
- [ ] `<meta name="referrer" content="strict-origin-when-cross-origin">` present
- [ ] `<title>` present and meaningful; `<meta name="description">` present (placeholder explicitly flagged)
- [ ] No `<meta name="robots" content="noindex">` in production (or explicitly flagged loudly)
- [ ] Every `<a>` has a real `href` (no `#` / `javascript:void(0)`)
- [ ] `<picture>` fallback markup prepared where modern image formats are flagged (even if files not yet generated)
- [ ] `srcset` + `sizes` added to images that need responsive sizing
- [ ] DOM size / nesting depth flagged if extreme (>1500 nodes or >60 sibling children)
- [ ] ARIA references validated (no `aria-labelledby` to missing id)
- [ ] Cache header recommendations (already in perf-report) acknowledged
- [ ] Report JSON valid; lists every prediction with category and audit name; clearly states bands are predictions not measurements
- [ ] User instructed to run actual Lighthouse afterwards

If any check fails, do NOT report success — fix it.

## References

- Lighthouse audit catalog (https://developer.chrome.com/docs/lighthouse/) — every audit name and its criteria
- web.dev / Lighthouse Performance (https://web.dev/performance-scoring/) — score weighting
- web.dev / Lighthouse Best Practices (https://web.dev/lighthouse-best-practices/) — full audit list
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/lp-coder-html/SKILL.md`, `skills/lp-coder-nextjs/SKILL.md` — upstream implementation
- `skills/performance-optimizer/SKILL.md` — required upstream; handles the big Performance wins
- `skills/a11y-auditor/SKILL.md` — sibling; the Accessibility category overlaps
- `skills/asset-optimizer/SKILL.md` — sibling/downstream; generates webp/avif and resizes images
- `skills/on-page-seo/SKILL.md` — Tier 6; fills meta description and other on-page SEO
- `skills/schema-markup-generator/SKILL.md` — Tier 6; adds JSON-LD that Lighthouse SEO flags
