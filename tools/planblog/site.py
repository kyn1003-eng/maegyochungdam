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
    for x, slug, dest in items:
        here_latest = x is latest
        links = []
        for y, s2, d2 in reversed(items):
            lab = f"{y['done'][5:].replace('-', '/')} {NAMES[y['ck']]} {y['py']} {y['type']}"
            if y is latest: href = 'index.html' if here_latest else '../../index.html'
            else: href = f'posts/{s2}/index.html' if here_latest else f'../{s2}/index.html'
            cur = y is x
            links.append(f'<a href="{href}" style="display:inline-block;margin:3px 4px;padding:7px 12px;border-radius:16px;font-size:14px;text-decoration:none;{"background:#E8451C;color:#fff;font-weight:bold" if cur else "background:#fff;color:#1F2937;border:1px solid #ddd"}">{H.escape(lab)}{" (최신)" if y is latest else ""}</a>')
        nav = '<div style="max-width:760px;margin:14px auto 0;padding:10px 12px;background:#fff;border-radius:10px"><b style="font-size:14px">평면도 글 목록</b><br>' + ''.join(links) + '</div>'
        p = f'{dest}/index.html'; s = open(p).read().replace('<!--NAV-->', nav)
        s = s.replace('<title>평면도 블로그 붙여넣기</title>', '<title>평면도 블로그 붙여넣기</title>')
        open(p, 'w').write(s)
    print('ok', [s for _, s, _ in items])

if __name__ == '__main__':
    main(sys.argv[1])
