---
name: iteration-planner
description: >
  This skill should be used periodically post-launch when the user wants to turn accumulated analytics, heatmaps, A/B test results, and observed user behavior into a prioritized improvement roadmap — producing a date-stamped iteration plan with KPI gap analysis, top friction points, ICE-scored backlog, quick-wins (<2h), ROI estimates, and a 30/60/90 day roadmap. Triggers include "改善計画", "iteration plan", "改善ロードマップ", "次の打ち手", "次は何をすべき", "30/60/90プラン", "PDCAの次", "ICEスコア再計算", "next quarter roadmap", "post-launch review", "growth retrospective", "quarterly review", "quick wins", or when the orchestrator (`lp-maker`) reaches Tier 10 Step 4. Make sure to use this skill whenever the LP has been live 4+ weeks, because without a structured iteration loop post-launch work degrades into stakeholder-loudest-wins prioritization and CVR plateaus.
---

# iteration-planner

This skill closes the loop. The LP launched, monitoring is running, A/B tests have produced results — now what? Without a discipline for synthesizing what happened and deciding what's next, post-launch ops becomes "the loudest stakeholder picks the next change". This skill takes the live data (KPI vs target, heatmap, test results, observed funnel drop-offs), computes the gaps, identifies the friction, scores the candidate fixes with ICE, separates quick wins from strategic rethinks, estimates ROI, and produces a 30/60/90 day plan that the team can actually execute. Runs periodically (typically monthly or quarterly) and is date-stamped so successive plans can be diffed and the cycle measured.

## When to use this skill

Run this skill when:
- LP has been live ≥ 4 weeks (or has accumulated ≥ 1 full A/B test result)
- `lp-workspace/02-strategy/strategy.json` exists with KPI targets
- At least one of: GA4 data (MCP-fetched or pasted), `08-cro/heatmap-analysis.json`, `08-cro/ab-test-plan.json` with test results
- The orchestrator reaches Tier 10 Step 4
- The user says "改善計画作って", "次の打ち手", "quarterly review", "post-launch retrospective"

Do NOT use this skill when:
- LP has been live < 2 weeks (not enough data for confident inference)
- No analytics is set up — halt and route to `analytics-installer` + `conversion-tracking-setup`
- The user wants to run ONE specific test now — route to `ab-test-planner` for hypothesis design
- The user wants pure performance debugging — route to `performance-optimizer`

## Inputs

Required:
1. `lp-workspace/02-strategy/strategy.json` — `targetCV.primary`, `kpis[]` with `target` (anchor for gap analysis). WHY: every gap-analysis number is "actual vs target", so target must be on hand.

At least one of these:
2. **GA4 data** — either:
   - Live via a GA4 connector (any analytics MCP the user has connected) — query sessions / conversions / source-medium / device / page-path × last 28 / 90 days
   - Pasted by user (URL exports, screenshots, CSV)
   - Read from a cached file at `lp-workspace/10-deploy/ga4-cache/{date}.json` if previous run saved one
3. `lp-workspace/08-cro/heatmap-analysis.json` — click density, scroll depth, rage clicks (output of `heatmap-analyzer`)
4. `lp-workspace/08-cro/ab-test-plan.json` — original plan; this skill reads test results if the user has added them

Optional:
5. `lp-workspace/10-deploy/post-launch-monitoring.json` — alert history; recurring alerts surface real friction
6. `lp-workspace/05-optimization/perf-report.json` — current vs baseline Core Web Vitals
7. `lp-workspace/06-seo/keywords.json` — primary KW; Search Console position changes
8. `lp-workspace/01-analysis/personas.json` — re-validate primary persona against actual observed traffic
9. Previous iteration plans `lp-workspace/10-deploy/iteration-plan-YYYY-MM-DD.json` — to diff against and measure cycle quality

If strategy is missing OR all data sources are missing, halt.

## Process

### Step 1. Source the data

Read strategy. Then attempt to pull live numbers. Preferred order:

