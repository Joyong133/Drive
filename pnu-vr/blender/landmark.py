"""상징물과 정원: 자리, 땅 다듬기, 바닥 구획, 계단·담·물길, 심을 것, 세울 것.
자리와 모양은 2026 년 캠퍼스 지도와 학교 홈페이지 풍경 사진, 지형을 맞춰 보고 정했다(측량이 아니라 읽은 값, 오차 1~3 m)."""
import numpy as np, math, shapely, shapely.affinity as AF
from shapely.geometry import Point, Polygon, LineString, MultiPolygon, box
from shapely.ops import unary_union
from common import polys, lines
import court
V = lambda *a: np.array(a, float)
def unit(d): d = np.asarray(d, float); return d / np.hypot(*d)
def perp(d): return V(-d[1], d[0])
def at(o, d, s, n=0.): return np.asarray(o, float) + np.asarray(d) * s + perp(d) * n                       # 틀 (o, d) 의 (앞 s, 왼쪽 n)
def slab(o, d, s0, s1, n0, n1): return Polygon([at(o, d, s0, n0), at(o, d, s1, n0), at(o, d, s1, n1), at(o, d, s0, n1)])
def arcp(c, r, a0, a1, n=24): return [(c[0] + r * math.cos(q), c[1] + r * math.sin(q)) for q in np.radians(np.linspace(a0, a1, n))]
def curve(P, k=6):
    """점들을 지나는 부드러운 선"""
    P = np.asarray(P, float); Q = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]; o = []
    for a, b, c, d in zip(Q[:-3], Q[1:-2], Q[2:-1], Q[3:]):
        for t in np.linspace(0, 1, k, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return LineString([*o, P[-1]])
def sm(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def steps_(l, st, a=0., b=0.):
    """선을 따라 st 간격의 (점, 방향)"""
    n = max(1, int(round((l.length - a - b) / st))); o = []
    for i in range(n): s = a + (i + .5) * (l.length - a - b) / n; p, q = [np.array(l.interpolate(v).coords[0]) for v in (max(0, s - .2), min(l.length, s + .2))]; o.append((np.array(l.interpolate(s).coords[0]), unit(q - p)))
    return o
# ================================================================ 자리
# --- 무지개문: 후문 길(길 가운데 선 위의 점 RO, 방향 RU). 아치 안쪽으로 길과 양옆 보도가 지난다
RO, RU = V(200., -303.9), unit((79.8, -36.5)); RN = perp(RU); AS = 63.4
def rq(s, n=0.): return at(RO, RU, s, n)
ARCH = tuple(rq(AS)); GH = rq(69.6, -14.4); CT = rq(71.8, -8.7)                       # 옛 수위실, 그 옆 큰 벚나무
FLP = curve([(293.5, -367.5), (288, -363), (280, -357.2), (271, -349.5), (264, -341.6), (261.6, -337.8)])         # 꽃밭 벽돌길
FLF = Polygon([(262, -342.5), (256.5, -347.5), (248.5, -350), (248, -362), (251, -375), (262, -378), (284, -377.5), (293.5, -372), (291.5, -368), (286, -364), (278, -358), (269.5, -351)]).buffer(-.6)
FLG = Polygon([(268, -345.6), (274, -349.4), (282, -355.4), (289.5, -360.8), (291.5, -358.6), (281, -352.8), (270.5, -347)]).buffer(-.3)
BAM = [Polygon([(206, -300.5), (236, -315), (258, -326), (256, -323.5), (238, -314), (206, -296)]), Polygon([(214, -290.5), (240, -306.5), (262, -319), (273.5, -326.5), (278, -319), (264, -312), (242, -301), (224, -290.5)])]
# --- 웅비의 탑: 세 길이 만나는 모퉁이의 흰 담 언덕
UT, UZ = V(173.75, -285.35), 46.9; UP = Polygon([(175.0, -279.9), (172.4, -280.2), (169.9, -287.0), (178.6, -290.7), (178.3, -287.4)]).buffer(-1.2).buffer(1.1); UI = UP.buffer(-.30); US = (LineString([(173.35, -282.75), (173.25, -280.35)]), 1.9)          # 언덕 윤곽, 담 안쪽, 올라가는 계단
USO, USN = (172.1, -279.6), (LineString([(170.6, -279.2), (168.0, -287.4)]), 2.4)                          # 지도의 계단 -> 옆으로 비킨 짙은 돌계단
HY = curve([(157.6, -275.4), (162., -277.8), (165.8, -279.9)])                  # 수국 언덕
# --- 문창대: 바위와 숲속 돌계단
MS = V(-52., -189.5); MST = [(-14.2, -213.6), (-19.1, -211.5), (-22.4, -208.5), (-26.6, -206.7), (-29.9, -203.9), (-34.4, -203.5), (-38.1, -200.6), (-44.3, -199.6), (-50.9, -195.2), (-59.0, -192.0), (-62.0, -187.1), (-67.0, -183.5)]
# --- 예원정: 등나무 시렁이 둘러싼 둥근 잔디
YC = V(106., 265.); YW = curve([(92.2, 262.6), (86, 259), (77, 251.6), (66.6, 241.2)]); YN = LineString([(106.1, 279.6), (106.4, 294.4)]); YS = LineString([(106., 250.6), (105.4, 243.6)]); YE = curve([(120.6, 264.4), (126, 262.6), (130.6, 258.6)])
AZL = [curve([(69.5, 247.6), (77.5, 257), (83.5, 266), (87.6, 276)]), curve([(89.5, 281.5), (94.5, 287.8), (98.5, 291.5)]), curve([(113, 236.5), (119.5, 243), (126.5, 251)])]                                         # 붉은 철쭉 줄
# --- 민주언덕: 새벽벌도서관과 큰길 사이. HA = 도서관 쪽 계단 방향
HC, HR, HZ = V(142., 212.6), 7.0, 62.55; HA = unit((-.47, .88)); HS = V(149.8, 205.4); HB = V(134.1, 218.4); HST = (LineString([at(HC, HA, 11.15), at(HC, HA, 8.45)]), 2.2)
HT = unary_union([unary_union([Point(HC).buffer(HR + .8), Point(HS).buffer(2.7)]).convex_hull, unary_union([Point(HC).buffer(HR + .8), Point(HB).buffer(3.4)]).convex_hull, slab(HC, HA, 0, 8.5, -1.5, 1.5)])
HF = Polygon([(118, 215.7), (122.8, 222.3), (141.4, 226.1), (170, 203.1), (174, 199.), (180, 179.2), (158, 190.6), (127, 207.1), (118, 211.8)]).difference(LineString([(118, 215.7), (122.8, 222.3), (141.4, 226.1), (170, 203.1), (174, 199)]).buffer(1.6)).buffer(-.25); HF = max(polys(HF), key=lambda g: g.area); HT = HT.intersection(HF.buffer(-.9))
# --- 조각공원: 416 남쪽 잔디밭
SCB = Polygon([(119, 90.), (119, 121), (146, 121), (150, 130), (186, 130), (189, 112), (186, 96), (166, 87.5), (150, 82.5)])
# --- 새벽뜰: 틀 (DO, DU) = 아래 꽃밭 쪽 방향
DO, DU = V(167.3, 67.3), unit((.955, -.297))
DG = Polygon([(153.2, 62.6), (181.6, 53.6), (186.4, 67.4), (186.6, 77.6), (161.6, 77.4), (155.2, 70.8)])
# --- 진리의 뜰: 비탈 정원. 모랫길, 연못, 물길
JP = [curve([(118.4, -216.2), (121, -224), (121.6, -233), (125.6, -242.5), (134.5, -247.6), (144, -253.4), (151, -262), (158.6, -270.4), (166.6, -274.8)]), curve([(125.6, -242.5), (117.5, -248), (108, -252.8), (102.6, -254.6)]), curve([(134.5, -247.6), (140.6, -242), (145.4, -235.4), (152.8, -233.6)])]; JW = V(132.4, -257.2)
PO = Polygon([(JW[0] + 1.25 * r * math.cos(a), JW[1] + r * math.sin(a)) for a, r in zip(np.linspace(0, 6.283, 19)[:-1], (3.4, 3.1, 2.9, 3.2, 3.6, 3.3, 2.7, 2.6, 3.0, 3.5, 3.7, 3.4, 2.9, 2.6, 2.8, 3.2, 3.5, 3.6))])          # 연못 가장자리
PO2 = Polygon([(146.3 + r * (2.75 * math.cos(a) * .73 + 1.65 * math.sin(a) * .68), -249.1 + r * (-2.75 * math.cos(a) * .68 + 1.65 * math.sin(a) * .73)) for a, r in zip(np.linspace(0, 6.283, 15)[:-1], (1., .92, .85, .95, 1.05, 1.1, 1.0, .88, .84, .96, 1.08, 1.02, .9, .94))])          # 표지 앞 작은 물웅덩이
JS = curve([(107.4, -243.), (112.5, -249.8), (119, -254.6), (126.8, -256.6), (130, -257.)])
# --- 미리내: 골짜기 물길 둘(큰길 밑 벽에서, 콰이강의 다리 밑에서)과 사유의 길
MR = curve([(-17.4, 10.6), (-12, 11.6), (-6, 11), (0, 9), (5, 6), (10, 3), (16, 1), (21, 0), (27, -2), (38, -5), (49, -9), (60, -12), (71, -16), (83, -20), (94, -24), (102, -26)]); MQ = curve([(-27, -35), (-19, -30.4), (-14, -28), (-8, -25), (-4, -21), (0, -17), (4, -13), (9, -8), (13, -4), (17, 0)])
MP = curve([(103, -18.5), (92, -16.6), (80, -12.4), (68, -8.6), (56, -5.2), (44, -1.4), (32, 2.2), (22, 5.2), (14, 8.4), (6, 12.4), (-2, 16.2), (-8, 18.4)]); WR = LineString([(38, 8.4), (34.4, 9.7), (-7.2, 24.3)])                 # 모랫길, 미리마루 나무 난간
POND = Point(-159, -35.5)                                                        # 해울못(지도의 작은 못)
# ================================================================ 땅 높이
_P = []
def _pathpad(l, hw, bl, z0, sig=5.):
    """길을 따라 옆으로 평평하게: 가운데 선의 높이를 고르게 해서 폭 hw 까지, 그 밖 bl 에서 원래 땅으로"""
    from scipy.ndimage import gaussian_filter1d; from scipy.spatial import cKDTree
    s = np.arange(0, l.length, .4); c = np.array([l.interpolate(v).coords[0][:2] for v in s]); h = gaussian_filter1d(z0(c[:, 0], c[:, 1]), sig / .4, mode='nearest'); t = cKDTree(c); r = hw + bl; b = l.buffer(r).bounds
    def f(x, y, z): d, i = t.query(np.c_[x, y]); w = 1 - sm((d - hw) / bl); return z * (1 - w) + h[i] * w
    return b, f
def _pads():
    """(범위, 함수(x, y, z)) 목록. 앞에서부터 차례로 겹쳐 쓴다"""
    if _P: return _P
    import terrain, plaza; o = []
    def now(x, y): z = plaza.fix(x, y, terrain.base(x, y)); return _run(o, np.asarray(x, float), np.asarray(y, float), np.array(z, float))
    def yew(x, y, z): d = np.hypot(x - YC[0], y - YC[1]); w = 1 - sm((d - 16.6) / 9.); return z * (1 - w) + (65.35 - .011 * (x - YC[0]) + .017 * (y - YC[1])) * w
    o.append(((YC[0] - 26, YC[1] - 26, YC[0] + 26, YC[1] + 26), yew))
    def hill(x, y, z):
        p = shapely.points(x, y); i = shapely.contains(HF, p); do = np.where(i, shapely.distance(HF.exterior, p), 0.); di = shapely.distance(HT, p); t = do / (do + di + 1e-9); t = .45 * t + .55 * sm(t); return z * (1 - t) + np.maximum(z, HZ - .13) * t
    o.append((HF.bounds, hill))
    def tow(x, y, z): return np.where(shapely.contains_xy(UI.buffer(.06), x, y), UZ - .13, z)
    o.append((UP.bounds, tow))
    def dawn(x, y, z):
        d = np.c_[x, y] - DO; s, n = d @ DU, d @ perp(DU); e = np.where(shapely.contains_xy(DG, x, y), shapely.distance(DG.exterior, shapely.points(x, y)), 0.); return z + np.where(s < 0, .85 * np.clip(1 + s / 9., 0, 1) * sm(e / 2.6), 0)
    o.append((DG.bounds, dawn))
    def pond(x, y, z): p = shapely.points(x, y); d = np.hypot((x - JW[0]) / 1.25, y - JW[1]); w = 1 - sm((d - 4.) / 4.5); return z * (1 - w) + 51.25 * w - .48 * sm(np.where(shapely.contains(PO, p), shapely.distance(PO.exterior, p), 0.) / .9)
    o.append(((JW[0] - 12, JW[1] - 10, JW[0] + 12, JW[1] + 10), pond))
    def pond2(x, y, z): p = shapely.points(x, y); w = 1 - sm((shapely.distance(PO2, p) - .7) / 2.8); return z * (1 - w) + 48.32 * w - .42 * sm(np.where(shapely.contains(PO2, p), shapely.distance(PO2.exterior, p), 0.) / .8)
    o.append((PO2.buffer(4.).bounds, pond2))
    def bank(x, y, z): return z + 1.05 * (1 - sm(shapely.distance(HY, shapely.points(x, y)) / 3.3))
    o.append((HY.buffer(3.4).bounds, bank))
    for l in JP: o.append(_pathpad(l, 1.05, 1.5, now))
    o.append(_pathpad(MP, .95, 1.6, now))
    for l, w, dp in ((MR, 1.5, .55), (MQ, .8, .45), (JS, .45, .30)):
        def riv(x, y, z, l=l, w=w, dp=dp): d = shapely.distance(l, shapely.points(x, y)); return z - dp * (1 - sm((d - w * .55) / (w * .8)))
        b = l.buffer(w * 1.6).bounds; o.append((b, riv))
    o.append((court.BLOCK.buffer(4).bounds, court.fix)); _P.extend(o); return _P
def _run(L, x, y, z):
    x, y, z = np.atleast_1d(x), np.atleast_1d(y), np.atleast_1d(z)
    for b, f in L:
        k = (x > b[0]) & (x < b[2]) & (y > b[1]) & (y < b[3])
        if k.any(): z[k] = f(x[k], y[k], z[k])
    return z
def fix(x, y, z):
    """terrain.height 의 뒤처리(plaza.fix 다음)"""
    x, y = np.asarray(x, float), np.asarray(y, float); s = x.shape; return _run(_pads(), x.ravel(), y.ravel(), np.array(z, float).ravel()).reshape(s)
# ================================================================ 바닥 구획(layout 이 가장 먼저 뗀다)
def bands(l, w, n, e, st):
    """벽돌 띠로 나눈 길: (띠, 칸). 폭 w 를 n 줄로, st 마다 가로 띠"""
    P = l.buffer(w / 2, cap_style=2); B = [P.difference(l.buffer(w / 2 - e, cap_style=2))] + [l.parallel_offset(abs(o), 'left' if o > 0 else 'right').buffer(e / 2, cap_style=2) if abs(o) > .01 else l.buffer(e / 2, cap_style=2) for o in ((i / n - .5) * w for i in range(1, n))]
    for p, d in steps_(l, st): B.append(LineString([p - perp(d) * w / 2, p + perp(d) * w / 2]).buffer(e / 2, cap_style=2))
    b = unary_union(B).intersection(P).buffer(.005); return b, P.difference(b)
def regions():
    o = [*court.regions(), ('grass2', MED), ('road', MWD.difference(MED))]; C = lambda r: Point(YC).buffer(r, quad_segs=24)
    # 예원정
    o += [('grass', C(10.6)), ('gd_bed', C(11.35))]
    for l, w, n, e in ((YN, 4.2, 3, .26), (YS, 3.6, 3, .24), (YW, 3.4, 2, .26)): b, q = bands(l, w, n, e, 1.45); q = q.difference(C(15.9)); o += [('gd_peb', q), ('pz_br', b.difference(C(15.9)))]
    o += [('pz_br', C(15.9)), ('gd_peb', YE.buffer(.95, cap_style=2))]
    # 민주언덕
    H = lambda r: Point(HC).buffer(r, quad_segs=20); isl = H(HR - 2.45); cr = slab(HC, unit((.72, -.69)), -9, 9, -.75, .75).intersection(isl)
    o += [('gd_mix', cr), ('grass', isl), ('gd_mix', H(HR)), ('gd_mix', slab(HC, HA, 0, 8.5, -1.2, 1.2)), ('gd_mix', LineString([at(HC, unit(HS - HC), 6.5), HS - unit(HS - HC) * 2.]).buffer(.9, cap_style=2)), ('pz_gr', Point(HS).buffer(1.9)), ('gd_slate', curve([(135.4, 210.2), (130.4, 212.6), (125.6, 216.8), (122.6, 219.6)]).buffer(.8, cap_style=2)), ('gd_bed', Point(HB).buffer(2.35, quad_segs=2))]
    # 웅비의 탑
    o += [('steps', US[0].buffer(US[1] / 2, cap_style=2)), ('pz_wall', UP.difference(UI)), ('pz_gr', UI)]
    # 무지개문 앞 꽃밭과 벽돌길
    o += [('pz_br', FLP.buffer(.95, cap_style=2)), ('gd_bed', unary_union([FLF, FLG]).difference(unary_union([Point(GH).buffer(4.6), Point(CT).buffer(1.5)])))]
    # 조각공원 판석 길
    o += [('gd_slab', unary_union([curve(q, 5).buffer(.78, cap_style=1) for q in SCP]))]
    # 새벽뜰: 담, 아래 꽃밭
    w = slab(DO, DU, -.17, .17, -9, 11).intersection(DG.buffer(-.5)); o += [('pz_wall', w), ('gd_bed', slab(DO, DU, .17, 13.6, -9, 11).intersection(DG.buffer(-1.3)))]
    # 진리의 뜰: 물, 모랫길, 물길, 꽃밭
    J = unary_union([l.buffer(.95, cap_style=1) for l in JP]); o += [('gd_sand', J), ('gd_riv', PO), ('gd_riv', PO2), ('gd_riv', JS.buffer(.55)), ('gd_bed', unary_union(JB))]
    # 미리내
    o += [('gd_riv', MR.buffer(1.5)), ('gd_riv', MQ.buffer(.85)), ('gd_sand', MP.buffer(.85, cap_style=1))]
    return [(k, g if k in ('pz_wall', 'steps') else g.simplify(.04)) for k, g in o if not g.is_empty]
SCP = [[(146.7, 113.8), (137.2, 113.8), (125.9, 115.3)], [(146.1, 98.9), (131.2, 96.5), (120.7, 99.1), (117.9, 97.5)], [(127.3, 120.5), (125.9, 115.3), (120.7, 99.1)], [(152.6, 135.7), (146.7, 113.8), (146.1, 98.9)], [(146.1, 98.9), (156, 95.6), (167.0, 93.2)], [(146.7, 113.8), (157.7, 114.6), (168.5, 106.3), (171.6, 101.9)], [(171.6, 101.9), (175.5, 99.7), (180.1, 99.2), (184.6, 100.4), (186.0, 104.7), (182.2, 108.8), (178.1, 111.9)]]
JB = [curve([(150.6, -236.6), (151.8, -241), (154, -246.4)]).buffer(1.5), HY.buffer(1.95)]      # 꽃밭: 담 앞, 탑 옆 수국 언덕
SKIP = unary_union([LineString(q).buffer(.6) for q in SCP])                      # 새로 그려서 지도 선은 쓰지 않는 길
def moved(g, p):
    """지도의 길 선 고치기: 무지개문 안쪽으로 보도를 끌어들이고, 새로 그리는 길은 뺀다(None)"""
    c = p['class']
    if c == 'path' and SKIP.buffer(.4).contains(g): return None
    if c in ('footway', 'path', 'pedestrian', 'steps') and g.distance(Point(ARCH)) < 24 and p.get('subclass') != 'crosswalk':
        s = np.unique(np.r_[[g.project(Point(q)) for q in g.coords], np.arange(0, g.length, 2.5), g.length]); q = np.array([g.interpolate(v).coords[0][:2] for v in s]) - RO; a, n = q @ RU, q @ RN; w = 1 - sm((np.abs(a - AS) - 9) / 14); k = (np.abs(n) > 3.4) & (np.abs(n) < 13); n = np.where(k, n * (1 - w) + np.sign(n) * 4.95 * w, n); return LineString([rq(u, v) for u, v in zip(a, n)])
    return g
def step(q, w):
    """지도의 계단 고치기. None = 뺀다"""
    if q.distance(Point(USO)) < .5 and q.length < 14: return USN
    if q.distance(Point(50.9, 228.3)) < .5 and q.length < 14: return LineString([q.coords[0], (51.3, 232.5)]), w          # 금정회관 북서쪽: 끝이 벽돌 별채에 물린다. 별채를 비켜 찻길 쪽으로
    return q, w
STEPS = [US, HST]                                                                # 더 놓는 계단
# ---------------------------------------------------------------- 넉넉한터 남쪽 찻길: 가운데 철쭉 화단(2016 년 사진)
MO = V(308.9, -251.9); MDR = unit((-74.4, 23.8)); MDN = perp(MDR)          # 동쪽 끝, 서쪽으로 가는 방향, 왼쪽(남쪽)
def mq(s, t): return V(*(MO + MDR * s + MDN * t))
MED = LineString([mq(29.2, 1.2), mq(71.2, 1.2)]).buffer(.82, quad_segs=5); MWD = Polygon([mq(5, 2.4), mq(17, 5.8), mq(73, 5.8), mq(82, 2.9), mq(82, 2.4)]); MNL = Polygon([mq(5, -3.6), mq(5, 6.), mq(79, 6.), mq(79, -3.6)])          # 화단, 남쪽으로 넓힌 차로, 자동 차선을 긋지 않을 곳
def lawn():
    """길과 길 사이에 남는 자투리를 포장 대신 풀밭으로 두는 곳"""
    return unary_union([HF, DG, SCB, Point(YC).buffer(28), FLF.buffer(5), UP.buffer(5), *[l.buffer(5) for l in JP], LineString(MST).buffer(4)])
def woods(): return unary_union([MP.buffer(9), MR.buffer(6.5), MQ.buffer(5.5)])                    # 낙엽 깔린 계곡 비탈
def green(): return HF.buffer(.6)                                                # 가팔라도 돌벽으로 바꾸지 않는 비탈(바위가 받친다)
# ================================================================ 메시: 담, 숲속 돌계단, 다리 난간
def wall(mb, P, w, z1, C, CC=None, cap=0., capw=0., lo=.45, us=2.6, smooth=True):
    """평면 선 P 를 따라가는 담. z1: 윗면 높이(수나 점마다). 아래는 땅속까지"""
    from terrain import height
    P = np.asarray(P, float)[:, :2]; n = len(P); e = np.gradient(P, axis=0); e /= np.hypot(*e.T)[:, None]; m = np.c_[-e[:, 1], e[:, 0]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; z1 = np.broadcast_to(np.asarray(z1, float), n); O = np.zeros(n); up = np.tile([0, 0, 1.], (2 * n, 1)); i = np.arange(n - 1); I = np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1)]); CC = CC or C
    for sg in (1, -1):
        A = P + m * w / 2 * sg; z0 = height(A[:, 0], A[:, 1]) - lo; mb.add(np.r_[np.c_[A, z0], np.c_[A, z1 - cap]], np.tile(np.c_[m * sg, O], (2, 1)), np.r_[np.c_[s, z0], np.c_[s, z1 - cap]] / us, I if sg < 0 else I[:, ::-1], C)
        if cap: B = P + m * (w / 2 + capw) * sg; mb.add(np.r_[np.c_[B, z1 - cap], np.c_[B, z1]], np.tile(np.c_[m * sg, O], (2, 1)), np.r_[np.c_[s, z1 - cap], np.c_[s, z1]] / us, I if sg < 0 else I[:, ::-1], CC); mb.add(np.r_[np.c_[A, z1 - cap], np.c_[B, z1 - cap]], -up, np.r_[np.c_[s, O], np.c_[s, O + capw]] / us, I if sg > 0 else I[:, ::-1], CC)
    A, B = P + m * (w / 2 + capw), P - m * (w / 2 + capw); mb.add(np.r_[np.c_[B, z1], np.c_[A, z1]], up, np.r_[np.c_[s, O], np.c_[s, O + w]] / us, I, CC)
    for k, sg in ((0, -1), (n - 1, 1)): h = float(height(*P[k])) - lo; mb.face([(*(P[k] + m[k] * w / 2), h), (*(P[k] - m[k] * w / 2), h), (*(P[k] - m[k] * (w / 2 + capw)), z1[k]), (*(P[k] + m[k] * (w / 2 + capw)), z1[k])], C, (*(e[k] * sg), 0.))
