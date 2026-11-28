---
name: objection-handler
description: >
  This skill should be used when the user wants to systematically counter the buying objections of the primary persona on the landing page — designing the objection-handling section content, FAQ items, guarantee language, social proof deployment, and trust badges that neutralize each major objection. Triggers include "反論処理", "objection handling", "FAQ設計", "購買障壁", "保証文言", "guarantee copy", "信頼バッジ", "objection map", "懸念対応", or when the orchestrator reaches Tier 2 Step 5. It reads `01-analysis/personas.json` (objections array), and outputs a map of objection→counter-strategy at `lp-workspace/02-strategy/objections.json` and updates the `objection-handling` and `faq` sections in `02-strategy/copy.json`. Make sure to use this skill whenever the persona's objections are documented but no objection counter-map exists, or before the final copy review so the LP doesn't leave a major buying barrier unaddressed.
---

# objection-handler

This skill turns the persona's documented objections into structured countermeasures spread across the landing page. Every major objection that the persona thinks but the LP doesn't answer becomes the bounce reason. This skill walks each objection and assigns it a specific counter — a dedicated paragraph, an FAQ item, a guarantee clause, a piece of social proof, a trust badge — so that by the time the visitor reaches the final CTA, no significant unanswered worry remains. The output map also becomes the audit trail for why each section earns its scroll space.

## When to use this skill

Run this skill when:
- `lp-workspace/01-analysis/personas.json` exists with a populated `objections` array
- `lp-workspace/02-strategy/copy.json` exists (so the `objection-handling` and `faq` sections can be updated in place) — OR is about to be generated (this skill can run before `copywriting-generator` and inform it)
- `lp-workspace/02-strategy/objections.json` does not exist or needs refresh
- The orchestrator (`lp-maker`) calls Tier 2 Step 5
- The user says "反論処理を設計して" / "objection handling needs work" / "FAQに何を入れる" / "懸念をどう対応する"

Do NOT use this skill when:
- `personas.json` has no objections recorded — halt and route to `target-persona-builder` to populate first
- The user wants generic FAQ unrelated to objections (use `aeo-faq-generator` instead, which optimizes for AI answer engines)

## Inputs

Required:
1. `lp-workspace/01-analysis/personas.json` — pulls `objections[]`, `painPoints[]`, `goals[]`, `decisionDrivers[]` (if present). WHY: counter must be calibrated to the specific persona's mental model, not generic objections.

Optional (read if present):
2. `lp-workspace/02-strategy/copy.json` — if present, updates objection-handling and FAQ sections in place; if absent, produces a spec for `copywriting-generator` to consume.
3. `lp-workspace/02-strategy/ia.json` — confirms which sections exist (objection-handling, guarantee, FAQ, social-proof) so counters can be routed to actual sections.
4. `lp-workspace/01-analysis/value-prop.json` — pulls proof inventory (case studies, statistics, certifications) for the social-proof counter type.
5. `lp-workspace/00-brief.json` — pulls `constraints.regulatoryDomain` and `business.priceModel` to validate guarantee language is legally permissible.
6. `lp-workspace/02-strategy/strategy.json` — pulls `targetCV` and persona awareness level; informs counter aggressiveness (cold-traffic objections need stronger countermeasures than warm).

If `personas.json` is missing or has empty `objections`, halt:

```
反論処理にはペルソナのobjections配列が必要です。
- lp-workspace/01-analysis/personas.json [✓ または 不足 or 空 → target-persona-builder]
```

## Process

### Step 1. Validate upstream and gather objections

Read `personas.json` and extract all `objections`. If multiple personas exist, prioritize the primary persona's objections; include secondary persona objections in a separate group flagged for lower priority.

Read other available inputs (copy.json, ia.json, value-prop.json, brief.json, strategy.json) — each one tightens the counter strategy.

### Step 2. Categorize each objection by type

Common categories (use these as tags on each objection):

- **Price** — "高すぎる", "もっと安いものでいい", "今は予算がない"
- **Trust** — "本当に効果ある？", "怪しい", "聞いたことない会社"
- **Fit** — "うちのケースには合わない", "業界が違う", "規模が違う"
- **Effort** — "導入が大変そう", "覚えるのが面倒", "今のままで困っていない"
- **Risk** — "失敗したらどうしよう", "解約できる？", "返金は？"
- **Timing** — "今じゃない", "もうちょっと考える", "他社も見たい"
- **Authority** — "決裁者じゃない", "社内承認が要る", "妻/夫に相談"

