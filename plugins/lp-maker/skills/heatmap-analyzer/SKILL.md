---
name: heatmap-analyzer
description: >
  This skill should be used after a landing page is LIVE and behavioural data has been collected — "ヒートマップ分析", "heatmap analysis", "Clarity分析", "Hotjar review", "click map", "scroll map", "dead click", "rage click", "session recording", "ユーザー行動分析", "離脱箇所特定", "ファネル分析", "post-launch分析". The user provides exported heatmap data (Clarity / Hotjar CSV or JSON) or connects an MCP, and the skill produces findings tied to specific IA sections plus prioritized recommendations that feed `iteration-planner`. Make sure to use this skill whenever the user mentions actual recordings/heatmaps to interpret, whenever post-launch monitoring reveals a drop, or whenever the orchestrator's post-launch cycle reaches behavioural review — because raw heatmap exports without interpretation are just colorful noise.
---

# heatmap-analyzer

This skill is post-launch — it runs AFTER the LP is live and has accumulated behavioural data. The job is to turn raw heatmap exports (Clarity CSV/JSON, Hotjar CSV, or live MCP) into specific, prioritized changes that the iteration team can ship. The skill's value is interpretation: a click map shows clicks, but humans need to be told "users are clicking your section heading like a button — it's misleading UI". Without this skill, heatmaps generate "interesting" screenshots that nobody acts on.

## When to use this skill

Run this skill when:
- The LP is LIVE (deployment-helper has shipped) AND analytics has run long enough to have data (typically 2+ weeks or ~500+ sessions for stable patterns)
- The user provides a heatmap export (Clarity CSV/JSON, Hotjar CSV) OR a live integration is available
- `lp-workspace/08-cro/heatmap-analysis.json` doesn't exist for the current iteration cycle
- The user says "ヒートマップ見て", "Clarityの結果を分析して", "where are users dropping off", "なぜCVRが伸びない"

Do NOT use this skill when:
- The LP has just launched and has < 200 sessions — flag as "insufficient data" and ask the user to wait or accept low-confidence findings
- The user wants to plan A/B tests without behavioural data (use `ab-test-planner`)
- The user wants to install heatmap tracking (use `analytics-installer`)
- The user provides screenshots only without underlying data — ask for the export

## Inputs

Required:
1. **Behavioural data source** — one of:
   - Clarity export: CSV from Clarity dashboard, or JSON from API. Looks like rows of: page URL, click coords, dead/rage flags, session ID, device.
   - Hotjar export: CSV from heatmap export or recordings list.
   - Live MCP connection (if available) — query directly.
2. `lp-workspace/02-strategy/ia.json` — pulls section list with scroll depths. WHY: findings must map to specific sections, not "the top of the page". Without IA, recommendations are unactionable.

Optional but valuable:
3. `lp-workspace/02-strategy/strategy.json` — pulls primary CV. WHY: the funnel anchor.
4. `lp-workspace/02-strategy/conversion-flow.json` — pulls CTA placement and form field count. WHY: distinguishing "the user ignored the CTA" from "the user clicked the CTA but the form was too long".
5. `lp-workspace/08-cro/cv-events.json` — pulls instrumented event names. WHY: cross-references Clarity tags and GA4 funnels.
6. `lp-workspace/04-implementation/html/index.html` (or nextjs) — for inspecting the actual DOM elements receiving clicks.

If `ia.json` is missing, halt — every finding must be section-tagged.

## Process

### Step 1. Validate data sufficiency

Before analysis, check:
- Total sessions in export ≥ 200 (heuristic minimum for click patterns to be non-random)
- Time window ≥ 14 days (covers a full week cycle + buffer)
- Mobile + desktop both represented (if the LP serves both)

If under threshold, warn the user and proceed with low-confidence findings explicitly marked. Do NOT pretend insufficient data yields strong conclusions — false confidence here misroutes the entire next iteration.

