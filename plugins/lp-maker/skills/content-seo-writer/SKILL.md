---
name: content-seo-writer
description: >
  This skill should be used when the user wants the body copy of the landing page rewritten for E-E-A-T (Experience, Expertise, Authoritativeness, Trustworthiness) and natural keyword integration — adding first-hand examples, dates and numbers, expert credentials, source citations, trust signals, and ensuring content depth comprehensively covers the search intent without keyword stuffing or thin-page risk. Triggers include "E-E-A-T", "EEAT", "コンテンツSEO", "content SEO", "本文SEO", "信頼性追加", "E-A-T", "thin content", "薄いコンテンツ", "コンテンツリライト", "信頼性向上", "expertise signal", or when the orchestrator (`lp-maker`) reaches Tier 6 Step 5 after `technical-seo-auditor`. Make sure to use this skill whenever the LP body needs ranking credibility, because Google Search Quality Rater Guidelines explicitly grade content on E-E-A-T, AI answer engines preferentially cite pages demonstrating expertise, and thin pages lose ranking momentum even with perfect on-page meta.
---

# content-seo-writer

This skill closes the SEO loop on the actual words a visitor reads. Meta tags, JSON-LD, and sitemap signal what the page is supposed to be about; this skill makes the body deliver. The framework is Google's Search Quality Rater Guidelines' E-E-A-T — Experience, Expertise, Authoritativeness, Trustworthiness — and the practical work is concrete: add specific examples and dates, cite credentials and sources, surface "about" details, expose contact and policy info, ensure body depth matches search intent, and weave the primary keyword in at natural density without forcing it.

E-E-A-T isn't a metric Google publishes. It's a quality framework their human raters use to label training data for the algorithms that DO rank pages. Sites that score high on E-E-A-T in rater workflows correlate with high rankings on YMYL (Your Money Your Life) topics and increasingly elsewhere. For AI answer engines (Perplexity, ChatGPT, Gemini, Google AI Overviews), the same signals — named experts, dated examples, cited sources — drive whether your page gets quoted as the answer. This skill is the difference between a page that looks SEO-optimized and a page that actually ranks and gets cited.

## When to use this skill

Run this skill when:
- `lp-workspace/02-strategy/copy.json` exists
- `lp-workspace/06-seo/keywords.json` exists
- `lp-workspace/04-implementation/html/index.html` (or `nextjs/`) exists
- The orchestrator (`lp-maker`) reaches Tier 6 Step 5
- The user says "E-E-A-T最適化" / "信頼性追加" / "薄いコンテンツを厚く" / "本文SEOリライト" / "improve content authority" / "rewrite for E-E-A-T"

Do NOT use this skill when:
- Inputs missing — halt and route
- The user wants meta tags only — that's `on-page-seo`
- The user wants JSON-LD — that's `schema-markup-generator`
- The user wants robots/sitemap — that's `technical-seo-auditor`
- The user wants AI-citation-optimized formatting — that's `citation-friendly-formatter` (Tier 7)
- The user wants tone/voice copy edits — that's `copywriting-generator` (Tier 2)

## Inputs

Required:
1. `lp-workspace/02-strategy/copy.json` — current copy by section. WHY: this skill rewrites copy; the JSON is the source of truth.
2. `lp-workspace/06-seo/keywords.json` — primary, supporting, LSI. WHY: natural integration needs the keyword map.
3. `lp-workspace/04-implementation/html/` (or `nextjs/`) — apply the same rewrites to the HTML that the user actually sees.

Optional:
4. `lp-workspace/00-brief.json` — `business.foundedYear`, `business.teamSize`, `business.credentials`, `business.address`, `business.contact`, `business.legalEntity`, `business.privacyPolicyUrl`. WHY: trustworthiness signals come from these.
5. `lp-workspace/01-analysis/personas.json` — vocabulary level for reading-level calibration.
6. `lp-workspace/01-analysis/value-prop.json` — examples and proof points to weave in.
7. `lp-workspace/06-seo/on-page.json` — to see which H2 rewrites the `on-page-seo` skill flagged for this skill to do.
8. `lp-workspace/02-strategy/objections.json` — for trust-section content (return policy, money-back guarantee, security).

