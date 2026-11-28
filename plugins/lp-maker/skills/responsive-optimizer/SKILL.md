---
name: responsive-optimizer
description: >
  This skill should be used when the user wants the implementation audited and fixed across the full breakpoint range — 320 / 375 / 768 / 1024 / 1280 / 1920 — so the LP renders correctly on the smallest legacy phone all the way up to a 1080p+ desktop without horizontal scroll, broken layouts, unreadable type, or untouchable buttons. Triggers include "レスポンシブチェック", "レスポンシブ最適化", "モバイル対応", "ブレークポイント確認", "スマホで崩れてる", "responsive optimization", "fix mobile layout", "check breakpoints", "responsive audit", or when the orchestrator (`lp-maker`) reaches Tier 4 after `lp-coder-html` or `lp-coder-nextjs`. Make sure to use this skill IMMEDIATELY after `lp-coder-*` completes, because production LPs lose conversions catastrophically on the breakpoints the developer wasn't watching.
---

# responsive-optimizer

This skill audits the rendered implementation at six concrete breakpoints — 320 (legacy Android, narrowest in-use viewport), 375 (iPhone SE / Mini, baseline modern mobile), 768 (iPad portrait), 1024 (iPad landscape / small laptop), 1280 (standard laptop), and 1920 (1080p desktop) — and fixes every responsive failure it finds. The implementation skills (`lp-coder-html`, `lp-coder-nextjs`) ship mobile-first code, but no static generator can prove responsive correctness; the only way to know is to render at each breakpoint and look. Common failure modes — horizontal scroll caused by a single overflowing element, tap targets under 44px that fingers miss, font-size below 14px on mobile, three-column grids that compress text into vertical streaks, tables with no overflow strategy, images without `srcset` shipping desktop-sized PNGs to phones — are silent in code review but catastrophic for conversion. The job here is mechanical: visit every breakpoint, find the failures, edit the files, prove the failures are gone.

## When to use this skill

Run this skill when:
- `lp-workspace/04-implementation/html/index.html` OR `lp-workspace/04-implementation/nextjs/app/page.tsx` exists
- The orchestrator reaches Tier 4 after `lp-coder-*` completes
- The user says "レスポンシブチェック" / "スマホで崩れてないか見て" / "responsive audit" / "fix mobile"
- A new section was added and the layout might have regressed

Do NOT use this skill when:
- Implementation files don't exist — halt and route to `lp-coder-html` or `lp-coder-nextjs`
- The user wants a single-breakpoint fix (just edit the file directly)
- The user wants a11y, performance, or animation fixes (route to the specific skills)

## Inputs

Required:
1. `lp-workspace/04-implementation/html/` OR `lp-workspace/04-implementation/nextjs/` — the actual implementation files. WHY: this skill edits real code, not specs.
2. `lp-workspace/03-design/design-tokens.json` — to confirm breakpoint values match what's in the implementation. WHY: if the design tokens say `lg: 1024px` but the implementation uses `lg: 992px`, fixes will land at the wrong threshold.

Optional:
3. `lp-workspace/02-strategy/ia.json` — section IDs to anchor findings to.
4. `lp-workspace/00-brief.json` — language (impacts text-wrapping issues; Japanese has different break behavior than English).

If no implementation exists, halt:

```
レスポンシブ最適化には実装ファイルが必要です：
- lp-workspace/04-implementation/html/ or nextjs/ [不足 → lp-coder-html or lp-coder-nextjs]
```

## Process

### Step 1. Detect which implementation exists

Check for `04-implementation/html/index.html` first (more common), then `04-implementation/nextjs/app/page.tsx`. Pick the existing one. If both exist, prefer whichever was modified most recently (or ask the user).

### Step 2. Establish the audit breakpoint matrix

Audit at: **320, 375, 768, 1024, 1280, 1920**. WHY each:
- **320** — Samsung Galaxy Fold (closed), older Android, smallest in-use viewport. If this breaks, the bottom 5–10% of mobile users see a broken page.
- **375** — iPhone SE / Mini / 13 Mini. The baseline modern mobile. The majority of mobile failures show up here first.
- **768** — iPad portrait. Often where a "phones get one column, tablets get two columns" decision lands wrong.
- **1024** — iPad landscape / small laptops / older Chromebooks. Header navigation transition point.
- **1280** — Standard laptop / common desktop. The "designer's monitor" — usually fine.
- **1920** — 1080p+ desktop. Where centered `max-w-7xl` containers stop scaling and large empty side gutters appear. Usually fine but check.

### Step 3. Run the audit checks at each breakpoint

For each breakpoint, check:

