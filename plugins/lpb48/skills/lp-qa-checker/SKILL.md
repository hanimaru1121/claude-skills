---
name: lp-qa-checker
description: >
  This skill should be used when the user wants a final pre-delivery QA check over the built landing page — catching broken anchors, placeholder text, debug logs, missing form endpoints, dead CTAs, typos, inconsistent brand names, malformed phone/email/address formats, wrong currency or date locale, and sloppy whitespace. Triggers include "QAして", "最終チェックして", "誤字脱字なおして", "リンクチェック", "プレースホルダー残ってない？", "本番前チェック", "QAパス", "納品前チェック", "崩れチェック", "final QA", "pre-launch check", "lint the LP", or when the orchestrator (`lpb48`) reaches Tier 9 Step 1. Make sure to use this skill whenever the LP is otherwise complete and the user is about to hand it off, because this is the cheap deterministic sweep that catches the embarrassing-but-easy mistakes no client wants to receive.
---

# lp-qa-checker

This skill is the final mechanical QA pass before delivery. It is NOT a strategy review, a design critique, or a legal audit (those live in their own Tier 9 skills). It is the deterministic sweep that catches the things every client immediately notices and no client should ever see: a `<a href="#pricng">` that 404s the page, a "Lorem ipsum dolor sit amet" still in the testimonials section, a `console.log("here")` shipped to production, a contact form whose `action="#"` silently swallows leads, a brand name spelled three different ways across one page, and a Japanese phone number written `0312345678` instead of `03-1234-5678`.

Why this matters: the strategic, design, and SEO work upstream can be flawless and the LP still gets rejected at delivery because of one typo in the headline or one broken link in the footer. These mechanical issues are the ones that destroy trust fastest — the visitor reads "効果絶代" instead of "効果絶大" and concludes the whole company is sloppy. Catching them now is a 10-minute fix; catching them after launch is a credibility loss. This skill is the QA equivalent of `prettier --check` plus a spellchecker plus a link checker — boring, deterministic, and indispensable.

## When to use this skill

Run this skill when:
- `lp-workspace/04-implementation/html/` or `nextjs/` exists with a complete build
- All upstream content tiers are finalized (copy, design, SEO, LLMO, CRO snippets)
- The orchestrator (`lpb48`) reaches Tier 9 Step 1
- The user says "QAして" / "最終チェック" / "誤字なおして" / "リンクチェック" / "崩れてない？" / "プレースホルダー残ってない？"
- Right before deployment to staging or production

Do NOT use this skill when:
- The implementation doesn't exist yet — route to `lp-coder-html` / `lp-coder-nextjs`
- The user wants legal / 景表法 / 特商法 / 薬機法 review — that's `legal-compliance-checker`
- The user wants accessibility deep-dive — that's `accessibility-tester`
- The user wants cross-browser compat — that's `cross-browser-tester`
- The user wants a strategic / copy critique — that's not QA; route to `copywriting-generator` for a rewrite

## Inputs

Required:
1. `lp-workspace/04-implementation/html/` OR `lp-workspace/04-implementation/nextjs/` — the files to audit and fix. WHY: this skill operates on the final implementation, not the mockup or the copy JSON — by Tier 9, drift between sources is the norm and the implementation is the source of truth.

Optional (read if present):
2. `lp-workspace/00-brief.json` — `project.language`, `business.brandName`, `business.contact.{email,phone,address}`, `project.locale`. WHY: brand name capitalization and locale-specific formatting need a canonical source; the brief is it.
3. `lp-workspace/02-strategy/copy.json` — to cross-check that visible copy on page still matches the approved copy (drift detection).
4. `lp-workspace/02-strategy/ia.json` — section IDs to validate every anchor link resolves.
5. `lp-workspace/06-seo/on-page.json` — canonical brand name spelling, meta title/description for consistency.

If implementation is missing, halt:

```
QAには実装ファイルが必要です：
- lp-workspace/04-implementation/html/ または nextjs/ [不足 → lp-coder-html / lp-coder-nextjs]
```

## Process

### Step 1. Load files and build the inventory

