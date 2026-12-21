"""매물 리포트 노출 관리
python3 sync/listingpages.py <저장소 폴더> [zb.json 경로(생략하면 저장소 data/zb.json)]
- data/listing-pages.json 에 등록된 매물 글을 data/zb.json(직방 광고 매물)과 비교한다.
- 같은 매물인지는 매물번호가 아니라 단지·동·거래유형·타입·방향·층으로 판단한다
  (층 표기가 숫자↔저/중/고로 바뀐 경우는 같은 매물로 본다).
- 직방에서 빠진 매물: 파일은 지우지 않고 노출만 내린다
  (검색 제외 noindex, 리포트 목록·sitemap.xml·llms.txt에서 빼고, 글 위에 '광고 종료' 안내).
- 다시 나타나면 노출을 되살린다. 단, "sold": true 로 표시한 매물(거래 완료)은 직방에 남아 있어도 계속 내린다.
- 가격이 바뀐 매물은 글을 고치지 않고 알려만 준다.
- 바뀐 파일 이름을 'CHANGED <파일>' 형식으로 출력한다.
"""
import json, re, sys, os
R=sys.argv[1]
def rd(p): return open(os.path.join(R,p),encoding='utf-8').read()
def wr(p,s):
    open(os.path.join(R,p),'w',encoding='utf-8').write(s); changed.add(p)
changed=set()
regp='data/listing-pages.json'
if not os.path.exists(os.path.join(R,regp)): print('등록된 매물 글 없음'); sys.exit()
reg=json.loads(rd(regp)); items=json.load(open(sys.argv[2] if len(sys.argv)>2 else os.path.join(R,'data/zb.json'),encoding='utf-8'))['items']
def fnum(f): m=re.match(r'(\d+)층',f or ''); return m.group(1) if m else None
def match(e):
    c=[i for i in items if i.get('key')==e['key'] and i.get('dong')==e['dong'] and i.get('deal')==e['deal']
       and str(i.get('type'))==str(e['type']) and i.get('dir')==e['dir']]
    a,b=fnum(e['floor']),[None]
    out=[]
    for i in c:
        x=fnum(i.get('floor'))
        if a and x: 
            if a==x: out.append(i)
        else:
            # 총층이 같으면 같은 매물 후보로 본다
            if (e['floor'].split('/')[-1]==(i.get('floor') or '').split('/')[-1]): out.append(i)
    return out
BANNER='<div class="rp-ended">광고가 끝난 매물입니다. 비슷한 매물은 010-8009-6252로 문의해 주세요.</div><style>.rp-video{display:none!important}</style>'
OLD_BANNER='<div class="rp-ended">광고가 끝난 매물입니다. 비슷한 매물은 010-8009-6252로 문의해 주세요.</div>'
report=[]
for e in reg:
    m=match(e); was=e['active']; now=bool(m) and not e.get('sold')
    if now and not any((i.get('price'),i.get('deposit'),i.get('rent'))==(e['price'],e['deposit'],e['rent']) for i in m):
        i=m[0]; report.append(f"가격 바뀜: {e['title'][:30]}… 직방 {i.get('price') or i.get('deposit')}/{i.get('rent')} (글은 {e['price'] or e['deposit']}/{e['rent']})")
    e['active']=now
    p=e['file']; s=rd(p); s0=s
    if now:
        s=s.replace('<meta name="robots" content="noindex, follow"/>','<meta name="robots" content="index, follow"/>').replace(BANNER,'')
    else:
        s=s.replace('<meta name="robots" content="index, follow"/>','<meta name="robots" content="noindex, follow"/>')
        if BANNER not in s: s=s.replace('<!--LISTING-STATUS-->','<!--LISTING-STATUS-->'+BANNER)
    if s!=s0: wr(p,s)
    if was!=now: report.append(('노출 되살림: ' if now else '노출 내림(직방에서 빠짐, 글의 영상도 숨김 — 유튜브 숏츠 비공개·블로그 처리 필요): ')+e['title'])
act=[e for e in reg if e['active']]; act.sort(key=lambda e:e['date'],reverse=True)
def ko(d): y,m,dd=d.split('-'); return f'{int(y)}년 {int(m)}월 {int(dd)}일'
# 리포트 목록
s=rd('report/index.html'); s0=s
sec=('<h2 id="listing">추천 매물</h2><ul class="rp-list">'+''.join(f'<li><a class="t" href="{e["file"].split("/")[-1]}">{e["title"]}</a><p>{ko(e["date"])} · {e["summary"]}</p></li>' for e in act)+'</ul>') if act else ''
if '<!--LISTINGS-->' in s: s=re.sub(r'<!--LISTINGS-->.*?<!--/LISTINGS-->','<!--LISTINGS-->'+sec+'<!--/LISTINGS-->',s,flags=re.S)
else:
    i=s.find('<h2 id=')
    s=s[:i]+'<!--LISTINGS-->'+sec+'<!--/LISTINGS-->\n'+s[i:]
