---
name: lp-brief-intake
description: >
  This skill should be used when the user wants to start a new landing page project from any form of input — uploaded spec sheets, business plans (PDF/docx/txt), reference URLs, or free-text instructions like "ヨガスタジオの集客LP作って" or "make me an LP for X targeting Y". It parses whatever the user provides, extracts structured fields, asks ONLY for the missing required fields, and writes the canonical `lp-workspace/00-brief.json` that every downstream lpb48 skill reads. Make sure to use this skill whenever the user mentions "ブリーフ", "intake", "要件整理", "LP始めたい", "新しいLP", "this is the spec", "ここに事業計画", "make a brief", or whenever any other lpb48 skill is invoked without a `00-brief.json` already in the workspace. If a complete `00-brief.json` already exists and the user just wants to edit one field, prefer in-place editing over re-running the full intake.
---

# lp-brief-intake

This skill is the entry point of the lpb48 pipeline. It takes ANY form of user input (a PDF, a chat sentence, a competitor URL, a Notion link, a half-written spec) and produces a single, canonical, schema-valid `lp-workspace/00-brief.json`. That JSON is the single source of truth read by every downstream skill — competitor analysis, persona building, copywriting, design, code, SEO, QA — so getting the brief right is the highest-leverage moment in the whole pipeline. A wrong assumption captured here propagates 40+ skills downstream.

## When to use this skill

Run this skill when:
- The user has just asked to build an LP and there is no `lp-workspace/00-brief.json` yet
- The user uploads a spec, business plan, or any document that looks like LP input
- The orchestrator (`lpb48`) calls it as Step 2 of the pipeline
- The user explicitly says "ブリーフを作って" / "let's set up the brief"

Do NOT use this skill when:
- A complete, valid `00-brief.json` already exists and the user wants only to edit one field (edit the file directly)
- The user is asking conceptual questions about briefs rather than asking for one

## Inputs

Read whatever is available in this priority order — the goal is to extract as much as possible silently BEFORE asking the user anything:

1. **Files attached to the conversation** — PDF, docx, txt, md, pptx. Use the appropriate skill (`anthropic-skills:pdf`, `anthropic-skills:docx`, `anthropic-skills:pptx`) to extract text. WHY: the user already encoded their intent in these files; re-asking is rude and wastes their time.
2. **URLs the user pasted** — fetch with WebFetch. Categorize: business own site (extract product info), competitor (will be passed to competitor-lp-analyzer), reference (will be passed to reference-site-cloner). WHY: URLs are dense with information the user expects you to mine.
3. **Free-text in the chat history** — every sentence the user wrote about what they want. WHY: brief details are often scattered across multiple chat turns.
4. **Existing `lp-workspace/00-brief.json`** (if continuing a project) — load as starting point; do not discard user-set values when re-running. WHY: re-runs should add detail, not erase prior decisions.

If NOTHING is available except a one-line request ("LP作って"), proceed straight to the question loop — but keep it short and focused.

## Process

### Step 1. Survey what already exists

Before doing anything else, check:
- Does `lp-workspace/` exist? If not, create it.
- Does `lp-workspace/00-brief.json` exist? If yes, read it. Tell the user "既存ブリーフを更新します" and merge new inputs into it instead of overwriting silently. WHY: silent overwrites destroy prior context the user spent time providing.
- List any attached files, pasted URLs, and the chat history relevant to this project.

### Step 2. Read the schema

Read `${CLAUDE_PLUGIN_ROOT}/skills/lpb48/references/schemas/brief.schema.json` — this is the contract. Note the required fields:
- `project` (name, language, deliveryFormat) + optional deadline/budget
- `business` (industry, productOrService, uniqueValue) + optional priceModel/companyName/brandTone
- `target` (primaryPersona) + optional demographics/painPoints/goals
- `goal` (primaryCV, kpi) + optional secondaryCV/trafficSource
- `constraints` (no top-level required fields, but mustHave/mustNotHave/competitors/references/brandAssets/regulatoryDomain are all important downstream)
- `constraints.brandAssets` — ask whether the user has photos and a logo they can use (exterior, interior, products, food, staff, work in progress) and where they are. WHY: real photos are the single biggest lever on how good the page looks; knowing early lets `image-asset-planner` build around them instead of generic images.

