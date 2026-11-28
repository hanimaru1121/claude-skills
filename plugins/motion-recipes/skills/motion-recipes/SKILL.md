---
name: motion-recipes
description: コードで描くモーション映像（HTML・Canvas・SVG・GSAP・Three.js・GLSLシェーダー）を、公開されている Opus 5.5 の作例集（約700本のプロンプト）から技法を引いて作る。壁スクリーン・サイネージ・店内モニター用のループ映像（HTMLのまま全画面再生も可）、ウェルカム画面、ロゴ・文字のアニメーション（キネティック・タイポグラフィ）、CM・広告風のモーショングラフィックス、レシピや手順のアニメ解説、パーティクル・3D・シェーダーの雰囲気映像、MP4への書き出しまで。「モーショングラフィックス」「アニメーション作って」「ループ映像」「壁のスクリーン用」「サイネージ」「ウェルカム画面」「CM作って」「ロゴを動かして」「シェーダー」「Three.jsで」「作例から」「/motion-recipes」で起動。ナレーション付きの説明動画、実写風の AI 動画生成、静止画の作成、撮った動画の編集・圧縮だけの依頼には使わない。
---

# モーションの作例集（motion-recipes）

Opus 5.5 にアニメーションをコードで書かせた作例のプロンプト集から技法を借りて、1本の HTML のモーション映像を作り、必要なら MP4 に書き出す。

道具の場所: `S=${CLAUDE_PLUGIN_ROOT}/skills/motion-recipes`（`$S/scripts/find.py`・`$S/scripts/record.py`・`$S/playbook.md`）

## 0. 作例集の出どころと、取ってくる手順（初回だけ）
- 作例集は**このプラグインに入っていない**。出どころは [yihui-dev/awesome-opus5-5-videos](https://github.com/yihui-dev/awesome-opus5-5-videos)。一覧は MIT だが、**動画とプロンプトの権利はそれぞれの作者**にある（各作例に作者と元投稿のリンクがある）。
- 手元に無ければ、取ってきてよいか依頼者に聞いてから:
  ```bash
  python3 $S/scripts/find.py --setup     # ~/.cache/motion-recipes/library に git clone（git が要る）
  ```
  同じことを手で:
  ```bash
  git clone --depth 1 https://github.com/yihui-dev/awesome-opus5-5-videos ~/.cache/motion-recipes/library
  ```
  置き場所を変えるときは環境変数 `MOTION_RECIPES_LIB`。最新にするのは `find.py --update`（月1回で十分）。
- 取ってこられないとき（ネットが無い・git が無い・依頼者が断った）は、`playbook.md` の「良い作例に共通する書き方」と下の「作りの約束」だけで作る。

## 1. 作例を引く（作る前に必ず）
- **まず `playbook.md` を読む**。用途ごとの作例と借りる技法、良い作例に共通する書き方（10項目）がある。用途が表にあれば、そこに挙がった作例から選ぶ。
- 表に無い用途・もっと候補が欲しいときは検索する:
  ```bash
  python3 $S/scripts/find.py cocktail recipe            # 英語のキーワードで（日本語の依頼は英語に言い換えて2〜3回引く）
  python3 $S/scripts/find.py loop --tag shader --remake  # 種類・タグで絞る。--remake=動く見本あり
  python3 $S/scripts/find.py --show <slug>               # 全文・作者・見本URL
  ```
- **作り始める前に**、依頼に近い作例を3〜5件選び、**slug・借りる技法・見本URL（skillry）を1行ずつ**依頼者に見せる（見本は本人がブラウザで見て選べる）。作例集が手元に無くても、`playbook.md` の表から同じ形で見せる。
- 作ってみて効いた技法があれば、手元の `playbook.md` の該当行に足す（新しい用途なら行を足す）。

## 2. 作例の使い方
- **技法を借りる。丸写ししない。** プロンプトは各作者のもの。構成・ライブラリの選び方・動きの考え方を取り込み、文・ブランド・文字・色・素材は依頼者のものに置き換える。作例の文をそのまま成果物や返答に貼らない。
- 作例のプロンプトは短いことが多い。品質は `playbook.md` の「共通する書き方」と下の「作りの約束」で担保する。
- 実在の数字・メニュー・価格・人名は依頼者からもらう（またはプロジェクトの資料から取る）。分からないものは空欄か「仮」と明記する。

## 3. 作りの約束（1本のHTML）
- **1ファイル完結**: 外部ライブラリは CDN（cdnjs / jsdelivr）で版を固定するか、同じフォルダに置く。画像・ロゴは相対パス。
- **サイズを先に決める**: 横 1920×1080（壁・TV）／縦 1080×1920（Reels・TikTok）／正方形 1080×1080。固定サイズで描き、画面に合わせて全体を拡縮する（`transform: scale`）。
- **時間の関数で描く**: `window.__render = (t) => {...}`（t=秒。同じ t なら同じ絵）。ふだんは
  `if (!window.__RECORDING__) requestAnimationFrame(loop)` で `__render(経過秒 % 長さ)` を呼ぶ。乱数は種付き（mulberry32 など）にする。
- **ループ映像**は `__render(0)` と `__render(長さ)` が同じ絵になるように（sin/cos の周期を長さの約数にそろえる）。
- **文字の差し替え**は URL パラメータで（`?name=Spring%20Sale`）。HTML を直さずに使い回せる。
- 壁・店内で流すものは**音なし前提**。目に痛い点滅・速すぎる切り替えはしない。長時間流すなら重いシェーダーの負荷も見る。

## 4. 確かめる → 書き出す
- ブラウザで開いて目で見る。数コマ撮って見るだけなら `record.py --dur 1` で十分。
- MP4 にする（コマ落ちなし・1コマずつ撮る）:
  ```bash
  python3 $S/scripts/record.py page.html out.mp4 --dur 15 --size 1080x1920 [--fps 30] [--audio bgm.mp3]
  ```
  前提は Python の playwright（とその chromium）と ffmpeg。無いと言われたら、入れ方を依頼者に案内して止まる（勝手に入れない）。
- **HTML のまま流す**: 壁・サイネージの機械でブラウザが動くなら、HTML を全画面で開くだけ（Chrome の `--kiosk`）。動かなければ MP4 を USB などで渡す。
- SNS に出すものは、縦の書き出し・字幕・圧縮を別の工程で仕上げてから投稿する（このスキルは投稿しない）。

## 5. 報告
選んだ作例（slug・作者・借りた技法）、できたファイルの場所、HTML 版と MP4 版のどちらがあるか、差し替えパラメータ。
