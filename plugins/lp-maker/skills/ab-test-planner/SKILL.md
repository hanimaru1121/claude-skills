---
name: ab-test-planner
description: >
  This skill should be used when the user wants a prioritized A/B test roadmap for a landing page — "A/Bテスト", "ABテスト設計", "split test", "ab test plan", "テスト仮説", "test hypothesis", "PIEスコア", "ICEスコア", "experiment roadmap", "VWO", "Optimizely", "GrowthBook", "AB Tasty", "Convert.com", "ヒーローテスト", "CTAテスト", "headline test", "first 90 days experiments". It reads `strategy.json`, `personas.json`, and `ia.json` to produce 5-10 ranked hypotheses with metrics, sample sizes, expected lifts, and a 90-day roadmap. Make sure to use this skill whenever conversion tracking is in place but no test plan exists, whenever the user says "次に何をテストすべき", or whenever the orchestrator reaches Tier 8 Step 3 — because shipping an LP without a structured test plan means iteration becomes whim-driven.
---

# ab-test-planner

This skill generates the structured experimentation roadmap that turns "launch the LP" into "compound the LP's CVR over 90 days". Without a plan, iteration becomes opinion-driven — the loudest stakeholder picks the next test, which is roughly random. With a plan grounded in prioritization scoring, expected lift, and minimum sample size, every test either ships a winner or rules out a hypothesis cheaply.

## When to use this skill

Run this skill when:
- `lp-workspace/02-strategy/strategy.json`, `01-analysis/personas.json`, and `02-strategy/ia.json` all exist
- `lp-workspace/08-cro/ab-test-plan.json` does NOT exist yet
- The orchestrator reaches Tier 8 Step 3
- The user says "テストのロードマップ作って", "what should we A/B test first", "テスト優先順位"

