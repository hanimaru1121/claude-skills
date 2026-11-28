---
name: value-proposition-designer
description: >
  This skill should be used when the user needs to design the LP's core value proposition — USP (one-line unique selling proposition), UVP (broader unique value proposition), value ladder (feature→benefit→outcome), benefit hierarchy (primary/secondary/tertiary), positioning, and a 30-second elevator pitch. Trigger when the user says "訴求軸を作って", "USP設計", "value proposition", "positioning", "ベネフィット階層", "差別化ポイント整理", or whenever `lp-workspace/00-brief.json` and `lp-workspace/01-analysis/personas.json` both exist and `lp-workspace/01-analysis/value-prop.json` does not. Make sure to use this skill whenever the analysis tier runs — `copywriting-generator`, `lp-strategy-planner`, `lp-information-architect`, and the hero section in particular all read this file and produce vapid copy without it.
---

# value-proposition-designer

This skill synthesizes the brief and personas into the LP's strategic value proposition — the answer to "why should this specific buyer choose this specific product NOW?" The output drives the hero headline, sub-headline, section ordering, primary CTA copy, and the entire benefit narrative. A weak value proposition cannot be rescued by good design or polished copy downstream — this is where the LP either wins or fails to differentiate. The output conforms to `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/value-prop.schema.json`.

## When to use this skill

Run this skill when:
- `lp-workspace/00-brief.json` exists
- `lp-workspace/01-analysis/personas.json` exists (strongly preferred; if missing, run `target-persona-builder` first because the value proposition must speak to a specific persona)
- The user explicitly asks for value-prop / USP / positioning work
- The orchestrator reaches the analysis tier

Do NOT use this skill when:
- The brief is missing (run `lp-brief-intake` first)
- A complete `value-prop.json` exists and only one field needs editing (edit directly)

## Inputs

Required:
- `lp-workspace/00-brief.json` — read `business.uniqueValue`, `business.productOrService`, `business.industry`, `business.brandTone`, `goal.primaryCV`
- `lp-workspace/01-analysis/personas.json` — read JTBD, objections, buyingStage of the PRIMARY persona

Optional but valuable:
- `lp-workspace/01-analysis/competitors.json` — read `insights.recommendedDifferentiators` and `differentiationOpportunities` from each competitor to ensure the USP is genuinely differentiated, not parroted

If either required file is missing, STOP and tell the user which upstream skill to run.

## Process

### Step 1. Load all inputs and the schema

Read:
1. `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/value-prop.schema.json` — the contract. Required top-level fields: `usp`, `valueLadder`, `benefitHierarchy`.
2. `lp-workspace/00-brief.json`
3. `lp-workspace/01-analysis/personas.json` — identify the PRIMARY persona (id="primary" or `primaryPersonaId` if set)
4. `lp-workspace/01-analysis/competitors.json` if present

WHY rereading schema each run: ensures structural compliance for `copywriting-generator` which validates inputs.

### Step 2. Inventory the raw materials

Before composing, list explicitly:
- The 3–5 strongest FEATURES of the product (from brief.business and any spec files)
- The PRIMARY persona's `functionalJob`, `emotionalJob`, `socialJob`
- The persona's top objections
- Competitor positioning gaps (if competitors.json exists)
- The brand's `uniqueValue` claim

This inventory is your raw clay. WHY list it first: it forces you to ground every downstream statement in source material instead of inventing differentiators that sound nice but aren't real.

### Step 3. Build the value ladder (feature → benefit → outcome)

For each of the top 3–5 features, fill three rungs:
- **feature** — the literal capability ("3-クリックで導入完了")
- **benefit** — what that enables for the user ("セットアップに半日かけずに使い始められる")
- **outcome** — the deeper life/business result ("導入の腰が重い経営層を説得しなくても現場主導で進められる")

WHY the ladder structure: people don't buy features — they buy outcomes. But pure outcomes ("売上が伸びる") feel like empty marketing. The ladder lets copywriting cite the concrete feature as proof while leading with the outcome.

Rule: every outcome MUST connect to one of the persona's JTBD layers (functional, emotional, or social). If you can't connect it, the outcome is not relevant to this audience — drop it.

### Step 4. Compose the benefit hierarchy

Decide the ONE benefit that becomes the hero headline, and rank the rest:
- `primary` — single most differentiated benefit aligned with the persona's strongest JTBD. This becomes the H1.
- `secondary` — 2–4 supporting benefits (become section H2s or sub-bullets)
- `tertiary` — additional benefits worth mentioning but not foregrounding (FAQ, footer, feature list)

WHY only ONE primary: hero sections that try to communicate 3 benefits communicate none. Pick.

