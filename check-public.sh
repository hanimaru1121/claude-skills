#!/bin/bash
# 公開前の安全検査（PUBLISHING.md の手順5）。0件なら exit 0。
#   ./check-public.sh [言葉リスト]   既定の言葉リスト: ~/.claude/private/public-denylist.txt（公開しない）
set -uo pipefail
cd "$(dirname "$0")"
DENY=${1:-$HOME/.claude/private/public-denylist.txt}
fail=0
files=$(git ls-files --cached --others --exclude-standard | grep -v '^check-public.sh$')

echo "== 1. gitleaks（鍵・トークン）"
gitleaks dir . --no-banner --redact -v || fail=1
if git rev-parse HEAD >/dev/null 2>&1; then gitleaks git . --no-banner --redact -v || fail=1; fi

echo "== 2. 個人の言葉（$DENY）"
if [[ -f $DENY ]]; then
  pat=$(grep -v '^#' "$DENY" | grep -v '^$' | paste -sd'|' -)
  hits=$(echo "$files" | xargs grep -n -I -i -E "$pat" 2>/dev/null)
  # 画像などバイナリは、中に埋まった文字列（6文字以上）だけを見る（圧縮データの偶然の一致を拾わない）
  for b in $(echo "$files" | xargs grep -L -I '' 2>/dev/null); do
    s=$(strings -n 6 "$b" | grep -i -E "$pat")
    [[ -n $s ]] && hits+=$'\n'"$b: $s"
  done
  [[ -n $hits ]] && { echo "$hits"; fail=1; } || echo "0件"
else
  echo "言葉リストが無い: $DENY"; fail=1
fi

echo "== 3. メールアドレス・電話番号・ホームのパス"
hits=$(echo "$files" | xargs grep -n -I -E '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|(\+?1[ -.])?\(?[0-9]{3}\)?[ -.][0-9]{3}[ -.][0-9]{4}|0[0-9]{1,3}-[0-9]{2,4}-[0-9]{4}|/Users/|/home/[a-z]' 2>/dev/null \
       | grep -v -E 'noreply@anthropic\.com|users\.noreply\.github\.com' \
       | grep -v -E 'example@example\.com|info@your-domain\.com|hero@[12]x\.webp|03-1234-5678|090-1234-5678|\(555\) 123-4567|000-0000-0000')  # 書式の説明に使うダミー
[[ -n $hits ]] && { echo "$hits"; fail=1; } || echo "0件"

echo "== 4. ネットから取ってきて実行する処理"
hits=$(echo "$files" | xargs grep -n -I -E '(curl|wget)[^|]*\|[[:space:]]*(ba|z)?sh|urllib\.request|requests\.(get|post)|https?://[^ ]+\.(sh|py)\b|pip3? install|npm i(nstall)? |brew install|eval[[:space:]]*\$\(' 2>/dev/null \
       | grep -v -E '^(README\.md|PUBLISHING\.md|plugins/[^/]+/skills/[^/]+/SKILL\.md):|scripts/imagegen\.sh:.*(npm i -g @openai/codex|前提)' \
       | grep -v -E '^plugins/lp-parts-scout/skills/lp-parts-scout/scripts/(fetch_refs|seo_check)\.py:[0-9]+:.*urllib\.request|^plugins/lp-parts-scout/skills/lp-parts-scout/scripts/(fetch_refs|ui_diff)\.py:[0-9]+:.*pip install')  # 画像・HTML を取ってくるだけ（実行しない）／足りないときの案内文
[[ -n $hits ]] && { echo "$hits"; fail=1; } || echo "0件（説明文の中の入れ方の案内は対象外）"

echo "== 5. 大きいファイル・バイナリ"
echo "$files" | while read -r f; do s=$(wc -c <"$f"); (( s > 1000000 )) && echo "大きい: $f ($s bytes)"; done
echo "$files" | xargs file | grep -v -E 'text|JSON|empty' || echo "テキスト以外なし"

(( fail == 0 )) && echo "結果: 0件（公開してよい状態）" || echo "結果: 要対応あり"
exit $fail
