#!/usr/bin/env python3
"""평면도 블로그 초안 만들기.
사용: python3 tools/planblog/make.py <글.json> <출력폴더>
글.json: {ck, py, type, title, quote, blocks:[...], faq:[[q,a],...], tags:[...]}
blocks: {"t":"p","x":"문장(<mark>강조</mark>, <red>주의</red> 가능)"} / {"t":"h","x":"소제목"} / {"t":"img","n":번호,"f":"파일","cap":"설명"}
        {"t":"table","rows":[["항목","내용"],...]} / {"t":"list","items":[...]} / {"t":"case","x":"사례"} / {"t":"hr"}
출력: 01-thumb.jpg, 02-plan.jpg, 03-guide.jpg, 04-homepage.jpg, 05-youtube.jpg, 06-card.jpg, 07-map.jpg, naver.html, blog.txt
"""
import json, sys, os, shutil, base64, html as H
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = os.path.join(ROOT, 'tools/planblog/assets')
NAMES = {'skview': '매교역푸르지오SK뷰', 'hillstate': '힐스테이트푸르지오수원',
         'ipark-xi': '수원센트럴아이파크자이', 'palucid': '매교역팰루시드'}
COL = {'skview': (226, 64, 43), 'hillstate': (11, 107, 53), 'ipark-xi': (210, 31, 110), 'palucid': (31, 91, 184)}
SIZEPAGE = lambda t: {59: '25py', 84: '34py', 98: '40py', 99: '40py', 101: '40py', 103: '40py', 110: '40py'}.get(
    int(''.join(c for c in t if c.isdigit())), '30py' if 70 <= int(''.join(c for c in t if c.isdigit())) <= 74 else 'small')
YT = 'https://www.youtube.com/channel/UCO542LmXn5EFLCnvHFq-dvA'
BK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
BD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F = lambda s, b=True: ImageFont.truetype(BK if b else BD, s, index=1)


