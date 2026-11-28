---
name: ui-microinteraction-designer
description: >
  This skill should be used when the user wants to spec the page's motion and interaction layer — hover states, scroll-triggered fade/slide reveals, parallax, loading states, button micro-bounce, form focus styles, accordion behavior, modal transitions, and counter animations. Triggers include "アニメーション", "animation", "マイクロインタラクション", "microinteractions", "ホバー", "hover", "スクロールアニメ", "scroll animation", "パララックス", "parallax", "モーション", "motion design", "interactions", "AOS", "GSAP", "Framer Motion", or when the orchestrator (`lp-maker`) reaches Tier 3 Step 5. It reads `02-strategy/ia.json` and `03-design/design-tokens.json` and writes `03-design/interactions.json`. Make sure to use this skill BEFORE `animation-implementer` (Tier 4) — without a spec, animations are added per-component with inconsistent timings, easings, and triggers. This skill also says WHEN NOT to animate (above-the-fold, performance-critical paths, prefers-reduced-motion users).
---

# ui-microinteraction-designer

This skill defines the page's motion layer: what moves, when, how fast, with what easing, on what trigger, using what library. Motion is not decoration — it directs attention, signals state change, and rewards scrolling. But motion is also a tax: every animation costs CPU, can trigger nausea in vestibular-disorder users, delays perceived loading, and erodes trust if overused. This spec settles the timing decisions ONCE so `animation-implementer` (and every coder downstream) can apply them consistently — and so `performance-optimizer` knows which animations to scrutinize. It also names what NOT to animate, which is just as important.

## When to use this skill

Run this skill when:
- `lp-workspace/02-strategy/ia.json` and `lp-workspace/03-design/design-tokens.json` exist, and `lp-workspace/03-design/interactions.json` does not
- The orchestrator (`lp-maker`) reaches Tier 3 Step 5
- The user says "アニメーション設計して" / "design the interactions" / "spec the motion" / "what animations should this LP have"
- A revision is needed (new sections added, user complained motion is excessive or too sparse)

Do NOT use this skill when:
- `ia.json` or `design-tokens.json` is missing — halt and route
- The user wants animations actually coded (route to `animation-implementer` in Tier 4)
- The user wants only one specific hover state tweaked in existing code (edit directly)

## Inputs

Required:
1. `lp-workspace/02-strategy/ia.json` — sections and their CTA placements. WHY: animations are mostly tied to section reveal, CTA emphasis, and progressive disclosure (FAQ accordions, pricing toggles); driven by IA.
2. `lp-workspace/03-design/design-tokens.json` — uses radii, shadows, color stops for hover-state deltas (e.g. shadow-md → shadow-lg on hover).

Optional:
3. `lp-workspace/03-design/mockup.html` — find existing `<!-- INTERACTION: ... -->` comment stubs from `visual-mockup-designer` and convert them into formal specs. WHY: if the mockup already marked interaction points, the user has implicitly approved those locations.
4. `lp-workspace/00-brief.json` — `business.brandTone` (luxury/playful/corporate calibrate motion ambition), `project.deliveryFormat` (Next.js → Framer Motion may be appropriate; static HTML → vanilla CSS + AOS is lighter).
5. `lp-workspace/01-analysis/value-prop.json` — emotional tone words influence whether motion feels confident-restrained or kinetic-energetic.

If required inputs missing, halt with a clear pointer to the owning skill.

## Process

### Step 1. Validate upstream and read inputs

Read required files. Read mockup interaction stubs if present. Read `design-tokens.json` for the values motion will modify (`shadow`, `radius`, `color.primary.*`, `color.neutral.*`).

### Step 2. Establish motion philosophy

Record a `motionPhilosophy` block that every per-interaction spec inherits. Decide based on brand tone:

- **trustworthy / corporate / fintech** → restrained, ≤300ms reveals, no parallax, no aggressive hovers. WHY: financial categories need solidity; jittery motion reads as untrustworthy.
- **luxury / premium** → slow, deliberate (400–600ms eases), heavy easing curves, generous staggers. WHY: speed is the cheapness signal in luxury; slowness = considered = expensive.
- **playful / consumer** → springy easings (`cubic-bezier(.34,1.56,.64,1)`), small bounces, more whimsy. WHY: consumer brands compete on personality.
- **tech / SaaS** → fast (150–200ms), functional, focus on state-feedback hovers. WHY: power users hate waiting for animations; "feel responsive" beats "feel polished".
- **wellness / natural** → soft sine-easing, no abrupt motion. WHY: harmonizes with the calm visual tone.

