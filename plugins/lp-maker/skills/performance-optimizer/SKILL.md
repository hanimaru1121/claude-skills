---
name: performance-optimizer
description: >
  This skill should be used when the user wants to optimize an already-implemented landing page for Core Web Vitals — improving LCP (Largest Contentful Paint), INP (Interaction to Next Paint), and CLS (Cumulative Layout Shift) — through static analysis and direct edits of the implementation files. Triggers include "performance optimize", "Core Web Vitals", "LCP改善", "CLS直して", "INP", "高速化", "パフォーマンス改善", "ページ速度", "速くして", "preload", "lazy load", "critical CSS", "render-blocking 解消", or when the orchestrator (`lp-maker`) reaches Tier 5 Step 1 after implementation. Make sure to use this skill whenever the LP exists and the user wants real-world load performance — do NOT skip before SEO or deploy, because Core Web Vitals are a confirmed Google ranking signal AND a direct conversion lever (every 100ms of LCP costs ~1% conversion).
---

# performance-optimizer

This skill is the Core Web Vitals workhorse. It reads the implementation that `lp-coder-html` (or `lp-coder-nextjs`) produced, identifies the patterns that Google's Web Vitals framework penalizes, and edits the code to fix them — preloading the LCP image, swapping render-blocking links for deferred ones, inlining critical CSS, adding explicit dimensions to media, debouncing handlers, and adding the resource hints that Chrome's predictive prefetch can't fix on its own. It writes a structured before/after report so downstream tiers (SEO, Lighthouse, deploy) inherit a fast page.

Why care: Core Web Vitals are real ranking signals (confirmed by Google since 2021), and the thresholds are unforgiving — LCP < 2.5s, INP < 200ms, CLS < 0.1 to be in the "Good" bucket. A page in "Poor" gets de-ranked AND converts worse: Akamai, Walmart, and Cloudflare have all published data showing 100–200ms latency increases produce measurable conversion drops. This skill removes the deterministic, mechanically-detectable causes of vital failures before any Chrome session runs.

## When to use this skill

Run this skill when:
- `lp-workspace/04-implementation/html/index.html` OR `04-implementation/nextjs/` exists
- The orchestrator (`lp-maker`) reaches Tier 5 Step 1 after Tier 4 implementation
- The user says "パフォーマンス改善" / "Core Web Vitals" / "LCP直して" / "performance optimize" / "高速化" / "速くして"
- Before `lighthouse-fixer`, because Lighthouse's Performance category overlaps heavily with these checks and we want to enter Lighthouse with most easy fixes already applied

Do NOT use this skill when:
- Implementation doesn't exist — halt and route to `lp-coder-html` or `lp-coder-nextjs`
- The user wants only asset (image/font/SVG) optimization — route to `asset-optimizer`
- The user wants the Lighthouse-shape audit — route to `lighthouse-fixer`
- The user wants only a11y fixes — route to `a11y-auditor`

## Inputs

Required:
1. `lp-workspace/04-implementation/html/` OR `04-implementation/nextjs/` — implementation to read and edit. WHY: this skill operates on real source files; it never proposes hypothetical fixes.

Optional (read if present):
2. `lp-workspace/03-design/image-spec.json` — for known image dimensions when filling missing `width`/`height` attributes.
3. `lp-workspace/03-design/design-tokens.json` — for known font families when adding `font-display: swap` or `preconnect` hints.
4. `lp-workspace/00-brief.json` — `project.language` to confirm correct font subset choice (Japanese needs woff2 with appropriate Unicode ranges).
5. `lp-workspace/05-optimization/a11y-report.json` — to avoid undoing focus styles or skip-link patterns set by `a11y-auditor`.

If implementation is missing, halt:

```
パフォーマンス最適化には実装ファイルが必要です：
- lp-workspace/04-implementation/html/ or nextjs/ [不足 → lp-coder-html or lp-coder-nextjs]
```

## Process

### Step 1. Detect platform, scan, and baseline

