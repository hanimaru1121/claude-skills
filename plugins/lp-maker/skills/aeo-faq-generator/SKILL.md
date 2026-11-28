---
name: aeo-faq-generator
description: >
  This skill should be used when the user wants a comprehensive FAQ section generated for the landing page that is optimized for both Google Featured Snippets / People Also Ask AND LLM answer extraction (ChatGPT, Perplexity, Claude with web, Google AI Overviews) — generating 10–25 buyer-stage and research-stage questions in real search-query phrasing, with 40–60 word direct answers, FAQPage Schema.org JSON-LD, and HTML injection. Triggers include "AEO", "Answer Engine Optimization", "FAQ作って", "FAQ生成", "よくある質問", "Featured Snippet狙い", "PAA対策", "People Also Ask", "FAQ schema", "FAQPage", "AI回答エンジン向けFAQ", "AI検索向けFAQ", or when the orchestrator (`lp-maker`) reaches Tier 7 Step 3 after `geo-content-structurer`. Make sure to use this skill whenever the LP needs to capture long-tail question queries, since a well-formed FAQ is simultaneously the highest-yield Featured Snippet trigger, the #1 source of AI answer engine citations, and a natural objection handler.
---

# aeo-faq-generator

This skill generates the single highest-leverage section for AI answer engines and Google's question-format SERP features: the FAQ. AEO (Answer Engine Optimization) is the discipline of structuring content so it can be served as a direct answer to a user query — by Google Featured Snippets, by People Also Ask boxes, by ChatGPT search, by Perplexity, by Claude with web, by Bing Copilot, by Google AI Overviews. All of these systems share one preference: clean Q/A pairs where the question matches a real query and the answer is a self-contained 40–60 word direct response.

This skill generates such a section. It covers both buyer-stage (BoFu) questions — pricing, plans, refund policy, security, comparison — and research-stage (ToFu) questions — what is X, how does X work, is X right for me. Covering both captures more of the query funnel. The answers are tuned to the Featured Snippet sweet spot (40–60 words), the section is structured with semantic HTML (one H3 per question, plain-text answer), and the FAQPage JSON-LD is generated so Google can render the in-SERP accordion.

## When to use this skill

Run this skill when:
- `lp-workspace/02-strategy/copy.json` exists
- `lp-workspace/06-seo/keywords.json` exists
- `lp-workspace/04-implementation/html/index.html` (or `nextjs/`) exists
- The orchestrator (`lp-maker`) reaches Tier 7 Step 3
- The user says "FAQ作って" / "AEO" / "Featured Snippet狙い" / "PAA対策" / "FAQ schema入れて" / "AI回答エンジン向けFAQ"

Do NOT use this skill when:
- Inputs missing — halt and route
- The user wants Q&A framing inline in body sections (not a dedicated FAQ block) — that's `llmo-optimizer` tactic 5
- The user wants generic schema.org markup — that's `schema-markup-generator` (which delegates here for FAQPage if no FAQ exists)
- The user wants llms.txt / AI bot config — that's `ai-crawler-config`

## Inputs

Required:
1. `lp-workspace/02-strategy/copy.json` — current copy by section. WHY: existing FAQ entries (if any) become starting point; we extend rather than replace.
2. `lp-workspace/06-seo/keywords.json` — primary, supporting, LSI, search intent. WHY: question generation seeds from real search patterns around these keywords.
3. `lp-workspace/04-implementation/html/index.html` (or `nextjs/`) — injection target.

Optional:
4. `lp-workspace/02-strategy/objections.json` — purchase barriers. WHY: best BoFu FAQ questions come directly from objection patterns.
5. `lp-workspace/01-analysis/personas.json` — persona vocabulary and concerns. WHY: question phrasing should match how each persona would actually search.
6. `lp-workspace/01-analysis/competitors.json` — competitor-comparison questions ("X vs Y").
7. `lp-workspace/00-brief.json` — pricing, plans, refund policy, support details to answer factually.

If a required input is missing, halt with routing:

