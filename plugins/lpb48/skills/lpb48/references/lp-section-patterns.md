# LP Section Patterns Reference

> These notes describe what each section must **contain** and the conventional layout. The layout actually used comes from the chosen design direction (`design-directions.md`) and the patterns and rhythm rules in `layout-patterns.md`. Conventional layouts repeated section after section are what make AI-built pages look alike.

LPセクション設計の知識ベース。`lp-information-architect`, `wireframe-generator`, `lp-coder-*` 系スキルが参照する。

## セクション辞書

### 1. Header (固定 or 非固定)
**役割:** ロゴ＋ナビ＋常時CTA
**ベストプラクティス:**
- モバイルでは右上にハンバーガー or 1ボタンのみ
- スクロール時に縮小or表示切替
- CTAは固定で常に視界に

### 2. Hero
**役割:** 3秒で「自分のためのLPだ」と思わせる
**必須要素:**
- ヘッドライン（4U満たす）
- サブヘッドライン（誰のために、何が得られるか）
- メインCTA
- ビジュアル（製品/結果/人物）
- 信頼バッジ or 実績数値（任意）

**パターン:**
- Promise-driven: 結果を約束
- Problem-driven: 痛みに共感
- Question-driven: 自問させる
- Demo-driven: 製品が動く動画/GIF

### 3. Problem / Pain Agitation
**役割:** 「自分の問題だ」と認識させる
**手法:**
- リスト型: 「こんなお悩みありませんか？」
- ストーリー型: 顧客の典型的1日
- 数字型: 業界全体の課題データ

### 4. Solution
**役割:** その問題に対するアプローチを提示
**注意:** 製品名より先に「考え方」を出すと納得感UP

### 5. Benefits (Not Features)
**役割:** 機能→ベネフィット→アウトカムのlast mile
**書き方:**
- ❌ AI搭載
- ✅ 30秒で診断完了、夜中でも即時回答

### 6. Features (詳細機能)
**役割:** 比較検討フェーズの根拠提供
**配置:** Benefitsより下、検討意欲が高い人向け

### 7. Social Proof / Testimonials
**役割:** 第三者の声で説得力を増す
**強力な型:**
- 顔写真＋実名＋所属
- Before / After 数字
- 動画証言（CVR上昇率高）
- Twitter/X引用

### 8. Logo Cloud / Media Mention
**役割:** 「あの会社も使っている」「あのメディアに載った」
**注意:** 嘘・無許可掲載はNG。クライアントロゴは契約上の同意確認

### 9. Case Study
**役割:** 詳細な成功事例で導入後イメージを具体化
**構造:** 課題→施策→結果（数値）→顧客コメント

### 10. Pricing
**役割:** 価格の心理障壁を下げる
**パターン:**
- 3プラン提示（おすすめは真ん中、デコイ効果）
- アンカリング（高い→安い）
- 月額表示（年額/12）
- 比較表（自社 vs 競合）

### 11. FAQ
**役割:** 購買障壁の最終撤去
**設計:** 多すぎず（5〜10個）、本当に聞かれる順に
**LLMO/AEO目線:** Schema.org FAQPage必須

### 12. Objection Handling
**役割:** FAQに収まらない大きな反論への明確な答え
**例:** 「うちには合わない」「本当に効果ある？」「他社じゃダメ？」

### 13. Guarantee
**役割:** リスク逆転
**パターン:**
- 全額返金保証（期間明示）
- 成果保証
- 無料トライアル
- お試し期間

### 14. Urgency / Scarcity
**役割:** 行動を「今」に
**手法:**
- 期間限定
- 数量限定
- 早割
- カウントダウン（嘘はNG）

### 15. About / Founder Story
**役割:** Liking発動。誰が作ってるかで信頼が変わる
**構造:** きっかけ→挑戦→失敗→気づき→現在

### 16. CTA (複数配置)
**役割:** どこで決断しても押せる
**配置目安:**
- Hero直下
- Benefits直後
- Testimonials直後
- Pricing直後
- 最終CTA（Footer手前）
- 固定CTA（モバイル）

### 17. Footer
**役割:** 信頼の最後の砦＋遵法要素
**必須:**
- 会社情報
- 特商法表記（日本の物販系）
- プライバシーポリシー
- 利用規約
- お問い合わせ

### 18. Comparison Table
**役割:** 検討比較の手間を肩代わり
**注意:** 比較競合の名指しは慎重に（景表法・優良誤認）

### 19. Process / How It Works
**役割:** 「自分にもできそう」を生む
**パターン:** 3〜5ステップ、各ステップにアイコン

### 20. Demo Video
**役割:** テキストの100倍の説得力
**長さ:** 30秒〜90秒、自動再生は音なし

## セクション配置パターン

### Cold Traffic（広告から来た購買意欲低）
Hero → Problem → Solution → Benefits → Social Proof → Features → Testimonials → FAQ → Guarantee → Pricing → CTA

### Warm Traffic（SEO/SNSで認知済）
Hero → Benefits → Features → Social Proof → Pricing → FAQ → CTA

### Hot Traffic（指名検索）
Hero → Pricing → CTA → FAQ → Footer

### B2B Lead Gen
Hero → Problem → Solution → Features → Case Study → Logo Cloud → CTA(資料DL) → Founder Story → CTA

### High-Ticket Sales（高単価）
Hero → Problem → Founder Story → Solution → Methodology → Case Study → Pricing → Guarantee → FAQ → Final CTA

## スクロール深度の目安

| スクロール率 | 残存ユーザー（一般値） |
|---|---|
| 25% | 70% |
| 50% | 50% |
| 75% | 30% |
| 100% | 15-20% |

→ 重要メッセージは50%以内、CTA配置の最遅は75%。

## モバイルファースト原則

- Heroは画面1.5スクロール以内に収める
- 縦に長すぎるテーブルはアコーディオン or タブ
- CTAボタンは親指の届く位置（画面下部1/3）
- フォントは16px以上（ズーム防止）
