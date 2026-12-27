"""상징물과 정원·광장에 세울 것(place)과 심을 것(plants). 자리의 틀은 landmark.py(정원)와 plaza.py(광장)가 가진다.
배치는 학교 홈페이지 풍경 사진과 2026 년 캠퍼스 지도를 보고 정했다."""
import numpy as np, math, shapely
from shapely.geometry import Point, Polygon, LineString
from shapely.ops import unary_union
from common import polys, lines
import landmark as L, plaza as PZ, court, terrain
from landmark import at, perp, unit, curve, steps_, slab, rq, V
from plaza import P, Q, UA, VB, DL, NL
ZT = PZ.ZP + .13                                               # 광장 포장 윗면
# ================================================================ 세울 것
class Set:
    def __init__(s, o, dr): s.o, s.dr = o, dr; s.r = np.random.RandomState(41)
    def z(s, p): return float(np.asarray(s.o.hz(float(p[0]), float(p[1]))).ravel()[0])
    def put(s, nm, p, f, z=None, half=None, sc=1., dz=0., c2=0.):
        """앞(-y)이 f 를 보게 세운다. half 를 주면 그 자리를 차지한다"""
        if half is not None: s.o.stamp(s.o.rect(p[0], p[1], s.o.face(f), *half))
        s.o.put(nm, float(p[0]), float(p[1]), s.o.face(f), z=(s.z(p) if z is None else z) + dz, sc=sc, c2=c2)
    def mat(s, nm, X, Y, p, c2=0.): s.o.PLC.setdefault(nm, []).append((np.stack([X, Y, [0, 0, 1.]], 1), tuple(float(v) for v in p), c2))
    def run(s, nms, l, L_=2., side=1, skip=None, zf=None, dz=0.):
        """선을 따라 이어지는 토막(난간·밧줄·사슬): 비탈을 따라 기운다. side=-1 이면 앞뒤를 바꾼다"""
        for g in lines(l):
            n = max(1, int(round(g.length / L_))); q = np.array([g.interpolate(g.length * i / n).coords[0][:2] for i in range(n + 1)]); q = q if side > 0 else q[::-1]; z = np.array([s.z(v) if zf is None else zf(v) for v in q]) + dz
            for a, b, za, zb in zip(q[:-1], q[1:], z[:-1], z[1:]):
                m = (a + b) / 2
                if skip is not None and skip.contains(Point(m)): continue
                X = np.array([*(b - a), zb - za]) / L_; d = unit(b - a); [s.mat(nm, X, np.array([-d[1], d[0], 0.]), (*m, (za + zb) / 2)) for nm in ([nms] if isinstance(nms, str) else nms)]
    def rocks(s, pts, kinds, sc=(.8, 1.2), dz=0., a=None):
        for i, p in enumerate(pts):
            k = kinds[s.r.randint(len(kinds))] if not isinstance(kinds, str) else kinds; k = ('rock0', 'rock4', 'rock5')[s.r.randint(3)] if k == 'rock0' else k; t = s.r.uniform(0, 6.28) if a is None else a + s.r.normal(0, .25); s.put(k, p, (math.cos(t), math.sin(t)), sc=s.r.uniform(*sc), dz=dz)
    def text(s, t, c, d, h, col, lay=None, gap=.16, wd_=2.3):
        """길바닥 글자: c = 가운데, d = 읽는 사람이 가는 방향, h = 글자 길이(가는 방향), wd_ = 전체 폭"""
        import glyphs; r = V(d[1], -d[0]); gl = [glyphs.glyph(ch) for ch in t]; w = [g[2] for g in gl]; k = wd_ / (sum(w) + gap * (len(w) - 1)); x = -wd_ / 2; lay = lay or list(range(16))
        for (Pt, I, wd) in gl:
            for t_ in I: q = np.array([c + r * (x + Pt[i][0] * k) + d * (Pt[i][1] * h) for i in t_]); u, v = q[1] - q[0], q[2] - q[0]; s.dr.add(q if u[0] * v[1] - u[1] * v[0] > 0 else q[::-1], col, None, lay)
            x += (wd + gap) * k
def ring(c, r, n, a0=0., a1=360., k=1.): return [V(c[0] + r * k * math.cos(t), c[1] + r * math.sin(t)) for t in np.radians(np.linspace(a0, a1, n, endpoint=a1 - a0 < 359))]
def outline(g, st):
    e = g.exterior; n = max(3, int(e.length / st)); return [V(*e.interpolate(e.length * i / n).coords[0][:2]) for i in range(n)]
