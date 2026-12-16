/* 대표님 전용: 매물 상세 화면에서 바로 「매물 내리기 / 다시 올리기」.
   관리 열쇠(GitHub 토큰)가 이 기기에 저장돼 있을 때만 보인다(admin.html에서 한 번 넣으면 저장됨).
   손님 기기에는 아무것도 나타나지 않는다. */
(function () {
  var REPO = 'kyn1003-eng/maegyochungdam', API = 'https://api.github.com/repos/' + REPO + '/contents/';
  var token = '';
  try { token = localStorage.getItem('mc_gh_token') || ''; } catch (e) {}
  if (!token) return;

  function b64ToText(b) { var bin = atob(b.replace(/\n/g, '')); var u = new Uint8Array(bin.length); for (var i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); return new TextDecoder().decode(u); }
  function textToB64(t) { var u = new TextEncoder().encode(t), s = ''; for (var i = 0; i < u.length; i += 8192) s += String.fromCharCode.apply(null, u.subarray(i, i + 8192)); return btoa(s); }
  async function gh(path, opt) {
    opt = opt || {};
    var r = await fetch(API + path, { method: opt.method || 'GET', headers: { Authorization: 'Bearer ' + token, Accept: 'application/vnd.github+json' }, body: opt.body ? JSON.stringify(opt.body) : undefined, cache: 'no-store' });
    if (!r.ok) { var e = new Error('HTTP ' + r.status); e.status = r.status; throw e; }
    return r.json();
  }
  function today() { var d = new Date(Date.now() + 9 * 3600e3); return d.toISOString().slice(0, 10); }
  function itemId() { var h = (location.hash || '').replace('#', ''); var q = new URLSearchParams(location.search).get('id'); return (q || h || '').trim(); }

  var bar, msg, btn, state = { hidden: null };
  function setMsg(t) { msg.textContent = t; }
  function paint() {
    if (state.hidden === null) { btn.disabled = true; btn.textContent = '확인 중…'; return; }
    btn.disabled = false;
    btn.textContent = state.hidden ? '다시 올리기' : '이 매물 내리기';
    btn.style.background = state.hidden ? '#1d1d1f' : '#E8451C';
    setMsg(state.hidden ? '지금 손님에게 안 보이는 매물입니다.' : '지금 손님에게 보이는 매물입니다.');
  }
  async function load(id) {
    state.hidden = null; paint();
    try {
      var j = await gh('data/meta.json?ref=main');
      var meta = JSON.parse(b64ToText(j.content) || '{}');
      state.hidden = !!(meta[id] && meta[id].hidden); paint();
    } catch (e) {
      setMsg(e.status === 401 ? '관리 열쇠가 만료됐습니다. admin.html에서 다시 넣어 주세요.' : '관리 정보를 불러오지 못했습니다.');
      btn.disabled = true;
    }
  }
  async function toggle() {
    var id = itemId(); if (!id) return;
    var hide = !state.hidden;
    if (!confirmBox(hide)) return;
    btn.disabled = true; setMsg('저장하는 중…');
    for (var tries = 0; tries < 2; tries++) {
      try {
        var j = await gh('data/meta.json?ref=main');
        var meta = JSON.parse(b64ToText(j.content) || '{}');
        var m = meta[id] || (meta[id] = {});
        if (hide) { m.hidden = true; m.downAt = today(); } else { delete m.hidden; delete m.downAt; if (!Object.keys(m).length) delete meta[id]; }
        await gh('data/meta.json', { method: 'PUT', body: { message: (hide ? '매물 내림 ' : '매물 다시 올림 ') + id, content: textToB64(JSON.stringify(meta, null, 2) + '\n'), sha: j.sha, branch: 'main' } });
        state.hidden = hide; paint();
        setMsg(hide ? '내렸습니다. 1~2분 뒤 홈페이지 전체에서 사라집니다.' : '다시 올렸습니다. 1~2분 뒤 홈페이지에 나타납니다.');
        return;
      } catch (e) { if (e.status !== 409 || tries) { setMsg('저장하지 못했습니다(' + (e.status || e.message) + '). 잠시 후 다시 눌러 주세요.'); btn.disabled = false; return; } }
    }
  }
  function confirmBox(hide) { return window.confirm(hide ? '이 매물을 홈페이지에서 내릴까요?\n(거래 완료·광고 종료 등. 나중에 다시 올릴 수 있습니다)' : '이 매물을 홈페이지에 다시 올릴까요?'); }

  function mount() {
    if (!itemId()) return;
    if (!bar) {
      bar = document.createElement('div');
      bar.setAttribute('style', 'margin:12px 16px 0;max-width:760px;background:#fff;border:2px solid #E8451C;border-radius:14px;padding:12px 14px;display:flex;gap:10px;align-items:center;font-family:inherit');
      var tag = document.createElement('b'); tag.textContent = '대표님 전용'; tag.setAttribute('style', 'font-size:12px;color:#E8451C;white-space:nowrap');
      msg = document.createElement('span'); msg.setAttribute('style', 'flex:1;font-size:13.5px;color:#333;line-height:1.4');
      btn = document.createElement('button'); btn.type = 'button';
      btn.setAttribute('style', 'border:0;border-radius:10px;color:#fff;font-weight:800;font-size:15px;padding:11px 14px;white-space:nowrap;cursor:pointer');
      btn.onclick = toggle;
      bar.appendChild(tag); bar.appendChild(msg); bar.appendChild(btn);
    }
    place();
    load(itemId());
  }
  function place() {
    if (!bar) return;
    var g = document.querySelector('.zb-gallery');
    if (g && g.parentNode && bar.nextSibling !== g) { g.parentNode.insertBefore(bar, g); return; }
    if (!document.body.contains(bar)) { var mainEl = document.querySelector('main') || document.body; mainEl.insertBefore(bar, mainEl.firstChild); }
  }
  new MutationObserver(function () { if (bar && (!document.body.contains(bar) || (document.querySelector('.zb-gallery') && bar.nextSibling !== document.querySelector('.zb-gallery')))) place(); }).observe(document.documentElement, { childList: true, subtree: true });
  window.addEventListener('hashchange', mount);
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount); else mount();
})();
