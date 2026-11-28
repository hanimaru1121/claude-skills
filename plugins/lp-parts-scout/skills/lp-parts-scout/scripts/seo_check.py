#!/usr/bin/env python3
"""LP の SEO を「実装前→実装後」で比べて、落ちていないかを判定する。

使い方:
  記録   python3 seo_check.py snap <URL かHTMLファイル> <出力.json> [--lighthouse] [--runs N]
  判定   python3 seo_check.py diff <before.json> <after.json> [--md 出力.md]

- snap は title・meta・見出し・本文の文字数・構造化データ・alt・リンク・hreflang などを取り出す。
  --lighthouse を付けると npx lighthouse（モバイル）で Performance・SEO の点数と LCP・CLS も取る（URL のときだけ）。
  --runs N で N 回計測して中央値を使う（Performance はぶれるので3回推奨）。
- diff は判定を出す。終了コード 0=悪化なし、2=悪化あり（直す）。もともと弱い点は「提案」として別に並べる。
- 標準ライブラリだけで動く（--lighthouse を使うときだけ Node.js の npx と Chrome が要る）。
"""
import json
import re
import shutil
import statistics
import subprocess
import sys
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urlparse

LIGHTHOUSE = "lighthouse@12"
SKIP_TAGS = {"script", "style", "noscript", "template", "svg"}


class Collector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.meta = {}
        self.links = []          # <link rel=...>
        self.headings = []       # (tag, text)
        self.imgs = []           # alt or None
        self.anchors = []        # href
        self.ids = []
        self.jsonld = []
        self.text = []
        self._skip = 0
        self._in_title = False
        self._h = None
        self._h_text = []
        self._in_jsonld = False
        self._jsonld_buf = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.append(a["id"])
        if tag == "script" and (a.get("type") or "").lower() == "application/ld+json":
            self._in_jsonld = True
            self._jsonld_buf = []
        if tag in SKIP_TAGS:
            self._skip += 1
        if tag == "title":
            self._in_title = True
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key:
                self.meta[key] = a.get("content") or ""
        elif tag == "link":
            self.links.append({"rel": (a.get("rel") or "").lower(), "href": a.get("href") or "",
                               "hreflang": a.get("hreflang") or ""})
        elif tag in ("h1", "h2", "h3"):
            self._h = tag
            self._h_text = []
        elif tag == "img":
            self.imgs.append(a.get("alt"))
        elif tag == "a" and a.get("href"):
            self.anchors.append(a["href"])

    def handle_endtag(self, tag):
        if tag == "script" and self._in_jsonld:
            self._in_jsonld = False
            self.jsonld.append("".join(self._jsonld_buf))
        if tag in SKIP_TAGS and self._skip:
            self._skip -= 1
        if tag == "title":
            self._in_title = False
        if tag == self._h:
            self.headings.append((tag, re.sub(r"\s+", " ", "".join(self._h_text)).strip()))
            self._h = None

    def handle_data(self, data):
        if self._in_jsonld:
            self._jsonld_buf.append(data)
            return
        if self._in_title:
            self.title += data
        if self._skip:
            return
        if self._h:
            self._h_text.append(data)
        self.text.append(data)


def jsonld_types(blocks):
    types = set()

    def walk(x):
        if isinstance(x, dict):
            t = x.get("@type")
            if isinstance(t, list):
                types.update(map(str, t))
            elif t:
                types.add(str(t))
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    for b in blocks:
        try:
            walk(json.loads(b))
        except Exception:
            types.add("(壊れたJSON-LD)")
    return sorted(types)


def load(src):
    if re.match(r"https?://", src):
        req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0 (lp-parts-scout seo_check)"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode(r.headers.get_content_charset() or "utf-8", "replace")
    with open(src, encoding="utf-8", errors="replace") as f:
        return f.read()


