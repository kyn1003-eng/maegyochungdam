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

  var bar, msg, btn, ebtn, form, state = { hidden: null };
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

  function won(v) { v = +v || 0; var e = Math.floor(v / 10000), r = v % 10000; return e ? e + '억' + (r ? ' ' + r.toLocaleString('ko-KR') : '') : r.toLocaleString('ko-KR'); }
  async function openEdit() {
    var id = itemId(); if (!id) return;
    if (form) { form.remove(); form = null; return; }
    form = document.createElement('div');
    form.setAttribute('style', 'margin:8px 16px 0;max-width:760px;border:2px solid #E8451C;border-radius:14px;padding:14px;display:grid;gap:10px;background:#fff8f5;font-family:inherit');
    form.textContent = '불러오는 중…';
    form.style.flexBasis = '100%'; form.style.margin = '4px 0 0'; bar.appendChild(form);
    var it, meta, sha;
    try {
      var z = await (await fetch('data/zb.json?t=' + Date.now(), { cache: 'no-store' })).json();
      it = (z.items || []).filter(function (x) { return String(x.id) === id; })[0];
      var j = await gh('data/meta.json?ref=main'); sha = j.sha; meta = JSON.parse(b64ToText(j.content) || '{}');
    } catch (e) { form.textContent = '매물 정보를 불러오지 못했습니다.'; return; }
    if (!it) { form.textContent = '이 매물은 지금 직방 목록에 없어 수정할 수 없습니다.'; return; }
    var m = meta[id] || {}, o = m.o || {};
    var cur = function (k) { return o[k] != null && o[k] !== '' ? o[k] : it[k]; };
    form.innerHTML = '';
    var title = document.createElement('b'); title.textContent = '매물 수정 · ' + it.apt + ' ' + it.dong + ' ' + it.deal; title.style.fontSize = '15px'; form.appendChild(title);
    var fields = {};
    function row(label, key, val, type, hint) {
      var w = document.createElement('label'); w.setAttribute('style', 'display:grid;gap:4px;font-size:13.5px;font-weight:700;color:#333');
      w.appendChild(document.createTextNode(label));
      var inp = type === 'area' ? document.createElement('textarea') : document.createElement('input');
      if (type === 'num') { inp.type = 'number'; inp.inputMode = 'numeric'; }
      if (type === 'area') inp.rows = 7;
      inp.value = val == null ? '' : val;
      inp.setAttribute('style', 'font:inherit;font-size:16px;font-weight:400;padding:10px 12px;border:1px solid #ddd;border-radius:10px;width:100%;box-sizing:border-box;background:#fff');
      w.appendChild(inp);
      if (hint) { var s = document.createElement('span'); s.textContent = hint; s.setAttribute('style', 'font-weight:400;font-size:12.5px;color:#888'); w.appendChild(s); inp.oninput = function () { s.textContent = type === 'num' && inp.value ? won(inp.value) + '만원' : hint; }; if (type === 'num' && inp.value) s.textContent = won(inp.value) + '만원'; }
      form.appendChild(w); fields[key] = inp;
    }
    if (it.deal === '매매') row('매매가 (만원)', 'price', cur('price'), 'num', '예: 85000 = 8억 5,000');
    else row('보증금 (만원)', 'deposit', cur('deposit'), 'num', '예: 47000 = 4억 7,000');
    if (it.deal === '월세') row('월세 (만원)', 'rent', cur('rent'), 'num', '예: 200');
    row('층 표기', 'floor', cur('floor'), 'text', '예: 8층/15층, 중층/20층');
    row('입주', 'movein', cur('movein'), 'text', '예: 즉시, 협의 2027년 3월');
    row('카드 한 줄 소개', 'summary', cur('summary'), 'text', '');
    var defDesc = [it.summary, ''].concat(it.features || []).join('\n');
    row('매물 설명 (상세 화면)', 'desc', m.desc && m.desc.trim() ? m.desc : defDesc, 'area', '');
    var act = document.createElement('div'); act.setAttribute('style', 'display:flex;gap:8px;justify-content:flex-end;align-items:center');
    var note = document.createElement('span'); note.setAttribute('style', 'flex:1;font-size:13px;color:#555');
    var cancel = document.createElement('button'); cancel.type = 'button'; cancel.textContent = '닫기';
    cancel.setAttribute('style', 'border:1px solid #ccc;background:#fff;border-radius:10px;padding:10px 14px;font-weight:700;cursor:pointer');
    cancel.onclick = function () { form.remove(); form = null; };
    var save = document.createElement('button'); save.type = 'button'; save.textContent = '저장';
    save.setAttribute('style', 'border:0;background:#E8451C;color:#fff;border-radius:10px;padding:10px 18px;font-weight:800;font-size:15px;cursor:pointer');
    act.appendChild(note); act.appendChild(cancel); act.appendChild(save); form.appendChild(act);
    save.onclick = async function () {
      save.disabled = true; note.textContent = '저장하는 중…';
      for (var tries = 0; tries < 2; tries++) {
        try {
          var j2 = await gh('data/meta.json?ref=main'); var mt = JSON.parse(b64ToText(j2.content) || '{}');
          var mm = mt[id] || (mt[id] = {}), oo = mm.o || {};
          ['price', 'deposit', 'rent', 'floor', 'movein', 'summary'].forEach(function (k) {
            if (!fields[k]) return;
            var v = fields[k].value.trim(), num = ['price', 'deposit', 'rent'].indexOf(k) >= 0;
            if (num) v = v === '' ? '' : Math.round(+v);
            if (v === '' || String(v) === String(it[k])) delete oo[k]; else oo[k] = v;
          });
          if (it.deal === '전세') { if (oo.deposit != null) oo.price = oo.deposit; else delete oo.price; }
          if (Object.keys(oo).length) mm.o = oo; else delete mm.o;
          var d = fields.desc.value.replace(/\s+$/, '');
          if (!d || d === defDesc) delete mm.desc; else mm.desc = d;
          if (!Object.keys(mm).length) delete mt[id];
          await gh('data/meta.json', { method: 'PUT', body: { message: '매물 수정 ' + id, content: textToB64(JSON.stringify(mt, null, 2) + '\n'), sha: j2.sha, branch: 'main' } });
          note.textContent = '저장했습니다. 1~2분 뒤 홈페이지에 반영됩니다.'; save.disabled = false; return;
        } catch (e) { if (e.status !== 409 || tries) { note.textContent = '저장하지 못했습니다(' + (e.status || e.message) + ').'; save.disabled = false; return; } }
      }
    };
  }

  function mount() {
    if (!itemId()) return;
    if (!bar) {
      bar = document.createElement('div');
      bar.setAttribute('style', 'margin:12px 16px 0;max-width:760px;background:#fff;border:2px solid #E8451C;border-radius:14px;padding:12px 14px;display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center;font-family:inherit');
      var tag = document.createElement('b'); tag.textContent = '대표님 전용'; tag.setAttribute('style', 'font-size:12px;color:#E8451C;white-space:nowrap');
      msg = document.createElement('span'); msg.setAttribute('style', 'flex:1 1 180px;min-width:160px;font-size:13.5px;color:#333;line-height:1.4');
      btn = document.createElement('button'); btn.type = 'button';
      btn.setAttribute('style', 'border:0;border-radius:10px;color:#fff;font-weight:800;font-size:15px;padding:11px 14px;white-space:nowrap;cursor:pointer');
      btn.onclick = toggle;
      ebtn = document.createElement('button'); ebtn.type = 'button'; ebtn.textContent = '매물 수정';
      ebtn.setAttribute('style', 'border:2px solid #E8451C;background:#fff;color:#E8451C;border-radius:10px;font-weight:800;font-size:15px;padding:9px 12px;white-space:nowrap;cursor:pointer');
      ebtn.onclick = openEdit;
      bar.appendChild(tag); bar.appendChild(msg); bar.appendChild(ebtn); bar.appendChild(btn);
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