Read every `*.html`, `*.css`, `*.js`, `*.jsx`, `*.tsx`, `*.json` under the implementation directory. Build inventories of:
- All anchor IDs (`id="..."` attributes)
- All anchor link targets (`href="#..."`)
- All external links (`href="http..."`, `href="https..."`, `href="//..."`)
- All image references (`src="..."`, CSS `url(...)`)
- All form `action="..."` attributes and submit handlers
- All `<img>` `alt` attributes
- All occurrences of the brand name (case-insensitive search)
- All occurrences of phone-number-shaped, email-shaped, and currency-shaped strings

WHY build inventories first: every check below joins against these. Doing the parse once and querying many times beats re-parsing per check.

### Step 2. Internal link / anchor integrity

For every `href="#X"`, verify there is exactly one `id="X"` (or `name="X"` on an `<a>`) on the page. Common failures:
- Typo in the anchor (`#pricng` vs `#pricing`)
- Section was renamed but nav link wasn't updated
- Multiple elements with the same `id` (HTML invalid)
- Empty `href="#"` placeholders left from scaffolding

WHY this matters: a broken in-page anchor on the nav silently kills your primary conversion path on mobile menus. Most users hit it before any analytics catches it.

Fix:
- For typos with an obvious match in the IA section list, repoint the link to the correct ID.
- For genuinely missing targets, flag to user — DON'T invent a section.
- For duplicate IDs, rename the lower-priority duplicate and update its references.
- For `href="#"` empties on real CTAs, flag to user with a clear message ("Hero CTA points to `#` — needs real target.").

### Step 3. External link sanity

For every external `href="http(s)://..."` or protocol-relative:
- Verify `target="_blank"` ALSO has `rel="noopener noreferrer"`. WHY: without `noopener`, the linked page can use `window.opener` to phish the original tab; without `noreferrer`, you leak the visitor's referrer URL, which can include UTM/PII.
- Flag any link to localhost, `example.com`, `placeholder.com`, `lipsum.com`, `your-domain.com`, or similar test domains.
- Flag any `mailto:` to `example@example.com` or `info@your-domain.com`.
- Flag any `tel:` that doesn't match the brief's contact phone.

Fix `target="_blank"` missing `rel` directly. Flag dummy URLs to the user (cannot guess the real one).

### Step 4. Image alt text quality (mechanical layer; deep semantic check is `accessibility-tester`)

For every `<img>`:
- Has `alt` attribute (even if empty).
- `alt` is NOT literally `image`, `picture`, `photo`, `img`, `icon`, `logo` (alone), the filename (`hero.png`, `image123.jpg`), or a file path.
- `alt=""` is only acceptable on decorative images (carries `role="presentation"` or is clearly a background pattern by context).

WHY this overlaps `a11y-auditor`: that skill ran in Tier 4 on the freshly-implemented code; in Tier 9 we re-verify because images may have been swapped by `image-asset-generator` or hand-edited since.

Fix:
- If `image-spec.json` has a descriptive alt for the file, use it.
- If brief has the same image referenced with copy, use surrounding copy as context to draft alt.
- Otherwise flag.

### Step 5. Placeholder / lorem ipsum sweep

Regex sweep the page content for:
- `Lorem ipsum`, `lorem ipsum` (case-insensitive)
- `TODO`, `FIXME`, `XXX`, `placeholder` (case-insensitive)
- `テキストが入ります`, `ここにテキスト`, `サンプルテキスト`, `ダミーテキスト`, `ダミー画像`
- `見出しが入ります`, `タイトルが入ります`
- `[ここに...]`, `<ここに...>`, `{{...}}` unfilled template syntax
- `John Doe`, `田中太郎` if not the brief's actual contact person
- `XX社`, `○○株式会社` placeholder company names
- `999-9999`, `000-0000-0000`, `XXX-XXXX-XXXX` placeholder phones
- `123 Main St`, `〒000-0000` placeholder addresses

WHY: lorem ipsum in delivered LPs is a meme for a reason — it slips through more often than anyone expects, especially when copy was hand-pasted late.

