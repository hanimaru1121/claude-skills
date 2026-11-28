// UX検査：押せる要素の一覧を取り、はみ出し・隠れ・小さすぎを見つける。
// 使い方：このファイルの中身を、ブラウザ操作ツールの「JS を実行する」道具に貼って実行する。
(() => {
  const W = window.innerWidth, H = window.innerHeight;
  const sel = 'button, a[href], [role="button"], [role="tab"], input, select, textarea, [onclick], [tabindex]:not([tabindex="-1"])';
  const rows = [];
  // ボタン以外で押せる物（ドラッグするチップ・カードなど＝cursor:pointer や draggable の div）も含める。
  // 2回目の検査で、名前のチップが div だったので最初の版では数えられなかった。
  const set = new Set(document.querySelectorAll(sel));
  for (const el of document.querySelectorAll('div,span,li,td,img,svg,[draggable="true"]')) {
    const cs = getComputedStyle(el);
    const parentPtr = el.parentElement && getComputedStyle(el.parentElement).cursor === 'pointer';
    if ((cs.cursor === 'pointer' || cs.cursor === 'grab' || el.getAttribute('draggable') === 'true') && !parentPtr && !el.closest(sel)) set.add(el);
  }
  for (const el of set) {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') continue;
    if (r.width === 0 && r.height === 0) continue;
    const label = (el.innerText || el.value || el.getAttribute('aria-label') || el.title || '').trim().replace(/\s+/g, ' ').slice(0, 30);
    const issues = [];
    if (r.right > W + 1 || r.left < -1) issues.push('横にはみ出し');
    if (r.bottom > H + 1 || r.top < -1) issues.push('縦に画面外');
    // 祖先の overflow で切れていないか
    let p = el.parentElement;
    while (p && p !== document.body) {
      const ps = getComputedStyle(p);
      if (/(hidden|auto|scroll)/.test(ps.overflowX + ps.overflowY)) {
        const pr = p.getBoundingClientRect();
        if (r.right > pr.right + 1 || r.left < pr.left - 1 || r.bottom > pr.bottom + 1 || r.top < pr.top - 1) {
          issues.push('入れ物の外（ずらさないと見えない）');
          break;
        }
      }
      p = p.parentElement;
    }
    // 中心に別の要素が重なっていないか
    const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    if (cx >= 0 && cx < W && cy >= 0 && cy < H) {
      const top = document.elementFromPoint(cx, cy);
      if (top && top !== el && !el.contains(top) && !top.contains(el)) issues.push('ほかの要素の下に隠れている');
    }
    if (r.width < 44 || r.height < 44) issues.push(`小さい(${Math.round(r.width)}x${Math.round(r.height)})`);
    if (label && /^[A-Za-z0-9 .&\-\/]+$/.test(label) && /[A-Za-z]{2,}/.test(label)) issues.push('英語の札');
    rows.push({ label: label || `<${el.tagName.toLowerCase()}>`, x: Math.round(r.left), y: Math.round(r.top), issues: issues.join(' / ') });
  }
  return { viewport: `${W}x${H}`, total: rows.length, problems: rows.filter(r => r.issues), all: rows.map(r => r.label) };
})();