If a required input is missing, halt with routing:

```
Content SEO リライトには以下が必要です：
- lp-workspace/02-strategy/copy.json [✓ or 不足 → copywriting-generator]
- lp-workspace/06-seo/keywords.json [✓ or 不足 → seo-keyword-researcher]
- lp-workspace/04-implementation/html/ or nextjs/ [✓ or 不足 → lp-coder-html / lp-coder-nextjs]
```

## Process

### Step 1. Load context and score the current state

Read all inputs. For each section in `copy.json`, run a quick baseline scorecard:
- Word count per section (aim for substantive depth in body sections)
- Presence of dates / specific numbers / named examples
- Presence of credentials / sources / citations
- Presence of "about" / team / company-history signals
- Presence of contact / address / legal-entity info
- Reading level (Japanese: 漢字 grade level; English: Flesch–Kincaid)
- Primary keyword count

This baseline drives the rewrite plan in Step 7.

### Step 2. Experience — first-hand details, dates, numbers

Experience is the newest addition to E-A-T (Google added the second E in late 2022). It asks: does the author actually have first-hand experience with this topic?

Rewrites to introduce:
- Specific dates ("2024年3月から", "Since launching in March 2024") — vs vague ("recently")
- Specific numbers ("導入後3週間で議事録作成時間が62%短縮", "Customers reduce churn by ~18% on average")
- Named examples ("製造業の山田工業株式会社では...", "Acme Corp's procurement team uses...") — anonymous "a client" reads as fabricated
- First-person observations ("運用してわかったのは...", "What we learned from 200 deployments...")
- Process screenshots / behind-the-scenes ("実際の管理画面は以下：", "Here's the actual dashboard our customers see")
- Time-stamped quotes ("2025年Q1の顧客アンケート", "Q1 2025 customer survey, n=412")

Where to add: introduction paragraphs of each major section, testimonial intros, case-study sections. Do NOT fabricate; if no real example exists, leave a `<!-- TODO: real customer example -->` comment and FLAG.

WHY: a page that demonstrates the writer has been there is dramatically more credible to both raters and LLM trust models than a page that summarizes consensus.

### Step 3. Expertise — credentials, sources, links to authority

Expertise is "does the author know the field?" Signals:
- Author byline with credentials ("執筆: 田中太郎 / 公認会計士 / 元PwC", "By Jane Doe, CPA, 12 years at Deloitte")
- Years of experience ("18年の業界経験", "After 12 years in enterprise sales")
- Specific technical terminology used correctly (the LSI keywords from keywords.json help here — they ARE the technical vocabulary)
- Citations to authoritative sources (research papers, government data, industry reports, named outlets)
- Outbound links to authoritative references (`.gov`, `.edu`, established media, official documentation)

Rewrites:
- Add author bio block to `<footer>` or below H1 if not already present
- Where a claim is factual ("市場規模は2024年で1.2兆円"), find a source ("出典: 経済産業省 [report name] 2024年版") and add it (in body or footnote)
- For technical sections, ensure LSI vocabulary appears (the page reading-level check verifies coverage)

Outbound link rule: nofollow only if the link is paid/affiliate. Editorial citations are dofollow — they MUST be (otherwise the page signals "I cite no one as authority").

WHY: pages that link out to sources are trusted MORE than pages that don't — counterintuitive but well-documented. The signal is "the author can be checked." LLMs preferentially cite pages that themselves cite (verifiable provenance chain).

### Step 4. Authoritativeness — about, social proof, brand mentions

Authoritativeness is the entity's reputation. Signals:
- Robust "About" / "会社情報" section with founding year, team size, mission
- Press mentions ("Featured in TechCrunch, Forbes Japan, 日経", "メディア掲載実績")
- Awards / certifications ("ISO 27001認証", "Gartner Cool Vendor 2024")
- Customer logos with permission
- Quantified scale ("500社以上の導入", "10,000+ active users", "$2M in ARR")
- Industry-recognized partners ("AWS Advanced Partner", "Microsoft Gold Partner")

Rewrites:
- Strengthen the "About" / company section with founded year, team size, mission statement
- Where press mentions exist (per brief), surface them in a "メディア掲載" / "As featured in" strip
- Where the brief lists certifications, integrate them into trust footer or near pricing CTA
- Customer logos: confirm permission exists per brief; if no permission, skip

