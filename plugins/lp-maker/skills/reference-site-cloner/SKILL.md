---
name: reference-site-cloner
description: >
  This skill should be used when the user has provided reference website URLs they want the new LP to visually resemble — extracting design tokens (colors, typography, spacing, components, animations, imagery style) into a structured artifact that the design-system-builder can adapt. Trigger when the user says "○○みたいなデザインで", "参考サイトのテイストで", "make it look like this site", "このサイトの雰囲気で", "clone the look of...", or whenever `lp-workspace/00-brief.json` contains URLs in `constraints.references` and `lp-workspace/01-analysis/reference-clone.json` does not yet exist. Make sure to use this skill whenever reference URLs exist in the brief — design-system-builder produces dramatically better tokens when seeded with this analysis than when starting from a blank slate.
---

# reference-site-cloner

This skill takes reference site URLs the user admires and extracts the REUSABLE DESIGN VOCABULARY: color palette with hex values, type system (font families, sizes, weights, line heights), spacing rhythm, component patterns (cards, buttons, navigation), animation choices, and imagery style. The output is `lp-workspace/01-analysis/reference-clone.json` — a tokens-shaped artifact that `design-system-builder` consumes to seed a brand-adapted design system. The goal is NOT pixel-perfect cloning (that would be copyright-risky and brand-inappropriate) but to capture the DESIGN LANGUAGE so the new LP can speak it fluently with the new brand's identity.

## When to use this skill

Run this skill when:
- `lp-workspace/00-brief.json` exists and `constraints.references[]` contains at least one URL
- The user explicitly asks to "match the look of [site]" or pastes inspiration URLs
- The orchestrator (`lp-maker`) reaches the analysis tier with references present

Do NOT use this skill when:
- No reference URLs are provided (skip silently; design-system-builder will start from brief.business.brandTone instead)
- The user is asking to clone a competitor's CONTENT (use `competitor-lp-analyzer` for that)

## Inputs

Required:
- `lp-workspace/00-brief.json` — read `constraints.references[]`, `business.brandTone`, `project.language`

Optional:
- Screenshots the user attached — use directly as visual reference

If `00-brief.json` is missing, STOP and tell the user to run `lp-brief-intake` first.

## Process

### Step 1. Load inputs and resolve references

Read `lp-workspace/00-brief.json`. Extract `constraints.references[]`. For each entry:
- If URL → keep
- If site name → resolve via WebSearch
- If a description ("シンプルで余白多めの感じ") → no URL to clone; note as `descriptiveOnly` and skip fetching, but include the description in the final output for the design-system-builder to use

Create `lp-workspace/01-analysis/` if it does not exist.

### Step 2. Fetch each reference

For each URL:
- **First attempt: WebFetch** — captures HTML, often inline CSS
- **Use a browser tool for visual analysis** (e.g. Claude in Chrome or another browser MCP, if available) — when you need computed styles, real fonts, screenshots. WHY: design tokens (colors, font sizes) are most reliably extracted from rendered DOM with computed styles, not raw HTML. Open the page, then run JavaScript to read `getComputedStyle` values.
- Take a screenshot when possible so you can describe visual elements (hero composition, image style) the DOM doesn't reveal cleanly.

If a page fails to load, list it in `failedToFetch` and continue.

### Step 3. Extract a color palette per reference

For each reference, identify:
- **Primary brand color** — usually appears in buttons, links, headers
- **Secondary/accent color** — supporting hues
- **Neutrals** — backgrounds, surfaces, borders (light + dark scales)
- **Semantic colors** — success/warning/error if detectable
- **Text colors** — body, heading, muted

Capture as hex codes. Method:
- If you have a browser tool, run JS to collect unique `color` and `background-color` values from key elements (buttons, headings, body), then cluster into a small palette
- Otherwise, parse inline styles / CSS files from WebFetch output

Output shape per reference:
```
"colors": {
  "brand": { "primary": "#...", "secondary": "#..." },
  "neutrals": { "bg": "#...", "surface": "#...", "border": "#...", "textPrimary": "#...", "textMuted": "#..." },
  "accent": ["#..."],
  "semantic": { "success": "#...", "warning": "#...", "danger": "#..." }
}
```

WHY hex codes: design-system-builder needs concrete values to derive scales (e.g. 50→900 ramps). Vague descriptions ("blue-ish") cannot be operationalized.

### Step 4. Extract typography

For each reference, capture:
```
"typography": {
  "fontFamilies": {
    "heading": "Inter, system-ui",
    "body": "Inter, system-ui",
    "mono": "JetBrains Mono"
  },
  "scale": {              // px values from rendered DOM
    "h1": 64, "h2": 40, "h3": 28, "h4": 22, "body": 16, "small": 14
  },
  "weights": [400, 500, 700, 900],
  "lineHeights": { "heading": 1.1, "body": 1.6 },
  "letterSpacing": { "heading": "-0.02em", "body": "0" },
  "headingCase": "sentence|title|upper"
}
```

