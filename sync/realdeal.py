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


SEEN = set()


def main():
    key = os.environ.get("MOLIT_KEY", "").strip()
    if not key:
        print("MOLIT_KEY 없음 — 건너뜀")
        return 0
    deals = {a[0]: [] for a in APTS}
    for ym in months_back(MONTHS):
        for lawd in LAWD:
            for r in fetch(key, lawd, ym):
                if (r.get("cdealType") or "").strip():  # 해제된 거래 제외
                    continue
                n = norm(r.get("aptNm"))
                if re.search(r'팰|세류|매교', r.get('aptNm','')+r.get('umdNm','')): SEEN.add((lawd, r.get('umdNm',''), r.get('aptNm','')))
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
    print('참고 단지명:', sorted(SEEN))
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

    cards = []
    for name, page, _ in APTS:
        v = deals[name]
        if v:
            body = "".join(
                f'<tr><td class="num">{x["date"][2:].replace("-", ".")}</td>'
                f'<td class="num">{x["area"]:g}㎡</td><td class="num">{x["floor"]}층</td>'
                f'<td class="s num">{won(x["amount"])}</td></tr>' for x in v[:PER_CARD])
        else:
            body = '<tr><td colspan="4" class="muted">최근 신고된 거래가 없습니다</td></tr>'
        cards.append(
            f'<div class="mk-card"><div class="mk-head"><b><a href="{page}">{name}</a></b>'
            f'<span class="mk-cnt num">최근 {MONTHS}개월 <em class="s">{len(v)}건</em></span></div>'
            f'<div class="mk-scroll"><table class="mk-t"><thead><tr><th>계약일</th><th>전용</th>'
            f'<th>층</th><th>거래금액</th></tr></thead><tbody>{body}</tbody></table></div></div>')
    stamp = f"{today.year}년 {today.month}월 {today.day}일"
    block = (
        f'<!--rd:start--><p class="small muted" style="margin-top:0">국토교통부가 공개하는 아파트 매매 실거래 신고 자료를 '
        f'매일 받아 정리합니다. <span class="num">{stamp} 기준</span>, 최근 {MONTHS}개월 매매 거래이며 해제된 거래는 뺐습니다. '
        f'실거래 신고는 계약 후 30일 안에 하므로 최근 계약은 늦게 올라올 수 있습니다.</p>'
        f'<div class="mk-grid">{"".join(cards)}</div><!--rd:end-->')

    path = os.path.join(ROOT, "market.html")
    h = open(path, encoding="utf-8").read()
    if "<!--rd:start-->" in h:
        h2 = re.sub(r"<!--rd:start-->.*?<!--rd:end-->", lambda m: block, h, count=1, flags=re.S)
    else:
        old = re.search(r'(<h2[^>]*>신고된 실거래가</h2>)<p class="small muted"[^>]*>.*?</p>'
                        r'<div class="empty"><b>등록된 실거래 자료가 없습니다</b></div>', h, re.S)
        if not old:
            print("market.html에서 실거래가 칸을 찾지 못함")
            return 1
        h2 = h[:old.start()] + old.group(1) + block + h[old.end():]
    if h2 != h:
        open(path, "w", encoding="utf-8").write(h2)
    print("거래 수:", {k: len(v) for k, v in deals.items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
