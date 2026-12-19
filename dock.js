/* 오른쪽 빠른 연결 버튼 */
(function () {
  if (document.getElementById('mc-dock')) return;
  var css = '' +
    '#mc-dock{position:fixed;right:max(10px,env(safe-area-inset-right));bottom:calc(18px + env(safe-area-inset-bottom));z-index:50;display:flex;flex-direction:column;gap:2px;padding:6px;background:#fff;border:1px solid #f0dcda;border-radius:18px;box-shadow:0 8px 24px rgba(90,8,10,.18)}' +
    '#mc-dock a{display:flex;flex-direction:column;align-items:center;gap:2px;width:52px;padding:6px 0 5px;border-radius:12px;text-decoration:none;color:#3a3a3d;font:700 10.5px/1.2 Pretendard,-apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;letter-spacing:-.02em}' +
    '#mc-dock a:hover{background:#fff5f4}' +
    '#mc-dock i{display:grid;place-items:center;width:34px;height:34px;border-radius:10px;font-style:normal}' +
    '#mc-dock svg{width:19px;height:19px;display:block}' +
    '#mc-dock .call i{background:linear-gradient(135deg,#ff6a24,#d9420a);color:#fff}' +
    '#mc-dock .sms i{background:#fff;color:#d9420a;border:1.5px solid #d9420a}' +
    '#mc-dock .kakao i{background:#fee500;color:#3c1e1e}' +
    '#mc-dock .talk i{background:#03c75a;color:#fff}' +
    '#mc-dock .book i{background:#fff;color:#f9550f;border:1.5px solid #f9550f}' +
    '#mc-dock .blog i{background:#fff;color:#03c75a;border:1.5px solid #03c75a}' +
    '#mc-dock .yt i{background:#fff;color:#f9550f;border:1.5px solid #f9550f}' +
    '#mc-dock .rp i{background:#1f2a3d;color:#fff}' +
    '#mc-dock .rp{color:#1f2a3d}' +
    '#mc-dock .home i{background:#fff5f4;color:#d9420a;border:1.5px solid #f3b9b4}' +
    '#mc-dock .call{color:#d9420a}' +
    '#mc-dock a.home{font-size:9.5px;font-weight:600;color:#8a8a90;padding:4px 0}#mc-dock a.home i{width:24px;height:24px;border-radius:8px}#mc-dock a.home svg{width:13px;height:13px}' +
    '.contact-bar{display:none!important}' +
    '@media (max-width:900px){#mc-dock{left:0;right:0;bottom:0;flex-direction:row;justify-content:space-around;gap:0;padding:6px max(6px,env(safe-area-inset-right)) calc(6px + env(safe-area-inset-bottom)) max(6px,env(safe-area-inset-left));border-radius:16px 16px 0 0;border-width:1px 0 0}' +
    '#mc-dock a{width:auto;flex:1 1 0;padding:4px 0}#mc-dock i{width:32px;height:32px}' +
    '#mc-dock a.home{flex:.7 1 0}#mc-dock a.home i{width:24px;height:24px}' +
    'body{padding-bottom:calc(68px + env(safe-area-inset-bottom))!important}}' +
    '.site-header .nav a[href$="report/"]{background:#f9550f;color:#fff!important;border-radius:999px;font-weight:800}' +
        '@media print{#mc-dock{display:none}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  var I = {
    call: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1l-2.3 2.2z"/></svg>',
    sms: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M4 5h16c.6 0 1 .4 1 1v11c0 .6-.4 1-1 1H4c-.6 0-1-.4-1-1V6c0-.6.4-1 1-1zm1.6 2 6.4 4.6L18.4 7H5.6zM5 9.1V16h14V9.1l-7 5-7-5z"/></svg>',
    kakao: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 4C6.9 4 3 7.2 3 11.1c0 2.5 1.6 4.7 4.1 5.9l-.9 3.3c-.1.3.3.6.6.4l3.9-2.6c.4 0 .9.1 1.3.1 5.1 0 9-3.2 9-7.1S17.1 4 12 4z"/></svg>',
    talk: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M4 5h16c.6 0 1 .4 1 1v10c0 .6-.4 1-1 1h-8l-4.5 3.4c-.3.2-.7 0-.7-.4V17H4c-.6 0-1-.4-1-1V6c0-.6.4-1 1-1zm4 4v5h1.6v-2.7L11.5 14H13V9h-1.6v2.7L9.5 9H8z"/></svg>',
    blog: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M5 3h9l5 5v13c0 .6-.4 1-1 1H5c-.6 0-1-.4-1-1V4c0-.6.4-1 1-1zm8 1.5V9h4.5L13 4.5zM7 12v1.6h10V12H7zm0 3.4V17h7v-1.6H7z"/></svg>',
    yt: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M4.5 6h15c.8 0 1.5.7 1.5 1.5v9c0 .8-.7 1.5-1.5 1.5h-15c-.8 0-1.5-.7-1.5-1.5v-9C3 6.7 3.7 6 4.5 6zM10 9v6l5-3-5-3z"/></svg>',
    rp: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M4 20V10h3v10H4zm6.5 0V4h3v16h-3zM17 20v-7h3v7h-3z"/></svg>',
    book: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M7 2h2v2h6V2h2v2h3c.6 0 1 .4 1 1v15c0 .6-.4 1-1 1H4c-.6 0-1-.4-1-1V5c0-.6.4-1 1-1h3V2zM5 9v10h14V9H5zm5.6 8.2-3-3 1.4-1.4 1.6 1.6 4.4-4.4 1.4 1.4-5.8 5.8z"/></svg>',
    home: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 3.5 3 10.6V20c0 .6.4 1 1 1h5.5v-5.5h5V21H20c.6 0 1-.4 1-1v-9.4l-9-7.1z"/></svg>'
  };
  var items = [
    ['call', 'tel:01080096252', '전화', false],
    ['kakao', 'https://pf.kakao.com/_xmxaMxnX/chat', '카톡', true],
    ['talk', 'https://talk.naver.com/ct/wy4inii', '톡톡', true],
    ['book', '/book.html', '예약', false],
    ['rp', '/report/', '리포트', false],
    ['blog', 'https://blog.naver.com/yn1003-', '블로그', true],
    ['yt', 'https://www.youtube.com/channel/UCO542LmXn5EFLCnvHFq-dvA', '유튜브', true],
    ['home', '/apt.html#all', '매물', false]
  ];
  var nav = document.createElement('nav');
  nav.id = 'mc-dock'; nav.setAttribute('aria-label', '빠른 연결');
  items.forEach(function (x) {
    var a = document.createElement('a');
    a.className = x[0]; a.href = x[1];
    if (x[3]) { a.target = '_blank'; a.rel = 'noopener'; }
    a.innerHTML = '<i aria-hidden="true">' + I[x[0]] + '</i>' + x[2];
    nav.appendChild(a);
  });
  document.body.appendChild(nav);

  /* PC(왼쪽 메뉴)에서는 상담문의를 펼쳐 둔다 */
  try {
    var dq = document.querySelector('.site-header details.zb-consult');
    var mq = window.matchMedia('(min-width:1200px)');
    var setOpen = function () { if (dq) dq.open = mq.matches; };
    setOpen();
    if (mq.addEventListener) mq.addEventListener('change', setOpen);
  } catch (e) {}

  /* 다른 앱 화면 안에 열려 전화 연결이 막힐 때: 새 창으로 전화 연결 페이지를 열어 바로 다이얼로 넘김 */
  var framed = false;
  try { framed = window.self !== window.top; } catch (e) { framed = true; }
  var callA = nav.querySelector('a.call');
  if (framed && callA) { callA.href = 'https://maegyochungdam.com/call.html'; callA.target = '_blank'; callA.rel = 'noopener'; }
  var smsA = nav.querySelector('a.sms');
  if (framed && smsA) { smsA.href = 'https://maegyochungdam.com/call.html?sms'; smsA.target = '_blank'; smsA.rel = 'noopener'; }
})();

