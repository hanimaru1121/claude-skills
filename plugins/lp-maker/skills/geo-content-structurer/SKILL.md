---
name: geo-content-structurer
description: >
  This skill should be used when the user wants the landing page content restructured at the chunk level for Generative Engine Optimization — applying lead-with-answer patterns, question-shaped headings, short paragraph chunking, definition blocks, step structures, comparison tables, and pull-quote callouts so AI engines (Google AI Overviews, Perplexity, ChatGPT search, Claude with web) can extract individual passages as clean standalone chunks. Triggers include "GEO", "Generative Engine Optimization", "AIエンジン最適化", "チャンク抽出", "chunk extraction", "lead with answer", "結論先出し", "AI Overviews向け構造", "Perplexity向け構造", "抜き出される構造", "AI引用構造", or when the orchestrator (`lp-maker`) reaches Tier 7 Step 2 after `llmo-optimizer`. Make sure to use this skill whenever AI search citation is a goal, because LLMs retrieve at the chunk level (typically 200–500 tokens) and a structurally optimized section retains meaning per chunk and gets cited verbatim.
---

# geo-content-structurer

This skill is the structural counterpart to `llmo-optimizer`. Where `llmo-optimizer` rewrites at the sentence level (assertive, specific, dated), this skill restructures at the chunk level — the actual unit AI engines retrieve.

Generative AI engines do not read whole pages. They split content into retrieval chunks (typically 200–500 tokens), embed each chunk, retrieve the top-K most relevant chunks for a query, and synthesize an answer from them. If a chunk gets split mid-thought, loses its subject, or starts with a pronoun referencing earlier text, it becomes unusable — the model either skips it or paraphrases it into something weaker. The structural patterns this skill applies — lead-with-answer, short paragraphs, question-headings, definition blocks, step structures, comparison tables, pull-quotes — all share one property: each unit stands alone and survives the chunking pass intact.

## When to use this skill

Run this skill when:
- `lp-workspace/02-strategy/copy.json` exists
- `lp-workspace/02-strategy/ia.json` exists
- `lp-workspace/04-implementation/html/index.html` (or `nextjs/`) exists
- Ideally after `llmo-optimizer` has run (`lp-workspace/07-llmo/llmo-report.json` exists)
- The orchestrator (`lp-maker`) reaches Tier 7 Step 2
- The user says "GEO" / "AI抽出最適化" / "結論先出しに" / "チャンク抽出されやすく" / "AI Overviews向け構造に"

Do NOT use this skill when:
- Inputs missing — halt and route
- The user wants sentence-level rewriting (assertive, specific) — that's `llmo-optimizer` (sibling, run first)
- The user wants FAQ block generation — that's `aeo-faq-generator`
- The user wants citation / byline infrastructure — that's `citation-friendly-formatter`
- The user wants llms.txt / AI bot config — that's `ai-crawler-config`

## Inputs

Required:
1. `lp-workspace/02-strategy/copy.json` — current copy by section. WHY: this skill restructures the prose; copy.json is source of truth.
2. `lp-workspace/02-strategy/ia.json` — section list and intent per section. WHY: each section's restructure depends on its type (features → definition blocks, process → steps, comparison → tables, etc.).
3. `lp-workspace/04-implementation/html/index.html` (or `nextjs/`) — the file we restructure.

Optional:
4. `lp-workspace/07-llmo/llmo-report.json` — what `llmo-optimizer` already applied. WHY: avoid undoing prior work; build on it.
5. `lp-workspace/06-seo/keywords.json` — section-level KW mapping. WHY: question-shaped headings should match real search queries.
6. `lp-workspace/01-analysis/competitors.json` — competitor comparison data feeds comparison tables.

If a required input is missing, halt with routing:

```
GEO構造化には以下が必要です：
- lp-workspace/02-strategy/copy.json [✓ or 不足 → copywriting-generator]
- lp-workspace/02-strategy/ia.json [✓ or 不足 → lp-information-architect]
- lp-workspace/04-implementation/html/ or nextjs/ [✓ or 不足 → lp-coder-html / lp-coder-nextjs]
```

## Process

### Step 1. Load inputs and chunk-baseline each section

For each section in `ia.json.sections[]`, evaluate the current chunk-extractability:
- Average paragraph length (target: 2–3 sentences max)
- First-sentence-is-answer ratio (does the section open with the direct answer to its implicit question?)
- Nested-sentence count (sentences > 60 chars with subordinate clauses lose context when chunked)
- Pronoun-orphan risk (paragraphs that start with "これ" / "それ" / "this" / "it" become orphans when chunked)
- Structural element presence (definition blocks, lists, tables, callouts)

