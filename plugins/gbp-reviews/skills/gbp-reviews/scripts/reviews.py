#!/usr/bin/env python3
"""Google 口コミ返信の台帳ツール（CSV）。

  python3 reviews.py --ledger PATH init                          空の台帳を作る
  python3 reviews.py --ledger PATH status                        件数の内訳
  python3 reviews.py --ledger PATH next [N]                      次に返す対象（★1〜2が先・あとは新しい順。既定10件）と次の R 番号
  python3 reviews.py --ledger PATH add KEY NAME STARS POSTED [STATUS]   新着を追加（同じキーは拒否）
  python3 reviews.py --ledger PATH mark R-NNNN KEY HASH "承認メモ"       返信済みにする（開き直して全文一致を確かめた後だけ）

台帳の列: review_key, author, stars, posted_approx(YYYY-MM-DD), status, replied_by, replied_at, approval, draft_hash, note
状態: 未返信(対象) / 返信済 / 他者返信済 / 見送り / 対象外
口コミの本文は台帳に入れない。
"""
import csv, sys, collections, re
from datetime import date
from pathlib import Path

COLS = ['review_key', 'author', 'stars', 'posted_approx', 'status', 'replied_by', 'replied_at', 'approval', 'draft_hash', 'note']
TARGET = '未返信(対象)'


def load(p):
    with p.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def save(p, rows):
    tmp = p.with_suffix(p.suffix + '.tmp')
    with tmp.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows({c: r.get(c, '') for c in COLS} for r in rows)
    tmp.replace(p)


def next_rid(rows):
    nums = [int(m.group(1)) for x in rows for m in [re.search(r'R-(\d{4})', x.get('replied_by') or '')] if m]
    return f"R-{(max(nums) if nums else 0) + 1:04d}"


def main(argv):
    if len(argv) < 2 or argv[0] != '--ledger':
        sys.exit(__doc__)
    p = Path(argv[1]); args = argv[2:]
    cmd = args[0] if args else 'status'
    if cmd == 'init':
        if p.exists():
            sys.exit(f'もうある: {p}')
        p.parent.mkdir(parents=True, exist_ok=True)
        save(p, []); print('created', p); return
    if not p.exists():
        sys.exit(f'台帳が無い: {p}（先に init）')
    rows = load(p)
    if cmd == 'status':
        c = collections.Counter(x['status'] for x in rows)
        if not c:
            print('0件')
        for k, v in c.most_common():
            print(f'{k}: {v}')
    elif cmd == 'next':
        n = int(args[1]) if len(args) > 1 else 10
        targets = [x for x in rows if x['status'] == TARGET]
        low = sorted([x for x in targets if int(x['stars'] or 0) <= 2], key=lambda x: x['posted_approx'], reverse=True)
        rest = sorted([x for x in targets if int(x['stars'] or 0) > 2], key=lambda x: x['posted_approx'], reverse=True)
        print('次のR番号:', next_rid(rows), '／ 残り対象:', len(targets))
        for x in (low + rest)[:n]:
            print(x['review_key'], x['author'], '★' + x['stars'], x['posted_approx'], sep=' | ')
    elif cmd == 'add':
        if len(args) < 5:
            sys.exit(__doc__)
        key, name, stars, posted = args[1:5]
        status = args[5] if len(args) > 5 else TARGET
        if not stars.isdigit() or not 1 <= int(stars) <= 5:
            sys.exit(f'星は1〜5: {stars}')
        if any(x['review_key'] == key for x in rows):
            sys.exit(f'もうある: {key}')
        rows.insert(0, dict.fromkeys(COLS, '') | dict(review_key=key, author=name, stars=stars, posted_approx=posted, status=status, note='新着'))
        save(p, rows); print('added', key, name)
    elif cmd == 'mark':
        if len(args) < 5:
            sys.exit(__doc__)
        rid, key, h, approval = args[1:5]
        if not re.fullmatch(r'R-\d{4}', rid):
            sys.exit(f'R番号の形が違う: {rid}')
        hit = [x for x in rows if x['review_key'] == key]
        if len(hit) != 1:
            sys.exit(f'キーが1件に決まらない: {key} ({len(hit)})')
        if hit[0]['status'] == '返信済':
            sys.exit(f'もう返信済: {key}')
        hit[0].update(status='返信済', replied_by=rid, replied_at=date.today().isoformat(), approval=approval,
                      draft_hash=h, note=((hit[0].get('note') or '') + ' / 開き直して全文一致を確認').strip(' /'))
        save(p, rows); print('marked', rid, hit[0]['author'])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
