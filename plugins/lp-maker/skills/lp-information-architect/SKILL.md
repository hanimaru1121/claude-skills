---
name: lp-information-architect
description: >
  This skill should be used when the user wants to design the section structure and scroll narrative of a landing page — what sections appear, in what order, what each one does, and where CTAs go. Triggers include "セクション構成", "design IA", "情報設計", "section order", "wireframe前の設計", "scroll narrative", "LPの構成を決めて", "どんなセクション", or when the orchestrator (`lp-maker`) reaches Tier 2 Step 2. It reads `02-strategy/strategy.json` plus `01-analysis/personas.json` and selects the right section pattern (Cold/Warm/Hot, B2B Lead Gen, High-Ticket etc.) from `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/lp-section-patterns.md`, producing `02-strategy/ia.json`. Make sure to use this skill BEFORE `copywriting-generator` runs — copy without an IA writes itself into the wrong shape. This skill also produces the structure that the orchestrator can present to the user for sign-off before copy is written.
---

# lp-information-architect

This skill decides the skeleton of the LP: which sections, in what order, with what role. It is the bridge between "what we want to say" (strategy) and "what we write" (copy). A clean IA gives `copywriting-generator` a target shape to fill, gives `wireframe-generator` a layout to compose, and gives the user a chance to sign off on the structure before any pixel or sentence is committed. A muddled IA means copy is written into sections that shouldn't exist or are in the wrong order — wasted work that compounds downstream.

## When to use this skill

Run this skill when:
- `lp-workspace/02-strategy/strategy.json` and `lp-workspace/01-analysis/personas.json` exist, and `02-strategy/ia.json` does not
- The orchestrator (`lp-maker`) calls Tier 2 Step 2
- The user says "セクション構成を作って" / "what sections should this LP have" / "let's design the IA"
- A previous IA needs revision (new section pattern needed because traffic source changed, or a section added/removed after user feedback)

