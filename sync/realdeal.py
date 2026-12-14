#!/usr/bin/env python3
"""국토교통부 아파트 매매 실거래가(공공데이터포털) → market.html 「신고된 실거래가」 칸.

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
LAWD = ["41115", "41113"]  # 수원 팔달구, 권선구
MONTHS = 6
PER_CARD = 10
HOME_ROWS = 5

# (표시 이름, 단지 페이지, 이름 판별 함수)
APTS = [
    ("매교역 푸르지오 SK VIEW", "complex-skview.html",
     lambda n: "푸르지오" in n and "sk" in n and "힐스테이트" not in n),
    ("힐스테이트 푸르지오 수원", "complex-hillstate.html",
     lambda n: "힐스테이트푸르지오수원" in n),
    ("수원 센트럴 아이파크 자이", "complex-ipark-xi.html",
     lambda n: "센트럴아이파크자이" in n),
    ("매교역 팰루시드", "complex-palucid.html",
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


def fetch(key, lawd, ym):
    rows, page = [], 1
    while True:
        q = urllib.parse.urlencode({"serviceKey": key, "LAWD_CD": lawd,
                                    "DEAL_YMD": ym, "numOfRows": 1000, "pageNo": page})
        body = None
        for i in range(4):  # 서버가 가끔 연결을 끊음 → 다시 시도
            try:
                with urllib.request.urlopen(API + "?" + q, timeout=40) as r:
                    body = r.read()
                break
            except Exception as e:
                if i == 3:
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
    for ym in months_back(MONTHS):
        for lawd in LAWD:
            for r in fetch(key, lawd, ym):
                if (r.get("cdealType") or "").strip():  # 해제된 거래 제외
                    continue
                n = norm(r.get("aptNm"))
                for name, _, ok in APTS:
                    if ok(n):
                        try:
                            d = dt.date(int(r["dealYear"]), int(r["dealMonth"]), int(r["dealDay"]))
                            deals[name].append({
                                "date": d.isoformat(),
                                "area": round(float(r.get("excluUseAr") or 0), 2),
                                "floor": r.get("floor", ""),
                                "amount": int(r["dealAmount"].replace(",", "")),
                                "gbn": r.get("dealingGbn", ""),
                            })
                        except (KeyError, ValueError):
                            pass
                        break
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


def cards_html(deals, rows):
    cards = []
    for name, page, _ in APTS:
        v = deals.get(name, [])
        if v:
            body = "".join(
                f'<tr><td class="num">{x["date"][2:].replace("-", ".")}</td>'
                f'<td class="num">{x["area"]:g}㎡</td><td class="num">{x["floor"]}층</td>'
                f'<td class="s num">{won(x["amount"])}</td></tr>' for x in v[:rows])
        else:
            body = '<tr><td colspan="4" class="muted">최근 매매 신고가 없습니다. 분양권 거래는 이 자료에 들어 있지 않습니다.</td></tr>'
        cards.append(
            f'<div class="mk-card"><div class="mk-head"><b><a href="{page}">{name}</a></b>'
            f'<span class="mk-cnt num">최근 {MONTHS}개월 <em class="s">{len(v)}건</em></span></div>'
            f'<div class="mk-scroll"><table class="mk-t"><thead><tr><th>계약일</th><th>전용</th>'
            f'<th>층</th><th>거래금액</th></tr></thead><tbody>{body}</tbody></table></div></div>')
    return '<div class="mk-grid">' + "".join(cards) + '</div>'


def put(path, block, insert):
    h = open(path, encoding="utf-8").read()
    if "<!--rd:start-->" in h:
        h2 = re.sub(r"<!--rd:start-->.*?<!--rd:end-->", lambda m: block, h, count=1, flags=re.S)
    else:
        h2 = insert(h, block)
        if h2 is None:
            print(path, "에서 넣을 자리를 찾지 못함")
            return
    if h2 != h:
        open(path, "w", encoding="utf-8").write(h2)


def render(deals, day):
    stamp = f"{day.year}년 {day.month}월 {day.day}일"
    lag = "실거래 신고는 계약 후 30일 안에 하므로 최근 계약은 늦게 올라올 수 있습니다."

    market = (f'<!--rd:start--><p class="small muted" style="margin-top:0">국토교통부가 공개하는 아파트 매매 실거래 신고 자료를 '
              f'매일 받아 정리합니다. <span class="num">{stamp} 기준</span>, 최근 {MONTHS}개월 매매 거래이며 해제된 거래는 뺐습니다. '
              f'{lag}</p>{cards_html(deals, PER_CARD)}<!--rd:end-->')

    def ins_market(h, block):
        m = re.search(r'(<h2[^>]*>신고된 실거래가</h2>)<p class="small muted"[^>]*>.*?</p>'
                      r'<div class="empty"><b>등록된 실거래 자료가 없습니다</b></div>', h, re.S)
        return None if not m else h[:m.start()] + m.group(1) + block + h[m.end():]
    put(os.path.join(ROOT, "market.html"), market, ins_market)

    home = (f'<!--rd:start--><div class="section-head"><div><span class="eyebrow">국토교통부 실거래 신고</span>'
            f'<h2>단지별 최근 실거래가</h2><span class="small muted num">{stamp} 기준</span></div>'
            f'<a class="more" href="market.html">실거래가 더 보기 →</a></div>{cards_html(deals, HOME_ROWS)}'
            f'<p class="mk-note">국토교통부가 공개하는 아파트 매매 실거래 신고 자료를 매일 받아 정리합니다. '
            f'최근 {MONTHS}개월 매매 거래 중 최근 {HOME_ROWS}건이며 해제된 거래는 뺐습니다. {lag}</p><!--rd:end-->')

    def ins_home(h, block):
        k = h.find('id="market-wide"')
        e = h.find('</section>', k)
        if k < 0 or e < 0:
            return None
        e += len('</section>')
        return h[:e] + '<section class="section" id="realdeal"><div class="wrap">' + block + '</div></section>' + h[e:]
    for f in ("index.html", "home.html"):
        put(os.path.join(ROOT, f), home, ins_home)


if __name__ == "__main__":
    sys.exit(main())
