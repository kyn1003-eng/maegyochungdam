#!/usr/bin/env python3
"""매물 광고 블로그 붙여넣기 페이지 만들기.
사용: python3 tools/listingblog/make.py <글.json> <사진폴더=출력폴더>
글.json: {title, blocks:[...], tags:[...], files:[[파일,설명],...]}
blocks: p(x) / h(x) / quote(x) / ol(items) / ul(items) / img(f,cap) / table(head,rows) / note(x) / hr / raw(x)
"""
import json, sys, os, zipfile, html as H

P = 'font-size:16px;line-height:1.9;margin:0 0 16px'


def inl(x):
    return x.replace('<mark>', '<span style="background:#fff3a8">').replace('</mark>', '</span>')


def main(src, out):
    d = json.load(open(src))
    body = []
    for b in d['blocks']:
        t = b['t']
        if t == 'p': body.append(f'<p style="{P}">{inl(b["x"])}</p>')
        elif t == 'note': body.append(f'<p style="font-size:14px;line-height:1.8;color:#555;margin:0 0 16px">{inl(b["x"])}</p>')
        elif t == 'h': body.append(f'<p style="font-size:21px;font-weight:bold;color:#1F2937;margin:34px 0 12px">{b["x"]}</p>')
        elif t == 'quote': body.append(f'<p style="font-size:18px;line-height:1.8;margin:24px 0;padding:16px 20px;border-left:5px solid #E8451C;background:#fafafa;font-weight:bold">{inl(b["x"])}</p>')
        elif t == 'hr': body.append('<hr style="border:0;border-top:1px solid #ddd;margin:28px 0">')
        elif t in ('ol', 'ul'):
            body.append(f'<{t} style="font-size:16px;line-height:1.9;margin:0 0 16px;padding-left:24px">' + ''.join(f'<li style="margin-bottom:6px">{inl(i)}</li>' for i in b['items']) + f'</{t}>')
        elif t == 'img':
            body.append(f'<p style="text-align:center;margin:20px 0 4px"><img src="{b["f"]}" style="width:100%;max-width:680px" alt="{H.escape(b["cap"])}"></p><p style="text-align:center;font-size:14px;color:#777;margin:0 0 20px">{H.escape(b["cap"])}</p>')
        elif t == 'link_img':
            body.append(f'<p style="text-align:center;margin:16px 0 6px"><a href="{b["href"]}"><img src="{b["f"]}" style="width:100%;max-width:680px" alt="{H.escape(b["cap"])}"></a></p>')
        elif t == 'table':
            th = ''.join(f'<td style="border:1px solid #ccc;background:#f1f3f5;padding:8px 12px;font-weight:bold;text-align:center">{c}</td>' for c in b['head'])
            tr = ''.join('<tr>' + ''.join(f'<td style="border:1px solid #ccc;padding:8px 12px">{c}</td>' for c in r) + '</tr>' for r in b['rows'])
            body.append(f'<table style="width:100%;border-collapse:collapse;font-size:15px;line-height:1.7;margin:0 0 16px"><tr>{th}</tr>{tr}</table>')
        elif t == 'raw': body.append(b['x'])
    tags = ' '.join('#' + t for t in d['tags'])
    body.append(f'<p style="font-size:15px;color:#555;margin-top:24px">{tags}</p>')
    files = d['files']
    with zipfile.ZipFile(f'{out}/photos.zip', 'w', zipfile.ZIP_STORED) as z:
        for f, c in files: z.write(f'{out}/{f}', f)
    G = ''.join(f'<figure style="margin:0;border:1px solid #ddd;border-radius:8px;padding:6px;text-align:center"><img src="{f}" alt="{c}" style="width:100%;border-radius:4px"><figcaption style="font-size:13px;margin-top:4px">{c}<br><button class="dl" data-f="{f}" style="margin-top:4px;padding:8px 14px;min-height:40px;font-size:14px">저장</button></figcaption></figure>' for f, c in files)
    GAL = f'<div style="margin:0 0 22px"><button class="dl" data-f="photos.zip" style="width:100%;padding:14px;font-size:18px;margin:0 0 12px">사진 {len(files)}장 한 번에 내려받기</button><div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px">{G}</div></div>'
    page = f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>매물 블로그 붙여넣기</title>
<style>body{{margin:0;background:#f3f3f3;font-family:'Noto Sans KR',sans-serif;color:#1F2937}}.bar{{position:sticky;top:0;background:#1F2937;color:#fff;padding:12px 16px;display:flex;gap:10px;flex-wrap:wrap;align-items:center;z-index:2}}.bar b{{flex:1 1 200px;font-size:15px}}button{{font:inherit;font-size:16px;font-weight:700;border:0;border-radius:8px;padding:11px 18px;min-height:44px;background:#E8451C;color:#fff;cursor:pointer}}#msg{{font-size:14px;color:#fff3a8}}.wrap{{max-width:760px;margin:20px auto;background:#fff;padding:32px 28px;border-radius:10px}}.lab{{font-size:13px;color:#888;margin:0 0 6px}}</style></head><body>
<div class="bar"><b>네이버 붙여넣기 · 매물 블로그</b><button id="ct">제목 복사</button><button id="cb">본문 복사</button><span id="msg" role="status"></span></div>
<div class="wrap"><p style="margin:0 0 18px;padding:12px 14px;background:#fff3a8;border-radius:8px;font-size:15px;line-height:1.6"><b>발행 전 꼭:</b> 본문을 붙여 넣으면 사진이 함께 들어가지 않을 수 있습니다. 사진은 아래에서 받아 표시된 자리에 넣어 주세요. 편집기 위쪽 「장소」 버튼으로 「매교역청담부동산」을 본문 맨 아래에 첨부하세요. (이 안내문은 복사되지 않습니다)</p>{GAL}<p class="lab">제목</p><div id="title" style="font-size:26px;font-weight:bold;line-height:1.5;margin-bottom:24px">{H.escape(d['title'])}</div>
<p class="lab">본문</p><div id="body" style="font-size:16px;line-height:1.9;color:#1F2937">
{chr(10).join(body)}
</div></div>
<script>
function cp(id){{var el=document.getElementById(id);var r=document.createRange();r.selectNodeContents(el);var s=window.getSelection();s.removeAllRanges();s.addRange(r);var ok=false;try{{ok=document.execCommand('copy')}}catch(e){{}}s.removeAllRanges();document.getElementById('msg').textContent=ok?'복사했습니다. 네이버 편집기에 붙여 넣으세요.':'자동 복사가 안 됩니다. 길게 눌러 직접 복사해 주세요.'}}
var DL=null;(async function(){{try{{DL=await claude.use('downloads')}}catch(e){{}} if(!DL){{document.querySelectorAll('.dl').forEach(function(b){{b.hidden=true}})}}}})();
document.querySelectorAll('.dl').forEach(function(b){{b.onclick=async function(){{var f=b.dataset.f,m=document.getElementById('msg');if(!DL){{m.textContent='여기서는 저장이 안 됩니다. 사진을 길게 눌러 저장해 주세요.';return}}try{{var r=await fetch(f);var bl=await r.blob();await DL.save({{filename:f,data:bl}});m.textContent=f+' 저장했습니다.'}}catch(e){{m.textContent=(e&&e.code==='declined')?'저장을 취소했습니다.':'저장하지 못했습니다. 사진을 길게 눌러 저장해 주세요.'}}}}}});
document.getElementById('ct').onclick=function(){{cp('title')}};document.getElementById('cb').onclick=function(){{cp('body')}};
</script></body></html>'''
    open(f'{out}/index.html', 'w').write(page)
    print('ok', out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
