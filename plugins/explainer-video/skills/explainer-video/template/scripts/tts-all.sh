#!/usr/bin/env bash
# 全話の音声を順に作る。検証で止まった話は、最後にもう一度だけ作り直す。
# 1日の上限に達したら、そこから先は失敗として残る（翌日に再実行すれば、できていない話だけ作る）。
#   scripts/tts-all.sh ep01 ep02 ...
#   scripts/tts-all.sh --dry-run ep01   # 動作確認用（API を呼ばず仮の音で作る）
set -o pipefail
cd "$(dirname "$0")/.."
flags=(); eps=()
for a in "$@"; do [[ $a == --* ]] && flags+=("$a") || eps+=("$a"); done
run() { node scripts/tts.mjs "$1" "${flags[@]}" 2>&1 | grep -vE "^\s+at |Node.js|無音一覧"; }
retry=()
for ep in "${eps[@]}"; do
  echo "=== $ep"
  run "$ep" || retry+=("$ep")
done
failed=()
for ep in "${retry[@]}"; do
  echo "=== $ep（作り直し）"
  run "$ep" || failed+=("$ep")
done
echo "=== 完了（失敗: ${failed[*]:-なし}）"
[ ${#failed[@]} -eq 0 ]
