/* 오른쪽 빠른 연결 버튼 */
(function () {
  if (document.getElementById('mc-dock')) return;
  var css = '' +
    '#mc-dock{position:fixed;right:max(10px,env(safe-area-inset-right));bottom:calc(18px + env(safe-area-inset-bottom));z-index:50;display:flex;flex-direction:column;gap:2px;padding:6px;background:#fff;border:1px solid #f0dcda;border-radius:18px;box-shadow:0 8px 24px rgba(90,8,10,.18)}' +
    '#mc-dock a{display:flex;flex-direction:column;align-items:center;gap:2px;width:52px;padding:6px 0 5px;border-radius:12px;text-decoration:none;color:#3a3a3d;font:700 10.5px/1.2 Pretendard,-apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;letter-spacing:-.02em}' +
    '#mc-dock a:hover{background:#fff5f4}' +
    '#mc-dock i{display:grid;place-items:center;width:34px;height:34px;border-radius:10px;font-style:normal}' +
    '#mc-dock svg{width:19px;height:19px;display:block}' +
    '#mc-dock .call i{background:linear-gradient(135deg,#f0362b,#b5151b);color:#fff}' +
    '#mc-dock .sms i{background:#fff;color:#b5151b;border:1.5px solid #b5151b}' +
    '#mc-dock .kakao i{background:#fee500;color:#3c1e1e}' +
    '#mc-dock .talk i{background:#03c75a;color:#fff}' +
    '#mc-dock .blog i{background:#fff;color:#03c75a;border:1.5px solid #03c75a}' +
    '#mc-dock .yt i{background:#fff;color:#e1251b;border:1.5px solid #e1251b}' +
    '#mc-dock .home i{background:#fff5f4;color:#b5151b;border:1.5px solid #f3b9b4}' +
    '#mc-dock .call{color:#b5151b}' +
    '.contact-bar{display:none!important}' +
    '@media (max-width:900px){#mc-dock{left:0;right:0;bottom:0;flex-direction:row;justify-content:space-around;gap:0;padding:6px max(6px,env(safe-area-inset-right)) calc(6px + env(safe-area-inset-bottom)) max(6px,env(safe-area-inset-left));border-radius:16px 16px 0 0;border-width:1px 0 0}' +
    '#mc-dock a{width:auto;flex:1 1 0;padding:4px 0}#mc-dock i{width:32px;height:32px}' +
    'body{padding-bottom:calc(68px + env(safe-area-inset-bottom))!important}}' +
    '@media print{#mc-dock{display:none}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  var I = {
    call: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1l-2.3 2.2z"/></svg>',
    sms: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M4 5h16c.6 0 1 .4 1 1v11c0 .6-.4 1-1 1H4c-.6 0-1-.4-1-1V6c0-.6.4-1 1-1zm1.6 2 6.4 4.6L18.4 7H5.6zM5 9.1V16h14V9.1l-7 5-7-5z"/></svg>',
    kakao: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 4C6.9 4 3 7.2 3 11.1c0 2.5 1.6 4.7 4.1 5.9l-.9 3.3c-.1.3.3.6.6.4l3.9-2.6c.4 0 .9.1 1.3.1 5.1 0 9-3.2 9-7.1S17.1 4 12 4z"/></svg>',
    talk: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M4 5h16c.6 0 1 .4 1 1v10c0 .6-.4 1-1 1h-8l-4.5 3.4c-.3.2-.7 0-.7-.4V17H4c-.6 0-1-.4-1-1V6c0-.6.4-1 1-1zm4 4v5h1.6v-2.7L11.5 14H13V9h-1.6v2.7L9.5 9H8z"/></svg>',
    blog: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M5 3h9l5 5v13c0 .6-.4 1-1 1H5c-.6 0-1-.4-1-1V4c0-.6.4-1 1-1zm8 1.5V9h4.5L13 4.5zM7 12v1.6h10V12H7zm0 3.4V17h7v-1.6H7z"/></svg>',
    yt: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M4.5 6h15c.8 0 1.5.7 1.5 1.5v9c0 .8-.7 1.5-1.5 1.5h-15c-.8 0-1.5-.7-1.5-1.5v-9C3 6.7 3.7 6 4.5 6zM10 9v6l5-3-5-3z"/></svg>',
    home: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 3.5 3 10.6V20c0 .6.4 1 1 1h5.5v-5.5h5V21H20c.6 0 1-.4 1-1v-9.4l-9-7.1z"/></svg>'
  };
  var items = [
    ['call', 'tel:01080096252', '전화', false],
    ['kakao', 'https://open.kakao.com/o/se0zQ6hi', '카톡', true],
    ['talk', 'https://talk.naver.com/ct/wy4inii', '톡톡', true],
    ['blog', 'https://blog.naver.com/yn1003-', '블로그', true],
    ['yt', 'https://www.youtube.com/channel/UCO542LmXn5EFLCnvHFq-dvA', '유튜브', true],
    ['home', 'apt.html#all', '매물', false]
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

  /* 다른 앱 화면 안에 열려 전화 연결이 막힐 때: 새 창으로 전화 연결 페이지를 열어 바로 다이얼로 넘김 */
  var framed = false;
  try { framed = window.self !== window.top; } catch (e) { framed = true; }
  var callA = nav.querySelector('a.call');
  if (framed && callA) { callA.href = 'https://maegyochungdam.com/call.html'; callA.target = '_blank'; callA.rel = 'noopener'; }
  var smsA = nav.querySelector('a.sms');
  if (framed && smsA) { smsA.href = 'https://maegyochungdam.com/call.html?sms'; smsA.target = '_blank'; smsA.rel = 'noopener'; }
})();

