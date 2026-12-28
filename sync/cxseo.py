#!/usr/bin/env python3
"""단지 페이지 검색용 본문(실거래 요약·자주 묻는 질문·관련 링크)을 HTML에 직접 넣는다.

data/realdeal.json(매일 갱신)을 읽어 complex-<key>.html 의
<!--cxseo:start--> ~ <!--cxseo:end--> 사이를 새로 쓴다.
처음에는 cx-info 섹션 바로 앞에 끼워 넣는다.
"""
import json, os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ALL = {
    "skview": "매교역푸르지오SK뷰",
    "hillstate": "힐스테이트푸르지오수원",
    "ipark-xi": "수원센트럴아이파크자이",
    "palucid": "매교역팰루시드",
}

# 단지별 고정 내용. 지금은 SK뷰만 켬 — 확인 후 나머지 단지 추가.
CX = {
    "skview": {
        "name": "매교역푸르지오SK뷰",
        "short": "SK뷰",
        "color": "#E2402B",
        # 전용면적 → 평형 표기 (사무소 기준)
        "pyeong": [(45, "16평"), (65, "25평"), (80, "30평"), (90, "35평"), (105, "40평"), (999, "45평")],
        "ex": {"16평": 39, "25평": 59, "30평": 74, "35평": 84, "40평": 99, "45평": 110},
        "types": {"16평": "39", "25평": "59A·59B·59C", "30평": "74A·74B", "35평": "84", "40평": "99", "45평": "110"},
        "faq": [
            ("매교역푸르지오SK뷰는 몇 세대이고 언제 입주했나요?",
             "팔달8구역 재개발로 지은 3,603세대 대단지입니다. 52개 동, 지상 최고 20층이며 2022년 7월에 입주를 시작했습니다."),
            ("매교역푸르지오SK뷰 평형은 어떻게 되나요?",
             "16평(전용 39㎡), 25평(59A·59B·59C), 30평(74A·74B), 35평(84), 40평(99), 45평(110)이 있습니다. 59A와 74A에는 안방수납강화형도 있습니다."),
            ("매교역에서 얼마나 걸리나요?",
             "수인분당선 매교역 8번 출구에서 걸어서 2분 남짓입니다. 수원역까지는 수인분당선으로 한 정거장입니다."),
            ("주차는 넉넉한가요?",
             "총 4,743대, 세대당 1.31대입니다. 주차장을 모두 지하에 두어 단지 안 지상에는 차가 다니지 않습니다."),
            ("수영장이 있나요?",
             "수영장은 없습니다. 커뮤니티는 116동 쪽과 139동 쪽 두 곳에 있고 피트니스, 골프연습장, 독서실, 카페 등을 운영합니다."),
            ("초등학교는 어디로 다니나요?",
             "단지 안에 매교초등학교가 있으며 2025년 3월에 개교했습니다. 배정은 해마다 교육지원청 고시로 정해지니 이사 전에 꼭 확인하세요."),
            ("임대 세대가 있나요?",
             "16평(전용 39㎡) 121세대가 민간임대이며 148동에 있습니다."),
            ("매교역푸르지오SK뷰 매물 상담은 어디서 하나요?",
             "매교역청담부동산(매교역청담공인중개사사무소)은 매교역푸르지오SK뷰 2번 게이트 횡단보도 앞에 있습니다. 031-222-6252, 010-8009-6252로 연락 주시면 매매·전세·월세 매물을 함께 찾아 드립니다."),
        ],
        "check": [
            "같은 평형이라도 동 위치, 층, 향, 조망에 따라 가격 차이가 납니다. 실거래가는 같은 평형·비슷한 층끼리 비교해 보세요.",
            "세입자가 사는 집은 입주 가능일이 세입자 계약 만기에 맞춰집니다. 매매라면 실제 입주할 수 있는 날짜를 먼저 확인하세요.",
            "시스템에어컨 대수, 중문·줄눈 같은 옵션과 관리비는 세대마다 다릅니다.",
            "25평은 59A·59B·59C, 30평은 74A·74B로 타입에 따라 구조가 다릅니다. 아래 그림 평면도에서 방 배치를 비교할 수 있습니다.",
        ],
    },
}