def thumb(d, out):
    W = 1080; ORG = (232, 69, 28); DARK = (31, 41, 55)
    im = Image.new('RGB', (W, W), 'white'); g = ImageDraw.Draw(im)
    g.rectangle([0, 0, W - 1, W - 1], outline=ORG, width=16)
    def ct(y, t, f, c):
        g.text(((W - g.textlength(t, font=f)) / 2, y), t, font=f, fill=c)
    def fit(t, mw, s):
        while g.textlength(t, font=F(s)) > mw: s -= 2
        return F(s)
    ct(48, '매교역청담부동산', F(40), DARK)
    nm = NAMES[d['ck']]; ct(108, nm, fit(nm, 960, 84), COL[d['ck']])
    t2 = f"{d['py']} {d['type']} 평면도"; ct(220, t2, fit(t2, 960, 118), DARK)
    pl = Image.open(os.path.join(ROOT, 'plan-il', d['ck'], f"{d['py']}_{d['type']}.jpg")).convert('RGB')
    pl = pl.crop((0, int(pl.height * .14), pl.width, int(pl.height * .90)))
    pl.thumbnail((940, 600)); im.paste(pl, ((W - pl.width) // 2, 380))
    g.rounded_rectangle([140, 975, W - 140, 1045], radius=35, fill=ORG)
    ct(983, '방 크기 표시 · 031-222-6252', F(40), 'white')
    im.save(out, quality=90)


def inl(x):
    x = x.replace('<mark>', '<span style="background:#fff3a8">').replace('</mark>', '</span>')
    return x.replace('<red>', '<span style="background:#ffd9d6">').replace('</red>', '</span>')


def b64(p, mime):
    return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()


def main(src, out):
    d = json.load(open(src)); os.makedirs(out, exist_ok=True)
    ck, nm = d['ck'], NAMES[d['ck']]
    thumb(d, f'{out}/01-thumb.jpg')
    shutil.copy(os.path.join(ROOT, 'plan-il', ck, f"{d['py']}_{d['type']}.jpg"), f'{out}/02-plan.jpg')
    Image.open(os.path.join(ROOT, 'guide', f'{ck}.jpg')).convert('RGB').save(f'{out}/03-guide.jpg', quality=88)
    for a, b in [('homepage.jpg', '04-homepage.jpg'), ('youtube.jpg', '05-youtube.jpg'), ('card.jpg', '06-card.jpg'), ('map.jpg', '07-map.jpg')]:
        shutil.copy(f'{A}/{a}', f'{out}/{b}')
    P = 'font-size:16px;line-height:1.9;margin:0 0 16px'
    body, txt = [], [d['title'], '']
    def slot(n, f, cap):
        body.append(f'<div style="border:2px dashed #E8451C;color:#E8451C;text-align:center;padding:28px 10px;margin:20px 0;font-size:15px">사진 자리 {n} · {f}<br>{H.escape(cap)}</div>')
        txt.append(f'[사진 {n}: {f} — {cap}]')
    body.append(f'<p style="{P};padding:14px 18px;border-left:4px solid #E8451C;background:#fafafa">{inl(d["quote"])}</p>')
    txt.append(d['quote'])
    for b in d['blocks']:
        t = b['t']
        if t == 'p': body.append(f'<p style="{P}">{inl(b["x"])}</p>'); txt.append(b['x'])
        elif t == 'h': body.append(f'<p style="font-size:20px;font-weight:bold;color:#E8451C;margin:28px 0 12px">{b["x"]}</p>'); txt.append('## ' + b['x'])
        elif t == 'hr': body.append('<hr style="border:0;border-top:1px solid #ddd;margin:28px 0">')
        elif t == 'img': slot(b['n'], b['f'], b['cap'])
        elif t == 'case': body.append(f'<p style="{P};padding:14px 18px;background:#f3f4f6;border-radius:8px">{inl(b["x"])}</p>'); txt.append('[사례] ' + b['x'])
        elif t == 'list':
            body.append('<ul style="font-size:16px;line-height:1.9;margin:0 0 16px;padding-left:22px">' + ''.join(f'<li>{inl(i)}</li>' for i in b['items']) + '</ul>')
            txt += ['· ' + i for i in b['items']]
        elif t == 'table':
            r = b['rows']
            body.append('<table style="width:100%;border-collapse:collapse;font-size:15px;line-height:1.7;margin:0 0 16px">' + ''.join(
                f'<tr><td style="border:1px solid #ddd;background:#f6f6f6;padding:8px 12px;width:32%">{a}</td><td style="border:1px solid #ddd;padding:8px 12px">{c}</td></tr>' for a, c in r) + '</table>')
            txt += [f'{a} | {c}' for a, c in r]
    body.append('<p style="font-size:20px;font-weight:bold;color:#E8451C;margin:28px 0 12px">자주 묻는 질문</p>'); txt.append('## 자주 묻는 질문')
    for q, a in d['faq']:
        body.append(f'<p style="{P}"><b>Q. {q}</b><br>A. {inl(a)}</p>'); txt += ['Q. ' + q, 'A. ' + a]
    sp = SIZEPAGE(d['type'])
    links = [('같은 평형 4개 단지 평면도 비교', f'https://maegyochungdam.com/plans-{sp}.html'),
             (f'{nm} 전체 평면도·배치도', f'https://maegyochungdam.com/plans-{ck}.html'),
             (f'{nm} 매물·단지정보', f'https://maegyochungdam.com/complex-{ck}.html'),
             ('매교역청담부동산 아실', 'https://031-222-6252.asil.kr/')]
    if d.get('shorts'): links.insert(0, ('유튜브 숏츠로 보기', d['shorts']))
    body.append('<hr style="border:0;border-top:1px solid #ddd;margin:28px 0">')
    body.append(f'<p style="{P}">' + '<br>'.join(f'{a}: <a href="{u}">{u}</a>' for a, u in links) + '</p>')
    txt += ['', *[f'{a}: {u}' for a, u in links]]
    slot(4, '04-homepage.jpg', '홈페이지 배너 → 링크 https://maegyochungdam.com')
    slot(5, '05-youtube.jpg', f'유튜브 배너 → 링크 {YT}')
    body.append(f'<p style="text-align:center;margin:20px 0 6px"><a href="https://maegyochungdam.com/call.html"><img src="{b64(f"{out}/06-card.jpg","image/jpeg")}" style="width:100%;max-width:680px"></a></p>')
    body.append(f'<p style="text-align:center;margin:0 0 6px"><a href="https://naver.me/FbVjseIX"><img src="{b64(f"{out}/07-map.jpg","image/jpeg")}" style="width:100%;max-width:680px"></a></p>')
    body.append('<p style="font-size:13px;color:#888;margin:0 0 20px;text-align:center">명함 링크 https://maegyochungdam.com/call.html (누르면 010-8009-6252 전화 연결) · 네이버지도 배너 링크 https://naver.me/FbVjseIX</p>')
    txt += ['[사진 4: 04-homepage.jpg → https://maegyochungdam.com]', f'[사진 5: 05-youtube.jpg → {YT}]',
            '[사진 6: 06-card.jpg → https://maegyochungdam.com/call.html]', '[사진 7: 07-map.jpg → https://naver.me/FbVjseIX]']
    contact = ('매교역청담공인중개사사무소 (매교역청담부동산)<br>대표 공인중개사 김양남<br>경기도 수원시 팔달구 세지로174번길 4, 1층<br>'
               '매교역푸르지오SK뷰 2번 게이트 횡단보도 앞<br>031-222-6252 / 010-8009-6252<br><a href="https://naver.me/FbVjseIX">네이버지도에서 위치 보기</a>')
    body.append(f'<p style="{P}">{contact}</p>'); txt += ['', contact.replace('<br>', '\n').replace('<a href="https://naver.me/FbVjseIX">네이버지도에서 위치 보기</a>', '네이버지도에서 위치 보기 https://naver.me/FbVjseIX')]
    tags = ' '.join('#' + t for t in d['tags'])
    body.append(f'<p style="font-size:15px;color:#555">{tags}</p>'); txt += ['', tags]
    files=[('01-thumb.jpg','사진 1 대표'),('02-plan.jpg','사진 2 평면도'),('03-guide.jpg','사진 3 배치도'),('04-homepage.jpg','사진 4 홈페이지 배너'),('05-youtube.jpg','사진 5 유튜브 배너'),('06-card.jpg','명함'),('07-map.jpg','네이버지도 배너')]
    if os.path.exists(f'{out}/shorts.mp4'): files.append(('shorts.mp4','숏츠 영상'))
    G=''.join((f'<figure style="margin:0;border:1px solid #ddd;border-radius:8px;padding:6px;text-align:center"><img src="{f}" alt="{c}" style="width:100%;border-radius:4px">' if f.endswith('.jpg') else '<figure style="margin:0;border:1px solid #ddd;border-radius:8px;padding:6px;text-align:center"><video src="shorts.mp4" controls style="width:100%"></video>')+f'<figcaption style="font-size:13px;margin-top:4px">{c}<br><button class="dl" data-f="{f}" style="margin-top:4px;padding:8px 14px;min-height:40px;font-size:14px">저장</button></figcaption></figure>' for f,c in files)
    import zipfile
    with zipfile.ZipFile(f'{out}/photos.zip','w',zipfile.ZIP_STORED) as z:
        for f,c in files:
            if f.endswith('.jpg'): z.write(f'{out}/{f}', f)
    GAL='<div style="margin:0 0 22px"><button class="dl" data-f="photos.zip" style="width:100%;padding:14px;font-size:18px;margin:0 0 12px">사진 7장 한 번에 내려받기</button><p style="font-size:15px;font-weight:bold;margin:0 0 8px">한 장씩 받으려면 아래 「저장」을 누르세요</p><div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px">'+G+'</div></div>'
    page = f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>평면도 블로그 붙여넣기</title>
<style>body{{margin:0;background:#f3f3f3;font-family:'Noto Sans KR',sans-serif;color:#1F2937}}.bar{{position:sticky;top:0;background:#1F2937;color:#fff;padding:12px 16px;display:flex;gap:10px;flex-wrap:wrap;align-items:center;z-index:2}}.bar b{{flex:1 1 200px;font-size:15px}}button{{font:inherit;font-size:16px;font-weight:700;border:0;border-radius:8px;padding:11px 18px;min-height:44px;background:#E8451C;color:#fff;cursor:pointer}}#msg{{font-size:14px;color:#fff3a8}}.wrap{{max-width:760px;margin:20px auto;background:#fff;padding:32px 28px;border-radius:10px}}.lab{{font-size:13px;color:#888;margin:0 0 6px}}</style></head><body>
<div class="bar"><b>네이버 붙여넣기 · 평면도 블로그</b><button id="ct">제목 복사</button><button id="cb">본문 복사</button><span id="msg" role="status"></span></div>
<!--NAV-->
<div class="wrap"><p style="margin:0 0 18px;padding:12px 14px;background:#fff3a8;border-radius:8px;font-size:15px;line-height:1.6"><b>발행 전 꼭:</b> 네이버 편집기 위쪽 「장소」 버튼 → 「매교역청담부동산」 검색 → 본문 맨 아래에 첨부. 그래야 플레이스 「블로그 리뷰」에 연결됩니다. (이 안내문은 복사되지 않습니다)</p>{GAL}<p class="lab">제목</p><div id="title" style="font-size:26px;font-weight:bold;line-height:1.5;margin-bottom:24px">{H.escape(d['title'])}</div>
<p class="lab">본문</p><div id="body" style="font-size:16px;line-height:1.9;color:#1F2937">
{chr(10).join(body)}
</div></div>
<script>
function cp(id){{var el=document.getElementById(id);var r=document.createRange();r.selectNodeContents(el);var s=window.getSelection();s.removeAllRanges();s.addRange(r);var ok=false;try{{ok=document.execCommand('copy')}}catch(e){{}}s.removeAllRanges();document.getElementById('msg').textContent=ok?'복사했습니다. 네이버 편집기에 붙여 넣으세요.':'자동 복사가 안 됩니다. 길게 눌러 직접 복사해 주세요.'}}
var DL=null;(async function(){{try{{DL=await claude.use('downloads')}}catch(e){{}} if(!DL){{document.querySelectorAll('.dl').forEach(function(b){{b.hidden=true}})}}}})();
document.querySelectorAll('.dl').forEach(function(b){{b.onclick=async function(){{var f=b.dataset.f,m=document.getElementById('msg');if(!DL){{m.textContent='여기서는 저장이 안 됩니다. 사진을 길게 눌러 저장해 주세요.';return}}try{{var r=await fetch(f);var bl=await r.blob();await DL.save({{filename:f,data:bl}});m.textContent=f+' 저장했습니다.'}}catch(e){{m.textContent=(e&&e.code==='declined')?'저장을 취소했습니다.':(e&&e.code==='host_unavailable')?'이 앱에서는 저장이 안 됩니다. 브라우저나 컴퓨터에서 열어 주세요.':'저장하지 못했습니다. 사진을 길게 눌러 저장해 주세요.'}}}}}});
document.getElementById('ct').onclick=function(){{cp('title')}};document.getElementById('cb').onclick=function(){{cp('body')}};
</script></body></html>'''
    open(f'{out}/naver.html', 'w').write(page)
    open(f'{out}/blog.txt', 'w').write('\n'.join(txt))
    print('ok', out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
