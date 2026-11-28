#!/usr/bin/env python3
"""ui-diff — UI/UX を直す前後のスクショを撮って、見比べレポート（HTML）を作る共通ツール。

使い方（保存先は既定で ./docs/ui-diff-<今日の日付>/）:
  ui_diff.py snap before <URLかファイル> [--label top] [--dir D] [--viewports mobile,desktop]
  ui_diff.py snap after  <URLかファイル> [--label top] [--dir D]
  ui_diff.py add  before|after <画像> --label L [--viewport ios] [--dir D]   # シミュレーター等のスクショを取り込む
  ui_diff.py note <label> "何を直したか" [--dir D]
  ui_diff.py report [--dir D] [--title T] [--embed]                         # report.html を作る

- 撮影はインストール済み Chrome のヘッドレス（普段使っている Chrome とは別。ログイン情報は使わない）
  Chrome が無ければ Playwright の Chromium（`python3 -m playwright install chromium` で入れたもの）を使う
- 必要なもの: Python 3.9+、Pillow、Playwright（`pip install pillow playwright`）
- 「前」は直す前にしか撮れない。直す作業を始める前に必ず snap before を流す
"""
import argparse, base64, datetime, html, io, json, os, re, shutil, sys, time
from pathlib import Path

VIEWPORTS = {
    "mobile": {"width": 390, "height": 844, "dpr": 2, "mobile": True, "name": "スマホ（390px）"},
    "tablet": {"width": 820, "height": 1180, "dpr": 2, "mobile": True, "name": "タブレット（820px）"},
    "desktop": {"width": 1440, "height": 900, "dpr": 1, "mobile": False, "name": "PC（1440px）"},
}
FREEZE_CSS = """*,*::before,*::after{animation-duration:0s!important;animation-delay:0s!important;
transition:none!important;caret-color:transparent!important;scroll-behavior:auto!important}"""


def default_dir():
    return Path.cwd() / "docs" / f"ui-diff-{datetime.date.today().isoformat()}"


def load_manifest(d):
    p = d / "manifest.json"
    if p.exists():
        return json.loads(p.read_text())
    return {"created": datetime.datetime.now().isoformat(timespec="seconds"), "pages": {}}


def save_manifest(d, m):
    (d / "manifest.json").write_text(json.dumps(m, ensure_ascii=False, indent=2))


def to_url(target):
    if re.match(r"^[a-z]+://", target):
        return target
    p = Path(target).expanduser().resolve()
    if not p.exists():
        sys.exit(f"見つかりません: {target}")
    return p.as_uri()


def guess_label(url):
    m = re.sub(r"^[a-z]+://", "", url).split("?")[0].split("#")[0].rstrip("/")
    tail = m.split("/")[-1] if "/" in m else "top"
    tail = re.sub(r"\.html?$", "", tail) or "top"
    if tail == "index":
        tail = "top"
    return re.sub(r"[^\w\-]+", "-", tail)[:40] or "top"


def page_entry(m, label):
    return m["pages"].setdefault(label, {"note": "", "before": {}, "after": {}})


def launch_browser(p):
    try:
        return p.chromium.launch(channel="chrome")
    except Exception:
        try:
            return p.chromium.launch()
        except Exception as e:
            sys.exit("ブラウザを起動できません。Google Chrome を入れるか、"
                     "`python3 -m playwright install chromium` を実行してください"
                     f"（{e.__class__.__name__}）")


