"""야외 배치: 노면 표시(바닥 메시에 맞춰 잘라 붙임) + 소품. porch.py 다음에 실행.
출력 export/mark/k_*.bin, export/oprop/place.json + place.dat(행마다 16 float: 변환 12, 해, 하늘, 색/칸, 난수), cache/oplace.pkl"""
from common import *
import pickle, cv2, layout, ground, gridz, vis, trees, halls, shutil, slots
from shapely.strtree import STRtree
from meshlib import *
from mats import PNAME, IDX
from outprop import OMARK
RES = .25; W_, H_ = int((X1 - X0) / RES), int((Y1 - Y0) / RES); rs = np.random.RandomState(11); G_ = IDX['ground']; ROADL = [G_[k] for k in ('asphalt', 'asphalt_new')]; PAVL = [G_[k] for k in ('grassblock', 'paver_grey', 'paver_sq', 'paver_red', 'granite', 'concrete')]
L = layout.get(); ground.wingcut(L); R = L['regions']; C = L['C']; D = L['D']; CAR = layout.CAR; hz = gridz.hz
# ---------------------------------------------------------------- 자리 표(구획 번호 + 차지함)
KN = ['none', *R]; kind = np.zeros((H_, W_), 'u1'); occ = np.zeros((H_, W_), bool)
def px(c): return np.round((np.asarray(c)[:, :2] - [X0, Y0]) / RES * 16 - 8).astype(np.int32)
for i, k in enumerate(R):
    for p in polys(R[k]): m = np.zeros_like(kind); cv2.fillPoly(m, [px(r.coords) for r in (p.exterior, *p.interiors)], 1, shift=4); kind[m > 0] = i + 1
def cells(P):
    x0, y0, x1, y1 = P.bounds; i = np.arange(max(0, int((x0 - X0) / RES)), min(W_, int((x1 - X0) / RES) + 1)); j = np.arange(max(0, int((y0 - Y0) / RES)), min(H_, int((y1 - Y0) / RES) + 1)); I, J = np.meshgrid(i, j); k = shapely.contains_xy(P, X0 + (I + .5) * RES, Y0 + (J + .5) * RES); return J[k], I[k]
def stamp(P): j, i = cells(P); occ[j, i] = True
def ok(P, kinds=None, frac=.985):
    j, i = cells(P)
    if len(j) == 0: return False
    if occ[j, i].any(): return False
    return kinds is None or np.isin(kind[j, i], [KN.index(k) for k in kinds if k in KN]).mean() >= frac
def rect(x, y, a, hx, hy, ox=0., oy=0.): c, s = np.cos(a), np.sin(a); return Polygon([(x + c * u - s * v, y + s * u + c * v) for u, v in ((ox - hx, oy - hy), (ox + hx, oy - hy), (ox + hx, oy + hy), (ox - hx, oy + hy))])
face = lambda f: float(np.arctan2(f[0], -f[1]))                 # 앞(-y)이 f 를 보는 회전
PLC = {}
WALLS = L['wings'].buffer(1.7); shapely.prepare(WALLS)
def put(nm, x, y, a, half=None, kinds=None, z=None, c2=0., tilt=False, force=False, sc=1., pad=.05, off=(0., 0.), frac=.985):
    """half: 바닥 반크기(차지 검사). tilt: 바닥 기울기를 따름(차)"""
    if half is not None:
        P = rect(x, y, a, half[0] + pad, half[1] + pad, *off)
        if not force and not ok(P, kinds, frac): return False
        stamp(P)
    M = np.eye(3); c, s = np.cos(a), np.sin(a); ex, ey = np.array([c, s, 0.]), np.array([-s, c, 0.])
    if tilt:
        hx, hy = half; q = np.array([(x + c * u - s * v, y + s * u + c * v) for u, v in ((-hx, -hy * .6), (hx, -hy * .6), (hx, hy * .6), (-hx, hy * .6))]); h = hz(q[:, 0], q[:, 1]); ex = np.array([*(q[1] - q[0] + q[2] - q[3]), h[1] - h[0] + h[2] - h[3]]); ey = np.array([*(q[3] - q[0] + q[2] - q[1]), h[3] - h[0] + h[2] - h[1]]); n = np.cross(ex, ey); n /= np.linalg.norm(n); ey /= np.linalg.norm(ey); ex = np.cross(ey, n); z = float(h.mean()); M = np.stack([ex, ey, n], 1)
    else: M = np.stack([ex, ey, [0, 0, 1.]], 1)
    if z is None:
        q = np.array([(x, y)] if half is None else [(x + c * u - s * v, y + s * u + c * v) for u, v in ((0, 0), (-half[0], -half[1]), (half[0], -half[1]), (half[0], half[1]), (-half[0], half[1]))]); h = hz(q[:, 0], q[:, 1]); z = float(np.percentile(h, 30))
    PLC.setdefault(nm, []).append((M * sc, (x, y, z), c2)); return True
