---
name: llmo-optimizer
description: >
  This skill should be used when the user wants the landing page content restructured for Large Language Model search engines (ChatGPT search, Claude with web, Perplexity, Google AI Overviews/SGE, Bing Copilot) — applying assertive sentence rewriting, TL;DR insertion, numeric specificity, bullet extractability, Q&A framing, E-E-A-T signals, visible dates, and conversational tone. Triggers include "LLMO", "LLM最適化", "LLM Optimization", "AI検索対策", "ChatGPT検索", "Perplexity対策", "AI Overviews対策", "生成AI対策", "生成AI最適化", "AI引用", "LLMに引用される", "Google SGE", "AI Overviews", or when the orchestrator (`lp-maker`) reaches Tier 7 Step 1 after the SEO tier completes. Make sure to use this skill whenever the LP is meant to be discovered through AI search, because as of 2026 AI answer engines reward assertive, structured, numerically specific, citable content — pages optimized only for classic Google SEO leak this traffic entirely.
---

# llmo-optimizer

This skill is the master LLMO (LLM Optimization) pass over the landing page. Where classic SEO optimizes for crawl-and-rank, LLMO optimizes for retrieve-and-cite: AI search engines (ChatGPT search, Claude with web access, Perplexity, Google AI Overviews/SGE, Bing Copilot) read pages, extract chunks, synthesize answers, and credit the source. Whether your page gets cited depends almost entirely on how easily its content can be lifted out as a clean, confident, numerically specific answer.

The patterns differ sharply from classic SEO. Keyword density is largely ignored by LLMs — they parse semantically. What they reward is assertiveness (a confident sentence beats a hedged paragraph), structure (bullets and short paragraphs extract cleanly), specificity (numbers and named entities are inherently more citable than vague claims), recency (visible dates raise relevance scores), and provenance (E-E-A-T signals tell the model it is safe to cite). This skill applies all of these.

## When to use this skill

Run this skill when:
- `lp-workspace/02-strategy/copy.json` exists
- `lp-workspace/06-seo/keywords.json` exists
- `lp-workspace/04-implementation/html/index.html` (or `nextjs/`) exists
- The orchestrator (`lp-maker`) reaches Tier 7 Step 1, after Tier 6 SEO completes
- The user says "LLMO" / "AI検索対策" / "ChatGPT検索向けに" / "Perplexityで引用されたい" / "AI Overviews対策" / "生成AI対策"

Do NOT use this skill when:
- Inputs missing — halt and route to upstream skills
- The user only wants FAQ generation — that's `aeo-faq-generator`
- The user only wants chunk-level structure rewrites — that's `geo-content-structurer`
- The user only wants citation infrastructure (author bylines, references list) — that's `citation-friendly-formatter`
- The user wants llms.txt / AI crawler config — that's `ai-crawler-config`
- The user wants E-E-A-T body rewrite — that's `content-seo-writer` (Tier 6) — run it first

## Inputs

Required:
1. `lp-workspace/02-strategy/copy.json` — current copy by section. WHY: this skill rewrites copy assertively and tightens phrasing. The JSON is the source of truth and must be updated alongside HTML.
2. `lp-workspace/06-seo/keywords.json` — primary, supporting, LSI, search intent. WHY: LLMO assertions still cluster around the same topic the page should retrieve for. The KW map tells us which questions the page is answering.
3. `lp-workspace/04-implementation/html/index.html` (or `nextjs/`) — the file the visitor and the AI crawler see.

Optional:
4. `lp-workspace/00-brief.json` — `business.brandName`, `business.foundedYear`, author info. WHY: brand specifics and dates are LLM-citable.
5. `lp-workspace/01-analysis/value-prop.json` — verifiable numbers and benefit claims to back assertions with data.
6. `lp-workspace/06-seo/content-seo-report.json` — E-E-A-T scorecard. WHY: the Experience and Expertise signals added by `content-seo-writer` feed directly into LLM trust scoring.

If a required input is missing, halt with routing:

```
LLMO最適化には以下が必要です：
- lp-workspace/02-strategy/copy.json [✓ or 不足 → copywriting-generator]
- lp-workspace/06-seo/keywords.json [✓ or 不足 → seo-keyword-researcher]
- lp-workspace/04-implementation/html/ or nextjs/ [✓ or 不足 → lp-coder-html / lp-coder-nextjs]
```

