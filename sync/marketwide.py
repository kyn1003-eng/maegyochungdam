#!/usr/bin/env python3
"""단지별 매매·전세·월세 시세표(첫 화면·시세정보 페이지) 갱신.
사용: python3 sync/marketwide.py <네이버 수집 엑셀.xlsx> [YYYY-MM-DD]
- 엑셀의 「전체 매물목록」 시트(같은 동·층·면적·거래유형 1건으로 묶인 목록)를 읽는다.
- 임대동(SK뷰 148동·힐스테이트 124동·센트럴 130동)은 뺀다.
- 전용면적 구간은 숏츠 집계와 같다(59·71·74·84·99·101·103·110㎡). 59㎡ 미만 소형(39·43·48/49㎡)도 표에 넣는다.
- 매매: 5천만 원 구간 중 매물이 가장 많은 구간(그 구간이 3건 이상일 때). 3건 미만이면 최저~최고 + "(범위)".
- 전세: 최저~최고(1건이면 "○억 (1건)"). 월세: 보증금 범위 · 월세 범위(보증금 2억 미만 일반 월세가 있으면 그것만, 반전세만 있으면 반전세).
- index.html, home.html, market.html의 기준일·표·안내 문구만 바꾸고 나머지는 건드리지 않는다.
날짜를 주지 않으면 엑셀 「수집 정보」의 수집일시 날짜를 쓴다.
- 엑셀에 「어제 대비 증감」 시트가 있으면 단지 카드의 건수 옆에 전날 대비 증감(▲빨강·▼파랑)을 붙이고, 안내 문구에 전체 증감을 적는다.
"""
import sys, re, os, datetime
import openpyxl

ORDER = [('매교역푸르지오SK뷰', 'skview', '매교역푸르지오SK뷰', '148동'),
         ('힐스테이트푸르지오수원', 'hillstate', '힐스테이트푸르지오수원', '124동'),
         ('수원센트럴아이파크자이', 'ipark-xi', '수원센트럴아이파크자이', '130동'),
         ('매교역팰루시드', 'palucid', '매교역팰루시드', None)]

def bucket(a):
    for lim, s in [(41, 39), (45, 43), (50, 48), (62, 59), (73, 71), (77, 74), (87, 84), (100, 99), (102, 101), (105, 103)]:
        if a < lim: return s
    return 110

def eok(v):  # 원 -> "10.4"
    return '%.1f' % (v / 1e8)

def dep(v):  # 보증금 표기
    if v < 1e8: return '%d천' % round(v / 1e7)
    x = v / 1e8
    return ('%d' % x) if abs(x - round(x)) < 1e-9 else ('%.1f' % x).rstrip('0').rstrip('.')

def rng(lo, hi, f, unit=''):
    return (f(lo) + unit) if f(lo) == f(hi) else '%s~%s%s' % (f(lo), f(hi), unit)

def dep_rng(lo, hi):
    a, b = dep(lo), dep(hi)
    if a == b: return a if a.endswith('천') else a + '억'
    if a.endswith('천') or b.endswith('천'):
        return '%s~%s' % (a, b if b.endswith('천') else b + '억')
    return '%s~%s억' % (a, b)