def cmd_snap(a):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Playwright が入っていません。`pip install playwright` を実行してから、もう一度流してください")
    d = Path(a.dir) if a.dir else default_dir()
    url = to_url(a.target)
    label = a.label or guess_label(url)
    vps = [v.strip() for v in a.viewports.split(",") if v.strip()]
    for v in vps:
        if v not in VIEWPORTS:
            sys.exit(f"viewport は {', '.join(VIEWPORTS)} から選んでください: {v}")
    outdir = d / a.phase
    outdir.mkdir(parents=True, exist_ok=True)
    m = load_manifest(d)
    ent = page_entry(m, label)
    with sync_playwright() as p:
        b = launch_browser(p)
        for v in vps:
            cfg = VIEWPORTS[v]
            ctx = b.new_context(viewport={"width": cfg["width"], "height": cfg["height"]},
                                device_scale_factor=cfg["dpr"], is_mobile=cfg["mobile"],
                                has_touch=cfg["mobile"], locale="ja-JP",
                                reduced_motion="reduce")
            pg = ctx.new_page()
            try:
                pg.goto(url, wait_until="networkidle", timeout=a.timeout * 1000)
            except Exception as e:  # networkidle にならないサイトもある
                print(f"  注意: 読み込み待ちが打ち切られました（{e.__class__.__name__}）。そのまま撮ります")
            pg.add_style_tag(content=FREEZE_CSS)
            # 遅延読み込み・スクロールで出てくる中身を出すため、ゆっくり下まで2往復してから上に戻る
            pg.evaluate("""async () => { const sleep = ms => new Promise(r => setTimeout(r, ms));
              for (let pass = 0; pass < 2; pass++) {
                for (let y = 0; y < document.documentElement.scrollHeight; y += Math.round(innerHeight * 0.6)) {
                  scrollTo(0, y); await sleep(pass ? 60 : 250); }
                scrollTo(0, document.documentElement.scrollHeight); await sleep(400); }
              await Promise.all([...document.images].filter(i => !i.complete)
                .map(i => new Promise(r => { i.onload = i.onerror = r; setTimeout(r, 5000); })));
              scrollTo(0, 0); await document.fonts.ready; await sleep(300); }""")
            sw = pg.evaluate("document.documentElement.scrollWidth")
            if sw > cfg["width"] + 1:
                print(f"  注意: ページの幅が画面より広い（{sw}px > {cfg['width']}px）。はみ出し部分は切って撮ります")
            pg.wait_for_timeout(a.wait)
            path = outdir / f"{label}-{v}.png"
            if a.no_full:
                pg.screenshot(path=str(path))
            else:
                h = pg.evaluate("Math.max(document.documentElement.scrollHeight, document.body.scrollHeight)")
                pg.screenshot(path=str(path), full_page=True,
                              clip={"x": 0, "y": 0, "width": cfg["width"], "height": h})
            ent[a.phase][v] = {"file": str(path.relative_to(d)), "url": url,
                               "at": datetime.datetime.now().isoformat(timespec="seconds")}
            print(f"  撮影: {a.phase} / {label} / {cfg['name']} → {path}")
            ctx.close()
        b.close()
    save_manifest(d, m)
    print(f"保存先: {d}")


def cmd_add(a):
    d = Path(a.dir) if a.dir else default_dir()
    src = Path(a.image).expanduser()
    if not src.exists():
        sys.exit(f"見つかりません: {a.image}")
    outdir = d / a.phase
    outdir.mkdir(parents=True, exist_ok=True)
    dst = outdir / f"{a.label}-{a.viewport}{src.suffix.lower() or '.png'}"
    shutil.copy(src, dst)
    m = load_manifest(d)
    page_entry(m, a.label)[a.phase][a.viewport] = {
        "file": str(dst.relative_to(d)), "url": a.source or str(src),
        "at": datetime.datetime.now().isoformat(timespec="seconds")}
    save_manifest(d, m)
    print(f"取り込み: {a.phase} / {a.label} / {a.viewport} → {dst}")


def cmd_note(a):
    d = Path(a.dir) if a.dir else default_dir()
    m = load_manifest(d)
    page_entry(m, a.label)["note"] = a.text
    save_manifest(d, m)
    print(f"メモを記録: {a.label}")


