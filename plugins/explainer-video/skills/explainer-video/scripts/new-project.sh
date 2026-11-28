#!/usr/bin/env bash
# 解説動画プロジェクトをひな形から作る: bash new-project.sh <作成先ディレクトリ>
# 必要なもの: Node.js 20.11 以上（npm 付き）・ffmpeg/ffprobe。足りなければ案内して止まる（勝手に入れない）。
set -euo pipefail
dest="${1:?usage: new-project.sh <dest-dir>}"
here="$(cd "$(dirname "$0")/.." && pwd)"

missing=()
command -v node >/dev/null || missing+=("Node.js 20.11 以上（https://nodejs.org）")
command -v npm >/dev/null || missing+=("npm（Node.js に付属）")
command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null || missing+=("ffmpeg / ffprobe（https://ffmpeg.org/download.html）")
if command -v node >/dev/null && ! node -e 'const [a,b]=process.versions.node.split(".").map(Number);process.exit(a>20||(a===20&&b>=11)?0:1)'; then
  missing+=("Node.js 20.11 以上（今は $(node -v)）")
fi
if [ ${#missing[@]} -gt 0 ]; then
  echo "先に次を入れてください：" >&2
  printf '  - %s\n' "${missing[@]}" >&2
  exit 2
fi

if [ -e "$dest" ] && [ -n "$(ls -A "$dest" 2>/dev/null)" ]; then echo "作成先が空ではありません: $dest" >&2; exit 1; fi
mkdir -p "$dest"
cp -R "$here/template/." "$dest/"
chmod +x "$dest"/scripts/*.sh
(cd "$dest" && npm ci --no-audit --no-fund >/dev/null && npx tsc --noEmit -p . && echo "OK: $dest を作成しました（npx remotion studio で確認）")
