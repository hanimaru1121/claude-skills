---
name: lp-strategy-planner
description: >
  This skill should be used when the user wants to define the strategic foundation of a landing page — what success means in measurable terms and what story the page must tell. Triggers include "LP戦略を立てて", "design LP strategy", "CVを定義して", "KPI設計", "narrative arc", "ストーリー設計", "メッセージ階層", "プランニング", or when the orchestrator (`lp-maker`) reaches Step 3 (post-analysis, pre-IA). It reads `00-brief.json`, `01-analysis/personas.json`, and `01-analysis/value-prop.json`, then produces `02-strategy/strategy.json` — the document every downstream skill (IA, copy, design, code, SEO) bases its choices on. Make sure to use this skill whenever any Tier 2+ skill is about to run without a `strategy.json` already present, or whenever the user wants to revisit the CV definition, KPI targets, or the hook→promise→proof→ask arc.
---

# lp-strategy-planner

This skill is the "general's plan" for the landing page. Every later skill — information architecture, copywriting, design, coding, SEO, CRO — makes choices based on what is written in `strategy.json`. If the primary CV is defined badly, every CTA on the page is pointed at the wrong target. If the narrative arc is incoherent, no amount of polish in copy or design will save the LP. Spend disciplined effort here so the entire downstream pipeline has a clean target to optimize against.

## When to use this skill

Run this skill when:
- `lp-workspace/00-brief.json`, `01-analysis/personas.json`, and `01-analysis/value-prop.json` all exist, and `02-strategy/strategy.json` does not exist yet
- The orchestrator (`lp-maker`) calls Tier 2 Step 1
- The user explicitly asks "CVをちゃんと定義して" / "let's pin down KPIs" / "LPのストーリーを設計して"
- A previous strategy needs revision (pricing changed, traffic source changed, target persona pivoted)

Do NOT use this skill when:
- Upstream files are missing — halt and route the user to `lp-brief-intake`, `target-persona-builder`, or `value-proposition-designer` first
- The user only wants to tweak copy or layout (use `copywriting-generator` or `lp-information-architect` instead)

## Inputs

Required upstream files (halt with a clear message if any are missing):

1. `lp-workspace/00-brief.json` — pulls `goal.primaryCV`, `goal.kpi`, `goal.trafficSource`, `business.uniqueValue`, `constraints.competitors`. WHY: the brief is the ground truth of what the business wants. Strategy that ignores it is fiction.
2. `lp-workspace/01-analysis/personas.json` — pulls primary persona's awareness stage, pains, goals, objections. WHY: a CV target and narrative that don't match where the persona is in their journey will not convert.
3. `lp-workspace/01-analysis/value-prop.json` — pulls USP, benefit hierarchy, competitive differentiators. WHY: the narrative's promise and proof must connect to the value proposition the business can actually deliver.

Optional (read if present):
- `lp-workspace/01-analysis/competitors.json` — informs `competitiveAngle`
- `lp-workspace/01-analysis/reference-clone.json` — informs `trafficAssumptions` if reference shares the same channel

If any required file is missing, output a halt message naming the missing file(s) and pointing to the upstream skill, then stop. Do NOT fabricate strategy from thin inputs.

## Process

### Step 1. Validate upstream and read inputs

Check existence of all three required files. If any is missing, halt:

```
戦略設計には以下のファイルが必要です：
- lp-workspace/00-brief.json [✓ または 不足]
- lp-workspace/01-analysis/personas.json [✓ または 不足]
- lp-workspace/01-analysis/value-prop.json [✓ または 不足]
不足分は対応スキル（lp-brief-intake / target-persona-builder / value-proposition-designer）を先に実行してください。
```

If all present, read all three and the schema `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/strategy.schema.json`. Read `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/lp-section-patterns.md` and `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/copywriting-frameworks.md` for context on what downstream skills will do with this output.

WHY rereading the schema each run: schema is the contract. Downstream skills validate against it. If you skip a required key, the next skill will error or guess.

### Step 2. Pin down the primary CV — with a measurable definition

The single most consequential decision in the whole pipeline. Most LPs fail because the "primary CV" is too vague to optimize against.

