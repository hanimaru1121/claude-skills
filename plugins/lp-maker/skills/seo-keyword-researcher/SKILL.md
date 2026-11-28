---
name: seo-keyword-researcher
description: >
  This skill should be used when the user wants a structured SEO keyword map for the landing page — a primary keyword, supporting long-tails, LSI semantic terms, search-intent classification, competitor keyword extraction, and a section-by-section mapping that tells downstream skills which keyword belongs in which slot (H1, H2, body). Triggers include "SEO", "キーワード", "キーワード調査", "KW", "KW調査", "検索意図", "search intent", "keyword research", "long-tail", "LSI", "lsi keywords", "競合キーワード", "ロングテール", or when the orchestrator (`lp-maker`) reaches Tier 6 Step 1. Note that it produces pattern-based estimates only and does not call Ahrefs/SEMrush/GKP — the user verifies volumes there. Make sure to use this skill BEFORE `on-page-seo`, `schema-markup-generator`, and `content-seo-writer`, because every downstream Tier 6/7 skill depends on this keyword map.
---

# seo-keyword-researcher

This skill produces the keyword foundation for the entire SEO + LLMO stack. Every downstream skill — on-page meta, structured data, content rewrite, FAQ for AI answer engines — needs to know which single primary keyword the page targets, which 5–15 supporting long-tails reinforce it, which LSI terms give the body semantic depth, and which keyword belongs in which section. Without this map, SEO becomes guesswork: the title tag chases one phrase, the H1 chases another, the body never reinforces either, and the page ends up ranking for nothing.

This skill does NOT access live keyword volume data. Real search volumes require Ahrefs, SEMrush, Google Keyword Planner, or similar — all behind auth and most behind a paywall. Instead, this skill uses pattern-based estimation (length, modifier specificity, commercial intent signals) to assign `high` / `medium` / `low` bands, and explicitly tells the user to verify the priorities against real data before committing budget to content. The intent classification, semantic clustering, and section mapping are deterministic from the brief + persona + value-prop inputs and ship as the canonical artifact.

## When to use this skill

Run this skill when:
- `lp-workspace/00-brief.json` exists
- `lp-workspace/01-analysis/value-prop.json` exists
- `lp-workspace/01-analysis/personas.json` exists
- The orchestrator (`lp-maker`) reaches Tier 6 Step 1
- The user says "SEOキーワード調査して" / "KW調査" / "検索意図を分類して" / "do keyword research" / "what should this LP target"

Do NOT use this skill when:
- Required inputs are missing — halt and route to the owning upstream skill
- The user wants on-page meta optimization (title/description/H1) — that's `on-page-seo`
- The user wants FAQ designed for AI answer engines — that's `aeo-faq-generator` (Tier 7)
- The user already has a `keywords.json` they want to edit one entry of — edit directly

## Inputs

Required:
1. `lp-workspace/00-brief.json` — `business.productOrService`, `business.industry`, `project.language`, `target.geography`. WHY: the primary keyword is anchored in what the product is and where it is sold; without these, recommendations are generic.
2. `lp-workspace/01-analysis/value-prop.json` — USP, benefit hierarchy, differentiation axes. WHY: supporting keywords ride on the same axes the value prop chose; if the USP is "fastest" then "速い" / "短時間" / "即日" become high-priority long-tails.
3. `lp-workspace/01-analysis/personas.json` — JTBD, pain phrasing, vocabulary. WHY: personas determine the actual search-box phrasing visitors use. A B2B exec searches differently from a SMB owner even for the same problem.

Optional (read if present):
4. `lp-workspace/01-analysis/competitors.json` — competitor LPs, their visible titles/H1s, the keywords they appear to be targeting. WHY: lets us include `competitorKeywords` and avoid head-to-head losses on terms a stronger competitor owns.
5. `lp-workspace/02-strategy/copy.json` — if copy has already been written, extract the natural keyword phrases the copywriter chose. WHY: alignment so the keyword map and the copy reinforce each other.

If any required input is missing, halt with routing:

```
SEOキーワード調査には以下が必要です：
- lp-workspace/00-brief.json [✓ or 不足 → lp-brief-intake]
- lp-workspace/01-analysis/value-prop.json [✓ or 不足 → value-proposition-designer]
- lp-workspace/01-analysis/personas.json [✓ or 不足 → target-persona-builder]
オプション:
- lp-workspace/01-analysis/competitors.json (なくても可、あれば競合KWを抽出)
```

