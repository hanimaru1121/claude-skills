"""モーションコミックの書き出し。spec.py の絵と吹き出しに動きを付ける（追加費用0円）。
使い方:
  python3 motion.py <spec.py>              # motion.html（スクロールすると1コマずつ動き出す Web 版）
  python3 motion.py <spec.py> --video      # motion.mp4（縦1080x1920・30fps。TikTok/リール用）
  python3 motion.py <spec.py> --video --frame 3.2   # その秒の1枚だけ frame.png に（確認用）

各コマの "motion" で動きを指定する（省略時は ゆっくり寄る＋吹き出しが順にポンと出る）:
  "motion": {
    "cam": "zoom_in" | "zoom_out" | "pan_left" | "pan_right" | "still",
    "fx": ["shake", "flash", "pulse", "bob"],    # 揺れ（叫びの吹き出しが出た瞬間）/最初に白く光る/脈打つ/ふわふわ
    "sparkles": [[70, 30]],                       # キラッ（コマ内の位置 % で x, y）
    "drops": [[40, 25]],                          # 汗のしずくが落ちる（位置 %）
    "dur": 4.5,                                   # このコマの秒数（省略時は吹き出しの数から自動）
    "clip": "panels/k3.mp4",                      # AI 動画サービスで作った動画を使うときは、絵の代わりにこの動画
    "blink": "panels/k1_blink.png",               # 瞬き：目を閉じた版の絵（imagegen.sh -e で元のコマを編集）。ときどき一瞬だけ差し替える
    "mouth": "panels/k3_mouth.png",               # 口パク：口だけ開け閉めを逆にした版の絵。セリフの吹き出しが出ている間、交互に差し替える
    "blink_at": [0.8, 3.1],                       # 瞬きの秒（省略時は 0.8秒ごろから約2.4秒おき）
    "talk": [[0.5, 1.0]]                          # 口パクする [開始秒, 長さ]（省略時は say/shout の吹き出しが出てから0.9秒）
  }
  吹き出しごとに "at": 1.2 で出る秒を指定できる（省略時は 0.5秒＋0.9秒ずつ）。
  blink/mouth の絵は、元の絵と見比べて「変わった所（顔）だけ」を元の絵に重ねて使う（panels/.face/ に保存）。
  編集で絵全体が少しずれても、背景はちらつかない。顔のずれは panels/.face/*-check.png（左＝元・右＝重ねた版）で目で確かめる。"""
import os, sys, json, subprocess, shutil, html as H
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from manga_lib import load_spec, iter_panels, make_css, bubble, esc, find_chrome

spec = load_spec(sys.argv[1])
D = spec.DIR
VIDEO = "--video" in sys.argv
FRAME = float(sys.argv[sys.argv.index("--frame") + 1]) if "--frame" in sys.argv else None
FPS = 30
C = spec.COLOR