def gardens(s):
    o = s.o; dr = s.dr; W = o.WH; mk = lambda c: (0., 0., 0., o.PNAME[c] / 255.); ALL = list(range(16))
    # ---- 무지개문, 옛 수위실, 꽃밭 길
    zr = s.z(rq(L.AS)); s.put('arch', L.ARCH, L.RU, z=min(s.z(rq(L.AS, 7.25)), s.z(rq(L.AS, -7.25)), zr + .13) - .06); [o.stamp(Point(rq(L.AS, n)).buffer(1.9)) for n in (7.25, -7.25)]; s.put('ghouse', L.GH, (.62, -.78), half=(4., 3.1)); s.put('hplate', rq(67.4, -9.0), unit(L.RU * .5 - L.RN), half=(.8, .4))
    s.text('구정문', rq(L.AS - 9.5, -1.75), L.RU, 2.3, W, o.ROADL); b = rq(L.AS - 13.4, -1.55); r_ = V(L.RU[1], -L.RU[0])
    for q in (((-.09, 0), (.09, 0), (.09, 2.1), (-.09, 2.1)), ((-.72, 1.9), (.09, 1.9), (.09, 2.1), (-.72, 2.1)), ((-1.35, 2.0), (-.72, 1.45), (-.72, 2.55))): dr.add([b + r_ * x + L.RU * y for x, y in q], W, None, o.ROADL)          # 왼쪽 화살표
    p = L.FLP; s.run('ropep', p.parallel_offset(1.12, 'left'), skip=Point(p.coords[0]).buffer(1.5)); s.run('ropep', p.parallel_offset(1.12, 'right')); [s.put('blight', q + perp(d) * 1.45 * (1 if i % 2 else -1), d) for i, (q, d) in enumerate(steps_(p, 7.))]; o.stamp(p.buffer(1.3)); o.stamp(unary_union([L.FLF, L.FLG]))
    # ---- 웅비의 탑
    s.put('utow', L.UT, (.69, -.73), z=L.UZ); o.stamp(L.UP.buffer(.4)); s.put('plaqs', (168.9, -276.9), (.5, .87)); s.run('ropep', L.HY.parallel_offset(2.35, 'left')); o.stamp(L.HY.buffer(2.4))
    # ---- 문창대
    f = unit(np.array(L.MST[8]) - L.MS); s.put('mstone', L.MS, f, half=(4., 2.6)); s.put('mplaq', at(L.MS, f, 3.5, -3.1), f, half=(.7, .4)); s.rocks([at((-14.2, -213.6), unit((5, 2.3)), a, b) for a, b in ((.6, 1.7), (2.1, 2.2), (.9, -1.8), (2.6, -2.1), (-1.2, 1.9), (-1.6, -1.9))], ('rock0', 'rock1'), (.8, 1.15)); s.rocks([q + perp(d) * sd * s.r.uniform(1.2, 1.9) for q, d in steps_(curve(L.MST), 3.1) for sd in ((1,) if s.r.rand() < .5 else (-1,))], ('rock0', 'rock2'), (.7, 1.2)); o.stamp(LineString(L.MST).buffer(1.5))
    # ---- 예원정
    c = V(*L.YC); zc = s.z(c); [s.put('pergc', c, (math.cos(t), math.sin(t)), z=float(np.median([s.z(q) for q in ring(c, 13.9, 9, math.degrees(t) - 34, math.degrees(t) + 34)])) - .02) for t in np.radians((45, 135, 225, 315))]; o.stamp(Point(c).buffer(16.6)); [o.stamp(l.buffer(2.6)) for l in (L.YW, L.YN, L.YS, L.YE)]
    s.put('stn0', (87.6, 266.9), (-.95, -.3), half=(1.2, 1.)); [s.put('bplant', c + [.3, r_], (0, 1)) for r_ in (22., 27.)]; e = L.YS.coords[-1]; s.put('benchs', (e[0], e[1] + 1.0), (.09, 1.)); [s.put('blight', q + perp(d) * 2.1, d) for q, d in steps_(L.YW, 7.5)]
    # ---- 민주언덕
    H, A = L.HC, L.HA; hp = lambda a, n: at(H, A, a, n); zt = L.HZ; o.stamp(L.HF); s.put('s1016', L.HS, (.47, -.88), z=zt); s.put('ringw', L.HB, A, z=s.z(L.HB) - .04); s.put('let0', hp(9.7, -4.4), A); s.put('stn1', hp(3.35, 0), A, sc=.95); s.put('stn2', hp(-1.6, 3.2), unit(perp(A) + A * .3), sc=.8); s.put('rock0', hp(-2.4, -2.6), A, sc=.9)
    [s.put('blight', q, A) for q in ring(H, 7.35, 9, 20, 380)]; [s.put('blight', q + perp(d) * 1.1, d) for q, d in steps_(LineString([hp(5.6, 5.4), (124.4, 218.6)]), 4.2)]
    s.rocks([hp(a, n) for a in (8.9, 9.8, 10.7, 11.6) for n in (1.72, -1.72)], ('rock0', 'rock2'), (.75, 1.05)); s.rocks([hp(11.0, n) for n in np.arange(3.2, 11.5, 1.9)], 'rock1', (.85, 1.1), a=float(np.arctan2(A[1], A[0]))); s.rocks([hp(9.7, n) for n in np.arange(4.1, 10.5, 2.0)], ('rock1', 'rock0'), (.75, 1.), a=float(np.arctan2(A[1], A[0]))); s.rocks([hp(11.2, n) for n in np.arange(-3., -9., -2.1)], 'rock1', (.7, .95), a=float(np.arctan2(A[1], A[0])))
    e0, e1 = V(125, 208.1), V(160, 189.6); u = unit(e1 - e0); n = perp(u); ln_ = float(np.hypot(*(e1 - e0))); [s.rocks([e0 + u * a + n * (b + s.r.normal(0, .12)) for a in np.arange(.9 + 1.2 * j, ln_, 2.75)], ('rock3', 'rock1'), (.72, .95), a=float(np.arctan2(-n[1], -n[0]))) for j, b in enumerate((.9, 2.5))]
    R_ = np.arange(L.HR - 2.40, L.HR - .02, .235); G_ = [mk(k) for k in ('bright', 'lgrey', 'mgrey', 'dgrey')]
    for i, r0 in enumerate(R_):                               # 고리 길의 얼룩덜룩한 벽돌
        m = int(2 * math.pi * r0 / .62)
        for j in range(m):
            k = s.r.rand()
            if k < .38: continue
            t0, t1 = [(j + (i % 2) * .5 + v) * 2 * math.pi / m for v in (.012, .988)]; q = [H + r_ * V(math.cos(t), math.sin(t)) for r_, t in ((r0 + .006, t0), (r0 + .229, t0), (r0 + .229, t1), (r0 + .006, t1))]; dr.add(q[::-1], G_[1 if k < .58 else 2 if k < .84 else 3], None, ALL)
    # ---- 조각공원
    X = unary_union([LineString(q).buffer(1.4) for q in L.SCP]); [s.run('chainp', curve(q, 5).parallel_offset(1.12, sd).difference(unary_union([curve(q2, 5).buffer(1.35) for q2 in L.SCP if q2 is not q])), skip=o.R['walk'].buffer(.5)) for q in L.SCP[:6] for sd in ('left', 'right')]; o.stamp(X)
    for nm, p, f in (('sculp0', (138.6, 103.2), (-.7, -.7)), ('sculp0', (163.2, 98.2), (-.9, -.2)), ('sculp1', (152.6, 109.4), (-.6, -.8)), ('sculp2', (131.6, 110.2), (.2, -1)), ('sculp2', (178.4, 103.6), (-1, 0))): s.put(nm, p, unit(f), half=(.9, .9))
    s.rocks([(143.2, 110.3), (144.6, 109.5), (150.4, 102.2), (151.6, 103.3), (157.4, 110.2), (134.4, 101.), (128.3, 104.6), (165.5, 101.6), (159., 97.4), (140.2, 95.2), (172.6, 107.4)], ('rock0', 'rock1', 'rock2'), (.7, 1.1)); s.put('perg', (161.6, 122.), unit((.27, -.96)), half=(3.1, 1.6)); s.put('nboard', (168.4, 119.4), unit((.27, -.96)), half=(1.3, .5)); [s.put('benchw', p, unit(f), half=(.95, .42)) for p, f in (((149.6, 116.4), (-.3, -1)), ((129.9, 100.4), (-.2, -1)), ((156.6, 98.4), (.3, -1)))]
    # ---- 새벽뜰
    f = L.DU; d = lambda a, b: at(L.DO, f, a, b); s.put('let1', d(-.95, .6), f); [s.put('benchw', d(-1.5, b), f, half=(.95, .42)) for b in (-4.6, 5.4)]; s.rocks([d(-1.1, b) for b in (-7.4, -6.3, 3.3, 7.6)] + [d(-3.4, -5.4), d(-4.2, -4.6), d(-3.9, 4.4)], ('rock0', 'rock1', 'rock2'), (.7, 1.)); [s.put('labels', d(a, b), f) for a, b in ((4.2, -3.), (7.4, 2.6), (10.6, -2.2), (10.4, 5.2), (7., -6.4))]; o.stamp(L.DG)
    # ---- 진리의 뜰
    po = L.PO; s.put('let2', (143.6, -239.2), (1., -.2), half=(2.4, .3)); s.rocks([q for q in outline(po, 1.25)], ('rock0', 'rock1', 'rock0', 'rock2'), (.75, 1.15), dz=.02); s.rocks([(131.2, -257.6), (133.8, -255.6), (134.4, -258.8)], 'rock2', (.8, 1.2), dz=-.05); s.rocks([q + perp(t) * sd * s.r.uniform(.75, 1.15) for q, t in steps_(L.JS, 1.5) for sd in (1, -1)], ('rock0', 'rock2', 'rock2'), (.6, 1.)); s.rocks([(140.2, -252.8), (141.6, -253.8), (127.2, -246.6), (128.4, -247.4), (146.6, -233.4), (145.2, -232.6), (119., -237.), (112.4, -246.2)], ('rock1', 'rock3', 'rock0'), (.7, 1.05)); s.rocks(outline(L.PO2.buffer(.35), 1.05), ('rock0', 'rock1', 'rock0', 'rock2'), (.7, 1.05), dz=.02); s.rocks([(145.6, -248.2), (147.4, -250.2)], 'rock2', (.8, 1.1), dz=-.04)
    s.put('tdeck', (131.6, -252.4), (.1, -1.), half=(1.7, 1.3)); [s.put('blight', q + perp(t) * (1.25 if i % 2 else -1.25), t) for l in L.JP for i, (q, t) in enumerate(steps_(l, 7.5))]; s.run('ropep', curve([(152.8, -262.6), (159.6, -269.9), (165.8, -273.4)]).parallel_offset(1.25, 'left')); s.put('plaqs', (127.6, -249.6), (-.2, -1.)); [s.put('benchw', p, unit(f_), half=(.95, .42)) for p, f_ in (((123.2, -230.4), (-1, .1)), ((139.8, -249.2), (-.5, -1)), ((112.8, -248.4), (.4, -1)))]; [o.stamp(l.buffer(1.4)) for l in L.JP]; o.stamp(po.buffer(1.5)); o.stamp(L.PO2.buffer(1.5)); o.stamp(L.JS.buffer(1.4)); [o.stamp(b) for b in L.JB]
    # ---- 미리내, 사유의 길, 미리마루, 콰이강의 다리, 해울못
    for l, w, n_ in ((L.MR, 1.75, 1.35), (L.MQ, 1.15, 1.5)): s.rocks([q + perp(t) * sd * (w + s.r.uniform(-.1, .35)) for q, t in steps_(l, n_) for sd in (1, -1)], ('rock0', 'rock1', 'rock0', 'rock2'), (.75, 1.15)); s.rocks([q + perp(t) * s.r.uniform(-.55, .55) * w for q, t in steps_(l, 2.2)], ('rock2', 'rock0'), (.55, .95), dz=-.10); o.stamp(l.buffer(w + 1.))
    m = L.MP; s.run('ropep', m.parallel_offset(1.05, 'left').intersection(Point(0, 0).buffer(98)), skip=L.MR.buffer(2.1)); [s.put('blight', q + perp(t) * -1.2, t) for q, t in steps_(m, 8.)]; o.stamp(m.buffer(1.3)); [s.put('plaqs', q, f_) for q, f_ in ((at((101.4, -18.2), unit((-1, .15)), 0, -1.5), V(1., .1)), (V(-6.6, 19.6), V(-.6, .8)))]
    s.run('wrail', L.WR, side=-1); w = L.WR.interpolate(.45, normalized=True).coords[0]; t = unit(np.array(L.WR.coords[-1]) - np.array(L.WR.coords[1])); n = perp(t); n = n if n[1] > 0 else -n; s.put('mirisgn', np.array(w) + n * .75, n); s.put('blamp', np.array(w) + n * .7 + t * 5.6, n); s.put('blamp', np.array(w) + n * .7 - t * 13., n); s.put('plaqs', np.array(w) - n * .55 + t * 2.2, n)
    [s.put('blamp1', at(L.KW[i], L.KD, a, b), L.KD) for i, a in ((0, -.45), (1, .45)) for b in (1.42, -1.42)]
    w = min(polys(o.R['water']), key=lambda g: g.distance(L.POND)); s.rocks(outline(w.buffer(.35), 1.3), ('rock0', 'rock1', 'rock2', 'rock0'), (.75, 1.2)); q = V(*w.centroid.coords[0]); e = V(*w.exterior.interpolate(w.exterior.project(Point(q + [9, 6]))).coords[0]); f = unit(q - e); s.put('tdeck', e - f * 1.35, f, half=(1.7, 1.3)); s.put('plaqs', e - f * .9 + perp(f) * 3.2, -f); o.stamp(w.buffer(1.5))
