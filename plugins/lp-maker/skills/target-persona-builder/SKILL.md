---
name: target-persona-builder
description: >
  This skill should be used when the user needs detailed buyer personas built from the brief — including demographics, psychographics, Jobs-To-Be-Done (functional/emotional/social), Eugene Schwartz's 5-stage buying awareness (unaware/problem-aware/solution-aware/product-aware/most-aware), objections, and triggers. Trigger when the user says "ペルソナ作って", "ターゲット設計", "build personas", "JTBDを定義", "誰向けのLPか整理", or whenever `lp-workspace/00-brief.json` exists and `lp-workspace/01-analysis/personas.json` does not. Make sure to use this skill whenever the brief is finalized — copywriting, value-prop design, IA, conversion-flow, and objection-handler skills ALL require this file and produce inferior output without it.
---

# target-persona-builder

This skill converts the brief's target description into 1–3 fully-fleshed personas that conform to `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/persona.schema.json`. The output drives nearly every downstream skill: copywriting picks emotional triggers from persona psychographics, objection-handler builds rebuttals from `objections`, IA orders sections to match `buyingStage`, value-prop selects benefit hierarchy based on JTBD. A weak persona file produces generic copy that converts poorly. The Eugene Schwartz 5-stage awareness model is central — it determines how much you must explain vs. how directly you can sell.

## When to use this skill

Run this skill when:
- `lp-workspace/00-brief.json` exists with at least `target.primaryPersona` filled
- The user explicitly asks for persona work
- The orchestrator reaches the analysis tier

Do NOT use this skill when:
- `00-brief.json` is missing (run `lp-brief-intake` first)
- A complete `personas.json` already exists and the user only wants to edit one field (edit directly)

## Inputs

Required:
- `lp-workspace/00-brief.json` — read `target.*`, `business.*`, `goal.primaryCV`

Optional but valuable:
- `lp-workspace/01-analysis/competitors.json` — to understand which audience segments competitors are targeting (so you can decide whether to align or counter-position)

If `00-brief.json` is missing, STOP and tell the user.

## Process

### Step 1. Load and parse the schema

Read `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/persona.schema.json`. Note the REQUIRED fields per persona:
- `id`, `name`, `role`, `demographics`, `psychographics`, `jtbd`, `buyingStage`, `objections`

And the buyingStage enum: `unaware | problem-aware | solution-aware | product-aware | most-aware`. WHY this matters: each stage demands a different copy strategy — `unaware` needs to surface the problem first; `most-aware` needs only price/offer details. Misclassifying the stage leads downstream copywriting to either over-explain or under-sell.

### Step 2. Decide how many personas to build

Default: **1 primary persona**. Add a secondary if the brief clearly mentions a second distinct segment (e.g. "B2B and B2C", "経営者と現場担当の両方"). Add a tertiary only if there is a third unambiguous segment.

WHY not more: LPs convert best when laser-focused on one persona. Building 5 personas signals confusion. If the user insists on more, comply but warn that the LP may need separate variants.

### Step 3. For each persona, build the full object

#### 3a. Identity (id, name, role)
- `id`: "primary" | "secondary" | "tertiary"
- `name`: a believable full name matching `project.language` and `target.demographics`. WHY a real name: forces specificity. "30代女性" is abstract; "佐藤美咲、32歳、都内在住のワーママ" is concrete enough for copywriters to write to.
- `role`: their professional or life role (e.g. "中堅企業の経営企画マネージャー", "未就学児を持つ共働き母親")

#### 3b. Demographics
Populate ALL applicable fields:
- `ageRange` ("28–38")
- `gender`
- `income` ("年収500–800万円")
- `location` ("首都圏在住")
- `familyStatus`

Pull from `brief.target.demographics` when given. When not given, INFER reasonable defaults based on `business.productOrService` and `target.primaryPersona`, and explicitly mark inferences in a per-persona `notes.assumptions` array so the user can correct them.

#### 3c. Psychographics
Populate:
- `values` — what they care about deeply ("家族との時間", "professional growth")
- `frustrations` — what currently irritates them, often the inverse of values
- `aspirations` — what they want to become / achieve
- `informationSources` — where they go for trusted information (X, YouTube channels, industry publications, peers, etc.)

WHY informationSources matters: feeds `seo-keyword-researcher` (which terms they search) AND copywriting (which references to drop for credibility).

#### 3d. Jobs To Be Done (Clayton Christensen framework)
Populate all three:
- `functionalJob` — the practical task they hire the product for ("顧客のサポート問い合わせを24時間さばきたい")
- `emotionalJob` — how they want to FEEL ("夜中に対応できないことの罪悪感を消したい")
- `socialJob` — how they want to be PERCEIVED ("先進的な経営者として見られたい")

WHY all three: the functional job sets the feature emphasis; the emotional job sets the tone of voice; the social job often drives the share/talk behaviors. Copywriting-generator uses all three layers to construct multi-register copy.

