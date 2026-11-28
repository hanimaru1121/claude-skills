---
name: accessibility-tester
description: >
  This skill should be used when the user wants a comprehensive WCAG 2.2 AA accessibility audit — going beyond Tier 4's `a11y-auditor` pre-pass to cover ALL WCAG 2.2 AA success criteria plus selected AAA, including hover/disabled/focus contrasts, tab order, focus traps, screen-reader landmarks, live regions, form error identification, motion sensitivity, media captions, WCAG 2.2-new criteria (2.4.11, 2.5.7, 3.3.8/9), and JAWS/NVDA/VoiceOver navigation. Triggers include "WCAG 2.2", "アクセシビリティ詳細", "a11y full audit", "accessibility test", "スクリーンリーダーチェック", "VoiceOver", "NVDA", "JAWS", "障害者差別解消法", "European Accessibility Act", "EAA", "Section 508", or when the orchestrator (`lp-maker`) reaches Tier 9. Make sure to use this skill before final delivery whenever the LP must meet accessibility standards (Japan 改正障害者差別解消法 2024.4; EU EAA 2025; US ADA Title III), since the Tier 4 `a11y-auditor` was only the fast pre-pass and this is the comprehensive check.
---

# accessibility-tester

This skill is the comprehensive WCAG 2.2 AA accessibility audit before delivery. The Tier 4 `a11y-auditor` was a fast deterministic pre-pass — the ~30% of WCAG that automated tools can mechanically detect (axe-core ruleset). This Tier 9 skill is the full audit: every WCAG 2.2 AA success criterion is evaluated, the ~70% of criteria that require structural and semantic reasoning are covered, and the audit produces a per-criterion pass/fail with evidence and a prioritized remediation plan.

Why this matters: accessibility is no longer a "nice to have". In Japan, the 改正障害者差別解消法 effective 2024年4月 mandates 合理的配慮 (reasonable accommodation) from all private businesses, including digital products — failing to provide it is a legal obligation breach. In the EU, the European Accessibility Act (EAA) becomes enforceable in mid-2025, requiring WCAG 2.1 AA conformance for B2C digital services. In the US, ADA Title III litigation against inaccessible websites has averaged ~2,000 federal lawsuits per year since 2018. WCAG 2.2 was published by W3C in October 2023 with 9 new success criteria specifically targeting cognitive and motor disabilities — and adoption is increasingly the de-facto standard in 2025–2026 government and enterprise procurement (Japan JIS X 8341-3:2016 → 2025 alignment with WCAG 2.2 is underway). On the upside, ~15% of adults have a disability affecting digital use; accessible LPs convert ~15% more visitors.

This skill is the most thorough QA pass in the entire pipeline. It will take time and find issues. That's the point.

## When to use this skill

Run this skill when:
- Implementation exists at `lp-workspace/04-implementation/html/` or `nextjs/`
- The orchestrator reaches Tier 9 and the LP must meet accessibility standards (almost always)
- `a11y-auditor` (Tier 4) has already run, BUT now a comprehensive audit is needed
- The user says "WCAG 2.2 監査" / "アクセシビリティ詳細" / "a11y full" / "障害者差別解消法対応" / "EAA / 508 compliance"
- Before delivery to enterprise / government clients
- The product is in a regulated domain (finance, healthcare, education, public services)

Do NOT use this skill when:
- The implementation doesn't exist — route to `lp-coder-*`
- The user wants only the fast mechanical pre-pass — that's already done by `a11y-auditor`
- The user wants color-token-level fixes — route to `design-system-builder` upstream
- The user wants a screen-reader live-test by an actual user — recommend hiring assistive-tech testers (this skill provides actionable static + structural analysis but does not replace user testing)

## Inputs

Required:
1. `lp-workspace/04-implementation/html/` OR `nextjs/` — files to audit.

Optional:
2. `lp-workspace/05-optimization/a11y-report.json` — if `a11y-auditor` ran (Tier 4); this skill builds on top of it.
3. `lp-workspace/00-brief.json` — `project.language` (verifies lang correctness), `project.targetMarkets` (determines which legal regimes apply: 障害者差別解消法 / EAA / ADA / Section 508).
4. `lp-workspace/03-design/design-tokens.json` — to flag design-token-level contrast issues for upstream fix.
5. `lp-workspace/02-strategy/ia.json` — section IDs for findings anchoring.
6. `lp-workspace/03-design/interactions.json` — to verify motion behavior matches prefers-reduced-motion.