def plazaset(s):
    o = s.o; dr = s.dr; W, Y = o.WH, o.YE; ALL = list(range(16)); G_ = o.G_; mk = lambda c, f=0.: (0., f / 255., 0., o.PNAME[c] / 255.); up = lambda nm, p, f, z=ZT, **k: s.put(nm, p, f, z=z, **k)
    # 시계탑: 열린 쪽이 북동
    up('clockt', PZ.K, (.636, .772)); o.stamp(Point(PZ.K).buffer(PZ.KR))
    # 승강기 탑, 계단실
    [up(n, P(4.4, -1.4), VB) for n in ('ltn', 'ltng')]; [s.put(n, P(PZ.SA0 + 1.45, PZ.SB[0]), VB, z=PZ.ZB) for n in ('lts', 'ltsg')]; [up(n, PZ.BO, PZ.BD) for n in ('pbs', 'pbsg')]; [up(n, PZ.BN, VB) for n in ('pbn', 'pbng')]
    # 진입로 옹벽 위 유리 난간, 정문
    zt = lambda q: float(PZ.fall(PZ.st(q)[0])[0]) + .43
    for g in (1, -1): s.run(('gbal', 'gbalg'), LineString([Q(1., g * (PZ.HW + PZ.WT / 2)), Q(PZ.SE - 2.8, g * (PZ.HW + PZ.WT / 2))]), zf=zt)
    for g in (1, -1): p = Q(PZ.SE + 1.95, g * (PZ.HW + 1.62)); X = -NL * g; o.PLC.setdefault('gatep', []).append((np.stack([[*X, 0], [*perp(X), 0], [0, 0, 1.]], 1), (*map(float, p), s.z(Q(PZ.SE + 1.2, g * (PZ.HW - 1))) + .02), 0.)); o.stamp(Point(p).buffer(2.1))
    s.put('gbox', Q(84.6, -15.4), DL, half=(1.8, 1.6)); [s.put('stbol', Q(90.6, t), DL) for t in (*np.arange(-12.9, -17.6, -1.35), *np.arange(12.9, 16.6, 1.35), -7.2, 7.4)]
    # 진입로: 차단기, 정산소, 안내판, 화살표, 빗금
    s.put('bbooth', Q(19.4, 0), NL, half=(1.0, 1.6)); s.put('gsign', Q(65.4, 0), DL)
    for g, s0 in ((1, 22.6), (-1, 16.4)): X = NL * g; o.PLC.setdefault('bgate', []).append((np.stack([[*X, 0], [*perp(X), 0], [0, 0, 1.]], 1), (*map(float, Q(s0, .62 * g)), s.z(Q(s0, 1.6 * g)) + .0), 0.))
    [dr.add(o.quad(Q(v, -3.7 * 1), DL, 1.25, 3.4), o.DC(), o.cellm(0, 0, 256, 512)) for v in (28., 50.)]; [dr.add(o.quad(Q(v, 4.0), -DL, 1.25, 3.4), o.DC(), o.cellm(0, 0, 256, 512)) for v in (34., 58.)]
    for i in range(7): x = 9.2 + i * 1.05; h = .12 + i * .13; [dr.add([Q(x, 0), Q(x + .42, 0), Q(x + .42 + .55, g * h), Q(x + .55, g * h)][::g], Y, None, o.ROADL) for g in (1, -1)]
    for g in (1, -1): o.strip(dr, LineString([Q(9., g * .10), Q(17., g * 1.12), Q(68., g * 1.12), Q(71., 0)]), .12, Y)
    [o.strip(dr, LineString([Q(2, t), Q(71.5, t)]), .12, W) for t in (-6.2, 7.0)]
    # 남쪽 찻길: 줄무늬 과속방지턱, 횡단보도, 화단 둘레 차선, 화살표
    mq = L.mq; q4 = lambda s0, s1, t0, t1, sk=0.: [mq(s0, t0), mq(s1, t0), mq(s1 + sk, t1), mq(s0 + sk, t1)]; ccw = lambda q: q if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) > 0 else q[::-1]
    for i in range(18): t = -3.0 + i * .47; dr.add(ccw([mq(12.2, t), mq(15.6, t + 1.0), mq(15.6, t + 1.47), mq(12.2, t + .47)]), Y if i % 2 else W, None, o.ROADL)
    [dr.add(ccw(q4(18.6, 22.6, t, t + .45)), W, None, o.ROADL) for t in np.arange(-2.95, 5.2, .9)]; [dr.add(ccw(q4(s_, s_ + .4, *t)), W, None, o.ROADL) for s_, t in ((25.0, (-3.0, .5)), (10.6, (1.9, 5.0)))]
    o.strip(dr, LineString([mq(25.6, 1.2), mq(28.6, -.05), mq(71.6, -.05), mq(75.5, 1.0)]), .13, Y); o.strip(dr, LineString([mq(25.6, 1.2), mq(28.6, 2.45), mq(71.6, 2.45), mq(75.5, 1.4)]), .13, Y); [o.strip(dr, LineString([mq(19, t), mq(74, t * .98)]), .12, Y) for t in (-2.92, 5.42)]
    [dr.add(o.quad(mq(s_, t), d, 1.25, 3.4), o.DC(), o.cellm(0, 0, 256, 512)) for s_, t, d in ((36., -1.5, L.MDR), (58., -1.5, L.MDR), (33.5, 3.9, -L.MDR), (56., 3.9, -L.MDR))]; dr.add(o.quad(mq(44., 3.9), -L.MDR, 1.5, 2.6), o.DC(), o.cellm(0, 512, 256, 768)); s.put('s30', mq(29.6, 1.2), -L.MDR); s.put('scross', mq(18.0, 6.9), L.MDR)
    # 등, 조명 기둥, 돌의자, 쉼터
    [up('tlamp', p, (0, -1), half=(.3, .3)) for p in ((316.1, -195.3), (337.5, -200.1), (298.5, -194.5), (289.7, -221.1), (340., -182.2))]; [s.put('tlamp', p, (0, -1), half=(.3, .3)) for p in ((351.6, -196.4), (357., -204.5), (373., -208.5), (392., -213.))]; [up('blight', p, VB) for p in ((276.1, -184.), (290., -188.4))]; c = P(PZ.FL / 2, PZ.FW / 2); [s.put('floodp', p, unit(c - np.array(p)), half=(.4, .4)) for p in ((260.4, -197.3), (271.3, -166.3), (214.1, -183.2), (225.6, -152.1))]
    for p, w, k in PZ.PITS:
        o.stamp(Point(p).buffer(1.3))
        if k == 'b': [up('blkb', np.array(p) + d * 1.52, d, half=(.85, .3)) for d in (UA, -UA, VB, -VB)]
    [up('gshel', p, VB, half=(2.8, 1.7)) for p in ((311.6, -153.4), (322.95, -155.4))]; up('nsign', Q(-11.4, -4.), VB * .4 - UA, half=(2.2, .4))
    [up('benchs', p, f, half=(.95, .42)) for p, f in ((P(11., 88.), -VB), (P(23., 88.), -VB), (P(46., 95.), VB), (P(52., 95.), VB))]; [up('bins', p, f, half=(.7, .32)) for p, f in ((P(17., 88.), -VB), (P(44., 81.), VB), (P(-7.6, 40.), UA))]
    # 운동장: 줄, 골대, 북동쪽 가장자리 그물
    T_ = list(range(16)); q = lambda a, b: P(a, b); ln = lambda c, w=.10, st=3.: o.strip(dr, LineString([q(*v) for v in c]), w, W, st, None, T_); a0, a1, b0, b1 = 2.6, PZ.FL - 2.6, 2.6, PZ.FW - 2.6; am, bm = (a0 + a1) / 2, (b0 + b1) / 2; ln([(a0, b0), (a1, b0), (a1, b1), (a0, b1), (a0, b0)]); ln([(am, b0), (am, b1)]); arc = lambda ca, cb, r, t0, t1, n=28: [(ca + r * math.cos(t), cb + r * math.sin(t)) for t in np.linspace(t0, t1, n)]; ln(arc(am, bm, 6., 0, 2 * math.pi, 37), .10, .8)
    for e, g in ((a0, 1), (a1, -1)): ln([(e, bm - 12), (e + g * 9.5, bm - 12), (e + g * 9.5, bm + 12), (e, bm + 12)]); ln([(e, bm - 5.5), (e + g * 3.6, bm - 5.5), (e + g * 3.6, bm + 5.5), (e, bm + 5.5)]); up('fgoal', q(e - g * .05, bm), UA * g, half=(1.7, 1.1))
    s.run(('tnet3', 'tnet3g'), LineString([P(1., PZ.FW + .7), P(37., PZ.FW + .7)]), 3., zf=lambda v: ZT); s.run(('tnet3', 'tnet3g'), LineString([P(44., PZ.FW + .7), P(74., PZ.FW + .7)]), 3., zf=lambda v: ZT)
    # 농구 코트 둘: 줄, 골대
    for a0, a1, b0, b1 in PZ.COURTS:
        am, bm = (a0 + a1) / 2, (b0 + b1) / 2; hb, ha = 13.4, 7.3; ln([(am - ha, bm - hb), (am + ha, bm - hb), (am + ha, bm + hb), (am - ha, bm + hb), (am - ha, bm - hb)], .06); ln([(am - ha, bm), (am + ha, bm)], .06); ln(arc(am, bm, 1.8, 0, 2 * math.pi, 25), .06, .35)
        for g in (1, -1): e = bm - g * hb; ln([(am - 2.45, e), (am - 2.45, e + g * 5.8), (am + 2.45, e + g * 5.8), (am + 2.45, e)], .06); ln(arc(am, e + g * 5.8, 1.8, 0, math.pi) if g > 0 else arc(am, e + g * 5.8, 1.8, math.pi, 2 * math.pi), .06, .35); ln([(am + 6.6 * math.sin(t), e + g * (1.58 + 6.6 * math.cos(t))) for t in np.linspace(-1.36, 1.36, 22)], .06, .7); up('hoopo', P(am, e + g * 1.2), VB * g, half=(.4, 1.0))
    # 벽돌 마당에 박힌 밝은 벽돌 두 장짜리 무늬
    hull = Polygon(PZ.HULL).buffer(-.6); LB = [G_['paver_red']]; B = mk('inlay')
    for i, a in enumerate(np.arange(-10., 118., 2.7)):
        for b in np.arange(0. + (i % 2) * 1.1, 128., 2.2):
            c = P(a, b)
            if hull.contains(Point(c)): dr.add([c + UA * x + VB * y for x, y in ((-.10, -.20), (.10, -.20), (.10, .20), (-.10, .20))], B, None, LB)
    # 줄무늬 비탈 아래 모퉁이의 흰 말뚝, 비탈 위 경고띠
    [s.put('stbol', p, (0, -1)) for p in ((326.6, -255.2), (329.6, -256.4), (332.6, -255.6))]