Locate the implementation. Read every HTML, CSS, and JS file. For each, build an inventory of:
- Render-blocking resources (`<link rel="stylesheet">` in `<head>` without `media` or `onload` trick, `<script>` without `defer`/`async` in `<head>`)
- Largest probable LCP candidate (hero `<img>`, hero `<video poster>`, or large hero background)
- Images without `width` and `height` (CLS risk)
- Iframes / embeds without `width`/`height` (CLS risk)
- Web font declarations and whether `font-display` is set
- Scroll/resize/input handlers without debounce/throttle
- Long synchronous JS blocks (large top-level loops, big JSON.parse, sync XHR)
- Missing resource hints (no `preconnect` to font origins, no `preload` on LCP image, no `dns-prefetch` for third-party domains)

Estimate baseline vitals as bands (we cannot run Chrome here, so the report calls these "predicted" — actual numbers come from a later Lighthouse or PageSpeed Insights run):
- LCP: based on whether hero image is preloaded, whether render-blocking CSS exists, fonts loaded blocking
- INP: based on count and size of synchronous handlers, presence of long-running scripts
- CLS: based on count of images/iframes without dimensions and late-swap fonts

WHY baseline first: the report's value is in the before/after delta — fixing without measuring is unfalsifiable.

### Step 2. Optimize LCP (target < 2.5s)

**A. Preload the LCP candidate.** In `<head>`, add:

```html
<link rel="preload" as="image" href="/assets/images/hero.webp" imagesrcset="/assets/images/hero@1x.webp 1x, /assets/images/hero@2x.webp 2x" imagesizes="100vw" fetchpriority="high">
```

WHY: the browser starts the LCP image fetch as soon as it sees the `<link>` in head, before HTML parser reaches the `<img>` tag — typically saves 200–800ms on a real network.

**B. Set `fetchpriority="high"` on the hero `<img>` itself** (and remove `loading="lazy"` from any above-the-fold image). WHY: lazy-loading above-the-fold images delays LCP by an extra roundtrip while the browser waits for layout to confirm the element is in viewport.

**C. Inline critical CSS, defer the rest.** If the implementation has a single `<link rel="stylesheet">` blocking the head:
1. Identify the rules needed for above-the-fold rendering (`:root`, `body`, `header`, `#hero`, hero `<h1>`, primary CTA).
2. Inline them as `<style>` in `<head>`, capped at ~10KB.
3. Convert the main stylesheet link to non-blocking:

```html
<link rel="preload" href="/styles/main.css" as="style" onload="this.onload=null;this.rel='stylesheet'">
<noscript><link rel="stylesheet" href="/styles/main.css"></noscript>
```

WHY: render-blocking CSS pauses the entire render tree until the file arrives. Inlining the bytes the browser needs RIGHT NOW lets the page paint at parser-finished time instead of network-finished time.

**D. Defer non-critical JS.** Every `<script>` in `<head>` without `async`, `defer`, or `type="module"` blocks HTML parsing. Add `defer` to anything that needs DOM order; `async` to independent third-party tags; `type="module"` (implicitly deferred) for modern bundles.

**E. Self-host or preconnect web fonts.** If using Google Fonts:

```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700&display=swap" rel="stylesheet">
```

The `crossorigin` on `fonts.gstatic.com` is mandatory — without it the preconnect handshake is wasted because the actual font request uses CORS. WHY preconnect: saves the DNS + TCP + TLS roundtrips (~300–500ms on first font fetch).

**F. `font-display: swap` on every `@font-face`.** Use system fallback while web font loads, swap when ready. WHY: `font-display: block` (the default for many CDN configs) blocks text rendering up to 3 seconds — that text is the LCP element on most LPs.

### Step 3. Optimize INP (target < 200ms)

**A. Debounce scroll/resize/input handlers.** Find every `addEventListener('scroll', ...)`, `'resize'`, or `'input'` that doesn't already use IntersectionObserver, ResizeObserver, or debounce/throttle. Wrap them:

```js
function debounce(fn, ms = 100) {
  let t;
  return (...args) => {
    clearTimeout(t);
    t = setTimeout(() => fn(...args), ms);
  };
}
window.addEventListener('resize', debounce(handleResize, 150));
```

