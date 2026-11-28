---
name: lp-parts-scout
description: LP・サイトの見た目を「プロっぽく」するために、パーツ別の実例ギャラリー6つ（recent.design→navbar.gallery→supahero.io→pricingpages.design→cta.gallery→footer.design）をブラウザで順に回り、業種・雰囲気に合う実例を選んで画像を手元に保存し、「どこを真似るか」を言葉にした設計メモ（design-brief.md）を作る。既存 LP を直すときは実装前後の SEO を記録・比較し、悪化したら自動で直す（seo_check.py）。頼まれたときは見た目の前後比較レポート（ui_diff.py）も作る。会員登録・API不要・無料。「LPの参考を集めて」「デザインの参考探して」「プロっぽくしたい」「ヒーロー/料金表/フッターの実例」「参考サイト回って」「/lp-parts-scout」で起動。LP をゼロから一式作る依頼や、デザインについての一般的な質問では起動しない（実装は lp-maker・frontend-design・各プロジェクトの実装作業に渡す）。
---

# LP パーツ別の実例集め（6サイト巡回）

AI に LP を作らせると平凡な見た目になりやすい。パーツごとに実例を見せると仕上がりが上がる。このスキルは **Claude が6サイトを回って実例を選び、画像と設計メモにまとめる**ところまでをやる。ユーザーが自分でサイトを回る必要はない。

- 6サイトとも**会員登録なし・無料**（2026-10 確認）。API・MCP・CLI は無いので、**ブラウザを操作できる道具**で開く（Claude デスクトップアプリの内蔵ブラウザ、Claude in Chrome など。ページを開く・JavaScript を実行する・スクリーンショットを撮るの3つができれば何でもよい）。ログインは要らない。
- ブラウザを操作できる道具が無いときは、その旨を伝えて止まる（サイトをスクリプトで一気に取りに行く代わりの手段は使わない）。
- 補助ファイル（`${CLAUDE_PLUGIN_ROOT}/skills/lp-parts-scout/scripts/`）：
  - `extract.js` … 一覧ページから「名前・詳細ページ・実サイトURL・画像URL」を取り出す。6サイト共通
  - `fetch_refs.py` … 選んだ画像を保存し、PNG化と縮小をして、パーツごとの一覧画像を作る（Pillow が要る）
  - `seo_check.py` … 既存 LP の SEO を実装前後で記録・比較し、「悪化あり／悪化なし／もともと弱い」を判定する（標準ライブラリだけ。Lighthouse を使うときだけ Node.js）
  - `ui_diff.py` … 見た目の前後比較（スクショを並べる・スライダー・違いの色付けの HTML レポート）。**ユーザーが「前後比較して」と頼んだときだけ**使う（Pillow と Playwright が要る）
- 必要なものが足りずにスクリプトが止まったら、出てきた案内（入れ方）をユーザーにそのまま伝えて止まる。勝手に入れない。

## 手順

### 1. 前提を決める（聞きすぎない）

会話とプロジェクトから分かる分は聞かずに決め、決め打ちした点はあとで一言添える。

- **何のLPか**：業種／商品／ターゲット／申し込みのゴール（予約・購入・問い合わせ・応募）
- **雰囲気**：例）高級・ミニマル・ポップ・和・ダーク・写真主体・文字主体
- **要るパーツ**：既定は6つ全部。料金表が無い LP なら pricing を飛ばす、など
- **保存先**：今のプロジェクトの `design-refs/<YYYY-MM-DD>-<短い英字名>/`。プロジェクトが無ければ作業フォルダの直下

### 1.5 SEO の記録（既存 LP を直すときは必ず。新規 LP なら飛ばす）

見た目を直すと、見出し・本文・meta が気づかないうちに消えて検索順位が落ちることがある。巡回の前に今の状態を記録しておく。

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/lp-parts-scout/scripts/seo_check.py" snap <公開中のURL> <保存先>/seo-before.json --lighthouse --runs 3
```

- 公開中の URL が無い・まだ公開していない LP なら、変更前の HTML ファイルで取る（Lighthouse は URL のときだけ。ローカルならプレビューのサーバーを立てて URL で渡す）。Node.js が無ければ `--lighthouse` を外して取る（実装後も同じ取り方にそろえる）。
- 出力に「本文がほぼ空」と出たら JavaScript で描画するページ。ブラウザで開き、`document.documentElement.outerHTML` をファイルに保存して、そのファイルで取り直す（実装後も同じ取り方にそろえる）。
- **見た目の前後比較を頼まれているときだけ**、見た目の「前」も撮る（SEO の記録と同じタイミング。頼まれていなければ飛ばす）：
  ```bash
  python3 "${CLAUDE_PLUGIN_ROOT}/skills/lp-parts-scout/scripts/ui_diff.py" snap before <公開中のURLかファイル> --label <ページ名> --dir <保存先>/ui-diff
  ```
  直す予定のページが複数あるなら、ページごとに `--label` を変えて全部撮る。
- Google Search Console に登録済みのサイトで、それを読める道具がこの環境にあるなら、対象ページの直近28日の表示回数・クリック・CTR・平均順位・主要クエリを `<保存先>/seo-gsc-before.md` に控える（公開後の比較用）。道具が無ければ飛ばす。

### 2. 6サイトを順に回る

各サイトで、下の「サイト別の入口」のURLを開く。数秒待ってから、ブラウザの JavaScript 実行の道具に `extract.js` の中身をそのまま渡して候補一覧を取る。あわせてスクリーンショット（小さめでよい）で一覧の見た目を確認し、雰囲気の合うものを選ぶ。

- 1パーツにつき**候補を最大8件**まで絞り、そこから**採用候補を2〜3件**選ぶ。
- 迷ったら詳細ページ（`detail`）を開いて大きい画像を見る。実サイト（`site`）は動きや細部を確かめたいときだけ開く。
- 選んだものは候補JSONに追記していく（形式は次の手順）。

### 3. 画像を手元に保存して見比べる

候補JSONを作業用の一時フォルダに書いて、次を実行する。

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/lp-parts-scout/scripts/fetch_refs.py" <候補JSON> <保存先フォルダ>
```