def place(o, dr):
    """세울 것을 모두 놓는다. 돌려주는 값: 이동 메뉴에 쓰는 자리"""
    s = Set(o, dr); gardens(s); plazaset(s); court.place(s, o, dr); [s.mat(f'wat{i}', np.array([1., 0, 0]), np.array([0, 1., 0]), c) for i, (c, _) in enumerate(waters(o.R, o.hz))]; return dict(arch=[float(v) for v in L.ARCH], clock=[float(v) for v in PZ.K], gate=[float(v) for v in Q(PZ.SE + 1.95, 0)])
# ================================================================ 물 표면(비치는 소품 wat0..wat5)
def waters(R, hz):
    """[(원점, [(점들, 삼각형, uv, 흐르는가)])] 못은 평평한 판, 개울은 바닥을 따라가는 띠"""
    from glyphs import tri; from scipy.ndimage import gaussian_filter1d
    def still(g, up=.24): c = np.array(g.representative_point().coords[0][:2]); z = float(np.asarray(hz(*c)).ravel()[0]) + up; Pt, I = tri(g.buffer(.30).simplify(.08)); return np.c_[Pt, np.full(len(Pt), z)], I, Pt, 0
    def flow(l, hw, up, s0=0., s1=None):
        s1 = s1 or l.length; m = max(2, int((s1 - s0) / 1.1)); s = np.linspace(s0, s1, m + 1); c = np.array([l.interpolate(v).coords[0][:2] for v in s]); z = np.array([min(float(np.asarray(hz(*(q + o))).ravel()[0]) for o in ((0, 0), (.25, 0), (-.25, 0), (0, .25), (0, -.25))) for q in c]); z = np.minimum.accumulate(gaussian_filter1d(z, 1.2, mode='nearest')) + up; d = np.gradient(c, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; k = len(c); i = np.arange(k - 1)
        return np.r_[np.c_[c - n * hw, z], np.c_[c + n * hw, z]], np.r_[np.c_[i, i + 1, i + k + 1], np.c_[i, i + k + 1, i + k]], np.r_[np.c_[s, 0 * s - hw], np.c_[s, 0 * s + hw]], 1
    w = sorted(polys(R['water']), key=lambda g: g.distance(L.POND)); h = L.MR.length * .5; S = [[still(L.PO, .30), still(L.PO2, .27), flow(L.JS, .62, .06, 0, L.JS.length - 2.2)], *[[(lambda c: flow(c[0], c[1] + .12, .20) if c else still(g))(terrain.channel(g))] for g in w[:3]], [flow(L.MR, 1.45, .13, 0, h), flow(L.MQ, .85, .10)], [flow(L.MR, 1.45, .13, h)]]; o = []
    for q in S: P_ = np.concatenate([v[0] for v in q]); c = np.array([*((P_[:, :2].min(0) + P_[:, :2].max(0)) / 2), P_[:, 2].min()]); o.append((c, [(p - c, np.asarray(i), np.asarray(u, float), f) for p, i, u, f in q]))
    return o
NW = 6
# ================================================================ 심을 것
def comp(R, p, kinds=('grass', 'grass2', 'forest', 'gd_bed', 'gd_sand', 'gd_peb', 'gd_riv', 'gd_mix', 'gd_slab', 'gd_slate', 'pz_br')):
    """p 가 든 녹지 덩어리"""
    g = unary_union([R[k].buffer(.12) for k in kinds if k in R]); return next(q for q in polys(g) if q.distance(Point(p)) < 1.)
def deck(): (a0, a1), b = PZ.DECK; return Polygon([PZ.P(a0, b[0] + 6.), PZ.P(a1, b[0] + 6.), PZ.P(a1, b[2] - .6), PZ.P(a0, b[2] - .6)])          # 승강기 탑과 구름다리
def zones(R):
    """옛 나무를 모두 걷어 내는 곳"""
    return unary_union([PZ.zone().buffer(.8), deck().buffer(4.4), court.BLOCK.buffer(.5), PZ.qst(-7, 92, -20, 20), comp(R, L.YC), L.HF.buffer(1.), L.SCB.intersection(comp(R, (140, 104)).buffer(.5)), L.DG.buffer(1.2), comp(R, (128, -262)), L.UP.buffer(3.4), L.USN[0].buffer(2.2), Point(L.ARCH).buffer(11.5), LineString([rq(40, 5.2), rq(63, 5.2), rq(86, 6.)]).buffer(2.2), LineString([rq(44, -5.4), rq(63, -5.2), rq(84, -7.)]).buffer(2.4), unary_union([L.FLF, L.FLG]).buffer(1.6), L.FLP.buffer(2.6), Point(L.GH).buffer(5.6), *L.BAM, LineString(L.MST).buffer(1.9), Point(L.MS).buffer(6.), L.MR.buffer(2.5), L.MQ.buffer(1.8), L.MP.buffer(1.5), L.WR.buffer(1.1), L.POND.buffer(9.5), LineString([L.KW[0], L.KW[1]]).buffer(2.6)])
def plants(R):
    """[(종류, x, y, 크기, 방향, 바닥에서 더 올리는 높이)]"""
    import trees; from plant import poisson
    r = np.random.RandomState(77); T = []; hard = unary_union([R[k].buffer(.25) for k in ('road', 'walk', 'steps', 'pave', 'apron', 'ramp', 'pz_wall', 'gd_sand', 'gd_slab', 'gd_slate', 'gd_mix', 'gd_peb', 'gd_riv', 'pz_br') if k in R]); shapely.prepare(hard); LOW = trees.LOW
    def tr(k, p, s=1., a=None, dz=0.): T.append((k, float(p[0]), float(p[1]), s, r.uniform(0, 6.28) if a is None else a, dz))
    def fill(P_, d, kinds, w=None, s0=.85, s1=1.15, free=None):
        for g in polys(P_ if free is None else P_.difference(free)):
            if g.area < .8 * d * d: continue
            q = poisson(g, d, r); k = r.choice(len(kinds), len(q), p=None if w is None else np.array(w) / sum(w)); [tr(kinds[i], v, r.uniform(s0, s1)) for i, v in zip(k, q)]
    def row(l, st, k, s=1., off=0., jit=0., turn=0., dz=0., skip=None):
        for g in lines(l):
            for q, d in steps_(g, st):
                v = q + perp(d) * off + r.normal(0, jit + 1e-9, 2)
                if skip is None or not skip.contains(Point(v)): tr(k, v, s * r.uniform(.94, 1.06), float(np.arctan2(d[1], d[0])) + turn + (math.pi if r.rand() < .5 else 0), dz)
    # ---- 무지개문 둘레: 대숲, 소나무, 유채밭, 벚나무
    fl = unary_union([L.FLF, L.FLG]).difference(unary_union([Point(L.GH).buffer(4.9), Point(L.CT).buffer(1.6)])).buffer(-.55); fill(fl, 1.62, ['rape1'], s0=.92, s1=1.12); [fill(b.buffer(-.4), 1.75, ['bamboo1'], s0=1.0, s1=1.45, free=hard) for b in L.BAM]; tr('cherry2', L.CT, 1.02, 1.1)
    for p, k, v in (((247.5, -352.5), 'pine1', 1.05), ((244.6, -346.6), 'pine2', .95), ((241.4, -341.6), 'pine1', .95), ((251.6, -349.4), 'zelkova2', .7), ((237.2, -339.2), 'pine2', 1.05), ((245.9, -359.5), 'cedar1', .62), ((282.6, -335.4), 'cedar1', .55), ((268.6, -318.6), 'zelkova2', .85)): tr(k, p, v)
    row(LineString([rq(41, -7.6), rq(55, -7.4)]), 1.9, 'bamboo1', 1.2, jit=.25)
    # ---- 웅비의 탑: 수국 언덕, 소나무
    fill(L.JB[1].buffer(-.35), .98, ['hydr1'], s0=.95, s1=1.2); [tr(k, p, v) for p, k, v in (((165.6, -282.3), 'pine2', .95), ((160.4, -279.9), 'pine1', 1.1), ((155.2, -277.6), 'pine2', 1.05), ((171.6, -276.9), 'maple1', .9), ((149.6, -273.6), 'zelkova2', .85))]; row(L.HY.parallel_offset(3.1, 'left'), .95, 'shrub1', .62, jit=.1); q = [q for q in ring(L.UT, 2.6, 7, 100, 300)]; [tr('shrub1', p, .62) for p in q if L.UI.buffer(-.6).contains(Point(p))]
    # ---- 문창대: 돌계단 둘레의 빽빽한 덤불
    m = LineString(L.MST); fill(m.buffer(4.2).difference(m.buffer(1.45)), 1.55, ['shrub1'], s0=.7, s1=1.35, free=hard); fill(Point(L.MS).buffer(8.).difference(Point(L.MS).buffer(4.4)).difference(m.buffer(2.)), 1.7, ['shrub1'], s0=.8, s1=1.4, free=hard)
    # ---- 예원정
    c = V(*L.YC); y = lambda *a: c + V(*a); [tr('shrub1', q, .55) for q in ring(c, 11.0, 66)]
    for t in (45, 135, 225, 315):                             # 시렁을 덮은 등나무
        for a in np.linspace(t - 32.4, t + 32.4, 8): q = c + 13.9 * V(math.cos(math.radians(a)), math.sin(math.radians(a))); tr('wist1', q, r.uniform(.97, 1.06), math.radians(a) + math.pi / 2 + r.normal(0, .03), 2.62)
    for o_ in (2.55, -2.55): row(L.YW, 1.75, 'shrub1', 1.18, o_, skip=Point(c).buffer(16.8))
    row(L.YN, 2.0, 'shrub1', 1.25, 3.0, skip=Point(c).buffer(17.)); row(L.YS, 1.8, 'shrub1', 1.1, 2.6, skip=Point(c).buffer(16.6)); row(L.YS, 1.8, 'shrub1', 1.1, -2.6, skip=Point(c).buffer(16.6))
    for l in L.AZL: row(l, .92, 'azalh1', 1.12, 0., .04); row(l, .92, 'azalh1', 1.05, .62, .04)
    for k, p, v in (('zelkova2', (116.5, 289.), .9), ('ginkgo1', (123.6, 295.5), .8), ('zelkova1', (131., 291.), .72), ('cedar1', (127., 283.4), .66), ('cedar1', (134.2, 284.), .6), ('pine1', (129.6, 275.2), 1.), ('zelkova2', (136., 275.), .8), ('cedar1', (134.8, 264.8), .58), ('maple1', (126.6, 257.), 1.05), ('pine1', (124.2, 247.4), .95), ('zelkova2', (97., 290.6), .9), ('zelkova1', (87.4, 286.4), .66), ('cherry2', (79.6, 278.), .82), ('maple1', (91.6, 278.8), 1.), ('ginkgo1', (70.6, 267.), .8), ('zelkova2', (63.6, 257.), .8), ('pine1', (77.6, 237.6), .95), ('cedar1', (92.6, 233.6), .55), ('cherry1', (101., 230.6), .85), ('maple1', (112.4, 234.4), 1.1), ('pine2', (86.4, 240.6), .85), ('maple1', (118.4, 241.), 1.0), ('mapler1', (84.8, 248.4), .95), ('zelkova2', (109.6, 299.6), .7)): tr(k, p, v)
    for p in ((126.4, 268.8), (128.9, 271.4), (124.3, 273.), (131.8, 268.4), (124.2, 278.2), (121.6, 282.4), (129.4, 263.4), (113.2, 282.4), (113.6, 286.2), (120.6, 251.4), (117.4, 247.2), (72.8, 257.8), (76.4, 262.), (95.4, 243.2), (99.6, 240.4)): tr('shrub1', p, r.uniform(1.9, 2.7))
    # ---- 민주언덕
    H, A = L.HC, L.HA; hp = lambda a, n: at(H, A, a, n); tr('ginkgo1', L.HB, 1.18, .4); [tr('hedge1', q, .52, math.radians(t) + math.pi / 2) for t in np.arange(0, 360, 13.4) for q in [H + V(math.cos(math.radians(t)), math.sin(math.radians(t))) * 4.05]]; st = L.HS; f = unit((.47, -.88)); g = perp(f); [tr('hedge1', st + f * a + g * b, .8, float(np.arctan2(*(f if abs(b) > 2 else g)[::-1]))) for a, b in [(-2.35, v) for v in (-1.9, -1.1, -.3, .5, 1.3, 2.0)] + [(v, w) for w in (2.35, -2.35) for v in (-1.8, -1., -.2, .6, 1.4)]]
    for k, p, v in (('mapler1', hp(8., 10.), 1.1), ('maple1', hp(7.4, -6.6), 1.05), ('maple1', hp(-9.4, 4.4), 1.0), ('zelkova2', (160.4, 204.8), .86), ('mapler1', (133.4, 208.2), 1.), ('zelkova2', (167.6, 200.), .8), ('cherry1', (173., 192.6), .85), ('pine1', (176.6, 187.2), .8), ('maple1', (126.4, 211.8), .9), ('maple1', (155.6, 210.8), .95), ('zelkova2', (152.4, 198.2), .78), ('mapler1', (163., 194.), .95)): tr(k, p, v)
    fr = unary_union([L.HT.buffer(.5), Point(L.HB).buffer(3.4), LineString([hp(8, 0), hp(12.5, 0)]).buffer(2.4), LineString([hp(9.7, -2.2), hp(9.7, -6.9)]).buffer(.8), curve([(135.4, 210.2), (130.4, 212.6), (125.6, 216.8), (122.6, 219.6)]).buffer(1.1)]); fill(L.HF.buffer(-.5), 1.5, ['shrub1', 'azal1', 'hedge1'], [.7, .1, .2], .65, 1.05, free=unary_union([fr, hard]))
    # ---- 조각공원
    for k, p, v in (('pine1', (134.8, 104.6), .9), ('cedar1', (155.4, 104.6), .6), ('maple1', (166.4, 109.6), 1.2), ('zelkova2', (141.8, 118.), .74), ('cherry1', (123.4, 113.2), .85), ('zelkova2', (124.4, 93.4), .85), ('cherry2', (138.6, 90.), .85), ('pine2', (149.6, 92.), .9), ('ginkgo1', (158.4, 90.6), .78), ('maple1', (144.4, 104.4), .9), ('pine1', (177.6, 112.), .8), ('cherry1', (181.6, 95.6), .8), ('zelkova1', (172., 124.), .72), ('cedar1', (150.6, 128.6), .55), ('maple1', (178.4, 121.6), 1.), ('pine2', (131.2, 90.2), .8)): tr(k, p, v)
    sc = unary_union([LineString(q).buffer(1.9) for q in L.SCP]); [tr('shrub1', p, r.uniform(.9, 1.35)) for p in ((130.4, 107.), (136.6, 109.6), (149.6, 111.2), (154.2, 98.6), (160.2, 106.6), (142.6, 101.6), (127.4, 94.6), (134.4, 93.8), (145.2, 93.6), (163.6, 95.8), (170.2, 98.4), (175.2, 106.4), (139.6, 111.4), (157.2, 118.2), (150.4, 121.4), (164.2, 116.6))]; row(LineString([(121., 89.4), (133., 86.4), (146., 83.8), (156., 85.6)]), .95, 'hedge1', 1.0); f = unit((.27, -.96)); g = perp(f); [tr('wist1', V(161.6, 122.) + g * b, .84, float(np.arctan2(g[1], g[0])), 2.56) for b in (-2., 0., 2.)]
    # ---- 새벽뜰: 위 큰 나무, 아래 꽃밭 줄
    d = lambda a, b: at(L.DO, L.DU, a, b); [tr(k, d(a, b), v) for k, a, b, v in (('zelkova1', -4.6, -6.2, .78), ('zelkova2', -7.6, -1.4, .85), ('ginkgo1', -5.2, 7.6, .8), ('zelkova2', -9.6, 5., .8), ('pine2', -10.4, -3.8, .85), ('cherry1', 15.4, -8.4, .7), ('zelkova2', 15.8, 8.6, .7))]; bed = R['gd_bed'].intersection(L.DG).buffer(-.45)
    for i, a in enumerate(np.arange(1.1, 13.4, 1.05)):
        k, v = (('shrub1', .62), ('shrub1', .5), ('azalm1', .5), ('shrub1', .42), ('azal1', .46), ('shrub1', .40), ('rape1', .5), ('azalm1', .46), ('shrub1', .4), ('azal1', .5), ('hydr1', .5), ('shrub1', .42))[i % 12]
        for b in np.arange(-8.6, 11., .95 if k != 'rape1' else 1.1):
            p = d(a + r.normal(0, .06), b + r.normal(0, .10))
            if bed.contains(Point(p)) and r.rand() < .9: tr(k if r.rand() < .85 else 'shrub1', p, v * r.uniform(.85, 1.2))
    fill(slab(L.DO, L.DU, -2.6, -.6, -8.4, 10.6).intersection(L.DG.buffer(-.8)), 1.35, ['shrub1'], s0=.45, s1=.7)
    # ---- 진리의 뜰: 키 큰 소나무와 활엽수, 물가 꽃
    J = comp(R, (128, -262)); keep = unary_union([l.buffer(1.7) for l in L.JP] + [L.PO.buffer(2.6), L.PO2.buffer(1.5), L.JS.buffer(1.5), L.HY.buffer(2.9), L.JB[0].buffer(1.2), LineString([(143.6, -236.4), (143.8, -242.2)]).buffer(1.4), Point(131.6, -252.4).buffer(2.4), hard]); q = poisson(J.buffer(-1.6).difference(keep), 6.4, r); ks = ['pine2', 'zelkova1', 'maple1', 'pine1', 'zelkova2', 'meta1', 'mapler1']; [tr(ks[i], v, r.uniform(.85, 1.15) * (.78 if ks[i] in ('zelkova1', 'meta1') else 1.)) for i, v in zip(r.choice(7, len(q), p=[.30, .16, .15, .15, .12, .06, .06]), q)]
    fill(L.JB[0].buffer(-.3), .98, ['hydr1'], s0=.85, s1=1.1); [tr('azalm1', p, r.uniform(.95, 1.25)) for p in ((152.6, -248.2), (153.8, -249.4), (152.2, -249.8), (154.9, -250.6), (153.2, -251.2), (151.2, -248.8))]; [tr('rape1', p, .8) for p in ((149.6, -246.6), (150.6, -248.), (151.2, -249.6), (136.8, -252.8), (128.6, -259.8))]; [tr('shrub1', v, r.uniform(.55, 1.1)) for v in poisson(J.buffer(-.8).difference(keep), 2.9, r) if r.rand() < .55]; row(L.JP[0].parallel_offset(1.55, 'right'), 1.05, 'azalm1', .72, jit=.12, skip=unary_union([hard, L.JP[1].buffer(1.5), L.JP[2].buffer(1.5), L.HY.buffer(6.)])); fill(Polygon([(166.4, -270.4), (170.2, -272.6), (169.6, -275.2), (166.8, -275.6)]).difference(unary_union([hard, L.JP[0].buffer(1.2)])).buffer(-.1), .85, ['hedge1'], s0=.62, s1=.8)
    # ---- 미리내: 물가 덤불, 미리마루의 붉은 단풍
    vb = unary_union([L.MR.buffer(8.), L.MQ.buffer(6.5)]).difference(unary_union([L.MR.buffer(3.4), L.MQ.buffer(2.8), L.MP.buffer(2.), L.WR.buffer(1.2), hard])); ks = ['zelkova1', 'pine2', 'maple1', 'cherry1', 'zelkova2', 'pine1']; q = poisson(vb, 5.6, r); [tr(ks[i], v, r.uniform(.72, 1.02)) for i, v in zip(r.choice(6, len(q), p=[.2, .24, .2, .12, .14, .1]), q)]
    [tr('shrub1', v, r.uniform(.6, 1.15)) for v in poisson(unary_union([L.MR.buffer(5.5), L.MQ.buffer(4.5)]).difference(unary_union([L.MR.buffer(2.7), L.MQ.buffer(2.), L.MP.buffer(1.5), hard])), 2.3, r) if r.rand() < .6]; t = unit(np.array(L.WR.coords[-1]) - np.array(L.WR.coords[1])); n = perp(t); n = n if n[1] < 0 else -n; w0 = np.array(L.WR.coords[1]); [tr(k, w0 + t * a + n * b, v) for k, a, b, v in (('mapler1', 6., 2.0, 1.45), ('mapler1', 13.6, 2.3, 1.55), ('maple1', 21.2, 2.1, 1.35), ('mapler1', 29.4, 2.2, 1.35), ('maple1', 37.6, 2., 1.2))]
    w = min(polys(R['water']), key=lambda g: g.distance(L.POND)); fill(w.buffer(4.6).difference(w.buffer(1.5)), 1.7, ['shrub1', 'azalm1'], [.8, .2], .7, 1.25, free=unary_union([hard, Point(w.centroid).buffer(9.).intersection(Polygon([w.centroid, V(*w.centroid.coords[0]) + [14, 5], V(*w.centroid.coords[0]) + [9, 14]]))]))
    # ---- 넉넉한터와 진입로
    B = PZ.BEDS or (PZ.regions(), PZ.BEDS)[1]; [tr('zelkova2' if i % 3 else 'cherry1', p, r.uniform(.62, .78)) for i, p in enumerate(PZ.TREES)]; [tr('pine3', p, r.uniform(.86, 1.12)) for p in PZ.PINES]; mq = L.mq; [tr('azal1', mq(s_, t + r.normal(0, .05)), r.uniform(.72, .95)) for s_ in np.arange(29.4, 71.4, .78) for t in (.86, 1.52)]; [tr('shrub1', mq(s_, 1.2), r.uniform(.7, .9)) for s_ in np.arange(33., 70., 6.1)]; [tr('cherry1', mq(s_, 7.9), r.uniform(.72, .9)) for s_ in np.arange(22., 78., 8.)]; pit = unary_union([Point(p).buffer(1.1) for p in PZ.PINES]); wl = R['pz_wall'].buffer(.35).union(R['ramp'].buffer(.4))
    fill(B['mound'].buffer(-.45), 1.0, ['azalm1', 'azal1'], [.85, .15], .95, 1.25, free=unary_union([wl, pit])); fill(B['bank'].buffer(-.45), .92, ['hedge1', 'shrub1'], [.8, .2], .85, 1.05, free=unary_union([wl, pit])); fill(B['back'].buffer(-.5), 1.15, ['shrub1', 'azal1', 'hedge1'], [.55, .15, .3], .75, 1.1, free=unary_union([wl, pit])); fill(B['top'].buffer(-.4), .95, ['azal1'], s0=.9, s1=1.15, free=wl); fill(B['nbed'].buffer(-.35), .85, ['hedge1'], s0=.9, s1=1.1, free=wl); fill(B['sbed'].buffer(-.35), .85, ['hedge1', 'azal1'], [.75, .25], .9, 1.1, free=wl); fill(B['slope'].buffer(-.7), 1.25, ['shrub1', 'azalm1'], [.7, .3], .8, 1.2, free=wl); fill(B['arm'].buffer(-.6), 1.3, ['shrub1', 'azal1'], [.75, .25], .8, 1.2, free=wl)
    row(LineString([Q(24., 0), Q(62.5, 0)]), .95, 'hedge1', .9); [tr(k, Q(a, b), v) for k, a, b, v in (('cherry1', 14., 19.2, .72), ('cherry1', 28., 19.4, .72), ('zelkova2', 43., 19.2, .72), ('cherry1', 58., 19.4, .7), ('zelkova2', 73., 19.2, .7), ('cedar1', 60., -24.6, .5), ('pine3', 34., -30.6, 1.), ('pine3', 45., -27.4, 1.05), ('cherry1', 74., -21., .65))]
    return [t for t in T if not (t[0] not in LOW and hard.contains(Point(t[1], t[2])) and t[5] == 0 and not Point(t[1], t[2]).within(PZ.zone().buffer(1.)))]