COMMON_CHECK = [
    "같은 평형이라도 동 위치, 층, 향, 조망에 따라 가격 차이가 납니다. 실거래가는 같은 평형·비슷한 층끼리 비교해 보세요.",
    "세입자가 사는 집은 입주 가능일이 세입자 계약 만기에 맞춰집니다. 매매라면 실제 입주할 수 있는 날짜를 먼저 확인하세요.",
    "시스템에어컨 대수, 중문·줄눈 같은 옵션과 관리비는 세대마다 다릅니다.",
]
CONSULT = ("{n} 매물 상담은 어디서 하나요?",
           "매교역청담부동산(매교역청담공인중개사사무소)은 매교역푸르지오SK뷰 2번 게이트 횡단보도 앞에 있습니다. 031-222-6252, 010-8009-6252로 연락 주시면 {n} 매매·전세·월세 매물을 함께 찾아 드립니다.")

CX["hillstate"] = {
    "name": "힐스테이트푸르지오수원", "short": "힐스테이트", "color": "#0B6B35",
    "pyeong": [(41, "17평"), (46, "19평"), (55, "22평"), (65, "26평"), (80, "30평"), (92, "34평"), (999, "40평")],
    "ex": {"17평": 39, "19평": 43, "22평": 49, "26평": 59, "30평": 74, "34평": 84, "40평": 98},
    "types": {"17평": "39", "19평": "43", "22평": "49", "26평": "59A·59B", "30평": "74", "34평": "84", "40평": "98"},
    "faq": [
        ("힐스테이트푸르지오수원은 몇 세대이고 언제 입주했나요?",
         "팔달6구역 재개발로 지은 2,586세대 대단지입니다. 현대건설과 대우건설이 함께 시공했고, 33개 동, 지상 최고 15층이며 2022년 8월에 입주를 시작했습니다."),
        ("힐스테이트푸르지오수원 평형은 어떻게 되나요?",
         "17평(전용 39㎡), 19평(43), 22평(49), 26평(59A·59B), 30평(74), 34평(84), 40평(98)이 있습니다. 작은 평형부터 큰 평형까지 고르게 있는 단지입니다."),
        ("역까지 얼마나 걸리나요?",
         "수인분당선 매교역까지 걸어서 2~3분이고, 1호선·KTX 수원역까지 약 850m라 두 역을 모두 걸어서 이용할 수 있습니다."),
        ("주차는 몇 대인가요?",
         "총 3,307대입니다. 단지 앞으로 수원천 산책로가 이어집니다."),
        ("커뮤니티에는 어떤 시설이 있나요?",
         "피트니스센터, GX룸, 체육관, 실내골프연습장, 사우나, 독서실, 작은도서관, 카페 등이 있습니다. 게스트하우스는 없습니다. 이용 시간과 요금은 관리사무소(031-233-2586) 안내를 따릅니다."),
        ("초등학교는 어디로 다니나요?",
         "매산초등학교가 단지에서 약 450m 거리에 있습니다. 배정은 해마다 교육지원청 고시로 정해지니 이사 전에 꼭 확인하세요."),
    ],
    "check": COMMON_CHECK + ["26평은 59A·59B 두 타입으로 구조가 다릅니다. 아래 그림 평면도에서 방 배치를 비교할 수 있습니다."],
}
CX["ipark-xi"] = {
    "name": "수원센트럴아이파크자이", "short": "센트럴아이파크자이", "color": "#D21F6E",
    "pyeong": [(45, "17평"), (65, "25평"), (80, "30평"), (92, "34평"), (999, "40평")],
    "ex": {"17평": 39, "25평": 59, "30평": 73, "34평": 84, "40평": 103},
    "types": {"17평": "39", "25평": "59A·59B", "30평": "73A·73B", "34평": "84A·84B", "40평": "103"},
    "faq": [
        ("수원센트럴아이파크자이는 몇 세대이고 언제 입주했나요?",
         "팔달10구역 재개발로 지은 3,432세대 대단지입니다. 30개 동, 지상 최고 25층이며 2023년 7월에 입주를 시작했습니다. 사용승인일은 2024년 10월 14일입니다."),
        ("수원센트럴아이파크자이 평형은 어떻게 되나요?",
         "17평(전용 39㎡), 25평(59A·59B), 30평(73A·73B), 34평(84A·84B), 40평(103)이 있습니다."),
        ("주소와 주차는 어떻게 되나요?",
         "수원시 팔달구 인계로 21이며, 주차는 총 4,681대로 세대당 1.36대입니다."),
        ("커뮤니티 시설이 있나요?",
         "단지 안에 커뮤니티 시설은 없습니다. 운동이나 독서실이 필요하면 주변 시설을 이용해야 합니다."),
    ],
    "check": COMMON_CHECK + ["25평은 59A·59B, 30평은 73A·73B, 34평은 84A·84B로 타입에 따라 구조가 다릅니다. 아래 그림 평면도에서 방 배치를 비교할 수 있습니다."],
}
CX["palucid"] = {
    "name": "매교역팰루시드", "short": "팰루시드", "color": "#1F5BB8",
    "pyeong": [(54, "22평"), (65, "25평"), (78, "30평"), (92, "34평"), (999, "40평")],
    "ex": {"22평": 48, "25평": 59, "30평": 71, "34평": 84, "40평": 101},
    "types": {"22평": "48A·48B", "25평": "59A~59D", "30평": "71A·71B", "34평": "84A·84B", "40평": "101"},
    "faq": [
        ("매교역팰루시드는 몇 세대이고 언제 입주했나요?",
         "권선6구역 재개발로 지은 2,178세대 대단지입니다. 32개 동, 지상 최고 15층이며 2026년 8월에 입주를 시작했습니다."),
        ("매교역팰루시드는 팔달구인가요?",
         "아닙니다. 주소는 수원시 권선구 효원로 146(세류동)입니다. 매교역 생활권이지만 행정구역은 권선구라 각종 규제나 학군 기준을 팔달구와 따로 확인해야 합니다."),
        ("매교역팰루시드 평형은 어떻게 되나요?",
         "22평(전용 48A·48B), 25평(59A~59D), 30평(71A·71B), 34평(84A·84B), 40평(101)이 있습니다. 전용 39㎡ 156세대는 임대이며 132동이 임대동입니다."),
        ("주차는 몇 대인가요?",
         "총 2,786대로 세대당 1.27대입니다."),
        ("관리사무소는 어디에 있나요?",
         "커뮤니티 지하 2층에 있고 전화는 031-221-0105입니다."),
        ("단지 출입구는 어떻게 나뉘나요?",
         "게이트 번호로 부릅니다. 1게이트는 114동 앞, 2게이트는 103·104동 쪽, 3게이트는 113~120동 쪽, 4게이트는 131동 옆입니다. 상가 주차장은 130동과 128동 사이에 있습니다."),
    ],
    "check": COMMON_CHECK + ["25평은 59A~59D 네 타입, 30평과 34평도 A·B 타입으로 구조가 다릅니다. 아래 그림 평면도에서 방 배치를 비교할 수 있습니다."],
}
for _k, _c in CX.items():
    if _k != "skview":
        _c["faq"].append((CONSULT[0].format(n=_c["name"]), CONSULT[1].format(n=_c["name"])))


