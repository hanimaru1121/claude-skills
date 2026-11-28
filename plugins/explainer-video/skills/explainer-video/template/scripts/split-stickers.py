"""3×3 のスタンプシートを1枚ずつに切り出し、白背景を透過にする。
使い方: python3 scripts/split-stickers.py <sheet.webp> public/guide
外周につながる白を背景とみなすので、服の白い部分（輪郭線の内側）は残る。"""
import os
import sys
from collections import deque

try:
    import numpy as np
    from PIL import Image
except ImportError:
    sys.exit("Python のパッケージ numpy と Pillow が必要です（入れ方は README の「前提」）")

if len(sys.argv) != 3:
    sys.exit("使い方: python3 scripts/split-stickers.py <sheet.png|webp> public/guide")
src, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
rgb = np.asarray(Image.open(src).convert("RGB")).astype(np.int16)
H, W, _ = rgb.shape
lo, hi = rgb.min(axis=2), rgb.max(axis=2)
whiteish = (lo >= 236) & (hi - lo < 20)

# 1) 外周から白をたどって背景を決める
bg = np.zeros((H, W), bool)
q = deque()
for x in range(W):
    for y in (0, H - 1):
        if whiteish[y, x] and not bg[y, x]:
            bg[y, x] = True; q.append((y, x))
for y in range(H):
    for x in (0, W - 1):
        if whiteish[y, x] and not bg[y, x]:
            bg[y, x] = True; q.append((y, x))
while q:
    y, x = q.popleft()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ny, nx = y + dy, x + dx
        if 0 <= ny < H and 0 <= nx < W and not bg[ny, nx] and whiteish[ny, nx]:
            bg[ny, nx] = True; q.append((ny, nx))

# 2) 前景の連結成分に番号を振る
fg = ~bg
label = np.zeros((H, W), np.int32)
comps = []
n = 0
for sy in range(H):
    for sx in range(W):
        if fg[sy, sx] and label[sy, sx] == 0:
            n += 1
            label[sy, sx] = n
            q = deque([(sy, sx)]); ys = []; xs = []
            while q:
                y, x = q.popleft(); ys.append(y); xs.append(x)
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < H and 0 <= nx < W and fg[ny, nx] and label[ny, nx] == 0:
                        label[ny, nx] = n; q.append((ny, nx))
            comps.append((n, len(ys), float(np.mean(ys)), float(np.mean(xs))))

# 3) 大きい9つが人物。小さい成分（ハート・キラキラ）は最寄りの人物に付ける
comps.sort(key=lambda c: -c[1])
people = comps[:9]
assert people[8][1] > 5000, "人物の検出に失敗（9人目が小さすぎる）"
people.sort(key=lambda c: (int(c[2] // (H / 3)), c[3]))  # 行→列の順
owner = {}
for c in comps:
    if c[1] < 12:  # ノイズは捨てる
        continue
    nearest = min(people, key=lambda p: (p[2] - c[2]) ** 2 + (p[3] - c[3]) ** 2)
    owner[c[0]] = people.index(nearest)

# 4) 輪郭の白っぽい画素は半透明にして白フチのにじみを抑える
alpha_soft = np.clip((255 - lo) / 45.0, 0, 1)
edge = np.zeros((H, W), bool)
edge[1:, :] |= bg[:-1, :]; edge[:-1, :] |= bg[1:, :]; edge[:, 1:] |= bg[:, :-1]; edge[:, :-1] |= bg[:, 1:]
edge &= fg

rgba = np.dstack([rgb.astype(np.uint8), np.zeros((H, W), np.uint8)])
for i in range(9):
    ids = [cid for cid, o in owner.items() if o == i]
    mask = np.isin(label, ids)
    a = np.where(mask, 255, 0).astype(np.float32)
    a = np.where(mask & edge, 255 * alpha_soft, a)
    ys, xs = np.nonzero(mask)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    out = rgba[y0:y1, x0:x1].copy()
    out[..., 3] = a[y0:y1, x0:x1].astype(np.uint8)
    Image.fromarray(out).save(f"{outdir}/pose-{i + 1}.png", optimize=True)
    print(f"pose-{i + 1}.png  {x1 - x0}x{y1 - y0}  parts={len(ids)}")