候補JSONの形式：
```json
[{"part": "hero", "name": "Anubi", "img": "https://...", "detail": "https://supahero.io/hero/anubi", "site": ""}]
```
`part` には `mood` / `nav` / `hero` / `pricing` / `cta` / `footer` のどれかを入れる。

出力は `<保存先>/<part>/NN-名前.png`、パーツごとの一覧画像 `sheet-<part>.png`、記録用の `refs.json`。**一覧画像を Read で目視**し、パーツごとに採用する1件（と、細部だけ借りる予備1件）を決める。

### 4. 設計メモを書く

`<保存先>/design-brief.md` に書く。実装する人（Claude 自身や lp-maker）がこれだけ読めば作れる粒度にする。

```markdown
# <LP名> デザイン参考メモ（YYYY-MM-DD）
前提: 業種／ターゲット／ゴール／雰囲気

## 全体の雰囲気（mood）
採用: <名前>（<detail URL>）— 画像: mood/01-xxx.png
真似る点: 余白の量、配色（地色・文字色・差し色）、書体の方向（明朝/ゴシック・太さ・字間）、写真の扱い
真似ない点: …

## ナビ（nav）/ ファーストビュー（hero）/ 料金表（pricing）/ CTA / フッター（footer）
（同じ形で。パーツごとにレイアウト構造・要素の並び・大きさの比率・動き を具体的に）

## 全体の決まりごと
色のトークン案、書体の組み合わせ、角丸・影・線の太さ、セクション間の余白
```

- 言葉は**構造と比率**で書く（「左に見出し6割、右に写真4割」「CTA は見出し直下に1つだけ、色は差し色」など）。「おしゃれに」のような曖昧な書き方はしない。
- 日本語の LP なら、欧文の実例をそのまま持ち込まず「日本語の見出しで同じ印象を出すには」を一言添える（字間・行間・書体）。

### 5. 見せて、実装へ渡す

- `sheet-*.png` と `design-brief.md` をユーザーに見せる（ファイルを表示できる道具があればそれで、無ければパスを伝える）。パーツごとに「これを採用、理由」を1行で添える。
- **ユーザーの OK が出てから**実装に渡す：既存プロジェクトならそのコードに反映、新規 LP なら lp-maker（`lp-maker:visual-mockup-designer` や `lp-maker:design-system-builder`）や `frontend-design:frontend-design` など、入っている実装向けのスキルに `design-brief.md` と画像のパスを渡す。実装時は該当パーツの PNG を Read で見ながら作る。
- 実装のときに守る：h1 は1つ。検索語の入った見出し・本文は削らない（「余白を広く」は文章を減らす理由にしない）。文字を画像に入れない。title・meta・canonical・構造化データ・alt・hreflang を消さない。URL とアンカーを変えない。大きいヒーロー画像は最適化する（形式・サイズ・width/height 指定・先読み）。

### 6. SEO の判定（既存 LP を直したとき。完了報告の前に必ず）

