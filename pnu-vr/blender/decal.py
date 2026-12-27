"""데칼 그림판 12장(512x512): 책등, 화면, 포스터, 상품, 판서, 자판기, 기기 패널, 그림, 방 이름, 숫자, 안내판, 잡동사니."""
from common import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math
FD = '/usr/share/fonts/truetype/nanum/'; TEX = f'{WORK}/tex'; N = 1024
F = lambda s, b=True: ImageFont.truetype(FD + ('NanumSquareB.ttf' if b else 'NanumSquareR.ttf'), int(s))
L = lambda *c_: tuple(int(255 * min(1, x) ** .5) for x in c_)             # 선형 -> 저장(제곱근)
def new(bg=(255, 255, 255)): im = Image.new('RGB', (N, N), bg); return im, ImageDraw.Draw(im)
def tx(dr, xy, s, f, col, anchor='mm'): dr.text(xy, s, font=f, fill=col, anchor=anchor)
def fit(s, w, sz, b=True):
    f = F(sz, b)
    while f.getlength(s) > w and sz > 6: sz *= .93; f = F(sz, b)
    return f
SUBJ = ['미적분학','일반물리학','유기화학','열역학','자료구조','한국사','헌법학원론','회계원리','통계학개론','재료역학','선형대수','국어학개론','영미문학','철학의 이해','경영전략','회로이론','생화학','운영체제','사회학개론','동양미술사','도시계획','해양학','교육심리','행정법','인공지능','유체역학','조선공학','부산학','독일어문법','물리화학']
def books():
    im, dr = new((28, 26, 24)); r = random.Random(1); pal = [(.35,.05,.05),(.06,.12,.30),(.08,.22,.12),(.55,.45,.25),(.62,.60,.55),(.10,.10,.11),(.30,.16,.07),(.50,.22,.05),(.12,.28,.34),(.24,.07,.20),(.70,.68,.62),(.42,.40,.10)]
    for row in range(4):
        x = 0; y0 = row * 256
        while x < N:
            w = r.choice((15, 18, 22, 26, 32, 40)); h = r.randint(190, 246); c = r.choice(pal); k = r.uniform(.7, 1.25); c = tuple(v * k for v in c); same = r.choice((1, 1, 1, 2, 4))
            for q in range(same):
                if x >= N: break
                dr.rectangle((x, y0 + 252 - h, x + w - 2, y0 + 252), fill=L(*c)); dr.line((x + 1, y0 + 252 - h, x + 1, y0 + 252), fill=L(*(v * 1.5 + .03 for v in c))); lum = sum(c) / 3; tc = L(.85, .80, .65) if lum < .3 else L(.05, .05, .06); dr.rectangle((x, y0 + 252 - h + 14, x + w - 2, y0 + 252 - h + 18), fill=tc) if r.random() < .5 else None
                if w >= 18:
                    t = Image.new('L', (int(h * .62), w), 0); td = ImageDraw.Draw(t); s = r.choice(SUBJ) + r.choice(['', ' Ⅰ', ' Ⅱ', ' 제3판', '']); td.text((4, w // 2), s, font=F(w * .55), fill=235, anchor='lm'); t = t.rotate(-90, expand=True); im.paste(Image.new('RGB', t.size, tc), (x, y0 + 252 - h + 26), t)
                dr.rectangle((x + 1, y0 + 226, x + w - 3, y0 + 240), fill=L(.75, .74, .70)) if r.random() < .7 else None; x += w
    return im
def screens():
    im, dr = new((0, 0, 0)); S = 256
    def at(i): return i % 4 * S, i // 4 * S
    x, y = at(0); dr.rectangle((x, y, x + S, y + S), fill=L(.75, .80, .88)); dr.rectangle((x, y, x + S, y + 56), fill=L(.0, .10, .34)); tx(dr, (x + 128, y + 28), '제3장  벡터와 행렬', F(22), (255, 255, 255)); [tx(dr, (x + 20, y + 84 + k * 32), s, F(15, False), (25, 30, 45), 'lm') for k, s in enumerate(('• 벡터의 정의와 연산', '• 내적과 외적의 기하학적 의미', '• 선형변환과 행렬 표현', '• 고유값, 고유벡터'))]; dr.line((x + 170, y + 230, x + 170, y + 170), fill=(200, 40, 30), width=3); dr.line((x + 170, y + 230, x + 235, y + 205), fill=(30, 60, 180), width=3)
    x, y = at(1); dr.rectangle((x, y, x + S, y + S), fill=L(.02, .09, .28)); tx(dr, (x + 128, y + 110), '부산대학교', F(34), (255, 255, 255)); tx(dr, (x + 128, y + 150), 'PUSAN NATIONAL UNIVERSITY', F(12, False), (190, 210, 240)); dr.rectangle((x, y + 238, x + S, y + S), fill=(20, 22, 28))
    x, y = at(2); dr.rectangle((x, y, x + S, y + S), fill=(245, 246, 248)); dr.rectangle((x, y, x + S, y + 18), fill=(0, 90, 60)); [dr.rectangle((x, y + 18 + k * 14, x + S, y + 19 + k * 14), fill=(214, 217, 222)) for k in range(17)]; [dr.rectangle((x + k * 36, y + 18, x + k * 36 + 1, y + S), fill=(214, 217, 222)) for k in range(8)]; r = random.Random(3); [dr.text((x + 4 + c * 36, y + 21 + k * 14), str(r.randint(10, 9999)), font=F(9, False), fill=(40, 40, 50)) for k in range(14) for c in range(6)]
    x, y = at(3); dr.rectangle((x, y, x + S, y + S), fill=L(.02, .16, .40)); tx(dr, (x + 128, y + 60), '오늘의 안내', F(30), (255, 255, 255)); [tx(dr, (x + 128, y + 112 + k * 34), s, F(18, False), (225, 235, 255)) for k, s in enumerate(('도서관 09:00 - 22:00', '학생식당 11:00 - 14:00', '셔틀버스 정상 운행', '금정산 방면 도보 10분'))]
    x, y = at(4); dr.rectangle((x, y, x + S, y + S), fill=(30, 31, 36)); r = random.Random(9); cs = [(210, 140, 90), (120, 190, 230), (170, 210, 130), (200, 200, 205), (190, 130, 220)]
    for k in range(20):
        q = x + 22 + r.choice((0, 0, 14, 28)); 
        for _ in range(r.randint(2, 5)): w = r.randint(12, 46); dr.rectangle((q, y + 10 + k * 12, q + w, y + 15 + k * 12), fill=r.choice(cs)); q += w + 5
    x, y = at(5); [dr.line((x, y + k, x + S, y + k), fill=L(.02 + .10 * k / S, .06 + .20 * k / S, .20 + .35 * k / S)) for k in range(S)]; dr.polygon([(x, y + 190), (x + 70, y + 120), (x + 120, y + 165), (x + 180, y + 100), (x + 256, y + 180), (x + 256, y + 236), (x, y + 236)], fill=(20, 45, 70)); dr.rectangle((x, y + 238, x + S, y + S), fill=(24, 26, 34)); [dr.rectangle((x + 8 + (k % 2) * 30, y + 12 + (k // 2) * 34, x + 26 + (k % 2) * 30, y + 30 + (k // 2) * 34), fill=[(240, 180, 60), (90, 170, 240), (230, 90, 90), (120, 200, 120)][k % 4]) for k in range(8)]
    x, y = at(6); dr.rectangle((x, y, x + S, y + S), fill=(12, 16, 22)); dr.ellipse((x + 40, y + 60, x + 216, y + 200), outline=(80, 220, 140), width=9); tx(dr, (x + 128, y + 118), '8.4', F(46), (255, 255, 255)); tx(dr, (x + 128, y + 158), 'km/h', F(18, False), (160, 200, 230))
    x, y = at(7); dr.rectangle((x, y, x + S, y + S), fill=(238, 240, 244)); [dr.rounded_rectangle((x + 10 + (k % 4) * 60, y + 14 + (k // 4) * 58, x + 62 + (k % 4) * 60, y + 64 + (k // 4) * 58), 6, fill=[(250, 200, 120), (150, 200, 240), (180, 225, 170), (245, 170, 170)][(k * 3) % 4]) for k in range(16)]
    x, y = at(8); dr.rectangle((x, y, x + S, y + S), fill=(250, 250, 250)); dr.rectangle((x, y, x + S, y + 26), fill=(0, 60, 130)); tx(dr, (x + 128, y + 13), '도서 검색', F(15), (255, 255, 255)); dr.rounded_rectangle((x + 30, y + 60, x + 226, y + 86), 8, outline=(0, 60, 130), width=2); [dr.rectangle((x + 30, y + 104 + k * 24, x + 60 + r.randint(60, 160), y + 112 + k * 24), fill=(150, 156, 166)) for k in range(6)]
    return im
def posters():
    im, dr = new(); S = 256; r = random.Random(12)
    P = [('신입 부원 모집', '중앙동아리 연합회', (.70,.12,.08), (.95,.85,.6)), ('2학기 수강신청 안내', '학사과', (.03,.16,.42), (.9,.93,.97)), ('부산대 대동제', '넉넉한터 특설무대', (.28,.06,.42), (1.,.8,.3)), ('취업박람회', '경암체육관', (.02,.30,.34), (.95,.95,.9)), ('교환학생 설명회', '국제교류본부', (.05,.35,.62), (1,1,1)), ('논문 작성법 특강', '중앙도서관', (.12,.12,.14), (.9,.8,.5)), ('정기 연주회', '음악관 콘서트홀', (.08,.04,.10), (.9,.6,.4)), ('졸업 작품전', '미술관 전시실', (.90,.88,.80), (.15,.12,.1)), ('헌혈 캠페인', '학생회관 앞', (.75,.05,.07), (1,1,1)), ('실험실 안전수칙', '연구실안전관리센터', (.95,.75,.05), (.05,.05,.05)), ('축구 리그전', '대운동장', (.03,.32,.10), (1,1,.9)), ('스터디원 구합니다', '토익 / 매주 화목', (.95,.95,.92), (.1,.1,.1)), ('금정산 산행 모임', '토요일 오전 9시', (.10,.26,.12), (.95,.93,.8)), ('분실물 안내', '학생과', (.92,.92,.95), (.1,.1,.2)), ('장학금 신청 기간', '학생과', (.0,.22,.18), (.95,.95,.8)), ('독서 토론회', '새벽벌도서관', (.45,.22,.08), (1,.95,.85))]
    for i, (a, b, bg, fg) in enumerate(P):
        x, y = i % 4 * S, i // 4 * S; dr.rectangle((x, y, x + S, y + S), fill=L(*bg)); q = L(*fg); k = i % 4; m = tuple(v * .5 + w * .5 for v, w in zip(bg, fg))
        if k == 0: dr.ellipse((x + 60, y + 96, x + 196, y + 232), fill=L(*m)); dr.polygon([(x + 128, y + 116), (x + 178, y + 206), (x + 78, y + 206)], fill=q)
        elif k == 1: [dr.rectangle((x + 24, y + 108 + j * 22, x + 24 + r.randint(110, 205), y + 116 + j * 22), fill=L(*m)) for j in range(6)]
        elif k == 2: [dr.line((x + 128, y + 170, x + 128 + 150 * math.cos(t), y + 170 + 150 * math.sin(t)), fill=L(*m), width=5) for t in [j * math.pi / 9 for j in range(18)]]; dr.ellipse((x + 92, y + 134, x + 164, y + 206), fill=q)
        else: [dr.rectangle((x + 30 + j * 26, y + 220 - r.randint(30, 105), x + 48 + j * 26, y + 220), fill=L(*m)) for j in range(8)]
        dr.rectangle((x, y + 20, x + S, y + 78), fill=L(*bg)); tx(dr, (x + 128, y + 50), a, fit(a, 226, 33), q); dr.rectangle((x, y + 226, x + S, y + S), fill=L(*bg)); tx(dr, (x + 128, y + 239), b, fit(b, 220, 18, False), q)
    return im
def goods():
    im, dr = new((40, 38, 36)); r = random.Random(4); cs = [(.75,.06,.05),(.95,.65,.05),(.05,.30,.60),(.10,.45,.15),(.9,.9,.88),(.55,.12,.40),(.95,.40,.08),(.35,.20,.10),(.05,.55,.55)]
    for row in range(4):
        x = 0; y = row * 256
        while x < N:
            k = r.choice(('bag', 'can', 'box', 'btl')); c = r.choice(cs); c2 = r.choice(cs); w = dict(bag=74, can=34, box=56, btl=36)[k]
            for q in range(r.randint(2, 4)):
                if x + w > N: x = N; break
                h = dict(bag=200, can=150, box=170, btl=225)[k]; a, b = x + 2, x + w - 2; t = y + 254 - h
                if k == 'can': [dr.rectangle((a, t + j * (h // 2 + 3), b, t + j * (h // 2 + 3) + h // 2), fill=L(*c)) for j in (0, 1)]; [dr.rectangle((a, t + j * (h // 2 + 3), b, t + j * (h // 2 + 3) + 5), fill=(190, 192, 196)) for j in (0, 1)]; [dr.ellipse((a + 6, t + 24 + j * (h // 2 + 3), b - 6, t + 46 + j * (h // 2 + 3)), fill=L(*c2)) for j in (0, 1)]
                elif k == 'btl': dr.rounded_rectangle((a, t + 50, b, y + 254), 5, fill=L(*(v * .6 + .1 for v in c))); dr.rectangle(((a + b) // 2 - 7, t + 14, (a + b) // 2 + 7, t + 52), fill=L(*(v * .6 + .1 for v in c))); dr.rectangle(((a + b) // 2 - 8, t, (a + b) // 2 + 8, t + 15), fill=L(*c2)); dr.rectangle((a, t + 100, b, t + 160), fill=L(*c2))
                else: dr.rounded_rectangle((a, t, b, y + 254), 7 if k == 'bag' else 1, fill=L(*c)); dr.ellipse((a + 8, t + h * .42, b - 8, t + h * .8), fill=L(*c2)); dr.rectangle((a + 6, t + h * .14, b - 6, t + h * .30), fill=L(.95, .93, .88)); tx(dr, ((a + b) / 2, t + h * .22), ['맛있는', '바삭', '달콤', '진한'][r.randrange(4)], F(13), L(.1, .05, .05))
                x += w
        dr.rectangle((0, y + 250, N, y + 256), fill=(225, 225, 225))
    return im
def wboard():
    """위 절반: 화이트보드 / 아래 절반: 칠판"""
    im, dr = new((236, 238, 238)); dr.rectangle((0, 512, N, N), fill=L(.026, .070, .045)); r = random.Random(8); f = lambda s: ImageFont.truetype(FD + 'NanumPen.ttf', s) if os.path.exists(FD + 'NanumPen.ttf') else F(s * .7, False)
    for y0, cs in ((0, [(25, 45, 130), (30, 30, 34), (170, 30, 35)]), (512, [(225, 228, 220), (236, 214, 120), (232, 170, 150)])):
        S = [(60, 70, '∫ f(x) dx = F(b) - F(a)', 52, 0), (60, 150, 'y = Ax + b ,   A ∈ R^(n x n)', 40, 1), (90, 230, '1) det(A - λI) = 0', 40, 1), (90, 300, '2) λ1 = 3 ,  λ2 = -1', 40, 2), (60, 400, '과제: p.142  3, 5, 8번  (금요일까지)', 40, 0), (600, 440, '중간고사 10/21', 38, 2)]
        [dr.text((x, y0 + y), s, font=f(z), fill=cs[c]) for x, y, s, z, c in S]; dr.line((640, y0 + 330, 960, y0 + 330), fill=cs[1], width=4); dr.line((680, y0 + 360, 680, y0 + 80), fill=cs[1], width=4); P = [(690 + t, y0 + 330 - 190 * math.exp(-((t - 130) / 62.) ** 2)) for t in range(0, 260, 6)]; dr.line(P, fill=cs[2 if y0 else 0], width=5); [dr.line((740 + k * 22, y0 + 328, 740 + k * 22, y0 + 330 - 190 * math.exp(-((50 + k * 22 - 130) / 62.) ** 2)), fill=cs[2], width=2) for k in range(8)]
        for _ in range(26): x, y = r.randint(0, N), y0 + r.randint(30, 480); w = r.randint(60, 240); o = Image.new('L', (N, N), 0); ImageDraw.Draw(o).line((x, y, x + w, y + r.randint(-20, 20)), fill=22, width=r.randint(16, 46)); o = o.filter(ImageFilter.GaussianBlur(7)); im.paste(Image.new('RGB', (N, N), (205, 210, 214) if not y0 else L(.10, .15, .12)), (0, 0), o)
        dr = ImageDraw.Draw(im)
    return im
def vend():
    im, dr = new((200, 30, 30)); r = random.Random(6)
    for k, (bg, ti) in enumerate((((.62,.04,.04), '시원한 음료'), ((.90,.90,.90), '커피 · 스낵'))):
        x = k * 512; dr.rectangle((x, 0, x + 512, N), fill=L(*bg)); tx(dr, (x + 200, 46), ti, F(44), (255, 255, 255) if k == 0 else (90, 40, 20)); dr.rounded_rectangle((x + 22, 88, x + 388, 760), 8, fill=(235, 242, 250))
        for row in range(5):
            y = 100 + row * 132; dr.rectangle((x + 26, y + 104, x + 384, y + 122), fill=(120, 124, 130))
            for i in range(8): c = [(.8,.05,.05),(.05,.35,.7),(.95,.55,.05),(.1,.5,.2),(.4,.2,.1),(.9,.9,.85)][r.randrange(6)]; a = x + 34 + i * 44; dr.rounded_rectangle((a, y + 8, a + 34, y + 100), 6, fill=L(*c)); dr.rectangle((a, y + 40, a + 34, y + 66), fill=L(*(min(1, v + .35) for v in c))); dr.rectangle((a + 4, y + 108, a + 30, y + 118), fill=(60, 220, 110) if r.random() < .8 else (220, 60, 50))
        dr.rounded_rectangle((x + 404, 300, x + 494, 560), 6, fill=(30, 32, 36)); dr.rectangle((x + 416, 318, x + 482, 360), fill=(40, 180, 200)); dr.rectangle((x + 424, 390, x + 474, 398), fill=(150, 150, 155)); dr.rectangle((x + 430, 430, x + 468, 490), fill=(90, 92, 98)); dr.rounded_rectangle((x + 60, 810, x + 360, 940), 8, fill=(26, 27, 30)); dr.rectangle((x + 72, 822, x + 348, 860), fill=(52, 54, 60))
    return im
def app():
    im, dr = new((20, 20, 22)); S = 256; r = random.Random(2); at = lambda i: (i % 4 * S, i // 4 * S)
    # 0 오실로스코프 1 전원장치 2 계측기 3 스위치판 4~7 서버 8,9 배전반 / 10,11 세탁기는 0,1 왼쪽아래 별도
    x, y = at(0); dr.rectangle((x, y, x + S, y + S), fill=(206, 208, 206)); dr.rectangle((x + 12, y + 26, x + 160, y + 200), fill=(6, 18, 14)); [dr.line((x + 12 + k * 18, y + 26, x + 12 + k * 18, y + 200), fill=(20, 60, 44)) for k in range(9)]; [dr.line((x + 12, y + 26 + k * 22, x + 160, y + 26 + k * 22), fill=(20, 60, 44)) for k in range(8)]; dr.line([(x + 12 + t, y + 90 + 34 * math.sin(t * .11)) for t in range(0, 148, 2)], fill=(250, 230, 60), width=4); dr.line([(x + 12 + t, y + 150 + (18 if (t // 24) % 2 else -18)) for t in range(0, 148, 2)], fill=(60, 220, 240), width=3); [dr.ellipse((x + 176 + (k % 2) * 36, y + 30 + (k // 2) * 40, x + 204 + (k % 2) * 36, y + 58 + (k // 2) * 40), fill=(70, 72, 76)) for k in range(8)]; [dr.ellipse((x + 20 + k * 36, y + 212, x + 42 + k * 36, y + 234), fill=(40, 40, 42)) for k in range(4)]
    x, y = at(1); dr.rectangle((x, y, x + S, y + S), fill=(60, 64, 70)); [(dr.rectangle((x + 16 + k * 118, y + 24, x + 122 + k * 118, y + 92), fill=(20, 4, 4)), tx(dr, (x + 69 + k * 118, y + 58), ['12.05', '0.482'][k], F(36), (255, 60, 40)), dr.ellipse((x + 44 + k * 118, y + 112, x + 94 + k * 118, y + 162), fill=(20, 20, 22)), dr.ellipse((x + 30 + k * 118, y + 192, x + 56 + k * 118, y + 218), fill=(190, 30, 30)), dr.ellipse((x + 80 + k * 118, y + 192, x + 106 + k * 118, y + 218), fill=(10, 10, 12))) for k in (0, 1)]
    x, y = at(2); dr.rectangle((x, y, x + S, y + S), fill=(214, 210, 198)); dr.rectangle((x + 14, y + 40, x + 150, y + 110), fill=(12, 34, 30)); tx(dr, (x + 82, y + 75), '1.0000 kΩ', F(24), (120, 250, 210)); [dr.rounded_rectangle((x + 16 + (k % 6) * 24, y + 134 + (k // 6) * 30, x + 34 + (k % 6) * 24, y + 154 + (k // 6) * 30), 3, fill=(110, 112, 116)) for k in range(18)]; [dr.ellipse((x + 180 + (k % 2) * 34, y + 60 + (k // 2) * 50, x + 204 + (k % 2) * 34, y + 84 + (k // 2) * 50), fill=(170, 30, 30) if k % 2 else (24, 24, 26)) for k in range(6)]
    x, y = at(3); dr.rectangle((x, y, x + S, y + S), fill=(196, 198, 200)); [dr.rounded_rectangle((x + 16 + (k % 6) * 38, y + 20 + (k // 6) * 44, x + 46 + (k % 6) * 38, y + 54 + (k // 6) * 44), 4, fill=[(70, 74, 80), (40, 150, 70), (200, 50, 40), (230, 180, 40)][r.choice((0, 0, 0, 1, 2, 3))]) for k in range(30)]
    for i in range(4, 8):
        x, y = at(i); dr.rectangle((x, y, x + S, y + S), fill=(24, 25, 28)); dr.rectangle((x + 3, y + 6, x + S - 3, y + S - 6), fill=(38, 40, 44))
        if i == 4: [dr.rectangle((x + 14 + k * 28, y + 30, x + 38 + k * 28, y + 226), fill=(58, 60, 66)) for k in range(8)]; [dr.ellipse((x + 20 + k * 28, y + 206, x + 30 + k * 28, y + 216), fill=(70, 230, 120)) for k in range(8)]
        elif i == 5: [dr.rectangle((x + 12 + k * 19, y + 60 + j * 70, x + 26 + k * 19, y + 104 + j * 70), fill=(12, 12, 14)) for k in range(12) for j in (0, 1)]; [dr.rectangle((x + 14 + k * 19, y + 46 + j * 128, x + 24 + k * 19, y + 54 + j * 128), fill=(60, 220, 90) if r.random() < .7 else (240, 170, 50)) for k in range(12) for j in (0, 1)]
        elif i == 6: [dr.ellipse((x + 16 + k * 10, y + 40 + j * 12, x + 22 + k * 10, y + 46 + j * 12), fill=(14, 14, 16)) for k in range(22) for j in range(14)]; dr.ellipse((x + 226, y + 210, x + 240, y + 224), fill=(80, 150, 255))
        else: dr.rectangle((x + 20, y + 40, x + 120, y + 120), fill=(8, 30, 60)); tx(dr, (x + 70, y + 80), '23.4℃', F(24), (140, 210, 255)); [dr.rectangle((x + 136, y + 40 + j * 24, x + 240, y + 54 + j * 24), fill=(16, 16, 18)) for j in range(8)]
    for i in (8, 9): x, y = at(i); dr.rectangle((x, y, x + S, y + S), fill=(210, 206, 190)); [(dr.ellipse((x + 20 + k * 78, y + 20, x + 80 + k * 78, y + 80), fill=(245, 245, 240)), dr.line((x + 50 + k * 78, y + 66, x + 50 + k * 78 + (12 if k % 2 else -14), y + 34), fill=(200, 30, 30), width=3)) for k in range(3)]; [dr.ellipse((x + 24 + k * 38, y + 104, x + 48 + k * 38, y + 128), fill=[(220, 40, 30), (50, 190, 80), (240, 190, 40)][k % 3]) for k in range(6)]; [dr.rectangle((x + 26 + k * 54, y + 156, x + 62 + k * 54, y + 226), fill=(50, 52, 56)) for k in range(4)]
    for k in (0, 1):                                      # 세탁기/건조기: uv (k*.25, 0)~(k*.25+.25,.25)
        x, y = k * 256, 768; dr.rectangle((x, y, x + S, y + S), fill=(232, 234, 236)); dr.rectangle((x + 10, y + 8, x + 246, y + 48), fill=(206, 208, 212)); dr.ellipse((x + 196, y + 12, x + 228, y + 44), fill=(120, 124, 130)); dr.rectangle((x + 100, y + 14, x + 170, y + 40), fill=(20, 40, 60)); dr.ellipse((x + 48, y + 66, x + 208, y + 226), fill=(150, 154, 160)); dr.ellipse((x + 62, y + 80, x + 194, y + 212), fill=(34, 38, 44)); dr.ellipse((x + 82, y + 96, x + 150, y + 150), fill=(70, 78, 88)); tx(dr, (x + 54, y + 28), ['세탁', '건조'][k], F(20), (40, 60, 110))
    return im
def paints():
    r = np.random.RandomState(5); im = Image.new('RGB', (N, N)); S = 256; gy, gx = np.mgrid[0:S, 0:S] / S
    for i in range(16):
        A = np.ones((S, S, 3)) * .8; k = i % 8
        if k in (0, 4):                                   # 풍경
            sky = np.stack([.45 + .35 * gy, .62 + .2 * gy, .85 - .1 * gy], -1); A = sky; h = [.45, .55, .68]; cc = [(.35,.45,.60), (.18,.34,.24), (.30,.42,.14)] if k == 0 else [(.55,.35,.40), (.35,.18,.20), (.60,.45,.12)]
            for q in range(3): ln = h[q] + .09 * np.sin(gx * (5 + q * 3) + r.rand() * 6) + .04 * np.sin(gx * 23 + r.rand() * 6); A = np.where((gy > ln)[..., None], np.array(cc[q]) * (.8 + .4 * r.rand(S, S, 1)), A)
        elif k in (1, 5):                                 # 정물
            A = np.ones((S, S, 3)) * [(.40,.30,.22), (.25,.30,.35)][k // 5]; A[gy > .62] = (.62, .52, .38)
            for _ in range(5): x, y, q = r.uniform(.2, .8), r.uniform(.5, .72), r.uniform(.07, .15); m = ((gx - x) ** 2 + (gy - y) ** 2) < q * q; sh = np.clip(1.1 - ((gx - x + q * .3) ** 2 + (gy - y + q * .3) ** 2) / q / q * .7, .2, 1.2); A[m] = (np.array([(.75,.18,.08), (.85,.6,.1), (.35,.5,.12), (.5,.1,.25)][r.randint(4)]) * sh[..., None])[m]
        elif k in (2, 6):                                 # 추상
            for _ in range(26): x, y, w, h_ = r.uniform(-.1, 1), r.uniform(-.1, 1), r.uniform(.05, .5), r.uniform(.05, .5); m = (gx > x) & (gx < x + w) & (gy > y) & (gy < y + h_); A[m] = A[m] * .25 + .75 * np.array([(.8,.2,.1), (.1,.25,.55), (.9,.75,.2), (.08,.08,.1), (.9,.88,.8), (.2,.5,.45)][r.randint(6)])
        else:                                              # 소묘
            A *= .95; e = np.hypot((gx - .5) / .22, (gy - .45) / .30); A *= (1 - .55 * np.clip(1.1 - e, 0, 1) * np.clip(gx * 2 - .2, 0, 1))[..., None]; A *= (1 - .7 * np.exp(-((e - 1) * 22) ** 2))[..., None]; m = (gy > .74) & (np.abs(gx - .5) < .12 + (gy - .74)); A[m] *= .72
        A = np.clip(A * (.92 + .16 * np.asarray(Image.fromarray((r.rand(48, 48) * 255).astype('u1')).resize((S, S), Image.BICUBIC))[..., None] / 255), 0, 1); im.paste(Image.fromarray((np.sqrt(A) * 255).astype('u1')), (i % 4 * S, i // 4 * S))
    return im
NAMES = ['강의실','소강의실','대형강의실','세미나실','교수연구실','대학원연구실','실험실','학생실험실','전자실험실','기계실험실','전산실습실','학과사무실','행정실','회의실','화장실','기자재실','학생휴게실','로비','계단','승강기','동아리방','회화실기실','조형실기실','연습실','합주실','호실','휴게실','세탁실','서버실','모의법정','열람실','체력단련실','카페','편의점','주방','교육장','기계실','사육실','그룹스터디룸','클린룸','자료실','식당','전시실','체육관','공연장','실습공장','수조실','남자화장실','여자화장실','비상구','주차장']
def signs():
    """4 x 16 칸: 방 이름"""
    im, dr = new((250, 250, 248)); 
    for i, s in enumerate(NAMES): x, y = i % 4 * 256, i // 4 * 64; tx(dr, (x + 128, y + 32), s, fit(s, 236, 44), (28, 34, 48))
    return im
def nums():
    """8 x 2 칸: 0-9 B - F"""
    im, dr = new((250, 250, 248)); [tx(dr, (i % 8 * 128 + 64, i // 8 * 256 + 128), s, F(170), (20, 26, 40)) for i, s in enumerate('0123456789B-F')]
    # 아래 절반: 층 표시(흰 글씨)
    dr.rectangle((0, 512, N, N), fill=L(.0, .11, .34)); [tx(dr, (i % 8 * 128 + 64, 512 + i // 8 * 256 + 128), s, F(180), (255, 255, 255)) for i, s in enumerate('0123456789B-F')]; return im
def ddir():
    """왼쪽: 층별 안내판 틀, 오른쪽 위: 캠퍼스 지도, 오른쪽 아래: 비상 대피 안내도"""
    im, dr = new((244, 245, 246)); dr.rectangle((0, 0, 512, 130), fill=L(.0, .11, .34)); tx(dr, (256, 50), '층별 안내', F(58), (255, 255, 255)); tx(dr, (256, 100), 'FLOOR DIRECTORY', F(24, False), (190, 210, 240)); T_ = ['7F 연구실', '6F 연구실 · 세미나실', '5F 교수연구실', '4F 대학원연구실 · 실험실', '3F 강의실 · 세미나실', '2F 강의실 · 전산실습실', '1F 로비 · 행정실 · 휴게실', 'B1 기계실 · 기자재실']; [(dr.rectangle((24, 150 + k * 106, 488, 246 + k * 106), fill=(255, 255, 255) if k % 2 else (232, 236, 242)), tx(dr, (50, 198 + k * 106), s, F(34), (30, 36, 52), 'lm')) for k, s in enumerate(T_)]
    try:
        import layout; Lo = layout.get(); from shapely.affinity import affine_transform
        sx = 512 / 1120.; f = lambda P: [(512 + (p[0] + 560) * sx, 60 + (560 - p[1]) * sx) for p in P]; dr.rectangle((512, 0, N, 512), fill=L(.45, .62, .35)); 
        for k, col in (('forest', (.16, .34, .14)), ('road', (.55, .55, .55)), ('pave', (.75, .72, .66)), ('track', (.6, .2, .12))): [dr.polygon(f(g.exterior.coords), fill=L(*col)) for g in polys(Lo['regions'][k])]
        import plan; [dr.polygon(f(g.exterior.coords), fill=L(.85, .80, .68), outline=(110, 90, 70)) for b in plan.BT for g in polys(load('building')[b][0])]
    except Exception as e: print('map', e)
    dr.rectangle((512, 0, N, 58), fill=L(.0, .11, .34)); tx(dr, (768, 29), '캠퍼스 안내도', F(34), (255, 255, 255)); dr.rectangle((512, 512, N, N), fill=(250, 250, 250)); dr.rectangle((512, 512, N, 580), fill=(0, 140, 80)); tx(dr, (768, 546), '비상 대피 안내도', F(38), (255, 255, 255)); dr.rectangle((560, 640, 980, 960), outline=(40, 40, 44), width=6); dr.rectangle((560, 775, 980, 825), outline=(40, 40, 44), width=5); [dr.line((560 + k * 60, 640, 560 + k * 60, 775), fill=(40, 40, 44), width=4) for k in range(1, 7)]; [dr.line((560 + k * 60, 825, 560 + k * 60, 960), fill=(40, 40, 44), width=4) for k in range(1, 7)]; dr.line((640, 800, 960, 800), fill=(220, 30, 30), width=7); dr.polygon([(975, 800), (945, 784), (945, 816)], fill=(220, 30, 30)); dr.ellipse((610, 788, 634, 812), fill=(30, 90, 220)); return im
def misc():
    """4x4: 0 키보드 1 시계 2 소화기 라벨 3 소화전 4 건반 5 설명판 6 비상구 7 남 8 여 9 승강기단추 10 콘센트/스위치 11 문 창 12 기대지 마세요 13 승강기 안내 14 정원"""
    im, dr = new((255, 255, 255)); S = 256; at = lambda i: (i % 4 * S, i // 4 * S)
    x, y = at(0); dr.rectangle((x, y, x + S, y + S), fill=(26, 27, 30)); [dr.rounded_rectangle((x + 6 + k * 16.3, y + 12 + j * 48, x + 19 + k * 16.3, y + 52 + j * 48), 2, fill=(52, 54, 60)) for k in range(15) for j in range(5) if not (j == 4 and 3 < k < 9)]; dr.rounded_rectangle((x + 71, y + 204, x + 150, y + 244), 2, fill=(52, 54, 60))
    x, y = at(1); dr.ellipse((x, y, x + S - 1, y + S - 1), fill=(250, 250, 248)); [tx(dr, (x + 128 + 98 * math.sin(k * math.pi / 6), y + 128 - 98 * math.cos(k * math.pi / 6)), str(k or 12), F(28), (24, 24, 28)) for k in range(12)]; dr.line((x + 128, y + 128, x + 66, y + 94), fill=(20, 20, 24), width=9); dr.line((x + 128, y + 128, x + 150, y + 38), fill=(20, 20, 24), width=6); dr.line((x + 128, y + 128, x + 60, y + 190), fill=(200, 30, 30), width=2)
    x, y = at(2); dr.rectangle((x, y, x + S, y + S), fill=(250, 246, 236)); tx(dr, (x + 128, y + 50), '소화기', F(54), (200, 20, 20)); [dr.rectangle((x + 24, y + 100 + k * 26, x + 230 - (k % 3) * 30, y + 110 + k * 26), fill=(70, 70, 76)) for k in range(5)]
    x, y = at(3); dr.rectangle((x, y, x + S, y + S), fill=(232, 226, 206)); tx(dr, (x + 128, y + 100), '소화전', F(76), (190, 20, 20)); tx(dr, (x + 128, y + 176), 'FIRE HYDRANT', F(28, False), (190, 20, 20))
    x, y = at(4); dr.rectangle((x, y, x + S, y + S), fill=(246, 244, 236)); [dr.line((x + k * 256 / 52, y, x + k * 256 / 52, y + S), fill=(120, 118, 112)) for k in range(52)]; [dr.rectangle((x + (k + .68) * 256 / 52, y, x + (k + 1.32) * 256 / 52, y + 160), fill=(14, 14, 16)) for k in range(51) if k % 7 not in (1, 4)]
    x, y = at(5); dr.rectangle((x, y, x + S, y + S), fill=(40, 40, 44)); tx(dr, (x + 128, y + 60), '토기 항아리', F(38), (240, 236, 220)); [dr.rectangle((x + 26, y + 104 + k * 26, x + 226 - (k % 2) * 40, y + 111 + k * 26), fill=(170, 168, 160)) for k in range(5)]
    x, y = at(6); dr.rectangle((x, y, x + S, y + S), fill=(0, 150, 84)); dr.rectangle((x + 150, y + 50, x + 226, y + 206), fill=(250, 255, 250)); dr.ellipse((x + 78, y + 48, x + 108, y + 78), fill=(250, 255, 250)); [dr.line(p, fill=(250, 255, 250), width=17) for p in (((x + 92, y + 84), (x + 84, y + 140)), ((x + 84, y + 140), (x + 122, y + 168)), ((x + 122, y + 168), (x + 112, y + 210)), ((x + 84, y + 140), (x + 60, y + 182)), ((x + 60, y + 182), (x + 28, y + 184)), ((x + 92, y + 90), (x + 130, y + 112)), ((x + 90, y + 92), (x + 52, y + 118)))]
    for i, (col, w) in enumerate((((20, 70, 170), '남'), ((200, 40, 70), '여'))):
        x, y = at(7 + i); dr.rectangle((x, y, x + S, y + S), fill=col); dr.ellipse((x + 104, y + 26, x + 152, y + 74), fill=(255, 255, 255)); (dr.rounded_rectangle((x + 92, y + 82, x + 164, y + 160), 12, fill=(255, 255, 255)) if i == 0 else dr.polygon([(x + 128, y + 80), (x + 180, y + 172), (x + 76, y + 172)], fill=(255, 255, 255))); [dr.rectangle((x + a, y + 156, x + a + 22, y + 214), fill=(255, 255, 255)) for a in (102, 132)]; tx(dr, (x + 128, y + 236), ['남자', '여자'][i], F(26), (255, 255, 255))
    x, y = at(9); dr.rectangle((x, y, x + S, y + S), fill=(186, 188, 192)); [dr.ellipse((x + 80, y + 26 + k * 110, x + 176, y + 122 + k * 110), fill=(246, 240, 220), outline=(90, 92, 98), width=5) for k in (0, 1)]; dr.polygon([(x + 128, y + 50), (x + 154, y + 96), (x + 102, y + 96)], fill=(60, 62, 68)); dr.polygon([(x + 128, y + 208), (x + 154, y + 162), (x + 102, y + 162)], fill=(60, 62, 68))
    x, y = at(10); dr.rectangle((x, y, x + S, y + S), fill=(246, 246, 242)); dr.rounded_rectangle((x + 30, y + 30, x + 226, y + 226), 10, outline=(200, 200, 196), width=4); dr.line((x + 128, y + 34, x + 128, y + 222), fill=(200, 200, 196), width=3)
    x, y = at(11); dr.rectangle((x, y, x + S, y + S), fill=(120, 132, 138)); dr.polygon([(x, y), (x + 120, y), (x, y + 190)], fill=(150, 162, 168)); [dr.line((x + k * 32, y, x + k * 32, y + S), fill=(104, 116, 122)) for k in range(8)]; [dr.line((x, y + k * 32, x + S, y + k * 32), fill=(104, 116, 122)) for k in range(8)]
    x, y = at(12); dr.rectangle((x, y, x + S, y + S), fill=(250, 250, 248)); dr.rectangle((x, y, x + S, y + 64), fill=(214, 30, 36)); tx(dr, (x + 128, y + 32), '주 의', F(44), (255, 255, 255)); dr.ellipse((x + 74, y + 76, x + 182, y + 184), outline=(214, 30, 36), width=12); dr.ellipse((x + 116, y + 92, x + 134, y + 110), fill=(30, 30, 34)); dr.line((x + 124, y + 112, x + 118, y + 146), fill=(30, 30, 34), width=13); dr.line((x + 118, y + 146, x + 112, y + 168), fill=(30, 30, 34), width=9); dr.line((x + 124, y + 118, x + 144, y + 112), fill=(30, 30, 34), width=8); dr.line((x + 150, y + 92, x + 150, y + 168), fill=(110, 112, 118), width=8); dr.line((x + 92, y + 94, x + 164, y + 166), fill=(214, 30, 36), width=11); tx(dr, (x + 128, y + 218), '문에 기대지 마세요', F(27), (30, 30, 34))
    x, y = at(13); dr.rectangle((x, y, x + S, y + S), fill=(246, 247, 249)); dr.rectangle((x, y, x + S, y + 52), fill=(16, 70, 150)); tx(dr, (x + 128, y + 26), '승강기 이용 안내', F(29), (255, 255, 255)); [tx(dr, (x + 16, y + 82 + k * 42), s, F(20, False), (40, 42, 48), 'lm') for k, s in enumerate(('· 뛰거나 장난치지 마세요', '· 문이 닫힐 때 타지 마세요', '· 불이 나면 계단으로', '· 갇히면 비상벨을 누르세요'))]
    x, y = at(14); dr.rectangle((x, y, x + S, y + S), fill=(228, 230, 233)); dr.rounded_rectangle((x + 8, y + 8, x + S - 8, y + S - 8), 12, outline=(120, 122, 128), width=3); tx(dr, (x + 128, y + 62), '승객용', F(34), (40, 42, 48)); tx(dr, (x + 128, y + 128), '15인승', F(48), (40, 42, 48)); tx(dr, (x + 128, y + 194), '1,000 kg', F(40), (40, 42, 48))
    return im
if __name__ == '__main__':
    for i, f in enumerate((books, screens, posters, goods, wboard, vend, app, paints, signs, nums, ddir, misc)): f().save(f'{TEX}/dec_{i:02d}_a.png')
    json.dump(NAMES, open(f'{WORK}/export/roomnames.json', 'w'), ensure_ascii=False)