chip='<a href="#listing">추천 매물</a>'
if act and chip not in s: s=s.replace('<div class="rp-filter">','<div class="rp-filter">'+chip,1)
if not act: s=s.replace(chip,'')
# CollectionPage hasPart
m=re.search(r'("@type":"CollectionPage".*?"hasPart":)(\[.*?\])(\}</script>)',s,re.S)
if m:
    parts=[x for x in json.loads(m.group(2)) if not x['url'].startswith('https://maegyochungdam.com/report/listing-')]
    parts=[{"@type":"Article","headline":e['title'],"url":'https://maegyochungdam.com/'+e['file'],"datePublished":e['date']} for e in act]+parts
    s=s[:m.start(2)]+json.dumps(parts,ensure_ascii=False,separators=(',',':'))+s[m.end(2):]
if s!=s0: wr('report/index.html',s)
# sitemap
s=rd('sitemap.xml'); s0=s
s=re.sub(r'\s*<url><loc>https://maegyochungdam.com/report/listing-[^<]*</loc>.*?</url>','',s)
add=''.join(f'\n  <url><loc>https://maegyochungdam.com/{e["file"]}</loc><lastmod>{e["date"]}</lastmod></url>' for e in act)
s=s.replace('\n  <url><loc>https://maegyochungdam.com/report/</loc>',add+'\n  <url><loc>https://maegyochungdam.com/report/</loc>',1) if add else s
if s!=s0: wr('sitemap.xml',s)
# llms.txt
s=rd('llms.txt'); s0=s
s=re.sub(r'\n- \[[^\]]*\]\(https://maegyochungdam.com/report/listing-[^)]*\)[^\n]*','',s)
add=''.join(f'\n- [{e["title"]}](https://maegyochungdam.com/{e["file"]}): {e["summary"]}' for e in act)
key='\n- [청담 부동산 리포트 목록](https://maegyochungdam.com/report/)'
if add and key in s: s=s.replace(key,key+add,1)
if s!=s0: wr('llms.txt',s)
# 매물 정보 구조화 데이터(RealEstateListing): 등록 정보로 매번 다시 써서 새 글·가격·노출 변경을 맞춘다
CX={'skview':('매교역푸르지오SK뷰','수원시 팔달구'),'hillstate':('힐스테이트푸르지오수원','수원시 팔달구'),
    'ipark-xi':('수원센트럴아이파크자이','수원시 팔달구'),'palucid':('매교역팰루시드','수원시 권선구')}
for e in reg:
    if not os.path.exists(os.path.join(R,e['file'])): continue
    s=rd(e['file']); s0=s
    s=re.sub(r'<script type="application/ld\+json">\{"@context":"https://schema.org","@type":"RealEstateListing".*?</script>','',s)
    name,loc=CX.get(e['key'],(e['title'].split()[0],'수원시'))
    m=re.search(r'전용 ([\d.]+)㎡',e['summary']); rm=re.search(r'방 (\d+)개',e['summary']); bt=re.search(r'욕실 (\d+)개',e['summary'])
    apt={"@type":"Apartment","name":f"{name} {e['dong']}","floorLevel":e['floor'],"address":{"@type":"PostalAddress","addressLocality":loc,"addressRegion":"경기도","addressCountry":"KR"}}
    if m: apt["floorSize"]={"@type":"QuantitativeValue","value":float(m.group(1)),"unitCode":"MTK"}
    if rm: apt["numberOfRooms"]=int(rm.group(1))
    if bt: apt["numberOfBathroomsTotal"]=int(bt.group(1))
    av="https://schema.org/InStock" if e.get('active') and not e.get('sold') else "https://schema.org/SoldOut"
    if e['deal']=='매매':
        of={"@type":"Offer","name":"매매","price":e['price']*10000,"priceCurrency":"KRW","availability":av,"offeredBy":{"@id":"https://maegyochungdam.com/#agent"}}
    else:
        of={"@type":"Offer","name":e['deal'],"price":(e['deposit'] or e['price'])*10000,"priceCurrency":"KRW","availability":av,"offeredBy":{"@id":"https://maegyochungdam.com/#agent"},"description":"보증금"}
        if e['deal']=='월세' and e.get('rent'):
            of["priceSpecification"]=[{"@type":"UnitPriceSpecification","name":"월세","price":e['rent']*10000,"priceCurrency":"KRW","unitText":"MONTH"}]
    d={"@context":"https://schema.org","@type":"RealEstateListing","name":e['title'],"description":e['summary'],"url":"https://maegyochungdam.com/"+e['file'],
       "datePosted":e['date'],"about":apt,"offers":of,"provider":{"@id":"https://maegyochungdam.com/#agent"}}
    blk='<script type="application/ld+json">'+json.dumps(d,ensure_ascii=False,separators=(',',':'))+'</script>'
    i=s.find('<style>')
    if i<0: continue
    s=s[:i]+blk+s[i:]
    if s!=s0: wr(e['file'],s)
new=json.dumps(reg,ensure_ascii=False,indent=1)
if new!=rd(regp): wr(regp,new)
print(f'매물 글 {len(reg)}건 중 노출 {len(act)}건')
for r in report: print(r)
for c in sorted(changed): print('CHANGED',c)