Each section gets a baseline extractability score (0–100). Sections scoring below 70 get the heaviest restructure.

### Step 2. Apply Pattern 1 — Lead with the answer in every section

This is the most important GEO pattern. For each section, identify the implicit question the section is answering and rewrite the first sentence to BE that answer.

Examples:
- Section: "Features" → implicit question: "What does {Product} do?" → opening sentence: "{Product} automates meeting notes, summaries, and action-item extraction across Zoom, Teams, and Google Meet."
- Section: "Pricing" → implicit question: "How much does {Product} cost?" → opening sentence: "{Product} starts at ¥980/month per user (Starter plan), with Pro at ¥2,400 and Enterprise from ¥9,800."
- Section: "Comparison" → implicit question: "How is {Product} different from {Competitor}?" → opening sentence: "{Product} differs from {Competitor} primarily in {key differentiator}, supports {feature} that {Competitor} doesn't, and is priced {comparison}."

Rules:
- The first sentence MUST be self-contained — no pronoun references to prior context.
- The first sentence MUST be assertive (`llmo-optimizer` already enforced this; verify).
- Body follows with elaboration, examples, proof.

WHY lead-with-answer: when an AI engine chunks the page, the first sentence of a section is the chunk's "topic sentence" — it dominates the chunk embedding and is what the model uses to decide relevance. A section opening with "We believe…" or "Recently…" buries the answer; a section opening with the direct answer scores higher on retrieval for the matching query. This is also Wikipedia's house style ("lead paragraph") for the same reason — Wikipedia is the single most-cited source on the web, and its structure is the template.

### Step 3. Apply Pattern 2 — Phrase headings as questions where natural

Convert section H2s from labels to questions when the user-side query is naturally a question.

Examples:
- "Features" → "What does {Product} do?"
- "Pricing" → "How much does {Product} cost?"
- "About" → "Who built {Product}?"
- "Use Cases" → "Who uses {Product}?"
- "Integrations" → "What does {Product} integrate with?"

Do NOT force every heading into a question — some labels read better declarative ("Customer Stories"). Question form is right when:
- A real user query would be phrased that way
- The section's body directly answers it
- The current label is generic ("Features", "Pricing", "About")