Do NOT use this skill when:
- `strategy.json` is missing — halt and route to `lp-strategy-planner`
- The user only wants to tweak copy in an existing section (use `copywriting-generator`)
- The user wants visual layout details (that's `wireframe-generator` / `visual-mockup-designer`)

## Inputs

Required:
1. `lp-workspace/02-strategy/strategy.json` — pulls `narrative`, `targetCV`, `messageHierarchy`, `trafficAssumptions`. WHY: section selection depends on the story arc and how warm the traffic is.
2. `lp-workspace/01-analysis/personas.json` — pulls awareness stage, objections, buying considerations. WHY: each section must be justified by the persona's current mental state.

Optional:
- `lp-workspace/00-brief.json` — for `business.priceModel` (decides if pricing section makes sense), `constraints.regulatoryDomain` (decides if disclosures/guarantee sections need legal language hooks)
- `lp-workspace/01-analysis/competitors.json` — informs whether a comparison-table section is worth adding
- `lp-workspace/01-analysis/value-prop.json` — informs which benefit gets the hero spot

If `strategy.json` is missing, halt with a clear pointer to `lp-strategy-planner`. Do not invent sections from a thin brief.

## Process

### Step 1. Validate upstream and read inputs

Check `02-strategy/strategy.json` and `01-analysis/personas.json` exist. If either missing, halt:

```
情報設計には以下が必要です：
- lp-workspace/02-strategy/strategy.json [✓ または 不足 → lp-strategy-planner]
- lp-workspace/01-analysis/personas.json [✓ または 不足 → target-persona-builder]
```

If present, read both, plus `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/lp-section-patterns.md` (the section dictionary and the canonical patterns), plus `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/ia.schema.json`.

### Step 2. Select the base section pattern

From `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/lp-section-patterns.md`, pick the closest pattern to your context. Use this decision tree:

- `strategy.trafficAssumptions.intentLevel` is `unaware` or `problem-aware` AND `primarySource` is paid ads → **Cold Traffic pattern**
  - WHY: cold visitors need full Problem→Solution→Proof scaffolding; skipping straight to Pricing loses them.
- `intentLevel` is `solution-aware` AND traffic is SEO/SNS organic → **Warm Traffic pattern**
  - WHY: they already accept the problem; skipping Problem-Agitation respects their time.
- `intentLevel` is `most-aware` AND traffic is 指名検索/メルマガ → **Hot Traffic pattern**
  - WHY: they know you; long-form delays the CTA they came for.
- `brief.business.priceModel` is B2B and CV is lead gen (資料DL/問い合わせ/デモ依頼) → **B2B Lead Gen pattern**
  - WHY: B2B buyers need Case Study and Logo Cloud as institutional proof; founder story matters less than ROI evidence.
- `brief.business.priceModel` is high-ticket (¥100k+ B2C or enterprise) → **High-Ticket Sales pattern**
  - WHY: high price needs Founder Story (Liking), Methodology (Authority), Guarantee (Loss Aversion reversed) to justify the spend.

If two patterns tie, prefer the one that matches the persona's awareness stage. If none fit cleanly, document the hybrid you're constructing in `scrollNarrative` so future revisions know why.

### Step 3. Adapt the base pattern to this project

The base pattern is a starting point, not a template. Adapt:

- **Add sections** for objections the persona explicitly raises that the base pattern doesn't cover. WHY: an unaddressed objection becomes the bounce reason.
- **Remove sections** that don't serve this CV (e.g. don't include Pricing if the CV is "資料DL" and price is enterprise-quote). WHY: every section costs scroll attention; sections that don't move the visitor toward the CV are pure cost.
- **Reorder** if the narrative arc from `strategy.json` demands a different beat sequence. Example: a Founder Story in High-Ticket B2C may come after Problem (build empathy before solution) or after Pricing (de-risk the spend); pick based on which beat is the bigger barrier.
- **Decide on optional sections** based on signal:
  - Logo Cloud / Media Mention → include only if `value-prop.json` or `brief` cites real logos/press. Faking is illegal under 景表法 and brand-suicidal.
  - Comparison Table → include if `competitors.json` shows a clean win on a specific axis; skip if the comparison would be apples-to-oranges or invite legal risk (優良誤認).
  - Demo Video → include if a demo video exists OR can be commissioned within deadline; otherwise skip rather than mark as TODO.
  - Founder Story → include for High-Ticket, B2C trust-driven categories (健康/教育/転職); skip for utility B2B SaaS where it adds nothing.
  - Urgency / Scarcity → include only if the scarcity is REAL (true limited slots, real campaign end). Fake countdowns destroy trust.

### Step 4. Specify each section as a structured entry

For each section in the final ordered list, write an object matching `ia.schema.json`:

