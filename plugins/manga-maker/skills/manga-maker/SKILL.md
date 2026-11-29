---
name: manga-maker
description: 目的（マニュアル・研修・広告PR・事業紹介・SNS・自伝・エンタメ）と画風（少年・少女・青年・4コマ・アメコミ・Webtoon・白黒/カラー）を指定して、脚本→キャラ設定画→コマ割り→作画→縦書きの吹き出し→PDF までを会話の中で作る。画像は同梱の imagegen.sh（Codex CLI＝ChatGPT プランの枠・追加費用なし）。4コマから数十ページまで。「漫画を作って」「マンガにして」「4コマ作って」「マニュアルを漫画で」「研修用の漫画」「〜を漫画で説明」「漫画風の広告」「体験談を漫画に」「モーションコミック」「動く漫画」「漫画を動画に」「/manga-maker」で起動。モーションコミック（コマの絵や吹き出しが動く Web ページ／縦動画 MP4）も指定すれば作る。コマ割りもセリフも無い1枚絵のイラスト・写真風の画像・バナーだけの依頼には使わない。
---

# 漫画づくり（manga-maker）

Claude が「脚本家・コマ割り・作画の指示・検品・写植」を全部やる。絵は gpt-image-2（Codex CLI 経由・ChatGPT プランの枠）に1コマずつ描かせ、**文字は絵に描かせず**、HTML の縦書きで後から重ねる（誤字・文字崩れが出ない）。

- スクリプト：`${CLAUDE_PLUGIN_ROOT}/skills/manga-maker/scripts/`（`gen.py`＝コマ生成、`compose.py`＝ページ組み・PDF・一覧、`motion.py`＝動く漫画、`sound.py`＝音、`imagegen.sh`＝画像1枚の生成）
- ひな形：`${CLAUDE_PLUGIN_ROOT}/skills/manga-maker/templates/` の `spec-4koma.py`（4コマ・動きの指定つき）、`spec-4koma-en.py`（その英語版）、`spec-pages-example.py`（8ページの完成例）
- 作業フォルダ：今のプロジェクトの `manga/<英字slug>/`（`spec.py`・設定画・`panels/`・`pages/`・`manga.pdf`）

## 手順

### 1. 決める（聞きすぎない。会話から取れるものは取り、決め打ちは最後に一言添える）
**選択式フォーム**：「漫画作って」だけで条件が決まっていないとき、フォームを出せる環境（Claude デスクトップアプリの `mcp__visualize__show_widget` がある）なら、`${CLAUDE_PLUGIN_ROOT}/skills/manga-maker/form.html` の中身をそのまま出す（title: `manga_details_form`。初回は先に `mcp__visualize__read_me` を modules `["elicitation"]` で呼ぶ）。会話で既に分かっている項目はその `elicit-group` を削ってから出す（全部分かっていればフォームは出さない）。答えは次のメッセージで「Manga details — Purpose: … · Style: … · …」の1行で届く。Skip なら決め打ちで進めて最後に一言添える。フォームが出せない環境では AskUserQuestion で目的・画風・長さの3問だけ聞く。
- **目的**（下の表）→ 構成・セリフ量・ページ数が決まる
- **画風**（下の表）・カラー/白黒・参考画像の有無
- **長さ**：4コマ／2〜4ページ／8ページ前後／それ以上
- **読む人**と**言語**（日本語は縦書き。英語は横書き＝ `spec_en.py` で spec.py を読み込んで LANG="en", OUT="-en" と訳だけ書く。絵は使い回せて画像0枚。ひな形は `templates/spec-4koma-en.py`）
- 中身の材料（原稿・マニュアル・商品情報・体験談）

