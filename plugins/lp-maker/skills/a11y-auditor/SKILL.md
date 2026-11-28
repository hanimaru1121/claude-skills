---
name: a11y-auditor
description: >
  This skill should be used when the user wants a quick automated WCAG 2.1 AA accessibility pre-pass over the implementation — checking color contrast, keyboard navigation, focus visibility, heading order, alt text quality (NOT just "image"), ARIA roles, form labels, skip links, language attribute, viewport meta, and semantic landmarks — with fixes applied directly to the code. Triggers include "アクセシビリティチェック", "a11y", "accessibility audit", "WCAG", "コントラストチェック", "alt text 確認", "キーボード操作", "screen reader", "axe-core", or when the orchestrator (`lp-maker`) reaches Tier 4 after `lp-coder-*`. It reads the implementation files in `04-implementation/` and `03-design/design-tokens.json`, edits the implementation to fix issues, and writes `lp-workspace/05-optimization/a11y-report.json`. This is the FAST automated pre-pass — the fuller Tier 9 `accessibility-tester` skill runs deeper assistive-tech QA. Make sure to use this skill IMMEDIATELY after `lp-coder-*` so basic a11y debt doesn't propagate downstream.
---

# a11y-auditor

This skill is the implementation-tier accessibility guardian. It catches the failures that automated tools (axe-core, Lighthouse, WAVE) would flag — the ~30% of WCAG issues that are mechanically detectable — and fixes them in code before the page moves into performance, SEO, or QA tiers. The remaining ~70% of accessibility (screen-reader semantics that "make sense", keyboard flow that "feels right", focus order that matches visual order) requires human or assistive-tech testing, which is the Tier 9 `accessibility-tester` skill's job. This skill is the cheap, fast, high-leverage pre-pass.