## Process

### Step 1. Load inputs and baseline the page

Read copy, keywords, HTML, and any optional inputs. For each section, baseline:
- Hedge ratio: count of hedge phrases ("〜かもしれません", "〜の可能性があります", "may", "might", "could potentially") per 100 words
- Specificity ratio: count of named numbers / dates / entities per 100 words
- Structural ratio: bullets + Q&A patterns + short paragraphs vs. wall-of-text paragraphs
- Top-of-page summary presence (TL;DR or 要約)
- Visible updated-date presence

The baseline drives priority — sections weakest on these axes get the heaviest rewrite.

### Step 2. Apply Tactic 1 — Insert a TL;DR / 要約 block at the top

Add a 2–4 sentence direct-answer summary RIGHT AFTER the hero H1 (before the rest of the hero section, or as a dedicated block immediately below hero).

Pattern (Japanese):
```html
<section id="tldr" aria-label="要約">
  <p><strong>要約：</strong>{Product}は{primary KW}のための{category}で、{key benefit with number}。{differentiator}。{who it's for}。</p>
</section>
```

Pattern (English):
```html
<section id="tldr" aria-label="Summary">
  <p><strong>TL;DR:</strong> {Product} is {what} that {benefit with number}. {Differentiator}. {Who it's for}.</p>
</section>
```

WHY: LLMs preferentially extract from the top of the page when synthesizing a direct answer — the same way humans skim. A TL;DR block that already IS the direct answer is the single highest-yield LLMO addition. Perplexity, ChatGPT search, and Google AI Overviews show measurable preference for citing pages that lead with a clear summary.

### Step 3. Apply Tactic 2 — Rewrite hedged sentences to assertive

Find every hedge phrase identified in Step 1. Rewrite to assertive form where the claim is defensible.

Examples:
- Hedge: "〜の改善につながる可能性があります" → Assertive: "〜を平均23%改善します（n=412社、2025年Q1）"
- Hedge: "could potentially reduce time spent on X" → Assertive: "reduces time spent on X by 62% on average"
- Hedge: "we believe X is important" → Assertive: "X is the deciding factor in 78% of buying decisions [source]"

Rules:
- NEVER convert a hedge into a fabricated specific number. If no real number exists, soften differently ("X is the deciding factor in most buying decisions") or remove the sentence — never make up data.
- Confident claims backed by source citations beat both hedges and bare claims. Where a real number exists, add the source as parenthetical or link.

WHY assertive wins in LLM retrieval: LLM training reinforced confident, factual answers. When retrieving for synthesis, the model scores assertive sentences as more "answer-like" and gives them higher relevance weight. Hedged sentences ("〜かもしれません", "may potentially") score lower because they read as commentary, not answer. This is documented in retrieval-augmented generation evaluations — hedged passages get systematically downranked.

### Step 4. Apply Tactic 3 — Inject numeric specificity

For every claim in the body, find the strongest available specificity dial and turn it up:
- "many customers" → "412 active customers as of Q1 2025"
- "fast onboarding" → "average onboarding time: 23 minutes"
- "industry-leading accuracy" → "97.3% accuracy on benchmark X"
- "recent customers" → "customers onboarded in 2025"
- "small team" → "team of 12 engineers"

Source rules:
- Numbers MUST be real (from brief, value-prop, or verifiable source).
- Where a real number is unknown, leave a TODO comment in HTML (`<!-- TODO: real number from analytics -->`) and FLAG. Do NOT fabricate.
- Cite source where the number is non-obvious ("(2025年Q1 顧客アンケート n=412)").

WHY: LLMs cite numbers over claims by a wide margin. A page that says "62%" gets pulled into AI answers as "62%"; a page that says "most" gets summarized away. Numbers are intrinsically citable — they survive the synthesis pass intact and become the credited fact.

### Step 5. Apply Tactic 4 — Bullet and list formatting for extractable points

Find paragraphs that enumerate (features, benefits, steps, reasons). Convert to bullet lists where the enumeration is real:

Before:
```
Our product helps with three things. First, it automates note-taking. Second, it summarizes meetings. Third, it extracts action items.
```

After:
```html
<p>Our product handles three core tasks:</p>
<ul>
  <li><strong>Automated note-taking</strong> — captures every word with 97% accuracy</li>
  <li><strong>Meeting summaries</strong> — generates a 200-word recap within 30 seconds of meeting end</li>
  <li><strong>Action item extraction</strong> — identifies tasks with assignee and deadline</li>
</ul>
```