Selection rule for `primary`: choose the benefit that is the intersection of:
1. Strongest persona JTBD
2. Most defensibly unique (cross-check competitors.json — if 4/5 competitors claim the same thing, it's table stakes, not a hook)
3. Provable with concrete evidence available to the LP (numbers, case studies, demos)

If two candidates tie, prefer the one tied to the persona's EMOTIONAL or SOCIAL job over purely functional — emotional differentiation is harder for competitors to copy.

### Step 5. Compose the USP (one-line)

The USP is a single sentence that contains:
- Who it's for
- What category it's in
- The single primary benefit
- A reason-to-believe (proof or differentiator)

Templates (use as starting points, then rewrite to sound human in `project.language`):
- "[Target] のための [Category]。[Benefit]、[Proof]。"
- "Only [Product] gives [Target] [Benefit] without [Common drawback]."
- "[Outcome] を [Timeframe] で。[Reason to believe]。"

WHY one sentence: forces clarity. If the USP needs two sentences, the positioning isn't sharp yet.

Length cap: ≤ 25 words in English, ≤ 50 chars in Japanese for headline use (full version can be longer).

### Step 6. Compose the UVP (broader)

The UVP expands the USP into a 2–3 sentence value proposition suitable for the hero sub-headline or About section. It adds:
- The category context the USP omitted
- The mechanism / how it works
- The kind of customer who succeeds with it

WHY both USP and UVP: USP for the H1; UVP for the H2 / sub-hero. Different lengths serve different surfaces.

### Step 7. Define positioning

Fill the positioning object:
- `category` — the mental category the product competes in ("クラウド経費精算SaaS"). Picking the category is a strategic choice: the same product can position itself in different categories with different competitive dynamics.
- `differentiator` — the one dimension on which this product wins within that category
- `alternativesConsidered` — what the buyer is comparing against. INCLUDE non-obvious alternatives ("Excel + 人力", "do nothing", "hire an intern"), not just direct competitors. WHY: many lost deals go to "do nothing", and the LP must address that alternative explicitly.

### Step 8. Write the elevator pitch

Compose a 30-second / ~75-word spoken pitch. Structure:
1. Pain (1 sentence, persona-specific)
2. Solution category + product (1 sentence)
3. Why this one (1 sentence with proof)
4. Next step (1 sentence — usually the primary CV)

WHY this format: matches how the LP itself will flow top-to-bottom. The elevator is the LP in miniature; if it sounds weak spoken aloud, the LP will too.

### Step 9. Sanity-check against persona and competitors

For each output element, ask:
- Would the PRIMARY persona, at their buying stage, find this compelling?
- For `most-aware` personas: is the USP heavy on offer/proof and light on category education?
- For `unaware` personas: does the USP start by surfacing the problem, not jumping to the product?
- Does the USP say something competitors literally couldn't say truthfully? (If anyone could claim it, it's not a differentiator.)

If any check fails, return to Step 3 and rebuild — do not paper over weak positioning with prettier words.

### Step 10. Write the file

Write `lp-workspace/01-analysis/value-prop.json`. Back up existing if present.

Structure (matching schema):
```
{
  "usp": "...",
  "uvp": "...",
  "valueLadder": [
    { "feature": "...", "benefit": "...", "outcome": "..." },
    ...
  ],
  "benefitHierarchy": {
    "primary": "...",
    "secondary": ["...", "..."],
    "tertiary": ["...", "..."]
  },
  "positioning": {
    "category": "...",
    "differentiator": "...",
    "alternativesConsidered": ["...", "..."]
  },
  "elevator": "..."
}
```

Optionally add a top-level `meta` object with the persona id this was designed for and any notes — additive fields are fine.

### Step 11. Report back

Tell the user:
- The USP in one line
- The primary benefit chosen and why (one sentence linking to persona JTBD)
- File path written
- If any element felt weak (e.g. proof for the USP is thin), flag it now so the user can supply evidence before copywriting begins
- Suggest next: `lp-strategy-planner` (Tier 2)

## Output

**File written:** `lp-workspace/01-analysis/value-prop.json`

**Schema:** must conform to `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/value-prop.schema.json`.

## Quality checks

Before declaring done, verify:
- [ ] File is valid JSON
- [ ] `usp`, `valueLadder`, `benefitHierarchy` are all present (schema-required)
- [ ] `usp` is a single sentence ≤ 25 words / 50 Japanese chars suitable for headline use
- [ ] `valueLadder` has at least 3 entries, each with all three rungs (feature, benefit, outcome) populated
- [ ] Every `outcome` in the value ladder can be traced to a persona JTBD layer
- [ ] `benefitHierarchy.primary` is a single sentence (not a list)
- [ ] `positioning.alternativesConsidered` includes at least one non-direct alternative (e.g. "do nothing", "Excel", "agency")
- [ ] `elevator` reads aloud in under 40 seconds
- [ ] The USP is something competitors could NOT truthfully claim (vs. industry table stakes)

If any check fails, revise before reporting.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/value-prop.schema.json` — the schema this file MUST conform to
- `lp-workspace/00-brief.json` — input
- `lp-workspace/01-analysis/personas.json` — input (drives benefit selection)
- `lp-workspace/01-analysis/competitors.json` — input for differentiation check
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/lp-strategy-planner/SKILL.md` — immediate downstream consumer
- `skills/lp-information-architect/SKILL.md` — reads `benefitHierarchy` to order sections
- `skills/copywriting-generator/SKILL.md` — reads USP/UVP/valueLadder for hero and section copy
- `skills/objection-handler/SKILL.md` — reads `positioning.alternativesConsidered` to address "do nothing" / "Excel" objections explicitly
