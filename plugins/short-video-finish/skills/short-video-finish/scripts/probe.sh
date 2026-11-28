#!/bin/bash
# 動画の中身を1行ずつ要約する: 解像度・fps・長さ・音声・色・ICC・サイズ
# usage: probe.sh <video>...
command -v ffprobe >/dev/null || { echo "ffprobe（ffmpeg に同梱）が無い。README の前提条件を見て入れてから、もう一度実行する"; exit 1; }
for f in "$@"; do
  [ -f "$f" ] || { echo "見つからない: $f"; continue; }
  ffprobe -v error -show_streams -show_format -of json "$f" | python3 -c '
import json,sys
d=json.load(sys.stdin); name=sys.argv[1]
fmt=d["format"]; v=[s for s in d["streams"] if s["codec_type"]=="video"]; a=[s for s in d["streams"] if s["codec_type"]=="audio"]
def rate(r):
    try: n,m=r.split("/"); return float(n)/float(m)
    except Exception: return 0
print("==", name)
print("  長さ %.2f秒 / %.1fMB / 全体 %.1f Mbps" % (float(fmt.get("duration",0)), int(fmt["size"])/1e6, int(fmt.get("bit_rate",0))/1e6))
for s in v:
    w,h=s["width"],s["height"]
    sd=[x.get("side_data_type") for x in s.get("side_data_list",[])]
    rot=[x.get("rotation") for x in s.get("side_data_list",[]) if "rotation" in x]
    print("  映像 %s %dx%d (縦横比 %.3f%s) avg %.2ffps r %s" % (s["codec_name"],w,h,w/h,"・回転"+str(rot[0]) if rot else "",rate(s.get("avg_frame_rate","0/1")),s.get("r_frame_rate")))
    print("  色 pix_fmt=%s range=%s space=%s primaries=%s trc=%s" % (s.get("pix_fmt"),s.get("color_range"),s.get("color_space"),s.get("color_primaries"),s.get("color_transfer")))
    if "ICC Profile" in sd: print("  ★ICCプロファイルあり（TikTok Web で止まる原因。export.sh で書き出せば落ちる）")
    if s.get("pix_fmt","").startswith("yuvj") or s.get("color_range")=="pc": print("  ・フルレンジ(pc)。SNS 用は tv レンジに直す（export.sh が処理）")
    if abs(rate(s.get("avg_frame_rate","0/1"))-rate(s.get("r_frame_rate","0/1")))>0.5: print("  ・可変フレームレートの可能性（画面録画に多い。export.sh で固定fpsにする）")
if not a: print("  音声なし")
for s in a:
    print("  音声 %s %sHz %sch %s kbps" % (s["codec_name"],s.get("sample_rate"),s.get("channels"),int(s.get("bit_rate",0))//1000))
' "$f"
done
