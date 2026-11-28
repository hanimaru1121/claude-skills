---
name: cross-browser-tester
description: >
  This skill should be used when the user wants a cross-browser compatibility check — a static analysis of the implementation's CSS and JS feature usage (backdrop-filter, :has(), dialog, svh/dvh, aspect-ratio, container queries, ES2020+ syntax) against modern browser support (Chrome, Edge, Firefox, Safari macOS, Safari iOS), producing a compatibility matrix, recommended polyfills, and a Browserslist config. Triggers include "ブラウザ互換性", "Safariチェック", "iOS Safari", "クロスブラウザ", "cross-browser", "caniuse", "Browserslist", "polyfill", "webkit prefix 必要？", "backdrop-filter", ":has() 使える？", or when the orchestrator (`lp-maker`) reaches Tier 9. Make sure to use this skill whenever the LP touches modern CSS/JS or targets iOS Safari (notoriously the most lagging-behind tier-1 browser).
---

# cross-browser-tester

This skill is the cross-browser guardian for the implementation tier. Most Claude-driven workflows can't actually launch Chrome, Firefox, Safari macOS, Safari iOS, and Edge to render the LP — and even if they could, manually opening five browsers per project does not scale. So this skill takes a different approach: it does deterministic static analysis of the CSS and JS feature usage, cross-references each feature against published browser-support data, and produces a report that says exactly which features will break, on which browser, and what to do about it. The user can then either ship with the noted fallbacks or ask this skill to apply fixes inline.

Why this matters: ~60% of post-launch "the page is broken" tickets stem from one of a small set of recurring cross-browser issues. iOS Safari lags behind Chrome by 6–12 months on most features and is the #1 source of "works on my MacBook but not on the client's iPhone". `backdrop-filter` requires `-webkit-` for Safari ≤ 17. `gap` on flexbox missed Safari < 14.1. The `:has()` selector only landed in Safari 15.4 (March 2022) and Firefox 121 (December 2023). The `<dialog>` element only got full Safari support in 15.4. Viewport units `svh`/`dvh` need Safari 15.4+. Container queries need Safari 16+. None of these are exotic — they're all things lp-coder-html or visual-mockup-designer might emit because they're "modern best practice". This skill catches them before users see the broken page.

NOTE: IE 11 is end-of-life since June 2022 (Microsoft) and we do NOT target it. This skill targets the "last 2 versions" of each evergreen browser plus the iOS Safari versions still in meaningful use (typically iOS 15.4+ ≈ 95%+ of iOS users).

## When to use this skill

Run this skill when:
- Implementation exists at `lp-workspace/04-implementation/html/` or `nextjs/`
- The orchestrator reaches Tier 9
- The user says "ブラウザ互換性チェック" / "Safariで見られる？" / "iOSで崩れない？" / "caniuse確認" / "cross-browser test"
- After major CSS/JS additions (animations, modals, anything using container queries, `:has()`, etc.)
- Before deployment to a brand-conscious client who will check on their iPhone

Do NOT use this skill when:
- Implementation doesn't exist — route to `lp-coder-*`
- The user wants performance optimization — that's `performance-optimizer` (different concern: speed, not compat)
- The user wants visual design review — that's `visual-mockup-designer` (different concern: aesthetics, not compat)

## Inputs

Required:
1. `lp-workspace/04-implementation/html/` OR `nextjs/` — files to scan.

Optional:
2. `lp-workspace/00-brief.json` — `project.targetBrowsers` if user specified (e.g. "iOS Safari 15+"), `project.targetDevices` (mobile-heavy briefs raise iOS Safari priority).
3. `lp-workspace/03-design/design-tokens.json` — to know which font formats are used (WOFF2 vs older).
4. Whether a browser tool (e.g. Claude in Chrome) is available (optional visual smoke check).
5. Whether Playwright MCP tools are present (optional real-browser run).

If implementation is missing, halt:

```
ブラウザ互換性チェックには実装ファイルが必要です：
- lp-workspace/04-implementation/html/ または nextjs/ [不足 → lp-coder-html / lp-coder-nextjs]
```

## Process

### Step 1. Determine target browser matrix

Default target matrix (modify if brief specifies otherwise):

| Browser | Min version | Rationale |
|---|---|---|
| Chrome | last 2 versions | evergreen |
| Edge | last 2 versions | evergreen, Chromium |
| Firefox | last 2 versions | evergreen |
| Safari macOS | 15.4+ | ~98% of macOS users |
| Safari iOS | 15.4+ | ~95% of iOS users (iOS 15 cutoff = iPhone 6s+) |
| Samsung Internet | last 2 | dominant Android secondary browser |

