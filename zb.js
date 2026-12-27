/* 매교역청담부동산 — 직방 광고 매물 화면 (data/zb.json + 사진·설명·추천은 사이트 저장소) */
(function () {
  'use strict';
  var TEL = 'tel:01080096252';
  var MAIN = ['skview', 'hillstate', 'ipark-xi', 'palucid'];
  var REGION = { skview: '수원시 팔달구', hillstate: '수원시 팔달구', 'ipark-xi': '수원시 팔달구', palucid: '수원시 권선구' };
  var state = { data: null, meta: {}, db: null, assets: null, canEdit: false };

  function el(tag, attrs, kids) {
    var n = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      var v = attrs[k];
      if (v === null || v === undefined || v === false) return;
      if (k === 'text') n.textContent = v;
      else if (k === 'cls') n.className = v;
      else if (k === 'style') n.setAttribute('style', v);
      else if (k.indexOf('on') === 0) n.addEventListener(k.slice(2), v);
      else n.setAttribute(k, v === true ? '' : v);
    });
    (kids || []).forEach(function (c) { if (c) n.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
    return n;
  }
  function won(v) {
    v = +v || 0;
    if (v < 10000) return v.toLocaleString('ko-KR');
    var e = Math.floor(v / 10000), m = v % 10000;
    return e + '억' + (m ? ' ' + m.toLocaleString('ko-KR') : '');
  }
  function wonUnit(v) { v = +v || 0; return won(v) + (v >= 10000 && v % 10000 === 0 ? '원' : '만원'); }
  function priceText(it) {
    if (it.deal === '월세') return won(it.deposit) + ' / ' + it.rent;
    if (it.deal === '전세') return won(it.deposit);
    return won(it.price);
  }
  function priceLong(it) {
    if (it.deal === '월세') return '보증금 ' + wonUnit(it.deposit) + ' / 월 ' + it.rent + '만원';
    return (it.deal === '전세' ? '전세 ' : '매매 ') + wonUnit(it.deal === '전세' ? it.deposit : it.price);
  }
  function meta(id) { return state.meta[id] || {}; }
  function live() { return state.data.items.filter(function (i) { return !meta(i.id).hidden; }); }
  /* 단지 실제 사진 (매물 사진이 없을 때 카드에 씀) */
  var CXPHOTO = { '한일베라체에코플러스': 'img/apt-hanil.jpg', '매교역푸르지오SK뷰': [1,2,3,4,5,6,7,8,9].map(function (n) { return 'img/skview-' + n + '.jpg'; }), '힐스테이트푸르지오수원': [1,2,3,4,5].map(function (n) { return 'img/hillstate-' + n + '.jpg'; }) };
  function cover(it) {
    var m = meta(it.id);
    if (m.photos && m.photos.length) return { src: m.photos[0].url, real: true };
    var cp = CXPHOTO[it.apt];
    if (cp) {
      /* 사진이 여러 장이면 매물번호 순서대로 돌려 써서 고르게 나오게 */
      if (typeof cp !== 'string') {
        var same = state.data.items.filter(function (x) { return x.apt === it.apt; }).map(function (x) { return String(x.id); }).sort();
        cp = cp[Math.max(0, same.indexOf(String(it.id))) % cp.length];
      }
      return { src: cp, real: false };
    }
    return { src: 'img/apt-' + it.key + '.svg', real: false };
  }
  function dealCls(d) { return d === '매매' ? '매매' : d === '전세' ? '전세' : '월세'; }


  /* ---------- 검색 조건용 값(평형·층·입주일) ---------- */
  var PYMAP = {
    skview: [[45, 16], [65, 25], [79, 30], [92, 35], [105, 40], [999, 45]],
    hillstate: [[41, 17], [46, 19], [54, 22], [65, 26], [79, 30], [92, 34], [999, 40]],
    'ipark-xi': [[45, 17], [65, 25], [79, 30], [92, 34], [999, 40]],
    palucid: [[54, 22], [65, 25], [78, 30], [92, 34], [999, 40]]
  };
  function pyLabel(it) {
    var m = PYMAP[it.key], a = parseFloat(it.exclusive);
    if (m && a) { for (var k = 0; k < m.length; k++) if (a < m[k][0]) return m[k][1] + '평'; }
    if (!it.pyeong) return '';
    var sel = document.querySelector('form[role="search"] select[name="pyeong"]');
    var opts = sel ? Array.prototype.map.call(sel.options, function (o) { return parseInt(o.value || o.text, 10); }).filter(function (n) { return n > 0; }) : [];
    if (!opts.length) return it.pyeong + '평';
    var best = opts[0];
    opts.forEach(function (n) { if (Math.abs(n - it.pyeong) < Math.abs(best - it.pyeong)) best = n; });
    return best + '평';
  }
  /* 화면에 보이는 평형: 4개 단지는 검색 조건과 같은 평형, 그 밖은 자료 그대로 */
  function pyShow(it) { return PYMAP[it.key] && parseFloat(it.exclusive) ? pyLabel(it) : it.pyeong ? it.pyeong + '평' : ''; }
  /* 자료에 예전 단지명이 들어와도 화면에는 정식 이름으로 */
  var APTNAME = { skview: '매교역푸르지오SK뷰', hillstate: '힐스테이트푸르지오수원', 'ipark-xi': '수원센트럴아이파크자이', palucid: '매교역팰루시드' };
  function floorLvl(it) {
    if (it.lvl) return it.lvl;
    var f = String(it.floor || ''), m = f.match(/^(저|중|고)층/);
    if (m) return m[1];
    m = f.match(/(\d+)층\s*\/\s*(\d+)층/);
    if (!m) return '';
    var r = +m[1] / +m[2];
    return r <= 1 / 3 ? '저' : r <= 2 / 3 ? '중' : '고';
  }
  function moveIso(v) {
    var t = new Date(), today = t.getFullYear() + '-' + ('0' + (t.getMonth() + 1)).slice(-2) + '-' + ('0' + t.getDate()).slice(-2);
    v = String(v || '');
    var m = v.match(/(\d{4})년\s*(\d{1,2})월\s*(?:(\d{1,2})일|(초순|중순|하순|말))?/);
    if (!m) return today; /* 즉시·협의(날짜 없음)는 지금 입주 가능으로 봅니다 */
    var d = m[3] ? +m[3] : m[4] === '초순' ? 5 : m[4] === '중순' ? 15 : m[4] ? 25 : 1;
    var iso = m[1] + '-' + ('0' + m[2]).slice(-2) + '-' + ('0' + d).slice(-2);
    return iso < today ? today : iso;
  }

  function card(it) {
    var c = cover(it), m = meta(it.id);
    var badges = el('div', { cls: 'badges' }, [el('span', { cls: 'badge ' + dealCls(it.deal), text: it.deal })]);
    if (m.featured) badges.appendChild(el('span', { cls: 'badge pick', text: '추천' }));
    if (m.hidden) badges.appendChild(el('span', { cls: 'badge', style: 'background:#555;color:#fff', text: '내림' }));
    var spec = (it.exclusive ? '전용 ' + it.exclusive + '㎡ · ' : '') + it.dong + ' ' + it.floor;
    return el('a', {
      cls: 'listing-card zb-card', href: 'item.html#' + it.id,
      'data-deal': it.deal, 'data-apt': it.apt, 'data-cx': it.cx, 'data-pyeong': pyLabel(it),
      'data-price': it.deal === '매매' ? it.price : it.deposit, 'data-rent': it.rent,
      'data-floor': floorLvl(it), 'data-dir': it.dir, 'data-move': moveIso(it.movein), 'data-date': it.date
    }, [
      el('div', { cls: 'thumb' }, [
        el('img', { src: c.src, alt: it.apt + ' ' + it.deal + (c.real ? ' 매물 사진' : ' 단지 일러스트'), loading: 'lazy', decoding: 'async', style: 'position:absolute;inset:0;width:100%;height:100%;object-fit:cover' }),
        badges
      ]),
      el('div', { cls: 'card-body' }, [
        el('div', { cls: 'card-name' }, [el('span', { text: it.apt }), el('span', { text: pyShow(it) })]),
        el('div', { cls: 'card-price t-' + dealCls(it.deal), text: priceText(it) }),
        el('div', { cls: 'card-spec num', text: spec }),
        el('div', { cls: 'card-title', text: it.summary }),
        null
      ])
    ]);
  }
  function sortItems(list) {
    return list.slice().sort(function (a, b) { return (b.date || '').localeCompare(a.date || '') || (+b.id - +a.id); });
  }
  function itemsOf(key) { return live().filter(function (i) { return !key || i.key === key || (key === 'others' && MAIN.indexOf(i.key) < 0); }); }

  /* ---------- 메인: 추천 매물 + 아파트 단추 ---------- */
  /* 메인 추천 15개: 매교역 4개 단지 10개 + 매교역 외 단지 5개(한일베라체·동문굿모닝힐·효성해링턴·인계푸르지오 우선) */
  var OTHER_PREF = ['c04', 'c07', 'c10', 'c03'];
  function roundRobin(list, keys, n) {
    var by = {}, out = [];
    list.forEach(function (i) { (by[i.key] = by[i.key] || []).push(i); });
    var order = keys.filter(function (k) { return by[k]; });
    Object.keys(by).forEach(function (k) { if (order.indexOf(k) < 0) order.push(k); });
    var main = order.filter(function (k) { return keys.indexOf(k) >= 0; });
    var rest = order.filter(function (k) { return keys.indexOf(k) < 0; });
    function take(ks) {
      var moved = true;
      while (out.length < n && moved) {
        moved = false;
        ks.forEach(function (k) { if (out.length < n && by[k].length) { out.push(by[k].shift()); moved = true; } });
      }
    }
    take(main); take(rest);
    return out;
  }
  /* 추천 기준: 로열층·즉시입주·인기 평형·남향·설명 있는 매물 우선, 층 문의 매물은 뒤로 */
  function goodScore(i) {
    var s = 0;
    if (i.lvl === '고') s += 3; else if (i.lvl === '중') s += 2; else if (i.lvl === '저') s -= 1;
    if (/문의/.test(i.floor || '')) s -= 3;
    if (i.movein === '즉시') s += 2;
    if (i.pyeong >= 30 && i.pyeong <= 36) s += 2; else if (i.pyeong >= 24 && i.pyeong < 30) s += 1;
    if (/남/.test(i.dir || '')) s += 1;
    if (i.summary && i.summary.length > 8) s += 1;
    if (meta(i.id).photos && meta(i.id).photos.length) s += 3;
    if (i.deal !== '매매') s += 1;
    var md = medianOf(i);
    if (md) { var v = priceVal(i); if (v < md * 0.97) s += 3; else if (v <= md) s += 1; }
    return s;
  }
  /* 같은 단지·거래·평형 매물의 가운데 가격과 비교해 싼 매물 우대 */
  function priceVal(i) { return i.deal === '매매' ? i.price : i.deal === '전세' ? i.deposit : (i.rent || 0) + (i.deposit || 0) * 0.005; }
  var _med = null;
  function medianOf(i) {
    if (!_med) {
      _med = {}; var g = {};
      live().forEach(function (x) { var k = x.key + '|' + x.deal + '|' + x.pyeong; (g[k] = g[k] || []).push(priceVal(x)); });
      Object.keys(g).forEach(function (k) { var a = g[k].sort(function (p, q) { return p - q; }); if (a.length >= 3) _med[k] = a[Math.floor((a.length - 1) / 2)]; });
    }
    return _med[i.key + '|' + i.deal + '|' + i.pyeong] || 0;
  }
  function pickGroup(all, isMain, n) {
    var group = all.filter(function (i) { return (MAIN.indexOf(i.key) >= 0) === isMain; });
    var picked = group.filter(function (i) { return meta(i.id).featured; });
    picked.sort(function (a, b) { return (meta(a.id).featuredOrder || 99) - (meta(b.id).featuredOrder || 99); });
    picked = picked.slice(0, n);
    var left = group.filter(function (i) { return picked.indexOf(i) < 0; });
    left.sort(function (a, b) { return goodScore(b) - goodScore(a); });
    var ex = settings().excludeKeys;
    return picked.concat(roundRobin(left, (isMain ? MAIN : OTHER_PREF).filter(function (k) { return ex.indexOf(k) < 0; }), n - picked.length));
  }
  function settings() {
    var s = state.meta._settings || {};
    return { excludeKeys: s.excludeKeys || ['palucid'], minWolse: s.minWolse == null ? 2 : s.minWolse, mainCount: s.mainCount || 14, otherCount: s.otherCount == null ? 6 : s.otherCount };
  }
  function featuredList() {
    var st = settings();
    var all = sortItems(live()).filter(function (i) { return st.excludeKeys.indexOf(i.key) < 0 || meta(i.id).featured; });
    var list = pickGroup(all, true, st.mainCount).concat(pickGroup(all, false, st.otherCount));
    /* 월세 매물이 최소 개수만큼 들어가게: 체크 안 한 비월세 매물 중 점수 낮은 것과 바꿈 */
    var need = st.minWolse - list.filter(function (i) { return i.deal === '월세'; }).length;
    if (need > 0) {
      var cands = all.filter(function (i) { return i.deal === '월세' && list.indexOf(i) < 0; });
      cands.sort(function (a, b) { return goodScore(b) - goodScore(a); });
      for (var k = list.length - 1; k >= 0 && need > 0 && cands.length; k--) {
        var it = list[k];
        if (it.deal !== '월세' && !meta(it.id).featured) { list[k] = cands.shift(); need--; }
      }
    }
    return list;
  }
  function renderAptButtons(box) {
    if (!box) return;
    box.textContent = '';
    var keys = Object.keys(state.data.complexes);
    keys.sort(function (a, b) {
      var ia = MAIN.indexOf(a), ib = MAIN.indexOf(b);
      if (ia >= 0 || ib >= 0) return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib);
      return state.data.complexes[a].localeCompare(state.data.complexes[b], 'ko');
    });
    var cur = (location.hash || '').slice(1);
    var isApt = document.body.getAttribute('data-zb-page') === 'apt';
    if (isApt) box.appendChild(el('a', { cls: 'zb-apt-btn', href: 'apt.html#all', 'aria-current': (!cur || cur === 'all') ? 'page' : null }, [el('b', { text: '전체' }), el('small', { text: live().length + '건' })]));
    keys.forEach(function (k) {
      var n = itemsOf(k).length;
      if (!isApt && !n) return; /* 첫 화면: 매물 없는 단지는 숨기고 건수도 표시하지 않음 */
      box.appendChild(el('a', { cls: 'zb-apt-btn' + (MAIN.indexOf(k) >= 0 ? ' main' : ''), href: 'apt.html#' + k, 'aria-current': isApt && cur === k ? 'page' : null },
        isApt ? [el('b', { text: state.data.complexes[k] }), el('small', { text: n + '건' })] : [el('b', { text: state.data.complexes[k] })]));
    });
  }
  function renderComplexCounts() {
    document.querySelectorAll('[data-zb-count]').forEach(function (n) {
      var p = n.getAttribute('data-zb-count').split('|');
      n.textContent = itemsOf(p[0]).filter(function (i) { return i.deal === p[1]; }).length;
    });
    document.querySelectorAll('[data-zb-total]').forEach(function (n) { n.textContent = itemsOf(n.getAttribute('data-zb-total')).length + '건'; });
    document.querySelectorAll('[data-zb-deal]').forEach(function (n) { var d = n.getAttribute('data-zb-deal'); n.textContent = live().filter(function (i) { return i.deal === d; }).length + '건'; });
  }
  /* 광고 매물(data/listing-pages.json의 active 글)과 직방 매물 짝짓기 — sync/listingpages.py와 같은 기준 */
  function adItems() {
    var out = [];
    function fnum(f) { var m = /^(\d+)층/.exec(f || ''); return m ? m[1] : null; }
    (state.ads || []).slice().sort(function (a, b) { return (b.date || '').localeCompare(a.date || ''); }).forEach(function (e) {
      var it = live().filter(function (i) {
        if (i.key !== e.key || i.dong !== e.dong || i.deal !== e.deal || String(i.type) !== String(e.type) || i.dir !== e.dir) return false;
        var a = fnum(e.floor), b = fnum(i.floor);
        return (a && b) ? a === b : (String(e.floor).split('/').pop() === String(i.floor || '').split('/').pop());
      })[0];
      if (it) out.push({ it: it, e: e });
    });
    return out;
  }
  function adCard(it, e) {
    var c = card(it);
    c.setAttribute('href', e.file);
    c.classList.add('zb-ad');
    var b = c.querySelector('.badges');
    if (b) b.appendChild(el('span', { cls: 'badge zb-ad-badge', text: '▶ 영상' }));
    var t = c.querySelector('.card-title');
    if (t) t.textContent = '청담 추천 · ' + (e.features || it.summary || '');
    return c;
  }
  function renderHome() {
    var g = document.getElementById('zb-featured');
    if (g) {
      g.textContent = '';
      var seen = {}, ex = settings().excludeKeys;
      /* 청담이 광고(영상·리포트 글)를 만든 매물을 맨 앞에. 직방 광고가 끝나 active가 꺼지면 자동으로 빠짐 */
      var ads = adItems();
      ads.forEach(function (a) { seen[a.it.id] = 1; g.appendChild(adCard(a.it, a.e)); });
      var fl = featuredList().filter(function (i) { return !seen[i.id]; });
      fl.forEach(function (i) { seen[i.id] = 1; g.appendChild(card(i)); });
      g._picked = ads.length + fl.length;
      sortItems(live()).forEach(function (i) { if (!seen[i.id] && ex.indexOf(i.key) < 0) g.appendChild(card(i)); });
      fitFeatured(g);
      if (!g._fitBound) { g._fitBound = true; window.addEventListener('resize', function () { fitFeatured(g); }); window.addEventListener('load', function () { fitFeatured(g); }); }
    }
    renderAptButtons(document.getElementById('zb-apt-buttons'));
    renderComplexCounts();
    var hint = document.getElementById('zb-admin-hint');
    if (hint) { hint.hidden = !state.canEdit; if (state.canEdit && !hint.textContent) hint.textContent = '매물 상세 화면 아래 «관리자» 칸에서 사진을 올리고, «메인 추천 매물에 올리기»를 체크하면 여기에 먼저 나옵니다. 매교역 4개 단지 14개, 그 외 단지 6개까지 보이며, 빈자리는 최근 매물로 자동으로 채웁니다.'; }
  }

  /* 추천 카드: 정확히 2줄 높이 창 + 오른쪽 굵은 막대와 ▲▼ 버튼으로 넘겨 보기 */
  function fitFeatured(g) {
    var cards = g.children; if (!cards.length) return;
    var box = g.parentNode.classList.contains('zb-fbox') ? g.parentNode : null;
    if (!box) {
      box = document.createElement('div'); box.className = 'zb-fbox';
      g.parentNode.insertBefore(box, g); box.appendChild(g);
      var rail = document.createElement('div'); rail.className = 'zb-rail';
      rail.innerHTML = '<button type="button" class="up" aria-label="위로">▲</button><div class="zb-track"><span class="zb-knob"></span></div><button type="button" class="down" aria-label="아래로">▼</button>';
      box.appendChild(rail);
      var step = function () { return g._row || g.clientHeight / 2; };
      rail.querySelector('.up').onclick = function () { g.scrollBy({ top: -step(), behavior: 'smooth' }); };
      rail.querySelector('.down').onclick = function () { g.scrollBy({ top: step(), behavior: 'smooth' }); };
      var track = rail.querySelector('.zb-track'), thumb = rail.querySelector('.zb-knob');
      g.addEventListener('scroll', function () { syncRail(g); }, { passive: true });
      track.addEventListener('click', function (ev) { if (ev.target === thumb) return; var r = track.getBoundingClientRect(); g.scrollBy({ top: (ev.clientY < thumb.getBoundingClientRect().top ? -1 : 1) * step(), behavior: 'smooth' }); });
      var drag = null;
      thumb.addEventListener('pointerdown', function (ev) { drag = { y: ev.clientY, s: g.scrollTop }; thumb.setPointerCapture(ev.pointerId); g.style.scrollSnapType = 'none'; ev.preventDefault(); });
      thumb.addEventListener('pointermove', function (ev) { if (!drag) return; var tr = track.clientHeight - thumb.offsetHeight; if (tr <= 0) return; g.scrollTop = drag.s + (ev.clientY - drag.y) * (g.scrollHeight - g.clientHeight) / tr; });
      var end = function () { if (!drag) return; drag = null; g.style.scrollSnapType = ''; };
      thumb.addEventListener('pointerup', end); thumb.addEventListener('pointercancel', end);
      var note = document.createElement('p'); note.className = 'zb-scroll-note'; box.parentNode.insertBefore(note, box.nextSibling); g._note = note;
    }
    g.style.maxHeight = '';
    var cols = getComputedStyle(g).gridTemplateColumns.split(' ').length;
    var rows = 2, cut = cards[cols * rows];
    /* PC는 항상 4개×2줄, 휴대폰만 화면이 낮으면 1줄 */
    if (cut && cols < 4) { var rh0 = cards[cols].getBoundingClientRect().top - cards[0].getBoundingClientRect().top; if (rh0 > 0 && rh0 * 2 > window.innerHeight * 0.62) { rows = 1; cut = cards[cols]; } }
    box.classList.toggle('zb-nobar', !cut);
    if (cut) {
      var t0 = cards[0].getBoundingClientRect().top;
      var row = cards[cols].getBoundingClientRect().top - t0;
      var gap = parseFloat(getComputedStyle(g).rowGap) || 0;
      g._row = row;
      g.style.maxHeight = Math.round(row * rows - gap) + 'px';
    }
    if (g._note) g._note.textContent = '추천 ' + (g._picked || cards.length) + '개를 먼저, 이어서 매물 전체 ' + cards.length + '개 · 오른쪽 ▲▼ 버튼이나 막대로 넘겨 보세요';
    syncRail(g);
  }
  function syncRail(g) {
    var box = g.parentNode; if (!box || !box.classList.contains('zb-fbox')) return;
    var track = box.querySelector('.zb-track'), thumb = box.querySelector('.zb-knob');
    var max = g.scrollHeight - g.clientHeight, th = track.clientHeight;
    var h = Math.max(28, th * g.clientHeight / Math.max(g.scrollHeight, 1));
    thumb.style.height = h + 'px';
    thumb.style.top = (max > 0 ? (th - h) * g.scrollTop / max : 0) + 'px';
    box.querySelector('.up').disabled = g.scrollTop <= 2;
    box.querySelector('.down').disabled = g.scrollTop >= max - 2;
  }

  /* ---------- 아파트별 목록 ---------- */
  var aptDeal = '';
  function renderApt() {
    var key = (location.hash || '#all').slice(1);
    if (key !== 'all' && !state.data.complexes[key]) key = 'all';
    renderAptButtons(document.getElementById('zb-apt-buttons'));
    var name = key === 'all' ? '전체 매물' : state.data.complexes[key];
    var h = document.getElementById('zb-apt-title'); if (h) h.textContent = name;
    var r = document.getElementById('zb-apt-region'); if (r) r.textContent = key === 'all' ? '직방에 광고 중인 매교역청담부동산 매물' : (REGION[key] || '') ;
    document.title = name + ' 매물 | 매교역청담부동산';
    var list = sortItems(itemsOf(key === 'all' ? '' : key));
    var tabs = document.getElementById('zb-deal-tabs');
    if (tabs) {
      tabs.textContent = '';
      ['', '매매', '전세', '월세'].forEach(function (d) {
        var n = d ? list.filter(function (i) { return i.deal === d; }).length : list.length;
        tabs.appendChild(el('button', { type: 'button', cls: 'deal-tab', 'aria-current': aptDeal === d ? 'page' : null, onclick: function () { aptDeal = d; renderApt(); } }, [(d || '전체') + ' ' + n]));
      });
    }
    if (aptDeal) list = list.filter(function (i) { return i.deal === aptDeal; });
    var g = document.getElementById('zb-apt-grid'); g.textContent = '';
    list.forEach(function (i) { g.appendChild(card(i)); });
    var e = document.getElementById('zb-apt-empty'); if (e) e.hidden = list.length > 0;
    var hb = document.getElementById('zb-hidden-box');
    if (!hb) { hb = el('section', { id: 'zb-hidden-box', cls: 'zb-admin' }); g.parentNode.insertBefore(hb, g.nextSibling); }
    hb.textContent = '';
    var hid = state.canEdit && key === 'all' ? sortItems(state.data.items.filter(function (i) { return meta(i.id).hidden; })) : [];
    hb.hidden = !hid.length;
    if (hid.length) {
      hb.appendChild(el('h2', { text: '홈페이지에서 내린 매물 ' + hid.length + '건' }));
      hb.appendChild(el('p', { cls: 'small muted', text: '관리자에게만 보입니다. 매물을 누르고 «홈페이지에 다시 올리기»를 누르면 다시 보입니다.' }));
      var hg = el('div', { cls: 'listing-grid' }); hid.forEach(function (i) { hg.appendChild(card(i)); }); hb.appendChild(hg);
    }
  }

  /* ---------- 기존 목록 페이지(매매·전세·월세·검색·단지) ---------- */
  function renderLists() {
    document.querySelectorAll('[data-zb-list]').forEach(function (g) {
      var f = {}; g.getAttribute('data-zb-list').split(';').forEach(function (kv) { var p = kv.split('='); if (p[1]) f[p[0]] = p[1]; });
      var list = sortItems(live().filter(function (i) { return (!f.key || i.key === f.key) && (!f.deal || i.deal === f.deal); }));
      g.textContent = '';
      list.forEach(function (i) { g.appendChild(card(i)); });
      var bar = document.querySelector('.result-bar b'); if (bar) bar.textContent = list.length;
      applySearch(f);
    });
  }
  /* 「기타 지역·단지」를 고르면 아파트명 검색칸을 보여 주고, 입력한 이름으로 한 번 더 거릅니다. */
  function aptNorm(v) { return String(v || '').toLowerCase().replace(/이편한/g, 'e편한').replace(/에스클래스/g, 's클래스').replace(/[·.,()-]/g, ''); }
  function aptMatch(name, q) {
    var n = aptNorm(name).replace(/\s+/g, '');
    /* 입력 중인 자음·모음과 끝의 「아파트」는 빼고 비교 */
    var ws = aptNorm(q).replace(/[ㄱ-ㅎㅏ-ㅣ]/g, '').split(/\s+/).map(function (w) { return w.replace(/아파트$/, ''); }).filter(Boolean);
    return ws.every(function (w) { return n.indexOf(w) >= 0 || (ws.length > 1 && /동$/.test(w)); });
  }
  function aptNameField(form, f) {
    var sel = form.querySelector('select[name="complex"]');
    if (!sel || !sel.querySelector('option[value="others"]')) return;
    var dl = document.getElementById('zb-aptname-list'), input = form.querySelector('[name="aptname"]');
    if (!input) {
      dl = el('datalist', { id: 'zb-aptname-list' });
      input = el('input', { cls: 'input', type: 'text', name: 'aptname', list: 'zb-aptname-list', placeholder: '예: 한일베라체', autocomplete: 'off' });
      var box = el('label', { cls: 'field full', style: 'display:none' }, [el('span', { text: '아파트명 검색' }), input, dl]);
      var host = sel.closest('.field'); host.parentNode.insertBefore(box, host.nextSibling);
      var sync = function () { var on = sel.value === 'others'; box.style.display = on ? '' : 'none'; if (!on) input.value = ''; };
      input.addEventListener('input', function () { form.dispatchEvent(new Event('submit', { cancelable: true })); });
      form.addEventListener('reset', function () { setTimeout(sync, 0); });
      /* 페이지의 기본 검색이 먼저 돈 뒤에 실행됩니다 */
      form.addEventListener('submit', function () {
        sync();
        if (!input.value.trim()) return;
        var shown = 0;
        document.querySelectorAll('.listing-grid .listing-card').forEach(function (c) {
          if (!c.hidden && !aptMatch(c.getAttribute('data-apt'), input.value)) c.hidden = true;
          if (!c.hidden) shown++;
        });
        var b = document.querySelector('.result-bar b'); if (b) b.textContent = shown;
        var e = document.getElementById('pv-empty'); if (e) e.hidden = shown > 0;
      });
    }
    var names = {};
    itemsOf('others').forEach(function (i) { if (!f.deal || i.deal === f.deal) names[i.apt] = 1; });
    dl.textContent = '';
    Object.keys(names).sort(function (x, y) { return x.localeCompare(y, 'ko'); }).forEach(function (n) { dl.appendChild(el('option', { value: n })); });
  }
  /* 목록을 그린 뒤 검색 조건을 다시 적용합니다(조건이 목록보다 먼저 들어와도 반영되게). */
  function applySearch(f) {
    var form = document.querySelector('form[role="search"]:not(.search-box)');
    if (!form) return;
    if (f.deal && !form.querySelector('[name="deal"]')) form.appendChild(el('input', { type: 'hidden', name: 'deal', value: f.deal }));
    aptNameField(form, f);
    var q = new URLSearchParams(location.search);
    q.forEach(function (v, k) { var n = form.querySelector('[name="' + k + '"]'); if (n && v) n.value = v; });
    if (!form.__zbLive) {
      form.__zbLive = true;
      form.querySelectorAll('select, input[type="date"]').forEach(function (n) {
        n.addEventListener('change', function () { form.dispatchEvent(new Event('submit', { cancelable: true })); });
      });
    }
    form.dispatchEvent(new Event('submit', { cancelable: true }));
  }

  function visitText(it, ask) {
    return '[매교역청담 홈페이지] ' + it.apt + (pyShow(it) ? ' ' + pyShow(it) : '') + ' ' + it.deal + ' ' + priceText(it) + ' (' + it.dong + ' ' + it.floor + ')\n' +
      (ask ? '이 매물 문의드립니다.' : '이 집을 보러 가고 싶습니다. 가능한 날짜: ');
  }
  function visitCopy(it, ask) {
    var t = visitText(it, ask);
    try { if (navigator.clipboard) navigator.clipboard.writeText(t); else throw 0; } catch (e) {
      var a = document.createElement('textarea'); a.value = t; document.body.appendChild(a); a.select(); try { document.execCommand('copy'); } catch (x) {} a.remove();
    }
    var n = document.createElement('div'); n.className = 'tl-toast'; n.textContent = '매물 정보를 복사했습니다. 대화창에 붙여 넣어 보내 주세요.';
    document.body.appendChild(n); setTimeout(function () { n.remove(); }, 3200);
  }

  /* ---------- 매물 상세 ---------- */
  function row(k, v) { return el('tr', null, [el('th', { scope: 'row', text: k }), el('td', { text: v || '-' })]); }
  function renderItem() {
    var id = (location.hash || '').slice(1);
    var it = state.data.items.filter(function (i) { return i.id === id; })[0];
    var box = document.getElementById('zb-item'); box.textContent = '';
    if (!it) {
      box.appendChild(el('div', { cls: 'empty' }, [el('b', { text: '매물을 찾을 수 없습니다' }), el('a', { href: 'apt.html', text: '전체 매물 보기 →' })]));
      return;
    }
    var m = meta(it.id);
    if (m.hidden && !state.canEdit) {
      box.appendChild(el('div', { cls: 'empty' }, [el('b', { text: '거래가 끝났거나 광고를 내린 매물입니다' }), el('a', { href: 'apt.html', text: '다른 매물 보기 →' })]));
      return;
    }
    if (m.hidden) box.appendChild(el('p', { cls: 'zb-msg', text: '홈페이지에서 내린 매물입니다. 손님에게는 보이지 않습니다.' }));
    document.title = it.apt + ' ' + it.deal + ' ' + priceText(it) + ' | 매교역청담부동산';
    var crumb = document.getElementById('zb-crumb');
    if (crumb) { crumb.textContent = ''; crumb.appendChild(el('a', { href: 'apt.html#' + it.key, text: it.apt }));  }

    var photos = (m.photos || []).slice();
    var main = el('div', { cls: 'zb-photo-main' });
    var thumbs = el('div', { cls: 'zb-photo-thumbs' });
    function show(src, alt) { main.textContent = ''; main.appendChild(el('img', { src: src, alt: alt })); }
    if (photos.length) {
      show(photos[0].url, it.apt + ' 매물 사진 1');
      photos.forEach(function (p, idx) {
        thumbs.appendChild(el('button', { type: 'button', cls: 'zb-pth', 'aria-label': '사진 ' + (idx + 1) + ' 보기', onclick: function () { show(p.url, it.apt + ' 매물 사진 ' + (idx + 1)); } }, [el('img', { src: p.url, alt: '' })]));
      });
    } else {
      var cp = CXPHOTO[it.apt], cv = cover(it);
      var set = cp ? (typeof cp === 'string' ? [cp] : [cv.src].concat(cp.filter(function (s) { return s !== cv.src; }))) : [];
      if (set.length) {
        show(set[0], it.apt + ' 단지 사진 1');
        set.forEach(function (src, idx) {
          thumbs.appendChild(el('button', { type: 'button', cls: 'zb-pth', 'aria-label': '단지 사진 ' + (idx + 1) + ' 보기', onclick: function () { show(src, it.apt + ' 단지 사진 ' + (idx + 1)); } }, [el('img', { src: src, alt: '' })]));
        });
      } else show('img/apt-' + it.key + '.svg', it.apt + ' 단지 일러스트');
    }
    var cxn = photos.length ? 0 : (thumbs.children.length || 0);
    var gallery = el('div', { cls: 'zb-gallery' }, [main, (photos.length > 1 || cxn > 1) ? thumbs : null,
      el('p', { cls: 'small muted', text: photos.length ? '매물 사진 ' + photos.length + '장' : cxn ? '단지 사진입니다. 집 내부 사진은 상담 시 보여 드립니다.' : '실제 사진이 아닌 단지 일러스트입니다. 내부 사진은 상담 시 보여 드립니다.' })]);

    var desc = (m.desc && m.desc.trim()) ? m.desc : [it.summary, ''].concat(it.features.map(function (f) { return '· ' + f; })).join('\n');
    var info = el('table', { cls: 'zb-info' }, [el('tbody', null, [
      row('단지명', it.apt), row('거래 형태', it.deal), row(it.deal === '월세' ? '보증금 / 월세' : it.deal === '전세' ? '전세금' : '매매가', priceLong(it)),
      row('타입', it.type ? it.type + (pyShow(it) ? ' (' + pyShow(it) + '형)' : '') : ''),
      row('면적', it.exclusive ? (it.supply ? '공급 ' + it.supply + '㎡ / ' : '') + '전용 ' + it.exclusive + '㎡' : ''),
      row('동 / 층', it.dong + ' ' + it.floor), row('방향', '거실 기준 ' + it.dir), row('방 / 욕실', it.rooms + '개 / ' + it.baths + '개'),
      row('관리비', it.mgmt ? '월 평균 약 ' + (it.mgmt / 10000) + '만원' : ''), row('입주 가능일', it.movein === '즉시' ? '즉시 입주 가능' : it.movein),
      row('매물 확인일', it.date)
    ])]);
    var side = el('aside', { cls: 'zb-side' }, [
      el('div', { cls: 'badges', style: 'position:static' }, [el('span', { cls: 'badge ' + dealCls(it.deal), text: it.deal }), m.featured ? el('span', { cls: 'badge pick', text: '추천' }) : null]),
      el('h1', { cls: 'zb-title', text: it.apt + (pyShow(it) ? ' ' + pyShow(it) : '') }),
      el('div', { cls: 'price-big t-' + dealCls(it.deal), text: priceText(it) }),
      el('div', { cls: 'small muted', text: '단위: 만원' }),
      el('div', { cls: 'small num', text: (it.exclusive ? '전용 ' + it.exclusive + '㎡ · ' : '') + it.dong + ' ' + it.floor }),
      el('a', { cls: 'zb-visit', href: 'tour.html?m=' + encodeURIComponent([it.apt, pyShow(it), it.deal, priceText(it), [it.dong, it.floor].filter(Boolean).join(' ')].filter(Boolean).join(' · ')) + '#tour-form' }, [el('b', { text: '이 집 투어 신청' }), el('span', { text: '보고 싶은 날짜를 남기시면 일정을 잡아 연락드립니다' })]),
      el('div', { cls: 'zb-ask' }, [
        el('a', { cls: 'btn', href: KAKAO_URL, target: '_blank', rel: 'noopener', onclick: function () { visitCopy(it, true); }, style: 'background:#fee500;border-color:#fee500;color:#191919', text: '카카오톡 문의' }),
        el('a', { cls: 'btn', href: TALK_URL, target: '_blank', rel: 'noopener', onclick: function () { visitCopy(it, true); }, style: 'background:#03c75a;border-color:#03c75a;color:#fff', text: '네이버 톡톡 문의' })]),
      el('a', { cls: 'zb-want-link', href: 'want.html', text: '비슷한 집이 새로 나오면 알림 받기 →' }),
      el('div', { cls: 'small num', text: '대표 휴대폰 010-8009-6252' }),
      el('p', { cls: 'small muted', text: '정확한 동·호수는 상담 시 안내해 드립니다.' })
    ]);
    box.appendChild(el('div', { cls: 'zb-item-top' }, [gallery, side]));
    box.appendChild(el('section', { cls: 'zb-block' }, [el('h2', { text: '매물 설명' }), el('div', { cls: 'zb-desc', text: desc })]));
    box.appendChild(el('section', { cls: 'zb-block' }, [el('h2', { text: '매물 정보' }), info]));
    box.appendChild(el('p', { cls: 'small muted', text: '매교역청담공인중개사사무소 · 대표 공인중개사 김양남 · 중개사무소 등록번호 41115-2026-00008 · 경기도 수원시 팔달구 세지로174번길 4, 1층 · 031-222-6252' }));

    if (state.canEdit) box.appendChild(adminPanel(it, m));
    var others = sortItems(itemsOf(it.key)).filter(function (i) { return i.id !== it.id; }).slice(0, 6);
    if (others.length) {
      var g = el('div', { cls: 'listing-grid' }); others.forEach(function (i) { g.appendChild(card(i)); });
      box.appendChild(el('section', { cls: 'zb-block' }, [el('h2', { text: it.apt + ' 다른 매물' }), g]));
    }
  }

  /* ---------- 관리자(편집 권한자만): 사진·설명·추천 ---------- */
  function save(id, patch) {
    var next = Object.assign({}, meta(id), patch, { updatedAt: new Date().toISOString() });
    state.meta[id] = next;
    return state.db.doc('listings/' + id).set(next);
  }
  function adminPanel(it, m) {
    var msg = el('div', { cls: 'zb-msg', role: 'status' });
    function say(t) { msg.textContent = t; }
    var file = el('input', { type: 'file', accept: 'image/*', multiple: true, cls: 'zb-file' });
    var upBtn = el('button', { type: 'button', cls: 'btn gold', text: '사진 올리기' });
    upBtn.addEventListener('click', function () { file.click(); });
    file.addEventListener('change', async function () {
      var files = Array.prototype.slice.call(file.files || []);
      if (!files.length) return;
      upBtn.disabled = true;
      var photos = (meta(it.id).photos || []).slice();
      try {
        for (var i = 0; i < files.length; i++) {
          say('사진 올리는 중… ' + (i + 1) + '/' + files.length);
          var r = await state.assets.upload(files[i]);
          photos.push({ id: r.id, url: r.url });
        }
        await save(it.id, { photos: photos });
        say('사진 ' + files.length + '장을 올렸습니다.');
        render();
      } catch (e) { say('사진을 올리지 못했습니다. 다시 시도해 주세요.'); }
      upBtn.disabled = false; file.value = '';
    });
    var list = el('div', { cls: 'zb-admin-photos' });
    (m.photos || []).forEach(function (p, idx) {
      list.appendChild(el('div', { cls: 'zb-admin-photo' }, [
        el('img', { src: p.url, alt: '' }),
        el('div', null, [
          idx ? el('button', { type: 'button', cls: 'btn sm', text: '대표로', onclick: async function () { var ph = meta(it.id).photos.slice(); ph.splice(idx, 1); ph.unshift(p); await save(it.id, { photos: ph }); render(); } }) : el('span', { cls: 'small', text: '대표 사진' }),
          el('button', { type: 'button', cls: 'btn sm danger', text: '빼기', onclick: async function () { var ph = meta(it.id).photos.slice(); ph.splice(idx, 1); await save(it.id, { photos: ph }); render(); } })
        ])
      ]));
    });
    var ta = el('textarea', { cls: 'zb-ta', rows: 8 });
    ta.value = (m.desc && m.desc.trim()) ? m.desc : [it.summary, ''].concat(it.features.map(function (f) { return '· ' + f; })).join('\n');
    var saveDesc = el('button', { type: 'button', cls: 'btn', text: '설명 저장', onclick: async function () { try { await save(it.id, { desc: ta.value }); say('설명을 저장했습니다.'); render(); } catch (e) { say('저장하지 못했습니다.'); } } });
    var fav = el('label', { cls: 'zb-fav' }, [el('input', { type: 'checkbox', checked: !!m.featured }), ' 메인 «추천 매물»에 올리기']);
    fav.querySelector('input').addEventListener('change', async function (ev) {
      var on = ev.target.checked, n = Object.keys(state.meta).filter(function (k) { return state.meta[k].featured; }).length;
      try { await save(it.id, { featured: on, featuredOrder: on ? n + 1 : null }); say(on ? '메인 추천 매물에 올렸습니다.' : '추천에서 뺐습니다.'); render(); } catch (e) { say('저장하지 못했습니다.'); }
    });
    var armed = false;
    var hideBtn = el('button', { type: 'button', cls: 'btn sm danger', text: m.hidden ? '홈페이지에 다시 올리기' : '홈페이지에서 내리기', onclick: async function (ev) {
      var b = ev.currentTarget;
      if (!m.hidden && !armed) { armed = true; b.textContent = '한 번 더 누르면 내립니다'; setTimeout(function () { armed = false; b.textContent = '홈페이지에서 내리기'; }, 4000); return; }
      try { await save(it.id, { hidden: !m.hidden, featured: m.hidden ? !!m.featured : false }); say(m.hidden ? '다시 올렸습니다.' : '홈페이지에서 내렸습니다. 손님에게는 더 이상 보이지 않습니다.'); render(); } catch (e) { say('저장하지 못했습니다.'); }
    } });
    return el('section', { cls: 'zb-admin' }, [
      el('h2', { text: '관리자 · 이 매물 꾸미기' }),
      el('p', { cls: 'small muted', text: '이 칸은 홈페이지를 편집할 수 있는 사람에게만 보입니다.' }),
      el('div', { cls: 'zb-admin-row' }, [upBtn, file, fav]), list,
      el('h3', { text: '매물 설명' }), ta, saveDesc,
      el('h3', { text: '홈페이지 노출' }),
      el('p', { cls: 'small muted', text: '거래가 끝난 매물은 바로 내려 주세요. 내린 매물은 «전체 매물» 화면 아래에서 다시 찾을 수 있습니다.' }),
      hideBtn, msg
    ]);
  }


  /* ---------- 매물 내놓기 ---------- */
  var TALK_URL = 'https://talk.naver.com/ct/wy4inii'; /* 네이버 톡톡 채팅 주소(https://talk.naver.com/...)를 넣으면 톡톡 단추가 연결됩니다 */
  var GU = {
    '장안구': ['파장동','정자동','이목동','율전동','천천동','영화동','송죽동','조원동','연무동','상광교동','하광교동'],
    '권선구': ['세류동','평동','고색동','오목천동','평리동','서둔동','구운동','탑동','금곡동','호매실동','곡반정동','권선동','장지동','대황교동','입북동','당수동'],
    '팔달구': ['인계동','매교동','우만동','지동','화서동','고등동','교동','매산로1가','매산로2가','매산로3가','팔달로1가','팔달로2가','팔달로3가','남창동','영동','중동','구천동','남수동','매향동','북수동','신풍동','장안동'],
    '영통구': ['매탄동','원천동','이의동','하동','영통동','신동','망포동']
  };
  function isMobile() { return /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent) || (window.matchMedia && matchMedia('(pointer:coarse)').matches); }
  async function copy(text) {
    try { await navigator.clipboard.writeText(text); return true; } catch (e) {}
    try { var t = document.createElement('textarea'); t.value = text; t.style.position = 'fixed'; t.style.opacity = '0'; document.body.appendChild(t); t.select(); var ok = document.execCommand('copy'); t.remove(); return ok; } catch (e) { return false; }
  }
  var KAKAO_URL = 'https://open.kakao.com/o/se0zQ6hi'; /* 카카오톡 채널 1:1 채팅 주소 */
  function kakaoBtn(text) {
    return el('a', { cls: 'zb-quick-btn kakao', href: KAKAO_URL, target: '_blank', rel: 'noopener', onclick: function () { if (text) copy(text); } },
      [el('b', { text: '카카오톡으로 보내기' }), el('span', { text: '내용이 복사됩니다 · 카카오톡 창에 붙여넣기' })]);
  }
  function talkBtn(text) {
    if (!TALK_URL) return el('span', { cls: 'zb-quick-btn talk off' }, [el('b', { text: '네이버 톡톡' }), el('span', { text: '연결 준비 중' })]);
    return el('a', { cls: 'zb-quick-btn talk', href: TALK_URL, target: '_blank', rel: 'noopener', onclick: function () { if (text) copy(text); } },
      [el('b', { text: text ? '톡톡으로 보내기' : '네이버 톡톡' }), el('span', { text: text ? '내용이 복사됩니다 · 톡톡 창에 붙여넣기' : '톡톡으로 내놓기' })]);
  }
  /* 신청서 보내기 세 가지: 문자 · 카카오톡 · 바로 접수(구글 Apps Script 웹 앱). 주소가 비어 있으면 바로 접수는 숨깁니다. */
  var LEAD_URL = 'https://script.google.com/macros/s/AKfycbxUJs5bxVPSEK71L8qr_HImajnWvWx7urOwSqNQFw5dAv5CTywo6N8-oc9ELBX17yI/exec';
  async function leadSend(kind, form, d) {
    var c = new AbortController(), timer = setTimeout(function () { c.abort(); }, 20000);
    try {
      var r = await fetch(LEAD_URL, { method: 'POST', signal: c.signal, body: JSON.stringify({ kind: kind, phone: d.phone, name: d.name, text: d.text, consent: form.consent.checked, website: form.website.value }) });
      return (await r.json()).ok === true;
    } catch (e) { return false; } finally { clearTimeout(timer); }
  }
  /* o = { kind, form, out, items, label, done, build } — build()는 번호가 맞지 않으면 안내를 띄우고 null */
  function leadWays(o) {
    var form = o.form, out = o.out, btn = form.querySelector('button[type=submit]'), box = el('div', { cls: 'zb-ways' });
    function show(node) { out.textContent = ''; out.appendChild(node); out.scrollIntoView({ behavior: 'smooth', block: 'center' }); }
    function sent(d, msg) {
      show(el('div', null, [el('div', { cls: 'zb-done' }, [el('b', { text: msg }), el('pre', { cls: 'zb-pre', text: d.text }),
        el('div', { cls: 'zb-quick' }, [talkBtn(d.text), el('button', { type: 'button', cls: 'zb-quick-btn copy', onclick: async function (e) { var n = e.currentTarget.firstChild; n.textContent = (await copy(d.text)) ? '복사했습니다' : '위 글을 직접 복사해 주세요'; } }, [el('b', { text: '내용 복사' })])])])]));
    }
    var sms = el('a', { cls: 'zb-way sms', href: 'sms:01080096252', target: '_blank', rel: 'noopener', onclick: function (e) {
      var d = o.build(); if (!d) { e.preventDefault(); return; }
      sms.href = 'sms:01080096252?body=' + encodeURIComponent(d.text);
      sent(d, '문자 창에서 전송을 눌러야 전달됩니다. 문자 창이 열리지 않으면 아래 내용을 010-8009-6252로 보내 주세요.');
    } }, [el('b', { text: '문자로 보내기' }), el('span', { text: '적으신 내용이 담긴 문자 창이 열립니다' })]);
    var kakao = el('a', { cls: 'zb-way kakao', href: KAKAO_URL, target: '_blank', rel: 'noopener', onclick: function (e) {
      var d = o.build(); if (!d) { e.preventDefault(); return; }
      copy(d.text);
      sent(d, '카카오톡 대화창에 붙여넣고 전송해 주세요. 아래 내용이 복사됩니다.');
    } }, [el('b', { text: '카카오톡으로 보내기' }), el('span', { text: '내용이 복사됩니다 · 대화창에 붙여넣기' })]);
    btn.parentNode.insertBefore(box, btn);
    var mobile = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent); if (mobile) box.appendChild(sms); box.appendChild(kakao);
    var last = form.querySelectorAll('p.small.muted'); last = last[last.length - 1];
    if (!LEAD_URL) { btn.style.display = 'none'; if (last) last.textContent = '적으신 내용은 홈페이지에 저장되지 않으며, 문자나 카카오톡에서 전송하시면 대표 공인중개사에게 바로 전달됩니다.'; }
    else {
      var direct = el('div', { cls: 'zb-direct' }, [
        el('b', { text: o.label }), el('span', { cls: 'small', text: '문자나 카카오톡 없이 여기서 바로 접수됩니다.' }),
        el('p', { cls: 'small muted', style: 'margin:0', text: '수집 항목: 휴대폰 번호(필수), ' + o.items + '(선택) / 이용 목적: 부동산 상담 회신과 상담 이력 관리 / 보유 기간: 상담이 끝난 날로부터 1년. 동의하지 않으실 수 있으며, 이 경우 문자·카카오톡·전화로 상담하실 수 있습니다.' }),
        el('a', { cls: 'small', href: 'privacy.html', target: '_blank', rel: 'noopener', text: '개인정보처리방침 보기' }),
        el('label', { cls: 'check' }, [el('input', { type: 'checkbox', name: 'consent' }), el('span', { text: '개인정보 수집·이용에 동의합니다. (바로 접수할 때 필수)' })]), btn]);
      btn.textContent = o.label; box.appendChild(direct);
      form.appendChild(el('div', { cls: 'sr-only', 'aria-hidden': 'true' }, [el('input', { name: 'website', tabindex: '-1', autocomplete: 'off' })]));
      if (last) last.textContent = '문자·카카오톡은 전송을 누르셔야 전달되고, 「' + o.label + '」는 누르는 즉시 대표 공인중개사에게 접수됩니다.';
    }
    form.addEventListener('submit', async function (ev) {
      ev.preventDefault();
      var d = o.build(); if (!d || !LEAD_URL) return;
      if (!form.consent.checked) { show(el('p', { cls: 'zb-msg', text: '바로 접수하시려면 개인정보 수집·이용에 동의해 주세요.' })); form.consent.focus({ preventScroll: true }); return; }
      btn.disabled = true; btn.textContent = '접수 중입니다';
      var ok = await leadSend(o.kind, form, d);
      btn.textContent = ok ? '접수 완료' : o.label; btn.disabled = ok;
      /* 접수가 확인됐을 때만 .zb-done을 바로 넣어 방문 통계에 1건으로 잡히게 합니다. */
      if (ok) show(el('div', { cls: 'zb-done' }, [el('b', { text: o.done }), el('pre', { cls: 'zb-pre', text: d.text })]));
      else show(el('p', { cls: 'zb-msg', text: '접수가 확인되지 않았습니다. 위의 문자나 카카오톡으로 보내 주시거나 010-8009-6252로 전화해 주세요.' }));
    });
  }
  function renderSell() {
    var form = document.getElementById('zb-sell-form'); if (!form || form.dataset.ready) return;
    form.dataset.ready = '1';
    document.querySelectorAll('[data-talk]').forEach(function (a) { a.replaceWith(talkBtn('')); });
    document.querySelectorAll('a[href="#zb-sell-form"]').forEach(function (n) { n.addEventListener('click', function (e) { e.preventDefault(); form.scrollIntoView({ behavior: 'smooth', block: 'start' }); form.phone.focus({ preventScroll: true }); }); });
    var gu = form.querySelector('[name=gu]'), dn = form.querySelector('[name=dongName]');
    Object.keys(GU).forEach(function (g) { gu.appendChild(el('option', { value: g, text: g })); });
    gu.addEventListener('change', function () { dn.textContent = ''; dn.appendChild(el('option', { value: '', text: '동 선택' })); (GU[gu.value] || []).forEach(function (d) { dn.appendChild(el('option', { value: d, text: d })); }); });
    function sync() { var v = (form.querySelector('[name=apt]:checked') || {}).value; form.querySelectorAll('[data-show]').forEach(function (n) { n.hidden = n.getAttribute('data-show') !== v; }); }
    form.querySelectorAll('[name=apt]').forEach(function (r) { r.addEventListener('change', sync); });
    var out = document.getElementById('zb-sell-result');
    leadWays({ kind: 'sell', form: form, out: out, items: '성함, 단지·동·호수, 거래 유형, 요청 내용', label: '바로 내놓기', done: '매물 접수가 완료되었습니다. 확인한 뒤 남겨 주신 번호로 연락드리겠습니다.', build: function () {
      var f = new FormData(form), g = function (k) { return String(f.get(k) || '').trim(); };
      var phone = g('phone').replace(/[^0-9]/g, '');
      out.textContent = '';
      if (!/^0\d{8,10}$/.test(phone)) { out.appendChild(el('p', { cls: 'zb-msg', text: '휴대폰 번호를 확인해 주세요. 번호만 남기셔도 접수됩니다.' })); form.phone.focus(); return null; }
      var ap = g('apt'), apt = ap === '직접 입력' ? g('aptEtc') : ap === '주소로 찾기' ? ['경기 수원시', g('gu'), g('dongName'), g('aptAddr')].filter(Boolean).join(' ') : ap;
      var loc = [apt, g('dong') ? g('dong') + '동' : '', g('ho') ? g('ho') + '호' : ''].filter(Boolean).join(' ');
      var pf = phone.length === 11 ? phone.replace(/(\d{3})(\d{4})(\d{4})/, '$1-$2-$3') : phone;
      var text = ['[매교역청담부동산 매물 내놓기]', loc ? '매물: ' + loc : '', g('deal') ? '거래: ' + g('deal') : '', g('memo') ? '내용: ' + g('memo') : '', g('name') ? '성함: ' + g('name') : '', '연락처: ' + pf].filter(Boolean).join('\n');
      return { phone: phone, name: g('name'), text: text };
    } });
  }
  function renderTour() {
    var form = document.getElementById('zb-tour-form'); if (!form || form.dataset.ready) return;
    form.dataset.ready = '1';
    var picked = ''; try { picked = new URLSearchParams(location.search).get('m') || ''; } catch (e) {}
    picked = picked.slice(0, 200);
    var itemBox = document.getElementById('zb-tour-item');
    if (picked && itemBox) { itemBox.hidden = false; itemBox.appendChild(el('b', { text: '보고 싶은 매물' })); itemBox.appendChild(el('span', { text: picked })); }
    var out = document.getElementById('zb-tour-result');
    leadWays({ kind: 'tour', form: form, out: out, items: '성함, 희망 단지·거래·평형·예산, 입주·투어 희망 일정, 요청 내용', label: '바로 신청하기', done: '매물투어 신청이 접수되었습니다. 방문 가능한 시간을 확인한 뒤 남겨 주신 번호로 연락드리겠습니다.', build: function () {
      var f = new FormData(form), g = function (k) { return String(f.get(k) || '').trim(); };
      var phone = g('phone').replace(/[^0-9]/g, '');
      out.textContent = '';
      if (!/^0\d{8,10}$/.test(phone)) { out.appendChild(el('p', { cls: 'zb-msg', text: '휴대폰 번호를 확인해 주세요. 번호만 남기셔도 접수됩니다.' })); form.phone.focus(); return null; }
      var apts = f.getAll('apt').map(String).join(', ');
      var md = function (d) { var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(d); if (!m) return d; var w = '일월화수목금토'.charAt(new Date(+m[1], +m[2] - 1, +m[3]).getDay()); return (+m[2]) + '월 ' + (+m[3]) + '일(' + w + ')'; };
      var days = [g('date'), g('date2')].filter(Boolean).map(md).join(', ');
      var when = [days, g('time')].filter(Boolean).join(' ');
      var pf = phone.length === 11 ? phone.replace(/(\d{3})(\d{4})(\d{4})/, '$1-$2-$3') : phone;
      var text = ['[매교역청담부동산 매물투어 신청]', picked ? '매물: ' + picked : '', apts ? '단지: ' + apts : '', g('deal') ? '거래: ' + g('deal') : '', g('size') ? '평형: ' + g('size') : '', g('budget') ? '예산: ' + g('budget') : '', g('move') ? '입주 희망: ' + g('move') : '', when ? '투어 희망: ' + when : '', g('memo') ? '내용: ' + g('memo') : '', g('name') ? '성함: ' + g('name') : '', '연락처: ' + pf].filter(Boolean).join('\n');
      return { phone: phone, name: g('name'), text: text };
    } });
  }
  function render() {
    var page = document.body.getAttribute('data-zb-page');
    if (page === 'home') renderHome();
    if (page === 'apt') renderApt();
    if (page === 'item') renderItem();
    if (page === 'list') renderLists();
    if (page === 'sell') renderSell();
    if (page === 'tour') renderTour();
    document.querySelectorAll('[data-zb-n]').forEach(function (n) { n.textContent = live().length; });
  }

  function fixPhoneLinks() { document.querySelectorAll('a[href^="tel:"],a[href^="sms:"]').forEach(function (a) { a.setAttribute('target', '_blank'); a.setAttribute('rel', 'noopener'); }); }
  async function boot() {
    fixPhoneLinks();
    try {
      var r = await fetch('data/zb.json', { cache: 'no-cache' });
      state.data = await r.json();
      state.data.items.forEach(function (i) { if (APTNAME[i.key]) i.apt = APTNAME[i.key]; });
    } catch (e) { return; }
    try {
      var asof = state.data.asof || '', ap = asof.split('-');
      
      if (ap.length === 3) {
        document.querySelectorAll('[data-zb-asof]').forEach(function (n) { n.textContent = ap.join('.'); });
        document.querySelectorAll('[data-zb-asof-ko]').forEach(function (n) { n.textContent = ap[0] + '년 ' + (+ap[1]) + '월 ' + (+ap[2]) + '일'; });
      }
    } catch (e) {}
    try { var mr = await fetch('data/meta.json', { cache: 'no-store' }); if (mr.ok) state.meta = await mr.json(); } catch (e) {}
    if (document.body.getAttribute('data-zb-page') === 'home') {
      try { var lr = await fetch('data/listing-pages.json', { cache: 'no-store' }); if (lr.ok) state.ads = (await lr.json()).filter(function (e) { return e.active; }); } catch (e) {}
    }
    /* 관리자 화면에서 고친 가격·요약 등 덮어쓰기 */
    try { state.data.items.forEach(function (i) { var o = (state.meta[i.id] || {}).o; if (o) Object.keys(o).forEach(function (k) { if (o[k] !== '' && o[k] != null) i[k] = o[k]; }); }); } catch (e) {}
    render();
    window.addEventListener('hashchange', function () { aptDeal = ''; render(); window.scrollTo(0, 0); });
    if (!window.claude || !window.claude.use) return;
    try {
      var db = await window.claude.use('db');
      if (db) {
        state.db = db;
        var done = false, timer = setTimeout(function () { done = true; }, 10000);
        db.collection('listings').onSnapshot(function (snap) {
          clearTimeout(timer);
          var mm = {}; snap.docs.forEach(function (d) { var did = d.id || (d.ref && d.ref.id) || ''; if (did) mm[did] = Object.assign({}, d.data()); });
          state.meta = mm; render();
        }, function () { clearTimeout(timer); });
      }
      var assets = await window.claude.use('assets');
      if (assets && db) { state.assets = assets; state.canEdit = true; render(); }
    } catch (e) { /* 저장소 없이도 화면은 그대로 보입니다 */ }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
