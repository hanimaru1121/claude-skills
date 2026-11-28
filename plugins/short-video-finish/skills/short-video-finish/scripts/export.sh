#!/bin/bash
# SNS / 共有向けに書き出す。元ファイルは読むだけ（上書き・同名出力は拒否）。
# 色情報（ICC・フルレンジ）は rawvideo パイプで必ず落とす（TikTok の Web 版が ICC 付きの動画で読み込みを止めるため）。
#
# usage: export.sh <sns|share> <in> <out.mp4> [options]
#   --fit pad|blur|crop   9:16 に合わない素材の扱い（sns のみ。既定: 横長=blur / それ以外=pad）
#   --shrink N            1080x1920 の枠の中で全体を N% に縮小して中央に置く（UI よけ。90/80/70）
#   --shrink-y PX         縮小時に下へずらす量（既定 0。負で上へ）
#   --bg COLOR            pad/縮小の余白色（既定 black）
#   --mask x:y:w:h[:color]  元素材の座標で塗りつぶす（名前・録画インジケータ等。複数可）
#   --ss SEC --to SEC     切り出し
#   --fps N               出力fps（既定: 元の平均fpsを丸めて 24〜60 に収める）
#   --crf N               既定 sns=18 / share=25
#   --max-mb N            share の上限（既定 200。超えたら CRF を上げ、だめなら 720p に落とす）
#   --stereo              share でも音声をステレオ 128k に（既定は 96k モノラル＝話し声向け）
#   --vmaf                share で元との VMAF を測る（解像度・fps を変えていない時だけ意味がある）
#   --force               出力が既にあっても上書き
set -euo pipefail
PRESET=${1:?preset}; IN=${2:?in}; OUT=${3:?out}; shift 3
FIT=""; SHRINK=100; SHY=0; BG=black; MASKS=(); SS=""; TO=""; FPS=""; CRF=""; MAXMB=200; STEREO=0; VMAF=0; FORCE=0
while [ $# -gt 0 ]; do case "$1" in
  --fit) FIT=$2; shift 2;; --shrink) SHRINK=$2; shift 2;; --shrink-y) SHY=$2; shift 2;;
  --bg) BG=$2; shift 2;; --mask) MASKS+=("$2"); shift 2;; --ss) SS=$2; shift 2;; --to) TO=$2; shift 2;;
  --fps) FPS=$2; shift 2;; --crf) CRF=$2; shift 2;; --max-mb) MAXMB=$2; shift 2;;
  --stereo) STEREO=1; shift;; --vmaf) VMAF=1; shift;; --force) FORCE=1; shift;;
  *) echo "不明なオプション: $1"; exit 2;; esac; done

command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null || { echo "ffmpeg / ffprobe が無い。README の前提条件を見て入れてから、もう一度実行する"; exit 1; }
command -v python3 >/dev/null || { echo "python3 が無い"; exit 1; }
[ -f "$IN" ] || { echo "入力が無い: $IN"; exit 1; }
[ "$(cd "$(dirname "$IN")" && pwd)/$(basename "$IN")" != "$(mkdir -p "$(dirname "$OUT")" && cd "$(dirname "$OUT")" && pwd)/$(basename "$OUT")" ] || { echo "入力と出力が同じ。元ファイルは上書きしない"; exit 1; }
[ $FORCE = 1 ] || [ ! -e "$OUT" ] || { echo "出力が既にある: $OUT（--force で上書き）"; exit 1; }

read W H AFR HASA <<<"$(ffprobe -v error -show_streams -of json "$IN" | python3 -c '
import json,sys
d=json.load(sys.stdin)["streams"]; v=[s for s in d if s["codec_type"]=="video"][0]
w,h=v["width"],v["height"]
rot=[x.get("rotation",0) for x in v.get("side_data_list",[]) if "rotation" in x]
if rot and abs(int(rot[0]))%180==90: w,h=h,w
n,m=v.get("avg_frame_rate","0/1").split("/"); f=float(n)/float(m) if float(m) else 0
print(w,h,round(f,3),1 if any(s["codec_type"]=="audio" for s in d) else 0)')"
if [ -z "$FPS" ]; then FPS=$(python3 -c "f=$AFR; print(30 if f<=0 else (60 if f>60 else max(24,round(f))))"); fi
TRIM=(); [ -n "$SS" ] && TRIM+=(-ss "$SS"); [ -n "$TO" ] && TRIM+=(-to "$TO")

VF=""
for m in ${MASKS[@]+"${MASKS[@]}"}; do [ -z "$m" ] && continue
  IFS=: read mx my mw mh mc <<<"$m"; VF+="drawbox=x=$mx:y=$my:w=$mw:h=$mh:color=${mc:-black}:t=fill,"; done