| 目的 | 構成の型 | セリフ | 最後に置くもの |
|---|---|---|---|
| マニュアル・研修 | 新人がつまずく→先輩が教える→やってみて成功（失敗→学びを1テーマ1回） | 手順は短く・言い切り | 「今日のポイント」表（SUMMARY） |
| 広告・PR | 困りごと（共感）→出会い→使ってみる→変化→行動の呼びかけ | 商品名は1〜2回、効能は言い過ぎない | 店名・連絡先・行動（予約・来店）の一言 |
| 事業紹介・営業 | 相手の課題→自社の解決→事例・数字→次の一歩 | 数字は吹き出しでなく図・帯で | 問い合わせ先 |
| 教育・解説 | 疑問→たとえ話→仕組み→まとめ | 専門語は1コマ1つまで | まとめの帯 |
| SNS | 4コマ or 縦長1〜2ページ。1コマ目で掴む、最後にオチ | 少なめ | ハッシュタグ用の一言（本文に書く） |
| 自伝・体験談 | 時系列に3〜5場面、転機を見開き級の大ゴマで | 本人の言葉を生かす | 今の一言 |
| エンタメ | 起承転結、ページの最後のコマで引きを作る | 自由 | 次回への引き |

| 画風 | STYLE に書く要点（英語） |
|---|---|
| 少年漫画 | bold dynamic line art, screentone shading, speed lines, black and white（カラーなら vivid） |
| 少女漫画 | delicate thin lines, sparkling eyes, flowers and soft tones |
| 青年漫画 | realistic proportions, detailed backgrounds, heavy shadows |
| 4コマ・デフォルメ | clean line art, soft flat colors, cute proportions (about 5 heads tall) |
| アメコミ | thick inks, halftone dots, saturated colors |
| Webtoon | full color, soft cel shading, vertical scroll（ページは縦1列・幅いっぱいのコマを並べる） |

**作家名・作品名で画風を指定しない**（「〇〇先生風」は受けない）。既存のキャラクターは描かない。実在の人物は本人の同意があるときだけ。参考画像は依頼者が権利を持つものだけ。

### 2. 脚本とコマ割りを書いて、先に見せる（画像はまだ作らない）
ひな形を作業フォルダに `spec.py` としてコピーして書き換える。書き方は `templates/spec-pages-example.py` の冒頭コメントのとおり。要点：
- 行は上から、**1行のコマは右から左**（日本の読み順）。ページ内側は幅600px。高さの目安：3段なら各273、2段なら各420、4コマは各400。
- 1ページ3〜4コマ。大事な場面は横いっぱいの大きいコマ。
- **各コマに `cast`（出る人物）と、必要なら `state`（場面の状態）を書く** ← 一番大事（下の「教訓」）
- 吹き出しは `pos`（tl/tr/bl/br）、`style`（say=しっぽ付き／think=点線／off=画面外の声／narr=ナレーション／shout=ギザギザ）。`lines` は縦の1列ずつ・右の列から読む。1列12文字まで、1つの吹き出しは3列まで。
- 絵の指示文（prompt）は英語で、吹き出しを置く側に「空きを作る」と書く（gen.py が自動で足す）。
- 印刷用の用紙は `PAPER = "A4"`（既定）か `"Letter"`。

**書いたら、画像を1枚も作る前に、脚本を会話に出す**：タイトル、登場人物（見た目を一言）、コマごとに「どんな絵か」と「セリフ（誰が何を言うか）」、最後に置くもの。あわせて、作る画像の枚数（設定画＋コマ）と枠の消費の目安を一言添えて、「この脚本で絵を作ってよいか」を聞く。直しが来たら spec.py を直して見せ直す。OK が出るまで手順3に進まない（画像は枠を使うので、話が固まってから描く）。ファイルを書けない環境でも、脚本は会話に出して確認を取る。

### 3. キャラ設定画を作る（全員分・脇役も）
**最初の1枚の前に（初回だけ）**：`command -v codex` と `codex login status` で、Codex CLI が入っていて ChatGPT アカウントでログイン済みかを見る。足りなければ入れ方（`npm i -g @openai/codex` → `codex login`）を伝えて止まる。勝手にインストールしない。脚本づくり（手順1〜2）はこの確認なしで進めてよい。

