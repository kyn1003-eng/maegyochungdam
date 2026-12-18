"""네이버 블로그 새 글 본문을 받아 'blogposts' 가지(branch)에 저장합니다 (GitHub Actions에서 실행).
홈페이지(main)에는 올라가지 않습니다. 예약 작업이 이 본문을 읽어 홈페이지 리포트를 씁니다.
사용: python3 sync/blogposts.py <저장 폴더>
- index.json: {logNo: {title, url, date, status}}  status = new(리포트 대기) / done(리포트 완료) / skip(리포트 안 만듦) / old(자동화 이전 글)
- <logNo>.txt: 본문 텍스트
"""
import json, os, re, sys, html, urllib.request
from email.utils import parsedate_to_datetime
import xml.etree.ElementTree as ET

BLOG = 'yn1003-'
RSS = 'https://rss.blog.naver.com/%s.xml' % BLOG
CUTOFF = '2026-12-18'  # 이날부터 올라온 글만 자동 리포트 대상
OUT = sys.argv[1]
UA = {'User-Agent': 'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/124 Mobile Safari/537.36'}

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read().decode('utf-8', 'replace')

def body_text(no):
    h = get('https://m.blog.naver.com/PostView.naver?blogId=%s&logNo=%s' % (BLOG, no))
    i = h.find('se-main-container')
    if i < 0: i = h.find('post_ct')
    if i < 0: return ''
    s = h[h.find('>', i) + 1:]
    for end in ('post_footer_contents', 'class="post_footer', 'id="post_footer', 'class="wrap_postdata'):
        j = s.find(end)
        if j > 0: s = s[:j]; break
    s = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', '', s)
    s = re.sub(r'(?i)<br\s*/?>|</p>|</li>|</tr>|</h\d>|</div>', '\n', s)
    s = re.sub(r'(?i)</td>|</th>', ' | ', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s).replace('\u200b', '').replace('\xa0', ' ')
    lines = [re.sub(r'[ \t]+', ' ', l).strip(' |') for l in s.split('\n')]
    out, prev = [], None
    for l in lines:
        if not l and not prev: continue
        out.append(l); prev = l
    return '\n'.join(out).strip()

def main():
    os.makedirs(OUT, exist_ok=True)
    ip = os.path.join(OUT, 'index.json')
    idx = json.load(open(ip, encoding='utf-8')) if os.path.exists(ip) else {}
    root = ET.fromstring(get(RSS).encode('utf-8'))
    changed = False
    for it in root.iter('item'):
        link = (it.findtext('link') or '').split('?')[0].strip()
        m = re.search(r'/(\d{6,})$', link)
        if not m: continue
        no = m.group(1)
        title = html.unescape((it.findtext('title') or '').strip())
        try: d = parsedate_to_datetime(it.findtext('pubDate') or '').strftime('%Y-%m-%d')
        except Exception: d = ''
        if no in idx:
            if idx[no].get('title') != title: idx[no]['title'] = title; changed = True
            continue
        e = {'title': title, 'url': 'https://blog.naver.com/%s/%s' % (BLOG, no), 'date': d}
        if d and d < CUTOFF:
            e['status'] = 'old'
        else:
            try:
                t = body_text(no)
            except Exception as ex:
                print('본문 못 받음', no, ex, file=sys.stderr); continue
            if len(t) < 200:
                print('본문이 너무 짧음, 다음에 다시', no, file=sys.stderr); continue
            open(os.path.join(OUT, no + '.txt'), 'w', encoding='utf-8').write(title + '\n' + e['url'] + '\n' + d + '\n\n' + t + '\n')
            e['status'] = 'new'
            print('새 글', no, title)
        idx[no] = e; changed = True
    if changed:
        json.dump(idx, open(ip, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('written')
    else:
        print('no change')

if __name__ == '__main__':
    main()
