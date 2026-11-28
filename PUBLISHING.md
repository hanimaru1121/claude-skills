# スキルを公開する手順（毎回これに従う）

自作スキルを1つ（またはセット1つ）ずつ、このリポジトリにプラグインとして足していく。最初の1本（manga-maker）で固めた手順。

## 守ること
- 元のスキル（自分の環境にある本物）は触らない。公開用には**ファイルを1つずつコピー**して、この中で直す。設定フォルダごとコピーしない。
- push・リポジトリの公開・外からのプルリクエストの取り込みは、オーナーが「はい」と言ってから。プルリクエストは中身を全部読んでから取り込む。
- 個人の名前・メール・店やブランドの名前・アカウント・自分のパソコンの中の場所（ホームフォルダのパス）・使っている有料サービスの名前は出さない。

## 進め方
- 1スキル（またはセット）＝1セッション。このフォルダで1つずつ進め、同時に2つ動かさない。
- 部品（スキルが呼ぶ道具や小さなスキル）は単体で出さず、使うスキルに同梱する。
- 公開の順番や内部の方針は、このフォルダの `CLAUDE.local.md` にある（公開しないファイル・.gitignore 済み）。セッションの最初に読む。

## 1. 置き場所を作る
```
plugins/<プラグイン名>/
  .claude-plugin/plugin.json      ← name・version・description・author・license
  skills/<スキル名>/SKILL.md       ← と、スキルが使うスクリプト・ひな形
  evals/<ケース名>/prompt.md, graders/*.md
```
- `.claude-plugin/marketplace.json` の `plugins` に1件足す（`name` は plugin.json と同じ、`source` は `./plugins/<名前>`）。
- プラグイン名は `claude-` や `anthropic-` で始めない。

## 2. 複製して一般化する
- 元のスキルが呼んでいる道具（スクリプト・別スキル）を洗い出し、要るものだけ同梱する。個人の記録（台帳・ログ）は入れない。
- 道具のパスは SKILL.md では `${CLAUDE_PLUGIN_ROOT}/skills/<スキル名>/scripts/...`、スクリプトの中では「自分のファイルからの相対パス」にする。
- 書き出す記録やキャッシュはプラグインの中に置かない（更新で消える）。`~/.local/state/<名前>/`・`~/.cache/<名前>/` に。
- 自分専用の道具（ほかのスキル・有料サービス・決まった Chrome など）の名前は、一般的な言い方に置き換える。
- 前提（OS・必要なコマンド）は README に書き、スキルは足りないときに案内して止まる（勝手に入れない）。
- ダミーの入力で、スクリプトが最後まで動くことを確かめる（画像などお金や枠を使う部分は DRY で）。

## 3. README
日本語が主、英語の短い要約。できること／前提条件／入れ方（`/plugin marketplace add hanimaru1121/claude-skills` → `/plugin install <名前>@hanimaru-skills`）／使い方の例／気をつけること。

## 4. テスト（plugin eval）
- 最低3つ：①起動すべき言い方で起動する（`tool_used` Skill）②似ているが別の依頼では起動しない（`min: 0, max: 0`）③大事な手順を守る（`llm` で条件を文章に）。
- テスト中の claude はまっさら（CLAUDE.md・個人の MCP・ほかのスキル無し）。`allowed_tools` は読むだけ（Read, Glob, Grep, Skill）にしておけば、書き込み・実行・お金のかかる処理は起きない。
- 流し方（プラグインのフォルダで）：
  ```bash
  claude plugin eval . --ablation none --trust-plugin --no-publish -j 3 --max-cost-usd 3
  ```
- **壊して確かめる**：スクラッチにプラグインごとコピーし、守らせたいルールや起動の説明を消して流す。落ちれば、そのテストは効いている。落ちなければ、テストかルールのどちらかが効いていない（理由を書き残す）。
- 落ちたら先に答えの中身（`evals/results/<日時>/aggregate-result.json` の evidence）を読み、テストとスキルのどちらが悪いか確かめてから直す。
- `evals/results/` は .gitignore 済み（公開しない）。

## 5. 安全検査（0件になるまで直す）
```bash
./check-public.sh
```
中身：gitleaks（鍵・トークン）／個人の言葉の一覧（**リポジトリの外に置いた公開しない別ファイル**。場所は check-public.sh の `DENY`。新しい店名・アカウントが増えたらそこに足す）／メール・電話・ホームのパス／ネットから取ってきて実行する処理／大きいファイル・バイナリ。
- 初回だけ：`brew install gitleaks`
- 画像や音のファイルを足すときは、メタデータ（撮影場所・作者名）も消してから。

## 6. GitHub 側（初回だけ・済んでいれば飛ばす）
- Settings → Emails：「Keep my email addresses private」と「Block command line pushes that expose my email」をオン。
- このリポジトリの git だけ、コミットのメールを noreply にする：
  `git config user.email "<ID>+hanimaru1121@users.noreply.github.com"`（`git config user.email` で確認）
- push 用のトークンは fine-grained で、**このリポジトリだけ**・Contents: Read and write・期限つき。

## 7. 出す
1. 出すファイルの一覧（`git status` / `git ls-files`）、検査結果、テスト結果を1画面にまとめてオーナーに見せる。
2. 「はい」のあとで：コミット → （初回は public リポジトリを作成）→ push。
3. 版を上げるとき：plugin.json と marketplace.json の `version` を上げる（上げないと、入れた人に更新が届かない）。
4. 公開後、別の環境で `/plugin marketplace add` → `/plugin install` して、起動することを確かめる（普段の設定を汚さないなら `CLAUDE_CONFIG_DIR=<一時フォルダ>` をつけて試す）。
5. 紹介記事の素材（作ったきっかけ・頼み方の例と出てきたもの・できあがりの実物・裏話・入れ方）をまとめる。記事は別の場所で、スキルごとに1本のシリーズとして書く。
6. 次のスキルへ。

## 記録
| 日付 | プラグイン | 版 | テスト | 壊して確かめた結果 |
|---|---|---|---|---|
| 2026-11-27 | manga-maker | 1.0.0 | 3ケース合格 | 「脚本を先に見せる」を消す→script-first が落ちた／説明文から起動の言い方と除外を消す→「1枚絵の依頼」で誤起動して落ちた。「漫画の依頼で起動」は名前だけでも起動するため壊しても合格のまま（見張りとして残す） |
| 2026-11-28 | manga-maker | 1.0.1 | 枠の目安の計算だけ直した（台帳の実データと偽の記録で確認） | — |