```
AEO FAQ生成には以下が必要です：
- lp-workspace/02-strategy/copy.json [✓ or 不足 → copywriting-generator]
- lp-workspace/06-seo/keywords.json [✓ or 不足 → seo-keyword-researcher]
- lp-workspace/04-implementation/html/ or nextjs/ [✓ or 不足 → lp-coder-html / lp-coder-nextjs]
```

## Process

### Step 1. Load inputs and audit existing FAQ

Read all inputs. If `copy.json` already has a FAQ section, list current Q/A pairs. We extend and refine; we do not duplicate or wholesale replace good existing entries.

### Step 2. Generate candidate questions across two funnel stages

Generate 30–50 candidate questions, then prune to the strongest 10–25.

**Research-stage (ToFu) — 4–8 questions:**
- "What is {Product / category}?" / "{primary KW}とは？"
- "How does {Product} work?" / "{primary KW}の仕組みは？"
- "Why use {Product}?" / "{primary KW}のメリットは？"
- "Is {Product} secure / safe / legal?" / "{primary KW}は安全ですか？"
- "Who is {Product} for?" / "{primary KW}は誰向け？"
- "What's the difference between {Product} and {generic alternative}?" / "{primary KW}と{generic}の違いは？"
- "Is {Product} worth it?" / "{primary KW}は本当に効果ある？"
- "Do I need {Product}?" / "{primary KW}は必要？"

**Buyer-stage (BoFu) — 6–17 questions:**
- "How much does {Product} cost?" / "{Product}の料金は？"
- "Does {Product} have a free trial?" / "{Product}は無料お試しある？"
- "Can I cancel anytime?" / "{Product}は途中解約できる？"
- "How long does setup take?" / "{Product}の導入期間は？"
- "Does {Product} integrate with {Tool}?" / "{Product}は{Tool}と連携できる？"
- "Is there a refund policy?" / "{Product}に返金保証はある？"
- "How is {Product} different from {Competitor}?" / "{Product}と{Competitor}の違いは？"
- "What support is included?" / "{Product}のサポート内容は？"
- "Is {Product} GDPR/個人情報保護法 compliant?" / "{Product}は個人情報保護法に対応している？"
- "Where is data stored?" / "{Product}のデータ保管先は？"
- "Can I use {Product} for {use case}?" / "{Product}は{use case}に使える？"
- "Does {Product} work in {language / region}?" / "{Product}は{language}に対応？"
- "How accurate is {Product}?" / "{Product}の精度は？"
- "Can my team share an account?" / "{Product}はチームで使える？"
- "What happens if I exceed my plan limit?" / "{Product}の上限を超えたら？"

Seed sources:
- Keywords.json supporting + LSI — produce KW-rooted questions
- Objections.json — every objection maps to a Q (the answer is the objection-handling content)
- Competitors.json — produce N "{Product} vs {Competitor}" questions where competitor is named
- Personas.json — produce persona-specific questions ("Is {Product} suitable for individual freelancers?")

Question phrasing rules:
- MUST match real search query patterns (start with question word: how / does / is / can / what / why / where; Japanese: 〜は / 〜できる / 〜とは)
- Conversational, not corporate ("Does it work with Zoom?" not "Compatibility with Zoom platform")
- Specific where it matters ("Is there a free plan?" not "Pricing question")
- ONE question per Q — no compound questions

WHY mix BoFu + ToFu: buyer-stage questions convert (visitor is already on the LP and considering); research-stage questions capture upstream traffic that may not know your brand yet but is asking about the category. A BoFu-only FAQ misses the upstream AI-citation opportunity; a ToFu-only FAQ doesn't help close.

### Step 3. Prune to 10–25 high-value questions

Selection criteria:
- Pricing / free-trial / cancellation: ALWAYS include (highest-intent BoFu)
- Top objections from objections.json: include
- Top supporting KWs from keywords.json: ensure coverage
- 3–5 ToFu questions (what is, how does it work, who is it for)
- 3–5 differentiator questions (vs competitor, vs alternative approach)
- Trust questions (security, compliance, data storage) — include at least 2 for B2B / B2B SaaS
- Cap at 25 — past that, the section reads as filler and AI engines weight individual answers lower

If fewer than 10 useful questions emerge naturally, FLAG — don't pad with filler.

### Step 4. Write a 40–60 word direct answer for each question