def rsteps(mb, P, w, C, Cs, seed=3):
    """숲속 돌계단: 땅을 따라 넓적한 판석을 한 단씩 놓는다(걷는 면)"""
    from terrain import height
    r = np.random.RandomState(seed); l = curve(P, 5); s = np.arange(0, l.length, .1); c = np.array([l.interpolate(v).coords[0][:2] for v in s]); h = height(c[:, 0], c[:, 1]); h = np.convolve(np.pad(h, 10, 'edge'), np.ones(21) / 21, 'valid'); k0 = 0; n = 0; st = .155
    while k0 < len(s) - 1:
        k = k0 + 1
        while k < len(s) - 1 and abs(h[k] - h[k0]) < st and s[k] - s[k0] < 1.5: k += 1
        a, b = c[k0], c[k]; d = unit(b - a); nn = perp(d); z = max(h[k0], h[k]) + .15; ww = w / 2 + r.uniform(-.08, .08); o = r.uniform(-.06, .06); e = .05 if h[k] > h[k0] else -.05; q = [a - d * .05 + nn * (o - ww), b + d * .05 + nn * (o - ww), b + d * .05 + nn * (o + ww), a - d * .05 + nn * (o + ww)]; u0 = r.uniform(0, 3, 2); u = [(np.array([v @ d, v @ nn]) / 2.6 + u0) for v in q]; zz = [z + r.uniform(-.008, .008) for _ in q]; mb.quads(np.array([[(*v, t) for v, t in zip(q, zz)]]), C, np.array([u]))
        for i in range(4): p0, p1 = q[i], q[(i + 1) % 4]; f = p1 - p0; mb.face([(*p0, z - .30), (*p1, z - .30), (*p1, zz[(i + 1) % 4]), (*p0, zz[i])], Cs, (f[1], -f[0], 0.))
        k0 = k; n += 1
    return n
