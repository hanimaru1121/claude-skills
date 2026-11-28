---
name: citation-friendly-formatter
description: >
  This skill should be used when the user wants the landing page formatted to be more likely to be cited by name as a source by AI answer engines (ChatGPT, Perplexity, Claude with web, Google AI Overviews) — adding visible author bylines with Person schema, machine-readable publish/update dates, references sections, outbound dofollow citations to high-authority sources, and verifiable numeric claims with source links. Triggers include "引用フレンドリー", "citation-friendly", "AI引用されやすく", "LLM引用最適化", "author byline", "著者バイライン", "references section", "出典セクション", "Person schema", "outbound citations", "外部出典", or when the orchestrator (`lp-maker`) reaches Tier 7 Step 4 after `aeo-faq-generator`. Make sure to use this skill whenever the goal is being cited BY NAME with a backlink in AI answer engines, since on-page formatting decisions determine whether the engine attributes the answer to your brand or paraphrases it anonymously.
---

# citation-friendly-formatter

This skill optimizes the page for the moment an AI engine decides whether to cite you BY NAME with a clickable source link, or to silently paraphrase your content into an anonymous answer. The difference is enormous: a cited LP earns referral traffic from the engine's "sources" panel AND a compounding trust signal that raises future citation odds; an uncited LP is content that fed the answer but received no credit. Same content, two outcomes.

What separates cited from uncited pages, based on observed citation patterns of ChatGPT search, Perplexity, Claude with web, and Google AI Overviews: visible author bylines, machine-readable dates, references to other sources, outbound citations to high-authority domains, verifiable numeric claims with sources, and (where applicable) brand mentions across the open web that the engine has previously encountered. The on-page signals are what this skill controls. The off-LP signals (Wikipedia, PR, social verification) the skill recommends but cannot itself produce.

## When to use this skill

Run this skill when:
- `lp-workspace/00-brief.json` exists
- `lp-workspace/02-strategy/copy.json` exists
- `lp-workspace/04-implementation/html/index.html` (or `nextjs/`) exists
- The orchestrator (`lp-maker`) reaches Tier 7 Step 4
- The user says "引用フレンドリー" / "AI引用されやすく" / "author byline 追加" / "出典セクション" / "Person schema" / "citation-friendly"

Do NOT use this skill when:
- Inputs missing — halt and route
- The user wants sentence assertion / specificity rewrites — that's `llmo-optimizer`
- The user wants chunk-level structure — that's `geo-content-structurer`
- The user wants the FAQ block — that's `aeo-faq-generator`
- The user wants llms.txt at site root or AI bot robots rules — that's `ai-crawler-config` (sibling, often run after this)

## Inputs

Required:
1. `lp-workspace/00-brief.json` — author / founder info, business legalEntity, social URLs. WHY: byline + Person schema need these fields.
2. `lp-workspace/02-strategy/copy.json` — body claims, especially numeric ones. WHY: this skill links claims to sources.
3. `lp-workspace/04-implementation/html/index.html` (or `nextjs/`) — target for byline, references, time tags.

Optional:
4. `lp-workspace/01-analysis/personas.json` — author/expert profile if the brief used an expert persona.
5. `lp-workspace/06-seo/content-seo-report.json` — E-E-A-T signals already added by `content-seo-writer`. WHY: avoid duplicating; build on what's there.
6. `lp-workspace/06-seo/schema.jsonld` — existing JSON-LD `@graph`. WHY: add Person schema into the graph rather than creating competing script tags.
7. `lp-workspace/03-design/image-spec.json` — to flag originality of imagery used.

If a required input is missing, halt with routing:

```
引用フレンドリー整形には以下が必要です：
- lp-workspace/00-brief.json [✓ or 不足 → lp-brief-intake]
- lp-workspace/02-strategy/copy.json [✓ or 不足 → copywriting-generator]
- lp-workspace/04-implementation/html/ or nextjs/ [✓ or 不足 → lp-coder-html / lp-coder-nextjs]
```

## Process

### Step 1. Load inputs and audit existing citation signals

For each citation signal, baseline whether it's present:
- Visible author byline (somewhere on the page, with name + credentials)
- `<time datetime>` machine-readable publish date
- `<time datetime>` machine-readable updated date
- References / "出典" section
- Outbound dofollow links to high-authority domains (.gov, .edu, named media, official documentation)
- Person schema in JSON-LD (delegated to `schema-markup-generator` but checked here)
- llms.txt entry pointing to this URL as authoritative (delegated to `ai-crawler-config`)
- Verifiable numeric claims linked to sources