Why care: accessibility is a legal requirement in many jurisdictions (Japan: 改正障害者差別解消法 2024年4月施行 mandates 合理的配慮 from private businesses; EU: European Accessibility Act 2025; US: ADA Title III), an SEO signal (Lighthouse a11y score feeds Core Web Vitals reporting), and a conversion lever (~15% of adults have a disability that affects digital usage — that's 15% more potential conversions when the page is accessible). The axe-core ruleset codifies WCAG 2.1 into ~90 automated checks — this skill works through the ones that are deterministic and high-confidence.

## When to use this skill

Run this skill when:
- Implementation exists at `lp-workspace/04-implementation/html/` or `nextjs/`
- The orchestrator reaches Tier 4 after `lp-coder-*`
- The user says "a11yチェック" / "accessibility audit" / "WCAG確認" / "alt text 直して" / "コントラスト見て"
- Before any tier that benefits from clean a11y (SEO, performance)

Do NOT use this skill when:
- Implementation doesn't exist — route to `lp-coder-*`
- The user wants deep assistive-tech testing — that's Tier 9 `accessibility-tester`
- The user wants color palette redesigned — that's `design-system-builder` (contrast issues at design-token level should be fixed upstream, not patched here)

## Inputs

Required:
1. `lp-workspace/04-implementation/html/` OR `nextjs/` — files to audit and edit.
2. `lp-workspace/03-design/design-tokens.json` — to know which design tokens were intended (so fixes pick the right scale stop, not a random new hex).

Optional:
3. `lp-workspace/02-strategy/ia.json` — section IDs to anchor findings.
4. `lp-workspace/00-brief.json` — `project.language` (verifies `<html lang>` correctness).
5. `lp-workspace/03-design/image-spec.json` — descriptive alt text for placeholder images.

If implementation is missing, halt:

```
アクセシビリティ監査には実装ファイルが必要です：
- lp-workspace/04-implementation/html/ or nextjs/ [不足 → lp-coder-html or lp-coder-nextjs]
```

## Process

### Step 1. Detect platform and read inputs

Locate the implementation (HTML or Next.js). Read design tokens, IA (if present), brief (for language).

### Step 2. Run the audit checklist

For each check, scan the implementation, identify failures, fix them inline, and log to the report.

**A. `<html lang>` attribute**
Check: `<html lang="...">` is present and matches `brief.project.language` (e.g. `ja` for Japanese, `en` for English).
WHY: screen readers use lang to pick pronunciation rules; Japanese screen readers (NVDA + Kakasi, VoiceOver Japanese) fall back to Latin pronunciation if lang is missing. Search engines also use lang for language targeting.
Fix: set `lang="ja"` (or matching) on root `<html>`.

**B. `<meta name="viewport">` correct**
Check: `<meta name="viewport" content="width=device-width, initial-scale=1">` present; `user-scalable=no` or `maximum-scale=1` absent.
WHY: disabling user zoom breaks low-vision users who pinch-zoom to read.
Fix: remove `user-scalable=no` and any `maximum-scale` < 5.

**C. Semantic landmarks**
Check: `<header>`, `<nav>`, `<main>`, `<footer>` present. Every `<section>` has either `aria-labelledby` pointing at its heading OR an `aria-label`.
WHY: screen-reader users navigate by landmark shortcut (NVDA `D`, VoiceOver `VO+U`). A page without landmarks is a long unbroken scroll.
Fix: wrap header/main/footer regions in proper elements; add `aria-labelledby="section-id-heading"` to sections.

**D. Heading hierarchy**
Check:
- Exactly one `<h1>` on the page.
- Heading levels never skip downward (h1 → h2 OK; h2 → h4 NOT OK).
- Headings are in DOM order matching visual order.
WHY: screen readers offer a heading-list navigation pane; skips and duplicates make this useless.
Fix: promote/demote heading levels; combine duplicate H1s by demoting all but Hero's.

**E. Alt text quality**
Check: every `<img>` has `alt`; decorative images use `alt=""`; informative images have descriptive alt that is NOT just "image", "photo", "picture", "icon", or the filename.
WHY: alt is the screen-reader user's only access to image content. "image" tells them nothing.
Fix:
- Decorative (background pattern, divider): `alt=""` and `role="presentation"`.
- Informative (hero illustration, product shot, testimonial photo): pull from `image-spec.json` if present, else infer from nearby context. Format: "what the image shows", not "image of...". E.g. "笑顔で会議をするチームメンバー" not "image of team members".
- Functional (icon that IS the button): the alt describes the action, not the icon. E.g. `alt="メニューを開く"` on a hamburger icon.
- CTA images: alt matches button label.

**F. Color contrast (WCAG AA)**
Check at each text-on-background pair found in the implementation:
- Normal body text ≥ 4.5:1
- Large text (≥ 18pt or 14pt bold) ≥ 3:1
- UI components and graphical objects (button borders, icon shapes) ≥ 3:1
WHY: 4.5:1 is calibrated to ~20/40 vision and is the WCAG AA threshold. Failures exclude low-vision users AND trigger Lighthouse warnings that hurt SEO.
Fix: swap the Tailwind utility for a darker/lighter stop from the same scale (e.g. `text-neutral-500` on `bg-white` is borderline; promote to `text-neutral-600` or `text-neutral-700`). NEVER introduce a new hex — fix at the scale level. If multiple sections fail at the same combo, flag upstream to `design-system-builder` for token revision.

**G. Focus visible**
Check: every interactive element has a visible focus indicator when tabbed to. The CSS reset must not include `outline: none` without a replacement.
WHY: keyboard users (and many disability users) need to know where focus is. Removing the focus ring without replacing it is the single most common a11y failure.
Fix: ensure `focus-visible:ring-2 focus-visible:ring-primary-500 focus-visible:ring-offset-2` (or equivalent) on buttons, links, inputs. Use `focus-visible:` not `focus:` so mouse clicks don't show the ring on click but keyboard does.

**H. Keyboard navigation**
Check (by static analysis):
- No `tabindex` > 0 (anti-pattern; disrupts natural tab order).
- Interactive elements (`<button>`, `<a>`, form inputs) are reachable in DOM order matching visual order.
- Custom widgets (mobile menu, FAQ toggles, modals) have correct `role`, `aria-expanded`, `aria-controls`.
- No `<div onClick>` — only `<button>`, `<a>`, or elements with `role="button"` + `tabindex="0"` + keyboard handlers (avoid this; just use `<button>`).
- Modals trap focus and return focus to trigger on close (if present).
Fix: replace `tabindex > 0` with `tabindex="0"`; convert `<div onClick>` to `<button>`; add `aria-expanded` to toggles.

**I. Form labels and errors**
Check: every form input has a `<label for="...">` AND/OR `aria-label`. Error messages link via `aria-describedby`. `aria-invalid` toggles correctly.
WHY: placeholder-as-label fails because placeholders disappear on focus and many screen readers don't announce them.
Fix: add visible `<label>` to any input missing one; verify `aria-describedby` references exist; ensure `aria-invalid` is set.

**J. Skip link**
Check: the first focusable element is a "skip to main content" link visible on focus, jumping to `#main`.
WHY: keyboard users skip past the header on every page load.
Fix: add at the top of `<body>`:
```html
<a href="#main" class="sr-only focus:not-sr-only focus:absolute focus:top-2 focus:left-2 bg-primary-600 text-white px-4 py-2 rounded">メインコンテンツへスキップ</a>
```

**K. Link purpose / button text**
Check: no "Click here", "Read more", "詳細はこちら" without context. Each link/button text should make sense out of context.
WHY: screen readers offer a links-list; "Read more" repeated 10 times tells the user nothing.
Fix: rewrite link text to include context ("Read about our pricing" not "Read more"). Or, if the visual demands the short text, add `aria-label` with the fuller version.

**L. Empty links / buttons**
Check: no `<a>` or `<button>` with empty text content and no `aria-label`.
WHY: icon-only buttons announce as "button" with no name.
Fix: add `aria-label` describing the action.

**M. Decorative SVG**
Check: SVGs that are decorative have `aria-hidden="true"`; SVGs that convey meaning have `<title>` or `aria-label`.
Fix: add the appropriate attribute.

**N. Live regions**
Check: form status messages, dynamic counters, async result areas have `role="status"` or `role="alert"` with appropriate `aria-live` politeness.
Fix: add roles where dynamic content updates without page reload.

**O. Tap target size** (overlap with `responsive-optimizer` — re-verify)
Check: interactive elements ≥ 44×44 CSS pixels at mobile.
Fix: increase padding.

### Step 3. Apply fixes directly to implementation files

For each issue found, edit the file. Examples:

```html
<!-- BEFORE -->
<img src="/images/hero.png">
<!-- AFTER -->
<img src="/images/hero.png" alt="ノートパソコンで作業する女性。明るいオフィスの窓辺で笑顔。" width="800" height="600">
```

```html
<!-- BEFORE -->
<a href="/pricing">詳細はこちら</a>
<!-- AFTER -->
<a href="/pricing">料金プランの詳細を見る</a>
```

```html
<!-- BEFORE -->
<button class="focus:outline-none">送信</button>
<!-- AFTER -->
<button class="focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary-500 focus-visible:ring-offset-2">送信</button>
```

For each fix, log to the report.

### Step 4. Compute contrast ratios programmatically

For each text-on-background pair found, compute the WCAG contrast ratio:
- Convert hex to sRGB linear values.
- Compute relative luminance per WCAG 2.x formula.
- Ratio = (L_brighter + 0.05) / (L_darker + 0.05).
- Compare to threshold (4.5 normal, 3.0 large).
Record exact ratios in the report so the user (and `accessibility-tester` later) has the audit trail.

### Step 5. Write the a11y report

Write `lp-workspace/05-optimization/a11y-report.json`:

```json
{
  "auditedAt": "2026-05-29T..",
  "implementation": "html",
  "standard": "WCAG 2.1 AA",
  "rulesetReference": "axe-core",
  "totalIssues": 18,
  "fixed": 17,
  "flagged": 1,
  "score": {
    "before": 78,
    "after": 96,
    "scale": "Lighthouse-style 0-100"
  },
  "items": [
    {
      "id": "issue-001",
      "rule": "image-alt",
      "wcag": "1.1.1",
      "severity": "serious",
      "sectionId": "hero",
      "element": "<img src='/images/hero.png'>",
      "before": "no alt attribute",
      "after": "alt='ノートパソコンで作業する女性...'",
      "status": "fixed"
    },
    {
      "id": "issue-002",
      "rule": "color-contrast",
      "wcag": "1.4.3",
      "severity": "serious",
      "sectionId": "footer",
      "element": "Footer link",
      "computedRatio": 3.8,
      "requiredRatio": 4.5,
      "before": "text-neutral-400 on bg-neutral-900",
      "after": "text-neutral-300 on bg-neutral-900 (ratio 7.1)",
      "status": "fixed"
    },
    {
      "id": "issue-003",
      "rule": "link-name",
      "wcag": "2.4.4",
      "severity": "serious",
      "sectionId": "pricing",
      "element": "Card CTA link",
      "before": "'詳細はこちら' (ambiguous)",
      "after": "'料金プランの詳細を見る'",
      "status": "fixed"
    },
    {
      "id": "issue-018",
      "rule": "design-token-contrast",
      "wcag": "1.4.3",
      "severity": "serious",
      "issue": "primary-500 (#5b8def) on white = 3.2 ratio; CTA text contrast borderline",
      "status": "flagged",
      "recommendation": "Have design-system-builder revise primary-500 to a darker stop"
    }
  ]
}
```

### Step 6. Report back

```
アクセシビリティ監査が完了しました：
基準: WCAG 2.1 AA (axe-coreルールセット相当)
検出: [N] 件 / 自動修正: [M] 件 / 要設計レビュー: [K] 件
スコア改善: [78] → [96] (Lighthouse a11y換算)

主な修正:
- alt text を [N] 件追加 (説明的な日本語)
- コントラスト [N] 件を上位スケール stop に置換
- "詳細はこちら" → 具体的なリンクテキストに [N] 件書き換え
- focus-visible リングを [N] 件追加
- skip link を配置

修正ファイル: lp-workspace/04-implementation/{html or nextjs}/
レポート: lp-workspace/05-optimization/a11y-report.json

注: これは自動pre-pass。スクリーンリーダー実機テストは Tier 9 accessibility-tester で実施。
次のステップ: performance-optimizer / cross-browser-tester
```

## Output

**Files modified:** `lp-workspace/04-implementation/html/*` or `04-implementation/nextjs/**/*` (direct edits).

**File written:** `lp-workspace/05-optimization/a11y-report.json` — per-issue audit log.

## Quality checks

Before declaring done:
- [ ] `<html lang>` is set and matches the project language
- [ ] `<meta name="viewport">` does not disable user scaling
- [ ] Exactly one `<h1>`; heading hierarchy doesn't skip levels
- [ ] Every `<img>` has `alt` (descriptive or empty for decorative)
- [ ] No `alt="image"` / `alt="photo"` / `alt="icon"` / `alt="<filename>"` literal placeholders
- [ ] Every text-on-background pair scanned passes WCAG AA (≥ 4.5:1 normal text, ≥ 3:1 large)
- [ ] Every interactive element has visible `focus-visible:` styling
- [ ] No `<div onClick>` masquerading as a button
- [ ] No `tabindex` value > 0
- [ ] Every form input has an associated `<label>`
- [ ] Form errors use `aria-describedby` + `role="alert"`
- [ ] Skip-to-main link is the first focusable element on the page
- [ ] No "Click here" / "詳細はこちら" without context (or `aria-label` clarifies)
- [ ] Icon-only buttons have `aria-label`
- [ ] Decorative SVGs have `aria-hidden="true"`; informational SVGs have `<title>` or `aria-label`
- [ ] Report JSON valid; lists every change with WCAG criterion reference
- [ ] Issues that cannot be fixed at the code level (e.g. design-token-level contrast) are flagged for upstream skills

If any check fails, do NOT report success — fix it.

## References

- WCAG 2.1 (https://www.w3.org/TR/WCAG21/) — the standard
- axe-core ruleset (https://github.com/dequelabs/axe-core/tree/develop/doc/rule-descriptions.md) — automated rule reference
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md`
- `skills/lp-coder-html/SKILL.md`, `skills/lp-coder-nextjs/SKILL.md` — upstream
- `skills/design-system-builder/SKILL.md` — upstream; contrast issues bubble up here
- `skills/responsive-optimizer/SKILL.md` — sibling; tap target overlap
- `skills/form-builder/SKILL.md` — sibling; form a11y overlap
- `skills/accessibility-tester/SKILL.md` — downstream Tier 9; full assistive-tech QA
- `skills/legal-compliance-checker/SKILL.md` — downstream Tier 9; 改正障害者差別解消法 compliance trail
