#!/usr/bin/env python3
"""주변 단지 페이지 자동 관리.
사용: python3 sync/nearpages.py <사이트 폴더>
- data/zb.json의 단지 중 매교역 4개 단지가 아닌 곳마다 near-*.html 페이지가 있게 한다(없으면 새로 만듦).
- 매물이 없어진 단지 페이지는 지우지 않는다(페이지가 '매물 없음'을 스스로 보여 줌).
- data/near.json(단지명→주소·표시이름)을 고치고, 첫 화면 '주변 단지 매물' 링크·sitemap.xml·llms.txt를 다시 쓴다.
- 바뀐 파일 목록을 한 줄에 하나씩 출력한다.
"""
import json, os, re, sys, glob, datetime
root = sys.argv[1] if len(sys.argv) > 1 else '.'
os.chdir(root)
SITE = 'https://maegyochungdam.com'
MAIN = {'skview', 'hillstate', 'ipark-xi', 'palucid'}
TEMPLATE = 'near-hanil-verache.html'
changed = set()

def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')
def write(p, s):
    old = open(p, encoding='utf-8').read() if os.path.exists(p) else None
    if old != s:
        open(p, 'w', encoding='utf-8').write(s); changed.add(p)

data = json.load(open('data/zb.json', encoding='utf-8'))
near = json.load(open('data/near.json', encoding='utf-8')) if os.path.exists('data/near.json') else {}
counts = {}
for i in data['items']:
    if i['key'] in MAIN: continue
    counts.setdefault(i['apt'], i['key'])
for apt, key in counts.items():
    if apt in near: continue
    slug = 'near-' + re.sub(r'[^a-z0-9-]', '', key.lower())
    used = {v['slug'] for v in near.values()}
    n = 2
    base_slug = slug
    while slug in used or (os.path.exists(slug + '.html') and slug not in used and False):
        slug = '%s-%d' % (base_slug, n); n += 1
    name = apt + ('아파트' if len(apt) <= 3 and not apt.endswith('아파트') else '')
    near[apt] = {'slug': slug, 'name': name}
write('data/near.json', json.dumps(near, ensure_ascii=False, indent=1) + '\n')

tpl = open(TEMPLATE, encoding='utf-8').read()
m = re.search(r'<h1[^>]*>(.*?) 매매·전세·월세</h1>', tpl); tname = m.group(1)
tapt = re.search(r'data-apt="([^"]*)"', tpl).group(1)
for apt, v in near.items():
    p = v['slug'] + '.html'
    if os.path.exists(p): continue
    s = tpl.replace('near-hanil-verache.html', p).replace('data-apt="%s"' % tapt, 'data-apt="%s"' % esc(apt)).replace(tname, esc(v['name']))
    write(p, s)

link = ' · '.join('<a href="%s.html">%s</a>' % (v['slug'], esc(v['name'])) for v in near.values())
for p in ['index.html', 'home.html']:
    if not os.path.exists(p): continue
    h = open(p, encoding='utf-8').read()
    h2 = re.sub(r'<p class="zb-near">주변 단지 매물: .*?</p>', '<p class="zb-near">주변 단지 매물: ' + link + '</p>', h, flags=re.S)
    write(p, h2)

today = datetime.date.today().isoformat()
skip = {'admin.html', 'index.html', 'home.html', 'call.html', 'item.html', 'search.html'}
pages = sorted(p for p in glob.glob('*.html') if p not in skip and not p.startswith('google'))
old = open('sitemap.xml', encoding='utf-8').read() if os.path.exists('sitemap.xml') else ''
oldset = set(re.findall(r'<loc>([^<]+)</loc>', old))
newset = {SITE + '/'} | {'%s/%s' % (SITE, p) for p in pages}
if newset != oldset:
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">', '  <url><loc>%s/</loc><lastmod>%s</lastmod></url>' % (SITE, today)]
    xml += ['  <url><loc>%s/%s</loc><lastmod>%s</lastmod></url>' % (SITE, p, today) for p in pages]
    write('sitemap.xml', '\n'.join(xml + ['</urlset>']) + '\n')

if os.path.exists('llms.txt'):
    l = open('llms.txt', encoding='utf-8').read()
    l = re.sub(r'\n- \[[^\]]+ 매물\]\(%s/near-[^)]+\)' % re.escape(SITE), '', l).rstrip('\n')
    l += '\n' + '\n'.join('- [%s 매물](%s/%s.html)' % (v['name'], SITE, v['slug']) for v in near.values()) + '\n'
    write('llms.txt', l)

for p in sorted(changed): print(p)