**A. Horizontal scroll (the #1 failure mode)**
Symptom: `document.documentElement.scrollWidth > document.documentElement.clientWidth`.
Common causes:
- A single image/video without `max-width: 100%`.
- A fixed-width element (`w-[1200px]`) at a breakpoint smaller than 1200px.
- An emoji/icon row with no wrap.
- A `<pre>` or code block without `overflow-x: auto`.
- A long unbreakable URL or word (especially in Japanese with no spaces) needing `overflow-wrap: anywhere` or `word-break: break-word`.
Fix: locate the offending element via DevTools-style inspection, add `max-w-full`, `overflow-x-auto`, `min-w-0`, or break the bad word.

**B. Tap target size (mobile only — 320, 375)**
Spec: every interactive element (`<button>`, `<a>` that acts as a button, form input, FAQ toggle) must be ≥ 44×44 CSS pixels. WHY: 44px is the iOS Human Interface Guidelines minimum and the Material Design 48dp guideline; smaller than this and finger taps miss.
Find: scan rendered buttons/links for any with computed `height < 44px` or `width < 44px`.
Fix: add `min-h-[44px] min-w-[44px]`, increase `py-*`, or wrap text in extra padding.

**C. Font size legibility (mobile only)**
Spec: body text ≥ 16px on mobile (14px is the absolute floor); headings scale appropriately.
WHY 16px: iOS Safari auto-zooms forms with font-size < 16px to prevent illegibility — this triggers a layout shift on focus. Body text under 14px is below the WCAG AA recommendation for legibility.
Fix: ensure `text-base` or larger on body; raise floor where Tailwind class drift produced `text-xs` on body text.

**D. Layout breakage**
Symptoms:
- A three-column grid that should collapse to one on mobile is still showing three (or two) and crushing content.
- Section padding so large the content gets pushed off-screen.
- A sticky header that grows so tall on mobile it eats 40% of the viewport.
- Side-by-side two-column hero with the image stacking after the text but causing the H1 to wrap badly.
- Overlapping text/image on mid-breakpoints (768) where mobile and desktop CSS conflict.
Fix: adjust Tailwind responsive prefixes (`grid-cols-1 md:grid-cols-3`), reduce padding (`py-12 md:py-24`), constrain sticky header height (`h-14 md:h-20`).

**E. Tables not scrollable**
Symptom: a `<table>` (comparison, pricing comparison) overflows viewport horizontally with no scroll affordance.
Fix: wrap in `<div class="overflow-x-auto">`; add a visual scroll hint (gradient overlay or instruction text on mobile).

**F. Images not responsive**
Symptom: `<img>` ships a desktop-sized source to a phone (wastes bandwidth, slows LCP).
Fix:
- For static HTML: add `srcset` + `sizes` attributes (or recommend `image-asset-generator` regenerate multiple sizes).
- For Next.js: confirm `<Image sizes="...">` is present and accurate; the `sizes` prop tells Next.js's image optimizer which source to serve.
- Add `loading="lazy"` for below-the-fold; `loading="eager" fetchpriority="high"` for hero.

**G. Form fields zooming on iOS Safari**
Symptom: tapping an input causes a 1.5x zoom because input `font-size < 16px`.
Fix: set form input `font-size: 16px` (`text-base` in Tailwind).

**H. Focus rings clipped or hidden**
Symptom: `overflow: hidden` on a container clips the focus ring of a child button.
Fix: replace with `overflow: clip` (modern) or add `outline-offset` / move overflow to a different element.

**I. CTA below the fold on mobile**
Symptom: at 375x667 viewport (iPhone SE), the primary CTA is below the fold, requiring scroll.
Fix: tighten hero padding on mobile, shorten hero copy, or accept (some designs deliberately push CTA below the fold to force engagement — flag for review).

### Step 4. Apply fixes directly to the implementation files

Edit the actual files. Examples:

In `04-implementation/html/index.html`:

```html
<!-- BEFORE -->
<button class="px-2 py-1 bg-primary-600 text-white text-xs">送信</button>
<!-- AFTER -->
<button class="px-6 py-3 min-h-[44px] bg-primary-600 text-white text-base">送信</button>
```

```html
<!-- BEFORE -->
<div class="grid grid-cols-3 gap-8">
<!-- AFTER -->
<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
```

In Next.js component files: identical edits to JSX class names. Always preserve other classes — only modify the responsive scaffolding.

For each fix, record:
- Section ID (from `ia.json` if possible)
- Element selector / brief description
- Issue type (one of the categories above)
- Breakpoint(s) where it failed
- Before / after class strings
- Rationale (one sentence)

WHY record before/after: the report is the audit trail; it lets users (and downstream skills like `performance-optimizer`) understand what changed and why.

### Step 5. Re-verify after fixes

For each fix, re-check the breakpoint where the failure was observed. If a fix introduced a new failure at a different breakpoint (e.g. desktop now has too much padding), iterate. Cap at 3 iteration rounds — if still failing, flag in the report.

### Step 6. Write the responsive report

Write `lp-workspace/05-optimization/responsive-report.json`:

```json
{
  "auditedAt": "2026-05-29T..",
  "implementation": "html",
  "breakpoints": [320, 375, 768, 1024, 1280, 1920],
  "issuesFound": 14,
  "issuesFixed": 13,
  "issuesFlagged": 1,
  "items": [
    {
      "id": "issue-001",
      "sectionId": "hero",
      "issue": "tap-target-too-small",
      "breakpoint": 375,
      "element": "Primary CTA button",
      "before": "px-2 py-1 text-xs",
      "after": "px-6 py-3 min-h-[44px] text-base",
      "status": "fixed",
      "rationale": "44px iOS HIG minimum touch target"
    },
    {
      "id": "issue-002",
      "sectionId": "pricing",
      "issue": "horizontal-scroll",
      "breakpoint": 320,
      "element": "Comparison table",
      "before": "<table class='w-full'>",
      "after": "<div class='overflow-x-auto'><table class='w-full min-w-[600px]'>",
      "status": "fixed",
      "rationale": "Long table cannot compress; horizontal scroll within container is the standard pattern"
    },
    {
      "id": "issue-014",
      "sectionId": "hero",
      "issue": "cta-below-fold",
      "breakpoint": 375,
      "element": "Primary CTA",
      "status": "flagged",
      "rationale": "Hero copy length forces CTA below fold at 375x667; product team to decide whether to shorten copy"
    }
  ],
  "summary": {
    "320": { "issues": 4, "fixed": 4 },
    "375": { "issues": 5, "fixed": 4, "flagged": 1 },
    "768": { "issues": 3, "fixed": 3 },
    "1024": { "issues": 1, "fixed": 1 },
    "1280": { "issues": 1, "fixed": 1 },
    "1920": { "issues": 0, "fixed": 0 }
  }
}
```

Ensure `lp-workspace/05-optimization/` exists; create if not. Back up any prior report to `.backup`.

### Step 7. Report back

```
レスポンシブ最適化が完了しました：
監査ブレークポイント: 320 / 375 / 768 / 1024 / 1280 / 1920
検出された問題: [N] 件
自動修正: [M] 件
要レビュー: [K] 件 (CTAがファーストビュー外など、判断が必要なもの)

修正ファイル: lp-workspace/04-implementation/{html or nextjs}/
レポート: lp-workspace/05-optimization/responsive-report.json

次のステップ: a11y-auditor / animation-implementer / performance-optimizer
```

## Output

**Files modified:** `lp-workspace/04-implementation/html/*` or `lp-workspace/04-implementation/nextjs/**/*` (direct edits to fix responsive issues).

**File written:** `lp-workspace/05-optimization/responsive-report.json` — before/after audit trail.

## Quality checks

Before declaring done:
- [ ] Every breakpoint in {320, 375, 768, 1024, 1280, 1920} was checked
- [ ] No horizontal scroll at any breakpoint (`scrollWidth ≤ clientWidth`)
- [ ] Every interactive element ≥ 44×44 CSS pixels at mobile breakpoints
- [ ] Body text ≥ 14px (preferably ≥ 16px) at all breakpoints
- [ ] Form inputs use `font-size ≥ 16px` to prevent iOS auto-zoom
- [ ] No content clipped, no obvious layout breakage at any breakpoint
- [ ] Tables that exceed viewport are wrapped in `overflow-x-auto`
- [ ] Images have `srcset`/`sizes` (HTML) or correct `sizes` prop (Next.js)
- [ ] Below-the-fold images have `loading="lazy"`; hero image has `loading="eager" fetchpriority="high"` or Next.js `priority`
- [ ] Focus rings remain visible (not clipped by `overflow: hidden`)
- [ ] Sticky headers do not exceed ~15% viewport height at any breakpoint
- [ ] Report JSON is valid and lists every change with before/after
- [ ] Flagged (unresolved) items have a clear rationale for human review

If any check fails, do NOT report success — iterate or flag.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md`
- `skills/lp-coder-html/SKILL.md` — upstream; mobile-first baseline
- `skills/lp-coder-nextjs/SKILL.md` — upstream; mobile-first baseline (React)
- `skills/a11y-auditor/SKILL.md` — sibling; verifies tap targets from accessibility angle
- `skills/performance-optimizer/SKILL.md` — downstream; image sizing impacts LCP
- `skills/cross-browser-tester/SKILL.md` — downstream (Tier 9); verifies in real browsers
