#!/usr/bin/env python3
"""SRT の字幕を焼き込む（ffmpeg の subtitles/drawtext はビルドによって入っていないので、Pillow で PNG を作って overlay する）。

usage: burn_subs.py <in> <subs.srt> <out.mp4> [--size 64] [--y 0.66] [--box] [--maxw 0.72] [--force]
  --y     文字の塊の中心の高さ（画面の比率）。TikTok 下部の UI 帯（下 25%）にかからない 0.60〜0.68 が目安
  --maxw  1行の最大幅（画面幅の比率）。右のボタン列をよけて 0.72 以下
  --box   文字の後ろに半透明の黒帯を敷く（明るい素材で読みやすく）
出力は中間ファイル（CRF 16・音声コピー）。このあと export.sh sns で仕上げる。
フォントは環境変数 SHORT_VIDEO_FONT で変えられる（既定は OS の日本語ゴシック体を探す）。
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    raise SystemExit("Pillow が無い。README の前提条件を見て入れてから、もう一度実行する")
from _font import find_font

FONT = None

def ts(s):
    h, m, rest = s.strip().replace(".", ",").split(":"); sec, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000

def parse_srt(p):
    blocks = re.split(r"\n\s*\n", open(p, encoding="utf-8-sig").read().strip())
    cues = []
    for b in blocks:
        lines = [l for l in b.splitlines() if l.strip()]
        i = next((k for k, l in enumerate(lines) if "-->" in l), None)
        if i is None: continue
        a, z = lines[i].split("-->")
        cues.append((ts(a), ts(z.split()[0]), "\n".join(lines[i + 1:])))
    return cues

def wrap(text, font, maxw):
    out = []
    for para in text.split("\n"):
        line = ""
        for ch in para:
            if font.getlength(line + ch) > maxw and line:
                # 行頭に句読点を置かない
                if ch in "、。，．！？」』）)": line += ch; out.append(line); line = ""; continue
                out.append(line); line = ch
            else: line += ch
        if line: out.append(line)
    return out

def render(text, W, H, a, dst):
    font = ImageFont.truetype(FONT, a.size)
    lines = wrap(text, font, W * a.maxw)
    lh = int(a.size * 1.35); th = lh * len(lines)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    top = int(H * a.y - th / 2)
    if a.box:
        bw = max(font.getlength(l) for l in lines) + a.size
        d.rounded_rectangle(((W - bw) / 2, top - a.size * 0.3, (W + bw) / 2, top + th + a.size * 0.1), radius=a.size // 3, fill=(0, 0, 0, 150))
    for i, l in enumerate(lines):
        x = (W - font.getlength(l)) / 2
        d.text((x, top + i * lh), l, font=font, fill="white", stroke_width=max(2, a.size // 12), stroke_fill="black")
    im.save(dst)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("srt"); ap.add_argument("out")
    ap.add_argument("--size", type=int, default=64); ap.add_argument("--y", type=float, default=0.66)
    ap.add_argument("--maxw", type=float, default=0.72); ap.add_argument("--box", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    global FONT
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")): raise SystemExit("ffmpeg / ffprobe が無い。README の前提条件を見て入れてから、もう一度実行する")
    FONT = find_font()
    if not FONT: raise SystemExit("日本語フォントが見つからない。環境変数 SHORT_VIDEO_FONT にフォントファイルのパスを入れる")
    if os.path.abspath(a.video) == os.path.abspath(a.out): raise SystemExit("入力と出力が同じ。元ファイルは上書きしない")
    if os.path.exists(a.out) and not a.force: raise SystemExit(f"出力が既にある: {a.out}（--force で上書き）")
    info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", a.video]))
    W, H = info["streams"][0]["width"], info["streams"][0]["height"]
    scale = W / 1080; a.size = int(a.size * scale)
    cues = parse_srt(a.srt)
    if not cues: raise SystemExit("SRT から字幕が読めない")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        args = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", a.video]
        chain, prev = [], "0:v"
        for i, (s, e, t) in enumerate(cues):
            png = os.path.join(td, f"c{i:03d}.png"); render(t, W, H, a, png); args += ["-i", png]
            nxt = f"v{i}"
            chain.append(f"[{prev}][{i+1}:v]overlay=0:0:enable='between(t,{s:.3f},{e:.3f})'[{nxt}]"); prev = nxt
        script = os.path.join(td, "fc.txt"); open(script, "w").write(";\n".join(chain))
        args += ["-filter_complex_script", script, "-map", f"[{prev}]", "-map", "0:a?", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", a.out]
        subprocess.run(args, check=True)
    print(f"出力: {a.out}（字幕 {len(cues)} 件）")

if __name__ == "__main__":
    main()
