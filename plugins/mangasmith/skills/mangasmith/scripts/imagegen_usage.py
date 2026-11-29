#!/usr/bin/env python3
"""imagegen の利用枠（Codex = ChatGPT プランの 5時間枠・週枠）を記録・表示する。
記録は ~/.local/state/mangasmith/imagegen-ledger.jsonl（XDG_STATE_HOME があればその下）。

  imagegen_usage.py record <rollout.jsonl> <枚数>   生成1回分を台帳に追記して表示（imagegen.sh が呼ぶ）
  imagegen_usage.py status                          台帳の最新値から今の残りを表示（Codex は呼ばない）

使用率は Codex のセッション記録（token_count イベントの rate_limits）から読む。整数%しか出ないので
1枚あたりの消費は台帳の累計から平均して推定する。
"""
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import os
LEDGER = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "mangasmith/imagegen-ledger.jsonl"
_OLD = LEDGER.parent.parent / "manga-maker/imagegen-ledger.jsonl"  # 旧名 manga-maker のころの記録を引き継ぐ
if not LEDGER.exists() and _OLD.exists():
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_bytes(_OLD.read_bytes())
DEFAULT_PER_IMAGE = {"p": 1.0, "s": 0.25}  # 実測が溜まるまでの仮値（%/枚）
WEEKDAYS = "月火水木金土日"


def read_start(rollout):
    """Codex の記録の最初の行の時刻（生成の開始時刻）。取れなければ None。"""
    try:
        with open(rollout, encoding="utf-8") as f:
            ts = json.loads(f.readline()).get("timestamp", "")
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
    except (OSError, ValueError, AttributeError):
        return None


def read_limits(rollout):
    snaps = []
    for line in open(rollout, encoding="utf-8"):
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        p = d.get("payload") or {}
        rl = p.get("rate_limits") if p.get("type") == "token_count" else None
        if rl and rl.get("primary"):
            snaps.append(rl)
    return snaps


def load_ledger():
    if not LEDGER.exists():
        return []
    out = []
    for line in LEDGER.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return out


GAP = 600  # これより間が空いた生成は別のまとまりとして数える（秒）


def start(e):
    return e.get("t0") or e["ts"]


def clusters(entries, key):
    """時間が重なる・近い生成をひとまとまりにする（同じ枠のリセット時刻の中だけで）。"""
    out, cur, end, reset = [], [], 0.0, None
    for e in sorted(entries, key=start):
        r = round((e.get(key + "_reset") or 0) / 600)
        if cur and (start(e) > end + GAP or r != reset):
            out.append(cur)
            cur = []
        if not cur:
            end, reset = e["ts"], r
        cur.append(e)
        end = max(end, e["ts"])
    if cur:
        out.append(cur)
    return out


def per_image(entries, key):
    """1枚あたりの消費（%）。並列に動いた生成はそれぞれの差分が重なるので、
    まとまりごとに「最後の値 − 最初の値」を数え、その合計を枚数で割る。"""
    imgs, used = 0, 0.0
    for c in clusters(entries, key):
        imgs += sum(e["images"] for e in c)
        used += max(0.0, max(e[key + "1"] for e in c) - min(e[key + "0"] for e in c))
    if imgs >= 3 and used > 0:
        return used / imgs
    return DEFAULT_PER_IMAGE[key]


def overlapped(entries, this):
    """今回の生成中に、ほかの生成も動いていたか。"""
    return any(e["ts"] != this["ts"] and e["ts"] >= start(this) and start(e) <= this["ts"] for e in entries)


def fmt_reset(ts):
    if not ts:
        return "?"
    t = datetime.fromtimestamp(ts)
    if t.date() == datetime.now().date():
        return t.strftime("%H:%M")
    return f"{t.month}/{t.day}({WEEKDAYS[t.weekday()]}) {t:%H:%M}"


def current(e):
    """台帳エントリの値を、リセット時刻を過ぎていれば 0 として返す。"""
    now = time.time()
    p = 0.0 if e.get("p_reset") and now >= e["p_reset"] else e["p1"]
    s = 0.0 if e.get("s_reset") and now >= e["s_reset"] else e["s1"]
    return p, s


def report(entries, this=None):
    last = entries[-1]
    p, s = current(last)
    pp, ps = per_image(entries, "p"), per_image(entries, "s")
    left_p = int((100 - p) / pp) if pp > 0 else 999
    left_s = int((100 - s) / ps) if ps > 0 else 999
    lines = [
        f"利用枠: 5時間枠 {p:.0f}%使用（リセット {fmt_reset(last.get('p_reset'))}）"
        f"・週枠 {s:.0f}%使用（リセット {fmt_reset(last.get('s_reset'))}）"
    ]
    if this:
        both = "（同時に動いたほかの生成の分も含む）" if overlapped(entries, this) else ""
        lines.append(
            f"今回の消費: {this['images']}枚で 5時間枠 +{this['p1'] - this['p0']:.0f}%・週枠 +{this['s1'] - this['s0']:.0f}%{both}"
            "／追加費用 0円（ChatGPT プランの枠内）"
        )
    limit_by = "5時間枠" if left_p <= left_s else "週枠"
    lines.append(
        f"残りの目安: あと約{min(left_p, left_s)}枚（{limit_by}が先に尽きる計算・1枚≈5時間枠{pp:.1f}%/週枠{ps:.2f}%）"
    )
    if not this:
        age = datetime.fromtimestamp(last["ts"]).strftime("%m/%d %H:%M")
        lines.append(f"※ 最後に生成した {age} 時点の値。その後 Codex をほかで使っていれば実際はもっと減っている")
    print("\n".join(lines))


def record(rollout, images):
    snaps = read_limits(rollout)
    if not snaps:
        print("利用枠: 取得できず（Codex の記録に rate_limits が無い）")
        return
    first, last = snaps[0], snaps[-1]
    e = {
        "ts": time.time(),
        "t0": read_start(rollout),
        "images": images,
        "p0": first["primary"]["used_percent"],
        "p1": last["primary"]["used_percent"],
        "s0": (first.get("secondary") or {}).get("used_percent", 0.0),
        "s1": (last.get("secondary") or {}).get("used_percent", 0.0),
        "p_reset": last["primary"].get("resets_at"),
        "s_reset": (last.get("secondary") or {}).get("resets_at"),
    }
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(e) + "\n")
    report(load_ledger(), this=e)


def main():
    if len(sys.argv) >= 4 and sys.argv[1] == "record":
        record(sys.argv[2], int(sys.argv[3]))
    elif len(sys.argv) >= 2 and sys.argv[1] == "status":
        entries = load_ledger()
        if not entries:
            print("利用枠: まだ記録なし（1枚生成すると表示できる）")
        else:
            report(entries)
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