Set a default duration scale: `instant: 100ms`, `fast: 150ms`, `base: 250ms`, `slow: 400ms`, `slower: 600ms`. Set default easings: `ease-out` for entrances (decelerate into rest), `ease-in` for exits (accelerate away), `ease-in-out` for transitions, `cubic-bezier(.34,1.56,.64,1)` (`spring`) for playful tonalities. WHY: ease-out for entrances matches user perception — things should "arrive and settle", not "snap then drift".

Record `respectReducedMotion: true` always. WHY: about 35% of users enable `prefers-reduced-motion` on macOS/iOS for vestibular reasons; ignoring it causes nausea and is an accessibility failure under WCAG 2.3.3.

### Step 3. Enumerate global interactions (apply everywhere)

These apply across the whole page, not section-specific:

**Page load** — page fades in over 200ms after fonts ready (`font-display: swap` should already be set by `design-system-builder`; the load fade hides the FOUT flash). WHY: avoids jarring flash; small enough that perceived load isn't slowed.

**Smooth scroll** — `scroll-behavior: smooth` globally, BUT only for anchor link navigation, never on page load. WHY: smooth scroll on jump-link clicks feels right; on initial load it disorients.

**Focus rings** — ALL interactive elements get a visible focus ring: `outline: 2px solid var(--primary-500); outline-offset: 2px`. WHY: keyboard users navigate via Tab; an invisible focus state is a keyboard-trap-equivalent accessibility failure.

**Selection color** — `::selection { background: var(--primary-100); color: var(--primary-900); }`. Tiny detail, but signals craft. WHY: branded selection makes the page feel intentional.

**Scrollbar styling** — minimal, brand-tinted track on `webkit-scrollbar` (decorative; degrades gracefully on Firefox). WHY: thin scrollbars feel modern; default scrollbars feel system-defaulted.

### Step 4. Enumerate section-reveal interactions

For sections at scroll depths >`above-the-fold`, define a scroll-triggered reveal. Per section in `ia.json`:

- `trigger` — `"viewport-enter"` (default) with `threshold: 0.15` (15% of section visible). WHY: 15% is enough that the user has committed to scrolling; smaller thresholds fire too early and waste the reveal.
- `effect` — `"fade-up"` (translateY from +24px to 0, opacity 0 to 1) is the safe default for the whole page. Reserve fancier effects for emphasis:
  - Testimonials → `"fade-in"` (no Y movement; cards arriving simultaneously feel collective).
  - Pricing → `"scale-in"` (subtle 0.96 → 1) on the middle tier card only, to draw the eye to the recommended option.
  - Counter/stat sections → `"counter"` (number animates 0 → target over 1500ms when in viewport).
