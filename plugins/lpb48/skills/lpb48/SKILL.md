---
name: lpb48
description: >
  This skill should be used when the user wants to build a landing page (LP) from any kind of input — a spec sheet, a business plan, a reference website URL, or a plain-language instruction like "make me an LP for X targeting Y". It orchestrates the complete LP production pipeline (brief → strategy → design → code → SEO → LLMO → QA → delivery) by chaining the specialized lpb48 skills together. Make sure to use this skill whenever the user mentions "LP", "ランディングページ", "landing page", "縦長サイト", "LP制作", "LP作って", "ウェブサイト作って", "サイト作成" — especially when the request implies a full LP build rather than editing one specific element. If the user only wants to work on one phase (e.g. "rewrite the copy"), defer to the relevant specialized skill instead.
---

# lpb48 (Orchestrator)

This is the master skill for end-to-end landing page production. It does not write copy, design, or code by itself — instead, it understands the user's intent, sets up the project workspace, and conducts the specialized lpb48 skills in the right order, with the right inputs, to produce a complete, delivery-ready LP.

## When to use this skill

Use this when the user wants a complete LP and you'd otherwise have to juggle dozens of considerations (copy, design, code, SEO, LLMO, legal, accessibility) yourself. The orchestrator exists so the user can just say "make me an LP" and trust that nothing important will be missed.

Do **not** use this skill when:
- The user wants to edit one specific aspect (use the specialized skill directly: `copywriting-generator`, `on-page-seo`, etc.)
- The user is asking conceptual questions about LP production rather than asking for one to be built

## Inputs (what the user might give you)

Any of these, or a combination:
- A business plan or service description (PDF, docx, text, or chat)
- A spec sheet (sections required, brand voice, constraints)
- A reference URL ("作りたいのはこんな感じ")
- A competitor URL ("○○社みたいなLP")
- Just a sentence ("ヨガスタジオの集客LP作って")

If almost nothing was given, the brief intake skill will fill the gaps via targeted questions.

## High-level pipeline

```
[lp-brief-intake]                                   Tier 1
     ↓
[competitor-lp-analyzer]  [reference-site-cloner]   Tier 1 (parallel if URLs provided)
[target-persona-builder]  [value-proposition-designer]
     ↓
[lp-strategy-planner]                               Tier 2
[lp-information-architect]
[conversion-flow-designer]
[copywriting-generator]   [objection-handler]
     ↓
[design-system-builder]                             Tier 3
[wireframe-generator]
[visual-mockup-designer]
[image-asset-planner]     [ui-microinteraction-designer]
     ↓
[lp-coder-html]  (or lp-coder-nextjs)               Tier 4
[image-asset-generator]
[responsive-optimizer]
[animation-implementer]
[form-builder]
[a11y-auditor]
     ↓
[performance-optimizer]   [lighthouse-fixer]        Tier 5
[asset-optimizer]
     ↓
[seo-keyword-researcher]                            Tier 6
[on-page-seo]
[schema-markup-generator]
[technical-seo-auditor]
[content-seo-writer]
     ↓
[llmo-optimizer]                                    Tier 7
[geo-content-structurer]
[aeo-faq-generator]
[citation-friendly-formatter]
[ai-crawler-config]
     ↓
[analytics-installer]                               Tier 8
[conversion-tracking-setup]
[ab-test-planner]
     ↓
[lp-qa-checker]                                     Tier 9
[cross-browser-tester]
[legal-compliance-checker]
[accessibility-tester]
     ↓
[deployment-helper]                                 Tier 10
[cms-integration] (optional)
[post-launch-monitor]
[iteration-planner]
```

## Process

### Step 1. Initialize workspace

Create a `lp-workspace/` directory in the user's working folder. This is the single source of truth that every downstream skill reads and writes. The structure is defined in `references/workspace-schema.md` — read it if needed.

If the user already has a workspace (one of the `00-brief.json` style files exists), ask whether to continue with it or start fresh.

### Step 2. Run intake

Invoke `lp-brief-intake`. It will:
- Parse every input the user has given (files, URLs, free text)
- Identify gaps
- Ask focused clarifying questions only for the gaps that matter
- Write `lp-workspace/00-brief.json`

Do not move on until `00-brief.json` exists and is complete.

### Step 3. Run analysis (parallel-safe)

These four skills can run independently because they don't depend on each other's outputs:
- `competitor-lp-analyzer` — if competitor URLs were given
- `reference-site-cloner` — if reference URLs were given
- `target-persona-builder` — always
- `value-proposition-designer` — always

Skip the URL-based ones if no URLs were provided.

### Step 4. Strategy and content

Run these in this order — each builds on the previous:
1. `lp-strategy-planner` — defines CV, KPI, narrative
2. `lp-information-architect` — section structure and order
3. `conversion-flow-designer` — CTA placement and micro-conversions
4. `copywriting-generator` — full copy for every section
5. `objection-handler` — adds objection-handling sections to copy

Show the user the proposed section structure (IA) before generating full copy. This is the one place where a wrong direction is most expensive to fix later.

### Step 5. Design

