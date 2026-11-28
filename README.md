# hanimaru-skills — Claude Code の自作スキル集

日本語で使える [Claude Code](https://code.claude.com/) のスキルを、無料（MIT ライセンス）で公開しています。
Claude Code の「プラグイン・マーケットプレイス」の形なので、2行の入力で入れられます。

> **English summary** — A small collection of Claude Code skills, written in Japanese. Currently includes **manga-maker**, which turns a purpose (manual, training, ad, SNS, personal story…) and an art style into a finished manga: script → character sheets → panel layout → artwork (generated one panel at a time via the Codex CLI on your ChatGPT plan) → vertical Japanese speech balloons (or horizontal English) → print-ready PDF, plus optional motion-comic MP4. Install with `/plugin marketplace add hanimaru1121/claude-skills` then `/plugin install manga-maker@hanimaru-skills`. macOS only for now. MIT licensed.

## 入っているスキル

| スキル | できること |
|---|---|
| [manga-maker](plugins/manga-maker/skills/manga-maker/SKILL.md) | 目的と画風を選ぶだけで、脚本 → キャラ設定画 → コマ割り → 作画 → 縦書きの吹き出し → PDF まで作る。動く漫画（縦動画 MP4）にもできる |

## manga-maker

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

### 使い方の例
Claude Code にふつうに頼むだけです。
- 「新人研修用に、レジ締めの手順を4コマ漫画にして」
- 「うちのパン屋の新商品を紹介する広告漫画を2ページで。少女漫画っぽく、カラーで」
- 「この手順書（ファイルを渡す）をマニュアル漫画にして。最後に今日のポイントを入れて」
- 「さっきの4コマを TikTok 用の動く漫画にして」

流れ：条件を聞かれる → **脚本が出てくるので確認** → OK すると設定画とコマを生成 → 検品 → PDF（既定は A4。spec の `PAPER = "Letter"` で US Letter）

目安：4コマ 約8分・画像6枚／4ページ 約10分・画像19枚／8ページ 約15分・画像35枚。1枚でおよそ「5時間枠」の1%を使います（プランによって変わります）。

### 気をつけること
- 作家名・作品名で画風を指定する（「〇〇先生風」）ことや、既存のキャラクターを描くことはしません。実在の人物は本人の同意があるときだけ
- BGM は同梱していません。自分で権利を持っている曲のファイルを指定してください（効果音・環境音は ffmpeg で合成します）
- 画像生成の利用枠の記録は `~/.local/state/manga-maker/` に、合成した効果音は `~/.cache/manga-maker/` に置かれます。生成ごとに Codex が作るセッション記録は、枠の値を読んだあとその1件だけを消します

## テスト
`plugins/manga-maker/evals/` に [plugin eval](https://code.claude.com/docs/en/plugin-evals.md) のケースがあります。
```bash
claude plugin eval ./plugins/manga-maker --ablation none --trust-plugin --no-publish --max-cost-usd 3
```

## ライセンス
[MIT](LICENSE)

## 問題の報告
不具合や要望は GitHub の Issues へどうぞ。プルリクエストは、内容を読んで確認してから取り込みます。