1. **A GA4 connector (MCP)** if one is connected — pick the GA4 property, then run these queries:
   - Sessions, conversions, conversion-rate by date (last 90 days)
   - Sessions by source/medium (last 28 days)
   - Funnel events: `page_view`, `scroll_50`, `cta_click`, `form_start`, `form_submit`, `generate_lead` (last 28 days)
   - Sessions by device category (last 28 days)
   - Average engagement time, bounce rate (last 28 days)
2. **If MCP not connected**, ask the user to paste GA4 numbers — show the exact metrics needed
3. **If user has saved a cache file**, use it but flag staleness

Read heatmap analysis JSON. Read AB test plan JSON. Read previous iteration plan if present.

WHY MCP first: live data eliminates the "what number did the user paste" reconciliation friction. WHY explicit pasted fallback: not every team has an analytics connector. WHY cache: re-running this skill weekly shouldn't re-hit the API if data hasn't moved.

### Step 2. Compute KPI gap analysis

For each KPI in `strategy.json.kpis`, compute:

```json
{
  "kpi": "primary_cv_rate",
  "target": 0.025,
  "currentValue": 0.018,
  "windowDays": 28,
  "delta": -0.007,
  "deltaPercent": -28,
  "status": "BEHIND",
  "trendDirection": "FLAT",
  "trendSlope7Day": 0.0001,
  "confidenceInterval": [0.014, 0.022],
  "sampleSize": 12400
}
```

Categorize each KPI:
- **ON_TRACK** — current within 90% of target, trend flat/up
- **AHEAD** — current > target
- **BEHIND** — current < 90% of target
- **CRITICAL** — current < 50% of target OR trend declining 14+ days
- **INSUFFICIENT_DATA** — sample size too small for confident statement

WHY include confidence interval: a CVR of 1.8% with 12000 sessions is meaningfully different from 1.8% with 200 sessions; the gap analysis must distinguish "we know we're behind" from "we don't have enough data to say".

WHY trend, not just snapshot: a flat 1.8% is a plateau (current strategy not working). A declining 1.8% from 2.2% is a regression (something broke recently). The fix differs.

### Step 3. Identify friction points

From `heatmap-analysis.json` + funnel data, surface top friction:

```json
[
  {
    "friction": "Pricing section is where 62% of below-fold users stop",
    "evidence": {
      "scrollDepthAtPricing": 0.62,
      "scrollDepthAfterPricing": 0.19,
      "rageClicksOnPricingCards": 47,
      "ctaClicksAfterPricing": "down 38% vs pre-pricing"
    },
    "interpretation": "Pricing creates decision paralysis OR pricing levels mismatch the persona's expectation. Heatmap rage clicks on the tier cards suggest users are looking for missing info (annual discount? what's included?)."
  },
  {
    "friction": "Mobile users (62% of traffic) convert at 1.1% vs desktop 3.2%",
    "evidence": {"mobileCvr": 0.011, "desktopCvr": 0.032, "mobileShare": 0.62},
    "interpretation": "Mobile form completion failing or mobile CTA below fold; major lever given mobile share."
  }
]
```

Rank by impact = (sessions affected × CV potential lift × confidence). Take the top 5–8.

WHY this format: friction stated without evidence is opinion. Friction with three numbers attached becomes a hypothesis the team can either fix or invalidate.

### Step 4. Update the hypothesis pipeline

Take the existing `ab-test-plan.json.hypotheses[]`. For each:

- If TEST COMPLETED and result available → mark as `resolved` with `result` and `liftMeasured`; add learning to `learnings[]`
- If TEST RUNNING → mark `inFlight`, note expected completion date
- If TEST NOT STARTED → re-score ICE with new data; some hypotheses may have become MORE confident (heatmap evidence) or LESS confident (test on related element disconfirmed)

Then ADD new hypotheses derived from Step 3's friction list. Each new hypothesis follows the disciplined format from `ab-test-planner`:

```json
{
  "id": "h09",
  "name": "Mobile sticky CTA",
  "source": "iteration-planner derived from friction: mobile CVR 1/3 of desktop",
  "element": "Mobile viewport sticky bottom bar",
  "currentVariant": "no sticky CTA on mobile",
  "testVariant": "sticky bottom CTA bar appearing after 30% scroll",
  "hypothesis": "If mobile users get a persistently visible CTA after they engage past the hero, then mobile CVR rises closer to desktop because the primary CTA currently scrolls out of view and mobile users don't always scroll back to it.",
  "primaryMetric": "mobile CVR",
  "baselineRate": 0.011,
  "minimumDetectableEffect": 0.30,
  "sampleSizePerVariant": 5200,
  "expectedRunDays": 14,
  "iceScore": {"impact": 9, "confidence": 7, "ease": 8, "total": 504}
}
```

WHY derive new hypotheses from observed friction: pre-launch hypotheses are educated guesses; post-launch hypotheses are evidence-driven. The latter convert at a much higher rate.

### Step 5. Separate quick wins from strategic bets

Bucket the backlog into three tiers:

**Quick wins (<2 hour fixes, ICE Ease ≥ 9, Impact ≥ 6):**
- Copy edits (CTA microcopy, headline tweak, trust badge wording)
- Add a single trust element (badge, logo bar, customer count)
- Reorder existing sections
- Add an FAQ entry to address a recurring objection
- Mobile CTA visibility fix
- Form: remove an unused field
- Add `loading="lazy"` to a missed image

WHY a separate quick-win bucket: these compound. Shipping 4 quick wins in a sprint can produce more CVR lift than one 8-week redesign — and the team builds momentum.

**Standard tests (regular A/B, 2–4 week run):**
- Hero headline rewrite
- New social proof section
- Pricing display change
- Form length change
- New section added (case studies, comparison)

**Strategic bets (need rethink, not just A/B):**
- Persona mismatch: actual traffic doesn't match designed persona → re-run `target-persona-builder`
- Channel mismatch: 80% traffic from a source the LP wasn't designed for → re-run `value-proposition-designer`
- Fundamentally low engagement: scroll p50 < 30% → IA rethink, re-run `lp-information-architect`
- Mobile share > 60% with mobile CVR < 50% of desktop → mobile-first redesign, re-run `responsive-optimizer` + `visual-mockup-designer` mobile track

For each strategic bet, name the upstream skill to re-invoke. WHY: post-launch isn't just "more A/B"; sometimes the design hypothesis was wrong and small tests can't fix it.

### Step 6. ROI estimate per recommendation

For each backlog item compute a rough expected value:

```
expectedValue = (current monthly traffic) × (baseline CVR) × (expected lift%) × (value per conversion) − implementation cost
```