#### 3e. Buying stage (Eugene Schwartz's 5 stages)
Pick exactly one from the enum. Definitions:
- `unaware` — does not know the problem exists. Copy must educate from zero.
- `problem-aware` — feels the pain but doesn't know solutions exist. Copy must name the problem precisely, then introduce the category.
- `solution-aware` — knows solutions like yours exist but doesn't know YOU. Copy must position against alternatives.
- `product-aware` — knows your product and competitors; comparing. Copy must differentiate with proof.
- `most-aware` — ready to buy; just needs offer/details. Copy can skip narrative and go straight to price/CTA.

Inference rules:
- If `brief.constraints.competitors` is non-empty AND `goal.trafficSource` includes "リスティング/Google Ads/SEO compete keywords" → likely `product-aware`
- If `goal.trafficSource` is "コールドメール" or "テレアポフォロー" → likely `problem-aware` or `unaware`
- If `goal.trafficSource` is "ブランド検索" / "リピーター" / "紹介" → likely `most-aware`
- If unclear, default to `solution-aware` (most common) and FLAG this assumption in `notes.assumptions`

#### 3f. Objections
List 4–8 specific objections this persona will raise BEFORE clicking the CTA. Be concrete:
- Bad: "高い"
- Good: "月額3万円は同等サービスより20%高く感じる。費用対効果が読めない"

Source objections from:
- The brief's `target.painPoints` (inverse — "if we solve X, they'll worry about Y")
- Competitor analysis (what competitors had to address)
- Industry common objections (security for SaaS, ROI for B2B, taste/effectiveness for consumer, time-commitment for services)

WHY granularity matters: `objection-handler` (Tier 2) will generate a section for each objection. Vague objections produce vague rebuttals.

#### 3g. Triggers
List the events/moments that move them from passive to active (ready to act):
- Time-based ("期末予算消化前", "子供の入学前")
- Event-based ("既存ベンダーから値上げ通知", "上司から指示")
- Emotional ("同僚の成功事例を聞いた")

WHY: feeds `conversion-flow-designer` for offer timing and `ab-test-planner` for trigger-based variants.

### Step 4. Validate persona quality

For each persona, self-check:
- Does this person feel real enough to write a 1000-word email to?
- Are the objections specific to THIS product/industry, or generic?
- Is the buyingStage assignment justified by the brief's traffic source?
- Do JTBD layers feel distinct, not three rephrases of the same thing?

If any check fails, revise BEFORE writing.

### Step 5. Write the file

Write `lp-workspace/01-analysis/personas.json`. Back up existing if present.

Structure:
```
{
  "generatedAt": "...",
  "personas": [
    { ...persona1... },
    { ...persona2... }
  ],
  "primaryPersonaId": "primary",
  "notes": {
    "assumptions": ["..."],          // top-level assumptions across personas
    "sourcesUsed": ["brief.target.primaryPersona", "competitors.json insights"]
  }
}
```

Ensure the `personas` array conforms to `persona.schema.json` — the top-level wrapper (`generatedAt`, `primaryPersonaId`, `notes`) is additive and acceptable.

### Step 6. Report back

Tell the user:
- How many personas were built and their names
- The buyingStage assignment for the primary persona with one-sentence justification
- File path written
- Any inferred values the user should sanity-check (from `notes.assumptions`)
- Suggest next: `value-proposition-designer`

## Output

**File written:** `lp-workspace/01-analysis/personas.json`

**Schema:** must conform to `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/persona.schema.json` (the `personas` array).

## Quality checks

Before declaring done, verify:
- [ ] File is valid JSON
- [ ] At least one persona exists
- [ ] Each persona has ALL required fields per schema: `id, name, role, demographics, psychographics, jtbd, buyingStage, objections`
- [ ] `buyingStage` is one of the 5 enum values
- [ ] Each persona has at least 4 objections
- [ ] `jtbd` has all three of `functionalJob`, `emotionalJob`, `socialJob` filled with distinct content
- [ ] Names look real for the target language/region
- [ ] Inferences are flagged in `notes.assumptions`
- [ ] Persona is specific enough that two different copywriters would produce broadly aligned copy

If any check fails, revise before reporting.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/persona.schema.json` — the schema this file MUST conform to
- `lp-workspace/00-brief.json` — primary input
- `lp-workspace/01-analysis/competitors.json` — optional input for competitive positioning
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/value-proposition-designer/SKILL.md` — immediate downstream consumer
- `skills/copywriting-generator/SKILL.md` — reads JTBD layers for multi-register copy
- `skills/objection-handler/SKILL.md` — reads `objections[]` to generate rebuttal sections
- `skills/lp-information-architect/SKILL.md` — reads `buyingStage` to order sections
- `skills/seo-keyword-researcher/SKILL.md` — reads `psychographics.informationSources` and `jtbd.functionalJob` to seed keywords