If brief specifies a wider matrix (e.g. "Safari 13+", "Android Chrome 80+"), use that.

WHY 15.4 cutoff for Safari: this is the version that landed `:has()`, `dialog`, container queries, `svh`/`dvh`, accent-color, and a host of modern features. Below it, the feature set is dramatically smaller and the "broken on iOS" rate spikes. 15.4 shipped March 2022 and now covers ~95%+ of iOS devices in the wild.

### Step 2. Scan CSS for feature usage

Open all `*.css` files plus `<style>` blocks inside `*.html`. Detect occurrences of:

**High-risk modern features:**
- `backdrop-filter` — needs `-webkit-backdrop-filter` for Safari ≤ 17.
- `:has(...)` selector — Safari 15.4+, Chrome 105+, Firefox 121+. Below those, the rule does nothing.
- `container-type`, `container-name`, `@container` queries — Safari 16+, Chrome 105+, Firefox 110+.
- Viewport units `svh`, `dvh`, `lvh`, `svw`, `dvw`, `lvw` — Safari 15.4+, Chrome 108+, Firefox 101+.
- `aspect-ratio` — Safari 15+, Chrome 88+, Firefox 89+.
- `gap` on flexbox (NOT grid; grid is fine) — Safari 14.1+, Chrome 84+, Firefox 63+.
- `accent-color` — Safari 15.4+, Chrome 93+, Firefox 92+.
- `scroll-snap-*` — broadly supported but Safari has historical quirks; flag if used heavily.
- `position: sticky` — supported but iOS Safari has long-standing bugs inside scrollable containers.
- `overscroll-behavior` — Safari 16+. Below that, ignored.
- `text-wrap: balance` / `text-wrap: pretty` — Chrome 114+ / 117+, Safari TP. Treat as progressive enhancement.
- `color-mix(...)` — Safari 16.2+, Chrome 111+, Firefox 113+.
- `:focus-visible` — Safari 15.4+, broadly OK now.
- CSS Nesting (`& > .child { … }`) — Safari 16.5+, Chrome 112+, Firefox 117+.
- `oklch()`, `oklab()`, `lch()`, `lab()` color functions — Safari 15.4+ for lch/lab, 16.2+ for oklch/oklab.
- `@property` custom property registration — Safari 16.4+.
- `:is()`, `:where()` — broadly supported, Safari 14+.
- `inset` shorthand — Safari 14.1+.

**Element-level features:**
- `<dialog>` element — Safari 15.4+, Chrome 37+, Firefox 98+. Below 15.4 Safari, treat as `<div role="dialog">`.
- `<details>`/`<summary>` — fine everywhere.
- Native `<picture>` with `<source type="image/avif">` — Safari 16+.
- WebP — Safari 14+; AVIF — Safari 16+.

**Webkit-prefix-needed features** (still required in 2026 for Safari ≤ 17):
- `-webkit-backdrop-filter` (for `backdrop-filter`)
- `-webkit-line-clamp` (for multi-line text truncation; standard `line-clamp` is shipping but Safari still wants the prefixed form for older versions)
- `-webkit-mask-image` (for `mask-image` on Safari < 16)
- `-webkit-appearance: none` (still needed on form controls in Safari)
- `-webkit-tap-highlight-color` (only Safari; not standard but commonly used)
- `-webkit-overflow-scrolling: touch` (deprecated but some legacy code still includes it; flag for removal)

For each feature found, log the file, line, the snippet, the minimum browser version that supports it, and whether the current usage is safe (has prefix / has fallback) or unsafe.

### Step 3. Scan JS for feature usage

Open all `*.js`, `*.jsx`, `*.tsx`, `*.ts`. Detect:

**ES syntax features:**
- Optional chaining `?.` — Safari 13.1+, Chrome 80+, Firefox 74+ (broadly safe).
- Nullish coalescing `??` — same as above.
- Logical assignment `??=`, `||=`, `&&=` — Safari 14+, Chrome 85+, Firefox 79+.
- `Object.hasOwn(...)` — Safari 15.4+, Chrome 93+, Firefox 92+. Older code uses `Object.prototype.hasOwnProperty.call(obj, key)`.
- `at(-1)` on arrays/strings — Safari 15.4+, Chrome 92+, Firefox 90+.
- `structuredClone(...)` — Safari 15.4+, Chrome 98+, Firefox 94+.
- `Array.prototype.findLast`, `findLastIndex` — Safari 15.4+, Chrome 97+, Firefox 104+.
- Top-level `await` (modules) — Safari 15+, Chrome 89+, Firefox 89+.
- Class private fields `#field` — Safari 14.1+, Chrome 74+, Firefox 90+.
- Static class blocks `static { … }` — Safari 16.4+, Chrome 94+, Firefox 93+.
- `Promise.any`, `Promise.allSettled` — broadly supported.