WHY: scroll/resize events can fire >60 times per second. Each handler call is a task on the main thread; a 50ms handler firing 60x/sec produces 3s of jank per second of scrolling, which destroys INP.

**B. Replace `scroll` listeners with `IntersectionObserver` for visibility triggers** (reveal-on-scroll, lazy-init). WHY: IntersectionObserver runs on the compositor thread and reports asynchronously — it doesn't block the main thread at all.

**C. Break long tasks.** Identify synchronous loops or parse operations >50ms (the Long Task threshold). Split with `await new Promise(r => setTimeout(r, 0))` between chunks, or use `requestIdleCallback` for non-urgent work, or wrap in `scheduler.postTask` where available.

**D. Virtualize long lists** if any section renders >50 cards/rows from JS. Render only what's near the viewport; recycle nodes on scroll. WHY: a 500-row DOM tree forces 500x layout cost on every interaction.

**E. Move heavy parse to Web Workers** if any sync `JSON.parse` of >100KB or any non-trivial computation runs in main-thread JS. WHY: the worker has its own thread; main thread stays responsive to clicks.

**F. Reduce JS execution.** Identify libraries that load but aren't used (dead code). Note them in the report for the user to remove or replace via build config. Avoid silently deleting third-party tags — that requires user confirmation.

### Step 4. Optimize CLS (target < 0.1)

**A. Explicit `width` and `height` attributes on every `<img>`, `<video>`, and `<iframe>`.** Use HTML attributes (not CSS) where possible:

```html
<img src="/assets/images/hero.webp" alt="..." width="1200" height="800">
```

WHY: the browser uses `width`/`height` attributes BEFORE CSS parses to compute the intrinsic aspect ratio and reserve space. If only CSS sets dimensions, the box is 0×0 until CSS arrives, then jumps to size — that jump is CLS.

Pull dimensions from `image-spec.json` if available; otherwise read the actual image file dimensions or compute from `srcset` largest. Never guess.

**B. `aspect-ratio` CSS for responsive media** that needs fluid width but reserved height:

```css
.responsive-img { width: 100%; height: auto; aspect-ratio: 3 / 2; }
```

**C. Reserve space for dynamic content.** Ad slots, embed widgets, lazy-loaded sections — give them a `min-height` placeholder matching expected content. WHY: any element inserted into the layout AFTER first paint shifts everything below it. A reserved box shifts nothing.

**D. Avoid late font swap CLS.** `font-display: swap` causes a small CLS when fonts arrive (FOUT). Mitigate by:
- Choosing fallback fonts with `size-adjust`, `ascent-override`, `descent-override` properties that match the web font's metrics. Modern CSS:

```css
@font-face {
  font-family: 'NotoSansFallback';
  src: local('Hiragino Kaku Gothic ProN'), local('YuGothic'), local('Meiryo');
  size-adjust: 100%;
  ascent-override: 88%;
  descent-override: 12%;
}
body { font-family: 'Noto Sans JP', 'NotoSansFallback', sans-serif; }
```

WHY: this aligns fallback metrics so the swap is invisible — no reflow, no CLS.

**E. Never insert content above existing content** after first paint (e.g. `prepend()`-ing a banner). Only append below.

### Step 5. Add HTTP/2 + resource hints

For every third-party origin referenced (analytics, fonts, CDN, embed), add:

```html
<link rel="dns-prefetch" href="//www.googletagmanager.com">
<link rel="preconnect" href="https://www.googletagmanager.com">
```

WHY: `dns-prefetch` is a cheap DNS lookup; `preconnect` adds TCP+TLS. For origins you're certain to need, preconnect. For maybe-needed (analytics that may not fire), dns-prefetch.

For ES module imports, add `modulepreload`:

```html
<link rel="modulepreload" href="/scripts/main.js">
```

WHY: tells the browser to fetch the module AND parse it eagerly, instead of waiting for the `<script type="module">` tag.

Cap total resource hints at ~10–15. WHY: each hint costs a tiny amount of memory and parser time; over-hinting actually slows the page.

### Step 6. Document recommended cache headers

