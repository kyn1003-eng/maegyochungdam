"""네이버 블로그·유튜브 최신 글을 읽어 data/channels.json 으로 저장합니다 (GitHub Actions에서 실행)."""
import json, re, sys, urllib.request, html
from email.utils import parsedate_to_datetime
import xml.etree.ElementTree as ET

BLOG_RSS = 'https://rss.blog.naver.com/yn1003-.xml'
YT_RSS = 'https://www.youtube.com/feeds/videos.xml?channel_id=UCO542LmXn5EFLCnvHFq-dvA'
OUT = 'data/channels.json'
N = 4
# 홈페이지에 보이지 않게 할 영상 ID·블로그 주소 (거래 끝난 매물 등)
HIDE_YT = {'IGUsCW2vXiQ'}  # 힐스테이트푸르지오수원 27평 8억 5천 — 거래 완료(2026-12-12)
HIDE_BLOG = {'https://blog.naver.com/yn1003-/224512775720'}  # 같은 매물 블로그 글 — 거래 완료(2026-12-12)

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (maegyochungdam.com channel sync)'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def blog():
    root = ET.fromstring(get(BLOG_RSS))
    out = []
    for it in root.iter('item'):
        title = html.unescape((it.findtext('title') or '').strip())
        link = (it.findtext('link') or '').strip().split('?')[0]
        pub = it.findtext('pubDate') or ''
        try: d = parsedate_to_datetime(pub).strftime('%Y-%m-%d')
        except Exception: d = ''
        if title and link and link not in HIDE_BLOG:
            out.append({'title': title, 'url': link, 'date': d})
        if len(out) >= N: break
    return out

def youtube():
    ns = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015'}
    root = ET.fromstring(get(YT_RSS))
    out = []
    for e in root.findall('a:entry', ns):
        vid = e.findtext('yt:videoId', default='', namespaces=ns)
        title = (e.findtext('a:title', default='', namespaces=ns) or '').strip()
        link = e.find('a:link', ns)
        href = link.get('href') if link is not None else ''
        pub = (e.findtext('a:published', default='', namespaces=ns) or '')[:10]
        if vid and title and vid not in HIDE_YT:
            url = 'https://www.youtube.com/shorts/' + vid if '/shorts/' in href else 'https://www.youtube.com/watch?v=' + vid
            out.append({'title': title, 'id': vid, 'url': url, 'date': pub})
        if len(out) >= N: break
    return out

def main():
    try: old = json.load(open(OUT, encoding='utf-8'))
    except Exception: old = {}
    data = dict(old)
    data['youtube'] = [v for v in data.get('youtube', []) if v.get('id') not in HIDE_YT]
    data['blog'] = [v for v in data.get('blog', []) if v.get('url') not in HIDE_BLOG]
    for key, fn in (('blog', blog), ('youtube', youtube)):
        try:
            v = fn()
            if v: data[key] = v
            print(key, len(v))
        except Exception as ex:
            print(key, 'failed:', ex, file=sys.stderr)
    if data.get('blog') == old.get('blog') and data.get('youtube') == old.get('youtube'):
        print('no change'); return
    from datetime import datetime, timezone, timedelta
    data['updated'] = datetime.now(timezone(timedelta(hours=9))).strftime('%Y-%m-%d %H:%M')
    json.dump(data, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('written')

if __name__ == '__main__':
    main()