**Web API features:**
- `IntersectionObserver` — broadly supported (Safari 12.1+); fine.
- `ResizeObserver` — broadly supported (Safari 13.1+); fine.
- `MutationObserver` — universal; fine.
- `requestIdleCallback` — Chrome 47+, Firefox 55+, NOT supported in Safari. If used, must have polyfill or fallback to `setTimeout(fn, 1)`.
- `View Transitions API` (`document.startViewTransition`) — Chrome 111+, NOT yet in Safari/Firefox stable as of cutoff. Must be feature-detected.
- `Web Share API` (`navigator.share`) — Safari yes, Chrome desktop limited. Feature-detect.
- `navigator.clipboard.writeText` — broadly supported; fine.
- `crypto.randomUUID` — Safari 15.4+, Chrome 92+, Firefox 95+.
- `URL.canParse` — Safari 17+, Chrome 120+. Fallback: try/catch around `new URL()`.
- `Array.fromAsync` — Safari 16.4+, Chrome 121+, Firefox 115+.

For each, log feature, file, line, minimum supported version, and whether feature detection is present.

### Step 4. Specific known-issue checks

These are the recurring issues that account for the bulk of cross-browser bug reports:

1. **`backdrop-filter` without `-webkit-` prefix**: scan for `backdrop-filter:` without an adjacent `-webkit-backdrop-filter:` line. AUTOFIX by adding the prefixed declaration immediately before.

2. **`gap` on flexbox containers when targeting Safari ≤ 14**: detect `display: flex; ...; gap:` combos. If brief explicitly targets Safari < 14.1, flag with fallback recommendation (margin-based spacing).

3. **`:has()` used for critical layout/visibility**: if `:has()` is used to hide/show a critical block, it must have a fallback because in Firefox < 121 the whole rule is ignored. Flag with severity "high" if critical; "info" if cosmetic.