# ---------------------------------------------------------------- 노면 표시
class Drape:
    """볼록한 다각형들을 바닥 삼각형과 겹쳐 잘라 정확히 표면에 붙인다"""
    def __init__(s):
        g = pickle.load(open(f'{CACHE}/ground.pkl', 'rb')); P, l = [], []
        for d in g['ch'].values(): P.append(d['pos'][d['idx']]); l.append(np.round(d['col'][d['idx'][:, 0], 0] * 255).astype(int))
        T = np.concatenate(P); s.l = np.concatenate(l); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = n[:, 2] > 1e-5; T, n, s.l = T[k], n[k], s.l[k]; s.n = n / np.linalg.norm(n, axis=1)[:, None]; s.p = T[:, 0]; s.g = shapely.polygons(T[:, :, :2]); s.t = STRtree(s.g); s.Q = []
    def add(s, q, col, uv=None, lay=ROADL):
        if uv is None or not WALLS.intersects(Polygon(q)): s.Q.append((np.asarray(q, float), col, uv, lay))          # 글자·화살표가 벽에 걸리면 통째로 뺀다
    def build(s):
        S = shapely.polygons([shapely.linearrings(q) for q, *_ in s.Q]); a, b = s.t.query(S, predicate='intersects'); ls = [set(x[3]) for x in s.Q]; k = np.array([s.l[j] in ls[i] for i, j in zip(a, b)]); a, b = a[k], b[k]; X = shapely.intersection(S[a], s.g[b]); X = X; mb = {}; cnt = 0
        for i, j, g in zip(a, b, X):
            if g.geom_type != 'Polygon' or g.area < 2e-4: continue
            c = np.array(g.exterior.coords)[:-1]; q, col, uv, _ = s.Q[i]; n = s.n[j]; p = s.p[j]; z = p[2] - ((c - p[:2]) @ n[:2]) / n[2] + .006
            if uv is None: U = c / 2.
            else: e1, e2 = q[1] - q[0], q[3] - q[0]; d = c - q[0]; M = np.linalg.inv(np.stack([e1, e2], 1)); t = d @ M.T; U = np.array(uv[0]) + t[:, :1] * (np.array(uv[1]) - uv[0]) + t[:, 1:] * (np.array(uv[3]) - uv[0])
            if not shapely.is_ccw(g.exterior): c, z, U = c[::-1], z[::-1], U[::-1]
            m = len(c); key = (int(c[0, 0] // 96), int(c[0, 1] // 96)); mb.setdefault(key, MB()).add(np.c_[c, z], n, U, [(0, w, w + 1) for w in range(1, m - 1)], col); cnt += m - 2
        o = f'{WORK}/export/mark'; shutil.rmtree(o, ignore_errors=True); os.makedirs(o); [save(f'{o}/k_{i}_{j}.bin', weld(m.arrays()), {}) for (i, j), m in mb.items()]; print('노면 표시', len(s.Q), '조각 ->', cnt, '삼각형', len(mb), '덩어리')
WH, YE = (0., 1 / 255., 0., PNAME['white'] / 255.), (0., 1 / 255., 0., PNAME['yellow'] / 255.); DC = lambda f=1: ((100 + OMARK) / 255., f / 255., 0., 0.)
def cellm(x0, y0, x1, y1): u0, v0, u1, v1 = x0 / 1024 + .001, 1 - y1 / 1024 + .001, x1 / 1024 - .001, 1 - y0 / 1024 - .001; return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
def strip(dr, ln, w, col, step=2.5, dash=None, lay=ROADL):
    """선을 따라가는 띠"""
    for g in lines(ln):
        if g.length < .4: continue
        n = max(1, int(np.ceil(g.length / step))); S = np.linspace(0, g.length, n + 1); c = np.array([g.interpolate(q).coords[0] for q in S]); d = np.gradient(c, axis=0); d /= np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-9; nn = np.stack([-d[:, 1], d[:, 0]], 1) * w / 2
        for i in range(n):
            if dash and (S[i] % (dash * 2)) >= dash: continue
            dr.add([c[i] - nn[i], c[i + 1] - nn[i + 1], c[i + 1] + nn[i + 1], c[i] + nn[i]], col, None, lay)
def quad(p, t, w, l): r = np.array([t[1], -t[0]]); p = np.asarray(p); return [p - r * w / 2, p + r * w / 2, p + r * w / 2 + t * l, p - r * w / 2 + t * l]     # t = 읽는 사람이 가는 방향
def words(dr, TX, segs, J, XW):
    """길바닥 글자(천천히, 30)는 제 차로에서 길 방향으로만 쓴다. 교차로 안, 횡단보도 위, 먼저 쓴 글자 위에 걸리는 것은 뺀다"""
    busy = [Polygon(q).buffer(.3) for q, col, uv, _ in dr.Q if uv is not None and col == DC()]; no = unary_union(J + [LineString([a, b]).buffer(2.4, cap_style=2) for a, b, *_ in XW]); road = R['road']; G = [s[0] for s in segs]; T = STRtree(G); n = 0
    for q, uv, t in TX:
        P = Polygon(q); g = G[T.nearest(P.centroid)]; s = np.clip(g.project(P.centroid), .5, max(g.length - .5, .5)); u = np.array(g.interpolate(s + .5).coords[0]) - g.interpolate(s - .5).coords[0]; u /= np.hypot(*u) + 1e-9
        if abs(u @ t) < .9 or P.intersection(road).area < .97 * P.area or P.intersection(no).area > .1 * P.area or any(P.intersects(o) for o in busy): n += 1; continue
        busy.append(P.buffer(.3)); dr.add(q, DC(), uv)
    print('노면 글자', len(TX), '가운데 뺀 것', n)
def marks(dr):
    segs = [s for s in L['segs'] if s[1] in CAR and s[1] != 'track']; node = {}
    for g, c, sc, w, f, n in segs:
        for q in (g.coords[0], g.coords[-1]): node.setdefault((round(q[0], 1), round(q[1], 1)), []).append(w)
    J = [Point(k).buffer(max(v) / 2 + 2.2) for k, v in node.items() if len(v) > 2]; XW, TX = [], []; road = R['road']
    for g, w in L['cross']:
        for l in lines(g.intersection(road.buffer(.3))):
            if l.length < 3: continue
            a, b = np.array(l.coords[0]), np.array(l.coords[-1]); Lc = np.hypot(*(b - a)); d = (b - a) / Lc; p = np.array([-d[1], d[0]]); XW.append((a, b, d, p, Lc)); n = max(2, int((Lc - .4) / .9)); s0 = (Lc - n * .9 + .45) / 2
            for i in range(n): c = a + d * (s0 + i * .9); dr.add([c - p * 2, c + d * .45 - p * 2, c + d * .45 + p * 2, c + p * 2], WH)
            for sg in (1, -1):                                 # 정지선, 천천히
                t = -p * sg; r_ = np.array([t[1], -t[0]]); m = (a + b) / 2; c = m + r_ * Lc / 4 - t * 3.6; h = Lc / 4 - .35; dr.add([c - r_ * h, c + r_ * h, c + r_ * h + t * .4, c - r_ * h + t * .4], WH)
                if Lc > 5: TX.append((quad(m + r_ * Lc / 4 - t * 12.5, t, 1.25, 3.4), cellm(0, 0, 256, 512), t)); TX.append((quad(m + r_ * Lc / 4 - t * 19, t, 1.5, 2.6), cellm(0, 512, 256, 768), t))
            for e, s in ((a, -1), (b, 1)):                     # 점자블록
                for i in range(13):
                    for j in range(2): c = e + d * s * (.45 + j * .3) + p * (-1.95 + i * .3); dr.add([c - (d + p) * .148, c + (d - p) * .148, c + (d + p) * .148, c - (d - p) * .148], DC(3), cellm(512, 768, 768, 1024), PAVL)
    import landmark; cut = unary_union(J + [LineString([a, b]).buffer(5.2, cap_style=2) for a, b, *_ in XW] + [landmark.MNL])
    tight = L['wings'].buffer(2.4)
    for i, (g, c, sc, w, f, n) in enumerate(segs):
        if w < 5.5: continue
        m = g.difference(cut); inn = C.buffer(6).contains(g.interpolate(.5, normalized=True))
        if w > 9: [strip(dr, o, .12, YE) for s in (-1, 1) for o in [g.parallel_offset(.14, 'left' if s > 0 else 'right').difference(cut)]]; [strip(dr, g.parallel_offset(w / 2 - .45, s).difference(cut), .14, WH) for s in ('left', 'right')]
        else: strip(dr, unary_union([q for q in lines(m.difference(tight)) if q.length > 5]), .13, YE, dash=None if inn else 3.)          # 벽에 바짝 붙은 좁은 길에는 가운데선이 없다(현관 계단으로 들어가지 않게)
        if w > 11: [strip(dr, g.parallel_offset(w / 4, s).difference(cut), .12, WH, dash=3.) for s in ('left', 'right')]
        for l in lines(m):                                    # 맨홀, 과속방지턱, 방향 화살표
            for s in np.arange(rs.uniform(6, 20), l.length - 3, 31.):
                q = np.array(l.interpolate(s).coords[0]); t = np.array(l.interpolate(s + .5).coords[0]) - q; t /= np.hypot(*t); r_ = np.array([t[1], -t[0]]); c = q + r_ * rs.choice([-1, 1]) * w * .24; k = rs.randint(2); dr.add(quad(c, t, .78, .78), DC(2), cellm(774, 518 + 256 * k, 1018, 762 + 256 * k))
            if inn and l.length > 46:
                for s in np.arange(23, l.length - 18, 62.):
                    q = np.array(l.interpolate(s).coords[0]); t = np.array(l.interpolate(s + .5).coords[0]) - q; t /= np.hypot(*t); r_ = np.array([t[1], -t[0]]); hw = w / 2 - .5
                    for j in range(6): z0 = (j - 3) * .55; [dr.add([q + r_ * u0 + t * (z0 + sk * u0), q + r_ * u1 + t * (z0 + sk * u1), q + r_ * u1 + t * (z0 + .55 + sk * u1), q + r_ * u0 + t * (z0 + .55 + sk * u0)], YE if j % 2 else WH) for u0, u1, sk in ((-hw, 0, .35), (0, hw, -.35))]
                    for sg in (1, -1): tt = t * sg; rr = np.array([tt[1], -tt[0]]); TX.append((quad(q + rr * w / 4 - tt * 9.5, tt, 1.2, 3.2), cellm(0, 0, 256, 512), tt))
    words(dr, TX, segs, J, XW); return XW, segs, node
# ---------------------------------------------------------------- 주차
CARW = [('car0', .40), ('car1', .36), ('car2', .16), ('car3', .08)]; CH = dict(car0=(.90, 2.35), car1=(.93, 2.30), car2=(.80, 1.80), car3=(.99, 2.55)); COLP = [.27, .20, .13, .14, .07, .04, .04, .03, .03, .02, .02, .01]
FOOTP = unary_union([g for g, c, sc, w, f, n in L['segs'] if c not in CAR and sc != 'crosswalk']).buffer(.5); shapely.prepare(FOOTP)       # 보행로 한가운데: 차를 세우지 않는다
def carat(x, y, a, kinds=('road',), p=1., frac=.9):
    k = rs.choice(4, p=[w for _, w in CARW]); nm = CARW[k][0]; a += rs.normal(0, .02); c2 = float(rs.choice(12, p=COLP)); return not FOOTP.intersects(rect(x, y, a, *CH[nm])) and put(nm, x, y, a, CH[nm], kinds, c2=c2, tilt=True, pad=.02, frac=frac)
def parking(dr, segs):
    drv = unary_union([g.buffer(2.7, cap_style=2) for g, c, sc, w, f, n in segs]); ns = nc = 0; done = []
    def stall(q, fill=.7, dis=False):
        nonlocal ns, nc
        q = np.asarray(q); ns += 1; e = [(q[0], q[1]), (q[1], q[2]), (q[3], q[0])]
        for a, b in e: d = (b - a) / np.hypot(*(b - a)); n = np.array([-d[1], d[0]]) * .055; dr.add([a - n, b - n, b + n, a + n], WH)
        c = q.mean(0); d = (q[0] + q[1]) / 2 - c; d /= np.hypot(*d)
        if dis: dr.add(quad(c + d * .7, -d, 1.4, 1.4), DC(3), cellm(262, 518, 506, 762))
        elif rs.rand() < fill: nc += carat(*c, face(d if rs.rand() < .75 else -d))
    for g in L['slots']:
        c = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; l = [np.hypot(*(c[(i + 1) % 4] - c[i])) for i in range(4)]; c = c if l[0] < l[1] else np.roll(c, -1, 0)
        if min(l) < 1.7 or max(l) < 3.8: continue
        stall(c, .75)
    SL = unary_union([g.buffer(.4) for g in L['slots']]) if L['slots'] else Polygon()
    for P in L['park']:
        P = P.intersection(C.buffer(10))
        for P in polys(P):
            if P.area < 90: continue
            r = np.array(P.minimum_rotated_rectangle.exterior.coords)[:4]; e = r[1] - r[0], r[3] - r[0]; u, v = (e[0], e[1]) if np.hypot(*e[0]) > np.hypot(*e[1]) else (e[1], e[0]); Lu, Lv = np.hypot(*u), np.hypot(*v); u, v = u / Lu, v / Lv; Pin = P.buffer(.35); best = None
            for off in np.arange(0, 6, 1.):                   # 줄 배치 후보 중 칸이 가장 많은 것
                S = []; y = off; row = 0
                while y + 5 <= Lv + .5:
                    for x in np.arange(.4, Lu - 2.4, 2.5):
                        q = np.array([r[0] + u * x + v * y, r[0] + u * (x + 2.5) + v * y, r[0] + u * (x + 2.5) + v * (y + 5), r[0] + u * x + v * (y + 5)]); g = Polygon(q)
                        if Pin.contains(g) and not drv.intersects(g.buffer(-.4)) and not SL.intersects(g): S.append(q if row % 2 else q[[2, 3, 0, 1]])
                    y += 11 if row % 2 == 0 else 5; row += 1
                if best is None or len(S) > len(best): best = S
            for i, q in enumerate(best or []): stall(q, .68, i < 2 and len(best) > 12)
    print('주차 칸', ns, '차', nc)
# ---------------------------------------------------------------- 운동장
def obb(P): r = np.array(P.minimum_rotated_rectangle.exterior.coords)[:4]; a, b = r[1] - r[0], r[3] - r[0]; a, b = (a, b) if np.hypot(*a) > np.hypot(*b) else (b, a); return r.mean(0), a / np.hypot(*a), b / np.hypot(*b), np.hypot(*a), np.hypot(*b)
def fields(dr):
    TF = [G_[k] for k in ('turf', 'track')]; ln = lambda P, col=WH, w=.12: strip(dr, LineString(P), w, col, 3., None, TF + PAVL + ROADL)
    def arc(c, u, v, r, a0, a1, n=20): t = np.linspace(a0, a1, n); return [c + u * r * np.cos(q) + v * r * np.sin(q) for q in t]
    for g, p in L['pitch']:
        c, u, v, Lu, Lv = obb(g); A = g.area; au = float(np.arctan2(u[1], u[0]))
        if A > 10000:
            a, b = min(52.5, Lu / 2 - 4), min(34, Lv / 2 - 2.5); q = lambda x, y: c + u * x + v * y; ln([q(-a, -b), q(a, -b), q(a, b), q(-a, b), q(-a, -b)]); ln([q(0, -b), q(0, b)]); ln(arc(c, u, v, 9.15, 0, 2 * np.pi, 41))
            for s in (-1, 1):
                for w2, d2 in ((20.15, 16.5), (9.16, 5.5)): ln([q(s * a, -w2), q(s * (a - d2), -w2), q(s * (a - d2), w2), q(s * a, w2)])
                ln(arc(q(s * (a - 11), 0), -u * s, v, 9.15, -.925, .925, 14)); x, y = q(s * a, 0); f = face(-u * s); put('goal', x, y, f, (3.7, 1.0), force=True, off=(0, .9)); put('goaln', x, y, f)
            import stad as ST; F = L['stadf']
            for k in range(ST.NL + 1): strip(dr, ST.oval(F, ST.RI + .06 + k * (ST.LANE - .02)).boundary, .05, WH, 2., None, TF)
            ln([ST.at(F, -ST.HS, ST.RI), ST.at(F, -ST.HS, ST.RO)], WH, .10); [ln([ST.at(F, sa * (ST.HS - 6), sb * ST.RI), ST.at(F, sa * (ST.HS - 6), sb * ST.RO)], YE, .06) for sa in (-1, 1) for sb in (-1, 1)]          # 결승선, 이어달리기 구간
            z = pickle.load(open(f'{CACHE}/ground.pkl', 'rb'))['stand']['z']; put('stroof', *ST.at(F, 0, ST.VB), face(-F[2]), z=z); put('sboard', *ST.at(F, ST.HS + ST.RO + 7.5, -14), face(-F[1]), (4.3, .4), force=True)
            for sx in (-1, 1):
                for sy in (-1, 1): x, y = q(sx * (Lu / 2 + 5), sy * (Lv / 2 + 12)); put('floodl', x, y, face(c - np.array([x, y])), (.5, .5))
        elif A > 3000:
            nu, nv = int(Lu // 17.5), int(Lv // 34); q = lambda x, y: c + u * x + v * y; print('테니스장', nu, nv, round(Lu), round(Lv))
            for i in range(nu):
                for j in range(max(1, nv)):
                    o = q((i - (nu - 1) / 2) * Lu / nu, (j - (max(1, nv) - 1) / 2) * 35); h, w, s = 11.885, 5.485, 4.115; z = lambda x, y: o + v * x + u * y
                    if not g.buffer(1).contains(Point(o)): continue
                    [ln(P, WH, .06) for P in ([z(-h, -w), z(h, -w), z(h, w), z(-h, w), z(-h, -w)], [z(-h, -s), z(h, -s)], [z(-h, s), z(h, s)], [z(-6.4, -s), z(-6.4, s)], [z(6.4, -s), z(6.4, s)], [z(-6.4, 0), z(6.4, 0)])]; f = face(v); put('tnet', *o, f, (6.5, .2), force=True); put('tnetn', *o, f); put('umps', *z(0, 7.4), face(-u), (.4, .5))
            fence(g.buffer(.6))
        else:
            ft = A > 1300; q = lambda x, y: c + u * x + v * y; a, b = (min(20, Lu / 2 - 2), min(10, Lv / 2 - 2)) if ft else (min(14, Lu / 2 - 1.5), min(7.5, Lv / 2 - 1)); ln([q(-a, -b), q(a, -b), q(a, b), q(-a, b), q(-a, -b)], WH, .07); ln([q(0, -b), q(0, b)], WH, .07); ln(arc(c, u, v, 3. if ft else 1.8, 0, 2 * np.pi, 25), WH, .07)
            for s in (-1, 1):
                if ft: x, y = q(s * a, 0); f = face(-u * s); ln(arc(q(s * a, 0), -u * s, v, 6., -np.pi / 2, np.pi / 2, 18), WH, .07); put('sgoal', x, y, f, (1.6, .6), force=True, off=(0, .55)); put('sgoaln', x, y, f)
                else: ln([q(s * a, -2.45), q(s * (a - 5.8), -2.45), q(s * (a - 5.8), 2.45), q(s * a, 2.45)], WH, .06); ln(arc(q(s * (a - 1.6), 0), -u * s, v, 6.75, -1.25, 1.25, 20), WH, .06); x, y = q(s * (a - 1.2), 0); put('hoopo', x, y, face(-u * s), (.4, 1.), force=True, off=(0, 1.))
            if ft: fence(g.buffer(1.0))
_DF = []
def doorfront():
    if not _DF: _DF.append(unary_union([ground.rectp(x, y, nx, ny, -w / 2 - .5, w / 2 + .5, 0, 5) for x, y, nx, ny, w, *_ in ground.doors()]))
    return _DF[0]
def fence(P, gap=3.4):
    """둘레 철망. 한 변마다 출입구 하나"""
    for p in polys(P.simplify(.4)):
        c = np.array(p.exterior.coords)
        for i, (a, b) in enumerate(zip(c[:-1], c[1:])):
            l = np.hypot(*(b - a)); n = int(l // 3)
            if n < 1: continue
            d = (b - a) / l; w = l / n
            for k in range(n):
                if n > 4 and k == n // 2: continue
                m = a + d * (k + .5) * w; q = rect(*m, 0, .2, .2)
                if L['wings'].intersects(q) or R['road'].intersects(q) or doorfront().intersects(rect(*m, float(np.arctan2(d[1], d[0])), w / 2, .3)): continue
                h = hz(*(m - d * w / 2)), hz(*(m + d * w / 2)); z = float(max(h[0][0], h[1][0])); f = float(np.arctan2(d[1], d[0])); [put(nm, *m, f, z=z - .02) for nm in ('fencep', 'fencen')]; stamp(rect(*m, f, w / 2, .15))
# ---------------------------------------------------------------- 길가 시설
PZP = ('pz_gr', 'pz_gd', 'pz_ge', 'pz_br', 'pz_bd', 'pz_pe', 'pz_sl', 'pz_gb', 'pz_wt'); WALK = ('walk', 'apron', 'pave', 'grass', 'grass2', 'block', 'forest', *PZP); PAVE = ('walk', 'apron', 'pave', 'block', *PZP)
def along(g, step, start, off, sides=(1, -1), alt=True):
    """선을 따라 양쪽 자리: (점, 길쪽 방향)"""
    k = 0
    for l in lines(g):
        for s in np.arange(start, l.length - 1, step):
            q = np.array(l.interpolate(s).coords[0]); t = np.array(l.interpolate(min(l.length, s + .5)).coords[0]) - np.array(l.interpolate(max(0, s - .5)).coords[0]); t = t / (np.hypot(*t) + 1e-9); n = np.array([-t[1], t[0]])
            for sd in ((sides[k % len(sides)],) if alt else sides): yield q + n * sd * off, -n * sd, t
            k += 1
def street(XW, segs, node):
    foot = [s for s in L['segs'] if s[1] in ('footway', 'pedestrian', 'living_street', 'path') and s[2] != 'crosswalk']; inC = C.buffer(12); LP = []
    far = lambda p, d: all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > d * d for q in LP)
    for a, b, d, p, Lc in XW:                                  # 횡단보도: 표지, 말뚝
        for e, s in ((a, -1), (b, 1)):
            for w in (-2.6, 2.6): put('scross', *(e + d * s * .9 + p * w), face(p if w > 0 else -p), (.32, .1), WALK) if w * s > 0 else None
            for w in (-1.2, 0., 1.2): put('bollard', *(e + d * s * 1.35 + p * w), 0, (.09, .09), PAVE)
    for g, c, sc, w, f, n in segs:
        for q, d, t in along(g, 29., 9., w / 2 + .75):
            if D.contains(Point(q)) and far(q, 17) and any(put('lampA', *(q - d * e), face(d), (.18, .18), WALK) for e in (0, .5, 1.)): LP.append(q)
    for g, c, sc, w, f, n in foot:
        for q, d, t in along(g, 21., 7., w / 2 + .45):
            if inC.contains(Point(q)) and far(q, 13) and any(put('lampB', *(q - d * e), face(d), (.15, .15), WALK) for e in (0, .5, 1.)): LP.append(q)
    print('가로등', len(LP))
    for g, c, sc, w, f, n in foot + segs:                       # 의자와 쓰레기통
        if not inC.intersects(g): continue
        for q, d, t in along(g, 37. if c in CAR else 26., 13., w / 2 + 1.25):
            if inC.contains(Point(q)) and rs.rand() < (.4 if c in CAR else .75): put(rs.choice(['benchw', 'benchw', 'benchs']), *q, face(d), (.95, .42), WALK, tilt=False) and rs.rand() < .3 and put('bins', *(q + t * 2.1), face(d), (.70, .32), WALK)
    for g, c, sc, w, f, n in segs:                              # 표지판, 소화전, 분전함, 깃발 현수막
        ins = inC.contains(g.interpolate(.5, normalized=True))
        for q, d, t in along(g, 47., 21., w / 2 + .55):
            nm = rs.choice(['s30', 'snop', 'scctv', 'hydr', 'pbox', 's30', 'snop', 'hydr']); f_ = t if (d @ np.array([-t[1], t[0]])) < 0 else -t; put(nm, *q, face(f_ if nm[0] == 's' else d), (.5, .3) if nm == 'pbox' else (.32, .2), WALK) if D.contains(Point(q)) else None
        if ins and c != 'track':
            for q, d, t in along(g, 83., 33., w / 2 + 1.3): put(f'ban{rs.randint(8)}', *q, face(d), (2.8, .15), WALK)
    K = [np.array(k) for k, v in node.items() if len(v) > 2 and C.contains(Point(k))]; G = []      # 갈림길 안내판, 볼록거울
    for k in K:
        if any(np.hypot(*(k - q)) < 45 for q in G): continue
        for a in rs.permutation(np.arange(0, 6.28, .4)):
            q = k + np.array([np.cos(a), np.sin(a)]) * rs.uniform(5.5, 8.5)
            if put(f'guide{rs.randint(4)}', *q, face(k - q), (.65, .2), WALK): G.append(k); break
        for a in rs.permutation(np.arange(0, 6.28, .5)):
            q = k + np.array([np.cos(a), np.sin(a)]) * rs.uniform(6, 8)
            if rs.rand() < .5 and put('mirr', *q, face(k - q), (.42, .15), WALK): break
    for g, p in load('infrastructure'):                         # 정류소
        if p.get('class') != 'bus_stop' or not g.within(D): continue
        q0 = np.array(g.centroid.coords[0]); s = min(segs, key=lambda s: s[0].distance(g)); l = s[0]; a = l.project(g); q = np.array(l.interpolate(a).coords[0]); t = np.array(l.interpolate(min(l.length, a + 1)).coords[0]) - np.array(l.interpolate(max(0, a - 1)).coords[0]); t /= np.hypot(*t); n = np.array([-t[1], t[0]]); n = n if n @ (q0 - q) > 0 else -n
        for e in np.arange(1.5, 6, .5):
            x = q + n * (s[3] / 2 + e)
            if put('busstop', *x, face(-n), (2.9, 1.1), None, off=(.3, .25)): put('bus', *(q + n * (s[3] / 2 - 1.5)), face(t if (t @ np.array([n[1], -n[0]])) < 0 else -t), (1.05, 3.5), ('road',), tilt=True, frac=.8); break
    return LP
def doorside(ids):
    """건물 출입구 둘레: 이름 표지, 간판, 자전거, 쓰레기통, 게시판"""
    KJ = json.load(open(f'{WORK}/export/kit.json')); bs = halls.bld(); D_ = ground.doors(); nb = 0; prot = {}
    def out(k):                                               # 정문 칸에서 처마가 튀어나온 정도
        if k not in prot:
            from bake_ext import readbin
            prot[k] = 0. if k not in KJ else max(0., -float((lambda q: q[(q[:, 2] > 3.0) & (q[:, 2] < 3.6), 1].min() if ((q[:, 2] > 3.0) & (q[:, 2] < 3.6)).any() else 0)(readbin(f'{WORK}/export/kit/{k}.bin')['pos'])))
        return prot[k]
    for x, y, nx, ny, w, z, mn, bid, k in sorted(D_, key=lambda d: not d[6]):
        b = bs[bid]; n = np.array([nx, ny]); u = np.array([ny, -nx]); p = np.array([x, y]); f = face(n); stamp(ground.rectp(x, y, nx, ny, -w / 2 - .4, w / 2 + .4, 0, 7 if mn else 4)); cc = float(ids.index(bid)) if bid in ids else -1.; cc += 110. if cc >= 88 else 0.
        if mn and cc >= 0:
            can = getattr(b, 'can', None)                     # 처마가 있으면 이름판은 처마 앞 끝에
            if can and can[0] > .3: put('plate', *(p + n * (can[0] + .03) - u * can[2]), f, z=can[1] - .30, c2=cc)
            else: put('plate', *(p + n * (out(slots.modname(b, b.main, k, 'main')) + .02)), f, z=can[1] - .18 if can else z + 3.02 * b.H / 3.6, c2=cc)
            for d, s in [(d, s) for d in (5.5, 4.5, 7., 8.5) for s in (w / 2 + 2.4, -w / 2 - 2.4, w / 2 + 4, -w / 2 - 4)]:
                if put('totem', *(p + n * d + u * s), f, (1.1, .12), WALK, c2=cc): break
        s = rs.choice([-1, 1])
        for sg in (s, -s):
            if put('bins', *(p + n * .55 + u * sg * (w / 2 + 1.6)), f, (.70, .30), PAVE): break
        if mn or rs.rand() < .5:
            m = rs.randint(4, 10) if mn else rs.randint(2, 6)
            for sg, d in ((-s, 1.25), (s, 1.25), (-s, 5.), (s, 5.)):
                q0 = p + n * d + u * sg * (w / 2 + 3.4)
                if ok(rect(*(q0 + u * sg * m * .3), f, m * .3 + .3, .95), PAVE):
                    for i in range(m):
                        if rs.rand() < .85: nb += put(rs.choice(['bikeb', 'biker', 'bikew']), *(q0 + u * sg * i * .6), f + rs.normal(0, .05) + (np.pi if rs.rand() < .2 else 0), (.24, .85), PAVE, pad=0.)
                    break
        if rs.rand() < .55: [put(rs.choice(['kick', 'kicky']), *(p + n * (2.6 + i * .55) + u * s * (w / 2 + 1.3)), f + np.pi / 2 + rs.normal(0, .1), (.22, .6), PAVE, pad=0.) for i in range(rs.randint(1, 4))]
        if mn and rs.rand() < .8:
            for d, sg in ((4., -s), (4., s), (6.5, -s), (6.5, s)):
                if put('oboard', *(p + n * d + u * sg * (w / 2 + 5.5)), f, (1.45, .3), WALK): break
        if mn: put('ssmoke', *(p + n * 1.2 + u * s * (w / 2 + .9)), f, (.3, .1), PAVE)
        if b.use in ('dorm', 'guest', 'union', 'cafe', 'lib'): put('vend', *(p + n * .6 - u * s * (w / 2 + 3.)), f, (.55, .4), PAVE)
    print('자전거', nb)
halls_ = halls.bld
def special():
    bs = halls.bld(); nm = {b.name: b for b in bs.values() if b.name}; DD = ground.doors(); md = {}
    for d in DD:
        if d[6]: md.setdefault(d[7], d)
    b = nm.get('대학본부')                                       # 깃대 셋
    if b is not None and b.id in md:
        x, y, nx, ny, w, *_ = md[b.id]; n = np.array([nx, ny]); u = np.array([ny, -nx])
        for s0 in (9, -9, 12, -12, 6.5, -6.5):
            q = [np.array([x, y]) + n * 9 + u * (s0 + i * 2.6 * np.sign(s0)) for i in range(3)]
            if all(ok(rect(*c, 0, .35, .35)) for c in q): [put(f'flag{i}', *c, face(n) + .3, (.32, .32)) for i, c in enumerate(q)]; break
    for k in ('학생회관', '금정회관', '샛벌회관', '문창회관', '새벽벌도서관', '학생회관'):   # 파라솔 탁자
        b = nm.get(k)
        if b is None or b.id not in md: continue
        x, y, nx, ny, w, *_ = md[b.id]; c = np.array([x, y]) + np.array([nx, ny]) * 10; m = 0
        for q in c + rs.uniform(-15, 15, (160, 2)):
            if m < 6 and put('parasol', *q, rs.uniform(0, 6.28), (1.35, 1.35), PAVE + ('grass2',), pad=.35): m += 1
def undercars():
    """지하주차장에 세워 둔 차와 매단 안내판: {소품: [(회전, 자리, 색, 빛)]}"""
    import park as K, plaza; f = f'{CACHE}/park_l.npy'; L = np.load(f) if os.path.exists(f) else None; R = {}
    def lt(p):                                                 # 둘레 바닥의 밝은 쪽 값(차 밑 그늘은 빼고)
        if L is None: return .5
        a, b = K.ab(np.array(p) + np.stack([np.cos(np.arange(12) * .5236), np.sin(np.arange(12) * .5236)], 1) * 3.4).T; n = len(L); return float(np.percentile(L[np.clip(((b - 17.) / 104 * n).astype(int), 0, n - 1), np.clip(((a + 14.) / 104 * n).astype(int), 0, n - 1)], 70))
    def add(nm, p, d, c=0.): y = -np.asarray(d, float) / np.hypot(*d); R.setdefault(nm, []).append((np.array([[y[1], y[0], 0], [-y[0], y[1], 0], [0, 0, 1.]]), (float(p[0]), float(p[1]), K.ZH), float(c), lt(p)))
    for p, d, k, c, _ in K.cars(): add(f'car{k}', p, d, c)
    UA, VB = plaza.UA, plaza.VB
    for i, b in enumerate(K.AI): add('psign2', K.W(7.6, b), -UA); add('psign1' if i < 2 else 'psign2', K.W(76.4, b), UA)
    for (c, e), nm in zip(K.CORR, ('psign1', 'psign1', 'psign0')): u = (e - c) / np.hypot(*(e - c)); add(nm, e + u * 1.2, u)
    return R
_GL = []
def shade(p):
    """처마나 필로티 밑에서는 하늘이 안 보여도 둘레에서 빛이 든다: 발밑 바닥의 구운 간접광을 하늘빛의 몇 배인지로"""
    if not _GL: import cv2; from PIL import Image; a = np.asarray(Image.open(f'{WORK}/export/ground_lm.png'))[..., :3].astype('f4') / 255; e = a ** 2 * 1.5 @ np.array([.2126, .7152, .0722], 'f4'); _GL.append(cv2.GaussianBlur(e, (0, 0), 2.))
    e = _GL[0]; H, W = e.shape; j = np.clip(((Y1 - p[:, 1]) / (Y1 - Y0) * H).astype(int), 0, H - 1); i = np.clip(((p[:, 0] - X0) / (X1 - X0) * W).astype(int), 0, W - 1); return np.clip(e[j, i] / .4246 * .85, .14, .8)
def main():
    P = np.load(f'{CACHE}/plants.npz'); big = ~np.isin(P['t'], [trees.SN.index(k) for k in trees.LOW])
    for (x, y, _), b in zip(P['p'], big): j, i = int((y - Y0) / RES), int((x - X0) / RES); r = 3 if b else 2; occ[max(0, j - r):j + r, max(0, i - r):i + r] = True
    for g, w in L['steps']: stamp(g.buffer(w / 2 + .6))
    for g, p, w in L['bridge']: stamp(g.buffer(w / 2 + .8))
    ids = json.load(open(f'{WORK}/export/oname.json')); 
    import monuset; dr = Drape(); [stamp(p.buffer(.25)) for k in ('pz_wall', 'pz_field', 'pz_court', 'pz_key') for p in polys(R.get(k, Polygon()))]; EX = monuset.place(sys.modules[__name__], dr); XW, segs, node = marks(dr); [stamp(LineString([a, b]).buffer(3.2, cap_style=2)) for a, b, *_ in XW]; [stamp(p) for p in polys(R['ramp'].buffer(.4))]; [stamp(ground.rectp(x, y, nx, ny, -w / 2 - .4, w / 2 + .4, 0, 7 if mn else 4)) for x, y, nx, ny, w, z, mn, *_ in ground.doors()]; fields(dr); parking(dr, segs); doorside(ids); special(); street(XW, segs, node); dr.build()
    import halls                                              # 건물 안에 놓인 것(지도의 코트가 건물과 겹치는 곳)은 뺀다
    W = shapely.union_all([b.poly.buffer(-.30) for b in halls.bld().values()]); shapely.prepare(W); cut = {}
    for nm in list(PLC):
        p = np.array([r[1] for r in PLC[nm]]); k = shapely.contains_xy(W, p[:, 0], p[:, 1]) & (p[:, 2] < gridz.hz(p[:, 0], p[:, 1]) + 4.5)          # 옥상 주차장의 차는 둔다
        if k.any(): cut[nm] = int(k.sum()); PLC[nm] = [r for r, q in zip(PLC[nm], k) if not q]
        if not PLC[nm]: del PLC[nm]
    print('건물 안이라 뺀 것', cut); N = sorted(PLC); off = 0; J = {}; O = []; TR = P['p'][big]; Tt, Ts = P['t'][big], P['s'][big]; I = json.load(open(f'{WORK}/export/tree/tree.json'))['info']; TH, TW = np.array([I[k]['H'] for k in trees.SN])[Tt] * Ts, np.array([I[k]['W'] for k in trees.SN])[Tt] * Ts
    for nm in N:
        M = np.array([r[0] for r in PLC[nm]]); p = np.array([r[1] for r in PLC[nm]]); c = np.array([r[2] for r in PLC[nm]]); n = len(p); Q = p + [0, 0, 1.2] if nm != 'plate' else p - M[:, :, 1] * .7 / np.linalg.norm(M[:, :, 1], axis=1, keepdims=True); wat = nm.startswith('wat'); Q = np.concatenate([v[0] for v in monuset.waters(R, gridz.hz)[int(nm[3:])][1]])[::3] + p[0] + [0, 0, .6] if wat else Q; S = vis.sun(Q, 5, .6); K = vis.sky(Q); cc = TR + np.c_[0 * TH, 0 * TH, TH * .66]
        for i in range(0, len(Q), 256): d = cc[None] - Q[i:i + 256, None]; a = d @ vis.SUN; r = np.linalg.norm(d - a[..., None] * vis.SUN, axis=2); S[i:i + 256] *= np.prod(np.where(a > 0, 1 - .78 * np.clip(1.25 - r / (TW * .42), 0, 1), 1), 1); K[i:i + 256] *= np.clip(1 - .55 * (np.exp(-(np.hypot(d[..., 0], d[..., 1]) / (TW * .5)) ** 2)).sum(1), .35, 1)
        if not wat: K = np.maximum(K, shade(p))
        if wat: S, K = np.full(1, S.mean()), np.full(1, K.mean())          # 물은 넓어서 여러 점의 평균
        X, Y, Z = M[:, :, 0], M[:, :, 1], M[:, :, 2]; g = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); X, Y, Z, o = g(X), g(Z), -g(Y), g(p); A = np.concatenate([np.stack([X[:, i] for _ in (0,)] + [Y[:, i], Z[:, i], o[:, i]], 1) for i in range(3)], 1); O.append(np.c_[A, S, K, c, rs.rand(n)].astype('<f4')); J[nm] = [off, n]; off += n
    PK = undercars()                                          # 지하주차장 안: 이름 앞에 pk_. 값 = (-1, 등불 밝기, 색, 난수). 바깥 소품의 난수가 안 바뀌게 맨 뒤에
    for nm in sorted(PK):
        M = np.array([r[0] for r in PK[nm]]); p = np.array([r[1] for r in PK[nm]]); X, Y, Z, o_ = [np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) for v in (M[:, :, 0], M[:, :, 2], -M[:, :, 1], p)]; O.append(np.c_[np.concatenate([np.stack([X[:, i], Y[:, i], Z[:, i], o_[:, i]], 1) for i in range(3)], 1), np.full(len(p), -1.), [r[3] for r in PK[nm]], [r[2] for r in PK[nm]], np.random.RandomState(7).rand(len(p))].astype('<f4')); J['pk_' + nm] = [off, len(p)]; off += len(p)
    o = f'{WORK}/export/oprop'; os.makedirs(o, exist_ok=True); np.concatenate(O).tofile(f'{o}/place.dat'); json.dump(J, open(f'{o}/place.json', 'w')); pickle.dump(dict(plc=PLC, ex=EX, pk=PK), open(f'{CACHE}/oplace.pkl', 'wb')); print({k: v[1] for k, v in J.items()}, '합계', off)
if __name__ == '__main__':
    import sys, time; t = time.time(); sys.modules['oplace'] = sys.modules['__main__']; main(); print(round(time.time() - t, 1), 's')