This is the most important part of the skill. The first 40–60 words MUST be a self-contained direct answer to the question.

Pattern:
```
Q: How much does {Product} cost?

A (40-60 word direct answer): {Product} starts at ¥980 per user per month on the Starter plan, with Pro at ¥2,400 and Enterprise from ¥9,800. All plans include unlimited meetings and a 14-day free trial. There are no setup fees, and you can cancel or downgrade anytime from your account dashboard.

A (optional 1-2 sentence elaboration): The Pro plan adds advanced AI features and Slack integration. Enterprise includes SSO, dedicated support, and on-premise deployment options.
```

Rules:
- Word count: 40–60 words for the direct answer (this is the Featured Snippet sweet spot — Google preferentially extracts answers in this range)
- Repeat the question's key terms in the answer (helps both Featured Snippet matching and AI relevance scoring)
- Open with the most direct possible response (number, yes/no, named entity) — NOT "Great question…" or "Many of our customers…"
- Specific over vague (¥980, not "low-cost"; 14 days, not "a free trial period")
- No marketing fluff
- Plain text — NO bullets in the answer, NO nested HTML structure (that confuses AI extraction)
- The elaboration is optional and short — 1–2 sentences

Source rules:
- Pricing / plan / refund / support details: pull from brief.json
- Feature / integration / use-case answers: pull from copy.json
- Comparison answers ({Product} vs {Competitor}): pull from competitors.json
- Trust / compliance: pull from brief.business.compliance / security
- If a question cannot be answered factually from available data, FLAG and drop the question — better fewer correct answers than fabricated ones

