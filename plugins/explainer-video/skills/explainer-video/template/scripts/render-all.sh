#!/usr/bin/env bash
# 書き出す: scripts/render-all.sh [ep01 intro ...]（省略時は src/episodes にある全部）
set -o pipefail
cd "$(dirname "$0")/.."
eps=("$@"); [ ${#eps[@]} -eq 0 ] && eps=($(ls src/episodes))
for ep in "${eps[@]}"; do
  if [[ $ep == ep* ]]; then id="Ep${ep#ep}"; else id="$(tr "[:lower:]" "[:upper:]" <<< "${ep:0:1}")${ep:1}"; fi
  echo "=== $ep"
  npx remotion render "$id" "out/final/$ep.mp4" 2>&1 | grep -E "rror|out/final" || true
done
echo "=== 完了"