Rules:
- Only bullet what's genuinely enumerable. Don't fragment prose into spurious bullets.
- Lead each bullet with a strong term (bolded) followed by a specific benefit. WHY: LLMs frequently extract just the bolded term + short description as a single chunk.
- Keep bullets parallel in form.

WHY: LLM retrieval operates on chunks (usually 200–500 token windows). A bulleted list IS a chunk-aligned structure — each `<li>` extracts cleanly with full context. A long paragraph fragments when chunked, losing meaning mid-thought.

### Step 6. Apply Tactic 5 — Q&A framing throughout

LLM training data is heavily Q&A. Match that distribution.

Add Q&A patterns in body sections (not only in a FAQ block — also inline):
- Section H2 phrased as a question: "What does X do?" / "Xでできることは？"
- First sentence of the section is the direct answer
- Body elaborates

Before:
```
<h2>Features</h2>
<p>Our platform offers automation, integrations, and analytics.</p>
```

After:
```
<h2>What does {Product} do?</h2>
<p>{Product} is an AI meeting platform that automates note-taking, summarization, and action-item extraction across Zoom, Teams, and Google Meet.</p>
```

WHY: LLMs were trained on enormous Q&A corpora (StackOverflow, Quora, Reddit, support docs). They match retrieval patterns most strongly to Q&A-shaped content. A heading phrased as a question + answer is a perfect match to user query + LLM answer. This pattern also helps Google Featured Snippets, so it's a dual-purpose tactic.

NOTE: Deep FAQ generation is `aeo-faq-generator`'s job. This step only adds Q&A framing inline in existing sections.

### Step 7. Apply Tactic 6 — Original data, opinion, research

Surface any unique data the company owns:
- Internal usage stats ("based on 1.2M meetings processed in 2025")
- Survey results ("our Q1 2025 customer survey, n=412")
- Industry benchmarks the company has computed
- Founder/expert opinions clearly attributed

Wrap as quotable callouts where natural:

```html
<blockquote class="data-point">
  <p>In 2025, customers using our auto-summary feature reduced post-meeting time by an average of 47 minutes per week.</p>
  <cite>— Internal usage data, Q1 2025, n=412 customers</cite>
</blockquote>
```

WHY: LLMs preferentially cite ORIGINAL content over derivative content. A page that publishes its own data becomes a primary source — exactly what AI engines hunt for when synthesizing answers. Aggregator pages that restate consensus get cited less because their content is also available verbatim elsewhere.

If no original data exists, FLAG for product team to provide; do not fabricate.

### Step 8. Apply Tactic 7 — Author / expert byline (E-E-A-T)

If `content-seo-writer` already added an author bio, verify it surfaces on this page. If not, add:

```html
<div class="author-byline">
  <img src="{photo}" alt="{name}">
  <div>
    <p>執筆: <strong>{name}</strong></p>
    <p>{credentials, e.g. "公認会計士 / 元PwC / 12年の業界経験"}</p>
    <p><a href="{linkedin}">LinkedIn</a> · <a href="{twitter}">X</a></p>
  </div>
</div>
```

WHY: LLM trust models score named, credentialed authors as more authoritative — they correlate strongly with cite-worthy content in training data. An anonymous LP reads as marketing material; a bylined LP reads as expert content. Same words, different trust score.

If brief has no author info, FLAG and skip — do not fabricate an author. Coordinate with `citation-friendly-formatter` for deeper Person schema.

### Step 9. Apply Tactic 8 — Visible, machine-readable updated date

Add or update a visible "最終更新日 / Last updated" stamp, with a machine-readable `<time>` element:

```html
<p class="last-updated">最終更新: <time datetime="2026-05-29">2026年5月29日</time></p>
```

Place near top (under H1 or in TL;DR block) and/or in footer.

WHY: LLMs preferentially cite recent content for time-sensitive queries. A `<time datetime>` is parsed and used as a recency signal. Pages without dates default to "unknown" recency and are deprioritized when the user query has any time-sensitive flavor (which most do — "best X in 2026" implicitly weights recent sources).

### Step 10. Apply Tactic 9 — Conversational, plain language

LLMs output in a relatively plain, declarative register. Content that matches that register retrieves more confidently — the model has been trained to recognize this register as "answer-like."