WHY rereading the schema each run: the schema is the contract every downstream skill validates against. If you skip a required field, downstream skills will fail or guess wrong.

### Step 3. Extract structured fields from provided inputs

For each file/URL/text input, attempt to populate the brief object. Be conservative:
- Only fill a field if the source text clearly supports it
- Quote the source snippet in a working notes section so you can show your reasoning if asked
- Do NOT invent values to "complete" the brief — missing fields are fine; the next step handles them

Common extraction patterns:
- "ヨガスタジオ" / "yoga studio" → `business.industry` = "フィットネス/ウェルネス", `business.productOrService` = "ヨガレッスン"
- A pricing page → `business.priceModel`
- "急いでます" / "next week" → flag for deadline question
- "20-30代女性" → `target.demographics`, draft `target.primaryPersona`
- "問い合わせを増やしたい" / "lead generation" → `goal.primaryCV` = "問い合わせ"
- Default `project.language` to the language the user is writing in (Japanese chat → "ja")
- Default `project.deliveryFormat` to "static-html" unless the user mentioned Next.js, Astro, etc. — but VERIFY before saving

### Step 4. Identify the gaps that matter

After extraction, list which REQUIRED fields are still empty. Required fields per the schema are:
- `project.name`, `project.language`, `project.deliveryFormat`
- `business.industry`, `business.productOrService`, `business.uniqueValue`
- `target.primaryPersona`
- `goal.primaryCV`, `goal.kpi`

Also flag HIGH-VALUE optional fields that downstream skills heavily depend on:
- `constraints.competitors` (powers competitor-lp-analyzer)
- `constraints.references` (powers reference-site-cloner)
- `constraints.regulatoryDomain` (powers legal-compliance-checker — critical for 薬機法/景表法)
- `business.brandTone` (powers copywriting and design)
- `target.painPoints` and `target.goals` (powers persona builder, value-prop, copy)

WHY this gap analysis matters: asking 20 questions at once exhausts the user. Asking the wrong 3 produces a hollow brief. Identify the smallest set of questions that unblocks downstream skills.

### Step 5. Ask only the gaps — in small batches

Use AskUserQuestion to fill gaps. RULES:
- **Always show the draft brief first, in the same message as the questions** — the Step 6 summary format, with what you already know and your proposed defaults marked (e.g. ★ = assumed, change if wrong). Never send a bare list of questions. WHY: the user should see what you understood before answering; it also turns many questions into "OK or correct the ★ lines".
- If the user said the conditions are settled (「条件はこれで決まり」 etc.), fill the remaining gaps with stated defaults (★) and ask only what cannot be guessed (usually photos/logo), in one batch.
- Ask 1–4 questions per batch, never 10+. WHY: human working memory is limited; long forms cause skipping.
- Lead with the most consequential missing field (usually `business.uniqueValue` or `goal.primaryCV`). WHY: these reshape downstream decisions the most.
- For each question, provide 3–5 sensible options as buttons so the user can answer in one tap when applicable. Always include a free-text option.
- If a field has a strong default you can infer (e.g. `project.language` = "ja" because the user is chatting in Japanese), STATE the default and let them override, instead of asking blindly.
- Group related questions in one batch (e.g. CV + KPI together).
- After each batch, re-evaluate: maybe an answer made another question unnecessary.

Example batch structure (Japanese project):
- Batch 1: 業種/プロダクト（unknown時のみ）+ 一番の強み
- Batch 2: 主要CV + KPI目標値
- Batch 3: メインターゲット像
- Batch 4: 競合・参考LP（URL）+ 規制領域