WHY categorize: each category has a canonical counter type (price → anchoring + guarantee; trust → social-proof + authority; timing → scarcity + loss-aversion). Categorizing speeds correct counter selection.

### Step 3. For each objection, assign 2–3 counter tactics across surfaces

For each objection, list the counters that will neutralize it AND where each lives on the LP. Multiple counters across multiple surfaces beats one big counter in one section — exposure repetition wins.

Counter tactic palette:

- **Dedicated section content** — paragraph in `objection-handling` or `solution` section that directly addresses the worry by name
- **FAQ item** — short Q&A in the FAQ section, written in the persona's actual phrasing
- **Guarantee language** — risk reversal in the `guarantee` section (期間, 条件, 例外 must be explicit)
- **Social proof deployment** — pick a specific testimonial/case-study/stat from `value-prop.json` that DIRECTLY refutes this objection (a same-industry case study refutes "fit"; a security audit refutes "trust"; a small-company case study refutes "we're too small")
- **Trust badges** — security icons, certifications, press logos, partnership marks, customer count, founding year, awards. List which badges go where.
- **Microcopy** — inline "クレカ不要", "1分でわかる", "解約はいつでも" beside CTAs to preempt last-mile worries
- **Inline addressing** — a one-liner in the Hero or Benefits section that names the worry ("無理な勧誘はしません")

Counter selection by category (default, adjust to context):
- Price → Anchoring (show higher value first) + Guarantee (refund/trial) + Pricing transparency
- Trust → Authority (credentials) + Social proof (third-party numbers/logos) + Founder story
- Fit → Case study from same vertical/size + FAQ "we work with X-type companies" + Process section showing customization
- Effort → Process/How-It-Works section + Onboarding support guarantee + 90-second demo video
- Risk → Guarantee + Trial + Specific examples of recoverable situations
- Timing → Real scarcity (if applicable) + Loss-aversion framing ("毎月遅れるごとに失う¥X") + Reciprocity offer (free assessment)
- Authority → Asset to share internally (PDF, ROI calculator output, "boss-friendly" comparison sheet)

WHY assign 2–3 counters per objection: 1 counter is often missed; 4+ produces redundant copy. Two to three counters distributed across surfaces hit the visitor multiple times without feeling repetitive.

### Step 4. Validate guarantee language against regulations

If counters use guarantee language and `brief.constraints.regulatoryDomain` includes 景表法 / 特商法 / 薬機法 / 金融商品取引法:

- 返金保証 must specify 期間 / 条件 / 適用除外 explicitly (特商法 disclosure requirement)
- 「全額返金」「100%効果」 require substantiation under 景表法
- 「効果」「治る」「改善」 claims in 薬機法 regulated categories are restricted — escalate to user, do NOT write guarantee copy with banned language

Flag any risky guarantee phrasing for the user before finalizing. `legal-compliance-checker` will do a thorough pass later, but catching obvious issues here prevents rework.

### Step 5. Decide which counters live in dedicated sections vs FAQ vs inline

Rule of thumb:
- **Top 3–5 objections** (by frequency or severity) → dedicated treatment in `objection-handling` section, with named worry + 2–3 sentence counter
- **Mid-tier objections (next 5–10)** → FAQ entries, ≤3 sentence answers
- **Low-tier (the rest)** → inline microcopy, trust badges, footer disclosures

This prevents the page from becoming a wall of objections. Save the explicit, named-worry treatment for the things that actually matter.

### Step 6. Write `02-strategy/objections.json`

Construct the JSON with this shape:

```json
{
  "objections": [
    {
      "id": "obj-price-too-high",
      "objection": "30万円は高すぎる",
      "category": "price",
      "severity": "high",
      "counters": [
        {
          "tactic": "anchoring",
          "surface": "pricing-section",
          "spec": "競合の料金帯（50-80万）と比較して位置づけ"
        },
        {
          "tactic": "guarantee",
          "surface": "guarantee-section",
          "spec": "30日全額返金保証、条件: 初回利用後7日以内に申告、適用除外: 著作物の改変後"
        },
        {
          "tactic": "social-proof",
          "surface": "case-study-section",
          "spec": "中小企業の事例X社：導入3ヶ月で投資回収"
        }
      ]
    }
  ],
  "trustBadges": [
    {"type": "security-cert", "label": "ISMS認証", "placement": "footer + near primary CTA"},
    {"type": "press-logo", "label": "日経新聞掲載", "placement": "social-proof section"}
  ],
  "guaranteeStatement": {
    "headline": "30日全額返金保証",
    "body": "...",
    "conditions": ["...", "..."],
    "exceptions": ["..."]
  }
}
```