Fix: cannot replace with real content (don't know it). Flag with section, line, and snippet. If brief has the real value (brand name, phone, etc.), AUTOFIX with brief value AFTER confirming the surrounding context truly intended that value.

### Step 6. Debug statement sweep

In all `*.js`, `*.jsx`, `*.tsx`:
- `console.log`, `console.debug`, `console.info`, `console.warn` — flag (warn may be intentional; log/debug rarely is)
- `debugger;`
- `alert(`
- Commented-out blocks (e.g. `/* … */` larger than ~5 lines or `//` runs more than 5 lines)

WHY: `console.log` in production isn't catastrophic on its own, but leaked debug prints reveal internals (variable names, response shapes) that competitors and attackers find useful. `debugger;` halts the page in devtools-open visitors. `alert()` is jarring and breaks UX.

Fix: remove `console.log`, `console.debug`, `debugger;`, `alert()` directly. Keep `console.error` (real error reporting). Flag large commented-out blocks (might be intentional notes).

### Step 7. Form action / submit handler integrity

For every `<form>`:
- `action` is NOT `#`, `""`, `/api/lead` (the lp-coder-html placeholder), `https://example.com`, or absent.
- If the form uses JS submit, the handler POSTs to a real endpoint (not `console.log(formData)`).
- Hidden honeypot field is wired (sanity check only).

WHY: a form that looks like it works but discards leads is a worst-case failure — the user runs ad spend into a page that converts to /dev/null. This must be caught.

Fix: cannot invent the endpoint. Flag loudly: "Form action is placeholder — real endpoint required before launch."

### Step 8. CTA destinations

For every primary/secondary CTA (`<a class="...cta...">`, `<button data-cta>`, or any `<a>`/`<button>` inside Hero, Pricing, FAQ-bottom, Footer-final-cta sections):
- The CTA leads somewhere meaningful (an in-page section, a form, a real URL).
- The destination matches the CTA label (CTA "今すぐ無料相談" → leads to contact form, not pricing).

WHY: dead CTAs are the most expensive QA failure — they cost conversions on every visit until fixed.

Fix: align destination to the section the CTA's label promises if obvious; otherwise flag.

### Step 9. Typo / grammar sweep (language-aware)

Read `brief.project.language`. Branch:

**Japanese (`ja`):**
- Run common Japanese typo patterns:
  - 誤字: 効果絶代→効果絶大, 専問→専門, 環境→環境 (check 旧字), 一遍→一辺/一片, 御社→貴社 (context: when writing TO 御社 it's 貴社), など
  - 助詞: 「を」「が」「は」 misuse patterns (heuristic only — flag, don't fix)
  - 半角全角混在: half-width numbers in Japanese running text (often OK, but flag for inconsistency)
  - 句読点: 「、」と「,」、「。」と「.」 混在 within a single sentence
  - 二重否定の混乱
  - 「お問合せ」vs「お問い合わせ」(latter is the form-standard); pick one and unify
- Honorific consistency: 「です・ます」と「だ・である」混在 within one section
- Brand name capitalization: e.g. "iPhone" not "Iphone", "JavaScript" not "Javascript", "メルカリ" not "メルカリィ"

**English (`en`):**
- Common typos: "definately"→"definitely", "recieve"→"receive", "occured"→"occurred", "seperate"→"separate", "their/there/they're", "your/you're", "its/it's"
- Double spaces, trailing spaces.
- Inconsistent serial-comma usage within one section.
- "AI" vs "Ai" vs "ai" (use "AI").

**Other languages:** apply analogous common-mistake patterns; if no pattern set available for the language, do whitespace + double-space + leading/trailing space checks only and flag everything else for human review.

Fix only HIGH-CONFIDENCE typos (drop-in replacement, no ambiguity). For anything that could be intentional (e.g. casual register, dialect), FLAG don't fix.

### Step 10. Brand name consistency

Extract from `brief.business.brandName` (canonical). Search the implementation for every occurrence — case-insensitive. Detect:
- Inconsistent casing (e.g. "Notion" vs "notion" vs "NOTION")
- Inconsistent spacing (e.g. "lpb48" vs "lp maker" vs "lpmaker")
- Inconsistent punctuation in brand (e.g. "Co.,Ltd" vs "Co., Ltd." vs "株式会社")

WHY: brand inconsistency in one's own LP is the strongest "this was rushed" signal a visitor can get. Worse, it confuses Google's entity recognition for SEO.

Fix: normalize all occurrences to the brief's canonical spelling. If the brand has multiple legitimate forms (e.g. logo wordmark vs body text), preserve the form chosen per context but verify consistency within each context.

### Step 11. Contact info format

For phone numbers, emails, addresses extracted in Step 1:
- **Phone numbers** — match brief's contact phone. Format per locale:
  - Japan: `03-1234-5678` (Tokyo), `090-1234-5678` (mobile). Flag plain `0312345678` as needing hyphens.
  - US: `(555) 123-4567` or `+1-555-123-4567`.
  - International: leading `+CC` for clarity.
- **Email** — RFC 5322 syntactic check; verify domain matches brand (no free-webmail domain such as yahoo.co.jp for a corporate brand unless brief explicitly says so).
- **Addresses (Japan)** — postal `〒XXX-XXXX` format, prefecture starts the address line, half-width digits for numbers, proper kanji for 都道府県/区/市/町/村/番地/号. Flag if 〒 is followed by half-width hyphen vs full-width hyphen inconsistencies.
- **Addresses (US/intl)** — generic format check, state code uppercase, ZIP/postal validation.

Fix only when the canonical value is in the brief. Otherwise normalize formatting (add hyphens to phones, normalize spaces) but don't fabricate values.

### Step 12. Currency / number / date format consistency

Read `brief.project.locale`. Check:
- **Currency**: `¥1,000` (Japan) vs `$1,000.00` (US) vs `€1.000,00` (EU). Consistent symbol placement, thousand separators, decimal markers.
- **Numbers**: thousand separators consistent within a context. No mixed `1,000` and `1000` in the same pricing table.
- **Dates**:
  - Japan: `2026年5月29日` or `2026/05/29` or `2026-05-29` — pick one and unify per section.
  - US: `May 29, 2026` or `05/29/2026`.
  - EU: `29 May 2026` or `29/05/2026`.
- **Percentages**: `30%` vs `30 %` (most styles: no space). Pick one and unify.

Fix to the dominant format within the LP if inconsistent. If no dominant format, fix to the locale default.

### Step 13. Whitespace / formatting

For each file:
- Trailing whitespace on lines — strip.
- Mixed indentation (tabs and spaces in same file) — normalize to file's dominant indent (usually 2 spaces in HTML/CSS/JS).
- Multiple consecutive blank lines (>2) — collapse to 1.
- Final newline missing — add.
- BOM at start of file — remove (causes layout issues in some browsers' first byte parsing).

WHY: not visible to end users, but matters for diff hygiene, ESLint/Prettier, and the next developer who opens the file.

Fix all of these directly.

### Step 13b. Visual review on real screenshots

Follow `${CLAUDE_PLUGIN_ROOT}/skills/lpb48/references/visual-review.md` on the implemented page (`scripts/shoot.py` in the lpb48 skill folder): desktop and mobile, first view and full page. Score the six axes, check the rhythm rules in `layout-patterns.md` and that the page still follows `design-tokens.json` → `direction`. Any axis ≤ 3 is a **major** issue in the report (with the screenshot and the concrete cause, e.g. "pricing, voices and steps are all three equal cards"). Write `09-qa/visual-review.json`. WHY: links, typos and forms can all be perfect on a page nobody wants to read; how it looks is part of quality.

### Step 14. Write the QA report

Write `lp-workspace/09-qa/qa-report.json`:

```json
{
  "auditedAt": "ISO-8601 timestamp",
  "implementation": "html" or "nextjs",
  "language": "ja" or "en" or other,
  "locale": "ja-JP" or other,
  "summary": {
    "issuesFound": 42,
    "issuesFixed": 35,
    "issuesFlaggedForUser": 7
  },
  "byCategory": {
    "internalLinks": { "found": 2, "fixed": 2, "flagged": 0 },
    "externalLinks": { "found": 3, "fixed": 3, "flagged": 0 },
    "imageAlt": { "found": 4, "fixed": 3, "flagged": 1 },
    "placeholders": { "found": 5, "fixed": 0, "flagged": 5 },
    "debugStatements": { "found": 6, "fixed": 6, "flagged": 0 },
    "formActions": { "found": 1, "fixed": 0, "flagged": 1 },
    "ctaDestinations": { "found": 2, "fixed": 2, "flagged": 0 },
    "typos": { "found": 8, "fixed": 6, "flagged": 2 },
    "brandConsistency": { "found": 4, "fixed": 4, "flagged": 0 },
    "contactInfo": { "found": 3, "fixed": 3, "flagged": 0 },
    "currencyDateFormat": { "found": 2, "fixed": 2, "flagged": 0 },
    "whitespace": { "found": 12, "fixed": 12, "flagged": 0 }
  },
  "issues": [
    {
      "id": "qa-001",
      "category": "internalLinks",
      "severity": "high",
      "file": "index.html",
      "line": 142,
      "before": "<a href=\"#pricng\">料金</a>",
      "after": "<a href=\"#pricing\">料金</a>",
      "status": "fixed",
      "explanation": "Typo in anchor; matched to existing section id 'pricing'."
    },
    {
      "id": "qa-002",
      "category": "formActions",
      "severity": "critical",
      "file": "index.html",
      "line": 387,
      "before": "<form action=\"/api/lead\">",
      "status": "flagged",
      "explanation": "Form action is placeholder from lp-coder-html. Real submission endpoint required before launch."
    }
  ]
}
```

Severity scale: `critical` (will lose conversions / break the page) > `high` (visible mistake) > `medium` (formatting / consistency) > `low` (whitespace).

### Step 15. Report back

```
QAチェックが完了しました：
対象: lp-workspace/04-implementation/{html|nextjs}/
検出: [N] 件 / 自動修正: [M] 件 / 要ユーザー確認: [K] 件

主な修正:
- 内部アンカーリンク [N] 件
- target=_blank に rel=noopener noreferrer [N] 件
- alt text 改善 [N] 件
- console.log / debugger 除去 [N] 件
- 誤字 [N] 件 (例: 効果絶代→効果絶大)
- ブランド表記統一 [N] 件
- 電話番号 / 日付 / 通貨フォーマット統一 [N] 件
- 末尾空白 / インデント正規化 [N] 件

要ユーザー対応:
[K件のフラグ項目を箇条書きで列挙、ファイル/行番号と説明付き]

レポート: lp-workspace/09-qa/qa-report.json
次のステップ: cross-browser-tester / legal-compliance-checker / accessibility-tester
```

## Output

**Files modified:** files under `lp-workspace/04-implementation/{html|nextjs}/` (direct edits per fix).

**File written:** `lp-workspace/09-qa/qa-report.json` — full audit log with per-issue file/line, before/after, status, severity, explanation.

## Quality checks

Before declaring done:
- [ ] Every `href="#X"` has exactly one matching `id="X"`
- [ ] Every `target="_blank"` also has `rel="noopener noreferrer"`
- [ ] Zero remaining `Lorem ipsum`, `TODO`, `placeholder`, `ここにテキスト`, `XX社`, `999-9999`
- [ ] Zero `console.log` / `console.debug` / `debugger;` / `alert(` in shipped JS
- [ ] Every `<form>` action is either flagged or confirmed real
- [ ] Every CTA leads somewhere
- [ ] Every `<img>` has a non-placeholder `alt`
- [ ] Brand name is spelled the same everywhere
- [ ] Phone numbers / emails / addresses follow locale format
- [ ] Currency / number / date formats consistent
- [ ] No trailing whitespace, no mixed indent, final newline present
- [ ] Report JSON valid; every issue has file + line + severity + status
- [ ] Flagged issues are explained clearly enough for the user to act

If any check fails, do NOT report success — fix it or document it as flagged.

## References

- `${CLAUDE_PLUGIN_ROOT}/skills/lpb48/references/workspace-schema.md` — output location and reporting rules
- `skills/lp-coder-html/SKILL.md`, `skills/lp-coder-nextjs/SKILL.md` — upstream implementations being audited
- `skills/copywriting-generator/SKILL.md` — source of truth for visible copy; drift detection joins here
- `skills/legal-compliance-checker/SKILL.md` — sibling Tier 9; legal claims (not handled here)
- `skills/accessibility-tester/SKILL.md` — sibling Tier 9; semantic a11y (not handled here)
- `skills/cross-browser-tester/SKILL.md` — sibling Tier 9; browser compat (not handled here)
- `skills/deployment-helper/SKILL.md` — downstream Tier 10; only proceeds when this skill's flagged list is empty