Process:
- Start from `brief.goal.primaryCV`. WHY: the user wrote this — respect it as a starting point, not the final form.
- Refine it into something a tracker can fire on. "問い合わせを増やしたい" → primary CV is "資料請求フォーム送信完了 (POST /api/contact 200 + thanks page hit)". WHY: a CV you cannot measure is a CV you cannot improve.
- Decide if there are 1–3 secondary CVs (e.g. メルマガ登録, SNSフォロー, デモ動画90%視聴) — these are conversions you'd accept but don't optimize headline copy around.
- Identify 1–3 micro-CVs (intermediate behaviors that predict the primary CV — e.g. 価格セクションまでスクロール, FAQクリック, シミュレーター操作). WHY: micro-CVs become the "small Yes" steps in `commitment` triggers and feed into `conversion-flow-designer`.

For each, write the measurable definition exactly as a tracking engineer would implement it. If the brief or persona implies a CV that contradicts what the business actually sells (e.g. brief says "売上向上" but persona is unaware-stage so "無料診断申込" is more realistic), flag the gap and ask the user to confirm before proceeding.

### Step 3. Define KPIs with target NUMBERS and rationale

For each KPI in the schema's `kpis` array:
- `metric` — what is being measured (CVR, CPA, リード単価, AOV, time-on-page, scroll depth, etc.)
- `target` — an actual number with units ("CVR 3.5%", "CPA ¥4,800以下", "中央値スクロール深度 65%"). NEVER write "高い" or "improvement" — those cannot be checked.
- `rationale` — one to three sentences explaining WHY this number. Anchor it to: industry benchmark (cite source if known), competitor baseline from `competitors.json`, business unit economics from `brief.business.priceModel`, or persona size.

WHY anchored numbers matter: downstream skills like `ab-test-planner` and `post-launch-monitor` will compare actual performance to these numbers. A target of "good" is unusable; a target of "CVR 3.5% — フィットネス業界平均2.1% + USPの強さ補正で1.7倍を想定" is testable.

Minimum: 1 primary KPI tied to the primary CV. Recommended: 3–5 KPIs covering acquisition (CPA/CTR), engagement (scroll, time, micro-CV), and outcome (primary CVR, LTV signal).

### Step 4. Construct the narrative arc (hook → promise → proof → ask)

Every effective LP tells one coherent story. Define the four beats:

- `hookAngle` — the first 3 seconds. The reason the visitor doesn't bounce. Tied to persona's most acute pain or most desired outcome. Format: one sentence stating the angle (e.g. "経営者の朝、未払い請求書の山に気づく瞬間の焦りに刺さる")
- `promise` — what the LP promises if they read on. Must connect directly to `value-prop.json`'s primary benefit. Format: a clear, specific promise (e.g. "請求書チェック作業を月20時間→3時間に")
- `proof` — the evidence stack you will deploy to make the promise believable. Format: a comma-separated list of proof types (e.g. "導入事例3社の数値, 金融庁準拠証明, 利用社数1,200社のソーシャルプルーフ, 創業者の元銀行員バックグラウンド")
- `ask` — the single thing you want the visitor to do, framed in the persona's language. Format: the actual CTA intent (e.g. "30秒で月間削減時間を試算してもらう（メアド不要）")

WHY all four must align: if hook talks about cost reduction but promise talks about employee satisfaction, the visitor feels jerked around. A coherent arc lets `copywriting-generator` write each section knowing what beat it serves.

### Step 5. Build the message hierarchy

The schema's `messageHierarchy` is an array of `{priority, message}` pairs. List the top 5–8 messages the LP must land, in order of priority.

Process:
- Take `value-prop.json`'s benefit hierarchy as the base list
- Reorder by what the primary persona cares about MOST (not what the business is most proud of). WHY: brand-first messaging is the most common LP mistake — the visitor doesn't care about your awards, they care about their problem.
- Compress to single short messages (≤30 chars Japanese, ≤8 words English) — these are the seeds copy will expand on.
- Priority 1 should be the hero's main claim. Priority 2–3 become sub-headlines / benefit bullets. Priority 4+ inform deeper sections.

This list is what `copywriting-generator` uses to keep every section pointed at the same north star.

### Step 6. State the competitive angle