def bridge(mb, mx, c, z, W, up=.02):
    """콰이강의 다리: 콘크리트 턱을 두른 포장 바닥, 양옆에 활 모양 강철 난간(N 자 살)"""
    from ground import col, GS, G; from mats import PNAME
    d = np.gradient(c, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; L = s[-1]; as_, cc = col('asphalt'), col('concrete'); S = (G['concrete'] / 255., G['concrete'] / 255., 0, PNAME['dgreen2'] / 255.); at_ = lambda q, o, h: np.array([*(np.array([np.interp(q, s, c[:, 0]), np.interp(q, s, c[:, 1])]) + n[0] * o), np.interp(q, s, z) + h])
    for i in range(len(c) - 1):
        P = lambda j, o, h: (*(c[j] + n[j] * o), z[j] + h); u0, u1 = s[i] / GS['asphalt'], s[i + 1] / GS['asphalt']; mb.quads([[P(i, -W / 2, up), P(i + 1, -W / 2, up), P(i + 1, W / 2, up), P(i, W / 2, up)]], as_, [[(u0, 0), (u1, 0), (u1, W / 3.2), (u0, W / 3.2)]]); mb.face([P(i, -W / 2 - .2, -.42), P(i + 1, -W / 2 - .2, -.42), P(i + 1, W / 2 + .2, -.42), P(i, W / 2 + .2, -.42)], cc, (0, 0, -1.))
        for sg in (-1, 1):
            a, b = sg * W / 2, sg * (W / 2 + .2); q = np.array([*n[i], 0.]) * sg; mx.face([P(i, a, up), P(i + 1, a, up), P(i + 1, a, .16), P(i, a, .16)], cc, -q); mx.face([P(i, b, -.42), P(i + 1, b, -.42), P(i + 1, b, .16), P(i, b, .16)], cc, q); mx.face([P(i, a, .16), P(i + 1, a, .16), P(i + 1, b, .16), P(i, b, .16)], cc, (0, 0, 1.))
    m = max(8, int(round(L / 1.15))); q = np.linspace(0, L, m + 1); h = 1.02 + 1.05 * np.sin(np.pi * q / L) ** .8
    def bar(a, b, t): x = (b - a) / np.linalg.norm(b - a); y = np.array([*n[0], 0.]); w = np.cross(x, y); w /= np.linalg.norm(w); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, w, a; mx.box((0, -t / 2, -t / 2), (np.linalg.norm(b - a), t / 2, t / 2), S, '', 1 / 2., M=M)
    for sg in (-1, 1):
        o = sg * (W / 2 + .10); T_ = [at_(v, o, k) for v, k in zip(q, h)]; B_ = [at_(v, o, .20) for v in q]; [bar(a, b, .11) for a, b in zip(T_[:-1], T_[1:])]; [bar(a, b, .09) for a, b in zip(B_[:-1], B_[1:])]; [bar(B_[i], T_[i], .16 if i in (0, m) else .06) for i in range(m + 1)]; [bar(B_[i] if i % 2 else T_[i], T_[i + 1] if i % 2 else B_[i + 1], .05) for i in range(m)]
def build(met, L):
    """met['stairs'](밟는 돌계단), met['rampx'](담·난간)에 넣고 부딪히는 선과 기둥을 돌려준다"""
    from ground import col, rail, G; from meshlib import MB; from mats import PNAME; from terrain import height
    ms, mx = met.setdefault('stairs', MB()), met.setdefault('rampx', MB()); H = lambda p: float(height(np.array([p[0]]), np.array([p[1]]))[0]); T = lambda a, t: col(a, a, 0, PNAME[t]); R = []; add = lambda P: R.extend((*a, *b) for a, b in zip(np.asarray(P)[:-1].tolist(), np.asarray(P)[1:].tolist()))
    # 문창대 돌계단
    n = rsteps(ms, MST, 1.55, T('granite', 'dgran'), T('concrete', 'dgran'))
    # 웅비의 탑 언덕: 흰 담(계단 어귀는 튼다)
    r = UP.buffer(-.15).exterior; gap = US[0].buffer(US[1] / 2 + .30, cap_style=2); g = max(lines(r.difference(gap)), key=lambda l: l.length) if r.intersects(gap) else r; g = shapely.line_merge(g) if g.geom_type != 'LineString' else g; q = np.array([g.interpolate(v).coords[0][:2] for v in np.linspace(0, g.length, int(g.length / .5) + 1)]); wall(mx, q, .30, UZ + .40, T('concrete', 'pzwall'), T('concrete', 'pzwall'), .10, .05); add(q[::2])
    # 새벽뜰: 짙은 자연석 담
    q = slab(DO, DU, -.17, .17, -9, 11).intersection(DG.buffer(-.5)); c = LineString([at(DO, DU, 0, -9), at(DO, DU, 0, 11)]).intersection(DG.buffer(-.5)); q = np.array([c.interpolate(v).coords[0][:2] for v in np.linspace(0, c.length, 25)]); zz = height(*(q - DU * .35).T) + .13; wall(mx, q, .34, zz + .10, T('stonewall', 'mgrey'), T('stonewall', 'lgrey'), .10, .03); add(q[::4])
    # 진리의 뜰: 누런 자연석 담
    c = curve([(152.6, -235.6), (153.7, -240.4), (155.9, -246.2)]); q = np.array([c.interpolate(v).coords[0][:2] for v in np.linspace(0, c.length, 22)]); zz = height(*q.T) + .13; wall(mx, q, .46, zz + .78, T('stonewall', 'ochst'), T('stonewall', 'ochst'), 0, 0); add(q[::3])
    # 무지개문 북쪽 보도 바깥 난간, 콰이강의 다리 어귀 난간
    C = (G['concrete'] / 255., G['concrete'] / 255., 0, PNAME['char'] / 255.); W_ = L['regions']['walk'].union(L['regions']['pave']).buffer(.35)
    for l in lines(LineString([rq(s, 8.55) for s in np.arange(36, 61.5, 2.5)]).difference(W_)):          # 보도를 가로지르는 데는 끊는다
        if l.length > 6: q = [np.array(l.interpolate(v).coords[0]) for v in np.linspace(0, l.length, int(round(l.length / 2.4)) + 1)]; rail(mx, [(*p, H(p) + .13) for p in q], 1.0, .022, 2.4); add(q)
    for P in KRAIL: rail(mx, [(*p, H(p) + .13) for p in P], 1.02, .026, 2.2, C); add(P)
    R += court.build(met, wall, rail, T, H); print('정원: 숲 돌계단', n, '단, 담·난간 선', len(R)); return dict(rails=R, posts=[])
KW = (V(-25.7, -23.7), V(-27.9, -45.6)); KD = unit(KW[1] - KW[0]); KRAIL = [[at(KW[0], KD, -.3, s * 1.2), at(KW[0], KD, -2.2, s * 2.2), at(KW[0], KD, -4.4, s * 4.6)] for s in (1, -1)] + [[at(KW[1], KD, .3, s * 1.2), at(KW[1], KD, 2., s * 2.3), at(KW[1], KD, 3.6, s * 4.4)] for s in (1, -1)]