WHY 200 sessions: below that, click coordinates cluster by random visitor habits rather than design issues. A "dead click hotspot" with 3 hits in 50 sessions is not a hotspot.

### Step 2. Parse the export into a normalized internal structure

Whatever the source (Clarity CSV, Hotjar CSV, JSON, MCP), normalize to a single internal shape:

```json
{
  "page": "/",
  "windowStart": "2026-04-01",
  "windowEnd": "2026-05-15",
  "totalSessions": 1240,
  "byDevice": {"mobile": 870, "desktop": 320, "tablet": 50},
  "clicks": [{"x": 540, "y": 1820, "viewportWidth": 1280, "device": "desktop", "dead": false, "rage": false, "targetSelector": "button.cta-primary"}, ...],
  "scroll": [{"sessionId": "x", "maxScrollDepthPct": 65}, ...],
  "recordings": [{"sessionId": "x", "durationSec": 78, "outcome": "converted|engaged|bounced", "frictionEvents": ["form_error_email"]}, ...],
  "claritySignals": {"deadClicks": 145, "rageClicks": 32, "excessiveScroll": 18, "quickBacks": 67}
}
```

WHY normalize first: every downstream analysis step is a query on this structure. Doing it per-source means duplicated logic and inconsistent thresholds.

### Step 3. Click map analysis — find dead clicks, rage clicks, missed CTAs

For each click cluster:

- **Dead click hotspot** — coords where ≥ 1% of sessions clicked but the target was non-interactive (heading, image, decorative element). For each hotspot, look up the DOM element (from the source HTML) and write the finding: "Section [id]: users click the [element] expecting it to be interactive. % affected: X%. Recommendation: either make it interactive or restyle to remove button-like affordance."
- **Rage click hotspot** — 3+ rapid clicks on same element. Almost always signals: button looks like a link but doesn't respond; tap target too small; form field disabled but unclear why. For each, write the recommendation in those terms.
- **Missed CTA** — designed primary CTA receives < expected click-through (compare to `conversion-flow.expectedClickRate`). For each underperforming CTA, identify whether the issue is visibility (low scroll-to-CTA reach), affordance (didn't look clickable), copy (didn't compel), or competition (another element pulling attention away).

WHY tie to `expectedClickRate`: without comparing actual to expected, you can't tell whether 3% CTR is bad. A 3% Hero CTA is bad; a 3% mid-page secondary CTA might be fine.

### Step 4. Scroll map analysis — find drop-off cliffs

Compute the scroll-depth distribution:

- **p25 / p50 / p75 / p95 max scroll depth.** A healthy LP has p50 ≥ 60% scroll. p50 below 40% means the upper-third is failing.
- **Cliff detection** — find sections where scroll-through drops disproportionately. E.g. 80% of users reach section 3 but only 35% reach section 4 — section 3 has a closing problem (CTA + abandon, or boredom).
- **Above-the-fold confirmation** — verify the hero content visible at the average viewport (1280×800 desktop, 390×844 mobile per iOS reference) actually fits the intended hero message. If the hero's CTA falls below the fold on mobile, that's a major finding.

For each finding, recommend:
- Cliff at section X → "Investigate section X's exit cause. Likely: too long, too dense, premature CTA that converted the user away, or a confusing transition. Consider trimming or restructuring."
- Hero CTA below fold on mobile → "Move the primary CTA above 600px on mobile or add a sticky bar (handoff to conversion-flow-designer for sticky-bar update)."

### Step 5. Move map analysis (where supported)

Move maps (mouse attention on desktop, tap attention on mobile via Clarity area maps) reveal where the eye goes — useful for above-fold layout decisions.