- `id` — kebab-case unique ID (`hero`, `problem-list`, `social-proof-logos`, `pricing-3-tier`). WHY: downstream skills reference sections by ID, so a stable, descriptive ID prevents downstream confusion.
- `type` — one of the enum values in `ia.schema.json`. Stick to the enum exactly; downstream code branches on it.
- `purpose` — one sentence stating what this section is supposed to make the visitor think/feel/do. NOT what it contains. WHY: a section without a purpose is dead weight.
- `order` — integer 1..N (top to bottom)
- `scrollDepth` — rough estimate from `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/lp-section-patterns.md` scroll table (`<25%`, `25-50%`, `50-75%`, `>75%`). WHY: this drives CTA placement decisions (any section past 75% scroll should have a CTA because most readers won't make it further).
- `buyingStageAddressed` — which of {`unaware`, `problem-aware`, `solution-aware`, `product-aware`, `most-aware`} this section moves the visitor through
- `objectionsAddressed` — array of objection strings (pulled from `personas.json.objections`) this section neutralizes. Sections that address no objections are usually skippable.
- `ctaPresent` — boolean
- `ctaType` — `primary` (the main CV button) / `secondary` (alternative path) / `soft` (micro-CV, e.g. download, share) / `none`

### Step 5. Write the scroll narrative

`scrollNarrative` is a paragraph (2–5 sentences) explaining how the sections together tell the strategic story. Example: "Heroで経営者の月末焦燥に刺さり、ProblemリストとCase Studyで『他社も同じだった』と安心させ、Featuresで解像度を上げ、Pricingで3段階アンカリングし、最終CTAで月20時間削減の試算ツールへ送る。"

WHY this matters: it forces you to verify the sections actually flow. If you can't write a coherent paragraph, the IA is incoherent.

### Step 6. Plan exit-intent

The `exitIntent` object is a sketch for `conversion-flow-designer` to refine later. Suggest one of:
- Soft CTA (download a checklist / save quote / email reminder)
- Discount or extended trial (only if business unit economics allow — confirm with brief)
- "ちょっと待って" objection counter (deploy the persona's biggest unaddressed worry)
- No exit-intent (for premium/B2B where popup hurts brand)

Pick based on persona — for executive B2B buyers, popups read as desperate; for consumer impulse purchases, they recover 5-15% of bounces.

### Step 7. Write `02-strategy/ia.json`

Construct the JSON conforming to `ia.schema.json`. Required: `sections` array. Recommended: `scrollNarrative`, `exitIntent`.

Back up any existing `ia.json` to `ia.json.backup` before overwriting.

Ensure `02-strategy/` directory exists.

### Step 8. Present the structure for sign-off

CRITICAL: produce a concise, human-readable summary of the section list that the orchestrator can show the user for approval BEFORE `copywriting-generator` runs. Format:

```
LP構成案：
1. Hero — [purpose] (CTA: primary)
2. Problem — [purpose]
3. Social Proof: Logos — [purpose]
4. Solution — [purpose] (CTA: secondary)
5. Features — [purpose]
...
[最終] CTA — [purpose] (CTA: primary)

スクロールの物語: [scrollNarrative]

この構成で進めますか？削除・追加・並び替えのご要望があれば教えてください。
```

WHY surface this here: changing the IA after copy is written wastes the copywriter's output. A 60-second user review now saves hours later.

### Step 9. Report back

Tell the user:
- File written: `lp-workspace/02-strategy/ia.json`
- Number of sections
- Pattern used (e.g. "Cold Traffic + High-Ticket hybrid")
- Whether the structure was confirmed
- Next step: `conversion-flow-designer` (for CTA-flow details) and `copywriting-generator` (for actual text)

## Output

**File written:** `lp-workspace/02-strategy/ia.json`

**Schema:** must validate against `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/ia.schema.json`.

## Quality checks

Before declaring done:
- [ ] File parses as valid JSON and validates against `ia.schema.json`
- [ ] Every section has all required fields: `id`, `type`, `purpose`, `order`
- [ ] `order` integers are 1..N with no gaps or duplicates
- [ ] `id` values are unique and kebab-case
- [ ] At least one section has `ctaType: "primary"` (otherwise the LP has no main CV path)
- [ ] No section past `scrollDepth: >75%` lacks a CTA (you'll lose anyone who scrolls that far without an action)
- [ ] Every section's `purpose` is a complete sentence stating intent (NOT a description of contents)
- [ ] `objectionsAddressed` strings exist in `personas.json.objections` (no inventing objections)
- [ ] `scrollNarrative` reads as a coherent story, not a list
- [ ] If pricing exists, the `priceModel` from brief supports showing prices (don't display prices for enterprise-quote)
- [ ] If `ia.json` existed before, `.backup` exists
- [ ] User confirmation step was offered (or skipped only on explicit orchestrator instruction)

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/ia.schema.json` — the contract
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/lp-section-patterns.md` — section dictionary + canonical patterns (Cold/Warm/Hot/B2B/High-Ticket) + scroll-depth table
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/lp-strategy-planner/SKILL.md` — upstream; reads its `strategy.json`
- `skills/conversion-flow-designer/SKILL.md` — immediate downstream; reads `ia.json` to design CTA flow
- `skills/copywriting-generator/SKILL.md` — downstream; writes copy section-by-section per this IA
- `skills/wireframe-generator/SKILL.md` — downstream; lays out the same sections visually
- `skills/objection-handler/SKILL.md` — downstream; expands the `objection-handling` section