- `duration` — `400ms` (slow scale entry, deliberate). WHY: too fast (≤200ms) reads as glitch; too slow (>700ms) feels gratuitous.
- `easing` — `cubic-bezier(0.22, 1, 0.36, 1)` (ease-out-expo, smooth deceleration).
- `stagger` — for grids (Benefits, Features, Pricing), stagger children by `80ms`. WHY: sequential reveal communicates "these belong together" without dumping them at once.
- `once` — `true` (don't re-fire on scroll-back-up). WHY: re-firing distracts; once-only respects the user's attention.

CRITICAL: do NOT animate Hero / above-the-fold content. WHY: animations there delay LCP (Largest Contentful Paint), hurting Core Web Vitals and pushing the CTA visibility back behind the animation timeline. The user came to read the headline — show it immediately.

### Step 5. Enumerate hover/state interactions

For CTAs (per `ia.json.sections[*].ctaPresent`):

- Primary CTA hover: `background` shifts `primary-600 → primary-700`, `shadow` `shadow-md → shadow-lg`, `transform: translateY(-1px)`. Duration `150ms`, easing `ease-out`. WHY: a 1px lift + slight darken is the global UI language for "ready to click"; users decode it without thinking.
- Primary CTA active (pressed): `transform: translateY(1px) scale(0.98)`, `shadow-sm`. Duration `100ms`. WHY: matches physical button press intuition; affirms the click landed.
- Primary CTA focus: focus ring (from Step 3) PLUS keep all hover styles.
- Secondary/outline CTA hover: fill the outline color at 8% opacity background. Same 150ms.
- Soft text link hover: underline animates from 0 → 100% width left-to-right over 200ms. WHY: classic editorial-link affordance.

For cards (testimonials, pricing, feature cards):

- Hover: `shadow` jumps one elevation, `transform: translateY(-4px)`. Duration `200ms` ease-out. WHY: the lift signals "interactive object"; restrict to cards that ARE clickable (don't lift static info cards).

For form fields (CTA forms, footer newsletter):

- Focus: border color `neutral-300 → primary-500`, box-shadow `0 0 0 3px var(--primary-100)`. Duration `150ms`. WHY: the soft ring expands the focus target visually and is more brand-aligned than the default blue UA ring.
- Validation error: label color `→ danger`, border `→ danger`, with a 250ms shake `transform: translateX(-4px, 4px, -4px, 4px, 0)`. Use sparingly. WHY: shake draws attention but more than once is hostile.

### Step 6. Enumerate progressive-disclosure interactions

**FAQ accordion**: `<details>` open state — content `max-height: 0 → auto` with `opacity 0 → 1`, chevron rotates `0deg → 180deg`, duration `300ms` ease-in-out. WHY: animated reveal helps the eye track the new content position; instant pop disorients.

**Pricing toggle** (monthly/annual, if exists): `transform` cross-fade between the two price blocks `200ms`. WHY: comparing values requires the transition to make spatial sense.

**Mobile menu drawer**: slides in from right, `300ms` cubic-bezier(0.22, 1, 0.36, 1), backdrop fades `0 → 0.5` over `200ms`. Body scroll locked while open. WHY: drawer pattern is mobile-standard; lock prevents background scrolling that confuses users.

**Modal / popup**: scale-from-95-to-100% + fade-in over `200ms`. Backdrop `300ms` fade. Close on backdrop click + Esc key. Focus moved into modal on open; restored on close. WHY: scale-and-fade is conventional; focus management is non-negotiable for keyboard a11y.

### Step 7. Enumerate scroll-coupled interactions (use sparingly)

**Sticky header on scroll** — solid background after `scroll > 100px`, with `200ms` background fade and `box-shadow` ramp. WHY: transparent over hero, solid over body — preserves hero visual real estate while staying readable later.

**Parallax** — generally AVOID. If used, restrict to Hero background image at `0.3x` scroll speed via `transform: translateY(scrollY * -0.3)` in a `requestAnimationFrame` loop OR CSS `background-attachment: fixed` (warned: known mobile issues). WHY: parallax is overused and triggers motion sickness in vestibular-disorder users; subtle is always better than dramatic.

**Scroll progress bar** — thin (3px) `position: fixed` bar at top in `primary-500`, width = scrollPercentage. WHY: gives long pages a sense of progress; cheap and respected by UX literature; but only worth it on pages >2 viewports.

### Step 8. Enumerate loading states

If any section has dynamic content (form submission, pricing fetch), spec:

- Button submit state: text fades to spinner over `150ms`, button disabled, `aria-busy="true"` set. WHY: visible feedback prevents double-clicks and signals "received".
- Skeleton screens for above-fold async content: shimmer animation `1500ms infinite ease-in-out`. WHY: skeletons feel faster than spinners per perceived-performance research.
- Success state after form submit: checkmark icon scales `0 → 1` with spring easing over `400ms`, message fades in. WHY: positive feedback completes the loop; without it users wonder if it worked.

### Step 9. Spec the "what NOT to animate" list

Make this section explicit so downstream coders don't add motion in the wrong places:

- **Hero / above-the-fold copy and CTA**: NO reveal animation. Render immediately. WHY: LCP/FID hits, delays CTA visibility.
- **Headlines on every section**: don't animate every single H2 — pick reveals carefully. WHY: motion fatigue; ubiquity makes everything equally unimportant.
- **Performance-critical paths**: form submission animations should never block the actual network request.
- **`prefers-reduced-motion: reduce` users**: ALL non-essential motion disabled via CSS media query. Replace fades with instant transitions. WHY: WCAG 2.3.3 and basic disability respect.
- **Third-party embeds** (YouTube, GMaps): no reveal animation — they handle their own load states.
- **Critical interactive elements**: never delay button affordances behind reveal animations.

### Step 10. Recommend implementation library per interaction

For each interaction, set `implementation` field:

- **Vanilla CSS** — hover states, focus rings, button press, accordion (`<details>`), simple keyframes. WHY: zero JS cost, works everywhere, fastest.
- **AOS (Animate On Scroll)** — section-reveal fade-ups, simple scroll-triggered animations. WHY: tiny library (~14KB), data-attribute API, perfect for static HTML.
- **GSAP** — counter animations, complex staggered timelines, scroll-coupled transforms. WHY: industry-standard performance, but ~70KB; only when AOS isn't enough.
- **Framer Motion** — Next.js / React projects only. WHY: integrates with React lifecycle, declarative, but only worth it in React contexts.
- **Lottie** — complex illustrated animations (e.g. hero illustrations, success states). WHY: vector-based, designer-friendly, smaller than video.
- **Intersection Observer API (raw)** — counters, lazy-trigger custom code. WHY: cheap, no library.

Match library to `project.deliveryFormat`: static-html → CSS + AOS; nextjs → Framer Motion + CSS; astro → CSS + Intersection Observer.

### Step 11. Write `03-design/interactions.json`

Output structure:

```json
{
  "motionPhilosophy": { "tone": "...", "durations": {...}, "easings": {...}, "respectReducedMotion": true },
  "global": [ { id, scope, trigger, properties, duration, easing, implementation, rationale }, ... ],
  "sectionReveals": [ { sectionId, effect, duration, easing, stagger, threshold, once, implementation }, ... ],
  "hoverStates": [ { selector, propertiesChanged, duration, easing, implementation }, ... ],
  "progressiveDisclosure": [ ... ],
  "scrollCoupled": [ ... ],
  "loadingStates": [ ... ],
  "doNotAnimate": [ "hero-headline", "above-the-fold-cta", ... ],
  "libraryRecommendations": { "primary": "...", "fallback": "...", "rationale": "..." }
}
```

- Ensure `lp-workspace/03-design/` exists.
- Back up existing `interactions.json` to `.backup`.
- Pretty-print with 2-space indent.

### Step 12. Report back

```
インタラクション仕様を策定しました：
ファイル: lp-workspace/03-design/interactions.json
モーション哲学: [tone] / 標準 [base duration]ms / [primary easing]
セクション登場: [N]個 (上fold除外、reduced-motion対応済)
ホバー/状態: CTA / カード / フォーム
推奨ライブラリ: [primary] (理由: [rationale])
animate禁止箇所: ヒーロー、上fold、prefers-reduced-motionユーザー

次のステップ: animation-implementer (Tier 4) でコード化
```

## Output

**File written:** `lp-workspace/03-design/interactions.json`

Contains: `motionPhilosophy`, `global[]`, `sectionReveals[]`, `hoverStates[]`, `progressiveDisclosure[]`, `scrollCoupled[]`, `loadingStates[]`, `doNotAnimate[]`, `libraryRecommendations`.

Each interaction entry includes: `selector` or `sectionId`, `trigger`, `properties` (what CSS properties change), `duration` (ms), `easing`, `stagger` (where applicable), `implementation` (library), `rationale` (one-line WHY).

## Quality checks

Before declaring done:
- [ ] File parses as valid JSON
- [ ] `motionPhilosophy.respectReducedMotion` is `true`
- [ ] `doNotAnimate` explicitly lists hero / above-the-fold / reduced-motion exclusions
- [ ] Every section in `ia.json` BELOW the fold has a reveal entry OR is intentionally excluded with reason
- [ ] No section reveal targets above-the-fold content
- [ ] Every CTA (per `ia.json.sections[*].ctaType` ≠ "none") has a hover state spec
- [ ] Focus ring spec exists in `global[]` and applies to ALL interactive elements
- [ ] Durations are within sane ranges (100–700ms typical; >1000ms only for counter/loading)
- [ ] Easings are named curves or `cubic-bezier()`, not the linear default (except progress bars)
- [ ] Implementation library is set per interaction and matches `project.deliveryFormat`
- [ ] Parallax, if specified, is restrained (≤0.3x speed) and disabled under `prefers-reduced-motion`
- [ ] Each entry has a `rationale` (one-line WHY)
- [ ] Backup `.backup` exists if a prior `interactions.json` was overwritten

If any check fails, do NOT report success — fix it.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/ia.schema.json` — section list driving reveal specs
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/design-tokens.schema.json` — values modified by hover/state changes
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/lp-section-patterns.md` — section-typical interaction conventions
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- WCAG 2.1 SC 2.3.3 Animation from Interactions — basis for reduced-motion respect
- `skills/lp-information-architect/SKILL.md` — upstream; section list and CTA placement
- `skills/design-system-builder/SKILL.md` — upstream; tokens that hover/state changes operate on
- `skills/visual-mockup-designer/SKILL.md` — sibling; mockup's `<!-- INTERACTION: -->` stubs become entries here
- `skills/animation-implementer/SKILL.md` — downstream (Tier 4); codes these specs in the chosen library
- `skills/performance-optimizer/SKILL.md` — downstream (Tier 5); audits whether motion harms Core Web Vitals
- `skills/accessibility-tester/SKILL.md` — downstream (Tier 9); verifies reduced-motion compliance
