"""야외 그림판(1024x1024): 0-3 과 9 건물 이름, 4 상징물, 5 현수막, 6 표지판, 7 깃발·번호판·포스터, 8 노면 표시(검정 = 투명), 10 차의 바퀴·등·그릴."""
from decal import *
from btable import B as BT
from PIL import ImageChops
import halls
EN = {'인문관': 'College of Humanities', '대학본부': 'University Headquarters', '새벽벌도서관': 'Saebyeokbeol Library', '중앙도서관': 'Central Library', '경암체육관': 'Kyungam Gymnasium', '박물관': 'University Museum', '박물관 별관': 'Museum Annex', '학생회관': 'Student Union', '화학관': 'Chemistry Building', '생물관': 'Biology Building', '사회관': 'Social Sciences Building', '제1사범관': 'Education Building 1', '제2사범관': 'Education Building 2', '음악관': 'Music Building', '미술관': 'Fine Arts Building', '조형관': 'Formative Arts Building', '예술관': 'Arts Building', '국제관': 'International Building', '금정회관': 'Geumjeong Hall', '문창회관': 'Munchang Hall', '샛벌회관': 'Saetbeol Hall', '웅비관': 'Ungbi Dormitory', '법학관': 'Law Building', '제2법학관': 'Law Building 2', '정보전산원': 'IT Center', '10.16기념관': '10.16 Memorial Hall', '상남국제관': 'Sangnam International House', '생활환경관': 'Human Ecology Building', '언어교육원': 'Language Education Center', '통합기계관': 'Mechanical Engineering Building', '건설관': 'Civil Engineering Building', '제1물리관': 'Physics Building 1', '제2물리관': 'Physics Building 2', '지구관': 'Earth Sciences Building', '상학관A': 'Business Building A', '상학관B': 'Business Building B'}
NAMES = []
def names():
    """건물 이름판: 한 장에 2열 x 11행. NAMES = [건물 id]"""
    bs = halls.bld(); K = [k for k in bs if bs[k].name]; NAMES[:] = K; S = []; r = 1024 / 11
    for q in range(0, len(K), 22):
        im, dr = new((18, 34, 78))
        for j, k in enumerate(K[q:q + 22]):
            x, y = j % 2 * 512, (j // 2) * r; n = bs[k].name; e = EN.get(n) or (f"Engineering Building {n[1:-3]}" if n.startswith('제') and n.endswith('공학관') else ''); dr.rectangle((x, y, x + 511, y + r - 1), fill=L(.020, .055, .20)); dr.rectangle((x, y + r - 7, x + 511, y + r - 1), fill=L(.02, .30, .55)); m = Image.new('L', (60, 60), 0); md = ImageDraw.Draw(m); md.ellipse((3, 3, 57, 57), fill=255); im.paste(L(.85, .87, .9), (int(x + 14), int(y + 13)), m); tx(dr, (x + 44, y + 43), 'PNU', F(19), L(.02, .06, .25)); f = fit(n, 410, 44 if e else 52); tx(dr, (x + 88, y + (34 if e else 43)), n, f, L(.92, .93, .95), 'lm'); tx(dr, (x + 90, y + 68), e, fit(e, 400, 19, False), L(.62, .70, .82), 'lm') if e else None
        S.append(im)
    while len(S) < 5: S.append(new((18, 34, 78))[0])
    return S[:5]
def banners():
    im, dr = new(); T = [('부산대학교 대동제  “다시, 새벽벌”', (.04, .10, .45), (1, 1, 1), '총학생회'), ('신입생 여러분의 입학을 진심으로 축하합니다!', (1, 1, 1), (.55, .02, .04), '부산대학교'), ('2학기 국가장학금 신청 기간 안내', (.95, .72, .05), (.03, .03, .10), '학생처'), ('개교기념 학술제 ·  누구나 참여 가능', (.02, .30, .20), (1, 1, 1), '인문대학'), ('취업 박람회  /  넉넉한터', (.02, .22, .50), (1, .95, .3), '진로취업지원센터'), ('동아리 공개 모집  · 학생회관 앞', (.70, .15, .03), (1, 1, 1), '동아리연합회'), ('금연 캠퍼스  함께 만들어요', (.05, .35, .10), (1, 1, 1), '보건진료소'), ('중간고사 기간 도서관 24시간 개방', (1, 1, 1), (.03, .10, .45), '도서관')]
    for i, (s, b, c, w) in enumerate(T):
        y = i * 128; dr.rectangle((0, y, 1023, y + 127), fill=L(*b)); dr.rectangle((0, y, 1023, y + 6), fill=L(*c)); dr.rectangle((0, y + 121, 1023, y + 127), fill=L(*c)); tx(dr, (450, y + 64), s, fit(s, 800, 62), L(*c)); tx(dr, (1005, y + 64), w, F(24), L(*c), 'rm')
        for x in (8, 1010): dr.ellipse((x - 4, y + 12, x + 4, y + 20), fill=L(.4, .4, .4)); dr.ellipse((x - 4, y + 108, x + 4, y + 116), fill=L(.4, .4, .4))
    return im
def signs():
    im, dr = new((236, 236, 236)); S = 256; red, blue, yel, wh, bk, gr = L(.62, .015, .02), L(.01, .08, .45), L(.90, .55, .01), L(.93, .93, .93), L(.02, .02, .02), L(.01, .28, .10)
    def o(i): return i % 4 * S, i // 4 * S
    def ring(i, s, sz=130): x, y = o(i); dr.rectangle((x, y, x + 255, y + 255), fill=wh); dr.ellipse((x + 4, y + 4, x + 252, y + 252), fill=red); dr.ellipse((x + 38, y + 38, x + 218, y + 218), fill=wh); tx(dr, (x + 128, y + 130), s, F(sz), bk) if s else None; return x, y
    ring(0, '30'); x, y = ring(1, ''); dr.ellipse((x + 38, y + 38, x + 218, y + 218), fill=blue); dr.line((x + 50, y + 50, x + 206, y + 206), fill=red, width=30); ring(2, '10')
    x, y = o(3); dr.rectangle((x, y, x + 255, y + 255), fill=blue); dr.polygon([(x + 128, y + 20), (x + 236, y + 226), (x + 20, y + 226)], fill=wh); dr.ellipse((x + 118, y + 66, x + 142, y + 90), fill=bk); dr.line((x + 130, y + 90, x + 124, y + 146), fill=bk, width=16); dr.line((x + 124, y + 146, x + 96, y + 190), fill=bk, width=13); dr.line((x + 124, y + 146, x + 152, y + 190), fill=bk, width=13); dr.line((x + 128, y + 104, x + 96, y + 128), fill=bk, width=10); dr.line((x + 128, y + 104, x + 160, y + 126), fill=bk, width=10); [dr.rectangle((x + 46 + q * 34, y + 198, x + 64 + q * 34, y + 218), fill=bk) for q in range(5)]
    x, y = o(4); dr.rectangle((x, y, x + 255, y + 255), fill=blue); tx(dr, (x + 128, y + 128), 'P', F(200), wh)
    for i, a in ((5, 0), (6, 180), (7, 90)):
        x, y = o(i); dr.rectangle((x, y, x + 255, y + 255), fill=blue); q = Image.new('L', (S, S), 0); qd = ImageDraw.Draw(q); qd.polygon([(40, 128), (120, 50), (120, 100), (216, 100), (216, 156), (120, 156), (120, 206)], fill=255); im.paste(wh, (x, y), q.rotate(-a if a != 90 else -90))
    x, y = o(8); dr.rectangle((x, y, x + 255, y + 255), fill=L(.02, .20, .45)); dr.rounded_rectangle((x + 60, y + 50, x + 196, y + 190), 18, fill=wh); dr.rectangle((x + 76, y + 70, x + 180, y + 126), fill=L(.02, .20, .45)); dr.ellipse((x + 78, y + 140, x + 104, y + 166), fill=L(.02, .20, .45)); dr.ellipse((x + 152, y + 140, x + 178, y + 166), fill=L(.02, .20, .45)); tx(dr, (x + 128, y + 222), '버스정류소', F(34), wh)
    x, y = o(9); dr.rectangle((x, y, x + 255, y + 255), fill=wh); dr.ellipse((x + 58, y + 26, x + 198, y + 166), outline=red, width=18); dr.rectangle((x + 84, y + 88, x + 160, y + 104), fill=bk); dr.line((x + 80, y + 50, x + 176, y + 144), fill=red, width=16); tx(dr, (x + 128, y + 206), '금연구역', F(48), red)
    x, y = o(10); dr.rectangle((x, y, x + 255, y + 255), fill=yel); tx(dr, (x + 128, y + 90), 'CCTV', F(70), bk); tx(dr, (x + 128, y + 176), '작동중', F(56), bk)
    x, y = o(11); dr.rectangle((x, y, x + 255, y + 255), fill=blue); dr.ellipse((x + 108, y + 26, x + 144, y + 62), fill=wh); dr.arc((x + 60, y + 100, x + 190, y + 230), 60, 290, fill=wh, width=18); dr.line((x + 126, y + 70, x + 126, y + 146), fill=wh, width=20); dr.line((x + 126, y + 146, x + 186, y + 146), fill=wh, width=18); dr.line((x + 184, y + 146, x + 206, y + 206), fill=wh, width=18)
    for i, (a, b) in enumerate((('일반쓰레기', (.05, .05, .05)), ('캔 · 병', (.01, .15, .45)), ('플라스틱', (.45, .25, .01)), ('종이', (.01, .25, .08)))): x, y = o(12 + i); dr.rectangle((x, y, x + 255, y + 255), fill=L(*b)); tx(dr, (x + 128, y + 170), a, fit(a, 230, 56), wh); dr.ellipse((x + 88, y + 40, x + 168, y + 120), outline=wh, width=10)
    return im
def flags_():
    im, dr = new((240, 240, 240)); wh, bk, red, blue = L(.93, .93, .93), L(.01, .01, .012), L(.62, .02, .04), L(.01, .05, .30)
    # 태극기 512x341
    dr.rectangle((0, 0, 511, 340), fill=wh); c = (256, 170); R = 85; a0 = math.degrees(math.atan2(2, 3)); q = Image.new('RGB', (R * 2 + 1, R * 2 + 1), blue); qd = ImageDraw.Draw(q); qd.pieslice((0, 0, 2 * R, 2 * R), 180, 360, fill=red); qd.ellipse((0, R // 2, R, R // 2 + R), fill=red); qd.ellipse((R, R // 2, 2 * R, R // 2 + R), fill=blue); q = q.rotate(-a0, resample=Image.BICUBIC); m = Image.new('L', q.size, 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * R, 2 * R), fill=255); im.paste(q, (c[0] - R, c[1] - R), m)
    def gua(cx, cy, ang, b):
        t = Image.new('L', (160, 160), 0); td = ImageDraw.Draw(t)
        for i, on in enumerate(b):
            y = 80 - 34 + i * 24
            td.rectangle((80 - 43, y, 80 + 43, y + 16), fill=255); td.rectangle((76, y, 84, y + 16), fill=0) if not on else None
        im.paste(bk, (int(cx - 80), int(cy - 80)), t.rotate(ang, resample=Image.BICUBIC))
    dx, dy = 85 * 1.5 * 2 * .5 + 28, 85 * 1.0 + 19; gua(c[0] - dx, c[1] - dy, 90 - a0 + 0, (1, 1, 1)); gua(c[0] + dx, c[1] + dy, 90 - a0, (0, 0, 0)); gua(c[0] + dx, c[1] - dy, -(90 - a0), (0, 1, 0)); gua(c[0] - dx, c[1] + dy, -(90 - a0), (1, 0, 1))
    dr.rectangle((512, 0, 1023, 340), fill=L(.02, .07, .32)); dr.ellipse((688, 90, 848, 250), outline=wh, width=8); tx(dr, (768, 170), 'PNU', F(56), wh); tx(dr, (768, 292), '부산대학교', F(44), wh)
    dr.rectangle((0, 342, 511, 682), fill=wh); dr.polygon([(170, 600), (256, 420), (342, 600)], fill=L(.01, .20, .50)); dr.polygon([(110, 600), (180, 480), (250, 600)], fill=L(.02, .40, .55)); tx(dr, (256, 640), '부산광역시', F(40), bk)
    r = random.Random(4)
    for i in range(8): x, y = 512 + i % 2 * 256, 342 + i // 2 * 64; dr.rounded_rectangle((x + 2, y + 2, x + 253, y + 61), 8, fill=wh, outline=bk, width=3); s = f"{r.randint(10, 399)}{r.choice('가나다라마거너더러머버서어저고노도로모보소오조구누두루무부수우주')} {r.randint(1000, 9999)}"; tx(dr, (x + 128, y + 33), s, fit(s, 226, 48), bk)
    P = [('강연회', (.45, .05, .05)), ('원룸 월세', (.9, .8, .2)), ('과외 구함', (.95, .95, .95)), ('정기공연', (.05, .05, .20)), ('스터디원 모집', (.10, .40, .35)), ('영화 상영회', (.02, .02, .03)), ('중고책 팝니다', (.9, .9, .85)), ('봉사단 모집', (.75, .35, .05))]
    for i, (s, b) in enumerate(P):
        x, y = i * 128, 684; dr.rectangle((x, y, x + 127, y + 169), fill=L(*b)); lum = sum(b) / 3; c = wh if lum < .4 else bk; tx(dr, (x + 64, y + 34), s, fit(s, 112, 30), c); [dr.rectangle((x + 14, y + 66 + q * 13, x + 14 + r.randint(50, 100), y + 71 + q * 13), fill=c) for q in range(6)]
    # 안내 화살표판 4칸
    for i, (s, w) in enumerate((('← 도서관', '인문관 →'), ('← 학생회관', '운동장 →'), ('← 대학본부', '정문 →'), ('← 공과대학', '기숙사 →'))): x = i * 256; dr.rectangle((x, 856, x + 255, 939), fill=L(.02, .07, .32)); dr.rectangle((x, 940, x + 255, 1023), fill=L(.02, .20, .10)); tx(dr, (x + 128, 898), s, fit(s, 236, 46), wh); tx(dr, (x + 128, 982), w, fit(w, 236, 46), wh)
    return im
def marks():
    im, dr = new((0, 0, 0)); wh = (235, 235, 230); ye = L(.80, .50, .03)
    def vt(x, y, w, h, s, c):                                 # 세로로 길게 늘인 글자
        t = Image.new('L', (210 * len(s) + 10, 230), 0); ImageDraw.Draw(t).text((5, 112), s, font=F(212), fill=255, anchor='lm'); q = t.getbbox(); t = t.crop(q).resize((w - 12, h - 12), Image.LANCZOS); im.paste(c, (x + 6, y + 6), t)
    vt(0, 0, 256, 512, '천천히', wh); vt(256, 0, 256, 512, '정지', wh); vt(512, 0, 256, 512, '일방통행', wh)
    t = Image.new('L', (256, 512), 0); td = ImageDraw.Draw(t); td.polygon([(128, 20), (200, 190), (152, 190), (152, 490), (104, 490), (104, 190), (56, 190)], fill=255); im.paste(wh, (768, 0), t)
    dr.ellipse((10, 522, 246, 758), outline=wh, width=26); tx(dr, (128, 640), '30', F(130), wh)
    # 장애인 표시(파랑 바탕)
    b = L(.01, .10, .45); dr.rectangle((262, 518, 506, 762), fill=b); dr.ellipse((364, 540, 400, 576), fill=wh); dr.line((382, 584, 382, 650), fill=wh, width=18); dr.line((382, 650, 436, 650), fill=wh, width=16); dr.line((434, 650, 456, 712), fill=wh, width=16); dr.arc((316, 610, 440, 734), 60, 290, fill=wh, width=16)
    # 자전거
    [dr.ellipse((x, 640, x + 100, 740), outline=wh, width=12) for x in (524, 660)]; dr.line([(574, 690), (622, 610), (700, 610), (650, 690), (574, 690)], fill=wh, width=10); dr.line([(622, 610), (650, 690)], fill=wh, width=10); dr.line([(700, 590), (712, 690)], fill=wh, width=10)
    # 맨홀 2종
    for i, (cx, s) in enumerate(((896, '하수'), (896, '전기'))): cy = 640 + i * 256; g = L(.10, .10, .105); dr.ellipse((cx - 120, cy - 120, cx + 120, cy + 120), fill=L(.05, .05, .05)); dr.ellipse((cx - 108, cy - 108, cx + 108, cy + 108), fill=g); [dr.rectangle((cx + a * 22 - 7, cy + b_ * 22 - 7, cx + a * 22 + 7, cy + b_ * 22 + 7), fill=L(.17, .17, .175)) for a in range(-4, 5) for b_ in range(-4, 5) if a * a + b_ * b_ < 19 and abs(b_) > 1]; tx(dr, (cx, cy), s, F(44), L(.2, .2, .2))
    vt(0, 768, 256, 256, '소방', L(.75, .05, .03)); vt(256, 768, 256, 256, '버스', wh)
    # 점자블록(점형/선형)
    dr.rectangle((512, 768, 767, 1023), fill=ye)
    for i in range(6):
        for j in range(6): x, y = 512 + 21 + i * 43, 768 + 21 + j * 43; dr.ellipse((x - 13, y - 13, x + 13, y + 13), fill=L(.95, .68, .10)); dr.arc((x - 13, y - 13, x + 13, y + 13), 20, 160, fill=L(.42, .24, .01), width=3)
    return im
HJ = lambda z: ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', int(z), index=1)
def feather(d, o, e, l, w, k, fill=255):
    """깃 하나: o 에서 각도 e 로 길이 l, 폭 w, 살짝 휜 잎 모양"""
    u = np.array([math.cos(e), math.sin(e)]); v = np.array([-u[1], u[0]]); t = np.linspace(0, 1, 12); c = np.array(o) + np.outer(t * l, u) + np.outer(l * .10 * t * t, v); h = w * np.sin(np.pi * np.clip(t * .86 + .10, 0, 1)) ** .7; d.polygon([tuple(p * k) for p in np.r_[c + h[:, None] * v / 2, (c - h[:, None] * v / 2)[::-1]]], fill=fill)
def eagle_(im):
    """시계탑 담 바깥면(0,0,512,256): 작은 글자로 그린 독수리. 새긴 글은 교훈(진리, 자유, 봉사)과 학교 이름만 되풀이한다"""
    w, h, k = 512, 256, 3; st = Image.effect_noise((w, h), 22).convert('RGB'); im.paste(Image.blend(Image.new('RGB', (w, h), L(.60, .585, .55)), st, .06), (0, 0)); m = Image.new('L', (w * k, h * k), 0); d2 = ImageDraw.Draw(m)
    for i in range(15): t = i / 14; feather(d2, (214 - 34 * t, 150 - 46 * t), math.radians(176 + 58 * t), 44 + 74 * t, 13, k)                     # 치켜든 왼 날개
    for i in range(12): t = i / 11; feather(d2, (262 + 40 * t, 150 + 2 * t), math.radians(78 - 46 * t), 34 + 58 * t, 13, k)                        # 펼친 오른 날개
    for i in range(7): feather(d2, (226, 196), math.radians(84 + i * 11), 46, 11, k)                                                               # 꼬리
    d2.polygon([(x * k, y * k) for x, y in ((206, 138), (224, 132), (246, 128), (262, 116), (276, 106), (290, 106), (298, 114), (306, 120), (296, 122), (288, 130), (282, 146), (270, 164), (252, 184), (236, 202), (218, 206), (208, 188), (200, 164))], fill=255)
    t = Image.new('L', (w * k, h * k), 0); d3 = ImageDraw.Draw(t); r = random.Random(8); y = 2
    while y < h * k:
        z = r.choice((15, 17, 19, 24)); x = r.randint(-60, 0)
        while x < w * k: s = r.choice(('진리', '자유', '봉사', '진리자유봉사', '부산대학교', '새벽벌', '효원', 'PNU')); d3.text((x, y), s, font=F(z), fill=255); x += d3.textlength(s, font=F(z)) + 3
        y += z - 1
    t = ImageChops.multiply(t, m).resize((w, h), Image.LANCZOS); im.paste(Image.new('RGB', (w, h), L(.09, .09, .09)), (0, 0), t.point(lambda v: min(255, int(v * 1.6)))); d4 = ImageDraw.Draw(im); tx(d4, (410, 60), '시계탑에 마음을 보태 주신', F(12), L(.12, .12, .12)); tx(d4, (410, 77), '모든 분들께 감사드립니다', F(12), L(.12, .12, .12))
def street_(im):
    """길가 네 면 시계의 둥근 문자판(512,0,768,256)"""
    dr = ImageDraw.Draw(im); c = (640, 128); q = 1.28; dr.rectangle((512, 0, 767, 255), fill=L(.90, .88, .80)); dr.ellipse((c[0] - 124, c[1] - 124, c[0] + 124, c[1] + 124), fill=L(.92, .90, .83), outline=L(.05, .04, .03), width=3); [dr.line((c[0] + 107 * math.sin(math.radians(i * 6)), c[1] - 107 * math.cos(math.radians(i * 6)), c[0] + 117 * math.sin(math.radians(i * 6)), c[1] - 117 * math.cos(math.radians(i * 6))), fill=L(.03, .03, .03), width=6 if i % 5 == 0 else 2) for i in range(60)]
    [tx(dr, (c[0] + 87 * math.sin(math.radians(30 * (i + 1))), c[1] - 87 * math.cos(math.radians(30 * (i + 1)))), s, F(25), L(.03, .03, .03)) for i, s in enumerate('I II III IV V VI VII VIII IX X XI XII'.split())]
    for a, l, w in ((297, 54, 10), (58, 85, 6)): a = math.radians(a); dr.line((c[0] - 12 * math.sin(a), c[1] + 12 * math.cos(a), c[0] + l * math.sin(a), c[1] - l * math.cos(a)), fill=L(.015, .015, .02), width=w)
def poster_(im):
    """정문 액자(0,512,256,868): 푸른 바탕에 날개 깃을 선으로"""
    w, h, k = 256, 356, 3; g = np.linspace(0, 1, h * k)[:, None, None]; a = np.array(L(.10, .30, .62)) * (1 - g) + np.array(L(.62, .74, .84)) * g; p = Image.fromarray(np.broadcast_to(a, (h * k, w * k, 3)).astype('u1').copy()); d = ImageDraw.Draw(p); o = np.array([172., 190.]); q = k
    for i in range(30): t = i / 29; feather(d, o + (-26 * t, -8 * t), math.radians(196 + 92 * t), 134 - 56 * abs(t - .32), 5.4, k, L(*(np.array((.88, .94, .98)) * (1 - .42 * t) + np.array((.10, .30, .62)) * .42 * t)))
    for i in range(9): feather(d, (156, 226), math.radians(96 + i * 9), 46, 7, k, L(.80, .88, .94))
    d.polygon([(int(x * q), int(y * q)) for x, y in ((146, 200), (164, 180), (190, 176), (206, 182), (214, 190), (226, 199), (214, 202), (202, 208), (186, 226), (166, 240), (148, 238), (142, 218))], fill=L(.92, .95, .98)); d.text((14 * k, 256 * k), '진리', font=F(31 * k), fill=L(.95, .97, 1)); d.text((14 * k, 290 * k), '자유 · 봉사', font=F(20 * k), fill=L(.95, .97, 1)); d.text((14 * k, 330 * k), 'PUSAN NATIONAL UNIVERSITY', font=F(11.5 * k), fill=L(.05, .12, .30)); im.paste(p.resize((w, h), Image.LANCZOS), (0, 512))
def plaque_(im):
    """문창대 안내석의 검은 돌판(768,0,948,256)"""
    dr = ImageDraw.Draw(im); dr.rectangle((768, 0, 1023, 255), fill=L(.02, .02, .022)); tx(dr, (858, 38), '문창대', F(32), L(.80, .80, .78)); tx(dr, (858, 70), '文 昌 臺', HJ(17), L(.62, .62, .60))
    for i, s in enumerate(('금정산 자락의 바위 언덕.', '솔숲 사이 돌계단을 오르면', '큰 바위들 위에 선돌이 있고', '나무 사이로 캠퍼스가', '내려다보인다.')): tx(dr, (858, 112 + i * 25), s, F(12.5, False), L(.66, .66, .64))
def little_(im):
    """작은 표지들: 주차장 들고 나는 곳, 사유의 길, 미리마루"""
    dr = ImageDraw.Draw(im); bl, wh, yl = L(.01, .08, .42), L(.93, .93, .93), L(.92, .62, .02)
    for y, s, e in ((512, '입구', 'IN'), (640, '출구', 'OUT')): dr.rectangle((256, y, 511, y + 127), fill=bl); dr.rounded_rectangle((270, y + 18, 358, y + 110), 10, fill=wh); tx(dr, (314, y + 63), 'P', F(84), bl); tx(dr, (434, y + 44), s, F(48), wh); tx(dr, (434, y + 94), e, F(32), yl)
    dr.rectangle((256, 768, 511, 895), fill=L(.16, .085, .035)); [dr.line((256, y, 511, y + (y % 7) - 3), fill=L(.12, .062, .026), width=1) for y in range(772, 896, 7)]; tx(dr, (384, 822), '사유의 길', F(47), L(.90, .85, .70)); tx(dr, (384, 868), '미리내 계곡', F(22), L(.75, .70, .56))
    dr.rectangle((256, 896, 511, 1023), fill=L(.16, .085, .035)); dr.ellipse((258, 898, 382, 1022), fill=yl); tx(dr, (320, 948), '미리', F(36), L(.10, .05, .02)); tx(dr, (320, 984), '마루', F(36), L(.10, .05, .02)); dr.rectangle((0, 868, 255, 1023), fill=L(.02, .05, .22)); tx(dr, (128, 920), '넉넉한터', F(44), wh); tx(dr, (128, 966), 'Neokneokhanteo', F(20), wh)
def gatesheet():
    """이름판 5번째 장: 정문 글자, 시계 문자판, 문화재 안내판, 큰 간판들"""
    im, dr = new((40, 38, 36)); st = Image.effect_noise((1024, 256), 26).convert('RGB'); base = Image.new('RGB', (1024, 256), L(.055, .052, .05)); im.paste(Image.blend(base, st, .08), (0, 0)); tx(dr, (512, 104), '부산대학교', F(150), L(.86, .86, .84)); tx(dr, (512, 214), 'PUSAN NATIONAL UNIVERSITY', F(44), L(.72, .72, .70))
    c = (128, 384); dr.rectangle((0, 256, 255, 511), fill=L(.90, .90, .89))                                             # 시계탑의 네모 문자판
    for i in range(60): a = math.radians(i * 6); m = max(abs(math.sin(a)), abs(math.cos(a))); r1 = 112 / m if i % 5 == 0 else 112 / m; r0 = r1 - (17 if i % 5 == 0 else 8) / m; dr.line((c[0] + r0 * math.sin(a), c[1] - r0 * math.cos(a), c[0] + r1 * math.sin(a), c[1] - r1 * math.cos(a)), fill=L(.03, .03, .03), width=5 if i % 5 == 0 else 2)
    for h, (x, y) in {12: (0, -76), 3: (80, 0), 6: (0, 78), 9: (-80, 0)}.items(): tx(dr, (c[0] + x, c[1] + y), str(h), F(40), L(.03, .03, .04))
    for a, l, w in ((297, 52, 10), (58, 84, 7)): a = math.radians(a); dr.line((c[0] - 14 * math.sin(a), c[1] + 14 * math.cos(a), c[0] + l * math.sin(a), c[1] - l * math.cos(a)), fill=L(.015, .015, .02), width=w)
    dr.ellipse((c[0] - 8, c[1] - 8, c[0] + 8, c[1] + 8), fill=L(.02, .02, .02))
    dr.rectangle((256, 256, 639, 511), fill=L(.16, .10, .05)); tx(dr, (448, 292), '부산대학교 무지개문 및 구 수위실', F(23), L(.9, .88, .8)); tx(dr, (448, 322), '국가등록문화유산 제642호', F(17), L(.8, .78, .7))
    for i, s in enumerate(('1957년 개교 10주년을 기념하여 세운 옛 정문이다.', '건축가 김중업이 설계하였으며, 높이 12.3 m,', '폭 15.8 m의 콘크리트 아치 가운데에 종을 달았다.', '원만과 자비를 상징하며, 인재가 되라는', '염원을 담고 있다.')): tx(dr, (276, 356 + i * 28), s, F(16.5, False), L(.85, .83, .78), 'lm')
    dr.rectangle((640, 256, 1023, 383), fill=L(.62, .02, .05)); tx(dr, (832, 320), 'NC백화점', F(74), L(.95, .95, .95)); dr.rectangle((640, 384, 1023, 511), fill=L(.02, .05, .22)); tx(dr, (832, 448), '넉넉한터', F(80), L(.92, .92, .92))
    eagle_(im); street_(im); poster_(im); plaque_(im); little_(im)
    S_ = [('카페', (.12, .05, .02), (.95, .85, .6)), ('분식', (.65, .05, .02), (1, .95, .3)), ('24시 편의점', (.02, .25, .12), (1, 1, 1)), ('복사 · 제본', (.95, .75, .05), (.05, .05, .1)), ('PC방', (.03, .03, .05), (.1, .8, .9)), ('약국', (.9, .9, .9), (.02, .45, .12)), ('돼지국밥', (.30, .02, .02), (.98, .9, .8)), ('밀면', (.02, .10, .35), (1, 1, 1)), ('노래연습장', (.25, .02, .30), (1, .8, .2)), ('안경', (.85, .85, .87), (.03, .08, .4)), ('헤어', (.02, .02, .02), (.95, .6, .7)), ('원룸 부동산', (.02, .35, .45), (1, 1, 1)), ('치킨 · 맥주', (.80, .35, .02), (.1, .03, .01)), ('서점', (.10, .22, .10), (.95, .93, .85)), ('태권도', (.95, .95, .95), (.6, .02, .03)), ('빵집', (.45, .28, .12), (1, .97, .88))]
    for i, (s, b, c_) in enumerate(S_): x, y = 512 + i % 2 * 256, 512 + i // 2 * 64; dr.rectangle((x, y, x + 255, y + 63), fill=L(*b)); tx(dr, (x + 128, y + 32), s, fit(s, 230, 46), L(*c_))
    return im
if __name__ == '__main__':
    import cars; nm = names(); S = [*nm[:4], gatesheet(), banners(), signs(), flags_(), marks(), nm[4], cars.carsheet()]          # 이름이 88 개를 넘으면 나머지는 9 번째 장, 10 번째 장은 차의 바퀴·등·그릴
    for i, im in enumerate(S): im.save(f'{TEX}/odec_{i:02d}_a.png')
    json.dump(NAMES, open(f'{WORK}/export/oname.json', 'w')); print(len(S), len(NAMES))
