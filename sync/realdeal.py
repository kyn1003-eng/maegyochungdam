#!/usr/bin/env python3
"""국토교통부 아파트 매매 실거래가(공공데이터포털) → 홈·시세정보 카드의 「최근 실거래」, realdeal.html 페이지.

GitHub Actions에서 매일 실행한다. 인증키는 저장소 비밀값 MOLIT_KEY에서 읽는다.
키가 없거나 응답이 비면 아무것도 바꾸지 않는다.
"""
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://apis.data.go.kr/1613000/RTMSDataSvcAptTrade/getRTMSDataSvcAptTrade"
API_SILV = "https://apis.data.go.kr/1613000/RTMSDataSvcSilvTrade/getRTMSDataSvcSilvTrade"  # 분양권·입주권 전매
LAWD = ["41115", "41113"]  # 수원 팔달구, 권선구
MONTHS = 6
PER_CARD = 10
HOME_ROWS = 5

# (표시 이름, 단지 페이지, 이름 판별 함수)
APTS = [
    ("매교역푸르지오SK뷰", "complex-skview.html",
     lambda n: "푸르지오" in n and "sk" in n and "힐스테이트" not in n),
    ("힐스테이트푸르지오수원", "complex-hillstate.html",
     lambda n: "힐스테이트푸르지오수원" in n),
    ("수원센트럴아이파크자이", "complex-ipark-xi.html",
     lambda n: "센트럴아이파크자이" in n),
    ("매교역팰루시드", "complex-palucid.html",
     lambda n: "팰루시드" in n),
]


def norm(s):
    return re.sub(r"\s+", "", s or "").lower()


def months_back(n):
    d = dt.date.today().replace(day=1)
    out = []
    for _ in range(n):
        out.append(d.strftime("%Y%m"))
        d = (d - dt.timedelta(days=1)).replace(day=1)
    return out


def fetch(key, lawd, ym, api=API):
    rows, page = [], 1
    while True:
        q = urllib.parse.urlencode({"serviceKey": key, "LAWD_CD": lawd,
                                    "DEAL_YMD": ym, "numOfRows": 1000, "pageNo": page})
        body = None
        for i in range(5):  # 서버가 가끔 연결을 끊음 → 다시 시도
            try:
                with urllib.request.urlopen(api + "?" + q, timeout=60) as r:
                    body = r.read()
                break
            except Exception as e:
                if i == 4:
                    raise
                print("다시 시도", lawd, ym, e)
                time.sleep(5 * (i + 1))
        root = ET.fromstring(body)
        code = (root.findtext(".//resultCode") or "").strip()
        if code not in ("00", "000"):
            raise RuntimeError(f"API 오류 {lawd} {ym}: {code} {root.findtext('.//resultMsg')}")
        items = root.findall(".//item")
        for it in items:
            rows.append({c.tag: (c.text or "").strip() for c in it})
        total = int(root.findtext(".//totalCount") or 0)
        if page * 1000 >= total or not items:
            return rows
        page += 1


def tag(x):
    t = x.get("type")
    return f' <small class="rd-tag">{t}</small>' if t else ""


def won(v):
    v = int(str(v).replace(",", ""))
    e, m = divmod(v, 10000)
    if e and m:
        return f"{e}억 {m:,}만"
    return f"{e}억" if e else f"{m:,}만"


