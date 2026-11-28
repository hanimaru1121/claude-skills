// 一覧ページから「名前・詳細ページ・実サイト・画像」を取り出す（6サイト共通）。
// built-in browser の javascript_tool に、このファイルの中身をそのまま渡す。
// 返り値: { page, count, items: [{ name, detail, site, img }] }
(() => {
  const DETAIL = /^\/(i|navbar|hero|sites|cta)\/[^/?#]+\/?$/;
  const JUNK = /^(log ?in|sign ?up|visit( site| website)?|view( website)?|use for free|sponsored|editor'?s choice|link to .*|.*details?)$/i;
  const isDetail = (h) => { try { const u = new URL(h, location.href); return u.host === location.host && DETAIL.test(u.pathname); } catch { return false; } };
  const detailCount = (el) => new Set([...el.querySelectorAll('a[href]')].map(a => a.href).filter(isDetail)).size;
  const goodImg = (i) => !/favicon|avatar|logo|\.svg|\/users\//i.test(i.src) && (i.naturalWidth || i.width) > 120;
  const bestSrc = (img) => {
    const ss = img.getAttribute('srcset');
    if (ss) { const last = ss.split(',').map(s => s.trim().split(/\s+/)[0]).pop(); if (last) return new URL(last, location.href).href; }
    return img.currentSrc || img.src || img.dataset.src || '';
  };
  const items = new Map();
  for (const a of document.querySelectorAll('a[href]')) {
    if (!isDetail(a.href) || items.has(a.href)) continue;
    // 画像が入るまで親をたどる（ほかの実例の詳細リンクが混ざる手前で止める）
    let card = a;
    while (![...card.querySelectorAll('img')].some(goodImg) && card.parentElement && card.parentElement !== document.body && detailCount(card.parentElement) <= 1) card = card.parentElement;
    // 実サイトへのリンクが同じカードの少し外にあることがあるので、もう1段だけ広げて探す
    const outer = card.parentElement && detailCount(card.parentElement) <= 1 ? card.parentElement : card;
    const img = [...card.querySelectorAll('img')].find(goodImg);
    const site = [...outer.querySelectorAll('a[href]')].map(x => x.href)
      .find(h => { try { const u = new URL(h); return u.host !== location.host && !/google\.com\/s2|twitter\.com|x\.com|dub\.sh/.test(h); } catch { return false; } }) || '';
    const slug = new URL(a.href).pathname.split('/').filter(Boolean).pop().replace(/^[a-z0-9]{7}-/, '');
    const lines = outer.innerText.split('\n').map(s => s.trim()).filter(s => s && !JUNK.test(s));
    const alt = img?.alt?.trim();
    const name = (lines[0] || ((alt && !JUNK.test(alt)) ? alt : slug)).slice(0, 60);
    items.set(a.href, { name, detail: a.href, site: site.replace(/[?&]ref=[^&]+$/, ''), img: img ? bestSrc(img) : '' });
  }
  return { page: location.href, count: items.size, items: [...items.values()] };
})()