WHY: authoritativeness is what Google uses to disambiguate "real company" from "drop-shipping store". Authoritative pages outrank similar-quality pages that lack the signals.

### Step 5. Trustworthiness — contact, policy, transparency

Trustworthiness is the most heavily weighted of the four for YMYL topics and increasingly elsewhere. Signals:
- Visible physical address (full, real)
- Phone number (clickable `tel:` link)
- Email or contact form
- Privacy policy link in footer
- Terms of service link in footer
- For Japanese sites: 特定商取引法に基づく表記 link (legally required for paid services)
- Return policy / money-back guarantee if applicable
- Secure transaction badges where transactions happen (SSL, Stripe / Square / GMO etc. badges)
- Legal entity name + 法人番号 / EIN where appropriate
- Date of last content update ("最終更新: 2025-05-29") — signals current

Rewrites:
- Audit footer: ensure address, phone, contact, privacy, TOS, 特商法 all present (the slots are usually there from lp-coder-html; populate with real values from brief)
- If brief.business.address is missing, FLAG — this is the biggest YMYL ranking factor for Japanese sites
- Add "最終更新日" near footer for content freshness
- If brief.business.legalEntity is set, surface "運営会社: {entity}" in footer

WHY: trust signals are the only on-page signals Google can verify against external sources (registered business, public listings, secure cert). They carry disproportionate weight.

### Step 6. Content depth — answer the search intent comprehensively

For the primary intent (from keywords.json.searchIntent.primary), the body must comprehensively cover the question a visitor came with.

Rules of thumb (calibrate to intent):
- **transactional** intent: 400–800 words is fine. Visitor wants to act, not read.
- **commercial** intent: 800–1500 words. Comparison, differentiation, proof.
- **informational** intent: 1500–3000 words. Comprehensive answer; ranks against blog posts.
- **navigational** intent: short is fine; visitor knows what they want.

Thin-page risk: under ~300 words on a commercial LP is risky — Google's helpful-content classifier may flag as low-value.

If a body section is thin given its intent, recommend a depth-add:
- Expand a comparison table
- Add a "What if I'm not sure?" FAQ-style block
- Surface common objections + answers
- Add a "use cases by persona" mini-section

Do NOT pad with filler — every added paragraph must increase information, not word count.

WHY length-by-intent: ranking #1 for a commercial KW typically requires a page that comprehensively answers the comparative question. Padding doesn't help; substantive depth does.

### Step 7. Reading-level calibration

For Japanese LPs: target 中学卒業程度 (junior high graduation) kanji level — i.e. 常用漢字 plus most jōyō. Avoid 旧字体, technical jargon without parenthetical explanation, overly formal 文語. WHY: the median LP visitor isn't a specialist; readability raises CV and lowers bounce.

For English LPs: target Flesch–Kincaid Grade 7–8 (roughly "Plain English"). Tools: Hemingway-style scoring. Rules: avg sentence length ≤ 20 words, avoid passive voice >10%, prefer 1–2 syllable words where natural.

Calibration rewrites:
- Break sentences > 60 chars (Japanese) / > 30 words (English)
- Replace jargon with plain term + parenthetical ("AIエージェント（自律的にタスクを実行するAI）")
- Active voice where possible

EXCEPTION: technical sections aimed at an engineering persona can stay at higher reading level — match the persona, not a generic target.

WHY: bounce rate is an INDIRECT ranking signal via user-satisfaction proxies, and AI answer engines preferentially quote concise, clearly-written passages.

### Step 8. Natural keyword integration — density and placement

Target densities (visible body text only):
- Primary KW: 0.5%–2% (typically 5–15 occurrences on a 1000-word page)
- Each priority-4 supporting KW: at least 1 occurrence
- LSI vocabulary: weave 60%+ of the LSI list into body where it reads naturally

Placement (where keywords actually help):
- First 100 words of body (intro paragraph) — primary KW once
- H2 of relevant section — supporting KW once (already handled by on-page-seo where possible)
- Body of relevant section — supporting KW + LSI mixed naturally
- Last paragraph / conclusion — primary KW once (signals topical closure)
- Anchor text of internal links (multi-page LPs) — KW where natural