def main():
    key = os.environ.get("MOLIT_KEY", "").strip()
    if not key:
        jp = os.path.join(ROOT, "data", "realdeal.json")
        if os.path.exists(jp):
            d = json.load(open(jp, encoding="utf-8"))
            render(d["deals"], dt.date.fromisoformat(d["asof"]))
            print("MOLIT_KEY 없음 — 저장된 자료로 화면만 다시 그림")
        else:
            print("MOLIT_KEY 없음 — 건너뜀")
        return 0
    deals = {a[0]: [] for a in APTS}
    def add(r, kind):
        if (r.get("cdealType") or "").strip():  # 해제된 거래 제외
            return
        n = norm(r.get("aptNm"))
        for name, _, ok in APTS:
            if ok(n):
                try:
                    d = dt.date(int(r["dealYear"]), int(r["dealMonth"]), int(r["dealDay"]))
                    x = {"date": d.isoformat(),
                         "area": round(float(r.get("excluUseAr") or 0), 2),
                         "floor": r.get("floor", ""),
                         "amount": int(r["dealAmount"].replace(",", "")),
                         "gbn": r.get("dealingGbn", "")}
                    if kind:
                        x["type"] = kind
                    deals[name].append(x)
                except (KeyError, ValueError):
                    pass
                return

    failed = set()  # 서버가 끝내 답하지 않은 달(YYYY-MM) → 지난번 자료로 채움
    failed_silv = set()  # 분양권·입주권 자료도 같은 방식
    for ym in months_back(MONTHS):
        for lawd in LAWD:
            try:
                for r in fetch(key, lawd, ym):
                    add(r, "")
            except Exception as e:
                print("매매 자료 실패 — 지난 자료 사용:", lawd, ym, e)
                failed.add(f"{ym[:4]}-{ym[4:]}")
            try:
                rs = fetch(key, lawd, ym, API_SILV)
                print("분양권", lawd, ym, len(rs))
                for r in rs:
                    g = (r.get("ownershipGbn") or "").strip()
                    add(r, "입주권" if g.startswith("입") else "분양권")
            except Exception as e:
                print("분양권 자료 실패 — 지난 자료 사용:", lawd, ym, e)
                failed_silv.add(f"{ym[:4]}-{ym[4:]}")
    if len(failed) == MONTHS and len(failed_silv) == MONTHS:
        print("서버 응답 없음 — 지난 자료와 기준일을 그대로 둠")
        return 0
    jp = os.path.join(ROOT, "data", "realdeal.json")
    if (failed or failed_silv) and os.path.exists(jp):
        old = json.load(open(jp, encoding="utf-8")).get("deals", {})
        for name, v in old.items():
            have = {(x["date"], x["area"], x["floor"], x["amount"]) for x in deals.get(name, [])}
            for x in v:
                if x["date"][:7] in (failed_silv if x.get("type") else failed) and (x["date"], x["area"], x["floor"], x["amount"]) not in have:
                    deals.setdefault(name, []).append(x)
    total = sum(len(v) for v in deals.values())
    if not total:
        print("가져온 거래 없음 — 바꾸지 않음")
        return 0
    for v in deals.values():
        v.sort(key=lambda x: (x["date"], x["amount"]), reverse=True)
    today = dt.date.today()
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    with open(os.path.join(ROOT, "data", "realdeal.json"), "w", encoding="utf-8") as f:
        json.dump({"asof": today.isoformat(), "months": MONTHS, "deals": deals}, f,
                  ensure_ascii=False, indent=1)
    render(deals, today)
    print("거래 수:", {k: len(v) for k, v in deals.items()})
    return 0


KEYS = {"complex-skview.html": "skview", "complex-hillstate.html": "hillstate",
        "complex-ipark-xi.html": "ipark-xi", "complex-palucid.html": "palucid"}
EMPTY = "최근 신고된 매매·분양권 거래가 없습니다."


def mini(v, rows, key):
    """시세 카드 아래에 붙는 「최근 실거래」 몇 줄."""
    if v:
        li = "".join(f'<li><span class="num">{x["date"][2:].replace("-", ".")}</span>'
                     f'<span class="num">{int(x["area"])}㎡ {x["floor"]}층</span><b class="num">{won(x["amount"])}{tag(x)}</b></li>'
                     for x in v[:rows])
    else:
        li = f'<li class="none">{EMPTY}</li>'
    return (f'<div class="mk-rd"><div class="mk-rd-h"><span><b>최근 실거래</b><small>국토부 신고</small></span>'
            f'<a href="realdeal.html#{key}">실거래가 전체 →</a></div><ul>{li}</ul></div>')


def put_cards(path, deals, rows):
    """index/home/market의 단지별 시세 카드 안(표 아래)에 최근 실거래를 넣는다."""
    h = open(path, encoding="utf-8").read()
    a = h.find('id="market-wide"')
    if a < 0:
        return
    for name, page, _ in APTS:
        key = KEYS[page]
        blk = f'<!--rdc:{key}-->{mini(deals.get(name, []), rows, key)}<!--/rdc-->'
        e = h.find('</section>', a)
        c = h.find(f'<b><a href="{page}">', a)
        if c < 0 or c > e:
            continue
        m = re.compile(r'<!--rdc:%s-->.*?<!--/rdc-->' % re.escape(key), re.S).search(h, c)
        if m and m.start() < e:
            h = h[:m.start()] + blk + h[m.end():]
        else:
            t = h.find('</table></div>', c) + len('</table></div>')
            h = h[:t] + blk + h[t:]
    open(path, "w", encoding="utf-8").write(h)