繰り返し出る人物は**脇役（客・家族など）も含めて全員**、正面全身＋表情3つの設定画を先に作る。2〜3人ずつ1枚にまとめてよい。
```bash
${CLAUDE_PLUGIN_ROOT}/skills/manga-maker/scripts/imagegen.sh -o charsheet.png -a landscape "Character reference sheet ... white background, no text, no labels. Character 1: ... Character 2: ..."
```
目で見て確認してから次へ。`CHARACTERS` に `sheet`（ファイル名）と `desc`（英語の見た目の説明）を書く。

### 4. コマを生成する
枚数と枠の消費を一言伝えてから流す（1枚≒5時間枠の約1%。8ページ27コマで約20%。プランで変わる）。
```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/manga-maker/scripts/gen.py spec.py          # 無いコマだけ
DRY=1 python3 ${CLAUDE_PLUGIN_ROOT}/skills/manga-maker/scripts/gen.py spec.py    # 指示文だけ表示（確認用）
```
10コマ以上はバックグラウンドで流す（4枚並列で27コマ約9分）。Bash の timeout は長めに（600000）。

### 5. 検品（ここを飛ばさない）
```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/manga-maker/scripts/compose.py spec.py --review   # review.png（コマID付きの一覧）
```
全コマを目で見て、次をチェックする。
1. **話のつじつま**：まだ起きていないもの（注文前の料理・開店前の客）、いないはずの人物、前後のコマと違う持ち物
2. **人物**：顔・髪・服が設定画と同じか。脇役が別人になっていないか
3. **破綻**：指・手・顔、絵の中に勝手に入った文字
4. 吹き出しの空き（後で dx/dy でずらせるので軽め）

ダメなコマは `state` や `cast` を直して、そのコマだけ作り直す（他のコマには触れない）。
```bash
ONLY=2c,4a python3 ${CLAUDE_PLUGIN_ROOT}/skills/manga-maker/scripts/gen.py spec.py
```
細部だけ直したいときは編集：`${CLAUDE_PLUGIN_ROOT}/skills/manga-maker/scripts/imagegen.sh -o panels/2c-v2.png -e -r panels/2c.png -r <設定画> "Edit: ..."` → 良ければ `panels/2c.png` に置き換え。

### 6. ページに組んで出す
```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/manga-maker/scripts/compose.py spec.py   # pages/pageN.png・manga.pdf・contact.png
```
ページ画像を目で見て、吹き出しが顔や大事な物を隠していたら `dx`/`dy`/`small` で直して組み直す（数十秒）。完成したら PDF と一覧（4コマなら pages/page1.png）の場所を伝え（ファイルを見せる道具があれば見せる）、所要時間・画像枚数・枠の消費を添える。SNS への投稿・公開はしない（依頼者が自分で行う）。

### 7. モーションコミック（指定されたときだけ）
「動く漫画」「モーションコミック」「TikTok用に動画で」と言われたら、手順6のあとに続ける。追加費用0円。動画の書き出しには Python の playwright が要る（`pip install playwright`。ブラウザは手元の Chrome を使う）。
- 各コマに `"motion"` を書く（書かなければ「ゆっくり寄る＋吹き出しが順にポンと出る」）。書き方は `scripts/motion.py` の冒頭。目安：
  - 状況説明のコマ → `cam: zoom_in`、横に広い場面 → `pan_left`/`pan_right`
  - 叫び・驚き → `fx: ["shake", "flash", "pulse"]`（叫びの吹き出しが出た瞬間に揺れる）
  - 焦り → `drops`（汗が落ちる）、うれしい・オチ → `sparkles`＋`fx: ["bob"]`、締め → `zoom_out`
  - 吹き出しの出る順・秒は `"at"` で調整（1つ0.9秒あれば読める）