If the user gives a vague answer ("普通な感じ"), follow up with a concrete option list rather than guessing.

### Step 6. Confirm before writing

Once all required fields are filled, present a CONCISE summary (not the raw JSON) to the user. Format example:

```
ブリーフの概要をご確認ください：

【プロジェクト】 [name] / [language] / [deliveryFormat]
【事業】 [industry] / [productOrService]
【強み】 [uniqueValue]
【ターゲット】 [primaryPersona]
【ゴール】 [primaryCV] (KPI: [kpi])
【参考】 [references の件数]件 / 【競合】 [competitors の件数]件
【規制領域】 [regulatoryDomain] (あれば)

この内容で進めて問題ありませんか？修正したい箇所があれば教えてください。
```

WHY confirm: the brief becomes the single source of truth for 40+ downstream skills. A 30-second confirmation here saves hours of rework if a field is wrong.

If the user says "OK" / "進めて" → proceed. If they request edits, apply them and re-confirm only the changed parts.

### Step 7. Write the file

Write `lp-workspace/00-brief.json`:
- If a previous version exists, back it up to `lp-workspace/00-brief.json.backup` BEFORE overwriting. WHY: the workspace-schema rules require this; lets the user roll back.
- Include `rawInputs` pointing back to the source files/URLs/text so downstream skills can re-read original context if needed.
- Pretty-print with 2-space indent for human readability.

### Step 8. Report back

Tell the user EXACTLY:
- Which file was written (`lp-workspace/00-brief.json`)
- Which fields are filled
- Which OPTIONAL fields are still empty (so they know what downstream skills will skip — e.g. "competitor-lp-analyzerは競合URL未指定のためスキップされます")
- The recommended next step (usually: "次に `lpb48` または分析フェーズのスキルを呼んでください")

## Output

**File written:** `lp-workspace/00-brief.json`

**Schema:** must validate against `${CLAUDE_PLUGIN_ROOT}/skills/lpb48/references/schemas/brief.schema.json`.

The JSON MUST include the top-level keys: `project`, `business`, `target`, `goal`, `constraints`, and SHOULD include `rawInputs` when source materials were provided.

## Quality checks

Before declaring done, verify:
- [ ] File parses as valid JSON
- [ ] Every `required` field listed in `brief.schema.json` has a non-empty value
- [ ] `project.deliveryFormat` is one of: `static-html`, `nextjs`, `astro`, `hybrid`
- [ ] `project.language` is a real language code or name the downstream copywriter can act on
- [ ] No placeholder strings like "TBD" / "未定" remain in required fields (use AskUserQuestion to resolve instead)
- [ ] If competitors/references arrays contain URLs, the URLs look syntactically valid
- [ ] If `constraints.regulatoryDomain` mentions 薬機法 / 景表法 / 特商法 / 医療広告 / 金融, flag this clearly in the user-facing summary so legal-compliance-checker can be invoked confidently later
- [ ] Old `.backup` file exists if you overwrote a prior brief

If any check fails, do NOT report success — fix it or re-prompt the user.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lpb48/references/schemas/brief.schema.json` — the schema this file MUST conform to
- `${CLAUDE_PLUGIN_ROOT}/skills/lpb48/references/workspace-schema.md` — overall workspace conventions (backup rules, reporting rules)
- `skills/lpb48/SKILL.md` — the orchestrator that calls this skill as Step 2 and reads its output
- `skills/competitor-lp-analyzer/SKILL.md` — downstream consumer of `constraints.competitors`
- `skills/reference-site-cloner/SKILL.md` — downstream consumer of `constraints.references`
- `skills/target-persona-builder/SKILL.md` — downstream consumer of `target.*`
- `skills/value-proposition-designer/SKILL.md` — downstream consumer of `business.uniqueValue`
