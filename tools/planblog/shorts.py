#!/usr/bin/env python3
"""평면도 숏츠 만들기 (1080x1920, 약 22초, 배경음악).
사용: python3 tools/planblog/shorts.py <글.json> <출력폴더>
글.json의 첫 번째 표(방 크기)와 「구조에서 볼 점」 목록을 화면에 씀.
유튜브 가림 방지: 글자는 가로 70~930px, 세로 250~1500px 안에만 둔다.
출력: shorts.mp4, shorts.txt
"""
import json, sys, os, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make import NAMES, COL, SIZEPAGE

W, H = 1080, 1920
ORG = (232, 69, 28); DARK = (31, 41, 55)
BK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
BD = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
F = lambda s, b=True: ImageFont.truetype(BK if b else BD, s, index=1)
X0, X1, Y0, Y1 = 70, 930, 250, 1500
CX = (X0 + X1) // 2


def base():
    im = Image.new('RGB', (W, H), 'white'); g = ImageDraw.Draw(im)
    g.rectangle([0, 0, W - 1, H - 1], outline=ORG, width=22)
    return im, g


def ct(g, y, t, f, c):
    g.text((CX - g.textlength(t, font=f) / 2, y), t, font=f, fill=c)


def fit(g, t, mw, s, b=True):
    while g.textlength(t, font=F(s, b)) > mw: s -= 2
    return F(s, b)


def header(g, d):
    ct(g, Y0, '매교역청담부동산', F(44), DARK)
    g.rectangle([CX - 170, Y0 + 64, CX + 170, Y0 + 70], fill=ORG)
    t = f"{NAMES[d['ck']]} {d['py']} {d['type']}"
    ct(g, Y0 + 90, t, fit(g, t, X1 - X0, 64), COL[d['ck']])


def strip(x):
    import re
    return re.sub(r'<[^>]+>', '', x)


