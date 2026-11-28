---
name: copywriting-generator
description: >
  This skill should be used when the user wants the actual text of every landing page section written — headlines, sub-headlines, body copy, bullet lists, CTA labels, FAQ entries — applying the right copywriting framework (PASONA, QUEST, AIDA, BAB, StoryBrand, PAS, 4U etc.) and psychology triggers (Cialdini's 7+) to each section based on buying stage and section type. Triggers include "コピーを書いて", "write LP copy", "ヘッドラインを作って", "headline options", "セクションのコピー", "PASONAで書いて", "リライトして", "コピーライティング", or when the orchestrator reaches Tier 2 Step 4. It writes `lp-workspace/02-strategy/copy.json` in the project's language. Make sure to use this skill whenever the IA is finalized and copy is missing or needs regeneration, and always offer 3–5 headline options for the user to choose from.
---

# copywriting-generator

This skill writes every word that appears on the landing page. It takes the strategic decisions made by `lp-strategy-planner` (narrative arc, message hierarchy), the structural decisions from `lp-information-architect` (which sections exist, what each is for), and the conversion-path decisions from `conversion-flow-designer` (what every CTA should communicate), and produces section-by-section copy with the right framework and psychology applied. The work here is NOT decoration — copy IS the LP from the visitor's perspective. Beautiful design with weak copy converts worse than ugly design with strong copy.

## When to use this skill

Run this skill when:
- `lp-workspace/02-strategy/ia.json` exists and signed off (otherwise you'll write into a structure that gets rearranged)
- `02-strategy/copy.json` does not exist or needs full/partial regeneration
- The orchestrator (`lp-maker`) calls Tier 2 Step 4
- The user says "コピーを書いて" / "write the copy" / "ヘッドラインを5案" / "ヒーローだけ書き直して" / "PASONAで再生成"

Do NOT use this skill when:
- IA is missing or not signed off — halt and route to `lp-information-architect`
- The user wants to design layout (that's `wireframe-generator`)
- The user wants meta tags / structured data only (that's `on-page-seo` / `schema-markup-generator`)

## Inputs

Required:
1. `lp-workspace/00-brief.json` — pulls `project.language`, `business.brandTone`, `constraints.regulatoryDomain` (controls forbidden phrasing). WHY: language and tone determine voice; regulatory domain determines what claims you can make.
2. `lp-workspace/01-analysis/personas.json` — pulls primary persona's pains, goals, language, awareness stage, objections. WHY: copy that doesn't sound like the persona's inner voice is invisible to them.
3. `lp-workspace/02-strategy/strategy.json` — pulls `narrative` (hook/promise/proof/ask), `messageHierarchy`, `targetCV`. WHY: copy must hit the narrative beats in order.
4. `lp-workspace/02-strategy/ia.json` — pulls section list, each section's `purpose`, `buyingStageAddressed`, `objectionsAddressed`. WHY: you write one section per IA entry, in IA order.
5. `lp-workspace/01-analysis/value-prop.json` — pulls USP, benefit hierarchy, proof inventory. WHY: claims you make must be backed by what value-prop says the business can deliver.

Optional (read if present):
- `lp-workspace/02-strategy/conversion-flow.json` — pulls `copyDirection` per CTA and form fields. If absent, fall back to generic CTA principles.
- `lp-workspace/02-strategy/objections.json` — pulls objection→counter map. If absent, derive from `personas.json.objections` directly.
- `lp-workspace/01-analysis/competitors.json` — informs comparison/competitive copy if a comparison section exists.

If any required file is missing, halt with a pointer to the upstream skill.

## Process

### Step 1. Validate upstream and load context

Halt with a clear message if any required file is missing. Otherwise read all inputs plus `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/copywriting-frameworks.md` (frameworks + psychology triggers + headline patterns + CTA patterns + forbidden practices + language-specific rules) and `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/copy.schema.json`.

### Step 2. Establish voice and language

From `brief.project.language` and `business.brandTone`:
- Set `language` in output (e.g. `"ja"` / `"en"`)
- Choose `voice`:
  - Japanese: です/ます調 vs である調 vs だ・る調 — pick ONE and never mix. WHY: tone-shift mid-page reads as amateur.
  - English: formal vs conversational vs punchy. Pick based on persona age and category.
  - Apply persona-matched vocabulary: B2B execs accept business jargon; consumer impulse buyers need plain language; teens/Gen-Z need rhythm and brevity.

State the voice decision explicitly in `copy.json.voice` so any later partial regeneration stays consistent.

### Step 3. Select the right framework per section

For each section, choose a framework. This is the highest-leverage decision in the skill. Use this reasoning:

- **Hero** — choose by traffic warmth + persona stage:
  - Cold + problem-aware persona → **PAS** or **BAB** (lead with pain) OR **PASONA** (Japanese B2C — works because modern PASONA replaced Agitation with Affinity, which fits Japanese restraint norms; brash agitation flops in JP markets)
  - Warm + solution-aware → **4U headline + benefit-led** (no need to re-establish pain)
  - Hot + most-aware → **specific outcome promise + CTA** (skip persuasion)
  - High-ticket B2B → **StoryBrand** (positions customer as hero, you as guide; high-ticket buyers reject brand-first messaging because they're already skeptical)
- **Problem / Pain Agitation** — **PAS** or **PASONA**'s P+A beats. Use list-of-pains or 1-day-in-the-life narrative. AVOID over-agitation in Japanese markets; modern consumers reject fear-mongering and trust is the bigger lever.
- **Solution** — **PASONA**'s S beat or **BAB**'s Bridge. Lead with the concept, NOT the product name (per `lp-section-patterns.md`'s guidance: stating philosophy before naming the product increases acceptance).
- **Benefits** — translate features → benefits → outcomes. Use the specificity trigger: "30分短縮" beats "時間短縮"; "28日で3.2kg減" beats "1ヶ月で3kg減".
- **Features** — bullet-driven, plain description. The persuasion is done; this is for the considered-decision visitor verifying claims.
- **Social Proof / Testimonials** — use **specificity + authority** triggers; include name, photo, affiliation, before/after numbers. Quote in the customer's actual voice (not marketing-polished).
- **Case Study** — challenge → action → result with NUMBERS, plus a one-sentence pull quote. **Story** trigger.
- **Pricing** — use **anchoring** (show high-tier first or strike-through original price). Three-plan layouts default to recommending the middle (decoy effect). Match `conversion-flow.json` for whether pricing is shown or replaced by email-for-pricing.
- **FAQ** — short questions in the persona's actual phrasing; answers ≤3 sentences. WHY: long FAQ answers reintroduce doubt. Per `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/copywriting-frameworks.md`, FAQ is also LLMO/AEO surface — structure for schema.org FAQPage.
- **Objection Handling** — defer to `objection-handler` skill if `objections.json` exists; otherwise generate inline from `personas.json.objections` and counter each with **reciprocity** (offer something) or **authority** (cite proof).
- **Guarantee** — direct, specific, time-bound. "30日全額返金保証" not "ご満足いただけなければ".
- **Urgency / Scarcity** — only if the scarcity is REAL (true campaign end, true limited stock). Fake urgency violates 景表法 in Japan and destroys trust everywhere.
- **About / Founder Story** — **StoryBrand** customer-as-hero OR classic founder arc (きっかけ→挑戦→失敗→気づき→現在). Triggers **Liking** + **Story**.
- **CTA sections** — apply `conversion-flow.json.primaryCTAs[].copyDirection` for each CTA. Reference `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/copywriting-frameworks.md` CTA文言パターン.

State the chosen framework in `copy.json.sections[].framework` so a human reviewer (or the next agent) can audit the choice.

### Step 4. Apply psychology triggers — but never stack more than 3 per section

For each section, list the triggers you intend to apply in `psychologyTrigger[]`. Use only the ten in the schema enum: `scarcity`, `social-proof`, `authority`, `reciprocity`, `commitment`, `liking`, `loss-aversion`, `anchoring`, `story`, `specificity`.

WHY cap at 3: overstuffed pages read as desperate. Three deployed cleanly beats six gestured-at.

Selection heuristics:
- Cold-traffic B2C high-ticket → `story` + `social-proof` + `loss-aversion`
- Warm-traffic SaaS → `specificity` + `authority` + `commitment` (microCV)
- Hot-traffic 指名検索 → `specificity` + `scarcity` (only if real)
- Regulated (medical, financial) → `authority` + `specificity` + `reciprocity`; AVOID `scarcity`/`loss-aversion` framing that 薬機法 or financial regs might flag.

WHY name triggers explicitly: it forces honest reasoning ("I claimed scarcity in this section — is the scarcity real?") and lets `legal-compliance-checker` audit later.

### Step 5. Generate 3–5 headline options for the user to choose

For the Hero headline AND for any section where a strong headline is decisive (Pricing, Founder Story, Objection Handling), produce 3–5 alternatives.

Use distinct patterns from `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/copywriting-frameworks.md` (How-to / List / Question / Command / Either-Or / Secret / Story / Negate-then-Affirm). WHY varied patterns: gives the user genuine choice rather than 5 versions of the same idea.

Verify each against **4U**: Urgent / Unique / Useful / Ultra-specific. Headlines that hit 3+ U's are usually the keepers.

Store these in `content.headlineOptions` or similar — the schema allows extra fields in `content`. The chosen `headline` field can be the top recommendation; the rest is offered to the user for selection.

### Step 6. Write the actual section content

For each `ia.json` section, populate `content` with the fields appropriate to its type:

- `hero`: `headline`, `subheadline`, `ctaPrimary`, `ctaSecondary`, optional `bullets` (3 micro-claims), optional `trustBadges` array
- `problem`: `headline`, `body` or `bullets` (typical pains as list)
- `solution`: `headline`, `subheadline`, `body`
- `benefits`: `headline`, `items` (array of `{title, description, icon?}`)
- `features`: `headline`, `items` (array of `{title, description}`)
- `social-proof`: `headline`, `items` (array of testimonials with `quote`, `name`, `affiliation`, `metric?`)
- `testimonials`: same as above with longer quotes
- `case-study`: `headline`, `items` (each: `customerName`, `challenge`, `action`, `result`, `quote`)
- `pricing`: `headline`, `items` (each plan: `name`, `price`, `period`, `features[]`, `recommended?`, `cta`)
- `faq`: `headline`, `items` (each: `question`, `answer`) — keep answers ≤3 sentences for AEO
- `objection-handling`: `headline`, `items` (each: `objection`, `counter`)
- `cta`: `headline`, `subheadline`, `ctaPrimary`, optional `ctaSecondary`, optional micro-copy bullets
- `guarantee`: `headline`, `body` with explicit terms (期間, 条件, 例外)
- `urgency`: `headline`, `body` — only if scarcity is real
- `founder-story`: `headline`, `body` (3–6 paragraphs), optional pull-quote
- `process`: `headline`, `items` (each step: `number`, `title`, `description`)
- `comparison`: `headline`, `items` (table rows — be careful of 景表法 if naming competitors)
- `footer`: legal links (`プライバシーポリシー`, `特商法`), company info, contact

For each section, also fill `framework` and `psychologyTrigger`.

### Step 7. Enforce the don'ts from `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/copywriting-frameworks.md`

Before finalizing each section, scan for:
- Over-agitation (Japanese market — fear-only copy hurts trust)
- Unexplained jargon (write to a smart non-expert)
- Abstract benefits ("快適な生活" → make it "朝の準備が10分短縮")
- "We"-subject overload (rewrite to "あなた"-subject)
- Hyperbole or unverifiable claims (regulatory + brand risk)
- Tone inconsistency (re-verify です/ます vs である vs だ・る uniformly)

If a regulatory domain in the brief includes 薬機法 / 景表法 / 医療広告 / 金融商品取引法, additionally scan for:
- Disease/effectiveness claims without disclaimer
- "最高/世界一/業界No.1" without dated source
- Price/benefit comparisons that risk 優良誤認/有利誤認

Flag any flagged copy to the user before finalizing — `legal-compliance-checker` will do a thorough pass later, but catching obvious issues here saves rework.

### Step 8. Mobile readability check

For Japanese projects, simulate mobile (~320px) line breaks:
- Headlines should fit 1–2 lines on phone
- Body paragraphs ≤3 lines per paragraph on phone
- Bullet items short enough for a glance
- CTA button labels ≤12 Japanese characters

WHY this matters here, not later: if copy is too long, the writer must rewrite. Catching this in copy stage avoids ping-ponging with the designer.

### Step 9. Write `02-strategy/copy.json`

Construct the JSON conforming to `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/copy.schema.json`. Required: `language`, `sections`. Each section requires `id`, `type`, `content`. SHOULD include `framework` and `psychologyTrigger`.

Maintain section IDs that match `ia.json.sections[].id` exactly. WHY: downstream skills join on ID.

Back up any existing `copy.json` to `.backup`.

### Step 10. Report back

Tell the user:
- File written: `lp-workspace/02-strategy/copy.json`
- Voice + language chosen
- For each section: framework used + triggers applied (compact list)
- Headline options for Hero (and any other section with multiple options) — surfaced for user choice
- Any flags raised (regulatory concerns, claims that need substantiation, tone choices)
- Recommended next step: user reviews/picks headlines → `objection-handler` (to expand objection section) → Tier 3 Design

## Output

**File written:** `lp-workspace/02-strategy/copy.json`

**Schema:** must validate against `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/copy.schema.json`.

## Quality checks

Before declaring done:
- [ ] File parses as valid JSON and validates against `copy.schema.json`
- [ ] `language` matches `brief.project.language`
- [ ] `voice` is set and used consistently across all sections (one tone style only)
- [ ] Every section ID in `copy.json` matches a section ID in `ia.json` (no orphans)
- [ ] Every section has `framework` and at least one entry in `psychologyTrigger`
- [ ] No section has more than 3 `psychologyTrigger` entries (avoid stuffing)
- [ ] Hero section (and any other decisive section) has 3–5 alternative headlines presented to the user
- [ ] All claims are supported by `value-prop.json` proof inventory (no invented stats or testimonials)
- [ ] No forbidden phrasing per `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/copywriting-frameworks.md` 禁忌 section
- [ ] CTA labels follow `conversion-flow.json` `copyDirection`; mobile CTA labels ≤12 Japanese chars / ≤6 English words
- [ ] If `regulatoryDomain` is set, no obvious 薬機法/景表法 trigger phrases remain unflagged
- [ ] FAQ answers ≤3 sentences each (AEO-friendly)
- [ ] If `copy.json` existed before, `.backup` exists

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/copywriting-frameworks.md` — frameworks, psychology triggers, headline patterns, CTA文言, language rules, 禁忌
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/lp-section-patterns.md` — section role definitions (use to confirm section purposes)
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/copy.schema.json` — the contract this file must validate against
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/lp-strategy-planner/SKILL.md` — upstream; provides `narrative` + `messageHierarchy`
- `skills/lp-information-architect/SKILL.md` — upstream; provides section list to fill
- `skills/conversion-flow-designer/SKILL.md` — upstream; provides `copyDirection` per CTA
- `skills/objection-handler/SKILL.md` — co-running; expands objection-handling section
- `skills/legal-compliance-checker/SKILL.md` — downstream; audits final copy against 景表法/薬機法/特商法
- `skills/visual-mockup-designer/SKILL.md` — downstream; visualizes the copy in real layout
