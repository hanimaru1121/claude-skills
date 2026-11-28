"""モーションコミックの動画に BGM・環境音・効果音を重ねる（追加費用0円）。
使い方:
  python3 sound.py <spec.py>          # motion-silent.mp4（無ければ motion.mp4 を改名）に音を重ねて motion.mp4 に
  python3 sound.py <spec.py> --wav    # 音だけ sound.wav に（確認用）
  motion.py --video は、spec に AUDIO があれば最後に自動でこれを呼ぶ。音だけ直すときはこれだけ再実行（数秒）。

spec.py に書くもの:
  AUDIO = {
    "bgm": "music/bgm.mp3", # BGM。自分で用意した曲のファイル（spec.py からの相対パスか絶対パス）／None で無し
    "bgm_vol": 0.18,        # BGM の大きさ（0〜1。セリフ代わりの効果音を邪魔しない 0.15〜0.25）
    "amb_vol": 0.35,        # 環境音の大きさ
    "auto": True,           # 吹き出し＝ポン、キラッ＝チャイム、汗＝ポタッ、叫び＝ドン、を自動で付ける
  }
  各コマの "motion" に:
    "amb": "city",          # 環境音（同じ名前が続くコマは途切れずにつながる）。下の AMB の名前かファイルのパス
    "sfx": [["train", 0.0], ["sounds/door.wav", 1.2, 0.8]],   # [音, そのコマの何秒目, 大きさ(省略1)]
  音の名前: AMB（city/subway/wind/calm/crowd）と SFX（pop/chime/whoosh/rumble/train/drip/step）は合成音。
  "kit:<フォルダ>/<名前>" は、環境変数 MANGA_SOUND_KIT に書いたフォルダの sfx/<フォルダ>/<名前>（効果音集を持っている人向け）。
  自分で用意した音（mp3/wav）は spec.py からの相対パスで書く。"""
import os, sys, subprocess, shutil, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from manga_lib import load_spec, iter_panels

SR = 44100
KIT = os.path.expanduser(os.environ.get("MANGA_SOUND_KIT", ""))
CACHE = os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache"), "manga-maker", "synth")

# ffmpeg で合成する音（初回だけ作って CACHE に置く）
AMB = {
    "city":   "anoisesrc=c=brown:a=0.7:d=20,lowpass=f=650,tremolo=f=0.18:d=0.45[a];anoisesrc=c=pink:a=0.05:d=20,highpass=f=2500[b];[a][b]amix=inputs=2:normalize=0",
    "subway": "anoisesrc=c=brown:a=0.9:d=20,lowpass=f=220,tremolo=f=6.5:d=0.35[a];anoisesrc=c=pink:a=0.05:d=20,bandpass=f=2800:t=h:w=1200[b];[a][b]amix=inputs=2:normalize=0",
    "wind":   "anoisesrc=c=pink:a=0.6:d=20,bandpass=f=550:t=h:w=500,tremolo=f=0.22:d=0.8,volume=4",
    "calm":   "anoisesrc=c=pink:a=0.25:d=20,lowpass=f=450,volume=2",
    "crowd":  "anoisesrc=c=pink:a=0.35:d=20,bandpass=f=900:t=h:w=700,tremolo=f=3:d=0.3,volume=5",
}
SFX = {
    "pop":    "aevalsrc='0.6*sin(2*PI*(500+1800*t)*t)*exp(-35*t)':d=0.15",
    "chime":  "aevalsrc='0.3*(sin(2*PI*1568*t)+0.7*sin(2*PI*2349*t)+0.5*sin(2*PI*3136*t))*exp(-4*t)':d=1.3",
    "whoosh": "anoisesrc=c=white:a=0.5:d=0.9,bandpass=f=1300:t=h:w=1600,afade=t=in:d=0.5,afade=t=out:st=0.5:d=0.4",
    "rumble": "anoisesrc=c=brown:a=1:d=1.6,lowpass=f=140,afade=t=in:d=0.04,afade=t=out:st=0.3:d=1.3",
    "train":  "anoisesrc=c=brown:a=1:d=3.2,lowpass=f=320,tremolo=f=9:d=0.4,afade=t=in:d=1.4,afade=t=out:st=1.8:d=1.4",
    "drip":   "aevalsrc='0.5*sin(2*PI*(1400-900*t)*t)*exp(-25*t)':d=0.2",
    "step":   "anoisesrc=c=brown:a=0.8:d=0.12,lowpass=f=400,afade=t=out:d=0.12",
}


def synth(name, graph, secs_hint):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, name + ".wav")
    if not os.path.exists(p):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-filter_complex", graph + ",aformat=sample_rates=44100:channel_layouts=mono",
                        p], check=True)
    return p


