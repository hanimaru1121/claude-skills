// ミガワリ屋 LP（架空）: 依存なしの最小スクリプト
(function () {
  'use strict';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  // 吹き出しをポンと出す
  var bubble = document.querySelector('.hero-art .bubble');
  if (bubble && !reduce) {
    bubble.classList.add('is-hidden');
    setTimeout(function () { bubble.classList.remove('is-hidden'); bubble.classList.add('is-pop'); }, 900);
  }
  // 事前登録フォーム（架空なので送信しない）
  var form = document.querySelector('.signup');
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var input = form.querySelector('input[type="email"]');
      var msg = form.querySelector('.form-msg');
      if (!input.checkValidity()) {
        msg.textContent = 'メールアドレスの形をご確認ください。';
        msg.className = 'form-msg is-error';
        input.setAttribute('aria-invalid', 'true');
        input.focus();
        return;
      }
      input.removeAttribute('aria-invalid');
      var agree = form.querySelector('#agree');
      if (agree && !agree.checked) {
        msg.textContent = 'プライバシーポリシーへの同意にチェックを入れてください。';
        msg.className = 'form-msg is-error';
        agree.focus();
        return;
      }
      msg.textContent = '登録しました。……という設定です。このサービスは架空のため、メールは届きません。';
      msg.className = 'form-msg is-ok';
      form.reset();
      if (window.dataLayer) window.dataLayer.push({ event: 'sign_up_preregister' });
    });
  }
  // #privacy などの折りたたみへのリンクで、中身を開いてから移動する
  function openTarget(hash) {
    var el = hash && document.getElementById(hash.slice(1));
    if (el && el.tagName === 'DETAILS') { el.open = true; el.scrollIntoView({ block: 'start' }); }
  }
  document.querySelectorAll('a[href="#privacy"], a[href="#tokushoho"]').forEach(function (a) {
    a.addEventListener('click', function (e) { e.preventDefault(); openTarget(a.getAttribute('href')); });
  });
  openTarget(location.hash);
  // CTA クリック計測（GA 未設置なら dataLayer に積むだけ）
  window.dataLayer = window.dataLayer || [];
  document.querySelectorAll('[data-cta]').forEach(function (a) {
    a.addEventListener('click', function () { window.dataLayer.push({ event: 'cta_click', cta_location: a.getAttribute('data-cta') }); });
  });
})();
// 表示位置に来たらふわっと出す（動きを減らす設定では何もしない）
(function () {
  var els = document.querySelectorAll('.rv');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce || !('IntersectionObserver' in window)) { els.forEach(function (e) { e.classList.add('in'); }); return; }
  var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
  els.forEach(function (e) { io.observe(e); });
})();
