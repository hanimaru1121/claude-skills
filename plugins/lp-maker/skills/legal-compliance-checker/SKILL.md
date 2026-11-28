---
name: legal-compliance-checker
description: >
  This skill should be used when the user wants a legal/regulatory compliance check over the landing page — checking 景品表示法 violations (優良誤認/有利誤認 superlative claims), 特定商取引法 disclosure completeness, 薬機法 NG-words for cosmetics/health products, 個人情報保護法 privacy-policy presence, plus EU GDPR / California CCPA cookie consent when targeted. Triggers include "景表法", "特商法", "薬機法", "個情法", "リーガルチェック", "法務", "コンプライアンス", "誇大広告チェック", "プライバシーポリシー", "compliance", "GDPR", "CCPA", "クッキーバナー", "Cookie consent", "regulatory check", or when the orchestrator (`lp-maker`) reaches Tier 9. Make sure to use this skill whenever the LP makes any claim, sells anything, collects personal data, or targets Japanese / EU / California markets — which is virtually every LP. Note that it flags issues only and cannot replace licensed counsel.
---

# legal-compliance-checker

This skill is the regulatory guardrail before delivery. Landing pages are advertising, and advertising is regulated — in Japan principally by 景品表示法 (the Act against Unjustifiable Premiums and Misleading Representations), 特定商取引法 (the Act on Specified Commercial Transactions), 薬機法 (the Pharmaceutical and Medical Device Act, formerly 薬事法), and 個人情報保護法 (the Act on the Protection of Personal Information, "APPI"). For international audiences, EU GDPR and California CCPA add cookie-consent and data-subject-rights requirements. Violating any of these does not just risk fines — it risks 措置命令 (administrative order) with public name disclosure (公表), which is more damaging to a brand than the fine itself. The 課徴金 (surcharge) under 景表法 can reach 3% of relevant product sales over up to 3 years. A 特商法 violation can trigger business-suspension orders. A 薬機法 violation can trigger criminal prosecution for misleading representations about drugs and medical claims.

WHY all of this matters: rewriting a misleading claim costs minutes. Receiving a 措置命令 costs months and a public-relations crisis. This skill catches the recurring violations that LPs commit before they cost the client.

**This skill DOES NOT auto-fix legal issues.** Legal phrasing requires human judgment — "業界No.1" might be perfectly legal with the right footnoted survey reference, or grossly illegal without. "効果あり" might be fine for a food product or illegal for a cosmetic. The skill's job is to surface every potential violation with a clear explanation of the law and a recommendation for what the user should do (rephrase, add evidence footnote, remove claim, consult counsel). **This skill is NOT a substitute for review by licensed Japanese 弁護士 or regulatory specialist.** Always recommend the user have actual counsel review before launching products with significant regulatory exposure.

## When to use this skill

Run this skill when:
- Implementation exists at `lp-workspace/04-implementation/html/` or `nextjs/`
- The orchestrator reaches Tier 9
- The user says "リーガルチェック" / "景表法" / "特商法" / "薬機法" / "個情法" / "コンプライアンス" / "compliance check"
- Before any launch involving paid products/services, claims of effectiveness, health/beauty products, or personal-data collection
- When the LP targets Japan, EU, or California consumers

Do NOT use this skill when:
- The user wants the LP to be reviewed by a lawyer — recommend they engage one (this skill is automated and triage-level only)
- The implementation doesn't exist — route to `lp-coder-*`
- The user wants generic typo/QA — that's `lp-qa-checker`

## Inputs

Required:
1. `lp-workspace/04-implementation/html/` OR `nextjs/` — files to scan.

Optional but highly recommended:
2. `lp-workspace/00-brief.json` — `project.language`, `project.targetMarkets` (Japan / EU / US / etc.), `business.productCategory` (cosmetic / supplement / SaaS / financial / etc. — determines which 業法 applies), `business.legalName`, `business.address`, `business.representative`, `business.phone`, `business.email`, `business.pricingModel` (free / one-time / subscription), `business.returnPolicy`. WHY: legal review hinges on facts the brief carries.
3. `lp-workspace/02-strategy/copy.json` — claims and their context.
4. `lp-workspace/02-strategy/objections.json` — sometimes contains the strongest claims (case studies, testimonials).