WHY: AI engine queries are often natural-language questions ("how much does X cost"). A heading that matches the query verbatim is the strongest possible relevance signal. Google Featured Snippets and Perplexity both preferentially surface heading-matched content. (This is also tactic-5 of `llmo-optimizer` — coordinate, don't duplicate. This skill handles the section-level structural pass; `llmo-optimizer` handles inline framing.)

### Step 4. Apply Pattern 3 — Short paragraphs (2–3 sentences max)

Split long paragraphs into 2–3 sentence chunks. Each new paragraph should be self-contained.

Before (one paragraph):
```
{Product} reduces meeting note-taking time by 62% on average. This is because the AI captures every spoken word and identifies key decisions and action items automatically. Customers report that the average post-meeting cleanup time drops from 47 minutes to 18 minutes per meeting, with accuracy benchmarks showing 97.3% recall against human-edited transcripts in our Q1 2025 internal study (n=412 customers across 12 industries).
```

After (three paragraphs):
```
<p>{Product} reduces meeting note-taking time by 62% on average. The AI captures every spoken word and identifies key decisions and action items automatically.</p>

<p>Customers report average post-meeting cleanup time drops from 47 minutes to 18 minutes per meeting.</p>

<p>Accuracy benchmarks show 97.3% recall against human-edited transcripts (Q1 2025 internal study, n=412 customers across 12 industries).</p>
```

Rules:
- Each paragraph reads as a standalone fact.
- No paragraph starts with a pronoun referring to the previous paragraph.
- Specific numbers (already inserted by `llmo-optimizer`) get their own paragraph where they're the headline fact.

WHY short paragraphs: each paragraph is an extractable chunk. A long paragraph spanning multiple facts gets split mid-thought when chunked, and one of the resulting half-chunks loses meaning. Short, single-fact paragraphs survive chunking intact and each can be cited independently. This is documented in retrieval-augmented generation evaluations — chunk granularity matters more than total content length.

### Step 5. Apply Pattern 4 — Definition blocks for key terms

For any key term the page introduces (product category, jargon, branded concept, abbreviation), add a definition block.

Pattern:
```html
<dl class="definition">
  <dt>AI議事録ツール (AI Meeting Notes Tool)</dt>
  <dd>会議の音声をAIが自動で文字起こし・要約・アクションアイテム抽出するソフトウェア。Zoom、Teams、Google Meetなどとの連携で会議終了後30秒以内に議事録が生成される。</dd>
</dl>
```

Or inline:
```html
<p><strong>AI議事録ツールとは：</strong>会議の音声をAIが自動で文字起こし・要約・アクションアイテム抽出するソフトウェア。</p>
```

Rules:
- Each definition is one paragraph: term + 1–2 sentence definition.
- Use `<dl>/<dt>/<dd>` where semantically appropriate (machine-parseable).
- Include the term as it would appear in a search query.

WHY definition blocks are gold for AI engines: when a user asks "what is X", AI engines hunt for "X is/X means/Xとは" patterns. A definition block IS that pattern. Pages that explicitly define their category capture the "what is X" query funnel, which is huge at top of funnel and also drives Google AI Overviews.

### Step 6. Apply Pattern 5 — Step-by-step structures (HowTo candidates)

For sections that describe a process (how-it-works, onboarding, setup, workflow), structure as numbered steps:

```html
<ol class="howto-steps">
  <li>
    <h3>Step 1: Connect your calendar</h3>
    <p>OAuth into Google Calendar or Outlook in under 30 seconds. {Product} reads your scheduled meetings and joins them automatically.</p>
  </li>
  <li>
    <h3>Step 2: Hold the meeting normally</h3>
    <p>{Product} joins as a silent participant. No bot to introduce, no UI change for your team.</p>
  </li>
  <li>
    <h3>Step 3: Receive the summary</h3>
    <p>Within 30 seconds of the meeting ending, the full transcript, summary, and action items land in your inbox and {Slack workspace}.</p>
  </li>
</ol>
```

Rules:
- Each step has a clear title (verb-first) and a short body.
- Steps are numbered (`<ol>` not `<ul>`).
- Each step is self-contained — no "then this happens" continuations.

WHY: step structures are direct candidates for HowTo schema (delegate to `schema-markup-generator`) AND for AI engine "how to do X" answer synthesis. Each step extracts cleanly as a chunk, and the ordered structure is preserved in the chunk embedding.

### Step 7. Apply Pattern 6 — Comparison tables where applicable

For sections comparing options (pricing tiers, vs. competitors, feature matrices), use HTML tables:

```html
<table class="comparison">
  <caption>{Product} vs {Competitor A} vs {Competitor B}</caption>
  <thead>
    <tr>
      <th>Feature</th>
      <th>{Product}</th>
      <th>{Competitor A}</th>
      <th>{Competitor B}</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <th scope="row">Starting price</th>
      <td>¥980/mo</td>
      <td>¥1,800/mo</td>
      <td>¥2,400/mo</td>
    </tr>
    <tr>
      <th scope="row">Languages supported</th>
      <td>42 languages</td>
      <td>12 languages</td>
      <td>8 languages</td>
    </tr>
  </tbody>
</table>
```

Rules:
- Use semantic `<table>` with `<thead>` and `<tbody>`.
- Use `<th scope="row">` for row labels — preserves machine-readability.
- Add `<caption>` — AI engines read it as table topic.
- Keep comparisons factual; competitor claims must be sourceable.

WHY tables: AI engines extract tables as structured data. A well-formed comparison table is one of the cleanest possible chunks — the model can quote specific cells in its answer ("according to {URL}, {Product} costs ¥980/mo while {Competitor A} costs ¥1,800/mo"). Tables also get visual treatment in Google AI Overviews.

### Step 8. Apply Pattern 7 — Pull-quote callouts

For high-impact statements (data points, customer quotes, key claims), wrap as visually distinct callouts:

```html
<blockquote class="pullquote">
  <p>"After switching to {Product}, our weekly meeting overhead dropped from 8 hours to 2.7 hours per team."</p>
  <cite>— Sarah Tanaka, Engineering Lead, Acme Manufacturing (n=12 team members tracked over Q1 2025)</cite>
</blockquote>
```

Rules:
- Each pull-quote is a single, complete, citable statement.
- Use semantic `<blockquote>` with `<cite>`.
- Attribute clearly — anonymous quotes are weaker.

WHY pull-quotes get extracted: visual prominence in HTML (large text, indent, quote marks) correlates with importance in the chunking model's training. Pages where AI engines find a clearly attributed quote will often surface that quote verbatim with attribution to the page, which is the ideal LLMO outcome.

### Step 9. Apply Pattern 8 — Eliminate nested complex sentences

Find sentences with:
- More than one subordinate clause
- Length > 60 chars (Japanese) / > 25 words (English)
- Subject-verb separation > 10 words apart

Split into multiple sentences.

Before:
```
Because customers in regulated industries, particularly financial services and healthcare, often require on-premise deployment due to data sovereignty concerns that have intensified since the 2024 amendments to the privacy law, we offer a dedicated single-tenant deployment option with full audit logging that integrates with your existing SIEM.
```

After:
```
<p>Customers in regulated industries — particularly financial services and healthcare — often require on-premise deployment. Data sovereignty concerns have intensified since the 2024 privacy law amendments.</p>
<p>For these customers, we offer a dedicated single-tenant deployment with full audit logging. It integrates with your existing SIEM out of the box.</p>
```

WHY: nested sentences fragment when chunked. The original 75-word sentence will likely get cut mid-clause by a 200-token chunker, leaving an unusable fragment. Two short sentences survive intact regardless of chunk boundary.

### Step 10. Apply Pattern 9 — Source attribution framing ("according to…")

For factual claims, especially in body sections, frame with attribution language:

Before:
```
The AI meeting notes market is growing at 38% CAGR.
```

After:
```
<p>According to <a href="https://example-research-firm.com/report-2025">Research Firm X's 2025 market report</a>, the AI meeting notes market is growing at 38% CAGR.</p>
```

For first-party data:
```
<p>Based on our Q1 2025 internal benchmarks (n=412 customers, 1.2M meetings processed), customers save an average of 47 minutes per week.</p>
```

Rules:
- Every non-obvious factual claim gets a source phrase.
- Outbound links to authoritative sources are dofollow.
- Internal data is clearly labeled as such.

WHY: AI engines preferentially cite pages that themselves cite. The pattern ("according to X, Y") is what the engine looks for and frequently mirrors in its own output ("according to {LP URL}, {claim}"). Unsourced claims get paraphrased away; sourced claims survive synthesis with attribution intact.

### Step 11. Apply edits to copy.json AND HTML, with backups

For every restructure:
1. Update the relevant section in `copy.json`
2. Update the corresponding section in `index.html` (or Next.js component)
3. Backup before edit (workspace convention)

### Step 12. Re-baseline and compute extractability score per section

Re-measure for each section:
- Lead-with-answer present (yes/no)
- Avg paragraph length (target ≤ 3 sentences)
- Nested-sentence count (target 0)
- Pronoun-orphan paragraphs (target 0)
- Structural elements present (definition / steps / table / pullquote)
- Question-shaped H2 (where appropriate)

Compute per-section extractability (0–100) and an overall page average.

### Step 13. Write `lp-workspace/07-llmo/geo-structure-report.json`

```json
{
  "auditedAt": "2026-05-29T..",
  "overallExtractabilityScore": 84,
  "sections": [
    {
      "sectionId": "hero",
      "type": "hero",
      "extractabilityBefore": 62,
      "extractabilityAfter": 92,
      "patternsApplied": ["lead-with-answer (already present from llmo-optimizer TL;DR)", "short-paragraphs"],
      "notes": "Hero opens with TL;DR — score capped at 92 because hero is meant to be visual-heavy"
    },
    {
      "sectionId": "features",
      "type": "features",
      "extractabilityBefore": 48,
      "extractabilityAfter": 88,
      "patternsApplied": [
        "question-heading: 'Features' → 'What does {Product} do?'",
        "lead-with-answer: opening sentence answers the question",
        "definition-block: 'AI議事録ツールとは' inline definition",
        "short-paragraphs: 3 long paragraphs split into 8"
      ]
    },
    {
      "sectionId": "how-it-works",
      "type": "process",
      "extractabilityBefore": 55,
      "extractabilityAfter": 91,
      "patternsApplied": [
        "step-structure: converted prose into <ol> with 3 steps",
        "step titles: verb-first ('Connect your calendar')",
        "flagged-for-schema: HowTo schema candidate"
      ]
    },
    {
      "sectionId": "comparison",
      "type": "comparison",
      "extractabilityBefore": 41,
      "extractabilityAfter": 93,
      "patternsApplied": [
        "comparison-table: converted bullet list into semantic table",
        "table caption: '{Product} vs {Competitor A} vs {Competitor B}'",
        "row scopes: <th scope='row'>"
      ]
    },
    {
      "sectionId": "social-proof",
      "type": "testimonials",
      "extractabilityBefore": 67,
      "extractabilityAfter": 89,
      "patternsApplied": [
        "pull-quote: 3 testimonials wrapped as <blockquote> with <cite>",
        "attribution: full name + role + company per quote"
      ]
    },
    {
      "sectionId": "pricing",
      "type": "pricing",
      "extractabilityBefore": 58,
      "extractabilityAfter": 86,
      "patternsApplied": [
        "question-heading: 'How much does {Product} cost?'",
        "lead-with-answer: opening sentence states all three prices",
        "comparison-table: tier comparison as semantic table"
      ]
    }
  ],
  "globalChanges": {
    "nestedSentencesSplit": 11,
    "pronounOrphansFixed": 6,
    "definitionBlocksAdded": 2,
    "stepStructuresAdded": 1,
    "comparisonTablesAdded": 2,
    "pullQuotesAdded": 3,
    "sourceAttributionsAdded": 5
  },
  "flaggedForOtherSkills": [
    "schema-markup-generator: HowTo schema for how-it-works section",
    "aeo-faq-generator: FAQ block still needed (this skill restructures existing content, doesn't generate new)",
    "citation-friendly-formatter: outbound source links should be verified for authority"
  ],
  "filesModified": [
    "lp-workspace/02-strategy/copy.json (with .backup)",
    "lp-workspace/04-implementation/html/index.html (with .backup)"
  ]
}
```

### Step 14. Report back

```
GEO 構造化が完了しました：

総合抽出可能性スコア: [N]/100

セクション別:
  hero            [before] → [after]   ([patterns applied])
  features        [before] → [after]   ([patterns applied])
  how-it-works    [before] → [after]   ([patterns applied])
  comparison      [before] → [after]   ([patterns applied])
  social-proof    [before] → [after]   ([patterns applied])
  pricing         [before] → [after]   ([patterns applied])

全体変更:
  nested sentence 分割: [N]
  pronoun orphan 修正:  [N]
  定義ブロック追加:     [N]
  step構造追加:         [N]
  比較表追加:           [N]
  pull-quote追加:       [N]
  出典フレーミング追加: [N]

引継:
- schema-markup-generator: HowTo schema for [section]
- aeo-faq-generator: FAQブロック本体
- citation-friendly-formatter: 出典リンクの権威性検証

ファイル:
  lp-workspace/02-strategy/copy.json (更新, .backup あり)
  lp-workspace/04-implementation/html/index.html (更新, .backup あり)
レポート: lp-workspace/07-llmo/geo-structure-report.json
次のステップ: aeo-faq-generator
```

## Output

**Files modified:**
- `lp-workspace/02-strategy/copy.json` — section content restructured
- `lp-workspace/04-implementation/html/index.html` (or Next.js equivalent) — HTML structure applies definition blocks, steps, tables, pull-quotes, short paragraphs

Both with `.backup` preserved.

**Report written:** `lp-workspace/07-llmo/geo-structure-report.json` — per-section before/after extractability score, patterns applied, global changes, flags.

## Quality checks

Before declaring done:
- [ ] Every body section opens with a self-contained direct-answer sentence (no pronoun orphan)
- [ ] At least 50% of section H2s phrased as user-style questions where natural
- [ ] No paragraph exceeds 3 sentences in body content (hero/CTA exempt)
- [ ] No body sentence exceeds 60 chars (JP) / 25 words (EN) with nested clauses
- [ ] At least one definition block for the product category or main jargon
- [ ] Process/how-it-works section uses semantic `<ol>` with titled steps (if applicable)
- [ ] Comparison section uses semantic `<table>` (if applicable)
- [ ] Testimonial quotes wrapped as `<blockquote>` with `<cite>` attribution
- [ ] Factual claims have source attribution ("according to…" + link, or first-party label)
- [ ] copy.json AND HTML reflect the same restructure
- [ ] `.backup` files exist for every modified file
- [ ] Overall extractability score ≥80 (or remaining sub-80 sections explicitly flagged)
- [ ] Per-section before/after scores recorded in report

If any check fails, do NOT report success — fix it or flag.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/copy.schema.json` — input contract
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/ia.schema.json` — input contract
- `skills/copywriting-generator/SKILL.md` — upstream
- `skills/lp-information-architect/SKILL.md` — upstream; section types feed pattern selection
- `skills/llmo-optimizer/SKILL.md` — upstream; sentence-level work this skill builds on
- `skills/aeo-faq-generator/SKILL.md` — sibling; FAQ generation
- `skills/citation-friendly-formatter/SKILL.md` — sibling
- `skills/schema-markup-generator/SKILL.md` — downstream; HowTo schema for step structures
- Anthropic / OpenAI retrieval documentation on chunk granularity
- Wikipedia Manual of Style — lead paragraph guidance (industry reference for lead-with-answer)