実装後の状態を、手順1.5 と同じ取り方で記録して比べる。

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/lp-parts-scout/scripts/seo_check.py" snap <実装後のURLかファイル> <保存先>/seo-after.json --lighthouse --runs 3
python3 "${CLAUDE_PLUGIN_ROOT}/skills/lp-parts-scout/scripts/seo_check.py" diff <保存先>/seo-before.json <保存先>/seo-after.json --md <保存先>/seo-judge.md
```

判定に応じて次のように動く：

| 判定 | 動き |
|---|---|
| **悪化なし**（終了コード 0） | そのまま完了。「注意」の項目は、意図した変更かどうかを1行ずつ確かめる |
| **悪化あり**（終了コード 2） | **自動で直す**。見出し・本文・meta などの欠落は自分で戻す。表示速度（LCP・CLS・Performance）の悪化は `lp-maker:lighthouse-fixer`、見出しや meta の組み立て直しは `lp-maker:on-page-seo` を使う（入っていなければ自分で直す）。直したら snap と diff をやり直し、悪化なしになるまで繰り返す。ユーザーの確認は要らない |
| **もともと弱い**（「もともと弱い」欄に項目がある） | **自動では直さない**。今回の見た目の改善とは別の仕事なので、完了報告に「SEO改善の提案」として項目と効きそうな手段（`lp-maker:on-page-seo`・`lp-maker:schema-markup-generator`・`lp-maker:technical-seo-auditor`・Search Console での確認 など）を書くだけにする |

- **見た目の前後比較レポート**（頼まれて手順1.5 で「前」を撮ったときだけ）：
  ```bash
  python3 "${CLAUDE_PLUGIN_ROOT}/skills/lp-parts-scout/scripts/ui_diff.py" snap after <実装後のURLかファイル> --label <ページ名> --dir <保存先>/ui-diff
  python3 "${CLAUDE_PLUGIN_ROOT}/skills/lp-parts-scout/scripts/ui_diff.py" note <ページ名> "何をどう直したか（1〜3行）" --dir <保存先>/ui-diff
  python3 "${CLAUDE_PLUGIN_ROOT}/skills/lp-parts-scout/scripts/ui_diff.py" report --dir <保存先>/ui-diff --title "<LP名> 前後比較"
  ```
  `report.html` を自分で開いて（スライダー・色付けも）意図しない所が変わっていないか見てから、完了報告に `report.html` を添える。人に送る・共有するときは `--embed` で1ファイル版（`report-share.html`）を作る。
- 完了報告には SEO の判定を1〜3行で入れる（悪化なし／直した点／もともと弱い点の提案）。
- `seo-gsc-before.md` を控えたサイトは、デプロイした日付を書き、「2〜4週間後に Search Console で比べる」と完了報告に書く。
- Lighthouse の Performance は計測のたびに数点ぶれる。判定の基準（Performance −10、SEO −3、LCP +0.5秒かつ2.5秒超、CLS 0.1超）はぶれを見込んだ値なので、ぎりぎりで引っかかったら1回だけ計測し直してよい。

## サイト別の入口

| 順 | パーツ | 一覧ページ | 絞り込み |
|---|---|---|---|
| 1 | mood（全体の雰囲気） | `https://recent.design/websites` | `?category=` に `ai` `agency` `portfolio` `saas` `ecommerce` `startup` `product` `technology` `finance` `food-drink` `music` `art` `photography` `architecture` `health` `education` `entertainment` `web3` `crypto` `editorial` `personal`。件数が少ないカテゴリもある（food-drink は1件だった）ので、少なければ近いカテゴリか絞り込みなしで見る |
| 2 | nav | `https://www.navbar.gallery/` | `/type/` に `static` `dropdowns` `mega-menu` `side-bar` `search-bar` `announcement` `full-screen` `breadcrumbs` |
| 3 | hero | `https://supahero.io/` | 絞り込みなし（約570件が1ページに並ぶ）。スクリーンショットでスクロールしながら選ぶ。上部の Search ボタンで名前検索はできる |
| 4 | pricing | `https://pricingpages.design/` | URL では絞れない。ページ内の Filter のチェックボックス（Tier Cards / Comparison Table / Monthly/Annual switch / Usage-Based Calculator など）を探してクリックで絞る。下の「Show me more」で続きが出る |
| 5 | cta | `https://www.cta.gallery/` | `/categories/` に `button` `call-to-buy` `download` `form` `modal-pop-up` `navigation` `newsletter` `pricing` |
| 6 | footer | `https://www.footer.design/` | `/styles/` に `typographic` `small-type` `illustrative` `grid` `flat` `animated` `cards` `bright` `dark` `large-type` `bold`。2ページ目以降は `?23ac8823_page=2` |

詳細ページの形：recent `/i/<id>-<名前>`、navbar `/navbar/<名前>`、supahero `/hero/<名前>`、pricingpages `/sites/<名前>`、cta `/cta/<名前>`、footer `/sites/<名前>`。

## 守ること

- **見るのは数十枚まで。まとめて大量に取り込まない。** recent.design は robots.txt で AI の学習と AI クローラーを断っている（`ai-train=no` `use=reference`）。参考として数件見るのは利用の範囲内だが、全件取得や定期的な取り込みはしない。ほかのサイトにもスクリプトで一気にアクセスしない。
- **真似るのは構造と雰囲気だけ。** 実例サイトの文章・ロゴ・写真・イラストを LP に流用しない。保存した画像は手元の参考用で、公開物や外部サービスにアップしない。
- 広告枠（Sponsored）や求人枠は候補から外す。
- サイトの作りが変わって `extract.js` の件数が0件になったら、スクリーンショットとページの読み取りで目で見て選ぶ（`extract.js` の直し方の提案はしてよい）。
- お金のかかる代わりの手段（有料のデザイン参考サービスなど）に勝手に切り替えない。足りないと感じたら提案だけする。