4. **`<dialog>` without polyfill**: detect `<dialog>` elements. If brief targets Safari < 15.4, recommend either the [dialog-polyfill](https://github.com/GoogleChrome/dialog-polyfill) or a `<div role="dialog">` fallback.

5. **`svh` / `dvh` without `vh` fallback**: `height: 100dvh;` alone breaks on Safari < 15.4. Recommend:
   ```css
   .full { height: 100vh; height: 100dvh; }
   ```
   AUTOFIX by inserting the `vh` line before the `dvh` line.

6. **`aspect-ratio` without explicit width/height fallback**: in older Safari/Firefox the aspect-ratio is ignored, collapsing the box. Recommend setting `width` and a `min-height` fallback for critical visual elements.

7. **Container queries without media-query fallback**: if `@container` is used and brief targets Safari < 16, recommend media-query equivalents for critical responsive behavior.

8. **`position: sticky` inside an overflow container on iOS Safari**: detect sticky elements inside `overflow: auto`/`scroll` parents — Safari has bugs here. Flag for visual verification.

9. **iOS Safari 100vh hero**: detect `height: 100vh` on hero elements. iOS Safari's address bar makes 100vh taller than the visible viewport. AUTOFIX by adding `min-height: -webkit-fill-available;` and recommend `100svh`.

10. **`smooth` scroll behavior on iOS**: `scroll-behavior: smooth` was added to iOS Safari only in 15.4. If brief targets older, fall back to JS smooth-scroll polyfill.

11. **Date input on iOS**: `<input type="date">` UX on iOS Safari is dramatically different from Chrome — flag for visual review.

12. **`text-wrap: balance` on headlines**: Safari shipped only TP. If used for hero headlines, OK as progressive enhancement but flag awareness.

13. **`accent-color` on form controls**: Safari 15.4+. If used for `<input type="checkbox">` color, falls back to default checkbox color in older Safari.

14. **CSS Nesting in production**: requires Safari 16.5+, Chrome 112+, Firefox 117+. If brief targets older, must be compiled away (PostCSS/Sass). Flag for build pipeline confirmation.

15. **`color-scheme: dark light` meta**: well supported but verify it's set if the LP uses CSS `light-dark()` color function.

### Step 5. Generate Browserslist recommendation

Compute and recommend a `.browserslistrc` (or `browserslist` field in package.json):

```
# default modern matrix used by cross-browser-tester
last 2 versions
not dead
not op_mini all
iOS >= 15.4
Safari >= 15.4
```

If the brief tightens or loosens the matrix, adjust. Browserslist is the input downstream tools (`autoprefixer`, `@babel/preset-env`, `core-js`, `lightningcss`) read to decide what to compile and prefix.

WHY: every modern build tool reads Browserslist. Once it's set correctly, autoprefixer adds `-webkit-` prefixes where needed; Babel transpiles ES2020+ where needed; core-js polyfills only what's needed. Without a Browserslist, tools default to overly-broad targets and ship more polyfill than necessary (bloat) or too few (breakage).

### Step 6. Generate per-finding fix instructions

For each finding, the report must include a "howToFix" field with one of:

- "Add `-webkit-{feature}` prefix immediately before the unprefixed declaration"
- "Add `vh` fallback before `dvh` in the same declaration block"
- "Wrap `:has()` rule in `@supports selector(:has(*)) { ... }` and provide a non-`:has` fallback rule"
- "Provide a `<div role=\"dialog\">` fallback or include the dialog-polyfill script"
- "Add feature detection: `if ('startViewTransition' in document) { ... } else { /* sync fallback */ }`"
- etc.

Each instruction should be short and precise enough that a junior dev can apply it without further research.

### Step 7. OPTIONAL — browser visual smoke check

If a browser tool (e.g. Claude in Chrome) is available:
1. Navigate to a local preview URL (if user has one running) or serve the file via the existing setup.
2. Take a screenshot at default desktop viewport (1440×900).
3. Resize to mobile viewport (390×844 — iPhone 14-class) and re-screenshot.
4. Check the console for errors via `read_console_messages`.
5. Compare screenshots qualitatively: are there visible overflow / layout collapse / missing styles?

Note in the report: "Visual smoke checks performed in Chrome only — does NOT verify Safari/Firefox rendering."

### Step 8. OPTIONAL — Playwright MCP real-browser test

If Playwright MCP tools are present:
1. Launch headless Chromium, Firefox, WebKit (Playwright's WebKit ≈ Safari engine).
2. Load the page in each.
3. Screenshot each at desktop and mobile viewports.
4. Diff screenshots; flag any visual divergence > threshold.
5. Capture console errors per browser.

Note in the report which browsers were actually tested vs analyzed statically.

### Step 9. Write the compat report

Write `lp-workspace/09-qa/browser-compat.json`:

```json
{
  "auditedAt": "ISO-8601",
  "implementation": "html",
  "targetMatrix": {
    "Chrome": "last 2",
    "Edge": "last 2",
    "Firefox": "last 2",
    "Safari": ">= 15.4",
    "iOS Safari": ">= 15.4",
    "Samsung Internet": "last 2"
  },
  "browserslist": "last 2 versions, not dead, not op_mini all, iOS >= 15.4, Safari >= 15.4",
  "summary": {
    "featuresScanned": 38,
    "issuesFound": 7,
    "autoFixed": 3,
    "flagged": 4,
    "polyfillsRecommended": 1
  },
  "compatibilityMatrix": [
    {
      "feature": "backdrop-filter",
      "usedIn": ["styles/main.css:142", "index.html:67"],
      "supportFrom": { "Chrome": "76", "Firefox": "103", "Safari": "18 (15+ prefixed)", "iOS Safari": "18 (15+ prefixed)" },
      "status": "safe",
      "notes": "Webkit prefix added automatically."
    },
    {
      "feature": ":has() selector",
      "usedIn": ["styles/main.css:88"],
      "supportFrom": { "Chrome": "105", "Firefox": "121", "Safari": "15.4", "iOS Safari": "15.4" },
      "status": "warn",
      "notes": "Firefox < 121 (Dec 2023) ignores rule. Used for FAQ chevron rotation — cosmetic only, acceptable."
    },
    {
      "feature": "dialog element",
      "usedIn": ["index.html:412"],
      "supportFrom": { "Chrome": "37", "Firefox": "98", "Safari": "15.4", "iOS Safari": "15.4" },
      "status": "warn",
      "notes": "If targeting Safari < 15.4, include dialog-polyfill."
    }
  ],
  "findings": [
    {
      "id": "compat-001",
      "feature": "backdrop-filter",
      "severity": "medium",
      "file": "styles/main.css",
      "line": 142,
      "issue": "Missing -webkit-backdrop-filter prefix",
      "howToFix": "Add `-webkit-backdrop-filter: blur(8px);` immediately before the unprefixed declaration.",
      "status": "auto-fixed"
    },
    {
      "id": "compat-002",
      "feature": "100vh on hero",
      "severity": "high",
      "file": "styles/main.css",
      "line": 56,
      "issue": "iOS Safari address bar will overflow 100vh hero.",
      "howToFix": "Change `height: 100vh` to `height: 100vh; height: 100dvh;` and add `min-height: -webkit-fill-available;`.",
      "status": "auto-fixed"
    },
    {
      "id": "compat-003",
      "feature": "dialog element",
      "severity": "medium",
      "file": "index.html",
      "line": 412,
      "issue": "Used without polyfill; brief does not specify Safari minimum.",
      "howToFix": "If targeting Safari < 15.4, include https://github.com/GoogleChrome/dialog-polyfill or use a `<div role=\"dialog\">` fallback.",
      "status": "flagged"
    }
  ],
  "recommendedPolyfills": [
    {
      "name": "dialog-polyfill",
      "size": "~3KB gz",
      "url": "https://github.com/GoogleChrome/dialog-polyfill",
      "neededFor": "Safari < 15.4 support of <dialog>"
    }
  ],
  "visualCheck": {
    "tool": "none" or "chrome-mcp" or "playwright-mcp",
    "browsersTested": [],
    "screenshots": []
  }
}
```

### Step 10. Report back

```
ブラウザ互換性チェックが完了しました：
対象ブラウザマトリクス: Chrome/Edge/Firefox last 2 + Safari 15.4+ + iOS Safari 15.4+
検出: [N] 件 / 自動修正: [M] 件 / 要対応: [K] 件

