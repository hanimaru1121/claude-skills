---
name: competitor-lp-analyzer
description: >
  This skill should be used when the user needs to analyze competitor landing pages — extracting section structures, headlines, CTAs, social proof, pricing strategies, and design choices — so the new LP can out-position them. Trigger when the user says "競合LPを分析して", "○○社のLP参考にして", "competitor research", "競合調査", "analyze these competitor pages", or whenever `lp-workspace/00-brief.json` contains URLs in `constraints.competitors` and `lp-workspace/01-analysis/competitors.json` does not yet exist. Make sure to use this skill whenever competitor URLs are present in the brief, even if the user didn't explicitly ask — downstream copywriting and positioning skills depend on this analysis to differentiate the LP.
---

# competitor-lp-analyzer

This skill fetches competitor landing pages, reverse-engineers their persuasion architecture (sections, headlines, CTAs, proof, pricing, objections handled), and writes a structured analysis to `lp-workspace/01-analysis/competitors.json`. Downstream skills — value-proposition-designer (for differentiation), copywriting-generator (to avoid sounding identical), lp-information-architect (to choose section order with intent), and ab-test-planner (to know what's already industry-standard vs. novel) — all read this file. The goal is NOT to copy competitors, but to map the territory so the new LP can stake a defensible position.

## When to use this skill

Run this skill when:
- `lp-workspace/00-brief.json` exists and `constraints.competitors` contains at least one URL or named company
- The user explicitly asks for competitor analysis
- The orchestrator (`lp-maker`) reaches the analysis tier

Do NOT use this skill when:
- No competitor URLs are provided (skip silently and tell the user; do not invent competitors)
- Competitors are only company names without URLs (ask the user for URLs, or note this as a limitation and produce a lighter analysis from public knowledge with explicit "low-confidence" tags)

## Inputs

Required:
- `lp-workspace/00-brief.json` — read `constraints.competitors[]` and `business.industry` for context

Optional but useful:
- `lp-workspace/01-analysis/personas.json` (if it exists) — to evaluate which competitor speaks to which persona

If `00-brief.json` is missing, STOP and tell the user to run `lp-brief-intake` first. WHY: without the brief, you don't know which industry context to interpret the competitors in, and analysis becomes generic.

## Process

### Step 1. Load inputs

Read `lp-workspace/00-brief.json`. Extract:
- `constraints.competitors[]` — list of URLs or company names
- `business.industry`, `business.productOrService`, `business.uniqueValue` — context for what to compare against
- `target.primaryPersona` — to evaluate competitor messaging fit

Create `lp-workspace/01-analysis/` if it does not exist.

### Step 2. Resolve URLs

For each entry in `competitors`:
- If it's already a URL, keep it
- If it's a company name, attempt to resolve via search (`WebSearch` tool) to find the official LP / product page. WHY: a company's home page isn't always a LP; prefer pages that look like marketing landing pages (long, single-purpose, with CTA above the fold).
- If you cannot resolve a URL with high confidence, ask the user to provide one rather than fetching the wrong page.

### Step 3. Fetch each competitor page

For each URL, fetch the page content. Choose the right tool:
- **First attempt: WebFetch** — fast, works for server-rendered pages
- **Fallback: a browser tool** (e.g. Claude in Chrome or another browser MCP — open the page, then read its text) — use when WebFetch returns near-empty body, indicating client-side rendering (React/Vue SPAs). WHY: many modern LPs render via JS and WebFetch will miss everything.
- If both fail (auth wall, geo-block), record the URL in a `failedToFetch` array in the output and move on. Do NOT fabricate analysis.

For each successful fetch, capture: full visible text, headline hierarchy (h1/h2/h3), button text, image alt text, meta description.

### Step 4. Extract structured analysis per competitor

For each fetched page, produce an object with these fields:

```
{
  "url": "...",
  "name": "...",                      // brand / product name
  "valuePropOneLiner": "...",         // their hero headline distilled
  "targetAudienceImplied": "...",     // who they're talking to (inferred from copy)
  "sectionStructure": [               // in order, top to bottom
    {"section": "hero",        "summary": "..."},
    {"section": "social-proof", "summary": "..."},
    {"section": "features",    "summary": "..."},
    {"section": "pricing",     "summary": "..."},
    {"section": "faq",         "summary": "..."},
    {"section": "footer-cta",  "summary": "..."}
  ],
  "headlines": {
    "hero": "...",
    "subhero": "...",
    "sectionH2s": ["...", "..."]
  },
  "ctas": {
    "primaryCtaText": "...",
    "primaryCtaPlacement": ["above-fold", "after-features", "footer"],
    "secondaryCtaText": "...",
    "frictionLevel": "low|medium|high"  // free signup = low, demo request = medium, contact sales = high
  },
  "socialProof": {
    "logoBar": true,
    "testimonials": 4,                 // count
    "caseStudies": 2,
    "statClaims": ["10万人が利用", "顧客満足度98%"],
    "thirdPartyAwards": ["..."]
  },
  "pricingStrategy": {
    "model": "subscription|one-time|freemium|hidden|tiered",
    "tiers": ["Free", "Pro $29", "Enterprise contact"],
    "anchorPricing": true,
    "annualDiscountShown": false
  },
  "designChoices": {
    "primaryColor": "#...",            // best guess from screenshots / CSS
    "tone": "playful|premium|trustworthy|technical|...",
    "imagery": "illustration|photo|3d|video|abstract",
    "density": "spacious|balanced|dense"
  },
  "objectionsHandled": ["価格", "解約", "セキュリティ", "..."],
  "strengths": ["...", "..."],         // what they do well
  "weaknesses": ["...", "..."],        // what's missing or weak
  "differentiationOpportunities": ["...", "..."]   // gaps the new LP can exploit
}
```

WHY this structure: each field maps directly to a downstream skill's input. `sectionStructure` feeds `lp-information-architect`. `ctas` feeds `conversion-flow-designer`. `objectionsHandled` feeds `objection-handler`. `differentiationOpportunities` feeds `value-proposition-designer`. Skipping any field weakens a downstream skill.

### Step 5. Produce a comparison table

After per-competitor analysis, build a top-level `comparisonTable` object that makes patterns visible at a glance:

```
"comparisonTable": {
  "dimensions": ["Hero hook", "Pricing visibility", "Social proof density", "Primary CTA friction", "FAQ length"],
  "rows": [
    {"competitor": "A", "Hero hook": "Problem-first", "Pricing visibility": "Hidden", ...},
    {"competitor": "B", "Hero hook": "Outcome-first", "Pricing visibility": "Public", ...}
  ]
}
```

WHY a table: lets the copywriter and IA architect see industry norms vs. outliers in seconds. If 4/5 competitors hide pricing, that's a strong signal worth respecting OR consciously breaking.

### Step 6. Synthesize insights

Add a top-level `insights` object:

```
"insights": {
  "industryNorms": ["全社が動画を使用", "全社が28日無料を提示"],
  "outlierMoves": ["B社のみ価格を一番上に表示"],
  "whiteSpace": ["どの社もユースケース別ページがない"],
  "recommendedDifferentiators": ["セットアップ時間にフォーカス", "..."]
}
```

WHY synthesis: raw data is not actionable. The next skills need a 30-second read.

### Step 7. Write the file

Write `lp-workspace/01-analysis/competitors.json`. If it already exists, back up to `competitors.json.backup` first per workspace conventions.

Structure:
```
{
  "generatedAt": "ISO timestamp",
  "competitors": [...],          // array of per-competitor objects
  "failedToFetch": [...],
  "comparisonTable": {...},
  "insights": {...}
}
```

### Step 8. Report back

Tell the user:
- How many competitors were analyzed successfully vs. failed
- The file path written
- 2–3 headline insights from `insights.recommendedDifferentiators`
- Suggest next: `target-persona-builder` and `value-proposition-designer`

## Output

**File written:** `lp-workspace/01-analysis/competitors.json`

No formal JSON Schema yet — follow the structure shown in Step 4–6.

## Quality checks

Before declaring done, verify:
- [ ] Every URL in `brief.constraints.competitors` is accounted for (either analyzed or listed in `failedToFetch`)
- [ ] Each per-competitor object has at minimum: `url`, `valuePropOneLiner`, `sectionStructure`, `ctas.primaryCtaText`
- [ ] `comparisonTable` covers at least 4 dimensions
- [ ] `insights.recommendedDifferentiators` has at least 2 concrete (non-generic) items
- [ ] No fabricated content for `failedToFetch` URLs — they are listed with reason only
- [ ] If pricing is hidden on the live site, do not invent prices

If any check fails, fix it before reporting completion.

## References

- `lp-workspace/00-brief.json` — input
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `skills/value-proposition-designer/SKILL.md` — downstream consumer of `differentiationOpportunities`
- `skills/lp-information-architect/SKILL.md` — downstream consumer of `sectionStructure` patterns
- `skills/objection-handler/SKILL.md` — downstream consumer of `objectionsHandled`
- `skills/copywriting-generator/SKILL.md` — downstream consumer of `headlines` and `ctas` (to avoid sounding identical)