/* 문의 버튼 클릭 측정 (구글 애널리틱스)
   측정 ID는 각 페이지 <head>에 있고, 여기서는 이벤트만 보냅니다.
   이름·연락처·작성 내용은 보내지 않습니다. */
(function () {
  if (window.__mcGA || typeof window.gtag !== 'function') return;
  window.__mcGA = true;

  function eventName(href) {
    if (/^tel:/i.test(href)) return 'call_click';
    if (/^sms:/i.test(href)) return 'sms_click';
    if (/(^|\/)call\.html\?sms/i.test(href)) return 'sms_click';
    if (/(^|\/)call\.html/i.test(href)) return 'call_click';
    if (/(pf|open)\.kakao\.com/i.test(href)) return 'kakao_click';
    if (/talk\.naver\.com/i.test(href)) return 'talk_click';
    if (/(^|\/)book\.html/i.test(href)) return 'book_click';
    return '';
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    var name = a && eventName(a.getAttribute('href'));
    if (name) window.gtag('event', name);
  }, true);

  /* 매물 검색 조건: 검색 버튼으로 조건을 넣고 들어온 화면에서만 1건 보냅니다. */
  try {
    var sp = new URLSearchParams(location.search);
    if (['complex', 'pyeong', 'min', 'max', 'deal', 'floor', 'dir', 'move'].some(function (k) { return sp.get(k); })) {
      var path = location.pathname;
      var deal = sp.get('deal') || (/(^|-)sale\.html|\/sale\.html/.test(path) ? '매매' : /jeonse\.html/.test(path) ? '전세' : /wolse\.html/.test(path) ? '월세' : '');
      var CX = { skview: 'SK뷰', palucid: '팰루시드', hillstate: '힐스테이트', 'ipark-xi': '아이파크자이', others: '기타' };
      var cx = sp.get('complex') || (path.match(/complex-(skview|palucid|hillstate|ipark-xi)-/) || [])[1] || '';
      var mn = sp.get('min') || '', mx = sp.get('max') || '';
      window.gtag('event', 'listing_search', {
        search_complex: CX[cx] || cx || '전체',
        search_deal: deal || '전체',
        search_pyeong: sp.get('pyeong') || '전체',
        search_price: (mn || mx) ? (mn || '0') + '~' + (mx || '') + '억' : '전체'
      });
    }
  } catch (e) {}

  /* 양식: 휴대폰 번호 확인까지 통과해 안내 상자가 나타났을 때만 1건으로 셉니다. */
  function formDone(n) {
    if (n.nodeType !== 1) return;
    if (n.matches('.cf-done')) window.gtag('event', 'contact_request');
    else if (n.matches('#zb-tour-result > .zb-done')) window.gtag('event', 'tour_request');
    else if (n.matches('#zb-sell-result > .zb-done')) window.gtag('event', 'sell_request');
  }
  new MutationObserver(function (list) {
    list.forEach(function (m) { m.addedNodes.forEach(formDone); });
  }).observe(document.body, { childList: true, subtree: true });
})();