If brief is missing key fields (legalName, address, returnPolicy, etc.) and the LP appears to be a paid product, FLAG this loudly — 特商法 disclosure is impossible to verify without these.

## Process

### Step 1. Determine which laws apply

Read the brief. Apply this decision table:

| Condition | Laws to check |
|---|---|
| LP targets Japan, makes ANY representation about a product/service | 景品表示法 (always) |
| LP targets Japan AND sells anything (一回限り or 継続) | 特定商取引法 |
| LP targets Japan AND involves cosmetics, hair products, medicines, medical devices, quasi-drugs, supplements, or anything resembling health/beauty claims | 薬機法 |
| LP collects ANY personal data (form, email opt-in, cookies, analytics) | 個人情報保護法 (Japan) — always |
| LP serves visitors from EU/EEA/UK | GDPR (cookies, consent, DPO contact) |
| LP serves visitors from California | CCPA / CPRA |
| LP targets US consumers generally with advertising claims | FTC Act §5 (deceptive advertising) |
| LP targets UK generally | ASA / CAP code |
| LP financial product targeting Japan | 金融商品取引法 / 出資法 — flag for specialist review (out of scope for this skill) |

The default is: every LP needs 景表法 + 個情法 checks. Most LPs also need 特商法. Health/beauty LPs always need 薬機法.

### Step 2. 景品表示法 (Premiums and Representations Act) check

Two main violation categories:

**A. 優良誤認 (Unjustifiable representations on quality)**