def put(path, block, marker="rd"):
    h = open(path, encoding="utf-8").read()
    pat = r"<!--%s:start-->.*?<!--%s:end-->" % (marker, marker)
    if not re.search(pat, h, re.S):
        print(path, "에 표시 자리가 없음")
        return
    h2 = re.sub(pat, lambda m: block, h, count=1, flags=re.S)
    if h2 != h:
        open(path, "w", encoding="utf-8").write(h2)


def page_html(deals, stamp):
    out = []
    for name, page, _ in APTS:
        key = KEYS[page]
        v = deals.get(name, [])
        out.append(f'<section class="rdp-apt" id="{key}"><div class="rdp-head"><h2><a href="{page}">{name}</a></h2>'
                   f'<span class="mk-cnt num">최근 {MONTHS}개월 <em class="s">{len(v)}건</em></span></div>')
        if not v:
            out.append(f'<p class="rdp-none">{EMPTY}</p></section>')
            continue
        groups = {}
        for x in v:
            groups.setdefault(int(x["area"]), []).append(x)
        rows = []
        for ar in sorted(groups):
            g = groups[ar]
            hi = max(g, key=lambda x: x["amount"]); lo = min(g, key=lambda x: x["amount"]); last = g[0]
            rows.append(f'<tr><td>{ar}㎡</td><td class="num">{len(g)}건</td>'
                        f'<td class="num"><b class="s">{won(last["amount"])}</b>{tag(last)}<small>{last["date"][2:].replace("-", ".")} · {last["floor"]}층</small></td>'
                        f'<td class="num">{won(hi["amount"])}<small>{hi["date"][2:].replace("-", ".")} · {hi["floor"]}층</small></td>'
                        f'<td class="num">{won(lo["amount"])}<small>{lo["date"][2:].replace("-", ".")} · {lo["floor"]}층</small></td></tr>')
        out.append('<div class="mk-scroll"><table class="mk-t rdp-sum"><thead><tr><th>전용</th><th>거래</th><th>가장 최근</th>'
                   '<th>최고</th><th>최저</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table></div>')
        lst = "".join(f'<tr><td class="num">{x["date"][2:].replace("-", ".")}</td><td class="num">{x["area"]:g}㎡</td>'
                      f'<td class="num">{x["floor"]}층</td><td class="s num">{won(x["amount"])}{tag(x)}</td></tr>' for x in v)
        out.append('<h3 class="rdp-sub">거래 내역 (최근순)</h3><div class="mk-scroll rdp-list"><table class="mk-t"><thead><tr>'
                   '<th>계약일</th><th>전용</th><th>층</th><th>거래금액</th></tr></thead><tbody>' + lst + '</tbody></table></div></section>')
    jump = "".join(f'<a href="#{KEYS[p]}">{n}</a>' for n, p, _ in APTS)
    return (f'<!--rdp:start--><p class="small muted num" style="margin:0">{stamp} 기준 · 최근 {MONTHS}개월 매매·분양권 전매 · 해제된 거래 제외</p>'
            f'<p class="rdp-jump">{jump}</p>' + "".join(out) + '<!--rdp:end-->')


SHORT = {"complex-skview.html": "푸르지오SK뷰", "complex-hillstate.html": "힐스테이트푸르지오",
         "complex-ipark-xi.html": "센트럴아이파크자이", "complex-palucid.html": "매교역팰루시드"}


