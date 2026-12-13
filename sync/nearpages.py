#!/usr/bin/env python3
"""주변 단지 페이지 자동 관리.
사용: python3 sync/nearpages.py <사이트 폴더>
- data/zb.json의 단지 중 매교역 4개 단지가 아닌 곳마다 near-*.html 페이지가 있게 한다(없으면 새로 만듦).
- 매물이 없어진 단지 페이지는 지우지 않는다(페이지가 '매물 없음'을 스스로 보여 줌).
- data/near.json(단지명→주소·표시이름)을 고치고, 첫 화면 '주변 단지 매물' 링크를 다시 쓴다.
- sitemap.xml에는 새 페이지 주소만 덧붙인다(기존 주소는 지우지 않음).
- llms.txt는 주변 단지 링크 묶음만 원래 자리에서 바꿔 끼운다.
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

# 첫 화면 단지별 매물 수를 HTML에 미리 적어 둔다(검색엔진·AI가 스크립트 없이도 숫자를 읽도록). 화면에서는 zb.js가 다시 계산한다.
meta = json.load(open('data/meta.json', encoding='utf-8')) if os.path.exists('data/meta.json') else {}
live = [i for i in data['items'] if not (meta.get(str(i.get('id'))) or {}).get('hidden')]
def of(key): return [i for i in live if not key or i['key'] == key or (key == 'others' and i['key'] not in MAIN)]
for p in ['index.html', 'home.html']:
    if not os.path.exists(p): continue
    h = open(p, encoding='utf-8').read()
    h = re.sub(r'(<b data-zb-count="([^"|]*)\|([^"]*)">)[^<]*(</b>)', lambda m: m.group(1) + str(sum(1 for i in of(m.group(2)) if i.get('deal') == m.group(3))) + m.group(4), h)
    h = re.sub(r'(<([a-z]+)[^>]*data-zb-total="([^"]*)"[^>]*>)[^<]*(</\2>)', lambda m: m.group(1) + '%d건' % len(of(m.group(3))) + m.group(4), h)
    h = re.sub(r'(<([a-z]+)[^>]*data-zb-deal="([^"]*)"[^>]*>)[^<]*(</\2>)', lambda m: m.group(1) + '%d건' % sum(1 for i in live if i.get('deal') == m.group(3)) + m.group(4), h)
    write(p, h)

today = datetime.date.today().isoformat()
skip = {'admin.html', 'index.html', 'home.html', 'call.html', 'item.html', 'search.html'}
pages = sorted(p for p in glob.glob('*.html') if p not in skip and not p.startswith('google'))
# sitemap.xml: 기존 주소는 그대로 두고(계산기·알림 신청·리포트 등 따로 넣은 페이지 보존) 새 페이지만 덧붙인다.
old = open('sitemap.xml', encoding='utf-8').read() if os.path.exists('sitemap.xml') else ''
oldset = set(re.findall(r'<loc>([^<]+)</loc>', old))
want = [SITE + '/'] + ['%s/%s' % (SITE, p) for p in pages]
add = [u for u in want if u not in oldset]
if '</urlset>' in old:
    if add:
        head, _, tail = old.rpartition('</urlset>')
        lines = ''.join('  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n' % (u, today) for u in add)
        write('sitemap.xml', head + lines + '</urlset>' + tail)
else:
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    xml += ['  <url><loc>%s</loc><lastmod>%s</lastmod></url>' % (u, today) for u in want]
    write('sitemap.xml', '\n'.join(xml + ['</urlset>']) + '\n')

# llms.txt: 주변 단지 링크 묶음을 원래 있던 자리(주요 페이지)에서 바꿔 끼운다. 다른 항목은 건드리지 않는다.
if os.path.exists('llms.txt'):
    l = open('llms.txt', encoding='utf-8').read()
    pat = re.compile(r'^- \[[^\]]+ 매물\]\(%s/near-[^)]+\)[^\n]*(?:\n|$)' % re.escape(SITE), re.M)
    block = ''.join('- [%s 매물](%s/%s.html)\n' % (v['name'], SITE, v['slug']) for v in near.values())
    m = pat.search(l)
    if m:
        at = m.start()
        rest = pat.sub('', l)
        l2 = rest[:at] + block + rest[at:]
    else:
        sec = re.search(r'^## 주요 페이지\n(?:- [^\n]*\n)*', l, re.M)
        if sec:
            l2 = l[:sec.end()] + block + l[sec.end():]
        else:
            l2 = l.rstrip('\n') + '\n\n' + block
    write('llms.txt', l2)

for p in sorted(changed): print(p)
