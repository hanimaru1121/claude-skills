#!/bin/zsh
# imagegen.sh — ChatGPT プラン（Plus など）の枠で gpt-image を回す（Codex CLI の built-in image_gen 経由・API課金なし）
# 前提: Codex CLI（npm i -g @openai/codex）に ChatGPT アカウントでログイン済み（codex login）。macOS（zsh・sips を使う）
# 使い方:
#   imagegen.sh -o out.png [-a 比率] [-c] [-n 枚数] [-r 参考画像]... [-e] "プロンプト"
#   -a  square(1:1) | landscape(3:2) | portrait(2:3) | wide(16:9) | story(9:16) | feed(4:5) | auto（既定）
#   -c  生成結果の比率が -a とずれていたら中央で切り抜いて合わせる（既定は切らずに警告だけ）
#   -r  参考画像（スタイル・構図・人物の参照）。複数可
#   -e  編集モード（-r の1枚目を元画像として、プロンプトの指示どおりに直す）
# 出力: 保存したファイルの絶対パスと寸法を1行ずつ。既存ファイルは上書きせず -v2, -v3 … を付ける。
set -euo pipefail

out="" aspect="auto" n=1 edit=0 crop=0
refs=()
while getopts "o:a:n:r:ec" opt; do
  case $opt in
    o) out=$OPTARG ;;
    a) aspect=$OPTARG ;;
    n) n=$OPTARG ;;
    r) refs+=("$OPTARG") ;;
    e) edit=1 ;;
    c) crop=1 ;;
    *) echo "usage: imagegen.sh -o out.png [-a ratio] [-c] [-n N] [-r ref]... [-e] \"prompt\"" >&2; exit 2 ;;
  esac
done
shift $((OPTIND - 1))
prompt=${1:-}
[[ -z $out || -z $prompt ]] && { echo "error: -o と prompt は必須" >&2; exit 2; }
(( edit == 1 && ${#refs} == 0 )) && { echo "error: -e には -r で元画像が必要" >&2; exit 2; }
command -v codex >/dev/null || { echo "error: codex が無い（npm i -g @openai/codex）" >&2; exit 1; }
for r in "${refs[@]}"; do [[ -s $r ]] || { echo "error: 参考画像が無い: $r" >&2; exit 2; }; done

case $aspect in
  square)    rw=1;  rh=1;  size=1024x1024; desc="square 1:1" ;;
  landscape) rw=3;  rh=2;  size=1536x1024; desc="horizontal 3:2 landscape" ;;
  portrait)  rw=2;  rh=3;  size=1024x1536; desc="vertical 2:3 portrait" ;;
  wide)      rw=16; rh=9;  size=2048x1152; desc="horizontal 16:9 widescreen" ;;
  story)     rw=9;  rh=16; size=1152x2048; desc="vertical 9:16 full-screen phone format" ;;
  feed)      rw=4;  rh=5;  size=1024x1280; desc="vertical 4:5 portrait" ;;
  auto)      rw=0;  rh=0;  size=auto;      desc="" ;;
  *) echo "error: -a は square|landscape|portrait|wide|story|feed|auto" >&2; exit 2 ;;
esac

out=${out:A}
outdir=${out:h}; base=${out:t:r}; ext=${out:e}; [[ -z $ext ]] && ext=png
mkdir -p "$outdir"

# 保存先の候補（上書き回避）
targets=()
for ((i = 1; i <= n; i++)); do
  stem=$base; (( n > 1 )) && stem="$base-$i"
  cand="$outdir/$stem.$ext"; v=2
  while [[ -e $cand ]] || (( ${targets[(Ie)$cand]} )); do cand="$outdir/$stem-v$v.$ext"; ((v++)); done
  targets+=("$cand")
done

ref_args=()
for r in "${refs[@]}"; do ref_args+=(-i "${r:A}"); done

if (( edit == 1 )); then
  mode_note="EDIT the first attached image according to the instructions below. Preserve everything not mentioned. Other attached images (if any) are references."
elif (( ${#refs} > 0 )); then
  mode_note="GENERATE a new image. The attached image(s) are references for style/composition/subject only."
else
  mode_note="GENERATE a new image."
fi

# 比率は tool の size 指定が効かないことがあるので、プロンプト本文にも入れる
full_prompt=$prompt
[[ -n $desc ]] && full_prompt="$prompt

Image format: $desc composition."

instr="Use the \$imagegen skill in built-in image_gen tool mode (never the CLI/API fallback).
$mode_note
Produce exactly $n image(s). Pass the prompt below to image_gen VERBATIM — do not rewrite, translate, shorten or embellish it.
Size: $size (set it via the tool's size option if it has one). Do NOT crop, resize, pad or otherwise post-process the result.
After generating, copy each raw generated file unchanged (cp) to these paths, in order:
$(printf '%s\n' "${targets[@]}")
Then reply with only the saved absolute paths, one per line.

PROMPT:
$full_prompt"

log=$(mktemp -t imagegen)
# OPENAI_API_KEY を外して、必ず ChatGPT プランの枠で動かす（API従量課金に落ちない）
# -i は複数値を取るので、プロンプトの前に -- を置く
# stdin を閉じる（開いたままだと codex が入力待ちで固まる）
# --ephemeral を付けない: セッション記録（rollout）に残る利用枠を読むため。読んだら、この実行で作られた記録1件だけを消す
if ! env -u OPENAI_API_KEY codex exec --skip-git-repo-check --json -s workspace-write \
     -C "$outdir" "${ref_args[@]}" -- "$instr" >"$log" 2>&1 </dev/null; then
  echo "error: codex exec failed — log: $log" >&2; tail -20 "$log" >&2; exit 1
fi

ok=0
for t in "${targets[@]}"; do
  [[ -s $t ]] || { echo "missing: $t" >&2; continue; }
  w=$(sips -g pixelWidth "$t" | awk '/pixelWidth/{print $2}')
  h=$(sips -g pixelHeight "$t" | awk '/pixelHeight/{print $2}')
  note=""
  if (( rw > 0 )); then
    # 比率のずれ（3%超）を検出
    off=$(( (w * rh - h * rw) * 100 / (h * rw) )); (( off < 0 )) && off=$(( -off ))
    if (( off > 3 )); then
      if (( crop == 1 )); then
        if (( w * rh > h * rw )); then nw=$(( h * rw / rh )); nh=$h; else nw=$w; nh=$(( w * rh / rw )); fi
        sips --cropToHeightWidth $nh $nw "$t" >/dev/null
        note="  cropped from ${w}x${h}"; w=$nw; h=$nh
      else
        note="  WARNING: ratio is not $aspect (use -c to center-crop)"
      fi
    fi
  fi
  echo "$t  (${w}x${h})$note"; ok=$((ok + 1))
done
(( ok == 0 )) && { echo "error: 画像が保存されなかった — log: $log" >&2; tail -20 "$log" >&2; exit 1; }

# 利用枠の記録と表示（失敗しても生成結果には影響させない）
tid=$(grep -m1 -o '"thread_id":"[^"]*"' "$log" | cut -d'"' -f4 || true)
if [[ -n $tid ]]; then
  rollout=$(find ~/.codex/sessions -name "*$tid*.jsonl" 2>/dev/null | head -1)
  [[ -n $rollout ]] && python3 "${0:A:h}/imagegen_usage.py" record "$rollout" "$ok" || true
  [[ -n $rollout ]] && rm -f "$rollout"
fi
rm -f "$log"
osascript -e "display notification \"$ok 枚できました: ${targets[1]:t}\" with title \"画像生成 完了\"" 2>/dev/null || true