Search the implementation for claims that exceed what evidence supports. High-risk phrases (NG without proper substantiation):
- `業界No.1`, `日本一`, `世界No.1`, `満足度No.1` — require recent third-party survey with date, scope, and sample size noted on the page (typically as a footnote: 「※2026年4月、○○社調べ、20代女性500名アンケート」). Without it, the 措置命令 is near-automatic.
- `最高`, `最強`, `最安`, `最速`, `業界最高水準`, `最先端`, `史上最高` — similarly require evidence or qualifier ("当社調べ", "当社比" — which themselves must be defensible).
- `効果絶大`, `必ず痩せる`, `誰でも稼げる`, `絶対○○できる`, `100%○○`, `必ず○○`, `保証`, `確実に` — universally problematic; effectively non-falsifiable absolutes.
- `〇〇でNo.1` — "what dimension's No.1?" must be explicit and substantiated.
- Customer testimonial claims like `月収100万円達成`, `3ヶ月でマイナス20kg` — must be representative of typical outcomes OR carry the 「※個人の感想です。効果には個人差があります。」 disclaimer near the testimonial, AND must not be the predominant impression (消費者庁 guidance is that disclaimers don't excuse misleading dominant impressions).
- Before/after photos — see 薬機法 section; under 景表法 specifically, "before/after" for any product requires that the result be typical and substantiated.
- `創業○年`, `導入○社` — verify the brief carries those numbers.

WHY: the 消費者庁 actively monitors for these patterns. 措置命令 + 公表 (public name disclosure) is the typical first sanction. 課徴金 (3% of relevant sales, up to 3 years back) follows for serious cases.

**B. 有利誤認 (Misleading representations on price/terms)**

- `通常価格 ¥10,000 → 今だけ ¥3,000`, `50% OFF`, `特別価格` — the "通常価格" must be a real price actually sold at "for a meaningful period" (消費者庁 guideline: typically more than half of the preceding 8 weeks). Fake reference prices (二重価格表示) are explicitly forbidden.
- `今だけ`, `本日限り`, `期間限定`, `先着○名`, `残り○個` — fake urgency / countdown timers that always reset are illegal under 景表法. Verify the IA / interactions don't include a JS countdown that loops.
- `送料無料` — must clarify if conditional (e.g. "○○円以上の購入で送料無料").
- `全額返金保証` — must be backed by actual policy; conditions must be disclosed.
- `初月無料`, `無料で始められる` — must not hide an auto-renewal trap. If a subscription auto-renews after free period, that must be clearly disclosed near the offer (and is also a 特商法 disclosure requirement).

Flag every instance of the above. For each, output what the law expects (evidence / disclaimer / disclosure).

### Step 3. 特定商取引法 (Specified Commercial Transactions Act) disclosure check

If `brief.business.pricingModel` is anything other than "free", the page must include 特商法表記 (Tokushōhō hyōki). Search for a section/page that contains all of:

1. 販売業者名 (Seller's legal name) — must match brief's `business.legalName` (e.g. 「株式会社○○」 not just brand name).
2. 運営統括責任者 (Representative / 代表者名) — natural person's name.
3. 所在地 (Address) — full postal address (PO Box NOT acceptable for most businesses).
4. 電話番号 — must be reachable. NOT optional (since 2022 revision, "請求があった場合に遅滞なく開示" no longer suffices for online sales in most contexts).
5. メールアドレス — for inquiries.
6. 商品代金 / 役務の対価 — price (including 税込/税抜).
7. 商品代金以外の必要料金 — shipping, fees, etc.
8. 支払方法 (Payment methods).
9. 支払時期 (When payment is due).
10. 引渡時期 / 役務の提供時期 (Delivery / service-start timing).
11. 返品特約 (Return policy — when/how returns are accepted, who pays return shipping, deadline). If "返品不可" is the policy, that must be EXPLICITLY stated; silence does NOT mean "no returns" legally.
12. 動作環境 (For software/digital products: required OS, browser, hardware).
13. 申込みの有効期限 (If applicable).
14. 解約方法 (For subscriptions — must include cancellation method, deadline, retained amounts).

**The 2022 amendment** added requirements specifically for subscription / "ステマ" / 定期購入トラブル prevention:
- For subscriptions: the "最終確認画面" must show 分量, 価格, 支払時期/方法, 引渡時期, 申込撤回 / 解除 conditions all together — not buried.
- "定期購入" must be stated clearly when applicable.
- "解約条件" must be clearly disclosed and not designed to obstruct (e.g. phone-only cancellation when sign-up was online is presumptively a dark pattern and risky under both 特商法 and 景表法).

Search the implementation for a 特商法 page or section. If absent, flag CRITICAL: "特商法表記がページ内に見当たりません。販売を伴うLPでは表示義務があります。"

If present but missing fields, list each missing field individually.

### Step 4. 薬機法 (Pharmaceutical and Medical Device Act) check

Applies if the product is or could be confused with: 医薬品 (drug), 医薬部外品 (quasi-drug), 化粧品 (cosmetic), 医療機器 (medical device), 健康食品 / サプリメント (food/supplement category but often regulated by 薬機法 if claims overlap medicine).

NG words and patterns (non-exhaustive — flag any of these for review):

**Universal NG (for non-drug products claiming drug effects):**
- `治る`, `治す`, `完治`, `治療`, `緩和する`, `改善する` (if implying medical improvement)
- `効く`, `効果がある` (paired with disease name)
- `副作用がない`, `安全`, `絶対安全`, `100%安全`
- Specific disease/symptom names: `アトピー`, `ガン`, `糖尿病`, `アレルギー`, `高血圧`, `更年期障害` — paired with product = strong NG
- `医師推奨`, `専門医監修` without proper substantiation and disclosure
- `医薬品レベル`, `薬と同等` — strong NG even for supplements

**化粧品 (cosmetics) — limited to 56 permitted effects** (e.g. "肌を清浄にする", "化粧くずれを防ぐ", "皮膚の水分を保つ"). Anything beyond the 化粧品の効能の範囲 list is NG:
- `シミが消える`, `しわが消える`, `若返る`, `アンチエイジング` (without "年齢にあった〜" framing)
- `アトピーに効く`, `ニキビが治る` (specific symptom claims)
- Before/after photos for cosmetics are strongly restricted; if used, must be representative, with the disclosure that they are illustrative and individual results vary, and may still be flagged.

**健康食品 / サプリ — "健康増進" 範囲のみ可、疾病治療効果は NG**:
- 「免疫力を高める」「血圧を下げる」「視力が回復する」 — NG without 機能性表示食品 or 特定保健用食品 (トクホ) certification.
- 機能性表示食品 / トクホ なら認められる表現が異なる — verify the brief's category.

**医療機器** — class-specific regulations; flag for specialist review.

**Testimonials / 体験談 / 口コミ** — 薬機法 specifically restricts using 体験談 to imply medical effects on a non-drug product. Flag any "○○が治りました" / "○○が改善しました" style testimonial.

**Expert testimonials** — using 医師の写真や肩書きを商品保証として使うのはNG (景表法+薬機法併合違反のリスク). Verify any medical-professional endorsements are properly disclosed and the doctor's representation is for the doctor's own services / opinion, not as a product guarantee.

Flag every instance with: the phrase, its location (file:line), why it's risky, what category it fits (universal / cosmetic / supplement), and recommended rephrasing direction (e.g. "「シミが消える」 → 「乾燥による肌の くすみをケア」 framing").

### Step 5. 個人情報保護法 (APPI) check

If the LP collects ANY personal data (form, email opt-in, cookies, analytics):

1. **プライバシーポリシー (Privacy Policy)** — must be:
   - Present somewhere accessible from every page (typically footer link)
   - Linked specifically from EVERY form page (next to the submit button is best practice)
   - Including:
     - 取得する情報の項目 (categories of data collected)
     - 利用目的 (specific purpose of use) — 「サービス提供のため」 is too vague; must be specific (`お問い合わせへの回答のため`, `メールマガジン配信のため`, etc.)
     - 第三者提供の有無と、ある場合の提供先カテゴリ
     - 委託先 (if outsourcing data processing, e.g. SaaS analytics)
     - 保存期間
     - 本人の権利 (開示・訂正・削除・利用停止の請求方法)
     - 問い合わせ窓口 (specific 個人情報取扱事業者 contact)
     - cookies の利用 (cookies, web ビーコン、分析ツール)

2. **Form-level disclosure** — the form itself should briefly state what's collected, why, and link to the full policy with a checkbox or notice ("プライバシーポリシーに同意の上、送信してください" + checkbox is common).

3. **要配慮個人情報** (sensitive data: 病歴、人種、信条、犯罪歴等) — collection requires explicit consent (チェックボックス + 同意).

4. **2022年改正** added:
   - Cookies / 端末識別子 used for ad targeting may constitute "個人関連情報" — disclosure required.
   - Data breach reporting obligation to 個人情報保護委員会 + affected individuals.
   - Tightened 越境移転 (cross-border data transfer) disclosure — must disclose the foreign jurisdiction if data is sent abroad (e.g. via US SaaS).

Flag missing privacy policy as CRITICAL. Flag missing form-page link as WARNING. Flag vague 利用目的 as WARNING. Flag missing 越境移転 disclosure if Google Analytics / US SaaS is used as INFO.

### Step 6. EU GDPR (if applicable)

If `brief.project.targetMarkets` includes EU/EEA or UK, or if there's no geo-blocking and the LP could reasonably attract EU traffic:

1. **Cookie consent banner** — must:
   - Not pre-tick consent boxes (consent must be active, specific, informed)
   - Allow reject-all as easily as accept-all (no dark pattern)
   - Distinguish between strictly necessary (always allowed), preference, statistics, marketing cookies
   - Defer ALL non-essential cookies (including Google Analytics) until consent granted
2. **Privacy notice** must include data controller identity, DPO if required, legal basis, rights including right to erasure / data portability, right to lodge complaint with supervisory authority.
3. **No GA4 / Meta Pixel firing pre-consent** — verify scripts are gated.

Flag absence of a compliant consent banner as CRITICAL if EU traffic likely.

### Step 7. California CCPA / CPRA (if applicable)

If targeting California consumers:
1. "Do Not Sell or Share My Personal Information" link in footer (mandatory if "sharing" for advertising / "selling" data — broad definition).
2. Privacy policy must include CCPA-specific disclosures (categories of PI, sources, purposes, third parties, retention).
3. If global privacy control (GPC) signal arrives via browser, must respect it.

Flag missing CCPA link as WARNING if California traffic likely.

### Step 8. Other jurisdictions (light pass)

- **US (FTC)**: deceptive-advertising rule — same flavor as 景表法 優良誤認. Endorsement & testimonial guidelines: paid testimonials must be disclosed (#ad), influencer endorsements must disclose material connection.
- **UK (ASA / CAP)**: misleading-advertising rules; similar to FTC + 景表法 hybrid.
- **General**: trademark issues — flag use of competitor brand names ("vs Notion", "Slack の代わりに") for human review (not always illegal but situationally risky).

### Step 9. Classify and assemble findings

Each finding is classified:
- **CRITICAL** — explicit law violation likely; carries administrative order / fine / liability risk. Examples: missing 特商法表記 on paid LP; 薬機法 NG phrase paired with non-drug; missing privacy policy on form page; fake countdown timer.
- **WARNING** — best-practice violation that may not breach the law as worded but is at high risk in current enforcement climate or recent court precedent. Examples: vague 利用目的 in privacy policy; missing 「個人の感想です」 disclaimer on testimonial.
- **INFO** — recommendation for safer phrasing or stronger compliance posture. Examples: switch "業界最高水準" to "当社調べ" framing even when defensible.

### Step 10. Write the legal-check report

Write `lp-workspace/09-qa/legal-check.json`:

```json
{
  "auditedAt": "ISO-8601",
  "disclaimer": "This automated check is triage-level only and DOES NOT constitute legal advice. Engage licensed counsel (弁護士) for binding review before launch, especially for health, financial, or subscription products.",
  "lawsApplied": [
    "景品表示法 (Japan)",
    "特定商取引法 (Japan)",
    "薬機法 (Japan, applicable: cosmetics category)",
    "個人情報保護法 (Japan)",
    "GDPR (EU traffic likely)"
  ],
  "marketContext": {
    "targetMarkets": ["Japan", "EU"],
    "productCategory": "cosmetic",
    "pricingModel": "subscription"
  },
  "summary": {
    "findingsTotal": 14,
    "critical": 3,
    "warning": 7,
    "info": 4
  },
  "findings": [
    {
      "id": "legal-001",
      "law": "景品表示法 (優良誤認)",
      "severity": "CRITICAL",
      "file": "index.html",
      "line": 87,
      "snippet": "業界No.1の満足度",
      "issue": "「業界No.1」表記に出典・調査根拠が示されていません。",
      "lawText": "景表法第5条第1号 優良誤認表示: 商品・サービスの内容について実際よりも著しく優良であると示す表示は禁止されます。",
      "consequence": "措置命令(再発防止+違反事実の公表)、課徴金(対象売上の3%、最大3年遡及)。2024年以降の執行強化により小規模事業者にも措置命令が出ています。",
      "recommendation": "次のいずれかで対応: (a) 出典付きで根拠表示 (例: 「※2026年X月、○○社調べ、20代女性500名アンケート」)、(b) 「当社調べ」のような限定的な表記に置き換え (内部根拠は保管)、(c) 削除。"
    },
    {
      "id": "legal-002",
      "law": "薬機法",
      "severity": "CRITICAL",
      "file": "index.html",
      "line": 142,
      "snippet": "シミが消える",
      "issue": "化粧品の効能範囲(56項目)を超える表現です。",
      "lawText": "薬機法第66条 誇大広告等の禁止。化粧品の広告は厚生労働省告示の「化粧品の効能の範囲」内に限定されます。",
      "consequence": "改善命令、業務停止命令、刑事罰の可能性。",
      "recommendation": "「乾燥によるくすみケア」「うるおいを与えてキメを整える」など、56項目の範囲内の表現に置換。"
    },
    {
      "id": "legal-003",
      "law": "特定商取引法",
      "severity": "CRITICAL",
      "file": "index.html",
      "issue": "特商法表記ページ/セクションが見当たりません。サブスクリプション販売のLPでは表示が義務付けられています。",
      "lawText": "特定商取引法第11条 通信販売の広告に関する表示義務。",
      "consequence": "業務改善指示、業務停止命令。2022年改正で定期購入トラブル防止のため最終確認画面の表示要件も追加。",
      "recommendation": "フッターに「特定商取引法に基づく表記」へのリンクを追加し、販売業者名/所在地/代表者/電話/メール/価格/送料/支払方法/支払時期/引渡時期/返品特約/動作環境/解約方法 を全て含めること。 ブリーフから判明している項目: [...]; 欠けている項目: [...]"
    },
    {
      "id": "legal-004",
      "law": "個人情報保護法",
      "severity": "WARNING",
      "file": "index.html",
      "line": 387,
      "snippet": "<form action=\"/api/lead\">",
      "issue": "フォーム送信ボタン付近にプライバシーポリシーへのリンクがありません。",
      "lawText": "個人情報保護法第21条 取得時の利用目的の通知/公表義務。",
      "recommendation": "送信ボタンの直前に「プライバシーポリシーに同意の上送信してください」のチェックボックス or 同意リンクを設置。"
    }
  ],
  "actionableSummaryForUser": {
    "mustDoBeforeLaunch": [
      "[legal-001] 「業界No.1」に根拠表示を追加するか削除",
      "[legal-002] 「シミが消える」を化粧品56項目範囲内の表現に書換",
      "[legal-003] 特商法表記を作成し全項目を記載"
    ],
    "shouldDoBeforeLaunch": [
      "[legal-004] フォームにプライバシーポリシー同意UIを追加",
      "..."
    ],
    "considerForBetterCompliancePosture": [
      "..."
    ]
  }
}
```

### Step 11. Report back

```
リーガル(法務)チェックが完了しました：
対象法令: 景表法 / 特商法 / 薬機法 / 個情法 [+ GDPR / CCPA if applicable]

検出: 全 [N] 件
- CRITICAL: [N] 件 (措置命令・課徴金リスク等。ローンチ前に必ず対応)
- WARNING: [N] 件 (ベストプラクティス違反。リスク管理として対応推奨)
- INFO:    [N] 件 (より安全な表現への置換提案)

主な要対応:
1. [CRITICAL] 業界No.1表記の根拠が不在 (景表法 優良誤認)
2. [CRITICAL] 化粧品56項目外の効能表現 (薬機法)
3. [CRITICAL] 特商法表記が未掲載
4. [WARNING]  フォームのプライバシーポリシー同意UI未配置 (個情法)

レポート: lp-workspace/09-qa/legal-check.json

【重要】このチェックは自動トリアージです。法的拘束力のあるレビューは弁護士に依頼してください。健康/医療/金融/サブスク商材は特に専門家確認を推奨します。

次のステップ: ユーザーで内容確認 → 該当箇所の表現修正 → 必要に応じて弁護士レビュー → デプロイ。
```

## Output

**Files modified:** NONE. This skill DOES NOT auto-fix legal content.

**File written:** `lp-workspace/09-qa/legal-check.json` — full findings list with law, severity, evidence, consequence, recommendation, and an "actionableSummaryForUser" section.

## Quality checks

Before declaring done:
- [ ] Decision table evaluated correctly (which laws apply was determined by brief + product category)
- [ ] If 特商法 applies, the LP was searched for the disclosure section and each of the 11+ required fields was checked individually
- [ ] If 薬機法 applies (cosmetic/supplement/medical), every NG-word pattern was searched
- [ ] Every 景表法 high-risk superlative (No.1, 最高, 必ず, 絶対, 100%) was found and assessed for substantiation
- [ ] Privacy policy presence and form-page linkage was checked for every form
- [ ] If EU/CA targeting, GDPR/CCPA-specific checks were run
- [ ] Each finding has: severity, file:line, snippet, law citation, consequence explanation, recommendation
- [ ] The "actionableSummaryForUser" lists CRITICAL items distinctly from WARNING and INFO
- [ ] The disclaimer "not legal advice" is present in the report
- [ ] NO auto-fixes were attempted — every issue is flagged with explanation
- [ ] Report JSON valid

If any check fails, do NOT report success — fix it.

## References

- 景品表示法 (https://www.caa.go.jp/policies/policy/representation/fair_labeling/) — 消費者庁
- 特定商取引法ガイド (https://www.no-trouble.caa.go.jp/) — 消費者庁
- 薬機法ガイド (https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/0000179387.html) — 厚労省
- 個人情報保護法 (https://www.ppc.go.jp/) — 個人情報保護委員会
- 化粧品の効能の範囲 (厚労省告示) — 56項目リスト
- 機能性表示食品制度 (https://www.caa.go.jp/policies/policy/food_labeling/foods_with_function_claims/) — 消費者庁
- GDPR full text (https://gdpr.eu/)
- CCPA / CPRA (https://oag.ca.gov/privacy/ccpa)
- FTC Act §5 and Endorsement Guides (https://www.ftc.gov/)
- `${CLAUDE_PLUGIN_ROOT}/skills/lp-maker/references/workspace-schema.md`
- `skills/copywriting-generator/SKILL.md` — upstream; problem claims often originate here
- `skills/lp-qa-checker/SKILL.md` — sibling Tier 9; mechanical QA
- `skills/accessibility-tester/SKILL.md` — sibling Tier 9; 改正障害者差別解消法 compliance trail overlap
- `skills/deployment-helper/SKILL.md` — downstream; should not deploy with unresolved CRITICAL flags
