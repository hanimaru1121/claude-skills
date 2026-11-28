---
name: conversion-flow-designer
description: >
  This skill should be used when the user wants to design the CTA placement and conversion flow of a landing page — where every CTA lives, how micro-conversions chain into the primary CV, where the sticky bar sits, what exit-intent shows, how long the form should be. Triggers include "CTA設計", "design conversion flow", "コンバージョン導線", "CTA placement", "マイクロCV", "exit-intent", "sticky bar", "フォーム最適化", "form length", or when the orchestrator reaches Tier 2 Step 3. It reads `02-strategy/ia.json` and `02-strategy/strategy.json` and produces `02-strategy/conversion-flow.json`. Make sure to use this skill whenever IA exists but no conversion-flow plan is on disk yet, so `copywriting-generator` knows what CTA copy to write per section and `form-builder` knows what fields to render.
---

# conversion-flow-designer

This skill turns the IA's abstract "this section has a CTA" into concrete decisions: which CTA is the primary path, which sections offer a micro-CV alternative, what the sticky bar says on mobile, what exit-intent shows, and how many form fields you can ask for without killing conversion. These choices are where conversion rate is actually won or lost — a beautiful LP with a 12-field form converts worse than an ugly LP with a 1-field email capture. Get this right and `copywriting-generator` can write CTA copy with confidence; `form-builder` can implement fields without re-decisions; `ab-test-planner` knows what to test first.

## When to use this skill

Run this skill when:
- `lp-workspace/02-strategy/ia.json` and `02-strategy/strategy.json` both exist
- `02-strategy/conversion-flow.json` does not exist yet (or needs revision)
- The orchestrator (`lp-maker`) calls Tier 2 Step 3
- The user says "CTAの並びを決めて" / "design the conversion path" / "フォームを何項目にすべき" / "exit-intentどうする"