Where:
- `value per conversion` comes from `strategy.json.targetCV.valuePerConversion` (or asks the user)
- `implementation cost` = hours × hourly rate (asks the user; default ¥10,000/hr for back-of-envelope)
- `expected lift%` = LOW estimate (use the BOTTOM of the hypothesis's expected range, not the top — over-optimistic ROI is worse than no ROI)

Include a confidence note: ROI for quick wins is ±50%, for standard tests ±100%, for strategic bets ±200%. WHY admit the range: presenting a precise ¥1,247,000 expected value is more confidently wrong than a "roughly ¥500K–¥2M".

### Step 7. Build the 30/60/90 day roadmap

Sequence the backlog into:
- **Days 1–30** — ship all quick wins, kick off 1–2 standard tests
- **Days 31–60** — run 2–3 standard tests, prepare any strategic-bet design work
- **Days 61–90** — finish remaining tests, ship strategic-bet v1, plan next quarter

Constraints to respect:
- Parallel tests must be on non-overlapping sections (same constraint as `ab-test-planner`)
- Don't start a test that requires more than 30 days of traffic — split or scope down
- Don't ship a quick win to a section that's currently in an A/B test (taints the test)
- Mobile and desktop changes can usually run in parallel if the targeting is clean

WHY 30/60/90 and not just "the backlog ordered": humans plan in cycles. A 90-day horizon is short enough to feel urgent, long enough to fit a real strategic bet. Quarterly cycles also align with how leadership reviews progress.

### Step 8. Diff against previous iteration plan (if exists)

If there's a previous `iteration-plan-YYYY-MM-DD.json`, compute:

```json
{
  "previousPlanDate": "2026-02-28",
  "daysSincePrevious": 90,
  "hypothesesResolved": 4,
  "winsShipped": ["h01: hero headline +14% CVR", "h03: form length 5→3 +9% CVR"],
  "lossesLearned": ["h02: CTA color no significant lift — stop testing CTA colors"],
  "kpiMovement": { "primary_cv_rate": { "from": 0.012, "to": 0.018, "delta": "+0.006" } },
  "lessons": [
    "Mobile share has grown from 52% to 62% — re-prioritize mobile",
    "Organic search traffic up 40%, paid down 12% — SEO is paying off"
  ]
}
```

WHY the diff: a single iteration plan is a snapshot; the SEQUENCE of plans is the program. Diffing reveals whether the team is learning (resolved hypotheses, kpi movement) or churning (same backlog every quarter).

### Step 9. Write `iteration-plan-YYYY-MM-DD.json`

Date-stamp the file so successive runs accumulate, not overwrite. Use today's date in YYYY-MM-DD format.

Schema:

```json
{
  "planDate": "2026-05-29",
  "windowAnalyzed": "2026-03-01 to 2026-05-28",
  "kpiGapAnalysis": [ /* Step 2 */ ],
  "frictionPoints": [ /* Step 3 */ ],
  "hypothesisPipeline": {
    "resolved": [ /* completed hypotheses with results */ ],
    "inFlight": [ /* currently running */ ],
    "backlog": [ /* re-scored + new */ ]
  },
  "quickWins": [
    {
      "id": "qw01",
      "description": "ヒーローのCTAボタン文言を「資料請求」→「無料で診断する」に変更",
      "rationale": "objections.jsonに「資料請求は営業電話されそう」が高頻度。診断という言葉に置換することで commitment 感を下げる",
      "estimatedEffort": "30分（コピー差し替えのみ）",
      "estimatedImpact": "+5% to +15% mobile CVR",
      "iceScore": {"impact": 7, "confidence": 6, "ease": 10, "total": 420}
    }
  ],
  "standardTests": [ /* full hypothesis objects */ ],
  "strategicBets": [
    {
      "name": "Mobile-first redesign",
      "trigger": "Mobile 62%/desktop 38% but mobile CVR 1/3 of desktop",
      "skillsToReinvoke": ["responsive-optimizer", "visual-mockup-designer", "wireframe-generator"],
      "estimatedDuration": "3-4 weeks",
      "estimatedImpact": "+30% to +80% mobile CVR if successful",
      "risk": "high — could regress desktop"
    }
  ],
  "roadmap": {
    "days1to30": [ /* quick wins + 1-2 tests */ ],
    "days31to60": [ /* standard tests */ ],
    "days61to90": [ /* strategic + retro */ ]
  },
  "roiSummary": {
    "expectedMonthlyLiftFromAllRecommendations": "¥400K–¥1.6M (low to high)",
    "highestRoiItem": "qw01: ヒーローCTA変更",
    "highestEffortItem": "Mobile-first redesign"
  },
  "diffFromPrevious": { /* Step 8 if applicable */ },
  "openQuestions": [
    "Is the persona still accurate? Actual traffic skews 5 years younger than designed persona.",
    "Is the primary CV still the right one? scroll_to_pricing rate is 70%; maybe pricing-view is a useful secondary CV."
  ],
  "nextReviewDate": "2026-06-28"
}
```

Save to `lp-workspace/10-deploy/iteration-plan-2026-05-29.json` (today's date). DO NOT overwrite previous plans.

### Step 10. Report back

```
改善計画を作成しました: lp-workspace/10-deploy/iteration-plan-{YYYY-MM-DD}.json

【KPI現状】
- primary CV rate: {actual}% (target {target}%) — {status}
- {other KPIs...}

【最大の摩擦】
1. {friction 1 — one line}
2. {friction 2 — one line}
3. {friction 3 — one line}

【今すぐ着手できるQuick Wins】({N}件、合計推定インパクト +{X}%〜+{Y}%）
1. {qw01 — one line + ICE total}
2. {qw02 — one line + ICE total}
...

【30/60/90日 ロードマップ】
- 1-30日: {quick wins + tests in flight}
- 31-60日: {next tests}
- 61-90日: {strategic bet or quarterly retro}

【戦略再考が必要な領域】（あれば）
- {trigger → upstream skill to rerun}

【前回プランからの変化】（あれば）
- 解決した仮説: {N}件 / 直近で検証された学び: {M}件
- KPI変化: {primary_cv_rate from X to Y}

次の手順:
1. Quick wins を今週中に実装（実装スキルは lp-coder-html / lp-coder-nextjs を呼ぶ）
2. ab-test-planner で新規仮説をプランに追加（既プランに統合）
3. 戦略再考があれば該当スキルを再起動
4. {nextReviewDate} に再度 iteration-planner を起動
```

## Output

**Files written:**
- `lp-workspace/10-deploy/iteration-plan-YYYY-MM-DD.json` (date-stamped, never overwrites)

Optionally updated:
- `lp-workspace/08-cro/ab-test-plan.json` — back up to `.backup` and append newly derived hypotheses
- `lp-workspace/10-deploy/ga4-cache/YYYY-MM-DD.json` — pull cache if MCP fetched fresh data

## Quality checks

Before declaring done:
- [ ] Filename is date-stamped `iteration-plan-YYYY-MM-DD.json` (does NOT overwrite previous)
- [ ] Every KPI in `strategy.json` is in `kpiGapAnalysis` with target, current, delta, status
- [ ] At least one KPI's status is grounded in trend (not just snapshot)
- [ ] `frictionPoints` are evidence-backed (each cites at least one number)
- [ ] Hypothesis pipeline splits resolved / inFlight / backlog
- [ ] Quick wins bucket exists and every item has ICE Ease ≥ 9
- [ ] Strategic bets, if present, each name the upstream skills to re-invoke
- [ ] ROI estimates use LOW end of expected lift range (no over-optimism)
- [ ] Roadmap respects: no parallel tests on overlapping sections; no test that needs > 30 days
- [ ] If a previous iteration plan exists, `diffFromPrevious` is computed
- [ ] `nextReviewDate` is set (default +30 days)
- [ ] Sample-size feasibility checked for any new hypothesis (carry over from `ab-test-planner` math)

If any check fails, do NOT report success.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/lp-strategy-planner/SKILL.md` — upstream; KPI targets
- `skills/heatmap-analyzer/SKILL.md` — upstream; friction evidence
- `skills/ab-test-planner/SKILL.md` — upstream + this skill updates its plan
- `skills/conversion-tracking-setup/SKILL.md` — upstream; events to measure
- `skills/post-launch-monitor/SKILL.md` — upstream; alert history is friction evidence
- `skills/target-persona-builder/SKILL.md` — re-invoke if persona is off
- `skills/value-proposition-designer/SKILL.md` — re-invoke if value-prop is mismatched
- `skills/lp-information-architect/SKILL.md` — re-invoke for structural rethinks
- `skills/responsive-optimizer/SKILL.md` — re-invoke for mobile gaps
- `skills/visual-mockup-designer/SKILL.md` — re-invoke for design rethink
- `skills/copywriting-generator/SKILL.md` — re-invoke for copy rewrites
- A GA4 connector (MCP), if connected (live data fetch)
- Sean Ellis ICE framework: https://growthhackers.com/articles/the-essential-guide-to-running-growth-experiments
- Widerfunnel PIE framework: https://www.widerfunnel.com/blog/pie-framework-prioritizing-marketing-tests
- Quick-wins thinking: https://cxl.com/blog/quick-wins-cro/