Ensure `02-strategy/` directory exists. Back up any existing `objections.json` to `.backup`.

### Step 7. Update `copy.json` (if present)

If `02-strategy/copy.json` exists:

1. Read it (with `.backup` precaution — save backup before edit)
2. Find the `objection-handling` section. Replace or populate its `content.items` with one entry per top objection: `{objection, counter}`. Assign `psychologyTrigger` per counter type (e.g. `reciprocity` for offer-based counter, `authority` for credential-based).
3. Find the `faq` section. Add or merge FAQ items derived from mid-tier objections.
4. Find the `guarantee` section (if present). Replace `content.body` with the guarantee statement from `objections.json` — ensure 期間/条件/例外 are all spelled out.
5. Add microcopy spec to relevant CTA sections (the writer of `copywriting-generator` may not have anticipated all of these).

If `copy.json` doesn't exist yet, skip this step — `copywriting-generator` will read `objections.json` when it runs and incorporate the counters directly.

WHY back up first: editing copy in place is destructive; the user must be able to compare pre/post.

### Step 8. Report back

Tell the user:
- File written: `lp-workspace/02-strategy/objections.json`
- Whether `copy.json` was updated in place (and that `.backup` exists)
- Count of objections handled by category
- Top 3 objections + their primary counter (one-line each)
- Any flagged guarantee phrases (regulatory concerns)
- Recommended next step: review the objection map → `copywriting-generator` (if not yet run) OR proceed to Tier 3 Design

## Output

**Primary file written:** `lp-workspace/02-strategy/objections.json`

**Secondary update (if copy.json exists):** `lp-workspace/02-strategy/copy.json` — `objection-handling`, `faq`, `guarantee` sections updated.

The JSON shape for `objections.json` (no strict schema yet) MUST include:
- `objections[]` with each entry having `id`, `objection`, `category`, `severity`, `counters[]`
- Each `counters[]` entry MUST have `tactic`, `surface`, `spec`
- `trustBadges[]` array
- `guaranteeStatement` object with `headline`, `body`, `conditions`, `exceptions`

## Quality checks

Before declaring done:
- [ ] Every objection in `personas.json.objections` (primary persona) appears in `objections.json.objections[]` OR is explicitly noted as deferred-to-FAQ
- [ ] Every objection has at least 2 counters across different surfaces
- [ ] Every counter's `surface` references a section that actually exists in `ia.json` (no orphan surfaces)
- [ ] Top 3–5 objections (by severity) have dedicated treatment, not just FAQ entries
- [ ] If guarantee language is used, 期間 / 条件 / 例外 are all explicit
- [ ] If `regulatoryDomain` restricts guarantee/effect claims, no banned phrasing remains unflagged
- [ ] Social-proof counters reference real items from `value-prop.json` (not invented)
- [ ] Trust badges referenced are real and authorized for display
- [ ] If `copy.json` was updated, the in-place edits maintain section IDs and the `.backup` exists
- [ ] If `objections.json` existed before, `.backup` exists

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/copywriting-frameworks.md` — psychology triggers used by each counter tactic
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/lp-section-patterns.md` — section roles for `objection-handling`, `faq`, `guarantee`, `trust-badges`
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/target-persona-builder/SKILL.md` — upstream; produces the `objections[]` this skill counters
- `skills/value-proposition-designer/SKILL.md` — upstream; provides the proof inventory used in social-proof counters
- `skills/copywriting-generator/SKILL.md` — peer; reads `objections.json` for the objection-handling section copy OR is updated in place by this skill
- `skills/lp-information-architect/SKILL.md` — peer; provides the section list this skill routes counters into
- `skills/legal-compliance-checker/SKILL.md` — downstream; audits guarantee/claim language against 景表法/特商法/薬機法
- `skills/aeo-faq-generator/SKILL.md` — downstream; can further expand FAQ for AI answer engines based on this skill's FAQ entries