def make_diff(before_p, after_p, out_p, threshold=28):
    """違いを赤で塗った画像を作り、変わった割合（%）と高さを返す。
    途中で高さが変わっても下が全部ずれて赤くならないよう、行ごとに前後を対応づけてから比べる。"""
    import difflib, hashlib
    from PIL import Image, ImageChops, ImageFilter
    A = Image.open(before_p).convert("RGB")
    B = Image.open(after_p).convert("RGB")
    w = max(A.width, B.width)
    if A.width != w:
        t = Image.new("RGB", (w, A.height), (255, 255, 255)); t.paste(A); A = t
    if B.width != w:
        t = Image.new("RGB", (w, B.height), (255, 255, 255)); t.paste(B); B = t
    def row_keys(im):  # 行ごとの指紋（少し色を丸めて、わずかな色ずれは同じ行とみなす）
        q = im.point(lambda v: v >> 3).tobytes(); n = w * 3
        return [hashlib.md5(q[i * n:(i + 1) * n]).digest() for i in range(im.height)]
    ka, kb = row_keys(A), row_keys(B)
    # 行の対応表：after の行 y → before の行（無ければ None＝新しく増えた行）
    amap = [None] * B.height
    for tag, a0, a1, b0, b1 in difflib.SequenceMatcher(None, ka, kb, autojunk=False).get_opcodes():
        if tag == "equal" or tag == "replace":
            for k in range(b1 - b0):
                if a0 + k < a1:
                    amap[b0 + k] = a0 + k
    # 対応する before の行を集めた「位置をそろえた before」を作る（無い行は赤扱い）
    aligned = Image.new("RGB", (w, B.height), (255, 255, 255))
    newrows = Image.new("L", (w, B.height), 0)
    y = 0
    while y < B.height:  # 連続した区間ごとにまとめて貼る
        src = amap[y]; y2 = y + 1
        if src is None:
            while y2 < B.height and amap[y2] is None:
                y2 += 1
            newrows.paste(255, (0, y, w, y2))
        else:
            while y2 < B.height and amap[y2] is not None and amap[y2] == src + (y2 - y):
                y2 += 1
            aligned.paste(A.crop((0, src, w, src + (y2 - y))), (0, y))
        y = y2
    diff = ImageChops.difference(aligned, B).convert("L").point(lambda v: 255 if v > threshold else 0)
    mask = ImageChops.lighter(diff, newrows)
    changed = sum(mask.histogram()[255:]) / (w * B.height) * 100
    soft = mask.filter(ImageFilter.MaxFilter(9))  # 小さな変化も見えるよう少し太らせる
    base = Image.blend(B, Image.new("RGB", B.size, (255, 255, 255)), 0.65)
    red = Image.new("RGB", B.size, (230, 40, 60))
    Image.composite(red, base, soft.point(lambda v: 170 if v else 0)).save(out_p)
    return round(changed, 2), (A.width, A.height), (B.width, B.height)


EMBED = {}  # 1ファイル版：同じ画像は1回だけ埋め込む（rel → データURI）


def img_src(d, rel, embed):
    """<img> の属性を返す。1ファイル版では data-k で参照し、最後に script で src を入れる。"""
    if not embed:
        return f'src="{html.escape(rel)}"'
    if rel not in EMBED:
        from PIL import Image
        im = Image.open(d / rel).convert("RGB")
        if im.width > 700:
            im = im.resize((700, round(im.height * 700 / im.width)))
        if im.height > 16000:  # JPEG の上限に収める
            im = im.crop((0, 0, im.width, 16000))
        buf = io.BytesIO(); im.save(buf, "JPEG", quality=72, optimize=True)
        EMBED[rel] = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    return f'data-k="{html.escape(rel)}"'