主な発見:
- backdrop-filter に -webkit- prefix [N] 件追加
- 100vh → 100dvh + -webkit-fill-available フォールバック [N] 件
- :has() 利用箇所 [N] 件 (cosmetic / critical 別に評価済)
- dialog 要素 [N] 件 (polyfill 推奨)
- ES2020+ syntax [N] 箇所 (Browserslist 設定で自動 transpile 可能)

推奨 Browserslist:
last 2 versions, not dead, not op_mini all, iOS >= 15.4, Safari >= 15.4

推奨 Polyfill:
- dialog-polyfill (3KB gz) — Safari < 15.4 対応時のみ

[ブラウザツール（Claude in Chrome / Playwright MCP など）利用時の追加情報]

レポート: lp-workspace/09-qa/browser-compat.json
次のステップ: lp-qa-checker / legal-compliance-checker / accessibility-tester
```

## Output

**Files modified** (auto-fixes only): files under `lp-workspace/04-implementation/{html|nextjs}/` — specifically prefix additions and `vh`/`dvh` fallbacks.

**File written:** `lp-workspace/09-qa/browser-compat.json` — feature matrix, findings with file/line, recommended Browserslist, polyfill list, optional visual-check artifacts.

## Quality checks

Before declaring done:
- [ ] Every CSS file and inline `<style>` block scanned
- [ ] Every JS / JSX / TSX file scanned
- [ ] `backdrop-filter` always has `-webkit-` companion or flagged
- [ ] Every `100vh` on hero-class elements has `100dvh` / `-webkit-fill-available` fallback
- [ ] `:has()`, `<dialog>`, container queries, `svh/dvh`, `aspect-ratio` are each present in the matrix with notes
- [ ] Recommended Browserslist string is valid and matches the target matrix
- [ ] Every finding has a specific `howToFix` instruction
- [ ] Polyfill recommendations include name, size, URL, and rationale
- [ ] If Chrome / Playwright MCP was used, the screenshot artifacts are referenced
- [ ] Report JSON valid; matrix entries reference real caniuse-aligned versions

If any check fails, do NOT report success — fix it or document it as flagged.

## References

- caniuse.com — primary feature-support reference
- MDN Browser Compatibility tables — secondary reference
- Browserslist (https://github.com/browserslist/browserslist) — query-language docs
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md`
- `skills/lp-coder-html/SKILL.md`, `skills/lp-coder-nextjs/SKILL.md` — upstream
- `skills/performance-optimizer/SKILL.md` — sibling; speed concerns
- `skills/lp-qa-checker/SKILL.md` — sibling Tier 9; generic QA
- `skills/accessibility-tester/SKILL.md` — sibling Tier 9; a11y
- `skills/deployment-helper/SKILL.md` — downstream; Browserslist feeds build pipeline
