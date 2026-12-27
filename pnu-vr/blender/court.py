"""테니스장(512) 둘레: 파란 하드 코트 셋, 흙 코트 넷, 철골주차장(513)으로 내려가는 경사로.
공개 지도의 주차장·코트 도형과 학교 사진(국제관과 테니스장, 512, 513)을 맞춰 정했다. 좌표 (s, t): s 동쪽(길에서 멀어지는 쪽), t 북쪽"""
import numpy as np, shapely, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
O, U, V = np.array([-88.0, 191.3]), np.array([.97002, -.24301]), np.array([.24301, .97002])
def q(s, t): return O + U * s + V * t
def bx(s0, s1, t0, t1): return Polygon([q(s0, t0), q(s1, t0), q(s1, t1), q(s0, t1)])
ZC, ZD = 71.80, 72.0                                                                                          # 코트 높이, 주차장 앞 높이
HARD = bx(-.05, 42.0, -.5, 56.3); CLAY = bx(42.0, 84.4, -22.2, 52.2).difference(bx(41, 45.3, -23, -.1)); RAMP = bx(-7.5, 37.6, 56.6, 61.4)
WALL = unary_union([bx(-.35, -.05, -.4, 56.6), bx(-.35, 21.5, 56.3, 56.6)]); HOUSE = bx(-.6, 46., 61.4, 109.); BLOCK = unary_union([bx(-.6, 86.6, -.1, 61.4), bx(41.5, 86.6, -23.5, 0.), HOUSE]); shapely.prepare(HARD), shapely.prepare(CLAY)
CTS = [(10.9, 38.3, 0), (31.0, 38.3, 0), (21.2, 10.4, 1), (52.8, 34.7, 0), (73.6, 34.7, 0), (55.2, -2.7, 0), (74.6, -2.7, 0)]                    # 코트 가운데 (s, t, 긴 쪽이 s 인가)
CL, CW_ = 11.885, 5.485
def sm(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def play(s, t, k, g=0.): a, b = (CL + g, CW_ + g) if k else (CW_ + g, CL + g); return bx(s - a, s + a, t - b, t + b)
def fix(x, y, z):
    """땅: 코트는 평평하게, 경사로는 길 높이에서 주차장 앞까지 고르게"""
    p = shapely.points(x, y); d = np.c_[x, y] - O; s, t = d @ U, d @ V; hc = unary_union([HARD, CLAY]); k = shapely.contains(hc.buffer(.06), p); e = shapely.distance(CLAY, p); w = np.where(s > 45.3, 1 - sm(e / 3.2), 0.)
    r = (t > 56.45) & (t < 61.5) & (s > -.6) & (s < 40.); a = sm((s + .3) / 19.5); z = z * (1 - w) + ZC * w; z = np.where(r, z * (1 - a) + ZD * a, z); f = (t > 56.45) & (t < 61.5) & (s >= 40) & (s < 45); return np.where(k, ZC, np.where(f, z + (ZD - z) * (45 - s) / 5, z))
def regions():
    P = unary_union([play(*c) for c in CTS[:3]]); W = unary_union([WALL])
    return [('pz_wall', W), ('gd_play', P), ('gd_hard', HARD.difference(P)), ('gd_clay', CLAY), ('road', RAMP), ('grass', bx(84.4, 87.6, -22.2, 56.4)), ('pave', bx(42.0, 84.4, 52.2, 57.4))]
def build(met, wall, rail, T, H):
    """담과 난간. 돌려주는 값: 부딪히는 선"""
    mx = met['rampx']; R = []; C = T('concrete', 'offwhite'); G_ = T('granite', 'bright')
    for P, z in ((np.array([q(-.2, t) for t in np.linspace(-.1, 56.45, 24)]), lambda p: H(p - U * 1.0) + .25), (np.array([q(s, 56.45) for s in np.linspace(-.2, 21.5, 10)]), lambda p: H(p + V * .8) + .25)):
        zt = np.array([z(p) for p in P]); wall(mx, P, .30, zt, C, G_, .10, .03); rail(mx, np.c_[P, zt], 1.08, .022, 2.4, mid=False); l = LineString(P); n = int(l.length / .15); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        for v in np.linspace(.1, l.length - .1, n): p = np.array(l.interpolate(v).coords[0]); h = float(np.interp(v, d, zt)); mx.cyl((*p, h + .10), (*p, h + 1.06), .011, T('concrete', 'steel'), 4, caps=False)
        R += [(*a, *b) for a, b in zip(P[:-1:3].tolist(), [*P[3::3].tolist(), P[-1].tolist()])]
    return R
def place(s, o, dr):
    """줄, 그물, 심판대, 울타리, 조명, 쉼터"""
    LAY = [o.G_['concrete']]; W = o.WH; ln = lambda P, w=.055: o.strip(dr, LineString([q(*v) for v in P]), w, W, 3., None, LAY)
    for cs, ct, k in CTS:
        z = (lambda a, b: (cs + a, ct + b)) if k else (lambda a, b: (cs + b, ct + a)); h, w, g = CL, CW_, 4.115; d = U if k else V; e = V if k else U
        [ln(P) for P in ([z(-h, -w), z(h, -w), z(h, w), z(-h, w), z(-h, -w)], [z(-h, -g), z(h, -g)], [z(-h, g), z(h, g)], [z(-6.4, -g), z(-6.4, g)], [z(6.4, -g), z(6.4, g)], [z(-6.4, 0), z(6.4, 0)])]
        f = o.face(d); p = q(cs, ct); o.put('tnet', *p, f, (6.5, .2), force=True); o.put('tnetn', *p, f); o.put('umps', *(p + e * 7.3), o.face(-e), (.4, .5), force=True)
    F = lambda a, b: s.run(('tnet3', 'tnet3g'), LineString([q(*a), q(*b)]), 3.)
    for a, b in (((22., 56.0), (41.9, 56.0)), ((1., 20.5), (17.6, 20.5)), ((24.6, 20.5), (41.9, 20.5)), ((42., 1.), (42., 16.)), ((42., 23.4), (42., 52.)), ((45.2, 52.1), (84.3, 52.1)), ((84.3, 52.), (84.3, 19.)), ((84.3, 14.8), (84.3, -22.1)), ((84.3, -22.1), (45.6, -22.1)), ((45.4, -22.), (45.4, -13.6)), ((45.4, -6.), (45.4, -.4)), ((44.6, 17.), (61.4, 17.)), ((65.6, 17.), (84.1, 17.))): F(a, b)
    for a, b, d in ((1.0, 11.5, U), (1.0, 28.5, U), (1.0, 47.5, U), (42.9, 2.2, -U), (42.9, 29., -U), (42.9, 47., -U), (83.4, -15., -U), (83.4, 8., -U), (83.4, 27., -U), (83.4, 45., -U), (46.3, -21., V)): o.put('floodp', *q(a, b), o.face(d), (.35, .35), force=True)
    for t in np.arange(26., 42., 3.05): o.put('tshel', *q(43.4, t), o.face(U), (1.5, .8), force=True)
    [o.put('benchs', *q(a, b), o.face(d), (1.0, .35), force=True) for a, b, d in ((63.2, 30., U), (63.2, 39., U), (64.6, -6., U), (64.6, 1.5, U), (20.9, 33., U), (20.9, 43., U), (12., 19.3, -V), (30., 19.3, -V))]
    # 주차장 옥상에 세워 둔 차
    b = o.halls_().get(9513)
    if b is not None:
        r = np.random.RandomState(51); w = b.wings[0]; zt = b.z0 + b.H * max(b.floors) + b.H
        for i, j, sg in roofbays(w):
            if r.rand() < .55: p = w.p(*bay(w, i, j)); o.put(f'car{r.randint(4)}', *p, o.face(w.v * sg * (1 if r.rand() < .8 else -1)), z=zt + .02, c2=float(r.choice(12, p=o.COLP)))
def rows(w): return ((3.1, -1), (w.W / 2 - 2.6, 1), (w.W / 2 + 2.6, -1), (w.W - 3.1, 1))
def roofbays(w):
    n = int((w.L - 9.) / 2.5); return [(i, j, rows(w)[j][1]) for j in range(4) for i in range(n)]
def bay(w, i, j): return 4.8 + (i + .5) * 2.5, rows(w)[j][0]
