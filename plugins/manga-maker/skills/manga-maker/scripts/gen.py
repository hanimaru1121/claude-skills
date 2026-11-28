"""spec.py の全コマを同じフォルダの imagegen.sh（Codex CLI＝ChatGPT プランの枠）で生成する。
使い方:
  python3 gen.py <spec.py>                 # まだ無いコマだけ作る
  ONLY=2c,4a python3 gen.py <spec.py>      # 指定したコマだけ作り直す
  PARALLEL=3 python3 gen.py <spec.py>      # 同時に投げる数（既定4）
各コマには cast に挙げた人物の設定画だけを参考に渡す（出ない人物の設定画は渡さない）。"""
import os, sys, subprocess, concurrent.futures as cf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from manga_lib import load_spec, iter_panels, best_ratio

TOOL = os.environ.get("MANGA_IMAGEGEN") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "imagegen.sh")
spec = load_spec(sys.argv[1])
os.chdir(spec.DIR)
os.makedirs("panels", exist_ok=True)
only = [x for x in os.environ.get("ONLY", "").split(",") if x]

def build(p, w, h):
    cast = p.get("cast", [])
    chars = [spec.CHARACTERS[c] for c in cast if c in spec.CHARACTERS]
    refs = []
    for c in chars:
        if c.get("sheet") and c["sheet"] not in refs:
            refs.append(c["sheet"])
    who = " ".join(c["desc"] for c in chars)
    if cast:
        people = (f"Characters in this panel ONLY: {', '.join(cast)}. Keep them exactly as in the reference sheets. {who} "
                  "Do NOT add any other named character from the reference sheets. Background extras only if the prompt asks for them. ")
    else:
        people = "No main characters in this panel. "
    prompt = (f"Single panel for a comic. Art style: {spec.STYLE} Setting: {spec.SETTING} {people}"
              f"Scene: {p['prompt']} "
              + (f"STATE OF THE SCENE (must be respected): {p['state']} " if p.get("state") else "")
              + "ABSOLUTELY NO TEXT: no letters, numbers, speech bubbles, captions, or writing on signs/menus/screens. "
              + "Leave clean empty space where speech bubbles will go (" + ", ".join(
                  {"tl": "upper-left", "tr": "upper-right", "bl": "lower-left", "br": "lower-right"}.get(b.get("pos", "tr"), "upper-right")
                  for b in p.get("bubbles", [])) + ").")
    return refs, prompt, best_ratio(w, h)

jobs = []
for i, row, p, w, h in iter_panels(spec):
    out = f"panels/{p['id']}.png"
    if only and p["id"] not in only:
        continue
    if not only and os.path.exists(out):
        continue
    refs, prompt, ratio = build(p, w, h)
    jobs.append((out, ratio, refs, prompt))

def run(j):
    out, ratio, refs, prompt = j
    if os.path.exists(out):
        os.remove(out)
    cmd = [TOOL, "-o", out, "-a", ratio, "-c"]
    for r in refs:
        cmd += ["-r", r]
    res = subprocess.run(cmd + [prompt], capture_output=True, text=True)
    return out, res.returncode, (res.stdout + res.stderr).strip().splitlines()[-4:]

if os.environ.get("DRY"):
    for out, ratio, refs, prompt in jobs:
        print(f"--- {out} ratio={ratio} refs={refs}\n{prompt}\n")
    sys.exit()
print(f"{len(jobs)} コマを生成します")
last = []
with cf.ThreadPoolExecutor(int(os.environ.get("PARALLEL", "4"))) as ex:
    for out, rc, tail in ex.map(run, jobs):
        print(out, "OK" if rc == 0 else "FAIL", flush=True)
        if rc != 0:
            print("\n".join(tail))
        else:
            last = tail
print("\n".join(l for l in last if l.startswith(("利用枠", "残りの目安"))))
