# 詰まった点と対処（契約ページの解説シリーズを作ったときの記録）

## Gemini TTS のキー
- 呼び出し：`POST https://generativelanguage.googleapis.com/v1beta/interactions`、ヘッダ `x-goog-api-key`。返り値は base64 wav（24kHz）。scripts/tts.mjs が処理済み
- キーは `~/.config/gemini/api_key`（chmod 600）。**値をチャット・ログに出さない**
- キーが無いとき：AI Studio のブラウザ画面でのプロジェクト作成は「suspicious」で拒否されたことがある。gcloud CLI で
  `gcloud projects create` → `gcloud services enable generativelanguage.googleapis.com` → `gcloud services api-keys create --api-target=service=generativelanguage.googleapis.com` → `get-key-string` を**直接ファイルに書き出す**、で通った
- 課金を紐付けないプロジェクトのキー＝無料枠。AI Studio の有料利用は前払い制（$5以上購入まで HTTP 402）
- 別の用途で取ってある gcloud の ADC（アプリケーションのデフォルト認証）は generative-language のスコープが無いことが多い。取り直すと他のスコープが消えるので、キー方式を使う

## 無料枠
- TTS は**モデルごと・プロジェクトごとに1日10回ほど**（flash-tts と flash-lite-tts は別枠。数は変わることがある）。リセットは太平洋時間の0時
- 1話を1回で作る `mode: "episode"`（文の間に `<long pause>` を入れて生成し、無音で切り分ける）で枠を節約
- 1日の上限エラーは再試行しない（tts.mjs は 429 の一時エラーだけ再試行）

## 切り分けと照合
- Leda（flash-tts）は長い間が約2秒で切りやすい。lite や Gacrux は1秒弱で読点（0.4秒）と紛れやすい
- 切り分け：1秒以上の間がちょうど「文の数−1」ならそれで、合わなければ文字数比の動的計画法。0.25秒未満の途切れ（息つぎ）はつなぐ
- **照合は文字起こし**（verify.mjs）。「各文の開始時刻を答えさせる」方式は数秒ずれる・「1分8秒」を108と答える・文を見落とすので廃止
- TTS は**文を丸ごと読み飛ばす**ことがある（第1話で12文目が消えた）→ 照合で検出して作り直し
- 文字起こし用のモデルは混雑（503）・上限（429）が多いので順に切り替える。gemini-2.5-flash は新規ユーザー不可（404）
- 照合の正規化（verify.mjs の `READINGS`）に案件固有の読み（英字の略語→カタカナの読み など）を足すと誤判定が減る

## 見た目
- 日本語の折り返しは `JA_WRAP`（`wordBreak: auto-phrase` + `textWrap: balance`）と `lang="ja"` をセットで
- 大きい数字のはみ出し、計算式の折り返し、移動アイコンの重なり、見出しの2行割れ → すべて stills.mjs の一覧画像で見つけた。音声を作る前に全話分を確認する
- 案内役の吹き出しは左436pxから。案内役なしなら左36pxで横幅いっぱい

## 内容
- 口調：初対面の相手になれなれしい口調は不自然と指摘 → 丁寧でやわらかい口調に
- 複数の店・ブランドを持つ依頼元で片方だけを謳うと違和感 → 並べて紹介
- 規制が絡む内容（人材募集・契約・料金など）は、動画を作れても配れないことがある。配る前に公開前チェック