Findings to look for:
- Attention not on the headline — visual hierarchy is broken; the eye is being pulled to a logo or secondary image instead.
- Attention on whitespace below text — users are looking for something not present (often: a CTA below copy that's not there).
- Attention on illustrations rather than CTAs — illustration is competing with the CTA for focus.

Note: move maps are noisier than click maps; use them to confirm hypotheses generated from clicks and scrolls, not to drive standalone findings.

### Step 6. Session recordings sample — find concrete friction patterns

Don't try to watch all recordings. Sample strategically:

- 5 recordings of **converted** users (what does success look like? — confirms the happy path works)
- 10 recordings of **engaged but didn't convert** users (high time-on-page, multiple section visits, but no CV — the most actionable cohort)
- 5 recordings of **rage / dead click sessions** (specific friction)
- 5 recordings flagged with **JavaScript errors / form errors** (Clarity surfaces these directly)
- 5 recordings from **paid traffic** (UTM source = ad — these are the most expensive sessions; failing them is most costly)

For each watched recording, extract: section reached, friction events, drop-off moment, and any verbatim signal (in some Clarity setups, user agent strings reveal context).

WHY recording sampling: 100 recordings × 90 seconds each = 2.5 hours. 25 strategic recordings yields 80% of the insight in 30 minutes.

### Step 7. Cross-reference with funnel data

Pull the GA4 (or equivalent) funnel for the same time window:

- Sessions → reached pricing section → reached form → submitted form → confirmed
- Compute drop-off rate at each step
- Find the LARGEST drop. That's the section that, if fixed, has the biggest leverage.
- Cross-reference: if 40% drop at "reached form → submitted", that's a form issue (length, fields, error states). If 60% drop at "reached pricing → reached form", that's a pricing or trust issue.

WHY funnel + heatmap together: funnels say WHERE users leave; heatmaps say WHY. Either alone misleads.

### Step 8. Synthesize into prioritized findings

Each finding gets:

```json
{
  "id": "f01",
  "severity": "high | medium | low",
  "sectionId": "hero | pricing | form | ...",  // from ia.json
  "observation": "Mobile users tap the section heading 'なぜ選ばれるのか' 47 times across 1,240 sessions (3.8%). Heading is not interactive.",
  "interpretation": "Heading uses underline + bold styling that mimics a link. Users expect a click to expand or scroll.",
  "evidence": {
    "deadClicks": 47,
    "sessions": 1240,
    "device": "mobile",
    "recordings": ["sess_abc123", "sess_def456"]
  },
  "estimatedImpactOnCVR": "small to medium (~1-2% CVR lift if removed friction)",
  "recommendedFix": "Restyle heading to remove link-like affordance (no underline; flat weight). Alternative: make it an actual expand toggle.",
  "owner": "design-system-builder + lp-coder-html for restyle; ui-microinteraction-designer if becoming interactive",
  "feedsBackTo": "iteration-planner"
}
```

WHY include `estimatedImpactOnCVR`: not all findings deserve the same urgency. A dead-click hotspot affecting 4% of mobile users is worth a 30-min fix; a single rage-click cluster from 12 sessions over 6 weeks is noise.

Prioritize by severity × frequency × CV proximity. CV proximity matters: friction at the form is more costly than friction at the FAQ.

### Step 9. Generate hypotheses for the test backlog

The findings that warrant validation (rather than direct fixes) should be added to the A/B test backlog. For each high-severity / uncertain-fix finding, draft a hypothesis in the same format `ab-test-planner` uses:

```json
{
  "id": "ht01",
  "name": "Move primary CTA above fold on mobile",
  "fromFinding": "f02",
  "hypothesis": "If we move the primary CTA above 600px on mobile, then primary CVR will rise because 28% of mobile users never scroll deep enough to see the current CTA position (per scroll map).",
  "currentVariant": "CTA at scroll depth ~70%",
  "testVariant": "CTA in hero block + duplicated at current position",
  "expectedLift": "+5% to +15% mobile CVR"
}
```

WHY route to test backlog rather than direct ship: behavioural data is correlational. Sometimes the "fix" makes things worse (e.g. moving the CTA up reduces below-fold scroll engagement, hurting overall CVR). A/B test the medium-severity findings; ship the obvious ones (broken UI, bugs) directly.

### Step 10. Write `heatmap-analysis.json`

Create `lp-workspace/08-cro/` if missing. Write:

```json
{
  "dataSource": {
    "tool": "Microsoft Clarity",
    "exportFile": "clarity-export-2026-05-15.csv",
    "windowStart": "2026-04-01",
    "windowEnd": "2026-05-15",
    "totalSessions": 1240,
    "confidenceLevel": "high"
  },
  "topLevelSignals": {
    "p50ScrollDepth": 0.62,
    "deadClickRate": 0.117,
    "rageClickRate": 0.026,
    "quickBackRate": 0.054,
    "primaryCVR": 0.024,
    "primaryFunnelLargestDrop": {"step": "reached form → submitted", "dropRate": 0.42}
  },
  "findings": [ /* from Step 8 */ ],
  "hypothesesForTesting": [ /* from Step 9 — feed to ab-test-planner */ ],
  "directFixesRecommended": [ /* high-confidence non-test changes */ ],
  "feedsBackTo": ["iteration-planner", "ab-test-planner"]
}
```

Back up any existing file. Ensure `08-cro/` exists.

### Step 11. Report back

Tell the user:
- File written: `lp-workspace/08-cro/heatmap-analysis.json`
- Data window and confidence level
- Top 3 findings, one line each, with severity
- Largest funnel drop step
- How many findings are direct fixes vs new A/B test hypotheses
- Next recommended skills: `iteration-planner` (consumes direct fixes) and `ab-test-planner` (consumes new hypotheses, prepends to the roadmap)

## Output

**File written:** `lp-workspace/08-cro/heatmap-analysis.json`

Required keys: `dataSource`, `topLevelSignals`, `findings`, `hypothesesForTesting`, `directFixesRecommended`, `feedsBackTo`. Each finding MUST have `id`, `severity`, `sectionId`, `observation`, `interpretation`, `evidence`, `estimatedImpactOnCVR`, `recommendedFix`.

## Quality checks

Before declaring done:
- [ ] Data sufficiency check passed (sessions ≥ 200, window ≥ 14 days) OR insufficient-data warning is explicitly recorded with confidenceLevel = "low"
- [ ] Every finding references a `sectionId` that exists in `ia.json` (no orphan sections; no "the top")
- [ ] Every finding distinguishes `observation` (the data) from `interpretation` (the diagnosis) — these are separate fields
- [ ] Every finding includes evidence counts (clicks, sessions, recordings cited by ID where possible)
- [ ] Funnel cross-reference is present — heatmap signals without funnel context are weaker
- [ ] Recordings sample covers converted + engaged-non-converted + rage + error + paid-traffic cohorts (not just one)
- [ ] Findings are prioritized by impact × frequency × CV proximity, not by chronological order in the export
- [ ] Direct fixes and test hypotheses are SEPARATED (don't ship correlational findings; do ship broken UI)
- [ ] Owners are named per finding so iteration-planner can route work
- [ ] Mobile and desktop findings are both represented if the LP serves both
- [ ] If `heatmap-analysis.json` existed before, `.backup` exists

If any check fails, do NOT report success.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/lp-information-architect/SKILL.md` — provides section IDs every finding is tagged to
- `skills/analytics-installer/SKILL.md` — installs Clarity/Hotjar that produces the data this skill reads
- `skills/conversion-tracking-setup/SKILL.md` — provides Clarity custom tags used to filter recordings
- `skills/ab-test-planner/SKILL.md` — consumes `hypothesesForTesting` from this analysis
- `skills/iteration-planner/SKILL.md` — consumes `directFixesRecommended` for the next sprint
- `skills/conversion-flow-designer/SKILL.md` — referenced for expectedClickRate baselines
- Microsoft Clarity docs: https://learn.microsoft.com/en-us/clarity/
- Hotjar export reference: https://help.hotjar.com/
- Funnel analysis with GA4: https://support.google.com/analytics/answer/9327974