def main(src, out):
    d = json.load(open(src)); os.makedirs(out, exist_ok=True)
    nm = NAMES[d['ck']]; scenes = []
    rooms = next(b['rows'] for b in d['blocks'] if b['t'] == 'table')
    points = next(b['items'] for b in d['blocks'] if b['t'] == 'list')
    # 1 표지
    im, g = base()
    ct(g, Y0 + 40, '매교역청담부동산', F(48), DARK)
    g.rectangle([CX - 190, Y0 + 112, CX + 190, Y0 + 120], fill=ORG)
    ct(g, Y0 + 210, nm, fit(g, nm, X1 - X0, 110), COL[d['ck']])
    ct(g, Y0 + 400, f"{d['py']} {d['type']}", F(170), DARK)
    ct(g, Y0 + 640, '평면도', F(170), ORG)
    g.rounded_rectangle([X0 + 60, Y0 + 930, X1 - 60, Y0 + 1050], radius=60, fill=DARK)
    ct(g, Y0 + 950, '방 크기까지 한 번에', F(58), 'white')
    scenes.append((im, 3.5))
    # 2 평면도
    im, g = base(); header(g, d)
    pl = Image.open(os.path.join(ROOT, 'plan-il', d['ck'], f"{d['py']}_{d['type']}.jpg")).convert('RGB')
    pl = pl.crop((0, int(pl.height * .16), pl.width, int(pl.height * .90)))
    from PIL import ImageOps
    bb = ImageOps.invert(pl.convert('L')).point(lambda v: 255 if v > 40 else 0).getbbox()
    if bb: pl = pl.crop((max(0, bb[0] - 20), max(0, bb[1] - 20), min(pl.width, bb[2] + 20), min(pl.height, bb[3] + 20)))
    sc = min((X1 - X0 + 60) / pl.width, 1000 / pl.height); pl = pl.resize((int(pl.width * sc), int(pl.height * sc)), Image.LANCZOS)
    im.paste(pl, (CX - pl.width // 2, Y0 + 230 + (1000 - pl.height) // 2))
    ct(g, Y1 - 60, '그림 평면도 · 참고용', F(40, False), (90, 90, 90))
    scenes.append((im, 5))
    # 3 방 크기
    im, g = base(); header(g, d)
    ct(g, Y0 + 200, '방 크기 (가로 × 세로)', F(60), DARK)
    rows = [r for r in rooms if '×' in r[1] or '개' in r[1]][:6]
    rh = min(150, (Y1 - (Y0 + 320)) // max(1, len(rows)))
    y = Y0 + 320
    for a, b in rows:
        a = a.split(' (')[0]
        g.rounded_rectangle([X0, y, X1, y + rh - 18], radius=24, fill=(255, 244, 239), outline=ORG, width=3)
        fy = y + (rh - 18) / 2
        fa = fit(g, a, 330, 50); g.text((X0 + 30, fy), a, font=fa, fill=DARK, anchor='lm')
        fb = fit(g, b, 470, 56); g.text((X1 - 30, fy), b, font=fb, fill=ORG, anchor='rm')
        y += rh
    scenes.append((im, 5))
    # 4 구조 포인트
    im, g = base(); header(g, d)
    ct(g, Y0 + 200, '구조에서 볼 점', F(64), DARK)
    y = Y0 + 330
    for i, p in enumerate(points[:3]):
        lines = textwrap.wrap(strip(p), 15)
        g.ellipse([X0, y + 6, X0 + 64, y + 70], fill=ORG); g.text((X0 + 32, y + 38), str(i + 1), font=F(40), fill='white', anchor='mm')
        for ln in lines[:4]:
            g.text((X0 + 90, y), ln, font=F(50, False), fill=DARK); y += 70
        y += 50
    scenes.append((im, 5))
    # 5 마무리
    im, g = base()
    ct(g, Y0 + 60, '정확한 치수 평면도는', F(70), DARK)
    ct(g, Y0 + 160, '전화로 문의하세요', F(70), DARK)
    g.rounded_rectangle([X0 + 20, Y0 + 330, X1 - 20, Y0 + 490], radius=40, fill=ORG)
    ct(g, Y0 + 350, '010-8009-6252', F(96), 'white')
    ct(g, Y0 + 540, '사무실 031-222-6252', F(68), DARK)
    ct(g, Y0 + 720, '매교역청담부동산', F(80), ORG)
    ct(g, Y0 + 840, '대표 공인중개사 김양남', F(48, False), DARK)
    ct(g, Y0 + 920, '매교역푸르지오SK뷰 2번 게이트', F(48, False), DARK)
    ct(g, Y0 + 990, '횡단보도 앞', F(48, False), DARK)
    ct(g, Y0 + 1100, 'maegyochungdam.com', F(48), (90, 90, 90))
    scenes.append((im, 3.5))
    tmp = os.path.join(out, '_sc'); os.makedirs(tmp, exist_ok=True)
    lst = []
    for i, (im, dur) in enumerate(scenes):
        p = f'{tmp}/{i}.png'; im.save(p); lst.append(f"file '{p}'\nduration {dur}")
    lst.append(f"file '{tmp}/{len(scenes)-1}.png'")
    open(f'{tmp}/l.txt', 'w').write('\n'.join(lst))
    total = sum(s[1] for s in scenes)
    run = lambda a: subprocess.run(a, check=True, capture_output=True)
    run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-vf', 'fps=30,format=yuv420p',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', f'{tmp}/v.mp4'])
    run(['python3', os.path.join(ROOT, 'tools/music.py'), str(total), f'{tmp}/bgm.wav'])
    run(['ffmpeg', '-y', '-i', f'{tmp}/v.mp4', '-i', f'{tmp}/bgm.wav', '-filter:a',
         f'volume=0.19,afade=t=out:st={total-2}:d=2', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k',
         '-shortest', '-movflags', '+faststart', f'{out}/shorts.mp4'])
    sp = SIZEPAGE(d['type'])
    title = f"{nm} {d['py']} {d['type']} 평면도 | 방 크기 한 번에 #매교역아파트 #매교역청담부동산"
    desc = f"""{nm} {d['py']} {d['type']} 타입 평면도와 방 크기(가로×세로)를 정리했습니다.
그림 평면도는 참고용이며, 정확한 치수 평면도는 전화로 문의해 주세요.

같은 평형 4개 단지 평면도 비교: https://maegyochungdam.com/plans-{sp}.html
{nm} 전체 평면도·배치도: https://maegyochungdam.com/plans-{d['ck']}.html

🏠 상호: 매교역청담공인중개사사무소 (매교역청담부동산)
대표: 김양남 공인중개사
상담: 010-8009-6252
사무실: 031-222-6252
주소: 경기도 수원시 팔달구 세지로174번길 4, 1층
    매교역푸르지오SK뷰 2번 게이트 횡단보도 앞
    등록번호: 41115-2026-00008"""
    tags = ' '.join('#' + t for t in d['tags'][:8])
    kw = ','.join([nm, f'{nm} 평면도', f"{nm} {d['py']}", f"{d['type']} 평면도", '매교역 아파트', '매교역 평면도', '매교역청담부동산'])
    open(f'{out}/shorts.txt', 'w').write(f"① 제목\n{title}\n\n② 설명\n{desc}\n\n{tags}\n\n③ 태그\n{kw}\n")
    import shutil; shutil.rmtree(tmp, ignore_errors=True)
    print('ok', total)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