def put_hero(path, deals, day, area=84):
    """첫 화면 오른쪽 「오늘의 매교역 시세」: 84㎡ 호가(시세표)와 최근 실거래."""
    h = open(path, encoding="utf-8").read()
    if 'class="office-photo"' not in h:
        return
    a = h.find('id="market-wide"')
    rows = []
    for name, page, _ in APTS:
        ask = "-"
        c = h.find(f'<b><a href="{page}">', a) if a >= 0 else -1
        if c >= 0:
            m = re.compile(r'<tr><td>%d㎡</td><td class="s num">([^<]*)</td>' % area).search(h, c)
            nxt = h.find('class="mk-card"', c + 10)
            if m and (nxt < 0 or m.start() < nxt):
                ask = m.group(1)
        d = next((x for x in deals.get(name, []) if int(x["area"]) == area), None)
        deal = (f'<span class="deal">{won(d["amount"])}</span>{tag(d)}<small>{d["date"][5:].replace("-", ".")} 계약 · {d["floor"]}층</small>'
                if d else '<span class="deal">-</span><small>최근 신고 없음</small>')
        rows.append(f'<tr><td>{SHORT[page]}</td><td><span class="ask">{ask}</span><small>광고 호가</small></td><td>{deal}</td></tr>')
    m2 = re.search(r'<span class="small muted num">([^<]*) 기준</span>', h[a:]) if a >= 0 else None
    ask_day = m2.group(1) if m2 else ""
    box = (f'<!--hq:start--><div class="hq-h"><b>오늘의 매교역 시세</b><span>전용 {area}㎡ 매매</span></div>'
           f'<table class="hq-t"><thead><tr><th>단지</th><th>호가(가장 많은 구간)</th><th>최근 실거래</th></tr></thead><tbody>'
           + "".join(rows) + '</tbody></table>'
           f'<div class="hq-links"><a href="market.html">단지별 시세 전체</a><a href="realdeal.html">실거래가 전체</a></div>'
           f'<p class="hq-note">호가는 {ask_day} 네이버부동산 광고 기준, 실거래는 국토교통부 신고 자료({day.year}년 {day.month}월 {day.day}일 기준)입니다.</p><!--hq:end-->')
    if "<!--hq:start-->" in h:
        h2 = re.sub(r"<!--hq:start-->.*?<!--hq:end-->", lambda m: box, h, count=1, flags=re.S)
    else:
        e = h.find('</figure>', h.find('class="office-photo"')) + len('</figure>')
        h2 = h[:e] + '<aside class="hero-quote" aria-label="오늘의 매교역 시세">' + box + '</aside>' + h[e:]
    if h2 != h:
        open(path, "w", encoding="utf-8").write(h2)


def put_complex_counts():
    """아파트 단지정보(complex.html) 카드의 매매·전세·월세 숫자를 매교역 전체 매물 수(네이버 집계)로."""
    src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    a = src.find('id="market-wide"')
    m0 = re.search(r'<span class="small muted num">([^<]*) 기준</span>', src[a:]) if a >= 0 else None
    if not m0:
        return
    day = m0.group(1)
    path = os.path.join(ROOT, "complex.html")
    h = open(path, encoding="utf-8").read()
    h0 = h
    for _, page, _ in APTS:
        m = re.search(r'<b><a href="%s">[^<]*</a></b><span class="mk-cnt num"><em class="s">매매 (\d+)</em> · '
                      r'<em class="j">전세 (\d+)</em> · <em class="w">월세 (\d+)</em>' % re.escape(page), src[a:])
        if not m:
            continue
        base = page[:-5]
        for kind, n in zip(("sale", "jeonse", "wolse"), m.groups()):
            h = re.sub(r'(<a style="text-decoration:none" href="%s-%s\.html"><div><small class="t-[^"]+">[^<]+</small><b>)\d+(</b>)'
                       % (re.escape(base), kind), lambda x: x.group(1) + n + x.group(2), h, count=1)
    note = '<!--cc:start--><!--cc:end-->'
    if "<!--cc:start-->" in h:
        h = re.sub(r"<!--cc:start-->.*?<!--cc:end-->", lambda x: note, h, count=1, flags=re.S)
    else:
        h = h.replace('<div class="complex-grid">', note + '<div class="complex-grid">', 1)
    if h != h0:
        open(path, "w", encoding="utf-8").write(h)


def render(deals, day):
    stamp = f"{day.year}년 {day.month}월 {day.day}일"
    for f in ("index.html", "home.html"):
        put_cards(os.path.join(ROOT, f), deals, 3)
    put_cards(os.path.join(ROOT, "market.html"), deals, 5)
    for f in ("index.html", "home.html"):
        put_hero(os.path.join(ROOT, f), deals, day)
    put(os.path.join(ROOT, "market.html"),
        f'<!--rd:start--><p class="small muted" style="margin-top:0">위 시세표 카드마다 국토교통부에 신고된 최근 실거래를 함께 적었습니다 '
        f'(<span class="num">{stamp} 기준</span>). 평형별 최고·최저 거래가와 최근 {MONTHS}개월 거래 내역 전체는 실거래가 페이지에서 볼 수 있습니다.</p>'
        f'<p><a class="btn" href="realdeal.html">매교역 아파트 실거래가 전체 보기</a></p><!--rd:end-->')
    put(os.path.join(ROOT, "realdeal.html"), page_html(deals, stamp), "rdp")
    put_complex_counts()


if __name__ == "__main__":
    sys.exit(main())