In one to three sentences, write `competitiveAngle`: how this LP wins versus the alternatives the persona is also considering. Pull from `competitors.json` if available; otherwise use `value-prop.json`'s differentiators.

WHY explicit: every visitor is comparing. Naming the comparison axis (price / speed / specialization / trust / convenience) lets `lp-information-architect` decide whether a comparison-table section is worth the scroll, and lets `copywriting-generator` shape the proof section to attack the right axis.

### Step 7. Capture traffic-source assumptions

Fill `trafficAssumptions`:
- `primarySource` — where most traffic comes from (広告 Google/Meta/LINE / SEO / SNS有機 / メルマガ / 既存顧客 / 営業同行)
- `intentLevel` — `unaware` | `problem-aware` | `solution-aware` | `product-aware` | `most-aware` (use the same taxonomy as `ia.schema.json`)
- `deviceMix` — rough split (e.g. "mobile 70% / desktop 30%")

WHY this drives downstream choices: a cold-traffic Meta-ad LP needs Hero→Problem→Solution→ProofHero→… (long-form trust building); a hot-traffic 指名検索LP can go Hero→Pricing→CTA in three sections. `lp-information-architect` selects the section pattern from `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/lp-section-patterns.md` based on this field.

### Step 8. Write `02-strategy/strategy.json`

Construct the JSON conforming to `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/strategy.schema.json`. Validate:
- All required keys present: `objective`, `targetCV`, `kpis`, `narrative`
- `targetCV.primary` is non-empty and `primaryDefinition` is measurable
- Every KPI has all three of `metric`, `target`, `rationale`
- `narrative` has all four beats

If `02-strategy/strategy.json` already exists, back it up to `strategy.json.backup` before overwriting (workspace-schema rule).

Ensure `02-strategy/` directory exists; create if not.

### Step 9. Report back and route forward

Tell the user concisely:
- File written: `lp-workspace/02-strategy/strategy.json`
- Primary CV (with measurable definition) — one line
- Top 3 KPIs with targets
- One-line narrative summary: "[hook] → [promise] → [proof] → [ask]"
- Recommended next step: `lp-information-architect`

WHY surface the narrative at the end: this is the moment the user can catch a strategic mistake cheaply — before 5 more skills bake it in.

## Output

**File written:** `lp-workspace/02-strategy/strategy.json`

**Schema:** must validate against `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/strategy.schema.json`.

The JSON MUST include `objective`, `targetCV`, `kpis`, `narrative`, and SHOULD include `messageHierarchy`, `competitiveAngle`, `trafficAssumptions`.

## Quality checks

Before declaring done:
- [ ] File parses as valid JSON and validates against `strategy.schema.json`
- [ ] `targetCV.primary` is one specific action, NOT a vague goal ("売上向上" is not a CV; "資料請求フォーム送信" is)
- [ ] `targetCV.primaryDefinition` describes a measurable event (URL hit, button click, form submit + thanks page)
- [ ] Every KPI's `target` contains a number with units; no "高い"/"良い"/"improve"
- [ ] Every KPI's `rationale` cites a baseline (industry / competitor / business unit economics)
- [ ] `narrative` hookAngle, promise, proof, ask are mutually consistent (the proof actually supports the promise; the ask matches the hook's emotional register)
- [ ] `messageHierarchy` has at least 5 entries, ordered by persona-priority not brand-pride
- [ ] `trafficAssumptions.intentLevel` matches the persona's awareness stage from `personas.json` (mismatch is a red flag)
- [ ] If `strategy.json` existed before, `.backup` exists

If any check fails, do NOT report success.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/strategy.schema.json` — the contract this skill writes against
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/lp-section-patterns.md` — section patterns selected later based on `trafficAssumptions`
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/copywriting-frameworks.md` — frameworks copywriter will pick based on `narrative` and persona stage
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/lp-information-architect/SKILL.md` — immediate downstream consumer (reads `strategy.json` to design sections)
- `skills/copywriting-generator/SKILL.md` — uses `narrative` and `messageHierarchy` to write copy
- `skills/conversion-flow-designer/SKILL.md` — uses `targetCV.microCV` and `trafficAssumptions` to design CTA flow