The skill can't set HTTP headers (no server runs here), but it writes the recommendations into the `README.md` under `04-implementation/html/` (append, don't overwrite) and into the perf report:

```
# Recommended response headers (set in hosting / Vercel / Cloudflare)
/assets/images/*    Cache-Control: public, max-age=31536000, immutable
/assets/fonts/*     Cache-Control: public, max-age=31536000, immutable
/styles/main.css    Cache-Control: public, max-age=31536000, immutable  (use hashed filenames)
/scripts/main.js    Cache-Control: public, max-age=31536000, immutable  (use hashed filenames)
/index.html         Cache-Control: public, max-age=0, must-revalidate
```

WHY: hashed asset filenames + long max-age = client never re-downloads unchanged bytes. HTML must revalidate so users get the latest deploy.

### Step 7. Apply fixes and log every change

For each modification, write the file. For each change, log to the report with `before` / `after` strings and the affected file path.

If `lp-workspace/04-implementation/html/index.html.backup` does not yet exist, create it from the pre-edit version. WHY: per workspace convention, edits keep a recoverable original.

### Step 8. Compute predicted vitals deltas

Without running Chrome we can't measure exact ms, but we CAN predict directional impact per fix. Express each metric as a band:

- LCP: `excellent` (<2.5s) / `needs-improvement` (2.5–4s) / `poor` (>4s) — based on whether preload+inline-critical+fetchpriority+font-display:swap are now all present
- INP: based on count of remaining unbounded handlers, presence of long tasks
- CLS: based on % of media with explicit dimensions, font fallback metric override present

Compute a `before` band (from Step 1 inventory) and `after` band (from post-edit state).

### Step 9. Write `lp-workspace/05-optimization/perf-report.json`

```json
{
  "auditedAt": "2026-05-29T..",
  "implementation": "html",
  "note": "Predicted bands based on static analysis. Run lighthouse-fixer + actual Lighthouse for measured numbers.",
  "vitals": {
    "lcp": {
      "before": { "band": "poor", "reasons": ["hero image not preloaded", "render-blocking CSS", "font-display: block"] },
      "after": { "band": "excellent", "reasons": ["preload added", "critical CSS inlined", "font-display: swap"] }
    },
    "inp": {
      "before": { "band": "needs-improvement", "reasons": ["2 scroll handlers without debounce", "1 sync 80ms parse on load"] },
      "after": { "band": "excellent", "reasons": ["handlers debounced 150ms", "parse moved to requestIdleCallback"] }
    },
    "cls": {
      "before": { "band": "needs-improvement", "reasons": ["6 images without dimensions", "1 late-swap font"] },
      "after": { "band": "excellent", "reasons": ["dimensions set on all media", "fallback size-adjust matched"] }
    }
  },
  "changes": [
    {
      "id": "change-001",
      "category": "lcp",
      "file": "lp-workspace/04-implementation/html/index.html",
      "rule": "preload-lcp-image",
      "before": "no preload for hero image",
      "after": "<link rel='preload' as='image' href='/assets/images/hero.webp' fetchpriority='high'>",
      "predictedImpactMs": "-300 to -700"
    },
    {
      "id": "change-002",
      "category": "cls",
      "file": "lp-workspace/04-implementation/html/index.html",
      "rule": "image-dimensions",
      "before": "<img src='/assets/images/feature-1.png'>",
      "after": "<img src='/assets/images/feature-1.png' width='800' height='450'>",
      "predictedImpactCls": "-0.04"
    },
    {
      "id": "change-007",
      "category": "inp",
      "file": "lp-workspace/04-implementation/html/scripts/main.js",
      "rule": "debounce-handler",
      "before": "window.addEventListener('resize', updateLayout)",
      "after": "window.addEventListener('resize', debounce(updateLayout, 150))",
      "predictedImpactMs": "-30 per interaction"
    }
  ],
  "recommendedCacheHeaders": {
    "/assets/images/*": "public, max-age=31536000, immutable",
    "/assets/fonts/*": "public, max-age=31536000, immutable",
    "/styles/*": "public, max-age=31536000, immutable",
    "/scripts/*": "public, max-age=31536000, immutable",
    "/index.html": "public, max-age=0, must-revalidate"
  },
  "remainingRisks": [
    "Third-party analytics tag will be added later by analytics-installer — re-run this skill afterwards if INP regresses"
  ]
}
```