Do NOT use this skill when:
- Required strategy / persona / IA files are missing — halt and route to the upstream skills
- The user wants to actually implement a test variant (that's a coder skill — pass over)
- The LP is not yet live and has zero baseline traffic — flag and propose qualitative testing or usertesting.com instead

## Inputs

Required:
1. `lp-workspace/02-strategy/strategy.json` — pulls `targetCV.primary`, `targetCV.primaryDefinition`, `kpis[].target` (baseline numbers for sample size calc), `narrative`, `messageHierarchy`. WHY: the test must target the primary CV, and sample-size math needs the baseline CVR estimate.
2. `lp-workspace/01-analysis/personas.json` — pulls primary persona's pains, objections, decision style. WHY: hypotheses must trace back to a real persona belief; otherwise they're "what if we changed the color" not "we believe X about the user".
3. `lp-workspace/02-strategy/ia.json` — pulls section list, scroll depths, ctaPresent. WHY: hypotheses are anchored to specific sections.

Optional but valuable:
- `lp-workspace/02-strategy/conversion-flow.json` — pulls expectedClickRate per CTA (the baseline). WHY: without a baseline, you can't compute sample size.
- `lp-workspace/02-strategy/copy.json` — pulls current copy variants. WHY: lets the skill name the EXACT current text as the control.
- `lp-workspace/00-brief.json` — pulls `goal.trafficSource` for monthly traffic volume estimate. WHY: monthly traffic × CVR drives whether tests are even feasible (low-traffic LPs can't run 50/50 tests in <90 days for small effect sizes).
- `lp-workspace/01-analysis/competitors.json` — informs hypotheses by what competitors are doing.

If required files are missing, halt with a clear pointer to the upstream skill.

## Process

### Step 1. Read inputs and assess test feasibility

Read all required inputs. Then assess whether A/B testing is feasible at all:

- Estimate monthly conversions = monthly traffic × baseline CVR (from `kpis` or `expectedClickRate` × form-completion rate)
- If estimated monthly conversions < ~100, sequential A/B testing for typical 5–10% lifts is infeasible (sample size required exceeds annual traffic). In that case, flag to the user and pivot the plan toward:
  - Qualitative methods (5-user moderated tests, Clarity recordings review)
  - Bigger-bet swap tests (radical redesigns where 30%+ lift is plausible)
  - Multivariate where statistical power is lower per cell

WHY the feasibility gate matters: shipping a 12-test roadmap for an LP that gets 800 visits/month is malpractice — the tests literally cannot reach significance. Better to admit it and propose alternatives.

### Step 2. Generate hypothesis candidates from proven LP test patterns

Start with the library of high-leverage LP test patterns (these are the patterns that have produced documented lifts across thousands of LPs):

| Element | Common winning variant direction |
|---|---|
| **Hero headline** | Outcome-specific vs feature-generic; persona-named vs broad |
| **Hero subhead** | Add quantified benefit ("3倍速く") vs current generic |
| **Hero CTA copy** | Result-oriented ("無料で診断する") vs action-generic ("登録する") |
| **CTA color** | High-contrast accent vs brand-primary (test only if buttons are currently low contrast) |
| **Form length** | Reduce 5→3 fields; defer non-essentials to thank-you page |
| **Form layout** | Multi-step wizard vs single page (longer forms benefit) |
| **Social proof placement** | Above-fold logos vs below-fold testimonials |
| **Social proof type** | Customer logos vs numeric ("1,200社が利用") vs video testimonial |
| **Pricing display** | Show price vs "Contact for pricing" vs price range |
| **Pricing structure** | Monthly anchor vs annual emphasis; decoy tier present vs absent |
| **Urgency element** | Countdown timer vs limited spots vs none (countdown can hurt if not credible) |
| **Risk reversal** | Money-back guarantee callout vs no guarantee mention |
| **Video vs static hero** | Autoplay muted video vs static image |
| **Sticky bar copy** | Discount-led vs feature-led |
| **Above-fold density** | Reduce content above fold vs current |
| **Trust badges** | Show next to CTA vs in footer only |
| **Objection handling** | Inline FAQ vs dedicated section vs none |

Generate 8–12 candidate hypotheses by crossing this pattern library with the IA's actual sections and the personas's pains/objections. Each candidate must reference a SPECIFIC section in `ia.json` and a SPECIFIC persona belief.

WHY pattern-derived: starting from a library prevents the most common A/B planning failure — testing whatever's top of mind rather than what tends to win.

### Step 3. Write each hypothesis in the disciplined format

For each candidate, write:

```json
{
  "id": "h01",
  "name": "Hero headline: outcome-specific vs feature-generic",
  "element": "Hero h1 in section 'hero' (ia.json)",
  "currentVariant": "請求業務をクラウドで自動化",
  "testVariant": "請求業務、月20時間→3時間に",
  "hypothesis": "If we replace the feature-led headline with a quantified outcome, then primary CVR will rise because the primary persona (経営者・財務担当) thinks in time-saved per month, not in features, per personas.json:painpoints[0]",
  "primaryMetric": "primary CV rate (generate_lead event / sessions)",
  "guardrailMetrics": ["bounce rate must not rise >10%", "scroll depth p50 must not drop"],
  "baselineRate": 0.025,
  "minimumDetectableEffect": 0.15,
  "sampleSizePerVariant": 3140,
  "expectedRunDays": 28,
  "expectedLift": "+10% to +25% CVR",
  "risk": "low (headline-only change, easily reversed)",
  "implementationEffort": "S (1 hour dev + copy)",
  "iceScore": {"impact": 8, "confidence": 7, "ease": 9, "total": 504},
  "pieScore": {"potential": 8, "importance": 9, "ease": 9, "total": 8.67}
}
```

WHY this exact format:
- "If we change X to Y, then Z will improve because [reason from persona/data]" — forces a real causal hypothesis, not a vibe
- `currentVariant` named explicitly — without it the test has no control
- `baselineRate` + `minimumDetectableEffect` + `sampleSizePerVariant` — makes feasibility checkable BEFORE running
- `guardrailMetrics` — catches the Goodhart trap (CTR went up but bounce went up too)
- `risk` — distinguishes a headline swap from a pricing-page rewrite

### Step 4. Compute minimum sample sizes correctly

For each hypothesis, compute sample size per variant using the standard formula for two-proportion z-test:

- Input: baseline conversion rate (p1), minimum detectable effect (MDE — e.g. 15% relative lift), alpha = 0.05 (two-sided), power = 0.80
- Formula: n ≈ 16 × p1 × (1 − p1) / (p1 × MDE)² per variant (close approximation; use ~7.85 × p1 × (1−p1) × (1 + 1/k) / δ² for more precision)
- Then compute expected run days = (n per variant × 2) / (daily traffic × proportion in test)

WHY 80% power and 0.05 alpha: industry default. Lower power means missed wins; lower alpha means more false positives. Note these as the default but allow the user to override.

WHY MDE matters more than people realize: a test for a 5% lift on a 2% baseline needs ~31,000 visitors per arm. A test for a 20% lift on the same baseline needs ~2,000 per arm. Setting MDE too low makes tests "always inconclusive".

### Step 5. Apply prioritization framework — both PIE and ICE

Compute both scores per hypothesis (let the user choose which to lead with):

**PIE (Potential, Importance, Ease)** — Widerfunnel framework:
- **Potential** (1–10): how much room for improvement does this element have?
- **Importance** (1–10): how much traffic interacts with this element?
- **Ease** (1–10): how easy to implement?
- Score = average of the three

**ICE (Impact, Confidence, Ease)** — Sean Ellis framework:
- **Impact** (1–10): how big the win if true?
- **Confidence** (1–10): how sure we are the hypothesis is right (based on data/research)?
- **Ease** (1–10): how easy to implement?
- Score = Impact × Confidence × Ease (so range 1–1000)

WHY two frameworks: ICE rewards high-confidence small wins (good for early roadmap; build momentum). PIE rewards big-traffic touchpoints (good when you have analytics data showing where users are). Show both; ICE is generally easier for teams new to CRO.

Rank the hypotheses by ICE (default) and surface the top 5–10 as the recommended roadmap.

### Step 6. Sequence the 90-day roadmap

Sequence rules (WHY each):

- **First test should be HIGH confidence and HIGH ease.** WHY: building a testing habit matters more than the perfect first test. A confident, easy first test ships, produces a result, and proves the loop works.
- **Don't run conflicting tests in parallel.** Two simultaneous tests on overlapping sections invalidate each other. Specify which tests can be parallelized (non-overlapping elements only).
- **Stagger by sample size needs.** Long-sample tests (small MDE on low baseline) should start first or run on dedicated traffic.
- **Reserve weeks 1–2 for instrumentation verification.** Before the first real test, run an A/A test (same variant on both arms) for 7–14 days to verify event firing, sample balancing, and the experimentation tool itself. WHY: A/A tests catch broken setups before they poison real tests.
- **Cluster by section.** Once you start testing the hero, run 2–3 hero tests sequentially before moving on — momentum + accumulated learning beats randomly scattering.

Output a 13-week (90-day) sequence:

| Week | Test | Status |
|---|---|---|
| 1–2 | A/A test (instrumentation check) | foundation |
| 3–4 | h01 (hero headline) | run |
| 5–6 | h02 (hero CTA copy) | run |
| 7–8 | h03 (form length 5→3) | run |
| 9–10 | h04 (social proof placement) | run |
| 11–12 | h05 (pricing display) | run |
| 13 | retro + next-quarter plan | review |

### Step 7. Recommend tools

Recommend based on team size, budget, and traffic volume. WHY each:

| Tool | Best for | Pricing direction |
|---|---|---|
| **VWO** | Marketers; full-stack option; visual editor strong | mid-high; per-visitor pricing |
| **Optimizely** | Enterprise; experimentation programs; feature flags | high; enterprise sales |
| **AB Tasty** | EU teams; personalization + testing | mid; per-visitor |
| **Convert.com** | Privacy-focused; good for EU; cookie-light | mid; transparent pricing |
| **Sitecore Personalize (Boxever)** | Sitecore stacks; personalization-heavy | high |
| **GrowthBook (self-hosted, free)** | Engineering-led teams; feature flags + experiments | free OSS + paid cloud |
| **Statsig** | Engineering-led; integrated with feature flags; generous free tier | free tier + usage pricing |
| **PostHog** | Product analytics + experimentation in one; generous free tier | free OSS + paid cloud |

Note explicitly: **Google Optimize was sunset in September 2023**. Anyone arriving here from old documentation should pick a replacement from this list — GrowthBook and Statsig are the closest free replacements for marketing-led teams that want code-light experimentation.

WHY surface GrowthBook/Statsig specifically: free + open-source self-hostable means even bootstrapped teams can run a real experimentation program. The "we can't afford VWO" excuse no longer applies.

### Step 8. Document the analysis ceremony

Tests don't produce learnings without a review ritual. Recommend:

- **Daily check, weekly decision.** Daily quick check for any catastrophic guardrail breach (kill test if bounce +30%). Weekly review for direction.
- **Pre-registered stopping rule.** Either fixed-horizon (run until sample size reached, then call it) OR sequential testing tool (PostHog/GrowthBook handle this). WHY: peeking at p-values and stopping when significance is "achieved" inflates false positives 3–5×.
- **Learning log.** Each test writes a 1-paragraph result to a shared doc — what was tested, result, lift, p-value, decision, next test inspired. WHY: institutional memory; otherwise the team retests the same hypothesis next year.

### Step 9. Write `ab-test-plan.json`

Construct the JSON:

```json
{
  "feasibilityAssessment": {
    "estimatedMonthlyConversions": 240,
    "feasibleForStandardABTesting": true,
    "notes": "..."
  },
  "prioritizationFramework": "ICE (primary) + PIE (secondary)",
  "hypotheses": [ /* 5-10 from Step 3 */ ],
  "ninetyDayRoadmap": [ /* week-by-week from Step 6 */ ],
  "recommendedTools": [
    {"name": "GrowthBook", "reasoning": "free, OSS, engineering team available", "rank": 1},
    {"name": "VWO", "reasoning": "if marketing wants visual editor + no eng", "rank": 2}
  ],
  "instrumentationDependencies": {
    "events": ["generate_lead", "scroll_depth_50", "section_view_pricing"],
    "source": "lp-workspace/08-cro/cv-events.json"
  },
  "analysisRitual": {
    "review": "weekly",
    "stoppingRule": "fixed horizon — sample size from each hypothesis",
    "learningLog": "required"
  },
  "guardrails": {
    "globalKillSwitch": "bounce rate +30% or revenue −10% triggers immediate halt",
    "minimumRunTime": "7 days (covers weekday/weekend cycle)"
  }
}
```

Back up any existing `ab-test-plan.json`. Ensure `08-cro/` exists.

### Step 10. Report back

Tell the user:
- File written: `lp-workspace/08-cro/ab-test-plan.json`
- Feasibility assessment summary (e.g. "feasible / qualitative only / mixed")
- Top 5 hypotheses by ICE score (one-line each)
- First recommended test + expected run time
- Recommended tool (with one-line justification)
- A/A test recommendation for weeks 1–2

## Output

**File written:** `lp-workspace/08-cro/ab-test-plan.json`

Required keys: `feasibilityAssessment`, `prioritizationFramework`, `hypotheses`, `ninetyDayRoadmap`, `recommendedTools`, `instrumentationDependencies`, `analysisRitual`, `guardrails`. Each hypothesis MUST have `id`, `name`, `element`, `currentVariant`, `testVariant`, `hypothesis` (in "If X then Z because Y" form), `primaryMetric`, `baselineRate`, `minimumDetectableEffect`, `sampleSizePerVariant`, `expectedRunDays`, `iceScore`.

## Quality checks

Before declaring done:
- [ ] Feasibility assessment matches the math (estimated conversions, baseline, MDE)
- [ ] If estimated monthly conversions < 100, plan recommends qualitative methods, NOT a 12-test roadmap
- [ ] Every hypothesis follows "If X then Z because Y" structure with persona/data citation in "because"
- [ ] Every hypothesis names a SPECIFIC `sectionId` from `ia.json` (no "the page")
- [ ] Every hypothesis has explicit `currentVariant` (the control, named exactly)
- [ ] Every hypothesis has computed `sampleSizePerVariant` using baseline + MDE
- [ ] Every hypothesis has `guardrailMetrics` (at least one)
- [ ] Roadmap starts with A/A test (weeks 1–2) for instrumentation verification
- [ ] Parallel tests, if any, are on non-overlapping sections
- [ ] Tool recommendations explicitly note Google Optimize is sunset and propose replacements
- [ ] `instrumentationDependencies.events` cross-reference `cv-events.json` if it exists
- [ ] Analysis ritual includes pre-registered stopping rule
- [ ] Global kill-switch defined
- [ ] If `ab-test-plan.json` existed before, `.backup` exists

If any check fails, do NOT report success.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/lp-strategy-planner/SKILL.md` — upstream; provides `targetCV` and baseline KPIs
- `skills/lp-information-architect/SKILL.md` — upstream; provides section IDs anchored in hypotheses
- `skills/conversion-flow-designer/SKILL.md` — upstream; provides `expectedClickRate` baselines
- `skills/conversion-tracking-setup/SKILL.md` — upstream; provides instrumented events tests rely on
- `skills/heatmap-analyzer/SKILL.md` — feeds NEW hypotheses back into this plan after launch
- `skills/iteration-planner/SKILL.md` — downstream; consumes test results to plan next quarter
- Widerfunnel PIE framework: https://www.widerfunnel.com/blog/pie-framework-prioritizing-marketing-tests
- ICE framework (Sean Ellis): https://growthhackers.com/articles/the-essential-guide-to-running-growth-experiments
- Sample size calculator references: Evan Miller (https://www.evanmiller.org/ab-testing/sample-size.html)
