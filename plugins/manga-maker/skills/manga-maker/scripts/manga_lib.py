"""manga-maker の共通処理：spec.py の読み込みと、コマの寸法・比率の計算。"""
import importlib.util, os, shutil

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]


def find_chrome():
    """ページの書き出しに使う Chrome 系ブラウザ。環境変数 MANGA_CHROME で指定もできる。"""
    p = os.environ.get("MANGA_CHROME")
    if p:
        return p
    for c in CHROME_CANDIDATES:
        if os.path.exists(c):
            return c
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        w = shutil.which(name)
        if w:
            return w
    raise SystemExit("Chrome が見つかりません。Google Chrome を入れるか、環境変数 MANGA_CHROME にブラウザの場所を書いてください。")

INNER_W = 600      # ページ内側の幅(px)
GAP = 10           # コマの間
HEADER_H = 52      # 1ページ目のタイトル帯
RATIOS = {"wide": 16/9, "landscape": 3/2, "square": 1.0, "feed": 4/5, "story": 9/16}


def load_spec(spec_path):
    spec_path = os.path.abspath(spec_path)
    s = importlib.util.spec_from_file_location("manga_spec", spec_path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    m.DIR = os.path.dirname(spec_path)
    for name, default in [("SERIES", ""), ("SUMMARY", []), ("SUMMARY_TITLE", "今日のポイント"),
                          ("STYLE", ""), ("SETTING", ""), ("CHARACTERS", {}), ("COLOR", "#1f2a44"),
                          ("LANG", "ja"), ("OUT", ""), ("PAPER", "A4")]:
        if not hasattr(m, name):
            setattr(m, name, default)
    return m


def panel_size(page_index, row, n_in_row, first_row):
    """(幅, 高さ) を返す。1ページ目の1行目はタイトル帯の分だけ低くする。"""
    pw = (INNER_W - GAP * (n_in_row - 1)) // n_in_row
    h = row["h"] - (HEADER_H if page_index == 0 and first_row else 0)
    return pw, h


def best_ratio(w, h):
    a = w / h
    return min(RATIOS, key=lambda k: abs(RATIOS[k] - a))


def iter_panels(spec):
    """(page_index, row, panel, w, h) を読み順で返す。"""
    for i, pg in enumerate(spec.PAGES):
        for r_i, row in enumerate(pg["rows"]):
            n = len(row["panels"])
            for p in row["panels"]:
                w, h = panel_size(i, row, n, r_i == 0)
                yield i, row, p, w, h


import html
W, PAD = 680, 40

def make_css(C, lang="ja"):
    return _css(C) + (EN_CSS if lang != "ja" else "")


def _css(C):
    return f"""
    *{{box-sizing:border-box;margin:0;padding:0}}
    body{{background:#fff;width:{W}px;font-family:"Hiragino Sans",sans-serif;overflow:hidden}}
    .page{{position:relative;width:{W}px;padding:18px {PAD}px 0}}
    .row{{display:flex;flex-direction:row-reverse;gap:{GAP}px;margin-bottom:{GAP}px}}
    .panel{{position:relative;overflow:hidden;border:2.5px solid #111;background:#eee}}
    .panel img{{width:100%;height:100%;object-fit:cover;display:block}}
    .b{{position:absolute;writing-mode:vertical-rl;background:#fff;border:2.5px solid #111;border-radius:50%/20%;
       padding:13px 9px;font-family:"Hiragino Mincho ProN",serif;font-weight:600;line-height:1.35;color:#111;letter-spacing:.02em;z-index:2}}
    .b.think{{border-style:dashed;font-family:"Hiragino Sans",sans-serif;font-weight:700}}
    .b.off{{border-radius:6px;border-width:2px;font-family:"Hiragino Sans",sans-serif;font-weight:800}}
    .b.narr{{border-radius:0;border-width:1.5px;background:#fffbe8;font-family:"Hiragino Sans",sans-serif;font-weight:600}}
    .b.say::before,.b.say::after{{content:"";position:absolute;left:50%;transform:translateX(-50%);border-style:solid}}
    .b.say::before{{bottom:-17px;border-width:16px 8px 0 8px;border-color:#111 transparent transparent transparent}}
    .b.say::after{{bottom:-12px;border-width:13px 6px 0 6px;border-color:#fff transparent transparent transparent}}
    .b.say.up::before{{bottom:auto;top:-17px;border-width:0 8px 16px 8px;border-color:transparent transparent #111 transparent}}
    .b.say.up::after{{bottom:auto;top:-12px;border-width:0 6px 13px 6px;border-color:transparent transparent #fff transparent}}
    .tcy{{text-combine-upright:all}}
    .burst{{position:absolute;background:#111;z-index:2;
     clip-path:polygon(50% 0,60% 7%,74% 2%,78% 13%,94% 12%,88% 25%,100% 33%,90% 43%,100% 55%,89% 63%,98% 76%,84% 80%,88% 95%,72% 90%,62% 100%,52% 91%,40% 100%,32% 89%,16% 96%,16% 80%,2% 75%,11% 63%,0 52%,10% 42%,0 30%,13% 24%,8% 9%,24% 12%,30% 1%,42% 8%)}}
    .burst .in{{position:absolute;inset:4px;background:#fff;clip-path:inherit;display:flex;align-items:center;justify-content:center}}
    .burst .t{{writing-mode:vertical-rl;font-weight:900;color:#111;line-height:1.1}}
    .head{{display:flex;align-items:baseline;gap:10px;border-bottom:3px solid {C};padding-bottom:6px;margin-bottom:{GAP}px;height:{HEADER_H - GAP}px}}
    .head .s{{font-size:13px;font-weight:700;color:#fff;background:{C};padding:3px 8px;border-radius:3px}}
    .head h1{{font-size:22px;font-weight:800;color:{C}}}
    .nombre{{position:absolute;bottom:14px;left:0;right:0;text-align:center;font-size:12px;color:#666}}
    .sum{{border:2.5px solid {C};border-radius:8px;padding:12px 16px}}
    .sum h2{{font-size:16px;color:#fff;background:#e8553d;display:inline-block;padding:3px 10px;border-radius:4px;margin-bottom:8px}}
    .sum li{{list-style:none;font-size:15px;font-weight:700;color:{C};line-height:1.75}}
    .sum li b{{display:inline-block;min-width:64px;margin-right:8px;color:#e8553d}}
    """


def esc(s):
    s = html.escape(s)
    for k in ("!!", "!?", "!!!"):
        s = s.replace(k, f'<span class="tcy">{k}</span>')
    return s

EN_CSS = """
.row{flex-direction:row}
.b{writing-mode:horizontal-tb;font-family:"Chalkboard SE","Comic Sans MS",sans-serif;font-weight:700;letter-spacing:.01em;
   border-radius:22px;padding:9px 14px;line-height:1.25;text-align:center}
.b.think,.b.off,.b.narr{font-family:"Chalkboard SE","Comic Sans MS",sans-serif}
.b.narr{border-radius:2px;text-align:left}
.burst .t{writing-mode:horizontal-tb;font-family:"Chalkboard SE","Comic Sans MS",sans-serif;text-align:center}
"""


def bubble(b, ph, pw, lang="ja"):
    if lang != "ja":
        return bubble_en(b, ph, pw)
    return _bubble_ja(b, ph, pw)


def bubble_en(b, ph, pw):
    """英語の横書き。lines は1行ずつ（上から読む）。幅はコマの6割まで。"""
    size = b.get("size", 14 if b.get("small") else 16)
    pos = b.get("pos", "tl")
    lines = b["lines"]
    dx, dy = b.get("dx", 0), b.get("dy", 0)
    if b.get("style") == "shout":
        n = max(len(l) for l in lines)
        bw, bh = min(pw - 12, 22 * n + 90), 60 + 34 * len(lines)
        x = 6 + dx if pos.endswith("l") else pw - bw - 6 - dx
        y = 4 + dy if pos.startswith("t") else ph - bh - 4 - dy
        return (f'<div class="burst" style="left:{x}px;top:{y}px;width:{bw}px;height:{bh}px"><div class="in">'
                f'<span class="t" style="font-size:28px">{"<br>".join(html.escape(l) for l in lines)}</span></div></div>')
    side = "left" if pos.endswith("l") else "right"
    vert = "top" if pos.startswith("t") else "bottom"
    cls = b.get("style", "say") + (" up" if vert == "bottom" else "")
    return (f'<div class="b {cls}" style="{side}:{8 + dx}px;{vert}:{8 + dy}px;font-size:{size}px;max-width:{int(pw * 0.6)}px">'
            f'{"<br>".join(html.escape(l) for l in lines)}</div>')


def _bubble_ja(b, ph, pw):
    size = b.get("size", 15 if b.get("small") else (17 if ph < 400 else 19))
    pos = b.get("pos", "tr")
    lines = b["lines"]
    dx, dy = b.get("dx", 0), b.get("dy", 0)
    if b.get("style") == "shout":
        n = max(len(l) for l in lines)
        bw, bh = 70 + 34 * len(lines), min(ph - 10, 30 * n + 90)
        x = 6 + dx if pos.endswith("l") else pw - bw - 6 - dx
        y = 4 + dy if pos.startswith("t") else ph - bh - 4 - dy
        return (f'<div class="burst" style="left:{x}px;top:{y}px;width:{bw}px;height:{bh}px"><div class="in">'
                f'<span class="t" style="font-size:30px">{"<br>".join(esc(l) for l in lines)}</span></div></div>')
    side = "left" if pos.endswith("l") else "right"
    vert = "top" if pos.startswith("t") else "bottom"
    cls = b.get("style", "say") + (" up" if vert == "bottom" else "")
    return (f'<div class="b {cls}" style="{side}:{8 + dx}px;{vert}:{8 + dy}px;font-size:{size}px">'
            f'{"<br>".join(esc(l) for l in lines)}</div>')

