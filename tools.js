(function () {
  var KAKAO = 'https://pf.kakao.com/_xmxaMxnX/chat', TALK = 'https://talk.naver.com/ct/wy4inii', PHONE = '01080096252';
  function $(id) { return document.getElementById(id); }
  function num(v) { v = String(v || '').replace(/[^0-9.]/g, ''); return v ? parseFloat(v) : 0; }
  function won(w) { return Math.round(w).toLocaleString('ko-KR') + '원'; }
  function man(m) {
    m = Math.round(m);
    var e = Math.floor(m / 10000), r = m % 10000;
    if (e && r) return e + '억 ' + r.toLocaleString('ko-KR') + '만원';
    if (e) return e + '억원';
    return r.toLocaleString('ko-KR') + '만원';
  }
  function copy(t) {
    try { if (navigator.clipboard) { navigator.clipboard.writeText(t); return; } } catch (e) {}
    var a = document.createElement('textarea'); a.value = t; document.body.appendChild(a); a.select();
    try { document.execCommand('copy'); } catch (e) {} a.remove();
  }
  function toast(t) {
    var n = document.createElement('div'); n.className = 'tl-toast'; n.textContent = t; document.body.appendChild(n);
    setTimeout(function () { n.remove(); }, 3200);
  }
  function hookSend(box, getText) {
    box.querySelectorAll('[data-send]').forEach(function (a) {
      var k = a.getAttribute('data-send');
      if (k === 'kakao') a.href = KAKAO;
      if (k === 'talk') a.href = TALK;
      a.addEventListener('click', function (ev) {
        var t = getText();
        if (k === 'sms') { a.href = 'sms:' + PHONE + (/iPhone|iPad/.test(navigator.userAgent) ? '&' : '?') + 'body=' + encodeURIComponent(t); return; }
        copy(t); toast('문의 내용을 복사했습니다. 대화창에 붙여 넣어 보내 주세요.');
      });
    });
  }
  window.TL = { copy: copy, toast: toast };

  /* ---------- 중개보수 ---------- */
  var SALE = [[5000, .006, 25], [20000, .005, 80], [90000, .004, 0], [120000, .005, 0], [150000, .006, 0], [Infinity, .007, 0]];
  var RENT = [[5000, .005, 20], [10000, .004, 30], [60000, .003, 0], [120000, .004, 0], [150000, .005, 0], [Infinity, .006, 0]];
  function feeCalc() {
    var deal = $('fee-deal').value;
    $('fee-rent-row').hidden = deal !== '월세';
    $('fee-price-label').textContent = deal === '매매' ? '매매가' : '보증금';
    var p = num($('fee-price').value), r = deal === '월세' ? num($('fee-rent').value) : 0;
    var out = $('fee-out');
    if (!p && !r) { out.innerHTML = '<p class="tl-hint">금액을 넣으면 바로 계산됩니다.</p>'; return ''; }
    var base = p, note = '';
    if (deal === '월세') {
      base = p + r * 100;
      if (base < 5000) { base = p + r * 70; note = '보증금+월세×100이 5천만원 미만이라 월세×70으로 환산했습니다.'; }
      else note = '거래금액 = 보증금 + 월세×100';
    }
    var tb = deal === '매매' ? SALE : RENT, row = tb.filter(function (x) { return base < x[0]; })[0];
    var fee = base * 10000 * row[1], cap = row[2] * 10000;
    if (cap && fee > cap) fee = cap;
    var html = '<div class="tl-big">' + won(fee) + '</div>' +
      '<p class="tl-line">거래금액 ' + man(base) + ' · 상한요율 ' + (row[1] * 100).toFixed(1) + '%' + (row[2] ? ' · 한도 ' + row[2] + '만원' : '') + '</p>' +
      (note ? '<p class="tl-line">' + note + '</p>' : '') +
      '<p class="tl-line">법정 상한이며, 이 범위 안에서 협의해 정합니다. 부가가치세는 별도일 수 있습니다.</p>';
    out.innerHTML = html;
    return deal + ' ' + (deal === '월세' ? man(p) + ' / 월 ' + r + '만원' : man(p)) + ' 중개보수 상한 ' + won(fee);
  }

  /* ---------- 취득세 ---------- */
  function taxCalc() {
    var p = num($('tax-price').value), houses = +$('tax-houses').value, adj = $('tax-area').value === 'y';
    var big = $('tax-big').checked, temp = $('tax-temp').checked, first = $('tax-first').checked;
    $('tax-temp-row').hidden = !(houses === 2 && adj);
    $('tax-first-row').hidden = houses !== 1;
    var out = $('tax-out');
    if (!p) { out.innerHTML = '<p class="tl-hint">매매가를 넣으면 바로 계산됩니다.</p>'; return ''; }
    var eok = p / 10000, rate, heavy = 0;
    if (houses === 1 || (houses === 2 && (!adj || temp))) {
      rate = eok <= 6 ? 1 : eok <= 9 ? Math.round((eok * 2 / 3 - 3) * 10000) / 10000 : 3;
    } else if ((houses === 2 && adj) || (houses === 3 && !adj)) { rate = 8; heavy = 8; }
    else { rate = 12; heavy = 12; }
    var price = p * 10000;
    var acq = price * rate / 100;
    var edu = heavy ? price * 0.004 : acq * 0.1;
    var farm = big ? (heavy === 8 ? price * 0.006 : heavy === 12 ? price * 0.01 : price * 0.002) : 0;
    var cut = 0;
    if (first && houses === 1 && eok <= 12) cut = Math.min(acq, 2000000);
    var total = acq - cut + edu + farm;
    var rows = [['취득세 (' + (+rate.toFixed(2)) + '%)', acq], cut ? ['생애최초 감면', -cut] : null, ['지방교육세', edu], ['농어촌특별세' + (big ? '' : ' (전용 85㎡ 이하 비과세)'), farm]].filter(Boolean);
    out.innerHTML = '<div class="tl-big">' + won(total) + '</div>' +
      '<table class="tl-table">' + rows.map(function (r) { return '<tr><th>' + r[0] + '</th><td>' + (r[1] < 0 ? '- ' + won(-r[1]) : won(r[1])) + '</td></tr>'; }).join('') + '</table>' +
      '<p class="tl-line">실제 세액은 주택 수 계산, 감면 요건, 규제지역 여부에 따라 달라집니다. 계약 전에 꼭 함께 확인해 드립니다.</p>';
    return man(p) + ' 주택 취득세 등 약 ' + won(total) + ' (취득 후 ' + houses + '주택' + (adj ? ', 조정대상지역' : '') + ')';
  }

  function initCalc() {
    if (!$('fee-out')) return;
    var feeText = '', taxText = '';
    ['fee-deal', 'fee-price', 'fee-rent'].forEach(function (id) { $(id).addEventListener('input', function () { feeText = feeCalc(); }); });
    ['tax-price', 'tax-houses', 'tax-area', 'tax-big', 'tax-temp', 'tax-first'].forEach(function (id) { $(id).addEventListener('input', function () { taxText = taxCalc(); }); $(id).addEventListener('change', function () { taxText = taxCalc(); }); });
    $('tax-apt').addEventListener('change', function () {
      var v = this.value; if (v) $('tax-area').value = v; taxText = taxCalc();
    });
    feeText = feeCalc(); taxText = taxCalc();
    document.querySelectorAll('.tl-tab').forEach(function (b) {
      b.addEventListener('click', function () {
        document.querySelectorAll('.tl-tab').forEach(function (x) { x.setAttribute('aria-selected', x === b ? 'true' : 'false'); });
        document.querySelectorAll('.tl-panel').forEach(function (p) { p.hidden = p.id !== b.getAttribute('data-panel'); });
      });
    });
    if (location.hash === '#tax') document.querySelector('[data-panel="p-tax"]').click();
    hookSend($('fee-cta'), function () { return '[매교역청담 홈페이지] ' + (feeText || '중개보수 문의') + '\n이 조건으로 집을 찾고 싶습니다.'; });
    hookSend($('tax-cta'), function () { return '[매교역청담 홈페이지] ' + (taxText || '취득세 문의') + '\n이 조건으로 집을 찾고 싶습니다.'; });
  }

  /* ---------- 원하는 집 알림 신청 ---------- */
  function initWant() {
    var f = $('want-form'); if (!f) return;
    function picked(name) { return Array.prototype.slice.call(f.querySelectorAll('[name="' + name + '"]:checked')).map(function (x) { return x.value; }).join(', '); }
    function text() {
      var L = ['[매교역청담 홈페이지] 원하는 집 알림 신청'];
      var d = picked('deal'), a = picked('apt'), py = picked('py');
      if (d) L.push('거래: ' + d);
      if (a) L.push('단지: ' + a);
      if (py) L.push('평형: ' + py);
      [['budget', '예산'], ['movein', '입주 희망'], ['etc', '그 밖의 조건'], ['name', '성함']].forEach(function (k) { var v = f[k[0]].value.trim(); if (v) L.push(k[1] + ': ' + v); });
      L.push('맞는 매물이 나오면 연락 부탁드립니다.');
      return L.join('\n');
    }
    function prev() { $('want-preview').textContent = text(); }
    f.addEventListener('input', prev); f.addEventListener('change', prev); prev();
    hookSend($('want-send'), text);
  }

  /* ---------- 매물 상세: 이 집 보러 가기 ---------- */
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('[data-visit]');
    if (!a) return;
    copy(a.getAttribute('data-visit'));
    toast('문의 내용을 복사했습니다. 대화창에 붙여 넣어 보내 주세요.');
  });

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { initCalc(); initWant(); });
  else { initCalc(); initWant(); }
})();
