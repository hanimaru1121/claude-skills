"""spec.py のコマ割りと吹き出しから、ページ PNG・1冊の PDF（A4 か US Letter）・確認用一覧を作る。
使い方:
  python3 compose.py <spec.py>            # pages/pageN.png, manga.pdf, contact.png
  python3 compose.py <spec.py> --review   # review.png（コマID付きの一覧。絵だけを確認する用）
吹き出しの位置は bubble の pos(tl/tr/bl/br) と dx/dy（px）で調整する。
用紙は spec.py の PAPER = "A4"（既定）か "Letter"。"""
import os, sys, subprocess, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from manga_lib import load_spec, iter_panels, INNER_W, GAP, HEADER_H, make_css, esc, bubble, find_chrome
from PIL import Image, ImageDraw, ImageFont

spec = load_spec(sys.argv[1])
D = spec.DIR
W, PAD, MIN_H = 680, 40, 960

if "--review" in sys.argv:
    items = [(p["id"], os.path.join(D, "panels", p["id"] + ".png")) for _, _, p, _, _ in iter_panels(spec)]
    thumbs = []
    for pid, path in items:
        im = Image.open(path).convert("RGB") if os.path.exists(path) else Image.new("RGB", (300, 300), "#f88")
        im = im.resize((int(im.width * 260 / im.height), 260))
        dr = ImageDraw.Draw(im)
        try:
            f = ImageFont.truetype("/System/Library/Fonts/Hiragino Sans GB.ttc", 28)
        except Exception:
            f = ImageFont.load_default()
        dr.rectangle((0, 0, 70, 38), fill="black"); dr.text((8, 3), pid, fill="white", font=f)
        thumbs.append(im)
    rows, cur, cw = [], [], 0
    for t in thumbs:
        if cw + t.width > 1800 and cur:
            rows.append(cur); cur, cw = [], 0
        cur.append(t); cw += t.width + 10
    rows.append(cur)
    out = Image.new("RGB", (1820, len(rows) * 270 + 10), "#888")
    for r, row in enumerate(rows):
        x = 10
        for t in row:
            out.paste(t, (x, 10 + r * 270)); x += t.width + 10
    out.save(os.path.join(D, "review.png")); print("review.png"); sys.exit()

CHROME = find_chrome()
C = spec.COLOR
CSS = make_css(C, spec.LANG)
O = spec.OUT  # 例: "-en" → pages-en/, manga-en.pdf

def page_html(i, pg):
    out = [f"<!doctype html><html lang='{spec.LANG}'><head><meta charset='utf-8'><style>{CSS}</style></head><body><div class='page' id='pg'>"]
    if i == 0:
        out.append(f"<div class='head'>" + (f"<span class='s'>{esc(spec.SERIES)}</span>" if spec.SERIES else "")
                   + f"<h1>{esc(spec.TITLE)}</h1></div>")
    est = 18 + (HEADER_H if i == 0 else 0)
    for r_i, row in enumerate(pg["rows"]):
        n = len(row["panels"])
        pw = (INNER_W - GAP * (n - 1)) // n
        h = row["h"] - (HEADER_H if i == 0 and r_i == 0 else 0)
        est += h + GAP
        out.append("<div class='row'>")
        for p in row["panels"]:
            out.append(f"<div class='panel' style='width:{pw}px;height:{h}px'><img src='panels/{p['id']}.png'>")
            out += [bubble(b, h, pw, spec.LANG) for b in p.get("bubbles", [])]
            out.append("</div>")
        out.append("</div>")
    if i == len(spec.PAGES) - 1 and spec.SUMMARY:
        out.append(f"<div class='sum'><h2>{esc(spec.SUMMARY_TITLE)}</h2><ul>"
                   + "".join(f"<li><b>{esc(k)}</b>{esc(v)}</li>" for k, v in spec.SUMMARY) + "</ul></div>")
        est += 70 + 27 * len(spec.SUMMARY)
    ph = max(MIN_H, est + 50) if len(spec.PAGES) > 1 else est + 40
    if len(spec.PAGES) > 1:
        out.append(f"<div class='nombre'>{i + 1}</div>")
    out.append(f"</div><style>.page{{height:{ph}px}}</style></body></html>")
    return "".join(out), ph

os.makedirs(os.path.join(D, "pages" + O), exist_ok=True)
pngs = []
for i, pg in enumerate(spec.PAGES):
    doc, ph = page_html(i, pg)
    hp = os.path.join(D, f"page{i + 1}{O}.html")
    open(hp, "w").write(doc)
    png = os.path.join(D, "pages" + O, f"page{i + 1}.png")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    f"--window-size={W},{ph}", f"--screenshot={png}", f"file://{hp}"], capture_output=True)
    pngs.append(png)

LW, LH = (1275, 1650) if str(spec.PAPER).lower() == "letter" else (1240, 1754)  # 150dpi：US Letter / A4
sheets = []
for p in pngs:
    im = Image.open(p).convert("RGB")
    s = min(LW / im.width, LH / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    sh = Image.new("RGB", (LW, LH), "white"); sh.paste(im, ((LW - im.width) // 2, (LH - im.height) // 2)); sheets.append(sh)
sheets[0].save(os.path.join(D, f"manga{O}.pdf"), save_all=True, append_images=sheets[1:], resolution=150)

if len(pngs) > 1:
    th = [Image.open(p).convert("RGB") for p in pngs]
    th = [t.resize((340, int(t.height * 340 / t.width))) for t in th]
    cols = 4; rh = max(t.height for t in th)
    cs = Image.new("RGB", (cols * 350 + 10, ((len(th) + cols - 1) // cols) * (rh + 10) + 10), "#ccc")
    for k, t in enumerate(th):
        cs.paste(t, (10 + (k % cols) * 350, 10 + (k // cols) * (rh + 10)))
    cs.save(os.path.join(D, f"contact{O}.png"))
print("pages:", len(pngs), "→ manga.pdf")
