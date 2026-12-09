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
    '#mc-dock .kakao i{background:#fee500;color:#3c1e1e}' +
    '#mc-dock .talk i{background:#03c75a;color:#fff}' +
    '#mc-dock .blog i{background:#fff;color:#03c75a;border:1.5px solid #03c75a}' +
    '#mc-dock .home i{background:#fff5f4;color:#b5151b;border:1.5px solid #f3b9b4}' +
    '#mc-dock .call{color:#b5151b}' +
    '.contact-bar{display:none!important}' +
    '@media (max-width:900px){body{padding-bottom:0!important}}' +
    '@media print{#mc-dock{display:none}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  var I = {
    call: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1l-2.3 2.2z"/></svg>',
    kakao: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 4C6.9 4 3 7.2 3 11.1c0 2.5 1.6 4.7 4.1 5.9l-.9 3.3c-.1.3.3.6.6.4l3.9-2.6c.4 0 .9.1 1.3.1 5.1 0 9-3.2 9-7.1S17.1 4 12 4z"/></svg>',
    talk: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M4 5h16c.6 0 1 .4 1 1v10c0 .6-.4 1-1 1h-8l-4.5 3.4c-.3.2-.7 0-.7-.4V17H4c-.6 0-1-.4-1-1V6c0-.6.4-1 1-1zm4 4v5h1.6v-2.7L11.5 14H13V9h-1.6v2.7L9.5 9H8z"/></svg>',
    blog: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M5 3h9l5 5v13c0 .6-.4 1-1 1H5c-.6 0-1-.4-1-1V4c0-.6.4-1 1-1zm8 1.5V9h4.5L13 4.5zM7 12v1.6h10V12H7zm0 3.4V17h7v-1.6H7z"/></svg>',
    home: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 3.5 3 10.6V20c0 .6.4 1 1 1h5.5v-5.5h5V21H20c.6 0 1-.4 1-1v-9.4l-9-7.1z"/></svg>'
  };
  var items = [
    ['call', 'tel:01080096252', '전화', false],
    ['kakao', 'https://open.kakao.com/o/se0zQ6hi', '카톡', true],
    ['talk', 'https://talk.naver.com/ct/wy4inii', '톡톡', true],
    ['blog', 'https://blog.naver.com/yn1003-', '블로그', true],
    ['home', 'index.html#featured', '매물', false]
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

  /* 홈페이지가 다른 앱 화면 안에 열려 전화 연결이 막힐 때: 번호를 크게 보여 주고 복사할 수 있게 */
  var framed = false;
  try { framed = window.self !== window.top; } catch (e) { framed = true; }
  var callA = nav.querySelector('a.call');
  if (framed && callA) {
    callA.addEventListener('click', function (ev) {
      ev.preventDefault();
      var old = document.getElementById('mc-call-sheet'); if (old) { old.remove(); return; }
      var s = document.createElement('div'); s.id = 'mc-call-sheet';
      s.style.cssText = 'position:fixed;right:max(76px,calc(env(safe-area-inset-right) + 76px));bottom:calc(18px + env(safe-area-inset-bottom));z-index:51;background:#fff;border:1px solid #f0dcda;border-radius:16px;box-shadow:0 8px 24px rgba(90,8,10,.18);padding:14px 16px;display:grid;gap:8px;font-family:Pretendard,-apple-system,"Apple SD Gothic Neo",sans-serif;min-width:200px';
      s.innerHTML = '<b style="font-size:13px;color:#6b6b70">대표 휴대폰</b><a href="tel:01080096252" target="_top" style="font-size:22px;font-weight:800;color:#b5151b;text-decoration:none">010-8009-6252</a><span style="font-size:13px;color:#6b6b70">사무실 031-222-6252</span><button type="button" style="border:0;border-radius:10px;padding:9px;background:#b5151b;color:#fff;font:inherit;font-weight:700">번호 복사</button>';
      s.querySelector('button').onclick = function () {
        var b = this;
        function done() { b.textContent = '복사했습니다'; }
        if (navigator.clipboard) navigator.clipboard.writeText('010-8009-6252').then(done, function () { b.textContent = '길게 눌러 복사해 주세요'; });
        else b.textContent = '길게 눌러 복사해 주세요';
      };
      document.body.appendChild(s);
    });
  }
})();
