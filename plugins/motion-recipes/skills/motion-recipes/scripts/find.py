#!/usr/bin/env python3
"""motion-recipes の作例検索。

作例集はこのプラグインに入っていない。公開されている作例集
（https://github.com/yihui-dev/awesome-opus5-5-videos ・各プロンプトの権利は各作者）を、
使う人が自分の手元に取ってきて使う。置き場所は既定で ~/.cache/motion-recipes/library
（環境変数 MOTION_RECIPES_LIB で変えられる）。

  find.py --setup                    作例集を手元に取ってくる（git clone・初回だけ）
  find.py --update                   作例集を最新に（git pull）
  find.py cocktail recipe            キーワード（英語）で上位を表示
  find.py --cat motion --tag shader  種類・技術タグで絞る
  find.py --show <slug>              1件のプロンプト全文と、作者・元投稿
  find.py --stats                    種類・タグの件数
"""
import argparse, json, os, shutil, subprocess, sys
from collections import Counter
from pathlib import Path

REPO = "https://github.com/yihui-dev/awesome-opus5-5-videos.git"
LIB = Path(os.environ.get("MOTION_RECIPES_LIB") or Path.home() / ".cache" / "motion-recipes" / "library")
DATA = LIB / "data" / "videos.json"


def load():
    if not DATA.exists():
        sys.exit(
            f"作例集が手元にない: {LIB}\n"
            "取ってくるには: python3 find.py --setup（git が要る。作例はそれぞれの作者のもの）"
        )
    return json.loads(DATA.read_text())


def score(v, words):
    text = " ".join([v.get("prompt") or "", v["category"], " ".join(v["tech_tags"])]).lower()
    return sum(text.count(w) for w in words) + sum(2 for w in words if w in v["tech_tags"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("words", nargs="*")
    ap.add_argument("--cat", choices=["motion", "3d", "explainer", "interactive"])
    ap.add_argument("--tag", action="append", default=[], help="canvas/svg/threejs/shader/gsap/css/audio/particles/...")
    ap.add_argument("--remake", action="store_true", help="動く再現版の見本があるものだけ")
    ap.add_argument("--full", action="store_true", help="プロンプトが全文公開のものだけ")
    ap.add_argument("-n", type=int, default=10)
    ap.add_argument("--show")
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--setup", action="store_true")
    ap.add_argument("--update", action="store_true")
    a = ap.parse_args()

    if a.setup:
        if DATA.exists():
            print(f"もうある: {LIB}（最新にするなら --update）")
            return
        if not shutil.which("git"):
            sys.exit("git が見つからない。git を入れてから、もう一度 --setup")
        LIB.parent.mkdir(parents=True, exist_ok=True)
        sys.exit(subprocess.call(["git", "clone", "--depth", "1", "-q", REPO, str(LIB)]))
    if a.update:
        load()
        sys.exit(subprocess.call(["git", "-C", str(LIB), "pull", "--ff-only", "-q"]))

    d = load()
    if a.stats:
        print("種類:", dict(Counter(v["category"] for v in d)))
        print("タグ:", dict(Counter(t for v in d for t in v["tech_tags"]).most_common()))
        print(f"全{len(d)}件・再現版あり{sum(v['has_remake'] for v in d)}・一部のみ{sum(v['prompt_partial'] for v in d)}")
        return
    if a.show:
        v = next((v for v in d if v["slug"] == a.show), None)
        if not v:
            sys.exit(f"見つからない: {a.show}")
        print(f"{v['slug']}  [{v['category']}] {' '.join(v['tech_tags'])}  by @{v['author']}")
        print(f"見る: {v['skillry_url']}\n元投稿: {v['post_url']}" + ("\n※プロンプトは一部のみ" if v["prompt_partial"] else ""))
        print("※このプロンプトは作者のもの。技法を借りて、文はそのまま使わない")
        print("\n" + (v.get("prompt") or "(プロンプト未公開)"))
        return

    words = [w.lower() for w in a.words]
    rows = [v for v in d
            if (not a.cat or v["category"] == a.cat)
            and all(t in v["tech_tags"] for t in a.tag)
            and (not a.remake or v["has_remake"])
            and (not a.full or not v["prompt_partial"])]
    if words:
        rows = [(score(v, words), v) for v in rows]
        rows = [v for s, v in sorted(rows, key=lambda x: -x[0]) if s > 0]
    for v in rows[: a.n]:
        p = (v.get("prompt") or "").replace("\n", " ")
        print(f"- {v['slug']}  [{v['category']}] {','.join(v['tech_tags'])}{'  (一部)' if v['prompt_partial'] else ''}")
        print(f"    {p[:220]}{'…' if len(p) > 220 else ''}")
    print(f"\n{len(rows)}件中{min(len(rows), a.n)}件。全文は --show <slug>")


if __name__ == "__main__":
    main()