def cmd_report(a):
    d = Path(a.dir) if a.dir else default_dir()
    m = load_manifest(d)
    if not m["pages"]:
        sys.exit("まだ撮影がありません。先に snap before / snap after を流してください")
    (d / "diff").mkdir(exist_ok=True)
    title = a.title or f"UI 前後比較 — {d.name.replace('ui-diff-', '')}"
    sections, summary = [], []
    for label, ent in m["pages"].items():
        vps = [v for v in ent["before"] if v in ent["after"]]
        missing = sorted(set(ent["before"]) ^ set(ent["after"]))
        blocks = []
        for v in vps:
            bf, af = ent["before"][v]["file"], ent["after"][v]["file"]
            df = f"diff/{label}-{v}.png"
            pct, sa, sb = make_diff(d / bf, d / af, d / df)
            vname = VIEWPORTS.get(v, {}).get("name", v)
            hnote = ""
            if sa[1] != sb[1]:
                dh = sb[1] - sa[1]
                hnote = f"・ページの長さ {'+' if dh > 0 else ''}{dh}px"
            level = "大" if pct >= 15 else "中" if pct >= 3 else "小" if pct > 0.05 else "なし"
            summary.append((label, vname, pct, level, hnote))
            bid = f"{label}-{v}"
            blocks.append(f"""
<div class="vp {'narrow' if VIEWPORTS.get(v, {}).get('mobile') or v in ('ios', 'custom') else ''}" id="{html.escape(bid)}">
  <div class="vphead"><h3>{html.escape(vname)}</h3>
    <span class="chip lv-{level}">変化 {level}・{pct}%{html.escape(hnote)}</span>
    <div class="tabs" role="tablist">
      <button class="on" data-mode="side">並べる</button>
      <button data-mode="slider">スライダー</button>
      <button data-mode="diff">違いを色付け</button>
    </div></div>
  <div class="mode side on"><figure><figcaption>前</figcaption><img loading="lazy" {img_src(d, bf, a.embed)}"></figure>
    <figure><figcaption>後</figcaption><img loading="lazy" {img_src(d, af, a.embed)}"></figure></div>
  <div class="mode slider"><div class="sl" style="--p:50%">
    <img loading="lazy" {img_src(d, af, a.embed)}"><div class="sl-before"><img loading="lazy" {img_src(d, bf, a.embed)}"></div>
    <div class="sl-bar"></div><input type="range" min="0" max="100" value="50" aria-label="前と後の境目"></div>
    <p class="hint">左が「前」、右が「後」。つまみを左右に動かして見比べます</p></div>
  <div class="mode diff"><figure><figcaption>後（赤＝前から変わった所）</figcaption><img loading="lazy" {img_src(d, df, a.embed)}"></figure></div>
  <p class="src">前: {html.escape(ent['before'][v]['url'])}（{ent['before'][v]['at']}）<br>後: {html.escape(ent['after'][v]['url'])}（{ent['after'][v]['at']}）</p>
</div>""")
        warn = f'<p class="warn">片方しか無い画面サイズ: {", ".join(missing)}（同じサイズで撮り直すと比べられます）</p>' if missing else ""
        note = f'<p class="note">{html.escape(ent["note"])}</p>' if ent.get("note") else ""
        sections.append(f'<section><h2 id="p-{html.escape(label)}">{html.escape(label)}</h2>{note}{warn}{"".join(blocks)}</section>')
    rows = "".join(f'<tr><td><a href="#p-{html.escape(l)}">{html.escape(l)}</a></td><td>{html.escape(vn)}</td>'
                   f'<td><span class="chip lv-{lv}">{lv}</span></td><td>{p}%{html.escape(hn)}</td></tr>'
                   for l, vn, p, lv, hn in summary)
    doc = TEMPLATE.replace("{{TITLE}}", html.escape(title)).replace("{{ROWS}}", rows) \
        .replace("{{SECTIONS}}", "".join(sections)) \
        .replace("{{GEN}}", datetime.datetime.now().strftime("%Y-%m-%d %H:%M")) \
        .replace("{{EMBED}}", ("const IMG=" + json.dumps(EMBED) + ";document.querySelectorAll('img[data-k]')"
                               ".forEach(i=>i.src=IMG[i.dataset.k]);") if a.embed else "")
    out = d / ("report-share.html" if a.embed else "report.html")
    out.write_text(doc)
    print(f"レポート: {out}")
    for l, vn, p, lv, hn in summary:
        print(f"  {l} / {vn}: 変化 {lv}（{p}%）{hn}")