WHY capture scale numerically: a "big bold hero" is unspecific; "h1 at 72px / weight 900 / line-height 1.05" is implementable.

### Step 5. Extract spacing & layout rhythm

```
"layout": {
  "maxWidth": 1200,
  "gutter": 24,
  "sectionPaddingY": 96,       // vertical padding between sections
  "gridColumns": 12,
  "breakpoints": { "sm": 640, "md": 768, "lg": 1024, "xl": 1280 }
},
"spacingScale": [4, 8, 12, 16, 24, 32, 48, 64, 96, 128]
```

WHY: spacing is what makes a design feel "premium" vs "cramped" — without explicit numbers the next skill defaults to generic Tailwind values.

### Step 6. Extract component patterns

Capture the distinctive components, with shape descriptions:
```
"components": {
  "button": {
    "radius": 8,
    "paddingX": 24,
    "paddingY": 12,
    "shadow": "none|sm|md",
    "hoverEffect": "darken|lift|underline|none",
    "iconUse": "leading|trailing|none"
  },
  "card": { "radius": 16, "shadow": "lg", "border": "none|1px" },
  "input": { "radius": 8, "borderColor": "#...", "focusRing": "ring" },
  "navigation": { "style": "sticky|static|hidden-until-scroll", "transparency": true }
}
```

### Step 7. Extract animation & motion

```
"motion": {
  "scrollAnimations": ["fade-up", "stagger"],
  "transitions": { "default": "200ms ease-out" },
  "hover": "subtle-lift|color-shift|none",
  "loops": ["marquee", "parallax-hero"],
  "intensity": "minimal|moderate|expressive"
}
```

WHY intensity scale: motion sets the brand personality more than colors do. Tier-3 `ui-microinteraction-designer` reads this to decide how much movement to design in.

### Step 8. Extract imagery style

```
"imagery": {
  "kind": "photo|illustration|3d|abstract|video|mixed",
  "treatment": "duotone|natural|high-contrast|grainy",
  "subjects": ["product UI", "people-in-context", "abstract gradient"],
  "iconStyle": "outline|filled|duotone|none"
}
```

WHY: feeds `image-asset-planner` so generated image prompts match the reference vibe.

### Step 9. Synthesize a unified token recommendation

If multiple references were provided, the user likely wants a blended aesthetic. Add a top-level `synthesized` block that proposes a single token set the next skill should adopt as a starting point:

```
"synthesized": {
  "rationale": "References A and C both use a warm-neutral palette with serif headings; B's spaciousness is the standout. Recommending: warm neutrals from A/C, serif heading from C, spacing rhythm from B.",
  "colors": {...},
  "typography": {...},
  "layout": {...},
  "components": {...},
  "motion": {...},
  "imagery": {...}
}
```

WHY synthesize: `design-system-builder` should not need to second-guess which reference to favor. Make the recommendation explicit, and let the user disagree if they want.

### Step 10. Write the file

Write `lp-workspace/01-analysis/reference-clone.json`. Back up existing file if present.

Structure:
```
{
  "generatedAt": "...",
  "references": [
    { "url": "...", "name": "...", "colors": {...}, "typography": {...}, "layout": {...}, "components": {...}, "motion": {...}, "imagery": {...}, "screenshot": "path-if-saved" }
  ],
  "descriptiveOnly": ["the user's words for sites that had no URL"],
  "failedToFetch": [...],
  "synthesized": {...}
}
```

### Step 11. Report back

Tell the user:
- How many references analyzed
- The synthesized direction in 2 sentences
- File path written
- Note any IP/licensing caution if the references are clearly proprietary brand sites — remind that this is for design language inspiration, not pixel cloning
- Suggest next: `design-system-builder` (Tier 3) will consume this

## Output

**File written:** `lp-workspace/01-analysis/reference-clone.json`

No formal JSON Schema yet — follow the structure shown above.

## Quality checks

Before declaring done, verify:
- [ ] At least one URL was successfully fetched OR descriptive-only references are captured
- [ ] Color palette uses real hex values (not "blue", "warm")
- [ ] Typography scale has numeric pixel values for each size
- [ ] Spacing scale is a numeric array
- [ ] `synthesized` block exists and has a brief rationale string
- [ ] `failedToFetch` includes a reason per URL
- [ ] No copyrighted images or trademarks are copied into the output — only describe them

If any check fails, fix before reporting.

## References

- `lp-workspace/00-brief.json` — input source for reference URLs
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/design-system-builder/SKILL.md` — downstream consumer (Tier 3)
- `skills/image-asset-planner/SKILL.md` — consumes `imagery` block
- `skills/ui-microinteraction-designer/SKILL.md` — consumes `motion` block
- `skills/visual-mockup-designer/SKILL.md` — consumes `synthesized` for high-fidelity mockup
