# hanimaru-skills — Claude Code の自作スキル集

日本語で使える [Claude Code](https://code.claude.com/) のスキルを、無料（MIT ライセンス）で公開しています。
Claude Code の「プラグイン・マーケットプレイス」の形なので、2行の入力で入れられます。

> **English summary** — A small collection of Claude Code skills, written in Japanese. Currently includes **manga-maker** and **lp-maker**. **manga-maker** turns a purpose (manual, training, ad, SNS, personal story…) and an art style into a finished manga: script → character sheets → panel layout → artwork (generated one panel at a time via the Codex CLI on your ChatGPT plan) → vertical Japanese speech balloons (or horizontal English) → print-ready PDF, plus optional motion-comic MP4. Install with `/plugin marketplace add hanimaru1121/claude-skills` then `/plugin install manga-maker@hanimaru-skills` (to update later: `/plugin marketplace update hanimaru-skills` first, then `/plugin update manga-maker@hanimaru-skills`). manga-maker is macOS only for now. **lp-maker** is a set of 48 skills that builds a landing page from a business description, spec, reference URL or a one-line request: brief → persona & value proposition → strategy & section structure → copy → design tokens & mockup → static HTML/Tailwind or Next.js → performance, SEO, LLMO (AI-search) → analytics → QA, accessibility and a Japanese legal check → deploy guide; each phase can also be called on its own. Install with `/plugin install lp-maker@hanimaru-skills`. No extra services required. MIT licensed.

## 入っているスキル

| スキル | できること |
|---|---|
| [manga-maker](plugins/manga-maker/skills/manga-maker/SKILL.md) | 目的と画風を選ぶだけで、脚本 → キャラ設定画 → コマ割り → 作画 → 縦書きの吹き出し → PDF まで作る。動く漫画（縦動画 MP4）にもできる |
| [lp-maker](plugins/lp-maker/skills/lp-maker/SKILL.md) | 事業内容や参考サイトから、ランディングページ（LP）を戦略 → コピー → デザイン → コード → SEO・AI検索対策 → 計測 → 品質・法務チェック → 公開の手引きまで作る（48スキル） |

## manga-maker

### 見本ギャラリー（すべてこのスキルで作成・話も店もすべて架空）

**キャラがそろう**：設定画を先に作るので、場面や服が変わっても同じ人に見えます（下は2ページ8コマの短編から）。

![同じ4人を、設定画と6つのコマで並べたもの](docs/samples/consistency.jpg)

**ストーリーも画風も自由**：目的と画風を変えた4コマ3本と、同じ絵のままの英語版。

<table>
<tr>
<td width="25%"><img src="docs/samples/4koma-cat-robot.jpg" alt="4コマ るすばん大決戦"></td>
<td width="25%"><img src="docs/samples/4koma-register-training.jpg" alt="4コマ はじめてのレジ締め"></td>
<td width="25%"><img src="docs/samples/4koma-bakery-ad.jpg" alt="4コマ 月曜日の救世主"></td>
<td width="25%"><img src="docs/samples/4koma-cat-robot-en.jpg" alt="4-koma The Great Home-Alone Battle"></td>
</tr>
<tr>
<td>デフォルメ・カラー<br>エンタメ・SNS</td>
<td>白黒・少年漫画<br>研修マニュアル（今日のポイントつき）</td>
<td>アメコミ風<br>お店の広告</td>
<td>英語の横書き版<br>（絵は同じ・画像0枚）</td>
</tr>
</table>

**ページものも**：青年漫画・カラーの体験談「珈琲ひだまりができるまで」（2ページ8コマ）。

<table>
<tr>
<td width="50%"><img src="docs/samples/story-cafe-p1.jpg" alt="珈琲ひだまりができるまで 1ページ目"></td>
<td width="50%"><img src="docs/samples/story-cafe-p2.jpg" alt="珈琲ひだまりができるまで 2ページ目"></td>
</tr>
</table>

この見本5本（画像26枚・作り直し1枚込み）は、約15分・ChatGPT の5時間枠の約2割で作りました。追加の費用は0円です。

### できること
- **目的に合わせた構成**：マニュアル・研修、広告・PR、事業紹介、教育・解説、SNS、自伝・体験談、エンタメ
- **画風**：少年・少女・青年・4コマ（デフォルメ）・アメコミ・Webtoon、カラー／白黒
- **長さ**：4コマから数十ページまで
- **文字は絵に描かせない**：セリフは後から縦書きの吹き出しで重ねるので、AI 画像にありがちな文字化け・誤字が出ません。英語の横書き版も、同じ絵のまま作れます
- **顔と話のつじつまをそろえる工夫**：登場人物の設定画を先に作り、コマごとに「誰が出るか」「場面の状態」を指定して描かせます
- **画像を作る前に脚本を見せる**：話が固まってから描くので、枠をむだにしません
- **動く漫画（モーションコミック）**：カメラの寄り・吹き出しのポップ・揺れ・キラッなどの動きと、効果音・環境音を付けた縦動画（1080×1920）

### 前提条件
- **macOS**（ページの書き出しにヒラギノ書体と Google Chrome を使います）
- **Claude Code**（v2.1.269 以降を推奨）
- **Codex CLI** に **ChatGPT アカウント（Plus など画像生成が使えるプラン）でログイン済み**であること。画像はこの枠の中で作るので、API の従量課金はかかりません（スクリプトが `OPENAI_API_KEY` を外して実行します）
  ```bash
  npm i -g @openai/codex
  codex login
  ```
- **Python 3** と Pillow：`pip3 install pillow`
- **Google Chrome**（別の場所に入れている場合は環境変数 `MANGA_CHROME` にパスを書く）
- 動く漫画を作るときだけ：**ffmpeg**（`brew install ffmpeg`）、numpy、playwright（`pip3 install numpy playwright`。ブラウザは手元の Chrome を使うので `playwright install` は不要）

### 入れ方
Claude Code の中で：
```
/plugin marketplace add hanimaru1121/claude-skills
/plugin install manga-maker@hanimaru-skills
```

### 更新のしかた
新しい版が出たら、先に一覧を取り直してから更新します（一覧が古いままだと「最新です」と出て止まります）。終わったら Claude Code を再起動してください。
```
/plugin marketplace update hanimaru-skills
/plugin update manga-maker@hanimaru-skills
```

### 使い方の例
Claude Code にふつうに頼むだけです。
- 「新人研修用に、レジ締めの手順を4コマ漫画にして」
- 「うちのパン屋の新商品を紹介する広告漫画を2ページで。少女漫画っぽく、カラーで」
- 「この手順書（ファイルを渡す）をマニュアル漫画にして。最後に今日のポイントを入れて」
- 「さっきの4コマを TikTok 用の動く漫画にして」

流れ：条件を聞かれる → **脚本が出てくるので確認** → OK すると設定画とコマを生成 → 検品 → PDF（既定は A4。spec の `PAPER = "Letter"` で US Letter）

目安：4コマ 約8分・画像6枚／4ページ 約10分・画像19枚／8ページ 約15分・画像35枚。1枚でおよそ「5時間枠」の1%弱を使います（プランによって変わります）。

### 気をつけること
- 作家名・作品名で画風を指定する（「〇〇先生風」）ことや、既存のキャラクターを描くことはしません。実在の人物は本人の同意があるときだけ
- BGM は同梱していません。自分で権利を持っている曲のファイルを指定してください（効果音・環境音は ffmpeg で合成します）
- 画像生成の利用枠の記録は `~/.local/state/manga-maker/` に、合成した効果音は `~/.cache/manga-maker/` に置かれます。生成ごとに Codex が作るセッション記録は、枠の値を読んだあとその1件だけを消します

## lp-maker

### できること
「ヨガスタジオの体験レッスンを集めるLPを作って」のようなひとことでも、事業計画書・仕様書・参考サイトの URL でも、そこから**納品できる形のランディングページ**まで進めます。LP づくりの工程を48の専門スキルに分けてあり、全体の指揮役（`lp-maker`）が順番に呼び出します。

| 工程 | 主なスキル | 作るもの |
|---|---|---|
| 1. 聞き取り・分析 | lp-brief-intake・target-persona-builder・value-proposition-designer・competitor-lp-analyzer・reference-site-cloner | 依頼内容の整理（ブリーフ）、お客様像、訴求の軸、競合・参考サイトの分析 |
| 2. 戦略・中身 | lp-strategy-planner・lp-information-architect・conversion-flow-designer・copywriting-generator・objection-handler | ゴール（申込・予約など）と指標、セクションの並び、ボタンの置き場所、全文のコピー、不安への答え |
| 3. デザイン | design-system-builder・wireframe-generator・visual-mockup-designer・image-asset-planner・ui-microinteraction-designer | 色・文字・余白のルール、ワイヤーフレーム、見た目の完成見本、必要な画像の一覧と生成用プロンプト |
| 4. 実装 | lp-coder-html・lp-coder-nextjs・form-builder・responsive-optimizer・animation-implementer・a11y-auditor・image-asset-generator | HTML＋Tailwind（または Next.js）のコード、フォーム、スマホ対応、動き |
| 5. 速さ | performance-optimizer・lighthouse-fixer・asset-optimizer | 表示速度（Core Web Vitals）と Lighthouse 90点以上をめざす直し |
| 6. SEO | seo-keyword-researcher・on-page-seo・schema-markup-generator・technical-seo-auditor・content-seo-writer | キーワード、タイトル・見出し、構造化データ、sitemap・robots |
| 7. AI検索対策 | llmo-optimizer・geo-content-structurer・aeo-faq-generator・citation-friendly-formatter・ai-crawler-config | ChatGPT などの AI に引用されやすい書き方、FAQ、llms.txt |
| 8. 計測・改善 | analytics-installer・conversion-tracking-setup・ab-test-planner・heatmap-analyzer | GA4・GTM の設置、申込の計測、A/B テストの計画 |
| 9. 品質・法務 | lp-qa-checker・cross-browser-tester・legal-compliance-checker・accessibility-tester | リンク切れ・誤字・崩れ、ブラウザごとの違い、景表法・特商法・薬機法・個人情報、WCAG |
| 10. 公開・運用 | deployment-helper・cms-integration・post-launch-monitor・iteration-planner | 公開先ごとの手順と設定ファイル、CMS 連携、公開後に見る数字、次の改善 |

- **大事なところでは止まって確認**：ブリーフ・セクションの並び・見た目の見本・公開前の4か所で、勝手に進めず確認を取ります
- **工程どうしは共通の作業フォルダでつながる**：各工程の結果は `lp-workspace/`（`00-brief.json` など）に書き出され、次の工程がそれを読みます。途中からやり直すのも簡単です
- **1つの工程だけでも使える**：「コピーだけ書き直して」「このLPのSEOを見て」「特商法の表記が足りているか見て」など
- **実在の人の写真は AI で作らない**：代表者・お客様の写真は本物を用意するよう知らせます（それ以外の画像は、画像生成のツールがつながっていれば作り、無ければ同じ大きさの仮画像を置きます）

### 前提条件
- **Claude Code**（v2.1.269 以降を推奨）。追加の有料サービスや API キーは要りません
- あると便利（無くても動きます）：参考サイトの見た目を読むためのブラウザ操作ツール（Claude in Chrome など）、Next.js で作るときの Node.js、画像生成のツール、GA4 のデータを読むツール

### 入れ方
Claude Code の中で：
```
/plugin marketplace add hanimaru1121/claude-skills
/plugin install lp-maker@hanimaru-skills
```

### 更新のしかた
manga-maker と同じです（先に一覧を取り直す → 更新 → Claude Code を再起動）。
```
/plugin marketplace update hanimaru-skills
/plugin update lp-maker@hanimaru-skills
```

### 使い方の例
- 「ヨガスタジオの体験レッスンを集めるLPを作って。30〜40代の女性向け」
- 「この事業計画書（ファイルを渡す）から、サービス紹介のLPを作って。Next.js で」
- 「このサイト（URL）みたいな雰囲気で、うちの教室のLPを作って」
- 「このLPのヒーローのコピーだけ書き直して」「このLPの SEO と AI検索対策を見て」

流れ：足りない情報を聞かれる → **ブリーフを確認** → お客様像・訴求・戦略 → **セクションの並びを確認** → コピー・デザイン → **見た目の見本を確認** → コーディング → 速さ・SEO・AI検索対策・計測 → 品質・法務チェック → **公開前に確認** → 公開の手引き

### 気をつけること
- 法務チェック（景表法・特商法・薬機法など）は、よくある問題を見つけるための目安です。法律の助言ではないので、大事な判断は専門家に確かめてください
- 公開（デプロイ）は手順書と設定ファイルを作るところまでです。実際に公開する操作は自分で行います
- 作業フォルダ `lp-workspace/` は、Claude Code を開いているフォルダの中に作られます

## テスト
`plugins/manga-maker/evals/` と `plugins/lp-maker/evals/` に [plugin eval](https://code.claude.com/docs/en/plugin-evals.md) のケースがあります。
```bash
claude plugin eval ./plugins/manga-maker --ablation none --trust-plugin --no-publish --max-cost-usd 3
claude plugin eval ./plugins/lp-maker --ablation none --trust-plugin --no-publish --max-cost-usd 3
```

## ライセンス
[MIT](LICENSE)

## 問題の報告
不具合や要望は GitHub の Issues へどうぞ。プルリクエストは、内容を読んで確認してから取り込みます。