TEMPLATE = """<!doctype html><html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{{TITLE}}</title>
<style>
:root{--bg:#f6f5f2;--card:#fff;--ink:#1d1d1f;--sub:#6b6b70;--line:#e3e1dc;--acc:#2b59c3}
@media (prefers-color-scheme:dark){:root{--bg:#161618;--card:#202023;--ink:#ececef;--sub:#9a9aa2;--line:#34343a;--acc:#8aa8ff}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,"Hiragino Sans",sans-serif}
header,main{max-width:1500px;margin:0 auto;padding:24px}h1{font-size:22px;margin:0 0 4px}.meta{color:var(--sub);font-size:13px}
table{border-collapse:collapse;margin-top:16px;background:var(--card);border-radius:10px;overflow:hidden}
td,th{padding:8px 14px;border-bottom:1px solid var(--line);text-align:left;font-size:14px}th{color:var(--sub);font-weight:500}
a{color:var(--acc)}section{margin-top:36px}h2{font-size:19px;border-bottom:2px solid var(--line);padding-bottom:6px}
.note{background:var(--card);border-left:4px solid var(--acc);padding:10px 14px;border-radius:6px;white-space:pre-wrap}
.warn{color:#b35c00}.vp{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin:16px 0}
.vphead{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin-bottom:12px}.vphead h3{margin:0;font-size:16px}
.chip{font-size:12px;padding:2px 10px;border-radius:99px;background:var(--line)}
.lv-大{background:#ffd9d9;color:#8a1020}.lv-中{background:#ffecc7;color:#7a4b00}.lv-小{background:#dff1e3;color:#1d6b33}.lv-なし{color:var(--sub)}
.tabs{margin-left:auto;display:flex;gap:4px}.tabs button{border:1px solid var(--line);background:transparent;color:var(--ink);padding:5px 12px;border-radius:8px;cursor:pointer;font:inherit;font-size:13px}
.tabs button.on{background:var(--acc);color:#fff;border-color:var(--acc)}
.mode{display:none}.mode.on{display:block}.side.on{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:start}
figure{margin:0}figcaption{font-size:13px;color:var(--sub);margin-bottom:4px;font-weight:600}
img{max-width:100%;display:block;border:1px solid var(--line);border-radius:6px}
.sl{position:relative;max-width:900px;margin:0 auto}.narrow .sl,.narrow .diff figure{max-width:420px;margin:0 auto}.narrow .side.on{max-width:900px}.sl>img{width:100%}
.sl-before{position:absolute;inset:0;overflow:hidden;clip-path:inset(0 calc(100% - var(--p)) 0 0)}.sl-before img{width:100%}
.sl-bar{position:absolute;top:0;bottom:0;left:var(--p);width:2px;background:var(--acc);pointer-events:none}
.sl input{position:sticky;bottom:12px;width:100%;margin-top:8px}.hint,.src{color:var(--sub);font-size:12px}
@media (max-width:800px){.side.on{grid-template-columns:1fr}.tabs{margin-left:0}}
</style></head><body>
<header><h1>{{TITLE}}</h1><div class="meta">作成 {{GEN}}・変化の％は画素の違いの割合（目安。大＝15%以上／中＝3%以上）</div>
<table><tr><th>画面</th><th>サイズ</th><th>変化</th><th>詳細</th></tr>{{ROWS}}</table></header>
<main>{{SECTIONS}}</main>
<script>
{{EMBED}}
document.querySelectorAll('.vp').forEach(vp=>{
  vp.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>{
    vp.querySelectorAll('.tabs button').forEach(x=>x.classList.toggle('on',x===b));
    vp.querySelectorAll('.mode').forEach(x=>x.classList.toggle('on',x.classList.contains(b.dataset.mode)));});
  const r=vp.querySelector('.sl input'),s=vp.querySelector('.sl');
  if(r)r.oninput=()=>s.style.setProperty('--p',r.value+'%');
});
</script></body></html>"""


def main():
    ap = argparse.ArgumentParser(description="UI の前後スクショ比較レポート")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("snap"); s.add_argument("phase", choices=["before", "after"]); s.add_argument("target")
    s.add_argument("--label"); s.add_argument("--dir"); s.add_argument("--viewports", default="mobile,desktop")
    s.add_argument("--wait", type=int, default=800, help="撮る前に待つミリ秒"); s.add_argument("--timeout", type=int, default=45)
    s.add_argument("--no-full", action="store_true", help="ページ全体でなく最初の1画面だけ撮る")
    s = sub.add_parser("add"); s.add_argument("phase", choices=["before", "after"]); s.add_argument("image")
    s.add_argument("--label", required=True); s.add_argument("--viewport", default="custom"); s.add_argument("--source"); s.add_argument("--dir")
    s = sub.add_parser("note"); s.add_argument("label"); s.add_argument("text"); s.add_argument("--dir")
    s = sub.add_parser("report"); s.add_argument("--dir"); s.add_argument("--title")
    s.add_argument("--embed", action="store_true", help="画像を HTML に埋め込んで1ファイルにする（送る・共有する用）")
    a = ap.parse_args()
    {"snap": cmd_snap, "add": cmd_add, "note": cmd_note, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    main()