If implementation is missing, halt:

```
WCAG 2.2 AA 監査には実装ファイルが必要です：
- lp-workspace/04-implementation/html/ または nextjs/ [不足 → lp-coder-html / lp-coder-nextjs]
```

## Process

### Step 1. Load and identify scope

Read the implementation. Note: pages to audit (usually one for an LP), components, interactive states present. If `a11y-auditor` already ran, read its report to avoid double-counting and to ensure the issues marked "fixed" there are still fixed (regression check).

### Step 2. Run WCAG 2.2 AA criteria checks

WCAG 2.2 has 87 success criteria (50 A, 20 AA, 9 AAA, plus 8 new criteria in 2.2 distributed across levels). This skill checks every Level A and Level AA criterion plus selected high-leverage AAA. Below are the criteria with the specific checks for each:

**Principle 1: Perceivable**

- **1.1.1 Non-text Content (A)** — every `<img>`, `<svg>`, `<canvas>`, `<input type="image">`, audio/video icon has appropriate text alternative. Covered by `a11y-auditor` mechanically; re-verify here that alts are SEMANTICALLY meaningful (not just present).
- **1.2.1 Audio-only / Video-only (A)** — if pre-recorded audio/video used, transcript / equivalent provided.
- **1.2.2 Captions (Prerecorded) (A)** — videos have captions track (`<track kind="captions">`).
- **1.2.3 Audio Description or Media Alternative (A)** — for prerecorded video with meaningful visual info, audio description or text alternative provided.
- **1.2.4 Captions (Live) (AA)** — N/A typically for LPs (live media rare).
- **1.2.5 Audio Description (Prerecorded) (AA)** — for prerecorded video, audio description provided.
- **1.3.1 Info and Relationships (A)** — structure conveyed via semantic markup (headings, lists, tables with `<th>`, `<fieldset>`/`<legend>` for radio groups). Check the implementation against `ia.json` section structure.
- **1.3.2 Meaningful Sequence (A)** — DOM order matches visual reading order. (CSS reordering via `flex order` or `grid-row-start` can desync — check.)
- **1.3.3 Sensory Characteristics (A)** — instructions don't rely solely on shape/color/position ("Click the red button on the right" — bad).
- **1.3.4 Orientation (AA)** — content not locked to portrait or landscape only (check CSS for orientation media queries that hide content).
- **1.3.5 Identify Input Purpose (AA)** — form inputs collecting common personal data have `autocomplete` attribute (`email`, `tel`, `name`, `street-address`, etc.).
- **1.4.1 Use of Color (A)** — color is not the sole means of conveying info. Error states use color AND icon/text. Required field markers use color AND text/asterisk.
- **1.4.2 Audio Control (A)** — auto-playing audio > 3sec has pause/stop mechanism.
- **1.4.3 Contrast (Minimum) (AA)** — text ≥ 4.5:1, large text ≥ 3:1. Critically, this skill checks contrasts in ALL states: default, hover, focus, active, disabled, visited (links). Disabled-state contrast is the most-missed check.
- **1.4.4 Resize Text (AA)** — text can resize to 200% without loss of content/function. Check no fixed `font-size` in px on critical text; relative units (`rem`, `em`, `%`) preferred.
- **1.4.5 Images of Text (AA)** — text not embedded in images unless decorative/logo.
- **1.4.10 Reflow (AA)** — content reflows at 320 CSS px width without horizontal scrolling (except for parts requiring 2D layout like tables, maps).
- **1.4.11 Non-text Contrast (AA)** — UI components and graphical objects against adjacent colors ≥ 3:1. This includes button borders, form input borders, focus indicators, icon shapes.
- **1.4.12 Text Spacing (AA)** — when user overrides text spacing (line-height 1.5x, paragraph spacing 2x, letter spacing 0.12x, word spacing 0.16x), no loss of content/function. Check no fixed `height` on text containers that would clip.
- **1.4.13 Content on Hover or Focus (AA)** — tooltips and popovers triggered by hover/focus are dismissible (Esc key), hoverable (cursor can move to the tooltip), and persistent (don't auto-close).

**Principle 2: Operable**

- **2.1.1 Keyboard (A)** — all functionality available via keyboard. Most-missed: custom dropdowns, sliders, swipeable carousels.
- **2.1.2 No Keyboard Trap (A)** — keyboard focus is never trapped (except modals, where it should trap AND release on close).
- **2.1.4 Character Key Shortcuts (A)** — single-character shortcuts can be turned off or remapped (rare on LPs).
- **2.2.1 Timing Adjustable (A)** — time limits can be turned off, adjusted, or extended.
- **2.2.2 Pause, Stop, Hide (A)** — moving / blinking / scrolling content lasting > 5 sec can be paused. Carousels MUST have a pause button. Auto-advancing testimonial sliders are a chronic failure.
- **2.3.1 Three Flashes or Below (A)** — content does not flash > 3 times/sec (epileptic-seizure prevention).
- **2.4.1 Bypass Blocks (A)** — skip link to main content (or properly used landmarks).
- **2.4.2 Page Titled (A)** — `<title>` present and descriptive.
- **2.4.3 Focus Order (A)** — focus order matches meaningful sequence. Check tab order through the page reflects visual order.
- **2.4.4 Link Purpose (In Context) (A)** — link text or programmatically-determinable context makes purpose clear. (Tier 4 already swept "click here"; re-verify.)
- **2.4.5 Multiple Ways (AA)** — multiple ways to find a page (nav, search, sitemap). On a single-page LP, this is typically satisfied by sectional nav.
- **2.4.6 Headings and Labels (AA)** — headings and labels are descriptive (not just "Section 1"). Cross-check `copy.json`.
- **2.4.7 Focus Visible (AA)** — keyboard focus indicator is always visible. Reiterate from Tier 4 with broader check including custom widgets.
- **2.4.11 Focus Not Obscured (Minimum) (AA, WCAG 2.2 NEW)** — when an element receives keyboard focus, it is not entirely hidden by author-created content (sticky headers/footers are the chief offenders). Check sticky elements' z-index and the `scroll-margin` on focusable elements.
- **2.5.1 Pointer Gestures (A)** — multipoint or path-based gestures (pinch, swipe) have a single-pointer alternative.
- **2.5.2 Pointer Cancellation (A)** — single-pointer actions are completed on up-event, can be aborted by moving off before release.
- **2.5.3 Label in Name (A)** — visible label text appears in the accessible name (don't use `aria-label="Submit form"` when the visible text says "送信" — the accessible name should match or start with the visible text).
- **2.5.4 Motion Actuation (A)** — features actuated by device motion (shake) have UI alternative.
- **2.5.7 Dragging Movements (AA, WCAG 2.2 NEW)** — any drag-based operation has a single-pointer click/tap alternative. Sliders, kanban-style reorder, drag-to-upload all need an alternative.
- **2.5.8 Target Size (Minimum) (AA, WCAG 2.2 NEW)** — pointer targets are at least 24×24 CSS pixels (with exceptions for inline links in text). Tier 4 checked the older 44×44 best-practice; 2.2 introduces this stricter floor that even small targets must meet.

**Principle 3: Understandable**

- **3.1.1 Language of Page (A)** — `<html lang>` set.
- **3.1.2 Language of Parts (AA)** — passages in another language marked with `lang` (e.g. English quote inside Japanese page: `<span lang="en">...</span>`).
- **3.2.1 On Focus (A)** — focusing an element does not initiate a change of context (no auto-submit on focus).
- **3.2.2 On Input (A)** — changing a setting does not change context unless the user is warned.
- **3.2.3 Consistent Navigation (AA)** — repeated nav appears in same relative order. (Single-page LPs trivially satisfy.)
- **3.2.4 Consistent Identification (AA)** — components with same function have consistent labels.
- **3.2.6 Consistent Help (A, WCAG 2.2 NEW)** — help mechanisms (chat, contact, FAQ link) appear in a consistent location.
- **3.3.1 Error Identification (A)** — input errors are identified in text (not just color).
- **3.3.2 Labels or Instructions (A)** — every input has a label or instructions. (Tier 4 covered the mechanical check; here verify labels are CLEAR.)
- **3.3.3 Error Suggestion (AA)** — when an input error is detected and a correction is known, the correction is suggested (e.g. "Did you mean .com?").
- **3.3.4 Error Prevention (Legal, Financial, Data) (AA)** — for submissions causing legal/financial commitments, the user can review, confirm, and correct before final commit. (Relevant if LP form does a purchase / contract.)
- **3.3.7 Redundant Entry (A, WCAG 2.2 NEW)** — data previously entered is auto-populated or selectable on re-entry within the same process (don't ask for address twice).
- **3.3.8 Accessible Authentication (Minimum) (AA, WCAG 2.2 NEW)** — cognitive function tests (memorizing passwords, transcribing CAPTCHAs) cannot be the only auth method UNLESS an alternative is provided OR the test has a mechanism to assist (password manager support, copy-paste allowed). Crucially: CAPTCHAs blocking password managers fail this criterion. Most LPs without login skip this, but lead-capture forms with CAPTCHA might trigger.
- **3.3.9 Accessible Authentication (Enhanced) (AAA, WCAG 2.2 NEW)** — even stricter; flag as INFO only.

**Principle 4: Robust**

- **4.1.1 Parsing (deprecated in 2.2 but still useful)** — HTML well-formed.
- **4.1.2 Name, Role, Value (A)** — every UI component has a programmatically determinable name, role, and current value. Critical for custom widgets (tabs, accordions, comboboxes — must follow ARIA Authoring Practices Guide patterns).
- **4.1.3 Status Messages (AA)** — status messages (success, error, loading) are announced via `role="status"`, `role="alert"`, or `aria-live` without receiving focus.

### Step 3. Deeper-than-Tier-4 checks

Beyond the criteria above, do these structural checks:

**A. Keyboard navigation walk-through**
Simulate a tab-by-tab traversal:
- Skip link is first focusable element.
- Tab order matches visual order section by section.
- Every interactive element (links, buttons, form inputs, custom widgets) is reachable.
- Focus indicator is visible at every stop.
- Modal/dialog opens with focus moved into it and traps focus inside until close, then returns focus to opener.
- Custom widgets follow keyboard expectations (accordions: Enter/Space toggle; tabs: arrow keys move between, Home/End jump to first/last; combobox: arrow keys move through options, Esc closes).

**B. Screen-reader semantics walk-through**
Mentally walk through what a screen reader (NVDA / VoiceOver / JAWS) announces:
- Landmark navigation lists header/nav/main/footer.
- Heading navigation lists every H1/H2/H3 in DOM order.
- The form fields each announce their label, type, required/invalid state, error message.
- Decorative images announce nothing (alt="" and aria-hidden as appropriate).
- Icon buttons announce their function (aria-label).
- Hidden content (visually hidden but in DOM) is announced if intentional or hidden if decorative.
- Live regions (`role="status"`, `role="alert"`, `aria-live`) announce dynamic updates appropriately.
- Carousels announce position ("Slide 2 of 5").

**C. Contrast at ALL states**
For every interactive element, compute contrast for:
- Default state
- Hover state
- Focus state (focus ring AND text color in focus)
- Active/pressed state
- Disabled state (commonly fails — disabled text often does NOT meet 4.5:1 on disabled background)
- Visited state (for links)
- Error state (form input border + error text)

Disabled-state contrast: WCAG technically exempts inactive UI components, but if a "disabled" CTA can be clicked under any condition (e.g. enabled after form fill), users must perceive its label. Flag as WARNING.

**D. Motion / prefers-reduced-motion**
- All CSS transitions/animations with duration > 0 must be reduced or removed under `@media (prefers-reduced-motion: reduce)`.
- All JS-driven animations (smooth scroll, IntersectionObserver-revealed elements) must check `window.matchMedia('(prefers-reduced-motion: reduce)').matches` and branch.
- Parallax effects, full-page reveal animations are particular triggers — verify they are explicitly opted-out under reduce-motion.

**E. Form deep-dive**
- Every input: label association via `for`/`id` OR `aria-labelledby`. Placeholder is NEVER the only label.
- Required indication is visual AND programmatic (`required` attribute or `aria-required="true"`).
- Error identification: when validation fails, the error is shown adjacent, linked via `aria-describedby`, and the input gets `aria-invalid="true"`. The error appears in text, not just red border.
- Error suggestion (3.3.3): when a fix is knowable ("did you mean .com?"), suggest it.
- Focus is moved to the first error or summary on submit failure.
- Success state is announced via `role="status"` or `role="alert"`.

**F. Dynamic content / live regions**
- Toast notifications use `role="status"` (polite) or `role="alert"` (assertive).
- Loading spinners have `aria-live` and update state when done.
- Async-loaded sections that appear post-page-load are announced.
- Carousels announce slide change via live region.

**G. Media**
- Videos have `<track kind="captions">` linking to a `.vtt`.
- Audio content has a linked text transcript.
- Auto-playing video must be muted AND have pause control.
- Decorative video has `aria-hidden="true"`.

**H. Cognitive accessibility (WCAG 2.2 emphasis)**
- Help mechanisms (chat, contact link) are in consistent location across the page sections (3.2.6).
- Multi-step forms preserve previously-entered data (3.3.7).
- Auth flows don't require memorization-only methods (3.3.8).
- Plain language used where possible (no unnecessary jargon).
- Clear focus indicator (2.4.11 sticky overlap avoided).

### Step 4. Build the remediation priority list

Classify each finding:
- **Critical** — Level A failure on a critical path (form, primary CTA, navigation). Blocks the user from completing the conversion. Examples: form input without label; primary CTA not keyboard reachable; modal traps focus and won't release; auto-playing audio with no pause.
- **Major** — Level AA failure, or Level A failure on non-critical content. Examples: contrast 3.8:1 on body text; missing focus indicator on secondary nav; carousel without pause button; tab order skips a section.
- **Minor** — Level AAA or best-practice. Examples: link text could be more descriptive; auto-suggestion for known typos not implemented.

Critical must be fixed before launch. Major should be fixed before launch and absolutely before any compliance/audit attestation. Minor is a continuous-improvement queue.

### Step 5. Write the a11y report

Write `lp-workspace/09-qa/a11y-report.json`:

```json
{
  "auditedAt": "ISO-8601",
  "implementation": "html",
  "standard": "WCAG 2.2 AA (with selected AAA)",
  "tier": "comprehensive (Tier 9)",
  "previousAuditReference": "lp-workspace/05-optimization/a11y-report.json",
  "scopeNotes": "Static + structural analysis only. Live screen-reader and human-disability user testing not performed and is recommended in addition.",
  "summary": {
    "criteriaEvaluated": 50,
    "passed": 41,
    "failed": 8,
    "notApplicable": 1,
    "byPriority": {
      "critical": 2,
      "major": 5,
      "minor": 1
    }
  },
  "criteria": [
    {
      "id": "1.1.1",
      "name": "Non-text Content",
      "level": "A",
      "status": "passed",
      "evidence": "All 14 <img> elements have descriptive alt; 3 decorative SVGs have aria-hidden='true'."
    },
    {
      "id": "1.4.3",
      "name": "Contrast (Minimum)",
      "level": "AA",
      "status": "failed",
      "priority": "major",
      "failures": [
        {
          "file": "styles/main.css",
          "line": 187,
          "issue": "Footer link `text-neutral-400` on `bg-neutral-900` = 3.8:1 (needs ≥4.5:1)",
          "fix": "Promote to text-neutral-300 (7.1:1) or text-neutral-200 (9.5:1)."
        },
        {
          "file": "styles/main.css",
          "line": 234,
          "issue": "Primary button disabled state (bg-primary-300 text-white) = 2.1:1",
          "fix": "Darken disabled bg to primary-500 or change text to neutral-900 for sufficient contrast."
        }
      ]
    },
    {
      "id": "2.4.11",
      "name": "Focus Not Obscured (Minimum)",
      "level": "AA",
      "version": "WCAG 2.2 new",
      "status": "failed",
      "priority": "critical",
      "failures": [
        {
          "file": "index.html",
          "line": 23,
          "issue": "Sticky header (height 80px) obscures focused element when tabbing into sections below.",
          "fix": "Add `scroll-margin-top: 96px;` to focusable elements globally OR adjust scroll behavior."
        }
      ]
    },
    {
      "id": "2.5.7",
      "name": "Dragging Movements",
      "level": "AA",
      "version": "WCAG 2.2 new",
      "status": "passed",
      "evidence": "No drag interactions present."
    },
    {
      "id": "2.5.8",
      "name": "Target Size (Minimum)",
      "level": "AA",
      "version": "WCAG 2.2 new",
      "status": "failed",
      "priority": "major",
      "failures": [
        {
          "file": "index.html",
          "line": 412,
          "issue": "Social media icons in footer are 20×20 px (below 24×24 minimum).",
          "fix": "Increase tap target to 24×24 minimum, ideally 44×44 for mobile usability."
        }
      ]
    },
    {
      "id": "3.3.3",
      "name": "Error Suggestion",
      "level": "AA",
      "status": "failed",
      "priority": "major",
      "failures": [
        {
          "file": "scripts/main.js",
          "line": 87,
          "issue": "Email input validation shows 'invalid email' but does not suggest correction for common typos (e.g. yaho.co.jp → yahoo.co.jp).",
          "fix": "Add typo-suggestion logic for the top ~10 common email domain typos."
        }
      ]
    },
    {
      "id": "3.3.8",
      "name": "Accessible Authentication (Minimum)",
      "level": "AA",
      "version": "WCAG 2.2 new",
      "status": "passed",
      "evidence": "No authentication flow; lead-capture form does not include CAPTCHA blocking paste."
    }
  ],
  "screenReaderRecommendations": {
    "manualTestingNeeded": [
      "Walk through the page with VoiceOver (Cmd+F5) on Safari macOS: verify landmark navigation, heading list, form announcements.",
      "Walk through the page with VoiceOver on iOS Safari: verify rotor navigation by headings, by landmarks, by links.",
      "Walk through the page with NVDA on Firefox Windows: verify form errors are announced via aria-describedby + role='alert'.",
      "Walk through the page with JAWS on Chrome Windows for enterprise compliance verification."
    ],
    "specificScenariosToTest": [
      "Submit form with one field invalid — does the screen reader announce the error inline and move focus to the field?",
      "Open mobile menu via keyboard — does the screen reader announce the menu is now open and focus moves into it?",
      "Activate FAQ item — does the screen reader announce the expanded state?"
    ]
  },
  "remediationPriority": [
    {
      "priority": 1,
      "category": "critical",
      "title": "Sticky header obscures focused elements (2.4.11)",
      "estimatedFix": "5 min (add `scroll-margin-top: 96px` to focusable elements)"
    },
    {
      "priority": 2,
      "category": "critical",
      "title": "[any other critical found]",
      "estimatedFix": "..."
    },
    {
      "priority": 3,
      "category": "major",
      "title": "Footer link + disabled button contrast (1.4.3)",
      "estimatedFix": "10 min (promote scale stops)"
    }
  ],
  "legalRegimeContext": {
    "japan": "改正障害者差別解消法 (2024年4月施行) — 合理的配慮義務化。WCAG 2.2 AA 適合は推奨ベースラインで、JIS X 8341-3:2016 への適合が公的調達基準。",
    "eu": "European Accessibility Act (EAA) — 2025年6月以降のB2C デジタルサービスは WCAG 2.1 AA 適合義務(2.2 AA も加速)",
    "us": "ADA Title III — Web accessibility lawsuits 2,000+/year; DOJ March 2024 final rule sets WCAG 2.1 AA for state/local government; private sector standard is rapidly aligning."
  }
}
```

### Step 6. Report back

```
WCAG 2.2 AA 包括監査が完了しました：
基準: WCAG 2.2 AA + 選択 AAA
評価項目: [N] 件
- 合格: [N] 件
- 不合格: [N] 件 (Critical [N] / Major [N] / Minor [N])
- 非該当: [N] 件

主な不合格項目:
- [Critical 2.4.11] スティッキーヘッダーがフォーカスを隠す
- [Critical x.x.x] ...
- [Major 1.4.3] フッターリンク・無効状態ボタンのコントラスト
- [Major 2.5.8] ソーシャルアイコンが 24×24px 未満
- [Major 3.3.3] メールタイポ補正の提案が未実装

修正優先順位リスト: lp-workspace/09-qa/a11y-report.json の remediationPriority 参照

スクリーンリーダー実機テスト推奨:
- VoiceOver (macOS Safari / iOS Safari)
- NVDA (Windows Firefox)
- JAWS (Windows Chrome) — 企業向け納品時

レポート: lp-workspace/09-qa/a11y-report.json
法規制コンテキスト: 改正障害者差別解消法(日本) / EAA(EU) / ADA(US) — 詳細レポート内

次のステップ:
1. Critical 項目を修正
2. Major 項目を修正 (納品前推奨)
3. 必要に応じて assistive-tech ユーザーテストを別途実施
4. deployment-helper へ
```

## Output

**Files modified:** typically NONE in this Tier 9 skill — it reports rather than fixes. Optionally, the skill MAY apply trivial fixes (adding `scroll-margin-top`, swapping a Tailwind utility class for a higher-contrast scale stop, adding `aria-hidden="true"` to decorative SVGs that were missed). For each auto-fix, the report records the change.

**File written:** `lp-workspace/09-qa/a11y-report.json` — per-criterion pass/fail, evidence, failures with file/line/fix, screen-reader manual-test recommendations, prioritized remediation list, legal-regime context.

## Quality checks

Before declaring done:
- [ ] Every WCAG 2.2 Level A and Level AA criterion was evaluated (not skipped)
- [ ] WCAG 2.2 NEW criteria specifically addressed: 2.4.11, 2.5.7, 2.5.8, 3.2.6, 3.3.7, 3.3.8
- [ ] Contrast checked at ALL states (default, hover, focus, active, disabled, visited, error)
- [ ] Tab order walk-through performed and any breaks documented
- [ ] Screen-reader semantic walk-through performed for forms, custom widgets, dynamic content
- [ ] Motion / prefers-reduced-motion check covers both CSS and JS animations
- [ ] Form error identification (3.3.1), suggestion (3.3.3), labels in name (2.5.3) all explicitly checked
- [ ] Each failure includes priority (Critical/Major/Minor), file:line, specific fix
- [ ] Remediation priority list orders findings by Critical → Major → Minor
- [ ] Screen-reader manual-testing scenarios specified (this skill does not actually run a screen reader)
- [ ] Report references the legal regime applicable per brief market
- [ ] Report JSON valid; criteria entries reference real WCAG 2.2 criterion IDs

If any check fails, do NOT report success — fix it.

## References

- WCAG 2.2 (https://www.w3.org/TR/WCAG22/) — the standard
- WCAG 2.2 What's New (https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/) — new criteria summary
- ARIA Authoring Practices Guide (https://www.w3.org/WAI/ARIA/apg/) — patterns for custom widgets
- WebAIM Contrast Checker — for ratio computation
- 改正障害者差別解消法 (https://www8.cao.go.jp/shougai/suishin/sabekai.html) — 内閣府
- JIS X 8341-3:2016 (https://waic.jp/resource/jis-x-8341-3-2016/) — 日本工業規格
- European Accessibility Act — Directive (EU) 2019/882
- ADA Title III; DOJ 2024 final rule for state/local gov web accessibility
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md`
- `skills/a11y-auditor/SKILL.md` — Tier 4 pre-pass this skill builds on
- `skills/lp-coder-html/SKILL.md`, `skills/lp-coder-nextjs/SKILL.md` — upstream implementations
- `skills/design-system-builder/SKILL.md` — upstream; design-token-level contrast fixes
- `skills/form-builder/SKILL.md` — upstream; form a11y
- `skills/legal-compliance-checker/SKILL.md` — sibling Tier 9; 改正障害者差別解消法 compliance overlap
- `skills/lp-qa-checker/SKILL.md` — sibling Tier 9; mechanical QA
- `skills/cross-browser-tester/SKILL.md` — sibling Tier 9; browser compat
- `skills/deployment-helper/SKILL.md` — downstream; should not deploy with Critical findings open