/* PC 왼쪽 메뉴 버튼 (넓은 화면에서만) */
(function () {
  if (document.getElementById('mc-side')) return;
  var css = '' +
    '#mc-side{display:none}' +
    '@media (min-width:1280px){#mc-side{position:fixed;left:max(12px,env(safe-area-inset-left));top:50%;transform:translateY(-50%);z-index:50;display:flex;flex-direction:column;gap:2px;width:104px;padding:8px 6px;background:#fff;border:1px solid #f0dcda;border-radius:18px;box-shadow:0 8px 24px rgba(90,8,10,.18)}}' +
    '#mc-side b{display:block;padding:4px 0 8px;margin-bottom:4px;border-bottom:1px solid #f0dcda;text-align:center;color:#b5151b;font:800 12px/1.2 Pretendard,-apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;letter-spacing:-.02em}' +
    '#mc-side a{display:block;padding:9px 6px;border-radius:10px;text-align:center;text-decoration:none;color:#3a3a3d;font:700 13px/1.25 Pretendard,-apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;letter-spacing:-.03em;word-break:keep-all}' +
    '#mc-side a:hover{background:#fff5f4;color:#b5151b}' +
    '#mc-side a.on{background:linear-gradient(135deg,#f0362b,#b5151b);color:#fff}' +
    '#mc-side a.sell{margin-top:4px;border:1.5px solid #b5151b;color:#b5151b}' +
    '#mc-side a.sell.on{color:#fff}' +
    '@media print{#mc-side{display:none!important}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  var items = [];
  var src = document.querySelectorAll('#site-nav > a');
  if (src.length) {
    src.forEach(function (a) { items.push([a.getAttribute('href'), a.textContent.trim()]); });
  } else {
    items = [['home.html', '홈'], ['sale.html', '매매'], ['jeonse.html', '전세'], ['wolse.html', '월세'], ['complex.html', '아파트 단지정보'], ['market.html', '매교역 시세정보'], ['about.html', '청담부동산 소개'], ['sell.html', '매물 내놓기']];
  }
  var here = (location.pathname.split('/').pop() || 'index.html');
  if (here === 'index.html') here = 'home.html';

  var nav = document.createElement('nav');
  nav.id = 'mc-side'; nav.setAttribute('aria-label', '메뉴');
  nav.innerHTML = '<b>메뉴</b>';
  items.forEach(function (x) {
    var a = document.createElement('a');
    a.href = x[0]; a.textContent = x[1];
    if (x[0] === 'sell.html') a.className = 'sell';
    if (x[0].split('#')[0] === here) a.className += ' on';
    nav.appendChild(a);
  });
  var add = function () { document.body.appendChild(nav); };
  if (document.body) add(); else document.addEventListener('DOMContentLoaded', add);
})();