Calibrate body copy:
- Active voice over passive
- Shorter sentences (Japanese: ≤60 chars; English: ≤20 words)
- Plain vocabulary with jargon only when necessary (and parenthetically explained)
- Avoid marketing superlatives without backing ("revolutionary", "best-in-class", "業界No.1" — unless backed by source)
- Drop adverb pile-ups ("incredibly powerful, blazingly fast" → just say what it does)

NOTE: This overlaps with `content-seo-writer`'s reading-level pass — if that already ran, only fix residual issues; don't re-do the work.

WHY: marketing copy reads as marketing copy to an LLM. The model has learned that overstated claims correlate with low-trust sources. Plainer, more factual phrasing scores higher in retrieval relevance AND survives synthesis better (the model paraphrases marketing copy into something blander; factual copy gets quoted closer to verbatim).

### Step 11. Apply Tactic 10 — Topic cluster density

The page should densely cover its target topic with related vocabulary (LSI) so the LLM understands "this page IS about X" without ambiguity.

Verify:
- LSI vocabulary from `keywords.json` appears across sections (not bunched in one)
- Related entities (competitor names where appropriate, ecosystem terms, technical terminology) appear in body
- The page connects its topic to adjacent concepts the user might also ask about

Where the LSI coverage is sparse in a section, add a sentence or two of natural body copy weaving the missing terms in.

WHY: LLMs build internal representations of "what a page is about" from co-occurrence patterns. A page that mentions only the primary keyword reads as thin; a page that mentions the primary keyword + 15 related terms reads as authoritative on the topic and gets retrieved for a wider query funnel.

### Step 12. Apply edits to copy.json AND HTML, with backups

For every rewrite or insertion:
1. Update the relevant section in `copy.json`
2. Update the corresponding section in `index.html` (or Next.js component)
3. Backup before edit (workspace convention: `.backup`)

### Step 13. Re-baseline and compute the LLMO score

Re-measure the baseline metrics from Step 1. Compute an LLMO score (0–100) as the weighted average of:
- TL;DR present (10)
- Hedge ratio reduced to target (15)
- Specificity ratio at/above target (15)
- Bullet/list density appropriate (10)
- Q&A framing present in ≥40% of sections (10)
- Original data callout present (10)
- Author byline present (10)
- Visible+machine-readable updated date (10)
- Conversational register (5)
- LSI cluster coverage ≥70% (5)

Anything below 70 means more work — flag the specific gaps.

### Step 14. Write `lp-workspace/07-llmo/llmo-report.json`

```json
{
  "auditedAt": "2026-05-29T..",
  "llmoScore": 86,
  "tacticsApplied": [
    {
      "tactic": "tldr-block",
      "location": "after hero H1",
      "before": "(none)",
      "after": "要約：{Product}は{primary KW}のための...",
      "rationale": "LLMs preferentially extract top-of-page summaries"
    },
    {
      "tactic": "hedge-to-assertive",
      "section": "benefits",
      "count": 7,
      "examples": [
        {"before": "改善につながる可能性があります", "after": "平均23%改善します（n=412社、2025年Q1）"}
      ]
    },
    {
      "tactic": "numeric-specificity",
      "section": "hero, benefits, social-proof",
      "additions": [
        "「多くの顧客」→「412社」",
        "「速い」→「平均23分」"
      ]
    },
    {
      "tactic": "bullet-extraction",
      "sections": ["features", "benefits"],
      "paragraphsConverted": 4
    },
    {
      "tactic": "qa-framing",
      "sectionsRewritten": ["features (H2 → question)", "pricing (H2 → question)"]
    },
    {
      "tactic": "original-data-callout",
      "block": "blockquote in benefits section citing internal usage data Q1 2025"
    },
    {
      "tactic": "author-byline",
      "location": "below hero, also footer",
      "author": "田中太郎 / 公認会計士 / 元PwC"
    },
    {
      "tactic": "last-updated-date",
      "location": "top of page (under TL;DR) and footer",
      "datetime": "2026-05-29"
    },
    {
      "tactic": "conversational-register",
      "longSentencesShortened": 9,
      "marketingSuperlativesRemoved": 5
    },
    {
      "tactic": "lsi-cluster-density",
      "lsiCoveragePctBefore": 58,
      "lsiCoveragePctAfter": 78
    }
  ],
  "flaggedForOtherSkills": [
    "aeo-faq-generator: Q&A framing is inline only here; full FAQ block needed",
    "geo-content-structurer: section-level lead-with-answer pass pending",
    "citation-friendly-formatter: outbound citations to authority + Person schema",
    "ai-crawler-config: llms.txt + meta robots for AI crawlers",
    "product-team: confirm original-data callout numbers are publishable"
  ],
  "filesModified": [
    "lp-workspace/02-strategy/copy.json (with .backup)",
    "lp-workspace/04-implementation/html/index.html (with .backup)"
  ]
}
```

