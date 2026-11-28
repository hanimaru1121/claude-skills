#!/usr/bin/env python3
"""HTML アニメーションを1コマずつ撮って MP4 にする（コマ落ちしない）。

ページ側の約束: window.__render(t) を定義する（t=秒・同じ t なら同じ絵）。
録画中は window.__RECORDING__ = true が先に入るので、ページはその間 rAF ループを回さない。

  record.py page.html out.mp4 --dur 15 [--fps 30] [--size 1080x1920] [--audio bgm.mp3]

前提: Python の playwright（とその chromium）、ffmpeg。無ければ案内して止まる。
"""
import argparse, shutil, subprocess, sys, tempfile
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sys.exit("playwright が無い。README の「前提」を見て入れてから、もう一度")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("out")
    ap.add_argument("--dur", type=float, required=True)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--audio")
    a = ap.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg が無い。README の「前提」を見て入れてから、もう一度")
    w, h = map(int, a.size.split("x"))
    frames = round(a.dur * a.fps)

    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        args = ["--use-gl=angle", "--enable-webgl", "--ignore-gpu-blocklist"]
        try:
            b = p.chromium.launch(args=args)
        except Exception:
            try:  # playwright の chromium が無ければ、入っている Chrome を使う
                b = p.chromium.launch(channel="chrome", args=args)
            except Exception:
                sys.exit("撮影用のブラウザが無い。`playwright install chromium` か Chrome を入れてから、もう一度")
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.add_init_script("window.__RECORDING__ = true;")
        pg.goto(Path(a.html).resolve().as_uri())
        pg.wait_for_function("typeof window.__render === 'function'", timeout=15000)
        pg.evaluate("document.fonts.ready")
        for i in range(frames):
            pg.evaluate("t => new Promise(r => { Promise.resolve(window.__render(t)).then(() => requestAnimationFrame(() => r())) })", i / a.fps)
            pg.screenshot(path=f"{tmp}/f{i:05d}.png")
            if i % (a.fps * 5) == 0:
                print(f"  {i}/{frames}", flush=True)
        b.close()

        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", f"{tmp}/f%05d.png"]
        if a.audio:
            cmd += ["-i", a.audio, "-c:a", "aac", "-b:a", "192k", "-shortest"]
        cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", a.out]
        subprocess.run(cmd, check=True)
    print(f"done: {a.out} ({frames} frames, {a.dur}s, {w}x{h})")


if __name__ == "__main__":
    main()