def eok(v):
    """만원 → '12억 3,000만' 형식."""
    e, m = divmod(int(v), 10000)
    if e and m:
        return f"{e}억 {m:,}만"
    if e:
        return f"{e}억"
    return f"{m:,}만"


def to_py(cfg, area):
    for lim, p in cfg["pyeong"]:
        if area < lim:
            return p
    return cfg["pyeong"][-1][1]


def p_josa(word, a, b):
    """받침 있으면 a, 없으면 b (숫자·영문 끝도 처리)."""
    last = word.strip()[-1]
    if "가" <= last <= "힣":
        return a if (ord(last) - 0xAC00) % 28 else b
    # 숫자·영문: 읽는 소리 기준
    batchim = set("013678LMNR")  # 일 삼 육 칠 팔 영(공) / 엘 엠 엔 알
    return a if last.upper() in batchim else b


def recent_range(g, asof):
    """최근 3개월 거래로 범위를 잡고, 같은 평형 중간값의 75% 미만 거래는 뺀다."""
    import datetime
    cut = (datetime.date.fromisoformat(asof) - datetime.timedelta(days=91)).isoformat()
    rec = [d["amount"] for d in g if d["date"] >= cut]
    if not rec:
        return None
    srt = sorted(rec)
    med = srt[len(srt) // 2]
    ok = [a for a in rec if a >= med * 0.75] or rec
    return min(ok), max(ok), len(rec)


def build(key, deals, asof):
    c = CX[key]
    name = c["name"]
    esc = html.escape
    rows = deals.get(name, [])
    groups = {}
    for d in rows:
        groups.setdefault(to_py(c, d["area"]), []).append(d)
    order = [p for _, p in c["pyeong"]]
    day = asof.replace("-", ".")
    try:
        opts = set(re.findall(r"<option>(\d+평)</option>", open(os.path.join(ROOT, f"complex-{key}-sale.html"), encoding="utf-8").read()))
    except OSError:
        opts = set()

    # 실거래 요약 표
    trs = []
    for p in order:
        g = groups.get(p)
        if not g:
            continue
        g = sorted(g, key=lambda d: d["date"], reverse=True)
        rr = recent_range(g, asof)
        last = g[0]
        trs.append(
            f'<tr><th scope="row">{p}<small>전용 {esc(c["types"][p])}</small></th>'
            f'<td class="num">{len(g)}건</td>'
            f'<td class="num">{(eok(rr[0]) + " ~ " + eok(rr[1])) if rr else "최근 3개월 거래 없음"}</td>'
            f'<td class="num">{last["date"][5:].replace("-", ".")} · {esc(str(last["floor"]))}층 · {eok(last["amount"])}</td>'
            f'<td><a href="complex-{key}-sale.html{("?pyeong=" + p) if p in opts else ""}">{p} 매매 매물</a></td></tr>'
        )

    # 요약 문장
    sents = []
    if rows:
        tp, tg = max(groups.items(), key=lambda kv: len(kv[1]))
        sents.append(
            f"최근 6개월 동안 {name} 매매 실거래는 {len(rows)}건 신고됐습니다. "
            f"가장 많이 거래된 평형은 {tp}(전용 {c['ex'][tp]}㎡)로 {len(tg)}건입니다."
        )
        parts = []
        for p in order:
            if p not in groups:
                continue
            rr = recent_range(groups[p], asof)
            if rr:
                parts.append(f"{p} {eok(rr[0])}~{eok(rr[1])}")
        if parts:
            sents.append("최근 3개월 평형별 거래 가격은 " + ", ".join(parts) + "입니다.")
    summary = " ".join(sents)

    faq_html = "".join(
        f'<details class="cxs-q"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in c["faq"]
    )
    faq_ld = json.dumps({
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faq"]],
    }, ensure_ascii=False)

    check = "".join(f"<li>{esc(x)}</li>" for x in c["check"])

    others = "".join(
        f'<a href="complex-{k}.html">{esc(v)} 매물·시세</a>' for k, v in ALL.items() if k != key
    )
    s = c["short"]

    return f'''<!--cxseo:start--><section class="section cxs" id="cx-seo"><style>.cxs .wrap{{display:grid;gap:26px}}.cxs .wrap>div{{min-width:0}}.cxs h2{{font-size:22px;margin:0 0 10px}}.cxs p{{margin:0;line-height:1.75}}.cxs .tw{{overflow-x:auto}}.cxs table{{width:100%;border-collapse:collapse;font-size:15px;min-width:520px}}.cxs th,.cxs td{{border-bottom:1px solid var(--line);padding:9px 6px;text-align:left;vertical-align:top}}.cxs thead th{{color:var(--muted);font-weight:600;white-space:nowrap}}.cxs td.num{{white-space:nowrap}}.cxs tbody th{{white-space:nowrap}}.cxs tbody th small{{display:block;color:var(--muted);font-weight:400;font-size:13px}}.cxs td a{{color:{c["color"]};font-weight:700;white-space:nowrap}}.cxs .note{{font-size:13px;color:var(--muted);margin-top:8px}}.cxs ul{{margin:0;padding-left:18px;line-height:1.8}}.cxs-q{{border:1px solid var(--line);border-radius:12px;padding:12px 14px;background:#fff;margin-bottom:8px}}.cxs-q summary{{cursor:pointer;font-weight:700;font-size:16px}}.cxs-q p{{margin-top:8px}}.cxs .links{{display:flex;flex-wrap:wrap;gap:8px}}.cxs .links a{{padding:9px 14px;border:1px solid var(--line);border-radius:10px;color:inherit;text-decoration:none;font-size:15px;background:#fff}}</style><script type="application/ld+json">{faq_ld}</script><div class="wrap">
<div><h2>{esc(name)} 평형별 매매 실거래</h2><p>{esc(summary)}</p>
<div class="tw" style="margin-top:12px"><table><thead><tr><th>평형</th><th>6개월 거래</th><th>최근 3개월 거래 가격</th><th>가장 최근 거래</th><th>매물 보기</th></tr></thead><tbody>{"".join(trs)}</tbody></table></div>
<p class="note">국토교통부 실거래가 공개자료, 최근 6개월 매매 기준({day} 갱신). 가격 범위는 최근 3개월 거래 기준이며, 같은 평형 중간값보다 크게 낮은 특이 거래는 뺐습니다. 신고 뒤 해제된 거래는 반영이 늦을 수 있습니다. 전체 거래 내역은 <a href="realdeal.html">매교역 실거래가</a>에서 볼 수 있습니다.</p></div>
<div><h2>{esc(name)} 매물 볼 때 확인할 것</h2><ul>{check}</ul></div>
<div><h2>{esc(name)} 자주 묻는 질문</h2>{faq_html}</div>
<div><h2>{esc(s)} 매매·전세·월세 바로가기</h2><div class="links"><a href="complex-{key}-sale.html">{esc(name)} 매매</a><a href="complex-{key}-jeonse.html">{esc(name)} 전세</a><a href="complex-{key}-wolse.html">{esc(name)} 월세</a><a href="market.html">매교역 시세정보</a><a href="realdeal.html">매교역 실거래가</a><a href="plans.html">배치도·평면도</a>{others}</div></div>
</div></section><!--cxseo:end-->'''


def main():
    rd = json.load(open(os.path.join(ROOT, "data", "realdeal.json"), encoding="utf-8"))
    for key in CX:
        path = os.path.join(ROOT, f"complex-{key}.html")
        h = open(path, encoding="utf-8").read()
        block = build(key, rd["deals"], rd["asof"])
        if "<!--cxseo:start-->" in h:
            h2 = re.sub(r"<!--cxseo:start-->[\s\S]*?<!--cxseo:end-->", lambda m: block, h, count=1)
        else:
            for anchor in ('<section class="section cx-info"', '<section class="section cx-guide"'):
                if h.count(anchor) == 1:
                    break
            else:
                raise SystemExit("anchor not found: " + key)
            h2 = h.replace(anchor, block + anchor, 1)
        if h2 != h:
            open(path, "w", encoding="utf-8").write(h2)
            print("updated", path)


if __name__ == "__main__":
    main()