## Process

### Step 1. Validate inputs and load context

Read brief, value-prop, personas (and competitors if present). Confirm `business.productOrService`, `project.language`, and at least one persona with stated pains / desires exist. WHY validate first: an empty pain list means we have no idea what the user is actually searching for, and the resulting KWs would be the product owner's vocabulary, not the visitor's.

### Step 2. Derive the main keyword

The main keyword is ONE phrase the page is built to rank for. It must satisfy all of:
- Names the product category in the visitor's vocabulary (NOT the company's internal jargon).
- Has commercial or transactional intent (someone in the visitor's stage is ready to compare/buy), unless the brief explicitly targets top-of-funnel informational.
- Reasonable competition for the site's likely authority (a brand-new site cannot rank for "クレジットカード"; it might rank for "副業向け 法人クレジットカード 審査甘い").
- 2–4 tokens for Japanese (e.g. "AI 議事録 自動化"); 2–5 words for English ("ai meeting notes for sales").

Derivation rule: start from `business.productOrService`, narrow by the persona's situation modifier (industry / role / size / region), and confirm by checking that someone in that persona would type this into a search box.

WHY one main keyword and not three: the title tag, H1, and canonical URL all compete for a single dominant phrase. Ranking #1 for one phrase outperforms ranking #6 for three.

### Step 3. Generate supporting long-tail keywords (5–15)

For each persona pain or desire, generate 1–3 long-tail variants that include or are clearly downstream of the main keyword. Use these modifier families:
- **Situation**: "個人事業主向け", "中小企業向け", "for solo founders", "for HR teams"
- **Intent qualifier**: "比較", "おすすめ", "ランキング", "vs", "alternatives"
- **Outcome**: "効率化", "コスト削減", "save time", "reduce churn"
- **Constraint**: "無料", "月額", "オンプレ可", "no credit card", "self-hosted"
- **Format**: "やり方", "始め方", "how to", "guide", "tutorial" (informational intent)
- **Decision stage**: "事例", "口コミ", "評判", "reviews", "case study"

Aim for 5–15 total. Each one inherits intent from its modifier (see Step 4). Avoid near-duplicates; "AI 議事録 ツール" and "AI 議事録 アプリ" are usually one keyword to Google.

WHY 5–15: under 5 and the body has nothing to weave; over 15 and you signal topical incoherence (the page tries to rank for everything and ranks for nothing).

### Step 4. Classify search intent per keyword

For each keyword (main + supporting), assign exactly one intent from the schema enum:
- **informational** — looking to learn ("AI 議事録 とは", "what is meeting note ai"). Triggers featured snippets and AI Overviews. CV rate is lowest but volume is highest.
- **navigational** — looking for a specific brand/site ("Notion ログイン", "tl;dv pricing"). Don't target unless the brand IS you.
- **commercial** — comparing options before buying ("AI 議事録 比較", "best meeting note ai"). HIGH-VALUE for LPs.
- **transactional** — ready to act ("AI 議事録 申し込み", "tl;dv free trial"). HIGHEST CV intent.

WHY classification matters: it tells `on-page-seo` what tone to put in the meta description (a transactional KW wants the CTA verb up front; an informational one wants the benefit up front) and tells `content-seo-writer` how comprehensively to answer (informational KWs demand exhaustive content; transactional KWs demand fast-to-action content).

### Step 5. Generate LSI (latent semantic indexing) keywords

LSI keywords are semantically related terms — NOT synonyms, NOT modifiers, but the supporting vocabulary that signals topical depth. If the main KW is "AI 議事録 ツール", LSI includes "文字起こし", "話者分離", "Zoom 連携", "要約", "アクションアイテム". These don't rank the page by themselves; they tell Google "this page actually knows about meeting notes, not just keyword-stuffs the phrase."

Generate 10–25 LSI terms. Source them from:
- Subtopics implied by the value-prop benefit list
- Technical terms a knowledgeable user would expect
- Adjacent solutions / categories the visitor might also consider
- Glossary terms from the industry

WHY LSI: BERT/MUM-era Google grades pages on topical comprehensiveness, not keyword count. A page about meeting notes that never mentions "transcription" or "speaker diarization" reads as thin to the model.

### Step 6. Extract competitor keywords (if competitors.json exists)

If `01-analysis/competitors.json` is present, read each competitor entry's `title`, `h1`, `metaDescription`, `headings`. Extract the noun phrases each competitor appears to be targeting. Cluster them. Include in `competitorKeywords` array.

For each competitor keyword, decide:
- **steal** — competitor ranks but their content is weak; we can do better
- **avoid** — competitor has deep moat (DR, backlinks, brand); pick a flanking long-tail
- **flank** — modify with a persona/situation modifier the competitor doesn't address

Note the decision in the `notes` field of the corresponding `keywordMap` entry, not in a separate competitor decision tree (keeps the schema flat).

WHY: skipping this step means we may walk into a fight we cannot win. Better to know the battlefield.

### Step 7. Estimate volume / competition bands (pattern-based)

Without live data, use heuristics to assign `searchVolume` band:
- **high**: 1–2 token generic terms ("CRM", "AI") — almost always high volume
- **medium**: 2–4 tokens with one modifier ("CRM 比較", "AI 議事録 ツール")
- **low**: 4+ tokens, persona-specific ("製造業向け CRM 比較 中小企業") — low volume but HIGH CV

For `competition`, use:
- **high**: terms major SaaS players or media sites likely dominate
- **medium**: typical commercial intent terms
- **low**: long-tail / niche / very-specific terms

LABEL the estimates clearly in `notes` ("pattern-estimate; verify in Ahrefs/SEMrush/GKP"). The user MUST verify before committing to a content plan.

WHY band, not number: a precise wrong number is worse than an admitted estimate. The schema accepts string ("high"/"medium"/"low" or actual number) — use the bands.

### Step 8. Assign priority and target section

`priority` is 1–5 (5 = highest). Rules:
- Main keyword → 5
- Top 3 supporting KWs with commercial/transactional intent that match the persona's stage → 4
- Remaining supporting KWs → 3
- LSI-adjacent KWs that may rank as secondary → 2
- Defensive / flanking KWs → 1

`targetSection` is the page section ID (matching `02-strategy/ia.json` section IDs if available, otherwise generic):
- Main KW → `hero` (specifically the H1)
- Strong supporting → `hero-sub`, `benefits`, `features`, `how-it-works`
- Informational KWs → `faq`, `comparison`, `body`
- Decision-stage KWs → `pricing`, `testimonials`, `case-studies`
- Defensive KWs → `footer`, `comparison-table`

WHY map keyword → section: prevents the most common SEO mistake — every keyword sprinkled randomly across the page. Mapping forces intent: the H1 commits to the main KW, the H2 hierarchy commits to the supporting KWs, the body commits to LSI depth.

### Step 9. Construct the search intent summary

Fill the top-level `searchIntent` object:
- `primary` — the intent of the main keyword (one of the four enum values)
- `modifiers` — the modifier families this LP leans on ("commercial-comparison", "persona-specific", "outcome-focused")

WHY: gives `on-page-seo` and `content-seo-writer` a one-glance summary of the LP's strategic intent without re-deriving from each entry.

### Step 10. Write `lp-workspace/06-seo/keywords.json`

Conform to `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/keywords.schema.json`:

```json
{
  "mainKeyword": "AI 議事録 ツール",
  "keywordMap": [
    {
      "keyword": "AI 議事録 ツール",
      "intent": "commercial",
      "searchVolume": "high",
      "competition": "high",
      "priority": 5,
      "targetSection": "hero",
      "notes": "Main KW. H1 commits to this phrase. pattern-estimate; verify in Ahrefs/SEMrush/GKP."
    },
    {
      "keyword": "AI 議事録 ツール 比較",
      "intent": "commercial",
      "searchVolume": "medium",
      "competition": "medium",
      "priority": 4,
      "targetSection": "comparison",
      "notes": "Decision-stage; competitor flanking. pattern-estimate."
    },
    {
      "keyword": "AI 議事録 個人事業主",
      "intent": "commercial",
      "searchVolume": "low",
      "competition": "low",
      "priority": 4,
      "targetSection": "benefits",
      "notes": "Persona-specific long-tail. Low volume but high CV. pattern-estimate."
    },
    {
      "keyword": "議事録 自動化 とは",
      "intent": "informational",
      "searchVolume": "medium",
      "competition": "medium",
      "priority": 2,
      "targetSection": "faq",
      "notes": "Top-of-funnel; suited to FAQ entry. pattern-estimate."
    }
  ],
  "longTail": [
    "AI 議事録 ツール 無料",
    "Zoom 議事録 自動化",
    "Teams 議事録 文字起こし"
  ],
  "lsiKeywords": [
    "文字起こし",
    "話者分離",
    "要約",
    "アクションアイテム",
    "タイムスタンプ",
    "Zoom 連携",
    "Teams 連携",
    "Slack 連携"
  ],
  "competitorKeywords": [
    "tl;dv 代替",
    "Otter.ai 日本語"
  ],
  "searchIntent": {
    "primary": "commercial",
    "modifiers": ["commercial-comparison", "persona-specific", "tool-integration"]
  }
}
```

If `lp-workspace/06-seo/keywords.json` already exists, copy to `keywords.json.backup` before overwriting (workspace convention).

### Step 11. Report back

```
SEOキーワード調査が完了しました：
メインKW: [primary keyword]
KWマップ: [N] 件 (Main 1 + Supporting [N-1])
ロングテール: [M] 件
LSI: [K] 件
競合KW: [J] 件 (competitors.json から抽出)
検索意図: [primary intent] / modifiers: [list]

セクション配置:
  hero (H1): [main KW]
  H2/サブセクション: [supporting KWs]
  body (LSI): [LSI count] 語を散布
  FAQ: [informational KWs]

重要: search volume / competition は推定値です。
Ahrefs / SEMrush / Google Keyword Planner で実数を確認してください。

出力: lp-workspace/06-seo/keywords.json
次のステップ: on-page-seo → schema-markup-generator → content-seo-writer
```

## Output

**File written:** `lp-workspace/06-seo/keywords.json` conforming to `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/keywords.schema.json`.

**Fields populated:**
- `mainKeyword` — string, the single primary phrase
- `keywordMap[]` — keyword, intent, searchVolume (band), competition (band), priority 1–5, targetSection, notes
- `longTail[]` — auxiliary long-tail terms
- `lsiKeywords[]` — 10–25 semantically related vocabulary terms
- `competitorKeywords[]` — phrases competitors target (from `competitors.json` if present)
- `searchIntent` — primary intent + modifier list

## Quality checks

Before declaring done:
- [ ] Exactly ONE `mainKeyword` — not a list
- [ ] `keywordMap` contains the main keyword with `priority: 5`
- [ ] Total `keywordMap` entries: main + 5–15 supporting
- [ ] Every `keywordMap` entry has `intent` from the schema enum
- [ ] Every `keywordMap` entry has `priority` 1–5 and `targetSection`
- [ ] `lsiKeywords` has 10–25 entries; none duplicate keywordMap entries
- [ ] `searchIntent.primary` matches the main keyword's intent
- [ ] If `competitors.json` exists, `competitorKeywords` is populated (≥ 3 entries) with decisions noted
- [ ] Every `searchVolume` / `competition` value is a band ("high"/"medium"/"low") OR an explicit number with note
- [ ] At least one `notes` field warns "pattern-estimate; verify in Ahrefs/SEMrush/GKP"
- [ ] `targetSection` values are real IA section IDs if `ia.json` exists; generic otherwise
- [ ] JSON validates against `keywords.schema.json`
- [ ] If overwriting prior file, `.backup` exists

If any check fails, do NOT report success — fix it.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/keywords.schema.json` — exact JSON shape required
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/lp-brief-intake/SKILL.md` — upstream; source of business/project/target
- `skills/value-proposition-designer/SKILL.md` — upstream; USP and benefit axes
- `skills/target-persona-builder/SKILL.md` — upstream; persona vocabulary
- `skills/competitor-lp-analyzer/SKILL.md` — optional upstream; competitor visibility
- `skills/on-page-seo/SKILL.md` — downstream; consumes the mapping for title/meta/H1/H2
- `skills/schema-markup-generator/SKILL.md` — downstream; uses keywords for FAQ schema
- `skills/content-seo-writer/SKILL.md` — downstream; uses LSI for E-E-A-T body rewrite
- `skills/aeo-faq-generator/SKILL.md` — downstream (Tier 7); uses informational KWs for AI answer engines
- External tools the user should consult for real volumes:
  - Ahrefs Keywords Explorer
  - SEMrush Keyword Magic Tool
  - Google Keyword Planner
  - Google Search Console (existing site data)