- **瞬き・口パク（キャラが少しだけ動く）**：頼まれたとき、または「キャラも少し動かしたい」と言われたときだけ。アニメにはせず、エフェクトとしての小さな動きにとどめる（瞬きは0.13秒、口パクはセリフが出ている間だけ）。
  1. どのコマに付けるかを決め、**使う枚数（1コマの瞬き＝1枚、口パク＝1枚。作り直し込みの最大枚数）と今の枠を見せて OK をもらう**。目安：顔が大きく映っているコマ・セリフを言っているコマに1〜3枚。目が閉じている・顔が小さいコマには付けない
  2. 元のコマを編集して作る（新しく描かない）。瞬き＝目だけ閉じた版、口パク＝口だけ開け閉めを逆にした版（口を開けている絵なら閉じた版）：
     ```bash
     ${CLAUDE_PLUGIN_ROOT}/skills/manga-maker/scripts/imagegen.sh -o panels/k1_blink.png -r panels/k1.png -e "Change ONLY the character's eyes: draw both eyes CLOSED (simple curved lines, like a blink). Keep everything else pixel-identical: same composition, framing, pose, position and size. Do not move, zoom, or redraw anything else."
     ```
  3. motion に `"blink": "panels/k1_blink.png"`／`"mouth": "panels/k3_mouth.png"` を足す（秒は `blink_at`・`talk` で変えられる。書き方は `scripts/motion.py` の冒頭）
  4. `motion.py` を動かすと、元の絵と違う所（顔）だけを元の絵に重ねた版を `panels/.face/` に作り、範囲を表示する。**`panels/.face/*-check.png`（左＝元・右＝重ねた版）を必ず目で見て**、顔の位置がずれていない・目や口以外が変わっていないことを確かめる。「顔以外も大きく変わっています」と出たら、その1枚だけ作り直す（枠を使うので、作り直しも最初に見せた枚数の中で）
  5. `--frame` で瞬きの瞬間（例：コマの開始＋0.85秒）を切り出して確認する
```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/manga-maker/scripts/motion.py spec.py                    # motion.html（スクロールで1コマずつ動き出す Web 版。タップで再生し直し）
python3 ${CLAUDE_PLUGIN_ROOT}/skills/manga-maker/scripts/motion.py spec.py --video --frame 3.0  # その秒の画面だけ frame.png（確認用）
python3 ${CLAUDE_PLUGIN_ROOT}/skills/manga-maker/scripts/motion.py spec.py --video            # motion.mp4（縦1080x1920・30fps。4コマで約18秒・書き出し約1.5分）
```
- 確認は `--frame` で数か所、書き出し後は ffmpeg で数か所切り出して目視する。
- **音（BGM・環境音・効果音）**：spec.py に `AUDIO = {"bgm": "music/bgm.mp3", "bgm_vol": 0.18, "amb_vol": 0.35}` を書くと、`--video` の最後に自動で音が入る（無音版は `motion-silent.mp4` に残る）。各コマの motion に `"amb": "city"`（環境音。同じ名前のコマはつながる）と `"sfx": [["train", 0.0], ["sounds/door.wav", 0.3, 0.5]]`（[音, コマ内の秒, 大きさ]）。吹き出し＝ポン・キラッ＝チャイム・汗＝ポタッ・叫び＝ドンは自動。書き方と音の一覧は `scripts/sound.py` の冒頭。
  - 音だけ直すときは `python3 ${CLAUDE_PLUGIN_ROOT}/skills/manga-maker/scripts/sound.py spec.py`（約4秒。絵の書き出しはやり直さない）
  - 環境音（city/subway/wind/calm/crowd）と効果音（pop/chime/whoosh/rumble/train/drip/step）は ffmpeg の合成音＝「それっぽいノイズ」。初回に `~/.cache/manga-maker/synth/` に作る。
  - BGM は同梱していない。依頼者が権利を持つ曲（自作・購入・利用条件を確認したフリー素材）のファイルを指定してもらう。ネットから勝手にダウンロードしない。BGM が無ければ `"bgm": None` で効果音と環境音だけにする。
  - 確認は区間ごとの音量（ffmpeg の volumedetect）で：無音・音割れ（max 0dB）が無いか、環境音が BGM に埋もれていないか