1. `design-system-builder` — **first proposes 3 clearly different design directions** (`references/design-directions.md`) and lets the user choose, then builds colors, type and spacing tokens around it, with a layout pattern for every section
2. `image-asset-planner` — what images are needed and where they come from (the user's own photos first, then generated if a tool is connected, then placeholders with a shot list)
3. `wireframe-generator` — structural wireframes following the direction's section plan
4. `visual-mockup-designer` — high-fidelity mockup, using real/generated images where available, then a **screenshot-based visual review** (`references/visual-review.md`) with every axis ≥ 4 before it is shown
5. `ui-microinteraction-designer` — animation specs

Show the mockup to the user for sign-off before coding — with the chosen direction, the screenshots and the visual-review scores. If `lp-parts-scout` is installed and the user wants more polish, it can collect real-world examples per part after the direction is chosen.

WHY this order: the direction decides the layouts and the kind of images; images planned before the mockup let the mockup be judged with real pictures instead of grey boxes.

### Step 6. Implementation

Based on `brief.project.deliveryFormat`:
- `static-html` → run `lp-coder-html` (primary path)
- `nextjs` → run `lp-coder-nextjs`
- `hybrid` → run both

Then in any order:
- `image-asset-generator` — produces actual images per `image-spec.json`
- `responsive-optimizer`
- `animation-implementer`
- `form-builder`
- `a11y-auditor`

### Step 7. Performance + SEO + LLMO

These can run in parallel. They all read the implemented HTML and write reports / patches:
- Tier 5: `performance-optimizer`, `lighthouse-fixer`, `asset-optimizer`
- Tier 6: `seo-keyword-researcher` → `on-page-seo` → `schema-markup-generator` → `technical-seo-auditor` → `content-seo-writer`
- Tier 7: `llmo-optimizer` → `geo-content-structurer` → `aeo-faq-generator` → `citation-friendly-formatter` → `ai-crawler-config`

### Step 8. CRO instrumentation

- `analytics-installer` — GA4 / GTM / Clarity
- `conversion-tracking-setup` — event definitions
- `ab-test-planner` — first test hypotheses

### Step 9. QA

Run all four QA skills before declaring the LP done:
- `lp-qa-checker` — linkrot, typos, layout
- `cross-browser-tester` — Chrome / Safari / Firefox / Edge
- `legal-compliance-checker` — 景表法 / 特商法 / 薬機法 / 個情法 (if Japanese market)
- `accessibility-tester` — WCAG checks

If any QA skill reports critical issues, fix them and re-run before deploy.

### Step 10. Deploy + monitor

- `deployment-helper` — host setup guide
- `cms-integration` — if CMS connection requested
- `post-launch-monitor` — dashboard config
- `iteration-planner` — next-cycle hypothesis

## Decision rules

### When to ask the user

Ask the user — don't decide silently — at these checkpoints:
1. **After intake** — show the brief, get sign-off
2. **After IA** — show the section structure, get sign-off
3. **Design** — show the 3 design directions and get a choice; then show the mockup (with screenshots and visual-review scores) and get sign-off
4. **Before deploy** — final review

For everything else, make a sensible default and tell the user what you chose. Do not stop the pipeline for low-stakes decisions.

### When to run sub-skills in parallel

Skills inside the same tier that don't depend on each other can run in parallel. When using subagents, spawn them in the same turn. Within strategy and design tiers, however, prefer sequential execution because later skills depend on earlier outputs.

### When the user requests a partial run

If the user says "just do design and code" or "redo the copy", skip to the relevant tier. Always validate that the upstream artifacts exist; if they don't, run the missing upstream skills first.

### When the user requests a specific tech stack

The `brief.project.deliveryFormat` field decides this. If the user changes their mind mid-project, re-run from the implementation tier.

## Output

By the end of a full run, `lp-workspace/` contains:
- Complete LP code in `04-implementation/` (HTML or Next.js)
- Full reports and configs in `05-optimization/` through `10-deploy/`
- A final summary report `lp-workspace/SUMMARY.md` that lists every file produced, with a short description of each

Present the SUMMARY.md to the user and point them to the key deliverables (if the environment has a tool for showing files, use it).

## Quality gates

Before declaring the LP complete, verify:
- [ ] `00-brief.json` validates against `brief.schema.json`
- [ ] All sections in IA have corresponding copy
- [ ] Design tokens are referenced by code (no hardcoded colors/sizes)
- [ ] The implemented page follows the chosen direction and passed the visual review on real screenshots (`09-qa/visual-review.json`, all axes ≥ 4 or weaknesses reported)
- [ ] Lighthouse mobile score ≥ 90 across all four categories
- [ ] All forms work and have validation
- [ ] No console errors in any browser
- [ ] Legal compliance check has no critical flags
- [ ] WCAG AA passes
- [ ] All required Japanese legal text is present (特商法表記, プライバシーポリシー) if applicable

If any gate fails, return to the relevant skill and re-run.

## References

- `references/workspace-schema.md` — full file structure
- `references/copywriting-frameworks.md` — copy frameworks dictionary
- `references/lp-section-patterns.md` — what each section must contain
- `references/design-directions.md` — the 12 design directions and how to choose
- `references/layout-patterns.md` — hero/section layout patterns and rhythm rules
- `references/visual-review.md` — screenshot-based visual review (`scripts/shoot.py`)
- `references/schemas/*.json` — JSON Schemas for every workspace artifact
