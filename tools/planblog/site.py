#!/usr/bin/env python3
"""붙여넣기 페이지 전체(최신 글 + 지난 글)를 만든다.
사용: python3 tools/planblog/site.py <출력폴더>
- queue.json에서 done이 있는 글을 날짜순으로 모아, 가장 최근 글은 <출력>/index.html(사진은 <출력>/ 바로 아래),
  지난 글은 <출력>/posts/<ck>-<type>/index.html 로 만든다.
- 숏츠는 /tmp/pb/<ck>-<type>/shorts.mp4 가 있으면 다시 쓰고, 없으면 새로 만든다.
- 페이지 위쪽에 글 목록(바로가기)을 넣는다.
"""
import json, os, sys, shutil, subprocess, html as H
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = os.path.join(ROOT, 'tools/planblog')
from make import NAMES

def main(out):
    q = json.load(open(f'{T}/queue.json'))['queue']
    done = sorted([x for x in q if x['done'] and os.path.exists(f"{T}/posts/{x['ck']}-{x['type']}.json")], key=lambda x: x['done'])
    if not done: print('no posts'); return
    os.makedirs(out, exist_ok=True)
    latest = done[-1]
    items = []
    for x in done:
        slug = f"{x['ck']}-{x['type']}"
        work = f'/tmp/pb/{slug}'
        os.makedirs(work, exist_ok=True)
        src = f'{T}/posts/{slug}.json'
        if not os.path.exists(f'{work}/shorts.mp4'):
            subprocess.run(['python3', f'{T}/shorts.py', src, work], check=True)
        subprocess.run(['python3', f'{T}/make.py', src, work], check=True)
        dest = out if x is latest else f'{out}/posts/{slug}'
        os.makedirs(dest, exist_ok=True)
        for f in os.listdir(work):
            if f in ('blog.txt', 'shorts.txt'): continue
            shutil.copy(f'{work}/{f}', f'{dest}/{"index.html" if f == "naver.html" else f}')
        items.append((x, slug, dest))
    # 한 페이지에 모든 글을 넣고 위쪽 단추로 바꿔 본다(Artifact 화면에서는 페이지 이동 링크가 막힐 수 있음)
    import re
    secs, tabs = [], []
    head = tail = None
    for i, (x, slug, dest) in enumerate(reversed(items)):
        pg = open(f'{dest}/index.html').read()
        a = pg.find('<div class="wrap">'); b = pg.rfind('<script>')
        if head is None:
            head = pg[:a].replace('<!--NAV-->', '{NAV}'); tail = pg[b:]
        body = pg[a:b]
        body = body.replace('id="title"', f'id="title-{i}"').replace('id="body"', f'id="body-{i}"')
        if x is not latest:
            pre = f'posts/{slug}/'
            body = re.sub(r'(src|data-f)="((?:0\d-[a-z]+\.jpg)|shorts\.mp4|photos\.zip)"', lambda m: f'{m.group(1)}="{pre}{m.group(2)}"', body)
        secs.append(f'<section class="post" data-i="{i}"{"" if i == 0 else " hidden"}>{body}</section>')
        lab = f"{x['done'][5:].replace('-', '/')} {NAMES[x['ck']]} {x['py']} {x['type']}" + (" (최신)" if x is latest else "")
        tabs.append(f'<button class="tab" data-i="{i}" style="margin:3px 4px;padding:7px 12px;min-height:36px;border-radius:16px;font-size:14px;{"" if i == 0 else "background:#fff;color:#1F2937;border:1px solid #ddd;font-weight:normal"}">{H.escape(lab)}</button>')
    nav = '<div style="max-width:760px;margin:14px auto 0;padding:10px 12px;background:#fff;border-radius:10px"><b style="font-size:14px">평면도 글 목록 (눌러서 바꿔 보기)</b><br>' + ''.join(tabs) + '</div>'
    js = """<script>var CUR=0;document.querySelectorAll('.tab').forEach(function(t){t.onclick=function(){CUR=+t.dataset.i;document.querySelectorAll('.post').forEach(function(p){p.hidden=(+p.dataset.i!==CUR)});document.querySelectorAll('.tab').forEach(function(u){var on=(u===t);u.style.background=on?'#E8451C':'#fff';u.style.color=on?'#fff':'#1F2937';u.style.border=on?'0':'1px solid #ddd';u.style.fontWeight=on?'700':'normal'});document.getElementById('msg').textContent='';window.scrollTo(0,0)}});</script>"""
    tail = tail.replace("cp('title')", "cp('title-'+CUR)").replace("cp('body')", "cp('body-'+CUR)").replace("DL.save({filename:f,", "DL.save({filename:f.split('/').pop(),")
    open(f'{out}/index.html', 'w').write(head.replace('{NAV}', nav) + ''.join(secs) + js + tail)
    print('ok', [s for _, s, _ in items])

if __name__ == '__main__':
    main(sys.argv[1])