def main():
    src = sys.argv[1]
    wb = openpyxl.load_workbook(src, read_only=True, data_only=True)
    day = sys.argv[2] if len(sys.argv) > 2 else None
    if not day and '수집 정보' in wb.sheetnames:
        for r in wb['수집 정보'].iter_rows(values_only=True):
            if r[0] == '수집일시': day = str(r[1])[:10]
    d = datetime.date.fromisoformat(day)
    label = '%d년 %d월 %d일' % (d.year, d.month, d.day)
    delta, dprev = {}, None
    if '어제 대비 증감' in wb.sheetnames:
        dr = list(wb['어제 대비 증감'].iter_rows(values_only=True))
        if dr and len(dr[0]) > 3 and dr[0][3]: dprev = str(dr[0][3])[:10]
        for r in dr[1:]:
            if not r or r[0] is None: continue
            if r[0] == '전체' and r[5] is not None: delta[('전체', '합계')] = int(str(r[5]).replace('+', ''))
            elif r[1] and r[2] and r[5] is not None:
                try: delta[(r[1], r[2])] = int(str(r[5]).replace('+', ''))
                except ValueError: pass
    def dl(name, k):
        v = delta.get((name, k))
        if not v: return ''
        return '<i class="dl %s">%s%d</i>' % ('up' if v > 0 else 'dn', '▲' if v > 0 else '▼', abs(v))
    ws = wb['전체 매물목록']
    rows = list(ws.iter_rows(values_only=True))
    h = {k: i for i, k in enumerate(rows[0])}
    data = {k[0]: [] for k in ORDER}
    for r in rows[1:]:
        name = r[h['단지']]
        if name not in data: continue
        rent_dong = [o[3] for o in ORDER if o[0] == name][0]
        if rent_dong and str(r[h['동']]) == rent_dong: continue
        data[name].append(r)
    tot = {'매매': 0, '전세': 0, '월세': 0}
    cards = []
    for name, slug, disp, _ in ORDER:
        L = data[name]
        cnt = {k: sum(1 for r in L if r[h['거래유형']] == k) for k in tot}
        for k in tot: tot[k] += cnt[k]
        by = {}
        for r in L:
            b = bucket(float(r[h['전용(㎡)']]))
            if b is None: continue
            by.setdefault(b, {'매매': [], '전세': [], '월세': []})[r[h['거래유형']]].append(r)
        trs = []
        for b in sorted(by):
            g = by[b]
            lab = b
            if b == 48:  # 힐스테이트 49.9㎡ → 49㎡, 팰루시드 48㎡
                lab = min(int(float(r[h['전용(㎡)']])) for k in g for r in g[k])
            s = [r[h['매매가(원)']] for r in g['매매'] if r[h['매매가(원)']]]
            if s:
                bands = {}
                for v in s: bands.setdefault(int(v // 5e7), []).append(v)
                top = max(bands, key=lambda k: (len(bands[k]), -k))
                if len(bands[top]) >= 3:
                    sale = '%s~%s억' % (eok(top * 5e7), eok(top * 5e7 + 4e7))
                elif len(s) == 1:
                    sale = eok(s[0]) + '억 (1건)'
                else:
                    sale = rng(min(s), max(s), eok, '억') + ' (범위)'
            else: sale = '-'
            j = [r[h['보증금(원)']] for r in g['전세'] if r[h['보증금(원)']]]
            jeon = '-' if not j else (eok(j[0]) + '억 (1건)' if len(j) == 1 else rng(min(j), max(j), eok, '억'))
            w = [(r[h['보증금(원)']] or 0, r[h['월세(만원)']]) for r in g['월세'] if r[h['월세(만원)']]]
            if any(x < 2e8 for x, _ in w): w = [(x, m) for x, m in w if x < 2e8]  # 일반 월세(보증금 2억 미만) 우선, 반전세만 있으면 그대로
            if w:
                ds = [x for x, _ in w if x]; ms = [m for _, m in w]
                mon = '월 ' + rng(min(ms), max(ms), lambda v: '%d' % v, '만')
                wol = ('보증금 %s · ' % dep_rng(min(ds), max(ds)) if ds else '') + mon
                wtd = '<td>%s</td>' % wol
            else: wtd = '<td class="num">-</td>'
            if sale == '-' and jeon == '-' and not w: continue
            trs.append('<tr><td>%d㎡</td><td class="s num">%s</td><td class="num">%s</td>%s</tr>' % (lab, sale, jeon, wtd))
        cards.append('<div class="mk-card"><div class="mk-head"><b><a href="complex-%s.html">%s</a></b><span class="mk-cnt num"><em class="s">매매 %d</em>%s · <em class="j">전세 %d</em>%s · <em class="w">월세 %d</em>%s건</span></div><div class="mk-lb">광고 호가 <small>네이버부동산 매물</small></div><div class="mk-scroll"><table class="mk-t"><thead><tr><th>전용</th><th>매매(최다)</th><th>전세</th><th>월세</th></tr></thead><tbody>%s</tbody></table></div></div>' % (slug, disp, cnt['매매'], dl(name, '매매'), cnt['전세'], dl(name, '전세'), cnt['월세'], dl(name, '월세'), ''.join(trs)))
    grid = '<div class="mk-grid">' + ''.join(cards) + '</div>'
    if delta:
        tsum = {k: sum(v for (n, t), v in delta.items() if t == k and n != '전체') for k in tot}
        sg = lambda v: ('+%d' % v) if v > 0 else ('%d' % v if v else '0')
        pd = ''
        if dprev:
            p0 = datetime.date.fromisoformat(dprev); pd = '%d월 %d일' % (p0.month, p0.day)
        grid = ('<p class="mk-delta small">%s 대비 매물 증감: 매매 %s · 전세 %s · 월세 %s건 (건수 옆 ▲는 늘어난 수, ▼는 줄어든 수)</p>'
                % (pd or '전날', sg(tsum['매매']), sg(tsum['전세']), sg(tsum['월세']))) + grid
    note = ('<p class="mk-note">%s 네이버부동산에 올라온 매교역 4개 단지 광고 호가를 정리한 시세 참고 자료입니다(매매 %d건·전세 %d건·월세 %d건). '
            '같은 세대가 여러 번 올라온 광고는 1건으로 셌고, 임대동은 뺐습니다. 매매는 5천만 원 단위로 나눴을 때 매물이 가장 많은 구간이며, '
            '“범위”는 매물이 적어 최저~최고를 적은 것입니다. 월세는 보증금 2억 미만 일반 월세를 먼저 적었습니다. 실거래가가 아니며 개별 매물 안내가 아닙니다. 같은 평형도 동·층·향·입주 조건에 따라 가격이 다릅니다.</p>') % (label, tot['매매'], tot['전세'], tot['월세'])
    changed = []
    for p in ['index.html', 'home.html', 'market.html']:
        if not os.path.exists(p): continue
        s = open(p, encoding='utf-8').read(); o = s
        a = s.find('<h2>단지별 매매·전세·월세 시세</h2>')
        if a < 0: continue
        s = s[:a] + re.sub(r'(<span class="small muted num">)[^<]*기준(</span>)', r'\g<1>%s 기준\2' % label, s[a:], count=1)
        if '.mk-cnt .dl{' not in s:
            s = s.replace('.mk-cnt .s{color:var(--sale)}', '.mk-cnt .s{color:var(--sale)}.mk-cnt .dl{font-style:normal;font-size:11px;font-weight:700;margin-left:2px}.mk-cnt .dl.up{color:#d93025}.mk-cnt .dl.dn{color:#1a73e8}.mk-delta{margin:0 0 10px;color:var(--muted)}', 1)
        g0 = s.find('<p class="mk-delta', a)
        if g0 < 0 or g0 > s.find('<div class="mk-grid">', a): g0 = s.find('<div class="mk-grid">', a)
        n0 = s.find('<p class="mk-note">', g0); n1 = s.find('</p>', n0) + 4
        s = s[:g0] + grid + note + s[n1:]
        if s != o: open(p, 'w', encoding='utf-8').write(s); changed.append(p)
    print(label, tot, changed)
    # 카드를 새로 만들면 카드 안의 「최근 실거래」가 빠지므로 저장된 실거래 자료로 다시 넣는다
    import subprocess
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'realdeal.py')], env={k: v for k, v in os.environ.items() if k != 'MOLIT_KEY'})

if __name__ == '__main__':
    main()