Do NOT use this skill when:
- IA is missing — halt and route to `lp-information-architect`
- The user wants to write the actual button text (that's `copywriting-generator`)
- The user wants to implement the form HTML (that's `form-builder`)

## Inputs

Required:
1. `lp-workspace/02-strategy/ia.json` — pulls section list, scroll depths, `ctaPresent`, `ctaType` per section. WHY: CTA placement is layered on top of section structure.
2. `lp-workspace/02-strategy/strategy.json` — pulls `targetCV.primary`, `targetCV.secondary`, `targetCV.microCV`, `trafficAssumptions`. WHY: friction tolerance and form length scale with traffic warmth.

Optional:
- `lp-workspace/01-analysis/personas.json` — pulls device usage, decision style (impulse vs deliberate), objections. WHY: a B2B buyer tolerates a 5-field form; a TikTok-traffic impulse buyer churns at 2 fields.
- `lp-workspace/00-brief.json` — pulls `constraints.regulatoryDomain` (個人情報保護法 affects what fields you can ask for; consent text is required), `business.priceModel` (high-ticket can afford longer forms because each lead is worth more)

If `ia.json` is missing, halt and route to `lp-information-architect`.

## Process

### Step 1. Validate upstream and read inputs

Halt if any required file is missing:

```
コンバージョン導線設計には以下が必要です：
- lp-workspace/02-strategy/ia.json [✓ または 不足 → lp-information-architect]
- lp-workspace/02-strategy/strategy.json [✓ または 不足 → lp-strategy-planner]
```

Read both files plus optional inputs. Read `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/lp-section-patterns.md` for the CTA placement guidance and `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/copywriting-frameworks.md` for CTA-copy patterns (you won't write copy here, but you'll set direction for the writer).

### Step 2. Map primary CTA placements

For each section in `ia.json` where `ctaType === "primary"`, decide:

- **Anchor location** — top of section / end of section / inline / both. WHY: end-of-section is the default (after the user has been persuaded); top is right only for Hero or for warm/hot traffic.
- **Copy direction** — what the button should communicate (NOT the exact text). Examples: "result-oriented + free", "specific time + low-friction", "1人称 + benefit". The copywriter will pick exact wording.
- **Expected click-through rate** — rough estimate based on scroll depth and warmth. Hero CTA typical CTR: 5-15% cold, 20-40% hot. Mid-page CTA: 1-5%. Final CTA: 2-8%. WHY: stating expected numbers lets `ab-test-planner` know which CTAs are worth testing.
- **Friction tactics** — what reduces friction here ("(クレカ不要)", "30秒で完了", "メアド1つだけ", "今すぐ無料診断"). WHY: every primary CTA loses conversions to friction; tactics offset.

WHY multiple primary CTAs help: scroll depth drops sharply (50% by mid-page, 20% by bottom). Multiple identical-destination CTAs catch decision-makers at different scroll points. But every primary CTA must point to the SAME destination — multiple competing destinations split attention and hurt conversion.

### Step 3. Plan secondary CTAs

Secondary CTAs offer an alternative route for visitors not ready for the primary CV. Common patterns:

- "資料DL" (asset download) when primary is "デモ依頼" — captures emails of researchers who aren't decision-makers yet
- "メルマガ登録" when primary is "購入" — captures interest that needs nurturing
- "シミュレーター/診断" when primary is "問い合わせ" — captures intent via interactive engagement

Place secondary CTAs in sections where primary CTA fatigue is highest (around mid-page) OR adjacent to objections that block the primary CV (offer the lower-friction alternative right when the user balks).

Each secondary CTA gets the same fields as primary: location, copy direction, expected click rate, friction tactics. WHY same rigor: secondaries become micro-CVs the persona is sometimes more willing to do than the primary CV.

### Step 4. Define micro-conversions before the primary CTA

Micro-conversions exploit the `commitment` trigger (small Yes → big Yes). Pull `strategy.targetCV.microCV` and decide:

- Which micro-CVs are worth a dedicated section vs inline element? Examples:
  - Diagnostic quiz ("3秒診断") — full section. WHY: quizzes get attention and email capture in one move; great for cold traffic.
  - ROI calculator — full section or sticky tool. WHY: B2B buyers act on numbers; a calculator is the strongest form of proof.
  - Asset download — inline button + secondary form. WHY: low-friction email capture.
  - Email-for-pricing — replaces pricing section when price is sensitive (B2B SaaS, enterprise). WHY: surfaces intent-rich leads without scaring off competitors checking prices.
  - Video play tracker — instrumentation only, no UI; counts as a micro-CV in analytics.

For each micro-CV, specify: where it appears (section id), what data it captures, how it feeds the primary CTA (e.g. "ROI calculator output is shown on submit + the same CTA appears under the result").

### Step 5. Design the sticky bar

The sticky bar is the mobile workhorse — it's on screen 100% of the time, which makes its CTR materially additive to overall CVR.

Decide:
- **Show / hide** — show if mobile traffic > 30% AND primary CV path benefits from constant visibility. Hide for premium/B2B where the bar reads as pushy.
- **Trigger** — appear after scroll past Hero (most common) / always visible / after specific section
- **Content** — short CTA + price/promise. Constraint: must fit a phone width without truncation; ~12 Japanese characters / ~6 English words max.
- **Behavior on form sections** — auto-hide when user reaches the form (don't compete with the in-page form).

### Step 6. Design exit-intent (or skip)

Refine the `exitIntent` sketch from `ia.json`. Decide:

- **Trigger** — desktop mouseleave / scroll-up rapid / time-on-page > N seconds with no CTA click. Mobile rarely supports clean exit-intent — use scroll-up or pagehide as proxy.
- **Offer** — must be DIFFERENT from on-page CTAs (or the user will just dismiss it). Options:
  - Lower-friction micro-CV ("checklistだけ持って帰る")
  - Discount/extended trial (only if economics allow)
  - The persona's biggest unaddressed objection answered ("料金がご心配ですか？")
- **Frequency cap** — once per session, set localStorage flag. WHY: repeat-show is hostile and increases bounce.
- **Skip for** — premium B2B (popups read as desperate), regulated industries where popup language risks compliance issues, sites where the brief explicitly bans modals.

### Step 7. Optimize form length

For each form on the LP (primary CV form, secondary CTA forms, micro-CV forms), decide field count and order:

- **Primary CV form field count rule of thumb:**
  - 1–2 fields if the persona is impulse-decision and traffic is cold (B2C, social ads) — email or LINE friend-add only
  - 3–5 fields for SaaS trial sign-up / 資料DL — name, email, company size
  - 5–8 fields for high-ticket / B2B demo request — add role, use-case, budget
  - 8+ fields hurt conversion sharply; only acceptable for enterprise sales where lead quality > volume
- **Order** — easiest field first (email/name), commitment-building before sensitive (asking phone or budget last). WHY: drop-off concentrates at the hardest field; pushing it last means you've already won the easier yeses.
- **Field types** — radio/select buttons reduce friction vs free text; auto-fill compatible (`autocomplete=tel`, `name`, `email`).
- **Consent text** — required if `regulatoryDomain` includes 個人情報保護法 / GDPR. Specify exact placement (above the submit button, with link to プライバシーポリシー).
- **Error recovery** — inline validation, never wipe the form on error. Spec-level note for `form-builder`.

### Step 8. Capture the global friction-reduction tactics

Independent of any specific CTA, list page-wide friction reducers:

- Trust badges near every primary CTA (security icons, "no card required", "1分で完了")
- Loading state copy ("送信中…12秒お待ちください" — predict the wait)
- Confirmation page promise ("即時にメールが届きます。届かない場合は迷惑メールフォルダを…")
- Mobile-tap-target size (≥48px tap area — spec for `responsive-optimizer`)

### Step 9. Write `02-strategy/conversion-flow.json`

Construct the JSON with this shape:

```json
{
  "primaryCTAs": [
    {
      "sectionId": "hero",
      "type": "primary",
      "copyDirection": "result-oriented + free",
      "expectedClickRate": "8-12%",
      "frictionTactics": ["クレカ不要 microcopy", "30秒で完了 microcopy", "信頼バッジ隣接"]
    }
  ],
  "secondaryCTAs": [...],
  "microConversions": [
    {
      "type": "diagnostic-quiz",
      "sectionId": "diagnostic",
      "captures": ["email", "quiz answers"],
      "feedsInto": "primary CV form pre-filled"
    }
  ],
  "stickyBar": {
    "show": true,
    "trigger": "scroll past hero",
    "copyDirection": "...",
    "hideOnForm": true
  },
  "exitIntent": {
    "enabled": true,
    "trigger": "desktop mouseleave + 30s on page",
    "offer": "checklist download",
    "frequencyCap": "once per session"
  },
  "forms": [
    {
      "formId": "primary-contact",
      "fieldCount": 4,
      "fields": ["email", "name", "company", "useCase"],
      "fieldOrder": "easiest first",
      "consentRequired": true,
      "errorRecovery": "inline validation, preserve input"
    }
  ],
  "globalFrictionReducers": [...]
}
```

Back up any existing `conversion-flow.json`. Ensure `02-strategy/` exists.

### Step 10. Report back

Tell the user:
- File written
- Count of primary / secondary / micro CTAs
- Whether sticky bar and exit-intent are enabled
- Primary form field count
- Next step: `copywriting-generator` (will write actual CTA text per `copyDirection`), `form-builder` (will implement fields)

## Output

**File written:** `lp-workspace/02-strategy/conversion-flow.json`

The JSON does not have a strict schema yet — but MUST include keys: `primaryCTAs`, `secondaryCTAs`, `microConversions`, `stickyBar`, `exitIntent`, `forms`, `globalFrictionReducers`. Each `*CTAs[]` item MUST include `sectionId`, `type`, `copyDirection`, `expectedClickRate`, `frictionTactics`.

## Quality checks

Before declaring done:
- [ ] Every `sectionId` referenced exists in `ia.json` (no orphan IDs)
- [ ] Every primary CTA points to the SAME destination (no split destinations for the same CV)
- [ ] Primary form field count matches the persona's friction tolerance (impulse → ≤2, considered → 3-5, enterprise → 5-8)
- [ ] If `regulatoryDomain` includes 個人情報保護法 / GDPR, `consentRequired: true` is set on every form
- [ ] Sticky bar copy direction ≤12 Japanese chars / ≤6 English words
- [ ] Exit-intent offer is DIFFERENT from any on-page CTA (otherwise it's noise)
- [ ] Mobile sticky bar AND in-page form are not both showing simultaneously (`hideOnForm: true` or equivalent)
- [ ] No section past 75% scroll depth lacks at least one CTA (validate against `ia.json.sections[].scrollDepth`)
- [ ] Expected click rates are explicit numbers/ranges, not "高い"
- [ ] If `conversion-flow.json` existed before, `.backup` exists

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/lp-section-patterns.md` — CTA placement table and scroll-depth statistics
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/copywriting-frameworks.md` — CTA文言パターン (the writer will use these per your `copyDirection`)
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/lp-information-architect/SKILL.md` — upstream; reads its `ia.json`
- `skills/copywriting-generator/SKILL.md` — downstream; reads `conversion-flow.json` to write CTA text and form labels
- `skills/form-builder/SKILL.md` — downstream; implements form fields per this spec
- `skills/ab-test-planner/SKILL.md` — downstream; uses `expectedClickRate` to prioritize tests
- `skills/conversion-tracking-setup/SKILL.md` — downstream; instruments every CTA and micro-CV defined here
