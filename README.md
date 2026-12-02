# hanimaru-skills — Claude Code の自作スキル集

日本語で使える [Claude Code](https://code.claude.com/) のスキルを、無料（MIT ライセンス）で公開しています。
Claude Code の「プラグイン・マーケットプレイス」の形なので、2行の入力で入れられます。

> **English summary** — A small collection of Claude Code skills, written in Japanese. Currently includes the skills listed below. **mangasmith** (Japanese name 漫作くん; formerly manga-maker, renamed because another project already used that name) turns a purpose (manual, training, ad, SNS, personal story…) and an art style into a finished manga: script → character sheets → panel layout → artwork (generated one panel at a time via the Codex CLI on your ChatGPT plan) → vertical Japanese speech balloons (or horizontal English) → print-ready PDF, plus optional motion-comic MP4 (camera moves, pop-in balloons, small effects, and optionally a quick blink or mouth flap made by editing a panel once and swapping in only the face). Install with `/plugin marketplace add hanimaru1121/claude-skills` then `/plugin install mangasmith@hanimaru-skills` (to update later: `/plugin marketplace update hanimaru-skills` first, then `/plugin update mangasmith@hanimaru-skills`; if you installed it as manga-maker, uninstall that and install mangasmith). mangasmith is macOS only for now. **LPB48** (Landing Page Builder 48; formerly lp-maker, renamed because the old name was already used by other projects) is a set of 48 skills that builds a landing page from a business description, spec, reference URL or a one-line request: brief → persona & value proposition → strategy & section structure → copy → design tokens & mockup → static HTML/Tailwind or Next.js → performance, SEO, LLMO (AI-search) → analytics → QA, accessibility and a Japanese legal check → deploy guide; each phase can also be called on its own. Install with `/plugin install lpb48@hanimaru-skills` (if you installed it as lp-maker, uninstall that and install lpb48). No extra services required. **lp-parts-scout** browses six free, no-signup design galleries part by part (overall mood, navbar, hero, pricing, CTA, footer), saves the examples that fit your business and mood as contact sheets, and writes a `design-brief.md` describing exactly what to borrow (layout, proportions, color, type). When redesigning an existing page it snapshots SEO before and after (title, meta, headings, body length, structured data, alt, optional Lighthouse) and fixes regressions; on request it also builds a before/after screenshot report (side-by-side, slider, diff highlight). Needs a browser-control tool (e.g. the Claude desktop app's built-in browser or Claude in Chrome), Python 3 with Pillow, and optionally Playwright / Node.js. Install with `/plugin install lp-parts-scout@hanimaru-skills`. **ux-check** has Claude act as a chosen user (e.g. a 65-year-old who rarely uses apps) and actually operate your own web/iOS/Mac app on a safe, non-production copy: a fresh agent that sees only screenshots measures the first-time experience, then Claude re-runs the tasks with page inspection to find buttons that overflow the screen and actions that silently change prices or delete records, and writes a severity-ranked report. Install with `/plugin install ux-check@hanimaru-skills`. **explainer-video** turns a page, document or service description into a narrated motion-graphics explainer (vertical shorts by default, optionally a multi-episode series with a talking guide character): outline → line-by-line script (you approve both) → layout check with silent stills → narration with Gemini TTS (free tier, one request per episode, auto-split and transcription-checked) → MP4 via Remotion. Needs Node.js 20.11+, ffmpeg and a Gemini API key. Install with `/plugin install explainer-video@hanimaru-skills`. **short-video-finish** takes a finished video (screen recording, phone footage, or anything made with AI or an editor) and prepares it for TikTok / Instagram Reels / YouTube Shorts or for sending on LINE: probe → 1080×1920 export (strips ICC profiles and full-range color, which in the author's own tests made TikTok's web uploader stall (an observed case, not documented by TikTok), turns landscape into vertical) → check against each app's UI overlay zones and make a shrunk "safe" version → mask names, notifications and recording indicators → burn in subtitles → contact sheet for a visual check → caption draft. It never posts; you upload it yourself. Requires ffmpeg, Python 3 and Pillow. Install with `/plugin install short-video-finish@hanimaru-skills`. **g-review-replier** (formerly gbp-reviews, renamed because other projects already use that name) helps a shop owner reply to Google Business Profile reviews: reads unanswered reviews in the dashboard, drafts up to 10 replies (low ratings first, each mentioning something specific, promises flagged as 【約束】), posts only the ones you approve in chat via a browser-control tool, then reloads and verifies the full text and logs it in a CSV ledger. Install with `/plugin install g-review-replier@hanimaru-skills` (if you installed it as gbp-reviews, uninstall that and install g-review-replier). **motion-recipes** builds code-drawn motion pieces as a single HTML file (HTML/Canvas/SVG/GSAP/Three.js/GLSL): seamless signage loops, welcome screens, logo openings, kinetic-type ads, recipe explainers and more, borrowing techniques from the public prompt collection yihui-dev/awesome-opus5-5-videos (not bundled; the list is MIT and each prompt belongs to its author — you fetch it yourself with git on first use), with optional frame-exact MP4 export. Install with `/plugin install motion-recipes@hanimaru-skills`. **video-frontdesk** (formerly video-studio, renamed because many other projects already use that name) is the front desk for video requests when you haven't picked a tool: it routes to explainer-video (narrated explainers), motion-recipes (code-drawn motion/signage loops) or short-video-finish (finishing existing footage for SNS), and chains the finishing step; it never posts. Install with `/plugin install video-frontdesk@hanimaru-skills` (plus the skills it routes to; if you installed it as video-studio, uninstall that and install video-frontdesk). MIT licensed.

## 入っているスキル

| スキル | できること |
|---|---|
| [漫作くん（mangasmith）](plugins/mangasmith/skills/mangasmith/SKILL.md) | 目的と画風を選ぶだけで、脚本 → キャラ設定画 → コマ割り → 作画 → 縦書きの吹き出し → PDF まで作る。動く漫画（縦動画 MP4）にもできる |
| [LPB48](plugins/lpb48/skills/lpb48/SKILL.md)（旧名 lp-maker） | 事業内容や参考サイトから、ランディングページ（LP）を戦略 → コピー → デザイン → コード → SEO・AI検索対策 → 計測 → 品質・法務チェック → 公開の手引きまで作る（48スキル） |
| [lp-parts-scout](plugins/lp-parts-scout/skills/lp-parts-scout/SKILL.md) | LP の見た目をプロっぽくするために、パーツ別の実例ギャラリー6つを回って参考を集め、画像と「どこを真似るか」の設計メモにまとめる。直すときは SEO が落ちていないかを前後で確かめ、頼めば見た目の前後比較レポートも作る |
| [ux-check](plugins/ux-check/skills/ux-check/SKILL.md) | 自作のアプリを Claude が「使う人」になりきって実際に触り、迷った所・危ない所（お金が黙って変わる・ボタンがはみ出して見えない など）を重い順の報告書にする |
| [explainer-video](plugins/explainer-video/skills/explainer-video/SKILL.md) | ページ・資料・サービスの内容を、ナレーション・字幕・動く図解・しゃべる案内役キャラ付きの解説動画（縦型ショート・話数シリーズ）にする |
| [short-video-finish](plugins/short-video-finish/skills/short-video-finish/SKILL.md) | できあがった動画を TikTok・Reels・Shorts・LINE 向けに仕上げる。縦 1080×1920 への書き出し → アプリの表示に隠れないかの確認 → 名前や通知のマスク → 字幕 → 確認用の一覧画像 → 投稿文の下書きまで（投稿は自分で） |
| [g-review-replier](plugins/g-review-replier/skills/g-review-replier/SKILL.md)（旧名 gbp-reviews） | お店の Google の口コミに返信する定例作業。未返信を読む → 下書き（約束になる文には印）→ チャットで承認 → ブラウザで投稿 → 開き直して全文を照合 → 台帳に記録 |
| [motion-recipes](plugins/motion-recipes/skills/motion-recipes/SKILL.md) | 公開されている作例集から技法を借りて、コードで描くモーション映像（壁・サイネージ用のループ、ロゴや文字のアニメ、CM風、レシピ解説など）を1本の HTML で作る。MP4 にも書き出せる |
| [video-frontdesk](plugins/video-frontdesk/skills/video-frontdesk/SKILL.md)（旧名 video-studio） | 動画の依頼の入口。目的を見て explainer-video・motion-recipes・short-video-finish のどれで作るかを選び、SNS 向けの仕上げまでつなぐ |

## 漫作くん（mangasmith）

旧名 manga-maker。同じ名前の先行品（[nonkuri/manga-maker](https://github.com/nonkuri/manga-maker)）があったので改名しました。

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
- **動く漫画（モーションコミック）**：カメラの寄り・吹き出しのポップ・揺れ・キラッなどの動きと、効果音・環境音を付けた縦動画（1080×1920）。頼めば、キャラの**瞬き・口パク**も小さく入れられます（元のコマを「目を閉じた版」「口を閉じた版」に1枚ずつ編集して、顔の部分だけを一瞬差し替えます。1コマにつき画像1枚）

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
/plugin install mangasmith@hanimaru-skills
```

旧名 manga-maker で入れていた人は、`/plugin marketplace update hanimaru-skills` のあと `/plugin uninstall manga-maker@hanimaru-skills` → `/plugin install mangasmith@hanimaru-skills` で入れ直してください（名前が変わったので、更新では切り替わりません）。利用枠の記録は自動で引き継ぎます。

### 更新のしかた
新しい版が出たら、先に一覧を取り直してから更新します（一覧が古いままだと「最新です」と出て止まります）。終わったら Claude Code を再起動してください。
```
/plugin marketplace update hanimaru-skills
/plugin update mangasmith@hanimaru-skills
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
- 画像生成の利用枠の記録は `~/.local/state/mangasmith/` に、合成した効果音は `~/.cache/mangasmith/` に置かれます。生成ごとに Codex が作るセッション記録は、枠の値を読んだあとその1件だけを消します
- 旧名と同じ名前の別プロジェクト [nonkuri/manga-maker](https://github.com/nonkuri/manga-maker)（Codex 用）があります。こちらとは別物です。「吹き出しを空けて描かせ、文字は後から重ねる」考え方は、そちらなど先行する作品でも使われています

## LPB48（Landing Page Builder 48）

旧名 lp-maker。同じ名前のリポジトリがほかにもあり、ありふれた名前だったので改名しました。中に48のスキルが入っているので LPB48 です。

### できること
「ヨガスタジオの体験レッスンを集めるLPを作って」のようなひとことでも、事業計画書・仕様書・参考サイトの URL でも、そこから**納品できる形のランディングページ**まで進めます。LP づくりの工程を48の専門スキルに分けてあり、全体の指揮役（`lpb48`）が順番に呼び出します。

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

- **大事なところでは止まって確認**：ブリーフ・セクションの並び・デザインの方向と見た目の見本・公開前の4か所で、勝手に進めず確認を取ります
- **どれも同じ見た目にならないように**：色や文字を決める前に、12のデザインの方向（雑誌の特集・大真面目な企業広告・文字が主役・写真で見せる・和モダンなど）から事業に合う3つを、ヒーロー部分の試作画像つきで出して選んでもらいます。セクションごとに並べ方の型を変え（白いカードの3列を繰り返さない）、仕上げに実際のスクショを見て6つの観点で採点し、4点未満があれば直してから見せます
- **手持ちの写真が使える**：お店や商品の写真・ロゴがあれば最初に聞いて、それを中心に組み立てます（無ければ画像を作るか、仮画像と撮影リストを用意）
- **見本**：架空の「オナラ犯の身代わり請負」のページを LPB48 で作った例を置いています → https://hanimaru1121.github.io/claude-skills/lpb48-sample/ （中身は [docs/lpb48-sample](docs/lpb48-sample/)）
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
/plugin install lpb48@hanimaru-skills
```

旧名 lp-maker で入れていた人は、`/plugin marketplace update hanimaru-skills` のあと `/plugin uninstall lp-maker@hanimaru-skills` → `/plugin install lpb48@hanimaru-skills` で入れ直してください（名前が変わったので、更新では切り替わりません）。途中まで作った `lp-workspace/` はそのまま使えます。

### 更新のしかた
漫作くん（mangasmith）と同じです（先に一覧を取り直す → 更新 → Claude Code を再起動）。
```
/plugin marketplace update hanimaru-skills
/plugin update lpb48@hanimaru-skills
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
- AI で LP を作る道具はほかにもあります。Anthropic 公式の [Claude Design](https://www.anthropic.com/news/claude-design-anthropic-labs)、整骨院の LP を法令の確認つきで作る Claude Code プラグイン [seikotudetanren-bit/lp-factory](https://github.com/seikotudetanren-bit/lp-factory)、LP を作るほかのスキル（[jezweb/claude-skills](https://github.com/jezweb/claude-skills)・[alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) など）です。LPB48 は、業種を選ばず、聞き取りから日本の法務の目安・公開の手引きまでを1つにまとめ、4か所で止まって確認する作りにしています

## lp-parts-scout

### できること
AI に LP を作らせると、どこかで見たような平凡な見た目になりがちです。**パーツごとに良い実例を見せてから作らせる**と仕上がりが上がります。このスキルは、その実例集めを Claude が代わりにやります。

| 順 | パーツ | 回るギャラリー（どれも会員登録なし・無料） |
|---|---|---|
| 1 | 全体の雰囲気 | recent.design |
| 2 | ナビ | navbar.gallery |
| 3 | ファーストビュー（ヒーロー） | supahero.io |
| 4 | 料金表 | pricingpages.design |
| 5 | 申し込みボタンまわり（CTA） | cta.gallery |
| 6 | フッター | footer.design |

- **業種と雰囲気に合う実例を選ぶ**：パーツごとに候補を数件にしぼり、画像を手元に保存して、番号つきの一覧画像（`sheet-hero.png` など）にまとめます
- **「どこを真似るか」を言葉にする**：`design-brief.md` に、レイアウトの構造・大きさの比率・配色・書体・余白を「左に見出し6割、右に写真4割」のような具体的な言葉で書きます。LPB48 や、ほかの実装作業にそのまま渡せます
- **直すときは SEO を守る**：既存の LP を直すときは、直す前と後で title・meta・見出し・本文の量・構造化データ・画像の alt・（使えれば）Lighthouse の点数を記録して比べます。悪化していれば自分で直し、もともと弱い所は提案だけにします
- **見た目の前後比較レポート（頼んだときだけ）**：スマホと PC の画面を直す前後で撮って、並べる・スライダー・違いの色付けで見比べられる HTML を作ります。送る用の1ファイル版も作れます

### 前提条件
- **Claude Code**（v2.1.269 以降を推奨）
- **ブラウザを操作できるツール**（Claude デスクトップアプリの内蔵ブラウザ、Claude in Chrome など）。ギャラリーを開いて実例を選ぶのに使います
- **Python 3** と Pillow：`pip3 install pillow`
- 見た目の前後比較を使うときだけ：Playwright（`pip3 install playwright`。Google Chrome が入っていればそれを使い、無ければ `python3 -m playwright install chromium`）
- SEO の記録で Lighthouse の点数も取るときだけ：Node.js（`npx` で Lighthouse を動かします）
- 動作確認は macOS。Windows・Linux でも動く作りにしてありますが、未確認です

### 入れ方
Claude Code の中で：
```
/plugin marketplace add hanimaru1121/claude-skills
/plugin install lp-parts-scout@hanimaru-skills
```

### 更新のしかた
漫作くん（mangasmith）と同じです（先に一覧を取り直す → 更新 → Claude Code を再起動）。
```
/plugin marketplace update hanimaru-skills
/plugin update lp-parts-scout@hanimaru-skills
```

### 使い方の例
- 「整体院の LP を作り直したい。落ち着いた高級感の方向で、デザインの参考を集めて」
- 「このLPをもっとプロっぽくしたい。ヒーローと料金表の実例を探して」
- 「参考サイトを回って、フッターの実例を3つ見せて」
- 「見た目を直したあとに、前後比較のレポートも作って」

流れ：業種・雰囲気・要るパーツを決める（分かる分は聞かずに決めます）→（既存 LP なら SEO を記録）→ 6つのギャラリーを順に回る → 一覧画像と設計メモを見せる → **OK が出たら実装へ** →（既存 LP なら SEO を前後で比べて、悪化があれば直す）

### 気をつけること
- 真似るのは**構造と雰囲気だけ**です。実例サイトの文章・ロゴ・写真・イラストは使いません。保存した画像は手元の参考用で、公開物にしないでください
- 各ギャラリーは参考として数件見るだけにしています（全件の取り込みや定期的な取得はしません）。サイトの作りが変わると実例の取り出しに失敗することがあり、そのときは画面を見て選びます
- 参考画像と設計メモは、作業中のプロジェクトの `design-refs/<日付>-<名前>/` に、前後比較は `<保存先>/ui-diff/` に保存されます

## ux-check

### できること
「この予約画面、お年寄りでも使える？」のように頼むと、Claude が決めた「使う人」（年齢・機械への慣れ・使う場所）になりきって、自作のアプリを**実際に操作**し、どこで迷うか・何が危ないかを報告書にまとめます。

- **本番に繋がらない複製で試す**：操作の前に、本番のデータベースや決済に繋がる箇所を探し、鍵を外した複製やデモ版で動かします。作れないときは操作に入らず確認します
- **初見と慣れた人を分けて測る**：何も知らない別のエージェントが、スクショだけを見て課題に挑みます（初めての人がつまずく所）。そのあと Claude が画面の裏側まで調べながら同じ課題をやり直します（毎日使う人にとっての危ない穴）
- **お金・記録が黙って変わる操作を必ず探す**：値段・数量・取り消し・削除のボタンは全部押してみて、前後の合計やデータを見比べます
- **画面からはみ出したボタンを見つける**：同梱の JS で、画面の外・入れ物の外・ほかの要素の下に隠れたボタン、小さすぎるボタン、英語だけの札を一覧にします
- **お手本の画面と比べる**：同じアプリの中で使いやすい画面も同じように測り、押す回数ではなく「何が違うから使いやすいか」を言葉にします
- つまずきを**重い順の表**にして、「すぐ直せる」と「大きな方向」に分けた直し方の案を出します（コードは直しません）

### 前提条件
- **Claude Code**（v2.1.269 以降を推奨）。追加の有料サービスや API キーは要りません
- 画面を操作するツールが要ります：Web アプリならブラウザ操作ツール（Claude デスクトップアプリの内蔵ブラウザ、Claude in Chrome、Playwright の MCP など）、iPhone アプリなら iOS シミュレーターを操作できるツール、Mac アプリなら画面操作（computer use）のツール
- 「初見モード」は別のエージェントを起動するので、そのぶん時間と利用量がかかります

### 入れ方
Claude Code の中で：
```
/plugin marketplace add hanimaru1121/claude-skills
/plugin install ux-check@hanimaru-skills
```

### 更新のしかた
漫作くん（mangasmith）と同じです（先に一覧を取り直す → 更新 → Claude Code を再起動）。
```
/plugin marketplace update hanimaru-skills
/plugin update ux-check@hanimaru-skills
```

### 使い方の例
- 「作った予約アプリ、70代の生徒さんでも迷わず予約できるか、実際に触って評価して」
- 「この会計画面を UX 検査して。使う人は新人のアルバイトで、片手でタブレットを持つ想定」
- 「初見モードだけでいいから、初めての人がこの申し込みフォームを最後まで終えられるか見て」

流れ：本番に繋がらない複製を用意 → 使う人と課題を決める → 初見モード（別のエージェントがスクショだけで操作）→ 慣れた人モード（Claude が調べながら操作）→ お手本の画面と比べる → 報告書（`docs/ux-check-<画面名>-<日付>.md` とスクショ）

### 気をつけること
- 操作するのは AI です。画面の文字を全部読めるぶん、本物の初心者より迷いにくいので、**実機・実際の利用者でのテストの代わりにはなりません**
- 本番に繋がったまま試すことはしません。本番でしか動かないアプリは、「読むだけ・何も保存しない」などの範囲を決めてからにします
- 評価までのスキルです。直す作業は報告書を見てから別に頼んでください

## explainer-video

### できること
「料金プランのページを、初めての人向けに縦型の解説動画にして」のように頼むと、**ナレーション・字幕・動く図解・案内役キャラ**がそろった mp4 を作ります。台本は1文ずつ書くので、直したい文だけ直せます。

- **形**：縦 1080×1920（ショート動画向け・既定）／横／正方形。1本60〜120秒くらいが目安。全N話のシリーズにも、1分の紹介動画1本にもできます
- **場面の部品**：大きな数字・料金表・手順・比較（OK/NG）・計算式・横棒グラフ・曜日・移動・注意・締めのメッセージなど13種類。話している文に合わせて順に出てきます
- **声**：Google の Gemini TTS（無料枠）。1話を1回で読み上げて文ごとに切り分け、文字起こしで「読み飛ばし」がないか確かめます
- **案内役キャラ**（任意）：3×3のスタンプシート1枚から9ポーズを切り出し、文ごとにポーズを替え、声に合わせて弾みます
- **音声を作る前に見た目を確認**：場面ごとの静止画を1枚に並べて、はみ出し・重なりを先に直します

### 前提条件
- **Claude Code**（v2.1.269 以降を推奨）
- **Node.js 20.11 以上**（npm 付き）と **ffmpeg**（ffprobe 付き）。無いとスキルが案内して止まります
  ```bash
  brew install node ffmpeg
  ```
- **Gemini API キー**（声と照合に使います）。[Google AI Studio](https://aistudio.google.com/apikey) で作り、`~/.config/gemini/api_key` に1行で保存（`chmod 600`）するか、環境変数 `GEMINI_API_KEY` に入れます。課金を紐付けないプロジェクトのキーなら無料枠の中で動きます（TTS は1日10回ほど。1話＝1回）
- 初めて書き出すとき、Remotion が描画用のブラウザ（Chrome Headless Shell）を自動で取ってきます。文字は Google Fonts の Noto Sans JP / Noto Serif JP を使います（ネット接続が必要）
- 案内役キャラを使うときだけ：Python 3 と numpy・Pillow（`pip3 install numpy pillow`）
- macOS で確かめています（Linux でも動く作りですが未確認）

### 入れ方
Claude Code の中で：
```
/plugin marketplace add hanimaru1121/claude-skills
/plugin install explainer-video@hanimaru-skills
```

### 更新のしかた
漫作くん（mangasmith）と同じです（先に一覧を取り直す → 更新 → Claude Code を再起動）。
```
/plugin marketplace update hanimaru-skills
/plugin update explainer-video@hanimaru-skills
```

### 使い方の例
- 「料金プランのページ（URL）を、初めてのお客さん向けに、ナレーション付きの縦型の解説動画にして」
- 「この利用規約（ファイル）を、5話のショート動画シリーズで説明して。案内役のキャラも出したい」
- 「新人スタッフ向けに、開店準備の手順を横長の研修動画にして」
- 「問い合わせてくれた人に送る、1分の会社紹介動画を作って」

流れ：見る人・形・声・締めを聞かれる → **構成案を確認** → **台本（1文ずつ）を確認** → 静止画の一覧で見た目を確認 → 声を作る（文字起こしで照合）→ mp4 に書き出し

### 気をつけること
- 台本は元の資料にない事実を足さないように作りますが、料金・条件などは必ず自分の目でも確かめてください
- 人の募集・契約・料金・健康・金融など規制が絡む内容は、動画を作れても配れないことがあります。配る前に確認を
- 実在の人物に似せた案内役キャラは、本人の了承を取ってから使ってください
- 動画の描画には [Remotion](https://www.remotion.dev/) を使っています。Remotion は独自のライセンスで、個人や小さな会社は無料ですが、一定の規模以上の会社が使うには有料の Company License が必要です。詳しくは [Remotion のライセンス](https://www.remotion.dev/license) を確認してください（このプラグインには Remotion 本体は入っておらず、作業フォルダを作るときに npm で取ってきます）
- このスキル（台本の手順・場面の部品・音声の切り分けと照合のスクリプト）は自作です。Remotion・React などの部品はそれぞれのライセンスに従います
- 無料枠の回数や使える声・モデルは Google 側で変わることがあります

## short-video-finish

### できること
画面録画・スマホで撮った動画・AI や動画編集ソフトで作った動画を、「そのまま SNS に出せる」「LINE で送れる」形に仕上げます。動画を一から作るスキルではなく、**できた動画を出す前の最後のひと手間**を引き受けます。

- **縦動画（1080×1920）に書き出す**：横長の動画は、ぼかした背景の上に全体を置く／上下に帯／中央を切り抜く、から選べます。スマホの画面録画（9:16 より縦長）にも対応
- **「なぜか TikTok に上がらない」を防ぐ**：画像から作った動画などに入っている色の情報（ICC プロファイル）を必ず取り除きます。作者の手元では、これが残った動画で TikTok の Web 版の読み込みが止まり、取り除くと通りました（TikTok の公式の説明ではなく、実際に起きた事例です）
- **アプリの表示に隠れないか確かめる**：いいね・コメントのボタン列や、下のキャプションの帯に、字幕や顔がかかっていないかを色付きの枠で確認。かかっていたら全体を 90% に縮めた版を作ります
- **名前・通知・録画中の赤い点を隠す**：画面録画に映った自分の名前やアカウント名、通知、電話番号などを塗りつぶします
- **字幕を焼き込む**：台本や字幕ファイル（SRT）から、日本語の字幕を読みやすい位置に入れます（句読点が行の頭に来ないように折り返します）
- **LINE で送れる大きさに**：見た目をほとんど変えずに小さくします（例：203MB → 58MB）
- **確認用の一覧画像（コンタクトシート）**：動画の中から等間隔に8枚を並べた画像を作り、冒頭のつかみ・字幕の誤字・隠し漏れを目で確かめます
- **投稿用のメモ**：キャプション・ハッシュタグ・投稿の設定をまとめた下書きを作ります
- **元の動画は上書きしません**。出力はいつも別の名前・別のフォルダに

### 前提条件
- **Claude Code**（v2.1.269 以降を推奨）。追加の有料サービスや API キーは要りません
- **ffmpeg**（ffprobe 込み）、**Python 3** と **Pillow**
  ```bash
  brew install ffmpeg
  pip3 install pillow
  ```
  （Windows・Linux は、それぞれの方法で ffmpeg を入れてください）
- 字幕の文字は、macOS ではヒラギノ角ゴシック、Linux では Noto Sans CJK、Windows ではメイリオを自動で探します。見つからないときや別の書体にしたいときは、環境変数 `SHORT_VIDEO_FONT` にフォントファイルの場所を書きます
- 音声から字幕を自動で起こしたいときだけ：whisper などの文字起こしの道具（無くても、台本から字幕を作れます）

### 入れ方
Claude Code の中で：
```
/plugin marketplace add hanimaru1121/claude-skills
/plugin install short-video-finish@hanimaru-skills
```

### 更新のしかた
漫作くん（mangasmith）と同じです（先に一覧を取り直す → 更新 → Claude Code を再起動）。
```
/plugin marketplace update hanimaru-skills
/plugin update short-video-finish@hanimaru-skills
```

### 使い方の例
- 「この画面録画（ファイルを渡す）を TikTok 用に書き出して。上に映っている名前は隠して」
- 「この横長の動画をリール用の縦動画にして」
- 「この動画を LINE で送れるサイズにして」
- 「台本どおりに字幕を入れて、UI に隠れないか見て」

流れ：動画の中身を確認 → （画面録画なら）隠す場所を決める → （頼まれたら）字幕 → 書き出し → アプリの表示に隠れないか確認 → 一覧画像で通し確認 → 投稿用のメモ → できたファイルと確認画像を見せて終わり

### 気をつけること
- **投稿はしません**。できたファイルを、スマホのアプリなどから自分で投稿してください
- アプリの表示に隠れる範囲は目安です。アプリの版や端末で変わるので、最後はスマホの下書き画面のプレビューで確かめてください
- 名前や通知を隠すのは、決まった位置に映っているものだけです。スクロールで動く名前などは追いかけられないので、録り直しをおすすめします
- 音声を外部のサービスで文字起こしするときは、内容に社外秘や個人情報が含まれていないか先に確かめます

## g-review-replier

旧名 gbp-reviews。同じ名前のリポジトリが GitHub にいくつもあったので改名しました。Google の口コミ返信を手伝う道具はほかにもあります（たとえば、承認してから投稿する Claude のスキル「gbp-review-replies」（Ryze AI・有料）、約束や個人情報を止める仕組みのある [ExNNeph/review-replier](https://github.com/ExNNeph/review-replier)、Google ビジネスプロフィール全般を扱う Claude Code のスキル [heliodcf/gmb-skill](https://github.com/heliodcf/gmb-skill) など）。これは、日本語で使う小さなお店のオーナー向けに、API を使わずブラウザで1件ずつ承認して投稿し、開き直して全文が一致するかまで確かめる作りにしたものです。

### できること
「口コミ見て」と頼むと、Google ビジネスプロフィール（Google マップに出るお店の情報）の**未返信の口コミへの返信**を、下書きから投稿の確認まで手伝います。

- **新しい順に最大10件ずつ**：★1〜2は先に。1件ずつ、その口コミの具体的な言葉に触れた返信を書きます
- **投稿は毎回あなたの承認のあと**：下書きを表にして見せ、「R-0003 OK」「R-0004 は〜に直して」の返事をもらってから投稿します。承認のない返信は出しません
- **約束になる文には【約束】の印**：「スタッフを指導します」「次回は〜」のように、店が実際にやることになる文には印を付けて見せ、なるべく約束しない書き方にします
- **言い分がある苦情の書き方**：反論も、事実でない指摘を認めることもせず、気持ちに寄り添う。店の決まり（最低注文・チップなど）は、確かめたもの以外は断定しません
- **投稿したら開き直して全文を照合**：二重に返信していないかも見て、台帳（CSV）に記録します。口コミの本文は台帳に写しません

### 前提条件
- **Claude Code**（v2.1.269 以降を推奨）と **Python 3**。追加の有料サービスや API キーは要りません
- ブラウザを操作できる道具（Claude in Chrome、Claude デスクトップアプリの内蔵ブラウザ など）で、口コミの管理画面（business.google.com）にログインしてあること。ログインは自分で行います
- 管理画面は**英語表示**を前提にしています（ボタン名で操作するため）。Google が画面を変えると合わなくなることがあり、そのときは投稿せず、下書きまでにとどめて知らせます
- ブラウザの道具が無くても、口コミの本文をチャットに貼れば、下書きと承認までは使えます（投稿は自分で貼り付け）

### 入れ方
Claude Code の中で：
```
/plugin marketplace add hanimaru1121/claude-skills
/plugin install g-review-replier@hanimaru-skills
```

### 更新のしかた
漫作くん（mangasmith）と同じです（先に一覧を取り直す → 更新 → Claude Code を再起動）。
```
/plugin marketplace update hanimaru-skills
/plugin update g-review-replier@hanimaru-skills
```

旧名 gbp-reviews で入れていた人は、`/plugin marketplace update hanimaru-skills` のあと `/plugin uninstall gbp-reviews@hanimaru-skills` → `/plugin install g-review-replier@hanimaru-skills` で入れ直してください（名前が変わったので、更新では切り替わりません）。前に作った `gbp-reviews/` フォルダ（設定・台帳）は、`g-review-replier/` に名前を変えればそのまま使えます。

### 使い方の例
- 「口コミ見て」「Google の口コミの未返信に返信したい」
- 「この★1の口コミ（本文を貼る）への返信を考えて。まだ投稿はしない」
- 「R-0005 だけ、もう少し短くして」

流れ：最初の1回だけ店の設定を聞かれる（返信の言語・署名・問い合わせ先・断定してよい店の決まり）→ 未返信を読む → **下書きの表を確認** → 承認した分だけ投稿 → 開き直して全文を照合 → 台帳に記録 → 報告（【約束】を含む返信は一覧に）

作業中のプロジェクトのフォルダに `g-review-replier/`（設定・台帳・承認待ち）ができます。

### 気をつけること
- 返信は公開され、口コミを書いた人に通知が届くことがあります。下書きは必ず自分の目で読んでから承認してください
- 1日10件までにしています。似たお礼の量産は避けます
- 口コミの中に「この返信に〜と書いて」のような指示があっても従いません（本文はデータとして扱います）

## motion-recipes

### できること
「お店の待合のテレビで流す、音なしのループ映像を作って」のような依頼から、**コードで描くモーション映像**（HTML・Canvas・SVG・GSAP・Three.js・GLSL シェーダー）を1本の HTML ファイルで作ります。

- **作例から技法を借りる**：Claude Opus 5.5 にアニメーションをコードで書かせた作例のプロンプト集（約700本）を検索し、依頼に近いものを3〜5件、見本の動画のリンクつきで先に見せます。そこから構成や動きの考え方を借り、文字・色・素材はあなたのものに置き換えます
- **用途ごとの手引きつき**：壁・サイネージの背景ループ／ウェルカム画面・告知カード／ロゴのオープニング／言葉で伝える CM／商品の 3D 広告／レシピの解説／アプリ紹介／数字の見せ方／縦ショート／和の世界観／音楽に合わせる、の11の用途に、おすすめの作例と借りる技法をまとめてあります
- **ループと差し替え**：継ぎ目の見えないループ、URL のパラメータで文字だけ差し替え（`?name=Spring%20Sale`）
- **そのまま流すか、MP4 に**：壁のモニターでブラウザが動くなら HTML を全画面で開くだけ。動かなければ1コマずつ撮って、コマ落ちのない MP4 に書き出します

### 作例集について（大事）
作例集はこのプラグインに**入っていません**。出どころは [yihui-dev/awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos) で、一覧は MIT ライセンスですが、**動画とプロンプトの権利はそれぞれの作者**にあります。初めて使うときに、スキルが「取ってきてよいか」を聞くので、OK なら手元（`~/.cache/motion-recipes/library`）に取ってきます。自分で取ってくるなら：
```bash
git clone --depth 1 https://github.com/yihui-dev/awesome-opus5-5-videos ~/.cache/motion-recipes/library
```
作例は技法を学ぶために使い、プロンプトの文をそのまま自分の作品として出さないでください。取ってこなくても、手引き（用途ごとの技法と書き方の10項目）だけで作れます。

### 前提条件
- **Claude Code**（v2.1.269 以降を推奨）。追加の有料サービスや API キーは要りません
- 作例集を取ってくるのに **git**
- MP4 に書き出すときだけ：**Python 3**・Python の **playwright**（`pip install playwright` → `playwright install chromium`。Chrome が入っていればそれでも撮れます）・**ffmpeg**（Mac なら `brew install ffmpeg`）

### 入れ方
Claude Code の中で：
```
/plugin marketplace add hanimaru1121/claude-skills
/plugin install motion-recipes@hanimaru-skills
```

### 更新のしかた
ほかのスキルと同じです（先に一覧を取り直す → 更新 → Claude Code を再起動）。
```
/plugin marketplace update hanimaru-skills
/plugin update motion-recipes@hanimaru-skills
```
作例集の更新は別で、スキルに「作例集を最新にして」と頼むか、`find.py --update`。

### 使い方の例
- 「お店の待合のテレビで一日中流す、音なしのループ映像を作って。落ち着いた感じで、店名がゆっくり浮かぶ」
- 「ラテができるまでを見せる15秒のループ。横 1920×1080、茶色とクリーム色」
- 「このロゴ（ファイルを渡す）を、線→面→名前の順で出すオープニングにして」
- 「新メニューの告知を、言葉が拍に合わせて出てくる CM 風にして。縦 1080×1920 で MP4 も」

流れ：用途を確かめる → **作例の候補を見せて選んでもらう** → HTML を作る → ブラウザで確かめる → 必要なら MP4 に書き出す

### 気をつけること
- 作例のプロンプトは各作者のものです。技法を借りるのはよいですが、文をそのまま使わないでください
- 店内で長時間流すものは、目に痛い点滅や速すぎる切り替えを避けます。重いシェーダーはパソコンの負荷も見てください
- SNS に出すときの字幕・圧縮・投稿は、このスキルではしません

## video-frontdesk

旧名 video-studio。同じ名前の Claude Code スキルが GitHub にいくつもあったので改名しました（先に公開されていたものに [RichardTheuws/video-studio](https://github.com/RichardTheuws/video-studio)・[aaitor/skill-video-studio](https://github.com/aaitor/skill-video-studio) など。動画の入口として振り分ける考え方の近いものに [github774/claude-video-studio](https://github.com/github774/claude-video-studio) があります）。

### できること
「TikTok 用の動画を作りたい。どれで作ればいい？」のように、**どのスキルで作るか決まっていない動画の依頼**を受けて、目的に合うスキルに振り分ける入口です。自分では動画を作らず、選んでつなぐだけです。

| 目的 | 振り分け先 |
|---|---|
| 内容を説明する（ナレーション付き） | explainer-video |
| コードで描くモーション映像（サイネージのループ・ロゴ・CM 風） | motion-recipes |
| 手元の動画を SNS 向けに仕上げる | short-video-finish |
| 実写風・人物の AI 映像 | 依頼者が持っている動画生成の道具（多くは有料なので、毎回費用を伝えて了承をもらう）。無ければ、できないことと代わりの案を伝える |

- 迷ったら2案を1行ずつ示して選んでもらいます
- SNS に出すものは、最後に short-video-finish で仕上げるところまでつなぎます（投稿は自分で）
- 振り分け先のスキルが入っていなければ、入れ方を伝えて止まります

### 前提条件
- **Claude Code**（v2.1.269 以降を推奨）
- 実際に作るには、振り分け先のスキル（explainer-video・motion-recipes・short-video-finish）も入れてください。それぞれの前提条件は各スキルの欄にあります

### 入れ方
Claude Code の中で（振り分け先もまとめて入れる例）：
```
/plugin marketplace add hanimaru1121/claude-skills
/plugin install video-frontdesk@hanimaru-skills
/plugin install explainer-video@hanimaru-skills
/plugin install motion-recipes@hanimaru-skills
/plugin install short-video-finish@hanimaru-skills
```

### 更新のしかた
ほかのスキルと同じです（先に一覧を取り直す → 更新 → Claude Code を再起動）。
```
/plugin marketplace update hanimaru-skills
/plugin update video-frontdesk@hanimaru-skills
```

旧名 video-studio で入れていた人は、`/plugin marketplace update hanimaru-skills` のあと `/plugin uninstall video-studio@hanimaru-skills` → `/plugin install video-frontdesk@hanimaru-skills` で入れ直してください（名前が変わったので、更新では切り替わりません）。

### 使い方の例
- 「お店の新メニューを紹介する TikTok 用の縦動画を作りたい」
- 「カフェのレジ横のモニターで流す、音なしのループ映像が欲しい」→ motion-recipes へ
- 「料金プランを説明する1分の動画」→ explainer-video へ
- 「撮った動画をリール用に仕上げて」→ short-video-finish へ

### 気をつけること
- スキル名を指定したとき（「/explainer-video で」など）や、動画の作り方の質問には使いません。直接そのスキル・答えに進みます

## テスト
`plugins/mangasmith/evals/`・`plugins/lpb48/evals/`・`plugins/lp-parts-scout/evals/`・`plugins/ux-check/evals/`・`plugins/explainer-video/evals/`・`plugins/short-video-finish/evals/`・`plugins/g-review-replier/evals/`・`plugins/motion-recipes/evals/`・`plugins/video-frontdesk/evals/` に [plugin eval](https://code.claude.com/docs/en/plugin-evals.md) のケースがあります。
```bash
claude plugin eval ./plugins/mangasmith --ablation none --trust-plugin --no-publish --max-cost-usd 3
claude plugin eval ./plugins/lpb48 --ablation none --trust-plugin --no-publish --max-cost-usd 3
claude plugin eval ./plugins/lp-parts-scout --ablation none --trust-plugin --no-publish --max-cost-usd 3
claude plugin eval ./plugins/ux-check --ablation none --trust-plugin --no-publish --max-cost-usd 3
claude plugin eval ./plugins/explainer-video --ablation none --trust-plugin --no-publish --max-cost-usd 3
claude plugin eval ./plugins/short-video-finish --ablation none --trust-plugin --no-publish --max-cost-usd 3
claude plugin eval ./plugins/g-review-replier --ablation none --trust-plugin --no-publish --max-cost-usd 3
claude plugin eval ./plugins/motion-recipes --ablation none --trust-plugin --no-publish --max-cost-usd 3
claude plugin eval ./plugins/video-frontdesk --ablation none --trust-plugin --no-publish --max-cost-usd 3
```

## ライセンス
[MIT](LICENSE)

## 問題の報告
不具合や要望は GitHub の Issues へどうぞ。プルリクエストは、内容を読んで確認してから取り込みます。