if [ "$PRESET" = sns ]; then
  OW=1080; OH=1920; CRF=${CRF:-18}
  if [ -z "$FIT" ]; then FIT=$(python3 -c "print('blur' if $W>$H else 'pad')"); fi
  case $FIT in
    pad)  VF+="scale=$OW:$OH:force_original_aspect_ratio=decrease,pad=$OW:$OH:(ow-iw)/2:(oh-ih)/2:color=$BG,";;
    crop) VF+="scale=$OW:$OH:force_original_aspect_ratio=increase,crop=$OW:$OH,";;
    blur) VF+="split[a][b];[a]scale=$OW:$OH:force_original_aspect_ratio=increase,crop=$OW:$OH,boxblur=40:3,eq=brightness=-0.08[bg];[b]scale=$OW:$OH:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,";;
    *) echo "--fit は pad|blur|crop"; exit 2;;
  esac
  if [ "$SHRINK" != 100 ]; then
    VF+="scale=trunc($OW*$SHRINK/200)*2:-2,pad=$OW:$OH:(ow-iw)/2:(oh-ih)/2+$SHY:color=$BG,"
  fi
  AUD=(-c:a aac -b:a 192k -ar 48000)
elif [ "$PRESET" = share ]; then
  CRF=${CRF:-25}
  # 短辺が 1080 を超えるときだけ 1080 に落とす
  read OW OH <<<"$(python3 -c "
w,h=$W,$H; s=min(w,h)
if s>1080: r=1080/s; w,h=round(w*r/2)*2,round(h*r/2)*2
print(w-w%2,h-h%2)")"
  VF+="scale=$OW:$OH,"
  if [ $STEREO = 1 ]; then AUD=(-c:a aac -b:a 128k -ac 2); else AUD=(-c:a aac -b:a 96k -ac 1); fi
else echo "preset は sns|share"; exit 2; fi
VF+="fps=$FPS,scale=out_range=tv,format=yuv420p"

encode() { # $1=crf $2=追加のvf(縮小)
  local vf="$VF$2" ow=$3 oh=$4
  ffmpeg -nostdin -loglevel error ${TRIM[@]+"${TRIM[@]}"} -i "$IN" -filter_complex "[0:v]$vf[v]" -map "[v]" -f rawvideo -pix_fmt yuv420p - | \
  if [ "$HASA" = 1 ]; then
    ffmpeg -nostdin -y -loglevel error -f rawvideo -pix_fmt yuv420p -s ${ow}x${oh} -r $FPS -i - ${TRIM[@]+"${TRIM[@]}"} -i "$IN" -map 0:v -map 1:a:0 \
      -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
      -c:v libx264 -profile:v high -crf $1 -preset slow -pix_fmt yuv420p "${AUD[@]}" -shortest -movflags +faststart "$OUT"
  else
    ffmpeg -nostdin -y -loglevel error -f rawvideo -pix_fmt yuv420p -s ${ow}x${oh} -r $FPS -i - -map 0:v \
      -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
      -c:v libx264 -profile:v high -crf $1 -preset slow -pix_fmt yuv420p -movflags +faststart "$OUT"
  fi
}
mb() { python3 -c "import os;print(round(os.path.getsize('$OUT')/1e6,1))"; }

trap '[ $? -ne 0 ] && rm -f "$OUT" && echo "失敗したので途中の出力を消した"' EXIT
encode $CRF "" $OW $OH
if [ "$PRESET" = share ]; then
  while python3 -c "import sys;sys.exit(0 if $(mb)>$MAXMB else 1)" && [ $CRF -lt 31 ]; do
    CRF=$((CRF+2)); echo "  ${MAXMB}MB 超え($(mb)MB) → CRF $CRF で再書き出し"; encode $CRF "" $OW $OH; done
  if python3 -c "import sys;sys.exit(0 if $(mb)>$MAXMB else 1)"; then
    read OW OH <<<"$(python3 -c "w,h=$OW,$OH; r=720/min(w,h); print(round(w*r/2)*2,round(h*r/2)*2)")"
    echo "  まだ超え → ${OW}x${OH} に縮小"; encode $CRF ",scale=$OW:$OH" $OW $OH
  fi
fi
echo "出力: $OUT  ($(mb)MB, ${OW}x${OH}, ${FPS}fps, CRF $CRF, preset $PRESET${FIT:+, fit $FIT}$([ "$SHRINK" != 100 ] && echo ", shrink $SHRINK%"))"
if [ $VMAF = 1 ]; then
  ffmpeg -nostdin -loglevel error ${TRIM[@]+"${TRIM[@]}"} -i "$IN" -i "$OUT" -lavfi "[0:v]fps=$FPS,scale=$OW:$OH,setpts=PTS-STARTPTS[r];[1:v]setpts=PTS-STARTPTS[d];[d][r]libvmaf=n_subsample=5:n_threads=8:log_path=/dev/stdout:log_fmt=json" -f null - 2>/dev/null \
    | python3 -c "import json,sys;t=sys.stdin.read();t=t[t.find('{'):];print('  VMAF(平均):',round(json.loads(t)['pooled_metrics']['vmaf']['mean'],1),'（95以上なら見た目差なし）')" || echo "  VMAF 計測失敗"
fi