def lighthouse(url, runs):
    if not shutil.which("npx"):
        return {"error": "npx が見つからない（Lighthouse には Node.js が要る）。--lighthouse を外せば Lighthouse 以外は記録できる"}
    results = []
    for _ in range(runs):
        cmd = ["npx", "-y", LIGHTHOUSE, url, "--quiet", "--output=json", "--output-path=stdout",
               "--only-categories=performance,seo", "--chrome-flags=--headless=new"]
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
        if p.returncode != 0:
            return {"error": (p.stderr or "")[-300:]}
        d = json.loads(p.stdout)
        au = d["audits"]
        results.append({
            "performance": round(d["categories"]["performance"]["score"] * 100),
            "seo": round(d["categories"]["seo"]["score"] * 100),
            "lcp_s": round(au["largest-contentful-paint"]["numericValue"] / 1000, 2),
            "cls": round(au["cumulative-layout-shift"]["numericValue"], 3),
        })
    return {k: statistics.median(r[k] for r in results) for k in results[0]} | {"runs": runs}


def snap(src, out, use_lh, runs):
    html = load(src)
    c = Collector()
    c.feed(html)
    text = re.sub(r"\s+", "", "".join(c.text))
    # ファイルで渡したときは canonical のドメインを自サイトとみなす。自サイトへの絶対URLはパスにそろえる
    canonical = next((l["href"] for l in c.links if l["rel"] == "canonical"), "")
    host = urlparse(src).netloc if src.startswith("http") else urlparse(canonical).netloc
    internal = set()
    for h in c.anchors:
        if re.match(r"(mailto|tel|javascript|#)", h):
            continue
        u = urlparse(h)
        if not u.netloc:
            internal.add(h)
        elif host and u.netloc == host:
            internal.add((u.path or "/") + (f"?{u.query}" if u.query else "") + (f"#{u.fragment}" if u.fragment else ""))
    internal = sorted(internal)
    data = {
        "source": src,
        "title": c.title.strip(),
        "meta_description": c.meta.get("description", ""),
        "robots": c.meta.get("robots", ""),
        "og_title": c.meta.get("og:title", ""),
        "og_image": c.meta.get("og:image", ""),
        "canonical": next((l["href"] for l in c.links if l["rel"] == "canonical"), ""),
        "hreflang": sorted({l["hreflang"] for l in c.links if l["hreflang"]}),
        "h1": [t for tag, t in c.headings if tag == "h1"],
        "h2": [t for tag, t in c.headings if tag == "h2"],
        "h3": [t for tag, t in c.headings if tag == "h3"],
        "text_chars": len(text),
        "jsonld_types": jsonld_types(c.jsonld),
        "img_total": len(c.imgs),
        "img_no_alt": sum(1 for a in c.imgs if a is None),
        "internal_links": internal,
        "ids": sorted(set(c.ids)),
    }
    if data["text_chars"] < 200:
        data["warning"] = "本文がほぼ空。JavaScript で描画するページの可能性。built-in browser で開いて document.documentElement.outerHTML をファイルに保存し、そのファイルで取り直す"
    if use_lh:
        data["lighthouse"] = lighthouse(src, runs) if src.startswith("http") else {"error": "Lighthouse は URL でだけ計測できる（ローカルならプレビューのサーバーを立てて URL で渡す）"}
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in data.items() if k not in ("internal_links", "ids")}, ensure_ascii=False, indent=2))


