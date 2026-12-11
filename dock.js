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
    '#mc-dock .rp i{background:#1f2a3d;color:#fff}' +
    '#mc-dock .rp{color:#1f2a3d}' +
    '#mc-dock .home i{background:#fff5f4;color:#b5151b;border:1.5px solid #f3b9b4}' +
    '#mc-dock .call{color:#b5151b}' +
    '.contact-bar{display:none!important}' +
    '@media (max-width:900px){#mc-dock{left:0;right:0;bottom:0;flex-direction:row;justify-content:space-around;gap:0;padding:6px max(6px,env(safe-area-inset-right)) calc(6px + env(safe-area-inset-bottom)) max(6px,env(safe-area-inset-left));border-radius:16px 16px 0 0;border-width:1px 0 0}' +
    '#mc-dock a{width:auto;flex:1 1 0;padding:4px 0}#mc-dock i{width:32px;height:32px}' +
    'body{padding-bottom:calc(68px + env(safe-area-inset-bottom))!important}}' +
    '.mc-rp-btn{flex:1 1 100%;display:flex;justify-content:center;align-items:center;gap:6px;margin:8px 0 2px;background:#e8451c;color:#fff!important;font:800 14.5px/1 Pretendard,-apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;padding:10px 12px;border-radius:10px;text-decoration:none;white-space:nowrap;box-shadow:0 3px 10px rgba(232,69,28,.25)}.mc-rp-btn small{font-weight:600;font-size:12.5px;opacity:.9}' +
    '.site-header .nav a[href$="report/"]{background:#e8451c;color:#fff!important;border-radius:999px;font-weight:800}' +
    '@media (min-width:901px){.mc-rp-btn{display:none}}' +
        '@media print{#mc-dock{display:none}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  /* 휴대폰 상단(머리글 아래 줄)에 눈에 띄는 '부동산 리포트' 단추 */
  function addRp() {
    var mt = document.querySelector('.site-header .menu-toggle');
    if (!mt || document.querySelector('.mc-rp-btn') || /\/report\/(index\.html)?$/.test(location.pathname)) return;
    var a = document.createElement('a'); a.className = 'mc-rp-btn'; a.href = '/report/';
    a.innerHTML = '청담 부동산 리포트 <small>시세·세금·추천 매물 →</small>';
    mt.parentNode.appendChild(a);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', addRp); else addRp();

  var I = {
    call: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1l-2.3 2.2z"/></svg>',
    sms: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M4 5h16c.6 0 1 .4 1 1v11c0 .6-.4 1-1 1H4c-.6 0-1-.4-1-1V6c0-.6.4-1 1-1zm1.6 2 6.4 4.6L18.4 7H5.6zM5 9.1V16h14V9.1l-7 5-7-5z"/></svg>',
    kakao: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 4C6.9 4 3 7.2 3 11.1c0 2.5 1.6 4.7 4.1 5.9l-.9 3.3c-.1.3.3.6.6.4l3.9-2.6c.4 0 .9.1 1.3.1 5.1 0 9-3.2 9-7.1S17.1 4 12 4z"/></svg>',
    talk: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M4 5h16c.6 0 1 .4 1 1v10c0 .6-.4 1-1 1h-8l-4.5 3.4c-.3.2-.7 0-.7-.4V17H4c-.6 0-1-.4-1-1V6c0-.6.4-1 1-1zm4 4v5h1.6v-2.7L11.5 14H13V9h-1.6v2.7L9.5 9H8z"/></svg>',
    blog: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M5 3h9l5 5v13c0 .6-.4 1-1 1H5c-.6 0-1-.4-1-1V4c0-.6.4-1 1-1zm8 1.5V9h4.5L13 4.5zM7 12v1.6h10V12H7zm0 3.4V17h7v-1.6H7z"/></svg>',
    yt: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M4.5 6h15c.8 0 1.5.7 1.5 1.5v9c0 .8-.7 1.5-1.5 1.5h-15c-.8 0-1.5-.7-1.5-1.5v-9C3 6.7 3.7 6 4.5 6zM10 9v6l5-3-5-3z"/></svg>',
    rp: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M4 20V10h3v10H4zm6.5 0V4h3v16h-3zM17 20v-7h3v7h-3z"/></svg>',
    home: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 3.5 3 10.6V20c0 .6.4 1 1 1h5.5v-5.5h5V21H20c.6 0 1-.4 1-1v-9.4l-9-7.1z"/></svg>'
  };
  var items = [
    ['call', 'tel:01080096252', '전화', false],
    ['kakao', 'https://open.kakao.com/o/se0zQ6hi', '카톡', true],
    ['talk', 'https://talk.naver.com/ct/wy4inii', '톡톡', true],
    ['rp', '/report/', '리포트', false],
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

/* 방문 분석 + 문의 버튼 클릭 측정
   GA_ID에 구글 애널리틱스 측정 ID(G-로 시작)를 넣으면 켜집니다. 비어 있으면 아무것도 하지 않습니다. */
(function () {
  var GA_ID = '';
  if (!GA_ID || window.__mcGA) return;
  window.__mcGA = true;
  var s = document.createElement('script');
  s.async = true;
  s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
  document.head.appendChild(s);
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { dataLayer.push(arguments); };
  gtag('js', new Date());
  gtag('config', GA_ID);

  function kind(href) {
    if (/^tel:/i.test(href)) return '전화';
    if (/^sms:/i.test(href)) return '문자';
    if (/open\.kakao\.com/i.test(href)) return '카톡';
    if (/talk\.naver\.com/i.test(href)) return '톡톡';
    if (/blog\.naver\.com/i.test(href)) return '블로그';
    if (/youtube\.com|youtu\.be/i.test(href)) return '유튜브';
    if (/map\.kakao\.com|naver\.me|map\.naver\.com/i.test(href)) return '지도';
    return '';
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    var k = kind(a.getAttribute('href'));
    if (!k) return;
    var main = (k === '전화' || k === '문자' || k === '카톡' || k === '톡톡');
    gtag('event', main ? 'contact_click' : 'outbound_click', {
      contact_type: k,
      page_path: location.pathname,
      transport_type: 'beacon'
    });
  }, true);
  document.addEventListener('submit', function (e) {
    if (e.target && e.target.id === 'zb-sell-form') {
      gtag('event', 'sell_request', { page_path: location.pathname, transport_type: 'beacon' });
    }
  }, true);
})();