Rules:
- Never repeat the KW in two consecutive sentences (reads as stuffing)
- Use synonyms and LSI in between to maintain semantic flow
- If the natural reading doesn't accommodate the KW, choose semantic flow over keyword count — Google's BERT/MUM handle synonyms well

WHY: density is a sanity check, not a target. Modern semantic search rewards topical coverage; the LSI list is the actual lever.

### Step 9. Apply rewrites to copy.json AND HTML

For each rewrite:
1. Update the relevant section in `copy.json` (the source of truth)
2. Update the corresponding section in `index.html` (so the user sees the change)
3. If both files exist, edit both; if one is missing, edit the other and flag

Backup before edit (workspace convention).

### Step 10. Verify reading level and density post-rewrite

Re-measure:
- Primary KW density now within 0.5%–2%
- Reading level within target
- Each priority-4 KW present at least once
- ≥60% of LSI list present

If any miss, iterate once. If still missing after one iteration, FLAG (don't force a third pass — diminishing returns).

### Step 11. Score the E-E-A-T scorecard

For each of the four axes, score 0–10:
- 0–3: signal essentially absent
- 4–6: signal present but generic
- 7–8: signal strong with specific examples / citations / data
- 9–10: signal exemplary — concrete examples, named credentials, authoritative sources, verifiable trust

This score is informational — it tells the user where the page stands and what specific gaps remain.

### Step 12. Write `lp-workspace/06-seo/content-seo-report.json`

```json
{
  "auditedAt": "2026-05-29T..",
  "eeatScorecard": {
    "experience": {
      "score": 8,
      "signalsAdded": [
        "added '2024年3月リリース' to about section",
        "added named customer (山田工業株式会社) in case-study intro",
        "added Q1 2025 survey reference with n=412"
      ],
      "remainingGaps": ["no behind-the-scenes screenshot — recommend product team supply"]
    },
    "expertise": {
      "score": 7,
      "signalsAdded": [
        "added author bio: '田中太郎 / 公認会計士 / 元PwC'",
        "added 3 outbound citations to 経済産業省 reports",
        "ensured LSI technical vocabulary (話者分離, 文字起こし, ...) appears in features section"
      ],
      "remainingGaps": ["no founder interview / podcast link — would strengthen further"]
    },
    "authoritativeness": {
      "score": 6,
      "signalsAdded": [
        "added '500社以上の導入実績' to hero subhead",
        "added customer logo strip (per brief's permitted list)"
      ],
      "remainingGaps": ["no press mentions in brief — request from PR team"]
    },
    "trustworthiness": {
      "score": 9,
      "signalsAdded": [
        "footer populated with full address, phone (tel: link), email",
        "linked Privacy Policy, Terms, 特定商取引法表記",
        "added 最終更新日: 2026-05-29",
        "added 運営会社: 株式会社 ProductCorp / 法人番号: ..."
      ],
      "remainingGaps": []
    }
  },
  "contentDepth": {
    "primaryIntent": "commercial",
    "targetWordCountBand": "800-1500",
    "actualWordCount": 1140,
    "withinTarget": true,
    "thinSections": []
  },
  "readingLevel": {
    "language": "ja",
    "targetGrade": "junior-high (中学卒業)",
    "estimatedGrade": "junior-high",
    "withinTarget": true,
    "longSentencesShortened": 7
  },
  "keywordIntegration": {
    "primary": "AI議事録",
    "primaryDensityPct": 1.31,
    "primaryDensityOk": true,
    "supportingKwAllPresent": true,
    "lsiCoveragePct": 72
  },
  "rewriteSummary": {
    "sectionsTouched": ["hero", "benefits", "about", "case-studies", "footer"],
    "wordsAdded": 320,
    "wordsRemoved": 145,
    "netChange": 175
  },
  "flaggedForOtherSkills": [
    "image-asset-generator: behind-the-scenes screenshot for experience signal",
    "user-action: request press mentions list from PR team",
    "user-action: confirm customer logos per brief.business.permittedLogos"
  ]
}
```

### Step 13. Report back

```
Content SEO リライトが完了しました：

E-E-A-T スコアカード:
  Experience:        [N]/10  ([N] 件の signal 追加)
  Expertise:         [N]/10  ([N] 件の credential / 出典追加)
  Authoritativeness: [N]/10  ([N] 件の social proof 追加)
  Trustworthiness:   [N]/10  (footer 信頼情報 完備)

コンテンツ深度:
  primary intent: [commercial/informational/...]
  目標語数帯: [N-M]   実語数: [K]   [OK / 薄い]

読みやすさ:
  目標: [junior-high / grade 7-8]   実測: [同等 / 上 / 下]
  長文短縮: [N] 文

キーワード:
  primary 密度: [N.NN]%   [OK / 要調整]
  supporting 全件含有: [✓ / N]
  LSI 含有率: [N]%

リライト範囲: [sections list]
語数変化: +[N] / -[M] (net: ±[K])

引継:
- image-asset-generator: behind-the-scenes 画像
- user-action: press / 顧客ロゴ 確認

ファイル: 
  lp-workspace/02-strategy/copy.json (更新, .backup あり)
  lp-workspace/04-implementation/html/index.html (更新, .backup あり)
レポート: lp-workspace/06-seo/content-seo-report.json
次のステップ: Tier 7 LLMO (llmo-optimizer, citation-friendly-formatter, aeo-faq-generator, ai-crawler-config)
```

## Output

**Files modified:**
- `lp-workspace/02-strategy/copy.json` — body content updated for E-E-A-T
- `lp-workspace/04-implementation/html/index.html` (or Next.js equivalent) — same updates applied to user-visible HTML

Both with `.backup` preserved.

**Report written:** `lp-workspace/06-seo/content-seo-report.json` — E-E-A-T scorecard, density, depth, reading level, rewrite summary.

## Quality checks

Before declaring done:
- [ ] copy.json AND HTML both reflect the same rewrites
- [ ] No fabricated content (no fake customer names, no invented credentials, no made-up stats)
- [ ] Specific dates and numbers added where claims were vague
- [ ] At least one named example (real customer / case) in body
- [ ] Author bio / credential block present (or flagged if no author info)
- [ ] At least 2 outbound citations to authoritative sources (or flagged)
- [ ] Footer trust block complete: address, phone, email, privacy, terms, 特商法 (Japanese), last-updated
- [ ] Primary keyword density 0.5%–2%
- [ ] At least 60% of LSI list integrated naturally
- [ ] Reading level within target for language
- [ ] No section under target word count for its intent (or flagged)
- [ ] No keyword stuffing (no two consecutive sentences with same KW)
- [ ] `.backup` files exist for every modified file
- [ ] E-E-A-T scorecard scored 0–10 per axis with concrete signals listed
- [ ] Report distinguishes "signals added" from "remaining gaps"

If any check fails, do NOT report success — fix it.

## References

- Google Search Quality Rater Guidelines (https://services.google.com/fh/files/misc/hsw-sqrg.pdf) — the canonical E-E-A-T framework
- Google Search Central / Creating helpful, reliable, people-first content (https://developers.google.com/search/docs/fundamentals/creating-helpful-content)
- Google: "What's E-E-A-T?" December 2022 announcement
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md` — backup and reporting rules
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/copy.schema.json` — input contract
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/schemas/keywords.schema.json` — input contract
- `skills/seo-keyword-researcher/SKILL.md` — upstream; KW map
- `skills/copywriting-generator/SKILL.md` — upstream; produced the body this skill refines
- `skills/on-page-seo/SKILL.md` — sibling; flagged headings for this skill to rewrite
- `skills/schema-markup-generator/SKILL.md` — sibling; FAQPage benefits from this content
- `skills/technical-seo-auditor/SKILL.md` — sibling; runs immediately before this
- `skills/citation-friendly-formatter/SKILL.md` — downstream (Tier 7); formats this content for LLM citation
- `skills/aeo-faq-generator/SKILL.md` — downstream (Tier 7); generates FAQ targeting AI answer engines
- `skills/legal-compliance-checker/SKILL.md` — downstream (Tier 9); verifies 特商法/景表法/薬機法 compliance of the rewritten content