- **絵そのものを動かしたいコマ**（人物が実際に叫ぶ・振り向く）は、依頼者が使っている AI 動画サービスでそのコマの絵から3〜5秒の動画を作ってもらい、`"clip": "panels/k3.mp4"` を指定すると絵の代わりにその動画が入る。お金がかかるサービスを勝手に使わない。

## 教訓（試作で分かったこと）
- **一番崩れるのは顔より「話のつじつま」**。毎コマに全員の設定画を渡すと、AI は出番のない人物（開店前の客）や、まだ無い物（注文前の料理）を描き足す。→ `cast` で出る人物の設定画だけ渡し、`state` に「料理はまだ無い」「客はいない」と書く。8ページ27コマで7コマがこれで崩れ、指示を足した作り直しで全部直った。
- **場所も崩れる**：感情の大きいアップのコマ（驚き・パニック）ほど、AI が背景を勝手に屋外・公園などに変える。前後のコマと同じ場所なら `state` に「同じ車内」「同じホームのベンチ」と場所を必ず書く（4ページ16コマ中2コマ）。
- 英字（Express など）は縦書きの中で横に寝て入る。漫画の慣習どおりで読めるが、短い英字なら `!!` と同じく縦中横にしてもよい。
- 設定画に入れていない脇役は、コマごとに別人になる → 脇役も最初に設定画を作る。
- 料理・商品など「物」も指定しないと別物になる（生姜焼きが焼き魚に）→ 大事な物は prompt と state で毎回名指しする。
- 文字は絵に描かせない（ABSOLUTELY NO TEXT）。吹き出し・効果音・看板の文字は全部 HTML で重ねる。
- 4コマの元絵には枠線が付いてくることがあり、組むと二重線になる。気になるときは prompt に "no panel border, full-bleed illustration" を足す。
- モーションコミックは「絵は止まったまま、カメラ・吹き出し・効果が動く」形。4コマ程度ならこれで十分に動いて見える。
- 縦書きの吹き出しで数字・記号を使うときは全角（１８％・＄１０）。半角は横倒しになる。「〜」は縦書きでも横向きのまま出るので「から」と書く。
- 「吹き出しを置く空きを作る」と頼むと、絵の中に空っぽの吹き出しを描くことがある → そのコマの state に「Do NOT draw any speech balloons or empty bubbles」と書いて作り直す。
- 白黒（少年漫画・スクリーントーン）も、ネコ・ロボットなど人間以外のキャラも、設定画を作れば4コマを通して同じ見た目にそろう。
- 目安：4コマ約8分・画像6枚／4ページ約10分・画像19枚／8ページ約15分・画像35枚（作り直し込み）。追加費用0円。

## 制約
- ChatGPT プランの枠：5時間枠と週枠がある。大作（20ページ超）は何回かに分けて作る。枠切れのとき、お金のかかる経路（OpenAI API・有料の画像サービス）へ勝手に切り替えない。
- 利用枠の記録は `~/.local/state/manga-maker/imagegen-ledger.jsonl`。「あと何枚作れる？」は `python3 ${CLAUDE_PLUGIN_ROOT}/skills/manga-maker/scripts/imagegen_usage.py status`（Codex を呼ばないので枠を使わない）。
- 吹き出しのしっぽは下向き（下の吹き出しは上向き）だけ。誰の声かは置き場所で示す。
- ページの書き出しは macOS（ヒラギノ書体・Chrome）を前提にしている。Chrome の場所が違うときは環境変数 `MANGA_CHROME` に書く。
