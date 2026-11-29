---
name: wireframe-generator
description: >
  This skill should be used when the user wants to produce a grayscale structural wireframe of the landing page — block-level layout of each section showing headline/image/CTA/columns placement at both mobile and desktop widths, without any visual design (no colors, no real images). Triggers include "ワイヤーフレーム", "wireframe", "ワイヤー作って", "wires", "構造図", "block layout", "section layout", "モバイル版とデスクトップ版のレイアウト", or when the orchestrator (`lpb48`) reaches Tier 3 Step 2. It reads `02-strategy/ia.json` and `02-strategy/copy.json` and writes a single-file SVG to `03-design/wireframe.svg`. Make sure to use this skill BEFORE `visual-mockup-designer` — high-fidelity mockups built without a wireframe pass mix structural and stylistic decisions, making revisions expensive. Each section in the SVG is labeled with its IA `id` and `type` so wires translate cleanly to code.
---

# wireframe-generator

This skill produces a grayscale structural wireframe of the entire LP, side-by-side at mobile (375px) and desktop (1280px) widths, as a single SVG file. The wireframe focuses purely on hierarchy, content blocks, and flow — NOT colors, fonts, or imagery. Separating structural decisions from visual decisions is the foundational design discipline: when both are decided at once, every revision cascades through both, and the team argues about "what shade of blue" instead of "should this CTA come before or after the testimonial". A wireframe pass forces the question "is this structure right?" while it's still cheap to change.

## When to use this skill

Run this skill when:
- `lp-workspace/02-strategy/ia.json` and `02-strategy/copy.json` exist, and `lp-workspace/03-design/wireframe.svg` does not
- The orchestrator (`lpb48`) reaches Tier 3 Step 2
- The user says "ワイヤー作って" / "let's wireframe this" / "show me the layout" / "structure sketch"
- IA has changed and the wireframe needs to be regenerated