Each missing signal becomes a step below.

### Step 2. Add visible author byline (Person schema candidate)

If a visible byline isn't already present (potentially added by `content-seo-writer` or `llmo-optimizer`), add one. Standard placement: directly under the H1, OR in a dedicated `<aside>` after the hero, OR in the footer (less impactful but acceptable when LP design constraints require).

```html
<aside class="author-byline" itemscope itemtype="https://schema.org/Person">
  <img src="{photo URL}" alt="{name}" itemprop="image">
  <div>
    <p>執筆: <strong itemprop="name">田中太郎</strong></p>
    <p itemprop="description">公認会計士 / 元PwC / 12年の業界経験</p>
    <p>
      <a href="{linkedin}" itemprop="sameAs" rel="me">LinkedIn</a> ·
      <a href="{twitter}" itemprop="sameAs" rel="me">X</a> ·
      <a href="{personal site}" itemprop="url" rel="me">プロフィール</a>
    </p>
    <meta itemprop="jobTitle" content="Founder & CEO">
    <meta itemprop="worksFor" content="{Brand}">
  </div>
</aside>
```

Rules:
- Full name (no anonymous "編集部" — that signals marketing, not expert content)
- Credentials specific and verifiable
- At least 2 outbound `sameAs` links (LinkedIn essential; X, GitHub, personal site, Crunchbase, ORCID where applicable)
- Photo helps (Person schema's `image` field; not strictly required but raises authenticity signal)
- `rel="me"` on sameAs links — establishes IndieWeb identity verification

WHY: AI engines correlate cited-by-name attribution with the presence of an identifiable person who is accountable for the content. An anonymous LP can still be a source of fact-extraction, but the engine has no entity to credit, so the citation defaults to brand URL only or to nothing. A bylined LP gives the engine an entity (the Person) to attribute to, which is the canonical citation pattern.

### Step 3. Add machine-readable publish + updated dates

If not already present (LLMO optimizer adds visible updated date — verify):

```html
<div class="article-meta">
  <p>公開日: <time itemprop="datePublished" datetime="2024-11-12">2024年11月12日</time></p>
  <p>最終更新: <time itemprop="dateModified" datetime="2026-05-29">2026年5月29日</time></p>
</div>
```

Rules:
- ISO 8601 in `datetime` attribute (YYYY-MM-DD; full timestamp if known)
- Visible human-readable text in element content
- Place near top (under byline, under TL;DR) AND optionally in footer
- Add `itemprop` for microdata interop (in addition to JSON-LD)

WHY machine-readable dates: AI engines apply a freshness decay to retrieval scoring. A page with a parsed `dateModified` of 2026-05-29 ranks higher for the same query than a date-unknown page or a 2022-dated page. Visible-only dates (no `<time datetime>`) are often missed by parsers. Both forms together is the safe pattern.

### Step 4. Add a references / "出典" section

For every factual or numeric claim in the body, build a references list. Two acceptable placements:

(a) Inline footnotes:
```html
<p>The AI meeting notes market grew 38% in 2024<sup><a href="#ref-1">[1]</a></sup>.</p>
...
<section id="references">
  <h2>出典 / References</h2>
  <ol>
    <li id="ref-1">Research Firm X, "Global AI Meeting Notes Market 2025" (March 2025) — <a href="https://example-research-firm.com/report-2025" rel="external">https://example-research-firm.com/report-2025</a></li>
    <li id="ref-2">Internal usage data, {Product}, Q1 2025 (n=412 customers)</li>
  </ol>
</section>
```

(b) Inline link with parenthetical citation (lighter-weight, often better for LPs):
```html
<p>The AI meeting notes market grew 38% in 2024 (<a href="https://example-research-firm.com/report-2025">Research Firm X, 2025</a>).</p>
```

For an LP, (b) is typically the better tradeoff (no separate references section cluttering the design). If 3+ outbound citations accumulate, ADD a small "出典" footer block to consolidate.

Rules:
- ONLY cite real, high-authority sources (.gov, .edu, established media, named research firms, official documentation, original company data clearly labeled)
- Outbound citation links MUST be `dofollow` — `rel="nofollow"` on editorial citations sends the wrong signal ("I cite no one as authoritative"). Affiliate/paid links are the only ones that should be nofollow.
- Open in same tab by default — `target="_blank"` only where the site UX requires
- Add `rel="external"` or `rel="external noopener"` (NEVER `nofollow`)

WHY references matter: AI engines preferentially cite pages that themselves cite. The model has internalized "trustworthy content → links to sources" from training. A page that makes 8 numeric claims with zero outbound links scores as low-trust regardless of how accurate the claims are. Three or four high-quality outbound citations transform the trust score.

### Step 5. Add outbound citations to high-authority sources

If the page has factual claims with no outbound source, find appropriate authoritative sources to cite. Examples:
- Market size claim → Gartner / Forrester / Statista / 経済産業省 / 総務省
- Regulatory claim → official law/regulation site, government page
- Technical claim → official protocol/framework documentation, IEEE, W3C
- Industry trend → named industry publication

Rules:
- If you don't have a real source to cite, do NOT fabricate one. Either soften the claim ("market is rapidly growing" vs "market grew 38%") or FLAG for a sourced rewrite.
- Aim for at least 2–3 outbound dofollow citations to authoritative domains.
- Avoid linking to direct competitors — citation should be to authority, not competition.

### Step 6. Add Person schema to JSON-LD `@graph`

If a `@graph` exists in `schema.jsonld` (likely, from `schema-markup-generator`), append a Person entry. If not, create one and inject.

```json
{
  "@context": "https://schema.org",
  "@type": "Person",
  "name": "田中太郎",
  "jobTitle": "Founder & CEO",
  "image": "https://example.com/photos/tanaka.jpg",
  "worksFor": {
    "@type": "Organization",
    "name": "{Brand}",
    "url": "{business.website}"
  },
  "sameAs": [
    "https://linkedin.com/in/tanakataro",
    "https://twitter.com/tanakataro",
    "https://github.com/tanakataro"
  ],
  "description": "公認会計士、元PwC、12年の業界経験"
}
```

WHY Person in `@graph`: the JSON-LD Person + the visible byline together form the complete entity signal AI engines parse. Either alone is partial; both together is the full pattern.

NOTE: schema-markup-generator may have already added Person if a founder section existed. Check first; extend the existing entry rather than duplicating.

### Step 7. Tag verifiable numeric claims with source links inline

For each numeric claim still missing a source:
- Inline link to source where one exists ("38%" → `<a>38%</a>` linking to research firm report)
- Add tooltip / footnote where dense inline links would clutter (use `<sup>` linking to anchored references list)
- For internal data, add a clear "internal data, n=N, [date]" parenthetical

Rules:
- ALL numeric claims sourced or labeled as internal — none left bare
- Where claim is too generic to source (industry rule of thumb), rephrase without the number or remove

WHY: numbers without sources read as marketing. Numbers with sources read as data. AI engines clone the source attribution when quoting the number, so a sourced number from your LP becomes "{Number} (according to {your LP via Source X})" in the AI's output — exactly the citation pattern you want.

### Step 8. Add llms.txt canonical hint (coordinate with ai-crawler-config)

This skill recommends an entry in `llms.txt` (which `ai-crawler-config` actually writes) pointing to this LP URL with a label declaring its authoritative content:

```
# llms.txt recommended entry (delegate to ai-crawler-config)

## {Product Category} — Authoritative resource
- [{Brand}] ({LP URL}): Comprehensive guide to {primary topic}, authored by {author name}, last updated {date}. Includes {key facts: pricing, features, comparisons, FAQ}.
```

Write the recommended entry to the citations.json report; `ai-crawler-config` reads citations.json and incorporates.

WHY llms.txt: AI engines that respect llms.txt use it as a high-trust content discovery hint — a self-declaration that "this URL is authoritative content on topic X". Pages declared in llms.txt are likelier to be retrieved and cited.

### Step 9. Flag image originality

Check `image-spec.json` (if exists). For each on-page image, mark as:
- Original (commissioned, in-house photography, custom illustration) — preferred
- Stock — neutral
- AI-generated — note (some AI engines deprioritize AI-generated imagery for source-of-truth queries)

Recommendation in report: replace stock hero with original photography or custom illustration where possible.

WHY: AI engines (especially those that read images via multimodal) prefer pages with unique imagery as a freshness/originality signal. A page using a Shutterstock photo that appears on 10,000 other sites scores lower on originality than one with a custom photo.

### Step 10. Apply HTML edits

For every signal added (byline, dates, references, citations, Person schema):
1. Update HTML with backup (workspace convention)
2. Update copy.json where copy changes (citation phrasing additions)
3. Coordinate with `schema-markup-generator` output (`schema.jsonld`) for Person addition

### Step 11. Compile off-LP recommendations

The LP itself cannot produce certain citation signals. Compile recommendations:

- **Wikipedia presence**: if the brand or product meets notability criteria, recommend creating/updating Wikipedia article. AI engines heavily weight Wikipedia mentions as authority anchors.
- **PR / media mentions**: target placement in named industry publications (TechCrunch, ITmedia, 日経XTECH, etc.). External brand mentions raise Knowledge Graph weight.
- **Social verification**: complete and verify the author's LinkedIn, X, GitHub. The Person schema sameAs links only matter if the linked profiles actually exist and are active.
- **Crunchbase / industry directories**: list the company. Establishes entity outside the LP.
- **Backlinks from authoritative sites**: industry directories, partner sites, customer case studies, podcast appearances. AI engines use backlink graph as part of authority scoring.
- **First-party data publication**: blog posts citing the same internal data as the LP, building a corroborating content network.
- **Schema.org Organization with full sameAs**: ensure brand's Organization schema (on this LP and elsewhere) links to social, Crunchbase, LinkedIn company page.

These go into `citations.json` as `offLPRecommendations`.

### Step 12. Write `lp-workspace/07-llmo/citations.json`

```json
{
  "auditedAt": "2026-05-29T..",
  "citationSignalsAdded": {
    "authorByline": {
      "added": true,
      "location": "below hero, also Person schema in @graph",
      "author": {
        "name": "田中太郎",
        "credentials": "公認会計士 / 元PwC / 12年の業界経験",
        "sameAs": ["https://linkedin.com/in/tanakataro", "https://twitter.com/tanakataro"]
      }
    },
    "publishDate": {
      "added": true,
      "datetime": "2024-11-12",
      "visible": "2024年11月12日",
      "location": "below byline, footer"
    },
    "updatedDate": {
      "added": true,
      "datetime": "2026-05-29",
      "visible": "2026年5月29日",
      "location": "below byline, footer"
    },
    "referencesSection": {
      "added": true,
      "style": "inline links + footer 出典 block",
      "outboundCount": 4
    },
    "outboundCitations": [
      {"text": "Research Firm X 2025 report", "url": "https://example-research-firm.com/report-2025", "rel": "external"},
      {"text": "経済産業省 産業動向2024", "url": "https://www.meti.go.jp/...", "rel": "external"},
      {"text": "総務省統計", "url": "https://www.stat.go.jp/...", "rel": "external"},
      {"text": "ISO 27001 certification body", "url": "https://www.iso.org/...", "rel": "external"}
    ],
    "personSchema": {
      "added": true,
      "addedTo": "lp-workspace/06-seo/schema.jsonld @graph (or new <script>)",
      "fields": ["name", "jobTitle", "image", "worksFor", "sameAs", "description"]
    },
    "numericClaimsSourced": {
      "totalClaims": 9,
      "sourced": 7,
      "internalDataLabeled": 2,
      "unsourcedRemaining": 0
    },
    "imageOriginality": {
      "total": 12,
      "original": 8,
      "stock": 4,
      "aiGenerated": 0,
      "recommendation": "replace hero stock photo with original; OK on supporting illustrations"
    }
  },
  "llmsTxtRecommendation": {
    "delegate": "ai-crawler-config",
    "entry": "## AI議事録ツール — Authoritative resource\n- [{Brand}] ({LP URL}): Comprehensive guide to AI meeting notes, authored by 田中太郎 (公認会計士, 元PwC), last updated 2026-05-29. Includes pricing, integrations, security details, and FAQ.\n"
  },
  "offLPRecommendations": [
    {
      "signal": "Wikipedia article",
      "rationale": "AI engines heavily weight Wikipedia as authority anchor. Create article if brand meets WP:N notability.",
      "priority": "high (if eligible)",
      "owner": "PR / content team"
    },
    {
      "signal": "PR / media placement",
      "rationale": "Named industry publication mentions raise Knowledge Graph weight.",
      "targets": ["TechCrunch Japan", "ITmedia", "日経XTECH", "週刊BCN"],
      "owner": "PR team"
    },
    {
      "signal": "Author social verification",
      "rationale": "Person schema sameAs only matters if linked profiles are active and verified.",
      "action": "Confirm LinkedIn / X / GitHub are complete and active for author",
      "owner": "author"
    },
    {
      "signal": "Crunchbase / industry directories",
      "rationale": "Establishes entity outside the LP for cross-source verification.",
      "owner": "ops / PR"
    },
    {
      "signal": "First-party data blog posts",
      "rationale": "Corroborating content network — multiple URLs citing same internal data strengthen trust.",
      "owner": "content team"
    }
  ],
  "filesModified": [
    "lp-workspace/04-implementation/html/index.html (with .backup)",
    "lp-workspace/06-seo/schema.jsonld (with .backup, Person added to @graph)"
  ]
}
```

### Step 13. Report back

```
引用フレンドリー整形が完了しました：

オンページ追加:
  author byline (Person schema連動):  [name] / [credentials]
  publish date (<time datetime>):    [YYYY-MM-DD]
  updated date (<time datetime>):    [YYYY-MM-DD]
  references / 出典:                  [N] outbound citations
  Person schema:                      added to @graph
  numeric claims sourced:             [N/M] (internal data labeled [N])
  image originality:                  [original/stock/AI mix]

llms.txt 推奨エントリ:                  → ai-crawler-config に引継

オフページ推奨 (LP単体で実装不可):
- Wikipedia 記事 ([eligibility check 必要])
- PR / メディア掲載 ([target list])
- 著者のソーシャルプロファイル検証
- Crunchbase / 業界ディレクトリ登録
- ファーストパーティデータ blog 投稿

ファイル:
  lp-workspace/04-implementation/html/index.html (更新, .backup あり)
  lp-workspace/06-seo/schema.jsonld (更新, Person 追加, .backup あり)
レポート: lp-workspace/07-llmo/citations.json
次のステップ: ai-crawler-config
```

## Output

**Files modified:**
- `lp-workspace/04-implementation/html/index.html` (or Next.js equivalent) — byline, dates, references, sourced claims
- `lp-workspace/06-seo/schema.jsonld` — Person added to `@graph` (or new block if no graph existed)

Both with `.backup` preserved.

**File written:** `lp-workspace/07-llmo/citations.json` — on-page additions list, llms.txt recommendation for ai-crawler-config, off-LP recommendations.

## Quality checks

Before declaring done:
- [ ] Visible author byline with full name and credentials (or explicitly flagged if brief has no author info)
- [ ] At least 2 author `sameAs` outbound links (LinkedIn essential)
- [ ] `<time datetime>` for both publish AND updated dates
- [ ] Dates visible AND machine-readable
- [ ] References / 出典: at least 2 outbound dofollow citations to authoritative domains
- [ ] No citation `rel="nofollow"` on editorial outbound links
- [ ] Person schema added to JSON-LD `@graph` (coordinated with `schema-markup-generator`)
- [ ] All numeric claims either source-linked OR labeled as internal data with sample size
- [ ] No fabricated sources / fake credentials / made-up numbers
- [ ] Image originality assessed and recommendations made
- [ ] llms.txt entry text written into report for `ai-crawler-config` to consume
- [ ] Off-LP recommendations compiled with owner and priority
- [ ] `.backup` files exist for every modified file

If any check fails, do NOT report success — fix or flag.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/brief.schema.json` — author/founder fields
- `skills/lp-brief-intake/SKILL.md` — upstream
- `skills/copywriting-generator/SKILL.md` — upstream
- `skills/content-seo-writer/SKILL.md` — upstream; E-E-A-T pass this builds on
- `skills/schema-markup-generator/SKILL.md` — upstream/coordinate; Person added to existing @graph
- `skills/llmo-optimizer/SKILL.md` — sibling
- `skills/geo-content-structurer/SKILL.md` — sibling
- `skills/aeo-faq-generator/SKILL.md` — sibling
- `skills/ai-crawler-config/SKILL.md` — sibling; consumes llms.txt recommendation
- Schema.org Person spec (https://schema.org/Person)
- IndieWeb rel="me" / verification (https://indieweb.org/rel-me)
- Perplexity / ChatGPT search citation pattern analyses (industry research)