def resolve(ref, base):
    if ref in AMB: return synth(ref, AMB[ref], 20)
    if ref in SFX: return synth(ref, SFX[ref], 1)
    if ref.startswith("kit:"):
        k = ref[4:]
        if not KIT:
            raise SystemExit(f"{ref} を使うには、環境変数 MANGA_SOUND_KIT に効果音集のフォルダを書いてください")
        for ext in ("", ".ogg", ".wav", ".mp3"):
            p = os.path.join(KIT, "sfx", k + ext)
            if os.path.exists(p): return p
        raise SystemExit(f"見つからない音: {ref}")
    p = ref if os.path.isabs(ref) else os.path.join(base, ref)
    if not os.path.exists(p): raise SystemExit(f"見つからない音: {ref}")
    return p


_cache = {}
def load(path):
    if path not in _cache:
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                             capture_output=True, check=True).stdout
        _cache[path] = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()
    return _cache[path]


def looped(a, n):
    if len(a) >= n: return a[:n].copy()
    reps = int(np.ceil(n / len(a)))
    return np.tile(a, (reps, 1))[:n]


def ramp(n, fade, start_s, end_s):
    """start〜end 秒だけ 1、前後 fade 秒でなめらかに上げ下げする包絡。"""
    t = np.arange(n) / SR
    up = np.clip((t - (start_s - fade)) / fade, 0, 1)
    dn = np.clip(((end_s + fade) - t) / fade, 0, 1)
    return np.minimum(up, dn)[:, None]


def main():
    spec = load_spec(sys.argv[1]); D = spec.DIR
    A = dict(dict(bgm=None, bgm_vol=0.18, amb_vol=0.35, auto=True), **getattr(spec, "AUDIO", {}))
    # motion.py の動画版と同じ時間割
    INTRO, OUTRO = 1.6, (3.5 if spec.SUMMARY else 1.0)
    P, t0 = [], INTRO
    for _, _, p, _, _ in iter_panels(spec):
        m, bs = p.get("motion", {}), p.get("bubbles", [])
        ats = [b.get("at", 0.5 + 0.9 * k) for k, b in enumerate(bs)]
        dur = m.get("dur", (max(ats) if ats else 0) + 2.2)
        P.append(dict(m=m, bs=bs, ats=ats, start=t0, dur=dur)); t0 += dur
    total = t0 + OUTRO
    n = int(total * SR)
    mix = np.zeros((n, 2), np.float32)

    def put(ref, at, vol):
        a = load(resolve(ref, D)) * vol
        i = int(at * SR)
        if i >= n: return
        j = min(n, i + len(a)); mix[i:j] += a[:j - i]

    # 環境音：同じ名前のコマをまとめて1本の音にし、使うコマだけ聞こえるようにする
    ambs = {}
    for q in P:
        if q["m"].get("amb"): ambs.setdefault(q["m"]["amb"], []).append((q["start"], q["start"] + q["dur"]))
    for ref, spans in ambs.items():
        a = looped(load(resolve(ref, D)), n)
        env = np.zeros((n, 1), np.float32)
        for s, e in spans: env = np.maximum(env, ramp(n, 0.35, s, e))
        mix += a * env * A["amb_vol"]

    for q in P:
        m, s = q["m"], q["start"]
        for item in m.get("sfx", []):
            put(item[0], s + item[1], item[2] if len(item) > 2 else 1.0)
        if A["auto"]:
            for b, at in zip(q["bs"], q["ats"]):
                if b.get("style") == "shout": put("rumble", s + at, 0.9)
                else: put("pop", s + at, 0.22)
            if m.get("sparkles"): put("chime", s + 0.4, 0.35)
            if m.get("drops"): put("drip", s + 0.6, 0.5)
            if "flash" in m.get("fx", []): put("whoosh", s, 0.5)

    if A["bgm"]:
        b = looped(load(resolve(A["bgm"], D)), n) * A["bgm_vol"]
        mix += b * np.minimum(ramp(n, 1.0, 1.0, total - 2.5), 1)

    peak = float(np.abs(mix).max()) or 1.0
    mix = mix * (0.89 / peak) if peak > 0.89 else mix
    wav = os.path.join(D, "sound.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", wav],
                   input=mix.astype(np.float32).tobytes(), check=True)
    if "--wav" in sys.argv:
        print("sound.wav", f"{total:.1f}秒"); return

    silent, out = os.path.join(D, "motion-silent.mp4"), os.path.join(D, "motion.mp4")
    if not os.path.exists(silent):
        shutil.move(out, silent)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    os.remove(wav)
    print("motion.mp4（音入り）", f"{total:.1f}秒")


main()