Do NOT use this skill when:
- `ia.json` is missing — halt and route to `lp-information-architect`. WHY: without sections defined, there's nothing to lay out.
- `copy.json` is missing — halt and route to `copywriting-generator`. WHY: real copy lengths drive block sizes; lorem ipsum lies about hierarchy.
- The user wants a high-fidelity colored mockup (that's `visual-mockup-designer`)
- The user wants an implemented page (that's `lp-coder-html` / `lp-coder-nextjs`)

## Inputs

Required:
1. `lp-workspace/02-strategy/ia.json` — section list (id, type, order, ctaPresent, ctaType). WHY: drives which blocks exist and in what order.
2. `lp-workspace/02-strategy/copy.json` — actual headlines, subheads, body text, CTA labels per section. WHY: copy length drives block proportions; a 3-word headline and a 30-word headline produce very different layouts.

Optional:
3. `lp-workspace/00-brief.json` — `project.language` (CJK fonts wrap differently than Latin), `project.deliveryFormat` (Next.js may demand component-aligned block boundaries).
4. `lp-workspace/03-design/design-tokens.json` — only `breakpoint` values, to confirm responsive cutoffs match the rest of the system. Do NOT pull colors; wireframes are intentionally grayscale.

If `ia.json` or `copy.json` is missing, halt:

```
ワイヤーフレーム生成には以下が必要です：
- lp-workspace/02-strategy/ia.json [✓ または 不足 → lp-information-architect]
- lp-workspace/02-strategy/copy.json [✓ または 不足 → copywriting-generator]
```

## Process

### Step 1. Validate upstream and read inputs

Confirm both required files exist. Read them. Read `03-design/design-tokens.json` → `direction` (if `design-system-builder` has run) and `${CLAUDE_PLUGIN_ROOT}/skills/lpb48/references/layout-patterns.md`: the hero uses `direction.heroPattern` and each section the pattern in `direction.sectionPlan`. The per-section notes below are the conventional fallback only when no direction exists — and they are exactly the generic layout the direction is meant to avoid, so prefer the plan. Keep the rhythm rules (no pattern more than twice, three equal cards at most once, a visual every two sections).

### Step 2. Decide canvas geometry

Use Tailwind-aligned widths so the SVG translates cleanly to coded layout:
- **Mobile column**: 375px wide (iPhone baseline). Content max-width 343px (16px gutter each side).
- **Desktop column**: 1280px wide. Content `max-w-7xl` = 80rem = 1280px (Tailwind's standard top container) with 24–32px gutter each side.
- Place both columns side-by-side with a 64px gap and a clear "Mobile / Desktop" label above each. WHY: stakeholders see both at once and catch mobile-only problems early.

Compute total SVG height as the sum of each section's estimated height + 32px spacer between sections. Estimate per section (text + media + padding) using the copy lengths from `copy.json`.

### Step 3. Establish the grayscale palette

Use ONLY these grays — no color, no exceptions:
- `#ffffff` — page background
- `#f5f5f5` — section background contrast
- `#e5e5e5` — block fills (image placeholders, card backgrounds)
- `#d4d4d4` — secondary block fills (lower-emphasis cards)
- `#a3a3a3` — meta lines, hints
- `#525252` — text placeholder lines
- `#171717` — strong elements (CTA fills, primary headline strokes)

WHY no color: any color decision in a wireframe smuggles in a visual-design decision. Stakeholders will spend 10 minutes debating "is that the right green" instead of "does this section belong here". Grayscale forces structural conversation only.

### Step 4. Draw each section per its type

For each section in `ia.json.sections`, render BOTH a mobile variant and a desktop variant. Use these conventions:

**Hero** — Desktop: copy-left (60% width) with headline (3 stacked bars representing wrapped headline lines), subhead (2 bars), CTA button (rounded rect filled `#171717` with label text), trust badges row. Image-right (40% width) as a `#e5e5e5` rectangle with a diagonal cross to mark "image placeholder". Mobile: stack — image on top (16:9 ratio), copy below, CTA full-width.

**Problem** — Desktop: 3-column list of pain-point cards, each card `#f5f5f5` with checkmark icon + 2 text lines. Mobile: vertical stack of same cards full-width.

**Solution** — Desktop: copy-left + diagram-right (or vice-versa); mobile: stack.

**Benefits** — Desktop: 3-column grid of icon + headline + 2 body lines. Mobile: vertical stack.

**Features** — Desktop: alternating image-left/right rows for each feature, OR 2x2 / 3x2 grid for compact features. Mobile: vertical stack with image above copy.

**Social Proof / Testimonials** — Desktop: 3 testimonial cards in a row, each with avatar circle, name line, role line, quote (4–5 lines). Mobile: horizontal scroll-snap row (indicate with right-edge fade hint) OR vertical stack.

**Logo Cloud** — Desktop: single row of 5–6 logo placeholders (gray rounded rects with company-name placeholder). Mobile: 2x3 grid.

**Case Study** — Desktop: image-left + headline + bullet results + quote-right. Mobile: stack.

**Pricing** — Desktop: 3-column tier cards, middle card elevated 8px and emphasized with a thicker border. Mobile: vertical stack of cards, with the "recommended" card at the top.

**FAQ** — Desktop and Mobile: stacked accordion items (chevron right, headline left, hidden answer). Indicate one item expanded to show layout when open.

**Objection Handling** — alternating Q-block / A-block layout, both widths.

**Guarantee** — single centered block, badge icon + headline + body, both widths.

**Urgency / Scarcity** — banner stripe (full-width tinted background `#f5f5f5`), centered countdown placeholder + CTA.

**About / Founder Story** — Desktop: portrait-left + copy-right. Mobile: portrait centered above copy.

**CTA section** — single centered headline + subhead + large CTA button. Both widths same shape.

**Header** — Top of every wireframe: logo placeholder left, nav links center (desktop only — show hamburger icon on mobile), CTA button right.

**Footer** — bottom of every wireframe: 4-column link sitemap on desktop (`Product / Company / Legal / Contact`), single accordion on mobile. Include 特商法/プライバシー link placeholders for Japanese projects.

For any section type not enumerated above, infer the simplest hierarchy that conveys headline → supporting elements → CTA (if `ctaPresent`).

### Step 5. Annotate every section with its IA id and type

Above each section block, render a label in 12px monospace dark gray:

```
[order]. <id> — <type>   CTA: <ctaType>   scroll: <scrollDepth>
```

Example: `2. problem-list — problem   CTA: none   scroll: 25-50%`

WHY annotate: when the wireframe goes to the user for sign-off and later to `visual-mockup-designer` and `lp-coder-html`, the labels are the contract between the IA JSON and the visual. Downstream skills can map section IDs to SVG groups by reading these labels.

Also wrap each section in `<g id="section-<id>">` so consumers can locate it programmatically.

### Step 6. Indicate CTA hierarchy visually

- `ctaType: "primary"` → filled black rounded rect with white text label. WHY: primary CTAs need to be visually loudest even in grayscale.
- `ctaType: "secondary"` → outlined rounded rect (1.5px stroke), no fill. WHY: secondary CTAs should defer.
- `ctaType: "soft"` → text link underline only. WHY: soft CTAs are micro-conversions.
- `ctaType: "none"` → omit any button placeholder.

### Step 7. Indicate breakpoint behavior with notes, not detail

In the gap between sections, add a small note where layout shifts dramatically between mobile and desktop:

> `// at ≥ md (768px): 3-column grid → vertical stack`

This documents the responsive intent without re-drawing intermediate tablet states. WHY: tablet wireframes are usually dead weight — 90% of LP responsive logic is "stack at mobile, grid at desktop" and a margin tweak.

### Step 8. Use SVG fundamentals correctly

- Root `<svg>` with `viewBox` matching computed total dimensions and `xmlns="http://www.w3.org/2000/svg"`.
- One `<defs>` block at top with reusable symbols: image-placeholder (rect with diagonal cross), avatar-placeholder (circle with neutral fill), CTA-button (rounded rect with text), text-bar (rect placeholder for a line of text), accordion-row, etc. WHY: symbol reuse keeps the SVG short and editable.
- Use `<text font-family="ui-monospace, monospace" font-size="12">` for annotations. WHY: monospaced annotations don't compete visually with content blocks.
- Use `<rect>` with `rx` to indicate radii — match the rough proportions from `design-tokens.radius.lg` if available, otherwise default 8px.
- NO inline styles for color other than the grayscale palette in Step 3.

### Step 9. Save `03-design/wireframe.svg`

- Ensure `lp-workspace/03-design/` exists.
- If `wireframe.svg` exists, copy to `wireframe.svg.backup` first.
- Write the single SVG file. Target file size under 200KB; if larger, ruthlessly deduplicate via `<defs>` + `<use>`.

### Step 10. Report back

Show the user:

```
ワイヤーフレームを生成しました：
ファイル: lp-workspace/03-design/wireframe.svg
セクション数: [N]
表示: モバイル(375px) + デスクトップ(1280px) 並列
注記: 全セクションに IA id + type ラベル付き

ブラウザで開いて構造を確認できます。
次のステップ: 構造OKなら visual-mockup-designer
```

WHY this report: the user typically opens the SVG to glance at structure; calling out "open in browser" reminds them that SVG renders inline.

## Output

**File written:** `lp-workspace/03-design/wireframe.svg`

A single SVG file containing:
- Mobile column (375px wide, full LP top-to-bottom)
- Desktop column (1280px wide, full LP top-to-bottom)
- Every section labeled with `[order]. <id> — <type>   CTA: <ctaType>   scroll: <scrollDepth>`
- `<g id="section-<id>">` wrappers around each section in BOTH columns
- Grayscale only (no color)
- Responsive layout notes between sections where layout shifts

## Quality checks

Before declaring done:
- [ ] File opens as valid SVG (parseable, viewBox set, namespace declared)
- [ ] Every `ia.json.sections` entry appears in BOTH mobile and desktop columns
- [ ] Every section is labeled with its IA `id` and `type` (no anonymous blocks)
- [ ] Sections appear in `order` from `ia.json` (top-to-bottom matches)
- [ ] No color outside the approved grayscale palette
- [ ] Primary CTAs are visually loudest (filled black); secondary/soft are restrained
- [ ] Mobile column is exactly 375px wide; desktop column is 1280px wide
- [ ] Header and Footer appear at top/bottom of both columns
- [ ] Japanese projects include 特商法/プライバシーポリシー link placeholders in the footer
- [ ] Each section's `scrollDepth` from `ia.json` is annotated, so it's easy to spot a CTA-less section past 75%
- [ ] File size under 200KB (use `<defs>` + `<use>` for repeated elements)
- [ ] Backup `.backup` exists if a prior `wireframe.svg` was overwritten

If any check fails, do NOT report success — fix it.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lpb48/references/schemas/ia.schema.json` — section enums driving block conventions
- `${CLAUDE_PLUGIN_ROOT}/skills/lpb48/references/lp-section-patterns.md` — canonical layouts per section type
- `${CLAUDE_PLUGIN_ROOT}/skills/lpb48/references/workspace-schema.md` — backup and reporting rules
- `skills/lp-information-architect/SKILL.md` — upstream; defines sections
- `skills/copywriting-generator/SKILL.md` — upstream; copy lengths drive block sizes
- `skills/visual-mockup-designer/SKILL.md` — downstream; lifts structure into colored HTML
- `skills/lp-coder-html/SKILL.md` — downstream; maps SVG section groups to HTML sections
