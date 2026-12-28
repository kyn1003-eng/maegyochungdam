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

    # 실거래 요약 표
    trs = []
    for p in order:
        g = groups.get(p)
        if not g:
            continue
        g = sorted(g, key=lambda d: d["date"], reverse=True)
        amts = [d["amount"] for d in g]
        last = g[0]
        trs.append(
            f'<tr><th scope="row">{p}<small> (전용 {esc(c["types"][p])})</small></th>'
            f'<td class="num">{len(g)}건</td>'
            f'<td class="num">{eok(min(amts))} ~ {eok(max(amts))}</td>'
            f'<td class="num">{last["date"][5:].replace("-", ".")} · {esc(str(last["floor"]))}층 · {eok(last["amount"])}</td>'
            f'<td><a href="complex-{key}-sale.html?pyeong={p}">{p} 매매 매물</a></td></tr>'
        )

    # 요약 문장
    sents = []
    if rows:
        top = max(groups.items(), key=lambda kv: len(kv[1]))
        tp, tg = top
        ta = [d["amount"] for d in tg]
        sents.append(
            f"최근 6개월 동안 {name} 매매 실거래는 {len(rows)}건 신고됐습니다. "
            f"가장 많이 거래된 평형은 {tp}(전용 {c['ex'][tp]}㎡)입니다. "
            f"{len(tg)}건이 {eok(min(ta))}에서 {eok(max(ta))} 사이에 거래됐습니다."
        )
        rest = []
        for p in order:
            if p == tp or p not in groups:
                continue
            a = [d["amount"] for d in groups[p]]
            rest.append(f"{p} {len(a)}건({eok(min(a))}~{eok(max(a))})")
        if rest:
            sents.append("다른 평형은 " + ", ".join(rest) + "입니다.")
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

    return f'''<!--cxseo:start--><section class="section cxs" id="cx-seo"><style>.cxs .wrap{{display:grid;gap:26px}}.cxs .wrap>div{{min-width:0}}.cxs h2{{font-size:22px;margin:0 0 10px}}.cxs p{{margin:0;line-height:1.75}}.cxs .tw{{overflow-x:auto}}.cxs table{{width:100%;border-collapse:collapse;font-size:15px;min-width:520px}}.cxs th,.cxs td{{border-bottom:1px solid var(--line);padding:9px 6px;text-align:left;vertical-align:top}}.cxs thead th{{color:var(--muted);font-weight:600;white-space:nowrap}}.cxs td.num{{white-space:nowrap}}.cxs tbody th small{{color:var(--muted);font-weight:400}}.cxs td a{{color:{c["color"]};font-weight:700;white-space:nowrap}}.cxs .note{{font-size:13px;color:var(--muted);margin-top:8px}}.cxs ul{{margin:0;padding-left:18px;line-height:1.8}}.cxs-q{{border:1px solid var(--line);border-radius:12px;padding:12px 14px;background:#fff;margin-bottom:8px}}.cxs-q summary{{cursor:pointer;font-weight:700;font-size:16px}}.cxs-q p{{margin-top:8px}}.cxs .links{{display:flex;flex-wrap:wrap;gap:8px}}.cxs .links a{{padding:9px 14px;border:1px solid var(--line);border-radius:10px;color:inherit;text-decoration:none;font-size:15px;background:#fff}}</style><script type="application/ld+json">{faq_ld}</script><div class="wrap">
<div><h2>{esc(name)} 평형별 매매 실거래</h2><p>{esc(summary)}</p>
<div class="tw" style="margin-top:12px"><table><thead><tr><th>평형</th><th>거래</th><th>실거래 범위</th><th>가장 최근 거래</th><th>매물 보기</th></tr></thead><tbody>{"".join(trs)}</tbody></table></div>
<p class="note">국토교통부 실거래가 공개자료, 최근 6개월 매매 기준({day} 갱신). 신고 뒤 해제된 거래는 반영이 늦을 수 있습니다. 전체 거래 내역은 <a href="realdeal.html">매교역 실거래가</a>에서 볼 수 있습니다.</p></div>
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
            anchor = '<section class="section cx-info"'
            assert h.count(anchor) == 1, key
            h2 = h.replace(anchor, block + anchor, 1)
        if h2 != h:
            open(path, "w", encoding="utf-8").write(h2)
            print("updated", path)


if __name__ == "__main__":
    main()
