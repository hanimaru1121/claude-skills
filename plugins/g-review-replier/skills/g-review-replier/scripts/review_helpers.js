// Google 口コミ返信 — 口コミの管理画面（https://business.google.com/reviews）用のページ内ヘルパー
// 使い方: ページを開いた（開き直した）直後に、このファイルの中身をページの中でそのまま実行する。
// 画面の作り（2026-10 時点・英語表示）: 投稿者名 a.LH5kS / 星 span.DPvwYc.MOLvNc の数 / 本文 span.oiQd1c / 口コミID [data-review-id]
// 返信済みのカードには "(owner)" と Edit/Delete が出る。1ページ10件、Next ボタン (aria-label="Next") で送る。
// Google が画面を変えると合わなくなる。__list() の結果がおかしいときは投稿に使わない。

window.__card = (frag) => {
  const el = [...document.querySelectorAll('[data-review-id]')].find(e => e.getAttribute('data-review-id').includes(frag));
  if (!el) return null;
  let c = el;
  while (c.parentElement && c.parentElement.querySelectorAll('a.LH5kS').length <= 1) c = c.parentElement;
  return c;
};

// 今のページの口コミ一覧（key=data-review-id の末尾24字の先頭20字＝台帳の review_key）
window.__list = () => [...document.querySelectorAll('a.LH5kS')].map(a => {
  let c = a;
  while (c.parentElement && c.parentElement.querySelectorAll('a.LH5kS').length === 1) c = c.parentElement;
  const id = (c.querySelector('[data-review-id]') || {getAttribute: () => ''}).getAttribute('data-review-id');
  return {
    key: id.slice(-24, -4),
    name: a.textContent.trim(),
    stars: c.querySelectorAll('span.DPvwYc.MOLvNc').length,
    date: ((c.querySelector('span.zWmYWd') || {}).textContent || '').trim(),
    replied: c.innerText.includes('Edit'),
    text: ((c.querySelector('span.oiQd1c') || {}).textContent || '').trim(),
  };
});

window.__next = async () => {
  const before = document.querySelector('a.LH5kS').textContent;
  [...document.querySelectorAll('button,[role=button]')].find(b => b.getAttribute('aria-label') === 'Next').click();
  for (let k = 0; k < 20; k++) {
    await new Promise(r => setTimeout(r, 400));
    if (document.querySelector('a.LH5kS').textContent !== before) break;
  }
};

window.__open = async (frag, name, stars) => {
  const c = window.__card(frag);
  if (!c) return 'NOTFOUND';
  const n = c.querySelector('a.LH5kS').textContent.trim();
  const s = c.querySelectorAll('span.DPvwYc.MOLvNc').length;
  if (n !== name || s !== stars) return 'MISMATCH ' + n + ' ' + s;
  if (c.innerText.includes('(owner)')) return 'ALREADY_REPLIED';
  c.scrollIntoView({block: 'center'});
  [...c.querySelectorAll('button,[role=button]')].find(b => /Reply/.test(b.innerText)).click();
  await new Promise(r => setTimeout(r, 1200));
  const ta = c.querySelector('textarea');
  if (!ta) return 'NO_TEXTAREA';
  if (ta.value !== '') return 'TEXTAREA_NOT_EMPTY';
  return 'READY';
};

// キー入力は抜けることがあるので、ネイティブ setter で入れて input イベントを出す（全文一致を確認済みのやり方）
window.__set = (frag, v) => {
  const ta = window.__card(frag).querySelector('textarea');
  ta.focus();
  Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set.call(ta, v);
  ta.dispatchEvent(new Event('input', {bubbles: true}));
  ta.dispatchEvent(new Event('change', {bubbles: true}));
  return ta.value === v;
};

window.__post = async (frag, exp) => {
  const c = window.__card(frag);
  const ta = c.querySelector('textarea');
  if (!ta || ta.value !== exp) return 'VALUE_MISMATCH:' + (ta && ta.value);
  [...c.querySelectorAll('button')].find(b => b.innerText.trim() === 'Post reply').click();
  await new Promise(r => setTimeout(r, 2500));
  return 'POSTED_CLICKED';
};

// 1件を照合→入力→投稿。1回の javascript_tool で1件だけ呼ぶ（まとめて回すとタイムアウトする）
window.__one = async (k, n, s, b) => {
  const c = window.__card(k);
  if (!c) return 'NOTFOUND';
  if (c.querySelector('a.LH5kS').textContent.trim() !== n || c.querySelectorAll('span.DPvwYc.MOLvNc').length !== s) return 'MISMATCH';
  if (c.innerText.includes('Edit')) return 'ALREADY_REPLIED';
  if (!c.querySelector('textarea')) { const o = await window.__open(k, n, s); if (o !== 'READY') return o; }
  if (window.__card(k).querySelector('textarea').value !== '') return 'TA_NOT_EMPTY';
  if (!window.__set(k, b)) return 'SET_FAIL';
  return await window.__post(k, b);
};

// 開き直した後の照合: 付いている返信の全文（無ければ null）
window.__reply = (frag) => {
  const c = window.__card(frag);
  if (!c) return 'NOTFOUND';
  const m = c.innerText.match(/\(owner\)\n[^\n]+\n([\s\S]*?)\nEdit\nDelete/);
  return m ? m[1] : null;
};

'helpers ready';