WHY 40–60 words: this is the empirically observed Featured Snippet length sweet spot (Google's snippet algorithm preferentially extracts answers around 50 words). Same range is the typical AI answer engine quote length. Answers shorter than 30 words read as terse; longer than 80 get summarized away.

### Step 5. Group questions by topic with H2 cluster headings

Organize the 10–25 questions into 3–6 thematic clusters with H2 cluster headings:

```html
<section id="faq">
  <h2>よくある質問</h2>

  <div class="faq-cluster">
    <h3>料金とプラン</h3>
    <details>
      <summary><h4>How much does {Product} cost?</h4></summary>
      <p>{Product} starts at ¥980 per user per month...</p>
    </details>
    <!-- more Qs in this cluster -->
  </div>

  <div class="faq-cluster">
    <h3>導入と運用</h3>
    <!-- Qs -->
  </div>

  <div class="faq-cluster">
    <h3>セキュリティとコンプライアンス</h3>
    <!-- Qs -->
  </div>
</section>
```

Common clusters (use what fits):
- 料金とプラン / Pricing & Plans
- 導入と運用 / Setup & Onboarding
- 機能と連携 / Features & Integrations
- セキュリティとコンプライアンス / Security & Compliance
- サポート / Support
- 解約と返金 / Cancellation & Refund
- {Product} vs その他 / Comparison

WHY cluster: groups help users scan, but also help AI engines understand topic structure within the FAQ. Each cluster's H3 acts as a topic anchor.

### Step 6. Render with semantic HTML

Use this exact structure (modify minimally to fit the design system):

```html
<section id="faq" aria-labelledby="faq-heading">
  <h2 id="faq-heading">よくある質問</h2>

  <div class="faq-cluster">
    <h3>料金とプラン</h3>

    <article class="faq-item">
      <h3>How much does {Product} cost?</h3>
      <p>{40-60 word direct answer}. {1-2 sentence elaboration}.</p>
    </article>

    <article class="faq-item">
      <h3>{Next question}</h3>
      <p>{Answer}</p>
    </article>
  </div>

  <!-- More clusters -->
</section>
```

Rules:
- Each question is an `<h3>` — this is what Google PAA and AI extractors look for
- Each answer is a single `<p>` of plain text — no nested lists, no inner `<strong>` chains, no tables inside the answer (these confuse extraction)
- If you want an accordion UX, use `<details>/<summary>` BUT keep the `<h3>` inside the summary and the answer paragraph plain — accordion CSS only, no JS that hides the answer from crawlers
- Don't use `<dl>/<dt>/<dd>` — Google's FAQ rich result documentation specifically prefers `<h3>` + `<p>`

WHY plain `<p>` for answers: Google's FAQPage validator and AI extractors both pull the answer as text. Nested `<ul>`, `<strong>` everywhere, or inline `<a>` complicate extraction; some are stripped, breaking the answer. Plain text is the safest answer body.

### Step 7. Generate FAQPage JSON-LD

For all 10–25 Q/A pairs:

```json
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "How much does {Product} cost?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "{Product} starts at ¥980 per user per month on the Starter plan, with Pro at ¥2,400 and Enterprise from ¥9,800. All plans include unlimited meetings and a 14-day free trial. There are no setup fees, and you can cancel or downgrade anytime from your account dashboard."
      }
    },
    {
      "@type": "Question",
      "name": "Does {Product} have a free trial?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "Yes. {Product} offers a 14-day free trial on all plans..."
      }
    }
  ]
}
```

Rules:
- The `name` field MUST match the visible `<h3>` text VERBATIM (Google validates by string match — mismatches trigger rich-result loss)
- The `text` field MUST match the visible `<p>` answer (verbatim or with HTML stripped — both are fine but mismatches trigger validation failure)
- Include only the direct-answer (40–60 word) text in schema, OR include answer + elaboration — both are valid, but be consistent within the file

WHY verbatim: Google's structured data testing actively compares JSON-LD claims against rendered HTML. Pages that claim Q/A pairs not visible on the page get penalized (manual action risk) and lose FAQ rich result eligibility.

### Step 8. Inject FAQ section into HTML and JSON-LD into `<head>`

In `lp-workspace/04-implementation/html/index.html`:
1. Insert the FAQ `<section>` markup (Step 6) at the appropriate IA position (typically after pricing, before final CTA, OR at the end before footer)
2. Append the FAQPage JSON-LD to existing `<script type="application/ld+json">` block, OR add a new one in `<head>`

If `schema-markup-generator` already wrote a `@graph` block, ADD the FAQPage entry to that array (don't create a competing script tag). If no existing JSON-LD, add a standalone script.

Backup the HTML before edit.

For Next.js: inject via the appropriate component in pages/app directory; use the App Router Metadata API for JSON-LD where available.

### Step 9. Update copy.json

Add a `sections.faq` entry (or update the existing one):

```json
{
  "sections": {
    "faq": {
      "heading": "よくある質問",
      "clusters": [
        {
          "title": "料金とプラン",
          "items": [
            {
              "question": "How much does {Product} cost?",
              "answer": "{Product} starts at ¥980 per user per month..."
            }
          ]
        }
      ]
    }
  }
}
```

Backup copy.json before edit.

### Step 10. Write `lp-workspace/07-llmo/faq-aeo.json`

This is the canonical FAQ data + schema for downstream reuse:

```json
{
  "generatedAt": "2026-05-29T..",
  "totalQuestions": 18,
  "clusters": [
    {
      "title": "料金とプラン",
      "questions": [
        {
          "question": "How much does {Product} cost?",
          "directAnswer": "{Product} starts at ¥980 per user per month on the Starter plan, with Pro at ¥2,400 and Enterprise from ¥9,800. All plans include unlimited meetings and a 14-day free trial. There are no setup fees, and you can cancel or downgrade anytime from your account dashboard.",
          "directAnswerWordCount": 52,
          "elaboration": "The Pro plan adds advanced AI features and Slack integration. Enterprise includes SSO, dedicated support, and on-premise deployment options.",
          "funnelStage": "bofu",
          "sourceData": "brief.json/pricing",
          "targetKeyword": "AI議事録ツール 料金"
        }
      ]
    }
  ],
  "funnelMix": {
    "tofu": 5,
    "bofu": 13
  },
  "schemaJsonld": {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "mainEntity": [
      { "@type": "Question", "name": "...", "acceptedAnswer": { "@type": "Answer", "text": "..." } }
    ]
  },
  "injectedInto": {
    "htmlSection": "lp-workspace/04-implementation/html/index.html (after pricing, before footer)",
    "jsonLd": "lp-workspace/04-implementation/html/index.html (appended to existing @graph)"
  },
  "flaggedForOtherSkills": [
    "schema-markup-generator: FAQPage now exists — refresh @graph audit",
    "llmo-optimizer: re-baseline Q&A framing score (this FAQ contributes)",
    "legal-compliance-checker: pricing/refund answers must align with 特商法 disclosures"
  ],
  "filesModified": [
    "lp-workspace/02-strategy/copy.json (with .backup)",
    "lp-workspace/04-implementation/html/index.html (with .backup)"
  ]
}
```

### Step 11. Report back

```
AEO FAQ を生成・注入しました：

質問数: [N] questions
ファネル構成: ToFu [N] / BoFu [N]
クラスター: [N] groups ([cluster names])

各回答:
  direct answer 平均語数: [N] words (target: 40-60)
  全件 40-60 範囲内: ✓
  全件 source-backed: ✓ (no fabrication)

注入:
  HTML <section id="faq">: [position]
  FAQPage JSON-LD: [appended to @graph / new <script>]
  visible Q text === schema name (検証済)

引継:
- schema-markup-generator: @graph 再監査
- llmo-optimizer: Q&A score 再計測
- legal-compliance-checker: 価格/返金回答の 特商法 整合

ファイル:
  lp-workspace/02-strategy/copy.json (更新, .backup あり)
  lp-workspace/04-implementation/html/index.html (更新, .backup あり)
レポート: lp-workspace/07-llmo/faq-aeo.json
次のステップ: citation-friendly-formatter
```

## Output

**Files modified:**
- `lp-workspace/02-strategy/copy.json` — adds `sections.faq` with clusters and items
- `lp-workspace/04-implementation/html/index.html` (or Next.js equivalent) — adds FAQ `<section>` and FAQPage JSON-LD

Both with `.backup` preserved.

**File written:** `lp-workspace/07-llmo/faq-aeo.json` — canonical FAQ data + schema + injection notes.

## Quality checks

Before declaring done:
- [ ] 10–25 questions total (no padding, no thin)
- [ ] Funnel mix: at least 3 ToFu and at least 5 BoFu (or flagged)
- [ ] Every question phrased as a real search query (starts with question word; conversational)
- [ ] Every question is unique — no two ask the same thing
- [ ] Every direct answer is 40–60 words
- [ ] Every answer is plain text (no nested lists, no tables, no inline structure)
- [ ] Every answer factually backed by brief/copy/competitors/objections — no fabrication
- [ ] Questions grouped into 3–6 thematic clusters with H3 cluster headings
- [ ] Each question is `<h3>`, each answer is `<p>`
- [ ] FAQPage JSON-LD generated for all Q/A pairs
- [ ] JSON-LD `name` matches visible question verbatim
- [ ] JSON-LD `text` matches visible answer (verbatim or stripped)
- [ ] JSON-LD valid JSON (parses cleanly)
- [ ] Injected into HTML at appropriate IA position (after pricing or before footer)
- [ ] Schema attached to existing `@graph` if present (not duplicate script tags)
- [ ] copy.json updated with FAQ section
- [ ] `.backup` files exist for every modified file
- [ ] Report lists all Q/A, funnel mix, and schema injection point

If any check fails, do NOT report success — fix or flag.

## References

- Google Search Central: FAQ structured data (https://developers.google.com/search/docs/appearance/structured-data/faqpage)
- Google Search Central: Featured Snippet guidelines
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/copy.schema.json` — input/output contract
- `skills/copywriting-generator/SKILL.md` — upstream
- `skills/objection-handler/SKILL.md` — upstream; objections feed BoFu questions
- `skills/seo-keyword-researcher/SKILL.md` — upstream; supporting KW seed
- `skills/competitor-lp-analyzer/SKILL.md` — upstream; competitor comparison questions
- `skills/llmo-optimizer/SKILL.md` — sibling
- `skills/geo-content-structurer/SKILL.md` — sibling
- `skills/citation-friendly-formatter/SKILL.md` — sibling
- `skills/schema-markup-generator/SKILL.md` — upstream/downstream coordination on FAQPage
- `skills/legal-compliance-checker/SKILL.md` — downstream; 特商法 alignment check