### Step 10. Report back

```
Core Web Vitals最適化が完了しました：
対象: lp-workspace/04-implementation/{html or nextjs}/
予測スコア (静的解析ベース):
  LCP: [poor] → [excellent]
  INP: [needs-improvement] → [excellent]
  CLS: [needs-improvement] → [excellent]

主な変更:
- LCP: hero画像の preload + fetchpriority='high' / critical CSS inline / font-display:swap
- INP: scroll/resize ハンドラを debounce / 長いタスクを分割
- CLS: [N] 件の画像/iframe に width/height を付与 / フォントフォールバックの size-adjust

変更ログ: lp-workspace/05-optimization/perf-report.json
推奨キャッシュヘッダー: 同レポート参照（hosting 側で設定）

次のステップ:
1. lighthouse-fixer で Lighthouse 4カテゴリ仕上げ
2. asset-optimizer で画像/フォント/SVG を軽量化
3. 実機 Lighthouse / PageSpeed Insights で計測 (Chrome 必須)
```

## Output

**Files modified:** `lp-workspace/04-implementation/html/*` or `04-implementation/nextjs/**/*` (direct edits, with `.backup` of originals).

**File written:** `lp-workspace/05-optimization/perf-report.json` — per-change log + predicted before/after vitals bands + cache header recommendations.

## Quality checks

Before declaring done:
- [ ] LCP candidate (hero image or hero video poster) has `<link rel="preload" as="image" fetchpriority="high">` in `<head>`
- [ ] No render-blocking `<link rel="stylesheet">` remains in `<head>` (must be inlined critical + preloaded async, or media-conditional)
- [ ] Critical CSS in `<head>` is ≤ 10KB
- [ ] Every `<script>` in `<head>` has `defer`, `async`, or `type="module"`
- [ ] Every web font origin has `preconnect` (with `crossorigin` if applicable)
- [ ] Every `@font-face` has `font-display: swap` (or `optional` for purely decorative)
- [ ] Every `<img>`, `<video>`, `<iframe>` has explicit `width` and `height` attributes (not just CSS)
- [ ] Hero `<img>` has `fetchpriority="high"` and does NOT have `loading="lazy"`
- [ ] Below-the-fold `<img>` has `loading="lazy"`
- [ ] No `scroll`/`resize`/`input` handler without debounce/throttle (or replaced by an Observer)
- [ ] No synchronous JS block estimated > 50ms left unaddressed
- [ ] Resource hints (`dns-prefetch`, `preconnect`, `modulepreload`) total ≤ 15
- [ ] Cache header recommendations written to report
- [ ] `.backup` files exist for every modified original
- [ ] Report JSON is valid and lists every change
- [ ] `a11y-report.json` flags (if present) were not regressed (skip link still first, focus rings intact)

If any check fails, do NOT report success — fix it.

## References

- web.dev / Core Web Vitals (https://web.dev/vitals/) — LCP, INP, CLS definitions and thresholds
- web.dev / Optimize LCP (https://web.dev/optimize-lcp/) — preload, priority hints, critical CSS
- web.dev / Optimize INP (https://web.dev/inp/) — long task, scheduler, debouncing
- web.dev / Optimize CLS (https://web.dev/optimize-cls/) — explicit dimensions, font fallback metrics
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/lp-coder-html/SKILL.md`, `skills/lp-coder-nextjs/SKILL.md` — upstream implementation
- `skills/a11y-auditor/SKILL.md` — sibling Tier 4/5 pre-pass; don't regress focus/skip-link patterns
- `skills/lighthouse-fixer/SKILL.md` — downstream; covers Best Practices / SEO / extra Performance
- `skills/asset-optimizer/SKILL.md` — sibling; handles image/font/SVG byte reduction
- `skills/analytics-installer/SKILL.md` — downstream; will add tags that may regress INP — rerun this skill if so
