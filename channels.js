(function () {
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function md(d) { var p = (d || '').split('-'); return p.length === 3 ? (+p[1]) + '월 ' + (+p[2]) + '일' : ''; }
  function split(t) {
    var m = t.split(/\s*(?:(?<!\d),|,(?!\d)|[|·:])\s*|\s+-\s+/);
    var a = m[0] || t, b = m.slice(1).join(' ');
    if (a.length > 22) { b = a.slice(22) + (b ? ' ' + b : ''); a = a.slice(0, 22) + '…'; }
    if (b.length > 24) b = b.slice(0, 24) + '…';
    return [a, b];
  }
  function blogCard(p) {
    var s = split(p.title);
    return '<li><a class="ch-card" href="' + esc(p.url) + '" target="_blank" rel="noopener noreferrer"><span class="ch-thumb blog" aria-hidden="true"><span class="ch-tag">' + esc(md(p.date) || '블로그') + '</span><span class="ch-big">' + esc(s[0]) + '</span>' + (s[1] ? '<span class="ch-sub' + (s[0].length > 15 ? ' one' : '') + '">' + esc(s[1]) + '</span>' : '') + '<span class="ch-mark">매교역청담부동산</span></span><span class="ch-title">' + esc(p.title) + '</span><span class="ch-date num">' + esc(md(p.date)) + '</span></a></li>';
  }
  function ytCard(v) {
    var img = 'https://i.ytimg.com/vi/' + encodeURIComponent(v.id) + '/hqdefault.jpg';
    return '<li><a class="ch-card" href="' + esc(v.url) + '" target="_blank" rel="noopener noreferrer"><span class="ch-thumb yt pic" style="background-image:url(' + img + ');background-size:cover;background-position:center" aria-hidden="true"><span class="ch-play" aria-hidden="true"></span></span><span class="ch-title">' + esc(v.title.replace(/\s*#shorts\b/gi, '')) + '</span><span class="ch-date num">' + esc((v.date || '').replace(/-/g, '.')) + '</span></a></li>';
  }
  function apply(d) {
    var lists = document.querySelectorAll('#channels .ch-list');
    if (lists.length < 2) return;
    if (d.blog && d.blog.length) lists[0].innerHTML = d.blog.map(blogCard).join('');
    if (d.youtube && d.youtube.length) lists[1].innerHTML = d.youtube.map(ytCard).join('');
  }
  function load(urls) {
    if (!urls.length) return;
    fetch(urls[0], { cache: 'no-store' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(apply).catch(function () { load(urls.slice(1)); });
  }
  function go() { if (document.getElementById('channels')) load(['data/channels.json', 'https://maegyochungdam.com/data/channels.json']); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();