### Step 15. Report back

```
LLMO最適化が完了しました：

LLMO スコア: [N]/100

適用タクティクス:
  1. TL;DR ブロック挿入   (hero下)
  2. 断定文へリライト      ([N] 件のhedge→assertive)
  3. 数値具体化            ([N] 箇所)
  4. 箇条書き構造化        ([N] 段落)
  5. Q&A フレーミング      ([N] 見出し)
  6. オリジナルデータ      (blockquote)
  7. 著者バイライン        ([name] / [credentials])
  8. 最終更新日表示        (datetime: 2026-05-29)
  9. 会話的トーン調整      (長文短縮 [N] / superlative削除 [N])
 10. トピッククラスタ密度  (LSI 58% → 78%)

引継:
- aeo-faq-generator: FAQ 本体生成
- geo-content-structurer: チャンク抽出最適化
- citation-friendly-formatter: 引用フレンドリー要素
- ai-crawler-config: llms.txt / AI bot 設定

ファイル:
  lp-workspace/02-strategy/copy.json (更新, .backup あり)
  lp-workspace/04-implementation/html/index.html (更新, .backup あり)
レポート: lp-workspace/07-llmo/llmo-report.json
次のステップ: geo-content-structurer
```

## Output

**Files modified:**
- `lp-workspace/02-strategy/copy.json` — body rewrites for assertiveness, specificity, Q&A framing
- `lp-workspace/04-implementation/html/index.html` (or Next.js equivalent) — TL;DR block, bylines, updated-date, bullets, blockquotes, all rewrites

Both with `.backup` preserved.

**Report written:** `lp-workspace/07-llmo/llmo-report.json` — tactics applied, LLMO score, flags to siblings.

## Quality checks

Before declaring done:
- [ ] TL;DR / 要約 block present immediately after hero H1
- [ ] Hedge ratio reduced (no "〜かもしれません" / "may potentially" survives unjustified)
- [ ] Specific numbers replace vague claims wherever data is real
- [ ] No fabricated numbers, dates, or customer names
- [ ] Enumerable paragraphs converted to bullets with strong-term + benefit format
- [ ] At least 40% of body H2s phrased as user-style questions
- [ ] At least one original-data callout (blockquote with cite) OR flagged
- [ ] Author byline block present with name + credentials OR flagged
- [ ] Visible `最終更新日` with `<time datetime>` element
- [ ] Conversational register: short sentences, active voice, no unsubstantiated superlatives
- [ ] LSI cluster coverage ≥70% across body
- [ ] copy.json AND HTML reflect the same rewrites
- [ ] `.backup` files exist for every modified file
- [ ] LLMO score ≥70 (or remaining gaps explicitly flagged)
- [ ] Report lists every tactic with location, before/after where applicable

If any check fails, do NOT report success — fix it or flag explicitly.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/copy.schema.json` — input contract
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/keywords.schema.json` — input contract
- `skills/copywriting-generator/SKILL.md` — upstream; original copy
- `skills/seo-keyword-researcher/SKILL.md` — upstream; LSI / topic cluster vocabulary
- `skills/content-seo-writer/SKILL.md` — upstream; E-E-A-T body rewrites this skill builds on
- `skills/geo-content-structurer/SKILL.md` — sibling; chunk-level structural pass
- `skills/aeo-faq-generator/SKILL.md` — sibling; full FAQ block generation
- `skills/citation-friendly-formatter/SKILL.md` — sibling; bylines, references, Person schema
- `skills/ai-crawler-config/SKILL.md` — sibling; llms.txt, robots, AI bot rules
- Anthropic & OpenAI retrieval-augmented generation documentation — assertion bias in retrieval
- Perplexity citation patterns analyses (industry research, 2024–2025)
