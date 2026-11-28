#!/usr/bin/env python3
"""選んだ実例の画像を手元に落とし、PNG化・縮小し、パーツごとの一覧画像を作る。

使い方:
  python3 fetch_refs.py <候補JSON> <保存先フォルダ>

候補JSON: [{"part": "hero", "name": "Anubi", "img": "https://...", "detail": "...", "site": "..."}, ...]
  part は mood / nav / hero / pricing / cta / footer のどれか。

出力:
  <保存先>/<part>/<連番>-<名前>.png   1枚ずつ（幅1600pxまで。縦長は上から2400pxで切る）
  <保存先>/sheet-<part>.png          パーツごとの一覧（番号つき）
  <保存先>/refs.json                 何をどこから取ったかの記録
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("Pillow が入っていません。`pip install pillow` を実行してから、もう一度流してください")

ORDER = ["mood", "nav", "hero", "pricing", "cta", "footer"]
MAX_W, MAX_H = 1600, 2400
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"


def slugify(s):
    s = re.sub(r"[^\w\-]+", "-", s.strip().lower()).strip("-")
    return s[:40] or "item"


def download(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        dest.write_bytes(r.read())


def to_png(src, dest):
    # まず Pillow で開く（webp は標準、avif は Pillow 11.3 以降で読める）。
    # 開けなければ macOS の sips で PNG にしてから開く
    try:
        im = Image.open(src)
        im.load()
    except Exception:
        if not shutil.which("sips"):
            raise
        subprocess.run(["sips", "-s", "format", "png", str(src), "--out", str(dest)],
                       check=True, capture_output=True)
        im = Image.open(dest)
    im = im.convert("RGB")
    if im.width > MAX_W:
        im = im.resize((MAX_W, round(im.height * MAX_W / im.width)), Image.LANCZOS)
    if im.height > MAX_H:
        im = im.crop((0, 0, im.width, MAX_H))
    im.save(dest)
    return im


def font(size):
    # macOS → Linux（Noto CJK）→ Windows の順に、日本語の出る書体を探す
    for p in ["/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", "/System/Library/Fonts/Helvetica.ttc",
              "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
              "C:/Windows/Fonts/meiryo.ttc"]:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()


def contact_sheet(entries, dest, cols=3, cell_w=520):
    f = font(22)
    cols = max(1, min(cols, len(entries)))
    thumbs = []
    for e in entries:
        im = Image.open(e["file"])
        h = min(round(im.height * cell_w / im.width), 420)
        im = im.resize((cell_w, round(im.height * cell_w / im.width))).crop((0, 0, cell_w, h))
        thumbs.append((e, im))
    label_h, pad = 40, 16
    row_h = max((t.height for _, t in thumbs), default=0) + label_h + pad
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (cell_w + pad) + pad, rows * row_h + pad), "white")
    d = ImageDraw.Draw(sheet)
    for i, (e, t) in enumerate(thumbs):
        x = pad + (i % cols) * (cell_w + pad)
        y = pad + (i // cols) * row_h
        d.text((x, y + 6), f"{e['no']}. {e['name']}", fill="black", font=f)
        sheet.paste(t, (x, y + label_h))
        d.rectangle([x, y + label_h, x + t.width - 1, y + label_h + t.height - 1], outline="#ccc")
    sheet.save(dest)


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    cands = json.loads(Path(sys.argv[1]).read_text())
    out = Path(sys.argv[2]).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    done, failed = [], []
    by_part = {}
    for c in cands:
        by_part.setdefault(c["part"], []).append(c)
    with tempfile.TemporaryDirectory() as tmp:
        for part in sorted(by_part, key=lambda p: ORDER.index(p) if p in ORDER else 99):
            (out / part).mkdir(exist_ok=True)
            entries = []
            for no, c in enumerate(by_part[part], 1):
                dest = out / part / f"{no:02d}-{slugify(c['name'])}.png"
                raw = Path(tmp) / f"{part}-{no}"
                try:
                    download(c["img"], raw)
                    to_png(raw, dest)
                except Exception as ex:  # 1枚の失敗で全体を止めない
                    failed.append({**c, "error": str(ex)[:200]})
                    continue
                e = {**c, "no": no, "file": str(dest)}
                entries.append(e)
                done.append(e)
            if entries:
                contact_sheet(entries, out / f"sheet-{part}.png")
    (out / "refs.json").write_text(json.dumps({"refs": done, "failed": failed}, ensure_ascii=False, indent=2))
    for part in ORDER:
        n = sum(1 for e in done if e["part"] == part)
        if n:
            print(f"{part}: {n}枚 → {out / ('sheet-' + part + '.png')}")
    for f in failed:
        print(f"失敗: {f['part']} {f['name']} ({f['error']})")


if __name__ == "__main__":
    main()
