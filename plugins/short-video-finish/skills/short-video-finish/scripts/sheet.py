#!/usr/bin/env python3
"""コンタクトシート（等間隔のフレームを1枚に）。--guide で SNS の UI に隠れる範囲を赤で重ねる。

usage: sheet.py <video> <out.jpg> [--n 8] [--cols 8] [--width 300] [--guide tiktok|reels|both] [--at 1.5,4,9]
  --at  を渡すと等間隔ではなく指定秒のフレームを使う（テロップが出る瞬間などを狙うとき）
安全範囲の数値は 1080x1920 基準の目安（reference.md）。他の解像度は比率で換算する。
"""
import argparse, json, os, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    raise SystemExit("Pillow が無い。README の前提条件を見て入れてから、もう一度実行する")
from _font import find_font

# 1080x1920 基準で「UI が乗る帯」(top, bottom, left, right)。目安。reference.md と揃える
ZONES = {
    "tiktok": dict(top=160, bottom=480, left=60, right=150),
    "reels":  dict(top=220, bottom=420, left=60, right=140),
}
FONT = find_font()

def font(sz):
    try: return ImageFont.truetype(FONT, sz) if FONT else ImageFont.load_default()
    except Exception: return ImageFont.load_default()

def duration(p):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", p])
    return float(json.loads(out)["format"]["duration"])

def grab(p, t, dst):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", p, "-frames:v", "1", dst], check=True)
    return Image.open(dst).convert("RGB")

def guide(im, zone, color):
    w, h = im.size; sx, sy = w / 1080, h / 1920
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    z = ZONES[zone]
    rects = [(0, 0, w, z["top"] * sy), (0, h - z["bottom"] * sy, w, h),
             (0, 0, z["left"] * sx, h), (w - z["right"] * sx, 0, w, h)]
    for r in rects: d.rectangle(r, fill=color + (70,))
    # 安全範囲の枠線
    d.rectangle((z["left"] * sx, z["top"] * sy, w - z["right"] * sx, h - z["bottom"] * sy), outline=color + (255,), width=max(2, int(4 * sx)))
    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--n", type=int, default=8); ap.add_argument("--cols", type=int, default=8)
    ap.add_argument("--width", type=int, default=300)
    ap.add_argument("--guide", choices=["tiktok", "reels", "both"])
    ap.add_argument("--at")
    a = ap.parse_args()
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")): raise SystemExit("ffmpeg / ffprobe が無い。README の前提条件を見て入れてから、もう一度実行する")
    dur = duration(a.video)
    ts = [float(x) for x in a.at.split(",")] if a.at else [dur * (i + 0.5) / a.n for i in range(a.n)]
    ims = []
    with tempfile.TemporaryDirectory() as td:
        for i, t in enumerate(ts):
            im = grab(a.video, min(t, max(dur - 0.05, 0)), os.path.join(td, f"{i}.png"))
            if a.guide in ("tiktok", "both"): im = guide(im, "tiktok", (255, 40, 40))
            if a.guide in ("reels", "both"): im = guide(im, "reels", (40, 120, 255))
            h = round(im.height * a.width / im.width)
            im = im.resize((a.width, h), Image.LANCZOS)
            ImageDraw.Draw(im).text((8, 6), f"{t:.1f}s", fill="white", font=font(max(14, a.width // 12)), stroke_width=3, stroke_fill="black")
            ims.append(im)
    cols = min(a.cols, len(ims)); rows = -(-len(ims) // cols); gap = 6
    cw, ch = ims[0].size
    label = 34
    sheet = Image.new("RGB", (cols * cw + (cols + 1) * gap, rows * ch + (rows + 1) * gap + label), (32, 32, 32))
    title = f"{os.path.basename(a.video)}  {dur:.1f}s" + ({"tiktok": "  赤=TikTok の UI 帯（目安）", "reels": "  青=Reels の UI 帯（目安）", "both": "  赤=TikTok / 青=Reels の UI 帯（目安）"}.get(a.guide, ""))
    ImageDraw.Draw(sheet).text((gap, 6), title, fill="white", font=font(20))
    for i, im in enumerate(ims):
        r, c = divmod(i, cols)
        sheet.paste(im, (gap + c * (cw + gap), label + gap + r * (ch + gap)))
    sheet.save(a.out, quality=88)
    print("出力:", a.out, sheet.size)

if __name__ == "__main__":
    main()
