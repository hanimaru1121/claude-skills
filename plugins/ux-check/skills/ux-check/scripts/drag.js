// UX検査：left_click_drag が効かないドラッグUIを、PointerEvent を段階的に送って動かす。
// 使い方：FROM と TO を書き換え、ブラウザ操作ツールの「JS を実行する」道具で実行する。
// FROM / TO は CSS セレクタ、または {x, y}（画面上の座標）。
(async () => {
  const FROM = '#from-selector';   // 例: '.chip[data-name="Sato"]'
  const TO = '#to-selector';       // 例: '.table[data-no="5"]'
  const STEPS = 10;

  const pt = (t) => {
    if (typeof t === 'object') return { x: t.x, y: t.y, el: document.elementFromPoint(t.x, t.y) };
    const el = document.querySelector(t);
    if (!el) throw new Error('見つからない: ' + t);
    const r = el.getBoundingClientRect();
    return { x: r.left + r.width / 2, y: r.top + r.height / 2, el };
  };
  const a = pt(FROM), b = pt(TO);
  const opt = (x, y, buttons) => ({ bubbles: true, cancelable: true, composed: true, pointerId: 1, pointerType: 'mouse', isPrimary: true, clientX: x, clientY: y, button: 0, buttons });
  const wait = (ms) => new Promise(r => setTimeout(r, ms));

  a.el.dispatchEvent(new PointerEvent('pointerdown', opt(a.x, a.y, 1)));
  a.el.dispatchEvent(new MouseEvent('mousedown', opt(a.x, a.y, 1)));
  for (let i = 1; i <= STEPS; i++) {
    const x = a.x + (b.x - a.x) * i / STEPS, y = a.y + (b.y - a.y) * i / STEPS;
    const target = document.elementFromPoint(x, y) || document.body;
    target.dispatchEvent(new PointerEvent('pointermove', opt(x, y, 1)));
    target.dispatchEvent(new MouseEvent('mousemove', opt(x, y, 1)));
    await wait(30);
  }
  const end = document.elementFromPoint(b.x, b.y) || b.el;
  end.dispatchEvent(new PointerEvent('pointerup', opt(b.x, b.y, 0)));
  end.dispatchEvent(new MouseEvent('mouseup', opt(b.x, b.y, 0)));
  return `ドラッグ送信: (${Math.round(a.x)},${Math.round(a.y)}) → (${Math.round(b.x)},${Math.round(b.y)})`;
})();