def judge(b, a):
    bad, note, weak = [], [], []

    # --- 悪化（直す） ---
    for k, label in (("title", "title"), ("meta_description", "meta description"), ("canonical", "canonical"),
                     ("og_title", "og:title"), ("og_image", "og:image")):
        if b[k] and not a[k]:
            bad.append(f"{label} が消えた")
        elif b[k] != a[k]:
            note.append(f"{label} が変わった: 「{b[k]}」→「{a[k]}」")
    if "noindex" in a["robots"] and "noindex" not in b["robots"]:
        bad.append("robots に noindex が付いた")
    if len(b["h1"]) == 1 and len(a["h1"]) != 1:
        bad.append(f"h1 が {len(a['h1'])} 個になった（1つにする）")
    elif b["h1"] != a["h1"]:
        note.append(f"h1 の文言が変わった: {b['h1']} → {a['h1']}")
    before_h = b["h2"] + b["h3"]
    lost = [h for h in before_h if h and h not in a["h2"] + a["h3"]]
    if before_h and len(lost) / len(before_h) > 0.3:
        bad.append(f"h2/h3 の3割以上が消えた・変わった: {lost}")
    elif lost:
        note.append(f"h2/h3 が消えた・変わった: {lost}")
    if b["text_chars"]:
        r = (a["text_chars"] - b["text_chars"]) / b["text_chars"]
        if r < -0.15:
            bad.append(f"本文が {abs(r):.0%} 減った（{b['text_chars']}→{a['text_chars']}字）")
        elif r < -0.05:
            note.append(f"本文が {abs(r):.0%} 減った（{b['text_chars']}→{a['text_chars']}字）")
    gone = sorted(set(b["jsonld_types"]) - set(a["jsonld_types"]))
    if gone:
        bad.append(f"構造化データが消えた: {gone}")
    if a["img_no_alt"] > b["img_no_alt"]:
        bad.append(f"alt の無い画像が増えた（{b['img_no_alt']}→{a['img_no_alt']}）")
    gone = sorted(set(b["hreflang"]) - set(a["hreflang"]))
    if gone:
        bad.append(f"hreflang が消えた: {gone}")
    gone = sorted(set(b["internal_links"]) - set(a["internal_links"]))
    if gone:
        note.append(f"内部リンクが消えた: {gone}")
    gone = sorted(set(b["ids"]) - set(a["ids"]))
    if gone:
        note.append(f"アンカー（id）が消えた: {gone}（外からリンクされていないか確認）")

    lb, la = b.get("lighthouse") or {}, a.get("lighthouse") or {}
    if "seo" in lb and "seo" in la:
        if la["seo"] <= lb["seo"] - 3:
            bad.append(f"Lighthouse SEO {lb['seo']}→{la['seo']}")
        if la["performance"] <= lb["performance"] - 10:
            bad.append(f"Lighthouse Performance {lb['performance']}→{la['performance']}")
        if la["lcp_s"] > max(2.5, lb["lcp_s"] + 0.5):
            bad.append(f"LCP {lb['lcp_s']}s→{la['lcp_s']}s")
        if la["cls"] > max(0.1, lb["cls"]):
            bad.append(f"CLS {lb['cls']}→{la['cls']}")
    elif lb or la:
        note.append("Lighthouse の数字が片方しか無い（両方 --lighthouse で取り直す）")

    # --- もともと弱い（提案だけ。自動では直さない） ---
    if not b["title"]:
        weak.append("title が無い")
    if not b["meta_description"]:
        weak.append("meta description が無い")
    if not b["canonical"]:
        weak.append("canonical が無い")
    if len(b["h1"]) != 1:
        weak.append(f"h1 が {len(b['h1'])} 個")
    if not b["jsonld_types"]:
        weak.append("構造化データが無い")
    if b["img_total"] and b["img_no_alt"] / b["img_total"] > 0.2:
        weak.append(f"alt の無い画像が多い（{b['img_no_alt']}/{b['img_total']}）")
    if "seo" in lb:
        if lb["seo"] < 90:
            weak.append(f"Lighthouse SEO が {lb['seo']}")
        if lb["performance"] < 50:
            weak.append(f"Lighthouse Performance が {lb['performance']}")
        if lb["lcp_s"] > 4:
            weak.append(f"LCP が {lb['lcp_s']}s")
        if lb["cls"] > 0.25:
            weak.append(f"CLS が {lb['cls']}")
    return bad, note, weak


def diff(bp, ap, md):
    with open(bp, encoding="utf-8") as f:
        b = json.load(f)
    with open(ap, encoding="utf-8") as f:
        a = json.load(f)
    bad, note, weak = judge(b, a)
    verdict = "悪化あり（直してから完了にする）" if bad else "悪化なし"
    lines = [f"# SEO 判定: {verdict}", "", f"- 実装前: {b['source']}", f"- 実装後: {a['source']}", ""]
    for head, items in (("## 悪化（直す）", bad), ("## 注意（意図した変更か確認）", note),
                        ("## もともと弱い（提案だけ・自動では直さない）", weak)):
        lines += [head] + ([f"- {x}" for x in items] or ["- なし"]) + [""]
    out = "\n".join(lines)
    print(out)
    if md:
        with open(md, "w", encoding="utf-8") as f:
            f.write(out)
    sys.exit(2 if bad else 0)


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) >= 3 and args[0] == "snap":
        runs = int(args[args.index("--runs") + 1]) if "--runs" in args else 1
        snap(args[1], args[2], "--lighthouse" in args, runs)
    elif len(args) >= 3 and args[0] == "diff":
        diff(args[1], args[2], args[args.index("--md") + 1] if "--md" in args else None)
    else:
        print(__doc__)
        sys.exit(1)