def face_patch(pid, rel):
    """編集した絵（目を閉じた版など）から、元の絵と違う所だけを切り出して元の絵に重ねた版を作る。
    戻り値は HTML から見たパス（panels/.face/…）。作れなければ None。"""
    import numpy as np
    from PIL import Image, ImageFilter, ImageDraw
    src, alt = os.path.join(D, "panels", pid + ".png"), os.path.join(D, rel)
    if not os.path.exists(alt):
        print(f"！ {pid}: {rel} が無いので、この動きは飛ばします"); return None
    name = os.path.splitext(os.path.basename(rel))[0]
    out_rel = f"panels/.face/{name}.png"; out = os.path.join(D, out_rel)
    if os.path.exists(out) and os.path.getmtime(out) > max(os.path.getmtime(src), os.path.getmtime(alt)):
        return out_rel
    A = Image.open(src).convert("RGB"); B = Image.open(alt).convert("RGB")
    if B.size != A.size:
        print(f"！ {name}: 大きさが元の絵と違う（{B.size} → {A.size} に合わせる）。ずれやすいので check 画像をよく見る")
        B = B.resize(A.size, Image.LANCZOS)
    # 絵全体が数ピクセルずれていたら、いちばん合う位置に戻す（1/4 に縮めて ±16px を総当たり）
    sm = lambda im: np.asarray(im.convert("L").resize((A.width // 4, A.height // 4)), float)
    a4, b4 = sm(A), sm(B)
    best = min(((np.abs(a4[4:-4, 4:-4] - np.roll(b4, (dy, dx), (0, 1))[4:-4, 4:-4]).mean(), dx, dy)
                for dx in range(-4, 5) for dy in range(-4, 5)))
    if best[1] or best[2]:
        B = Image.fromarray(np.roll(np.asarray(B), (best[2] * 4, best[1] * 4), (0, 1)))
    # 違う所（ぼかしてから大きく変わった所）を囲む
    d = np.abs(np.asarray(A.convert("L"), float) - np.asarray(B.convert("L"), float))
    d = np.asarray(Image.fromarray(d.clip(0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(6)), float)
    ys, xs = np.nonzero(d > 28)
    if len(xs) < 50:
        print(f"！ {name}: 元の絵とほとんど違いが無い（編集が効いていない）。この動きは飛ばします"); return None
    x0, x1 = np.percentile(xs, [0.5, 99.5]); y0, y1 = np.percentile(ys, [0.5, 99.5])
    pad = 0.12 * max(x1 - x0, y1 - y0) + 12
    x0, y0 = max(0, int(x0 - pad)), max(0, int(y0 - pad))
    x1, y1 = min(A.width, int(x1 + pad)), min(A.height, int(y1 + pad))
    area = (x1 - x0) * (y1 - y0) / (A.width * A.height)
    mask = Image.new("L", A.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((x0 + pad / 2, y0 + pad / 2, x1 - pad / 2, y1 - pad / 2), radius=int(pad), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(pad / 3))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    Image.composite(B, A, mask).save(out)
    # 目で確かめる用：左＝元、右＝重ねた版（重ねた範囲を少し広めに切り出す）
    box = (max(0, x0 - 40), max(0, y0 - 40), min(A.width, x1 + 40), min(A.height, y1 + 40))
    P = Image.open(out); cw = box[2] - box[0]
    chk = Image.new("RGB", (cw * 2 + 10, box[3] - box[1]), "white")
    chk.paste(A.crop(box), (0, 0)); chk.paste(P.crop(box), (cw + 10, 0))
    chk.save(os.path.join(D, f"panels/.face/{name}-check.png"))
    print(f"{name}: 変わった範囲 x{x0}-{x1} y{y0}-{y1}（絵の{area:.0%}）" + (f"・ずれ補正 {best[1]*4},{best[2]*4}px" if best[1] or best[2] else ""))
    if area > 0.35:
        print(f"！ {name}: 顔以外も大きく変わっています。編集をやり直すのがおすすめ（check 画像を確認）")
    return out_rel

def talk_windows(m, bs, ats):
    if "talk" in m:
        return m["talk"]
    w = [[ats[k], 0.9] for k, b in enumerate(bs) if b.get("style") in ("say", "shout")]
    return w or ([[ats[0], 0.9]] if ats else [[0.4, 0.9]])

ORIGIN = {"tl": "10% 10%", "tr": "90% 10%", "bl": "10% 90%", "br": "90% 90%"}
panels = []
for i, row, p, w, h in iter_panels(spec):
    m = dict(p.get("motion", {}))
    bs = p.get("bubbles", [])
    ats = [b.get("at", 0.5 + 0.9 * k) for k, b in enumerate(bs)]
    dur = m.get("dur", (max(ats) if ats else 0) + 2.2)
    for key in ("blink", "mouth"):
        if m.get(key) and not m.get("clip"):
            m[key] = face_patch(p["id"], m[key])
        else:
            m.pop(key, None)
    if m.get("blink"):
        m["blink_at"] = m.get("blink_at") or [round(0.8 + 0.25 * (i % 3) + 2.4 * j, 2) for j in range(int(dur / 2.4) + 1) if 0.8 + 0.25 * (i % 3) + 2.4 * j < dur - 0.3]
    if m.get("mouth"):
        m["talk"] = talk_windows(m, bs, ats)
    panels.append(dict(id=p["id"], w=w, h=h, m=m, bs=bs, ats=ats, dur=dur,
                       shout=[ats[k] for k, b in enumerate(bs) if b.get("style") == "shout"]))

def panel_div(k, P):
    m = P["m"]
    media = (f"<video src='{m['clip']}' muted playsinline preload='auto'></video>" if m.get("clip")
             else f"<img src='panels/{P['id']}.png'>"
             + "".join(f"<img class='alt {key}' src='{m[key]}'>" for key in ("blink", "mouth") if m.get(key)))
    out = [f"<div class='panel mp' id='p{k}' style='width:{P['w']}px;height:{P['h']}px'><div class='cam'>{media}</div>"]
    for x, y in m.get("sparkles", []):
        out.append(f"<div class='spk' style='left:{x}%;top:{y}%'>✦</div>")
    for x, y in m.get("drops", []):
        out.append(f"<div class='drop' style='left:{x}%;top:{y}%'></div>")
    out.append("<div class='flash'></div>")
    for b in P["bs"]:
        out.append(f"<div class='bw' style='transform-origin:{ORIGIN.get(b.get('pos','tr'))}'>{bubble(b, P['h'], P['w'])}</div>")
    out.append("</div>")
    return "".join(out)

MCSS = """
.mp{position:relative;overflow:hidden}
.mp .cam{position:absolute;inset:0;will-change:transform}
.mp .cam img,.mp .cam video{width:100%;height:100%;object-fit:cover;display:block}
.mp .cam img.alt{position:absolute;inset:0;opacity:0}
.bw{position:absolute;inset:0;pointer-events:none;opacity:0;z-index:3}
.spk{position:absolute;z-index:2;color:#fff7c2;font-size:34px;text-shadow:0 0 8px #ffd54a,0 0 2px #fff;transform:translate(-50%,-50%) scale(0);opacity:0}
.drop{position:absolute;z-index:2;width:10px;height:14px;background:#bfe6ff;border:2px solid #3a7bd5;border-radius:50% 50% 50% 50%/60% 60% 40% 40%;opacity:0}
.flash{position:absolute;inset:0;background:#fff;opacity:0;z-index:4;pointer-events:none}
"""

# 時刻 t（そのコマの開始からの秒）→ 見た目。Web 版も動画も同じ関数で描く。
JS = """
const PANELS = %s;
const ease = x => 1 - Math.pow(1 - Math.min(Math.max(x,0),1), 3);
function pop(x){ if (x<=0) return [0,0.6]; if (x<0.18) return [x/0.18, 0.6+0.55*x/0.18]; if (x<0.3) return [1, 1.15-0.15*(x-0.18)/0.12]; return [1,1]; }
function renderPanel(k, t){
  const P = PANELS[k], el = document.getElementById('p'+k), m = P.m, fx = m.fx || [];
  const cam = el.querySelector('.cam'); const q = ease(t / P.dur);
  let s = 1, tx = 0, ty = 0;
  const c = m.cam || 'zoom_in';
  if (c==='zoom_in') s = 1 + 0.07*q; else if (c==='zoom_out') s = 1.08 - 0.07*q;
  else if (c==='pan_left'){ s = 1.1; tx = 4 - 8*q; } else if (c==='pan_right'){ s = 1.1; tx = -4 + 8*q; }
  if (fx.includes('pulse')) s += 0.015*Math.sin(t*9);
  if (fx.includes('bob')) ty += 0.8*Math.sin(t*2.4);
  let sx = 0, sy = 0;
  if (fx.includes('shake')) for (const a of (P.shout.length ? P.shout : [0.4])) { const d = t - a; if (d>=0 && d<0.55){ const k2 = 1-d/0.55; sx += 7*k2*Math.sin(d*90); sy += 5*k2*Math.cos(d*77);} }
  cam.style.transform = `translate(${tx}%%,${ty}%%) scale(${s})`;
  el.style.transform = `translate(${sx}px,${sy}px)`;
  // 瞬き：blink_at の秒から 0.13秒だけ目を閉じた絵。口パク：talk の間、0.11秒ごとに口の絵と交互
  const bl = cam.querySelector('img.blink'), mo = cam.querySelector('img.mouth');
  if (bl) bl.style.opacity = (m.blink_at || []).some(a => t >= a && t < a + 0.13) ? 1 : 0;
  if (mo) mo.style.opacity = (m.talk || []).some(([a, d]) => t >= a && t < a + d && Math.floor((t - a) / 0.11) %% 2 === 0) ? 1 : 0;
  const vid = cam.querySelector('video'); if (vid && window.__frameMode) { try { vid.currentTime = Math.min(t, (vid.duration||99)-0.05); } catch(e){} }
  el.querySelectorAll('.bw').forEach((b,i) => { const [o,sc] = pop(t - P.ats[i]); b.style.opacity = o; b.style.transform = `scale(${sc})`; });
  el.querySelectorAll('.spk').forEach((sp,i) => { const d = (t - 0.8 - i*0.35) %% 1.6; const v = d<0?0:Math.sin(Math.PI*Math.min(d/0.8,1)); sp.style.opacity = v; sp.style.transform = `translate(-50%%,-50%%) scale(${0.3+0.9*v}) rotate(${d*90}deg)`; });
  el.querySelectorAll('.drop').forEach((dr,i) => { const d = (t - 0.3 - i*0.5) %% 1.4; const v = d<0?0:d; dr.style.opacity = v<1.0 ? (v<0.15? v/0.15 : 1-(v-0.15)/0.85) : 0; dr.style.transform = `translateY(${v*26}px)`; });
  el.querySelector('.flash').style.opacity = fx.includes('flash') ? Math.max(0, 1 - t/0.35) : 0;
}
"""

def write(path, s):
    open(path, "w").write(s)

if not VIDEO:
    # Web 版：縦に並べ、画面に入ったコマから動き出す（タップでもう一度）
    body = [f"<div class='head'>" + (f"<span class='s'>{esc(spec.SERIES)}</span>" if spec.SERIES else "") + f"<h1>{esc(spec.TITLE)}</h1></div>"]
    for k, P in enumerate(panels):
        body.append(f"<div class='slot' style='width:{P['w']}px'>{panel_div(k, P)}</div>")
    if spec.SUMMARY:
        body.append(f"<div class='sum'><h2>{esc(spec.SUMMARY_TITLE)}</h2><ul>" + "".join(f"<li><b>{esc(a)}</b>{esc(b)}</li>" for a, b in spec.SUMMARY) + "</ul></div>")
    doc = f"""<!doctype html><html lang='ja'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>{H.escape(spec.TITLE)}</title><style>{make_css(C)}{MCSS}
body{{width:auto;overflow:auto;background:#f4f1ea}} .wrap{{width:680px;margin:0 auto;background:#fff;padding:18px 40px 40px;transform-origin:top center}}
.slot{{margin:0 auto 14px}} .mp{{border:2.5px solid #111;cursor:pointer}} .sum{{margin-top:8px}}
</style></head><body><div class='wrap' id='wrap'>{''.join(body)}</div>
<script>{JS % json.dumps(panels)}
const start = {{}};
function fit(){{ const w = document.getElementById('wrap'); const s = Math.min(1, window.innerWidth/680); w.style.transform = `scale(${{s}})`; }}
fit(); addEventListener('resize', fit);
PANELS.forEach((P,k)=>renderPanel(k,0));
const io = new IntersectionObserver(es => es.forEach(e => {{ const k = +e.target.id.slice(1); if (e.isIntersecting && start[k]===undefined) {{ start[k] = performance.now(); const v=e.target.querySelector('video'); if(v){{v.currentTime=0;v.play();}} }} }}), {{threshold: 0.6}});
document.querySelectorAll('.mp').forEach(el => {{ io.observe(el); el.addEventListener('click', () => {{ start[+el.id.slice(1)] = performance.now(); const v=el.querySelector('video'); if(v){{v.currentTime=0;v.play();}} }}); }});
(function loop(now){{ for (const k in start) renderPanel(+k, (now - start[k])/1000); requestAnimationFrame(loop); }})(performance.now());
</script></body></html>"""
    write(os.path.join(D, "motion.html"), doc)
    print("motion.html")
    sys.exit()

# ---- 動画版：縦 1080x1920。1コマずつ中央に大きく出す ----
VW, VH = 540, 960
INTRO, OUTRO, FADE = 1.6, (3.5 if spec.SUMMARY else 1.0), 0.25
timeline, t0 = [], INTRO
for k, P in enumerate(panels):
    timeline.append((t0, P["dur"])); t0 += P["dur"]
TOTAL = t0 + OUTRO
slots = []
bgs = "".join(f"<div class='vbg' id='g{k}' style=\"background-image:url('panels/{P['id']}.png')\"></div>" for k, P in enumerate(panels))
for k, P in enumerate(panels):
    s = min(516 / P["w"], 700 / P["h"])
    slots.append(f"<div class='vslot' id='s{k}' style='width:{P['w']*s:.0f}px;height:{P['h']*s:.0f}px'>"
                 f"<div style='width:{P['w']}px;height:{P['h']}px;transform:scale({s});transform-origin:0 0'>{panel_div(k, P)}</div></div>")
summary = ("<div class='vsumbg' id='vsumbg'></div><div class='vsum' id='vsum'><div class='sum'><h2>" + esc(spec.SUMMARY_TITLE) + "</h2><ul>"
           + "".join(f"<li><b>{esc(a)}</b>{esc(b)}</li>" for a, b in spec.SUMMARY) + "</ul></div></div>") if spec.SUMMARY else ""
doc = f"""<!doctype html><html lang='ja'><head><meta charset='utf-8'><style>{make_css(C)}{MCSS}
body{{width:{VW}px;height:{VH}px;background:#fff;overflow:hidden}}
.vhead{{position:absolute;left:20px;right:20px;top:56px;text-align:center;z-index:5}}
.vhead .s{{display:inline-block;font-size:14px;font-weight:700;color:#fff;background:{C};padding:4px 10px;border-radius:4px}}
.vhead h1{{font-size:30px;font-weight:900;color:#fff;margin-top:10px;line-height:1.25;text-shadow:0 2px 10px rgba(0,0,0,.6)}}
.vbg{{position:absolute;inset:-60px;background-size:cover;background-position:center;filter:blur(24px) brightness(.5) saturate(1.1);opacity:0}}
.vslot{{box-shadow:0 10px 40px rgba(0,0,0,.45)}}
.vslot{{position:absolute;left:50%;top:52%;transform:translate(-50%,-50%);opacity:0}}
.vslot .mp{{border:3px solid #111}}
.dots{{z-index:5;position:absolute;bottom:70px;left:0;right:0;text-align:center;font-size:0}}
.dots i{{display:inline-block;width:9px;height:9px;border-radius:50%;background:rgba(255,255,255,.4);margin:0 5px}} .dots i.on{{background:#fff}}
.vsum{{position:absolute;left:22px;right:22px;top:52%;transform:translateY(-50%);opacity:0;z-index:4}}
.vsum .sum{{background:#fff;padding:18px 20px;box-shadow:0 10px 40px rgba(0,0,0,.45)}}
.vsum .sum h2{{font-size:21px}} .vsum .sum li{{font-size:17px;line-height:1.8;display:flex;margin:4px 0}} .vsum .sum li b{{flex:none;min-width:86px}}
.vsumbg{{position:absolute;inset:0;background:#1d1d1f;opacity:0;z-index:3}}
.intro{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px}}
.intro .s{{font-size:18px;font-weight:700;color:#fff;background:{C};padding:6px 14px;border-radius:5px}}
.intro h1{{font-size:40px;font-weight:900;color:{C};text-align:center;line-height:1.3;padding:0 30px}}
</style></head><body>
<div class='intro' id='intro'>{f"<span class='s'>{esc(spec.SERIES)}</span>" if spec.SERIES else ""}<h1>{esc(spec.TITLE)}</h1></div>
<div class='vhead' id='vhead'>{f"<span class='s'>{esc(spec.SERIES)}</span>" if spec.SERIES else ""}<h1>{esc(spec.TITLE)}</h1></div>
{bgs}{''.join(slots)}{summary}
<div class='dots' id='dots'>{''.join('<i></i>' for _ in panels)}</div>
<script>{JS % json.dumps(panels)}
const TL = {json.dumps(timeline)}, TOTAL = {TOTAL}, INTRO = {INTRO}, FADE = {FADE};
window.__frameMode = true;
window.renderAt = function(t){{
  const io = document.getElementById('intro'); io.style.opacity = t < INTRO ? Math.min(1, (INTRO - t)/FADE) : 0;
  const vh = document.getElementById('vhead'); vh.style.opacity = t < INTRO ? 0 : Math.min(1,(t-INTRO)/FADE);
  TL.forEach(([s,d],k) => {{
    const el = document.getElementById('s'+k); const lt = t - s;
    let o = 0; if (lt >= -FADE && lt < d) o = Math.min(1, (lt + FADE)/FADE, (d - lt)/FADE + (k===TL.length-1 && !document.getElementById('vsum') ? 1 : 0));
    el.style.opacity = Math.max(0, Math.min(1, o));
    document.getElementById('g'+k).style.opacity = Math.max(0, Math.min(1, o));
    renderPanel(k, Math.max(0, lt));
    document.querySelectorAll('#dots i')[k].className = (lt >= 0 && lt < d) ? 'on' : '';
  }});
  const sm = document.getElementById('vsum'); if (sm) {{ const ls = t - (TOTAL - {OUTRO}); sm.style.opacity = Math.max(0, Math.min(1, ls/FADE)); document.getElementById('vsumbg').style.opacity = sm.style.opacity; document.getElementById('dots').style.opacity = ls > 0 ? 0 : 1; }}
}};
</script></body></html>"""
hp = os.path.join(D, "motion-video.html")
write(hp, doc)

from playwright.sync_api import sync_playwright
frames_dir = os.path.join(D, ".frames")
shutil.rmtree(frames_dir, ignore_errors=True); os.makedirs(frames_dir)
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=find_chrome())
    pg = br.new_page(viewport={"width": VW, "height": VH}, device_scale_factor=2)
    pg.goto("file://" + hp); pg.wait_for_timeout(400)
    if FRAME is not None:
        pg.evaluate(f"renderAt({FRAME})"); pg.wait_for_timeout(100)
        pg.screenshot(path=os.path.join(D, "frame.png")); print("frame.png"); br.close(); sys.exit()
    has_video = any(P["m"].get("clip") for P in panels)
    n = int(TOTAL * FPS)
    for f in range(n):
        pg.evaluate(f"renderAt({f / FPS})")
        if has_video:
            pg.wait_for_timeout(40)
        pg.screenshot(path=os.path.join(frames_dir, f"{f:05d}.png"))
    br.close()
out = os.path.join(D, "motion.mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(frames_dir, "%05d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", out], check=True)
shutil.rmtree(frames_dir, ignore_errors=True)
print(f"motion.mp4  {TOTAL:.1f}秒")
if getattr(spec, "AUDIO", None):  # 音の指定があれば、無音版を motion-silent.mp4 に残して音を重ねる
    shutil.move(out, os.path.join(D, "motion-silent.mp4"))
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "sound.py"), sys.argv[1]], check=True)
