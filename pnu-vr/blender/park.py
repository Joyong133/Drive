"""204 넉넉한터 지하주차장(광장 밑 한 층)과 거기로 내려가는 차 입구 셋, 계단실 둘.
윤곽은 공식 연면적 8,446 m2 와 계단실·차 입구의 자리로 정했고, 바닥·기둥·등은 학교 사진(204)을 보고 맞췄다. 칸 배치는 추정.
좌표 (a, b) = 넉넉한터 운동장 좌표 plaza.P (a 남쪽, b 동쪽)"""
import numpy as np, shapely, math, triangle
import shapely.affinity as AF
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import plaza as PZ
from common import polys, lines
ZH, HC, HB = 29.30, 3.75, 3.13                                    # 바닥 높이, 천장, 보 밑까지
RW, TH = 3.3, 3.3                                                 # 차 입구 굴의 반폭, 높이
def ab(p): d = np.asarray(p, float) - PZ.A0; return np.stack([d @ PZ.UA, d @ PZ.VB], -1)
def W(a, b): return PZ.A0 + np.multiply.outer(np.asarray(a, float), PZ.UA) + np.multiply.outer(np.asarray(b, float), PZ.VB)
def T(g): return AF.affine_transform(g, [PZ.UA[0], PZ.VB[0], PZ.UA[1], PZ.VB[1], *PZ.A0])
AI = [102.9 - 16.2 * i for i in range(6)]                         # 남북으로 난 찻길 가운데 b
CA = [1.25, *(9.35 + 8.1 * k for k in range(9)), 82.25]; CB = [106.95 - 8.1 * j for j in range(11)]          # 기둥 줄
# 차 입구: (이름, 안쪽 끝 a, b)
_RB, _TA, _TC = ab(PZ.RB[0]), ab(PZ.TA), ab(PZ.TC)
CORR = [(np.array(PZ.RB[0]), W(3.2, _RB[1])), (np.array(PZ.TC), W(_TC[0], 82.3)), (np.array(PZ.TA), W(_TA[0], 106.0))]          # ground.underpass 의 port 순서(북쪽 경사로, 남쪽 경사로, 진입로 옹벽)
# 계단실: 문 안쪽에서 서쪽(-b)으로 곧게 내려간다. x = 문을 바라보고 오른쪽(+, 북쪽)
class Stair:
    """top: 문 안 바닥 높이. 치수: 참 1.2, 열일곱 단, 참 1.3, 열일곱 단"""
    N, TR = 18, .27; L0, L1 = 1.2, 1.3
    def __init__(s, c, f, L, x0, x1, top): f = np.asarray(f, float); s.o = np.asarray(c, float) + f * (L / 2 - .28); s.y = -f; s.x = np.array([-f[1], f[0]]); s.x0, s.x1, s.L, s.top = x0, x1, L, top; s.r = (top - ZH) / (2 * s.N); r = (s.N - 1) * s.TR; s.ys = np.cumsum([s.L0, r, s.L1, r]); s.end = float(s.ys[-1])
    def p(s, x, y): return s.o + s.x * np.asarray(x, float)[..., None] + s.y * np.asarray(y, float)[..., None] if np.ndim(x) or np.ndim(y) else s.o + s.x * x + s.y * y
    def poly(s, x0, x1, y0, y1): return Polygon([s.p(x0, y0), s.p(x1, y0), s.p(x1, y1), s.p(x0, y1)])
    def patches(s):
        """walk.gd 가 쓰는 발 높이 조각: (y0, y1, z0, z1)"""
        a, b, c, d = s.ys; m = s.top - s.r * s.N; return [(-.05, a, s.top, s.top), (a, b, s.top, m), (b, c, m, m), (c, d, m, ZH), (d, d + .9, ZH, ZH)]
def stair_mesh(s, mt, D, GS, mk):
    """계단 껍데기: 단, 옆벽, 비스듬한 천장, 난간 둘과 가운데 난간, 등. 돌려주는 것 = 벽 선"""
    up, dn = np.array([0, 0, 1.]), np.array([0, 0, -1.]); f = np.r_[s.y, 0]; q = lambda x, y, z: np.r_[s.p(x, y), z]; w = s.x1 - s.x0; ye = np.r_[0, s.ys[0] + np.arange(s.N) * s.TR, s.ys[2] + np.arange(s.N) * s.TR]; zs = s.top - s.r * np.arange(2 * s.N); yn = np.r_[ye[1:s.N + 1], s.ys[2] + np.arange(s.N) * s.TR]; ST_, WA = D('granite', 'mgrey'), D('concrete', 'offwhite')
    yb = np.r_[0, s.ys[0] + np.arange(s.N) * s.TR, s.ys[2] + np.arange(s.N) * s.TR]          # 단이 떨어지는 자리(앞 것은 참 끝)
    Li = s.L - .56; y1 = Li + .10; z1 = s.top - .235 - .50; zc = lambda y: np.where(y <= y1, z1, z1 - (y - y1) / (s.end - y1) * (z1 - ZH - 2.45)); lamps = np.array([q((s.x0 + s.x1) / 2, y, float(zc(np.array(y))) - .10) for y in np.linspace(y1 + .5, s.end - .5, 3)] + [q((s.x0 + s.x1) / 2, y, s.top + 2.45) for y in (1.6, 4.6)])
    def li(p, n):
        p = np.asarray(p, float); n = np.broadcast_to(np.asarray(n, float), p.shape); e = np.full(len(p), .10); y = (p[:, :2] - s.o) @ s.y; e += .30 * np.clip(1 - y / 7.5, 0, 1) ** 1.5 * (.6 + .4 * n[:, 2])
        for l in lamps: v = l - p; r2 = (v ** 2).sum(1) + .1; r = np.sqrt(r2); e += 2.0 * np.clip((v * n).sum(1) / r, 0, 1) / (r2 + .4)
        return np.clip(e, 0, 1.5)
    def quad(a, C, n, us=None):
        a = np.array(a); m = np.cross(a[1] - a[0], a[3] - a[0]); a = a if m @ n > 0 else a[::-1]; mt.quads(a[None], C, None if us is None else np.asarray(us, float)[None]); mt.L[-1][:, 0] = li(a + np.asarray(n) * .03, n)
    zz = s.top; y = 0.; seq = [(s.L0, 0)] + [(s.TR, 1)] * (s.N - 1) + [(s.L1, 1)] + [(s.TR, 1)] * (s.N - 1) + [(.0, 1)]          # (디딤 깊이, 앞에 단이 있나)
    for t, r in seq:
        if r: quad([q(s.x0, y, zz - s.r), q(s.x1, y, zz - s.r), q(s.x1, y, zz), q(s.x0, y, zz)], ST_, f); quad([q(s.x0, y - .045, zz + .004), q(s.x1, y - .045, zz + .004), q(s.x1, y - .005, zz + .004), q(s.x0, y - .005, zz + .004)], D('concrete', 'yellow'), up); zz -= s.r
        if t > 0: quad([q(s.x0, y, zz), q(s.x1, y, zz), q(s.x1, y + t, zz), q(s.x0, y + t, zz)], ST_, up)
        y += t
    ys = np.r_[np.linspace(0, Li, 7), y1, np.linspace(y1, s.end, 6)[1:]]; F = np.array(s.patches()); zf = np.interp(ys, np.r_[F[0, 0], F[:-1, 1]], np.r_[F[0, 2], F[:-1, 3]]); zt = np.where(ys <= Li + 1e-6, s.top - .235 + .22, zc(ys)); wl = []
    for x, sg in ((s.x0, 1), (s.x1, -1)):
        n = np.r_[s.x * sg, 0]; wl.append((*s.p(x, -.02), *s.p(x, s.end)))
        for i in range(len(ys) - 1):
            a, b = ys[i], ys[i + 1]
            for u0, u1, m in ((-.4, 1.05, D('granite', 'offwhite')), (1.05, None, WA)):
                za, zb = zf[i] + u0, zf[i + 1] + u0; zc_, zd = (zf[i] + u1, zf[i + 1] + u1) if u1 else (zt[i], zt[i + 1]); zc_, zd = min(zc_, zt[i]), min(zd, zt[i + 1])
                if zc_ - za < .01 and zd - zb < .01: continue
                quad([q(x, a, za), q(x, b, zb), q(x, b, max(zd, zb + .001)), q(x, a, max(zc_, za + .001))], m, n, [(a / 2.4, za / 2.4), (b / 2.4, zb / 2.4), (b / 2.4, zd / 2.4), (a / 2.4, zc_ / 2.4)])
        rz = lambda y: np.interp(y, ys, zf) + .92; xx = x + sg * .07; P = [q(xx, y, float(rz(y))) for y in (.35, s.ys[0], s.ys[1], s.ys[2], s.end - .1)]
        for a, b in zip(P[:-1], P[1:]): mt.cyl(a, b, .024, D('concrete', 'silver'), 6, caps=True); [mt.L[k].__setitem__((slice(None), 0), .45) for k in range(len(mt.L) - 3, len(mt.L))]
    xm = (s.x0 + s.x1) / 2; P = [q(xm, y, float(rz(y))) for y in (s.ys[0] + .15, s.ys[1], s.ys[2], s.end - .15)]          # 가운데 난간
    for a, b in zip(P[:-1], P[1:]): mt.cyl(a, b, .024, D('concrete', 'silver'), 6, caps=True); [mt.L[k].__setitem__((slice(None), 0), .45) for k in range(len(mt.L) - 3, len(mt.L))]
    for y in np.linspace(s.ys[0] + .15, s.end - .15, 9): a = q(xm, y, float(rz(y)) - .92); mt.cyl(a, a + [0, 0, .92], .019, D('concrete', 'silver'), 6, caps=False); mt.L[-1][:, 0] = .4
    wl.append((*s.p(xm, s.ys[0] + .15), *s.p(xm, s.end - .15)))
    yy = np.r_[y1 - .34, y1, np.linspace(y1, s.end, 6)[1:]]          # 천장: 뒷벽 밑에서 비스듬히
    for a, b in zip(yy[:-1], yy[1:]): za, zb = [float(zc(np.array(t))) for t in (a, b)]; n = np.cross(q(0, b, zb) - q(0, a, za), np.r_[s.x, 0]); n = n / np.linalg.norm(n); n = n if n[2] < 0 else -n; quad([q(s.x0, a, za), q(s.x1, a, za), q(s.x1, b, zb), q(s.x0, b, zb)], WA, n)
    for l in lamps[:3]:
        y = float((l[:2] - s.o) @ s.y); za, zb = [float(zc(np.array(t))) - .03 for t in (y - .3, y + .3)]; n = np.array([0, 0, -1.])
        for x in (xm - w / 4, xm + w / 4): a = np.array([q(x - .15, y - .3, za), q(x + .15, y - .3, za), q(x + .15, y + .3, zb), q(x - .15, y + .3, zb)]); a = a if np.cross(a[1] - a[0], a[3] - a[0])[2] < 0 else a[::-1]; mt.quads(a[None], D('granite', 'offwhite')); mt.L[-1][:] = (9., 0)
    a = [q(xm + dx, s.end + .06, ZH + z) for dx, z in ((-.30, 2.56), (.30, 2.56), (.30, 2.80), (-.30, 2.80))]; quad(a, D('concrete', 'exit'), f); mt.L[-1][:] = (4.5, 0)          # 초록 비상구등(주차장 쪽)
    a = [q(x, s.end - .02, ZH + z) for x, z in ((s.x0, 0), (s.x1, 0), (s.x1, 2.45), (s.x0, 2.45))]; mk.face(a, D('concrete', 'mgrey'), -f); mk.L[-1][:] = (.12, 0); return wl
Stair.mesh = stair_mesh
TOP = PZ.ZP + .13 + .235
ST = [Stair(PZ.BN, PZ.VB, 7.4, -1.74, 1.74, TOP), Stair(PZ.BO, PZ.BD, 8.8, -2.24, 2.24, TOP)]          # 계단실 폭 3.8, 4.8 m 를 다 쓰는 넓은 계단
def hall():
    """주차장 윤곽(a, b)"""
    g = box(-2.2, 19., 88., 111.)
    for q in (box(72.5, 88.6, 90, 112), box(73.9, 82.3, 82.7, 112), box(15.7, 106., 24.1, 112), box(-3, 102.8, 3.2, 112)): g = g.difference(q)
    for s in ST:
        q = ab(s.p(np.array([s.x0 - .15, s.x1 + .15]), np.array([s.end, s.end]))); b = q[:, 1].mean(); a1 = q[:, 0].max(); g = g.difference(box(-3, b, a1 + .3, 91.4) if a1 < 20 else box(82.7, b, 90, 112))
        k = lambda y0, y1, e: Polygon(ab(np.array(s.poly(s.x0 - e, s.x1 + e, y0, y1).exterior.coords))); g = shapely.difference(g, k(-1, s.end, .3)); g = unary_union([g, k(s.end, s.end + .8, 0.)])          # 계단 끝선에 딱 맞춘다
    return shapely.make_valid(g).simplify(.005)
H = hall(); HW_ = T(H)
def rows():
    """주차 칸 묶음: (칸 셋이 나란한 방향의 시작, 'a'|'b', 안쪽 끝, 앞쪽) -> 칸 목록 [(가운데 a, b, 앞을 보는 방향(a, b), 폭방향)]"""
    R = []; ok = H.buffer(-.02)
    def tri(o, n, k):                                             # o: 앞 모서리 가운데, n: 뒤쪽을 보는 방향, k: 옆 방향
        q = [(o + k * (j * 2.5) + n * 2.5, n, k) for j in (-1, 0, 1)]; z = Polygon([o - k * 3.75, o + k * 3.75, o + k * 3.75 + n * 5.05, o - k * 3.75 + n * 5.05])
        if ok.contains(z): R.append((z, [(c, -n, k) for c, n, k in q]))
    A = np.array
    for i, c in enumerate(AI):
        for k in range(8):
            m = 9.35 + 8.1 * k + 4.05
            if i < len(AI) - 1: tri(A([m, c - 3.05]), A([0, -1.]), A([1., 0]))
            if i > 0: tri(A([m, c + 3.05]), A([0, 1.]), A([1., 0]))
            if i == 0 and 24.4 < m - 3.75 and m + 3.75 < 72.4: tri(A([m, c + 3.0]), A([0, 1.]), A([1., 0]))
    for j in range(5, 11):
        m = CB[j] + 4.05 - .0
        if m + 3.75 < 74.6: tri(A([2.90, m]), A([-1., 0]), A([0, 1.])); tri(A([82.9, m]), A([1., 0]), A([0, 1.]))
    return R
ROWS = rows(); BAYS = [q for _, B in ROWS for q in B]
def cars():
    """세워 둔 차: (x, y, 앞을 보는 방향, 종류, 색, 칸 번호)"""
    r = np.random.RandomState(204); o = []
    for i, (c, f, k) in enumerate(BAYS):
        if r.rand() > .58: continue
        g = f if r.rand() < .82 else -f; d = PZ.UA * g[0] + PZ.VB * g[1]; p = W(*(c + f * r.uniform(-.25, .1) + k * r.normal(0, .05))); o.append((p, d, int(r.choice(4, p=[.42, .38, .13, .07])), int(r.choice(12, p=[.27, .20, .13, .14, .07, .04, .04, .03, .03, .02, .02, .01])), i))
    return o
COLS = [(a, b) for a in CA for b in CB if H.buffer(-.55).contains(Point(a, b)) and not (abs(a - 9.35) < .1 and b > 103) and not any(z.buffer(-.02).intersects(box(a - .28, b - .28, a + .28, b + .28)) for z, _ in ROWS)]
LA, LB = 9.35 + 2.025, 102.9                                      # 등 격자의 기준: a 4.05 m, b 8.1 m 간격(ground.gdshader 의 바닥 비침과 같다)
LAMPS = [(LA + 4.05 * i, LB - 8.1 * j) for i in range(-4, 20) for j in range(-1, 11) if H.buffer(-.75).contains(Point(LA + 4.05 * i, LB - 8.1 * j))]
MOUTH = {}                                                        # 굴마다 입구 면의 바깥 방향(build 가 채운다)
def zcorr(i, v, zp):
    """차 입구 굴의 바닥 높이"""
    c, e = CORR[i]; v = np.asarray(v, float); l = np.hypot(*(e - c)); s = np.clip((v - c) @ (e - c) / l / l, 0, 1); s = s * s * (3 - 2 * s) * .35 + s * .65; return zp + (ZH - zp) * s * np.clip((c - v) @ MOUTH[i] / 1.6, 0, 1)          # 입구 면이 굴 방향과 비스듬해도 그 면에서는 길 높이와 꼭 같다
def tz(v, zp):
    """바닥 높이: 주차장은 평평, 굴은 비탈"""
    v = np.asarray(v, float); z = np.full(len(v), ZH); inn = shapely.contains_xy(HW_.buffer(.02), v[:, 0], v[:, 1]); q = shapely.points(v); D = np.array([shapely.distance(LineString([c, e]), q) for c, e in CORR]); k = D.argmin(0)
    for i in range(3): m = (~inn) & (k == i); z[m] = zcorr(i, v[m], zp[i])
    return z

# ---------------------------------------------------------------- 메시
IO = 4.6                                                          # 등 하나의 세기(빛 단위: 조도 / 파이, m2)
def frame(e): e = np.asarray(e, float); e = e / np.hypot(*e); return e, np.array([-e[1], e[0]])
def corridors(port):
    """차 입구 굴 셋의 평면. 경사로와 만나는 면에서 똑바로 자르고 주차장과는 딱 붙인다"""
    o = []
    for (c, d, z), (c0, e) in zip(port, CORR):
        c, d = np.asarray(c, float), np.asarray(d, float); u, _ = frame(e - c0); g = unary_union([LineString([c0, e + u * .4]).buffer(RW, cap_style=2), LineString([c - d * 2.2, c + d * .3]).buffer(RW, cap_style=2)]); g = g.convex_hull if g.area > .97 * g.convex_hull.area else g; r = np.array([d[1], -d[0]]) * (RW + 3); g = g.difference(Polygon([c + r, c + r + d * 6, c - r + d * 6, c - r])).difference(HW_); o.append(max(polys(g), key=lambda q: q.area))
    return o
def light(p, n, L, port, seen=None):
    """등과 입구 하늘빛의 해석식(가려짐은 무시). 굽기 전의 값이자 굽지 않는 자리의 값"""
    p, n = np.asarray(p, float), np.broadcast_to(np.asarray(n, float), np.shape(p)); e = np.full(len(p), .10)
    for k in range(0, len(p), 4000):
        q, m = p[k:k + 4000], n[k:k + 4000]; v = L[None] - q[:, None]; r2 = (v ** 2).sum(2) + .05; l = np.sqrt(r2); c = np.clip((v * m[:, None]).sum(2) / l, 0, 1); e[k:k + 4000] += np.where(r2 < 500, IO * c * (.35 + .65 * np.clip(v[..., 2] / l, 0, 1)) / (r2 + .3), 0).sum(1)
    for i, (c, d, z) in enumerate(port):
        if seen is not None and i != seen: continue
        c, d = np.asarray(c, float), np.asarray(d, float); v = np.r_[c, z + TH / 2] - p; r2 = (v ** 2).sum(1) + 3.; l = np.sqrt(r2); v2 = v + np.r_[d, 0] * 4; l2 = np.linalg.norm(v2, axis=1); e += .55 * (2 * RW * TH) * np.clip((v2 * n).sum(1) / l2 * .8 + .2, 0, 1) * np.clip((v @ np.r_[d, 0]) / l, 0, 1) / (np.pi * r2)
    return np.clip(e, 0, 1.6)
def strip(mb, c, vn, z0, z1, C, gs, L, us=0.):
    """세로 벽 띠. c: 점(왼쪽이 안쪽), vn: 점마다 안쪽 법선, z0/z1: 점마다 높이, L(p, n): 빛"""
    k = len(c); i = np.arange(k - 1); s = us + np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; P0, P1 = np.c_[c, z0], np.c_[c, z1]; N = np.c_[vn, 0 * s]; o = np.c_[vn * .03, 0 * s]; T_ = np.concatenate([np.stack([i, i + 1, i + 1 + k], 1), np.stack([i, i + 1 + k, i + k], 1)]); u = c[-1] - c[0]; T_ = T_ if u[1] * vn[0, 0] - u[0] * vn[0, 1] > 0 else T_[:, ::-1]; mb.add(np.concatenate([P0, P1]), np.concatenate([N, N]), np.concatenate([np.c_[s, z0], np.c_[s, z1]]) / gs, T_, C, L=np.c_[np.r_[L(P0 + o, N), L(P1 + o, N)], np.zeros(2 * k)])
def runs(ring, cut, seg=1.35):
    """둘레에서 뚫린 데를 뺀 벽 줄들: (점, 안쪽 법선). 안쪽이 왼쪽(반시계)"""
    g = ring.difference(cut) if cut is not None else ring; g = shapely.line_merge(g) if g.geom_type == 'MultiLineString' else g; o = []
    for l in lines(g):
        c = np.array(l.simplify(.004).coords)[:, :2]
        for a, b in zip(c[:-1], c[1:]):
            n = max(1, int(round(np.hypot(*(b - a)) / seg)))
            if np.hypot(*(b - a)) < .02: continue
            t = np.linspace(0, 1, n + 1)[:, None]; u, w = frame(b - a); o.append((a + (b - a) * t, np.broadcast_to(w, (n + 1, 2))))
    return o
def cells(P, segs, opt='pQ'):
    """선분들을 다 지키는 삼각분할"""
    v = {}; V = []; S = []
    def vi(p):
        k = (round(p[0] * 2000), round(p[1] * 2000))
        if k not in v: v[k] = len(V); V.append(p)
        return v[k]
    for l in segs:
        c = np.array(l.coords)[:, :2]; i = [vi(p) for p in c]; S += [(a, b) for a, b in zip(i[:-1], i[1:]) if a != b]
    t = triangle.triangulate(dict(vertices=np.array(V), segments=np.array(S)), opt); return t['vertices'], t['triangles']
def ccw(v, I): a, b, c = v[I[:, 0]], v[I[:, 1]], v[I[:, 2]]; s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); return np.where(s[:, None] < 0, I[:, ::-1], I)
def paint():
    """바닥 그림(a, b): 흰 선, 화살표, 붉은 주차 칸"""
    ln = []; bay = []
    for z, B in ROWS:
        bay.append(z); (c, f, k) = B[1]; fr = c + f * 2.5; bk = c - f * 2.5
        for j in (-1.5, -.5, .5, 1.5): p = k * j * (2.5 - (.1 / 3 if abs(j) > 1 else 0)); ln.append(LineString([fr + p, bk + p]).buffer(.05, cap_style=2))
    ar = []
    def arrow(a, b, d): d = np.array(d, float); s = np.array([-d[1], d[0]]); q = lambda t, w: np.array([a, b]) + d * t + s * w; ar.append(Polygon([q(-2.3, -.11), q(.5, -.11), q(.5, -.46), q(2.3, 0), q(.5, .46), q(.5, .11), q(-2.3, .11)]))
    for i, b in enumerate(AI):
        for a in (19.5, 43.8, 68.1): arrow(a, b, (1 if i % 2 else -1, 0))
    for b in (30.0, 46.2, 62.4): arrow(5.9, b, (0, 1)); arrow(78.2, b, (0, -1))
    return unary_union(ln).intersection(H), unary_union([g for g in ar if H.contains(g)]), unary_union(bay)
def build(met, port):
    """ground.underpass 가 부른다. park: 주차장 안(u_), tunnel: 차 입구 굴과 계단(늘 보임), plug: 주차장을 안 그릴 때 굴 끝을 막는 판(k_)"""
    from meshlib import MB, Rz, T as Tr
    from mats import PNAME, IDX, SIZE
    G = IDX['ground']; GS = SIZE['ground']; C = lambda lay, pal, fl=0: ((G[lay] if lay else 255) / 255., fl / 255., 0, PNAME[pal] / 255.); D = lambda lay, pal: (G[lay] / 255., G[lay] / 255., 0, PNAME[pal] / 255.)          # C: park.gdshader, D: ground.gdshader
    MOUTH.update({i: np.asarray(d, float) for i, (_, d, _) in enumerate(port)}); mu, mt, mk = met.setdefault('park', MB()), met.setdefault('tunnel', MB()), met.setdefault('plug', MB()); zp = [float(z) for *_, z in port]; CO = corridors(port); wl = []; HX = shapely.geometry.polygon.orient(HW_)
    lh = np.c_[W(*np.array(LAMPS).T), np.full(len(LAMPS), ZH + 2.93)]; lc = []
    for i, (c, e) in enumerate(CORR): n = max(2, int(np.hypot(*(e - c)) // 4)); lc += [(*(c + (e - c) * t), float(zcorr(i, (c + (e - c) * t)[None], zp[i])[0]) + TH - .12) for t in (np.arange(n) + .5) / n]
    lc = np.array(lc); LL = np.concatenate([lh, lc]); lit = lambda p, n: light(p, n, LL, port); up, dn = np.array([0, 0, 1.]), np.array([0, 0, -1.])
    # 바닥: 색이 바뀌는 선을 모두 지키는 큰 삼각형들. 빛은 라이트맵
    ln_, ar_, by_ = paint(); wh = unary_union([ln_, ar_]); S = [l for g in (H.boundary, *(p.boundary for p in polys(wh)), *(p.boundary for p in polys(by_))) for l in lines(g)]; v, I = cells(H, lines(shapely.unary_union(S, grid_size=.0005))); m = v[I].mean(1); k = shapely.contains_xy(H, *m.T); I, m = ccw(v, I[k]), m[k]; w_ = shapely.contains_xy(wh, *m.T); b_ = shapely.contains_xy(by_, *m.T) & ~w_; I = I[:, ::-1] if np.cross(np.r_[PZ.UA, 0], np.r_[PZ.VB, 0])[2] < 0 else I
    for q, pal in ((w_, 'epwhite'), (b_, 'epred'), (~w_ & ~b_, 'epgreen')):
        u, J = np.unique(I[q], return_inverse=True); x = W(*v[u].T); mu.add(np.c_[x, np.full(len(x), ZH)], up, x / 2., J.reshape(-1, 3), C(None, pal, 1), L=np.c_[np.full(len(x), .3), 0 * x[:, 0]])
    # 천장: 골판 데크. 보는 두 방향으로 지나고 그 사이에 작은 보
    v, I = cells(H, lines(H.boundary)); k = shapely.contains_xy(H, *v[I].mean(1).T); x = W(*v.T); mu.add(np.c_[x, np.full(len(x), ZH + HC)], dn, np.c_[v[:, 1], v[:, 0]], ccw(x, I[k])[:, ::-1], C(None, 'deck', 2), L=(.2, 0))
    def beam(p, q, w, zb, seg=2.025):
        for l in lines(LineString([p, q]).intersection(H)):
            c = W(*np.array(l.coords)[[0, -1]].T); L_ = np.hypot(*(c[1] - c[0]))
            if L_ < .5: continue
            n = max(1, int(round(L_ / seg))); t = np.linspace(0, 1, n + 1)[:, None]; x = c[0] + (c[1] - c[0]) * t; u, s = frame(c[1] - c[0]); B = C(None, 'epwhite', 5)
            for sg in (-1, 1): y = x + s * sg * w / 2; strip(mu, y, np.broadcast_to(s * sg, y.shape), np.full(n + 1, ZH + zb), np.full(n + 1, ZH + HC), B, 2.4, lit)
            j = np.arange(n); P0, P1 = np.c_[x + s * w / 2, np.full(n + 1, ZH + zb)], np.c_[x - s * w / 2, np.full(n + 1, ZH + zb)]; P = np.concatenate([P0, P1]); mu.add(P, dn, P[:, :2] / 2.4, np.concatenate([np.stack([j, j + 1, j + n + 2], 1), np.stack([j, j + n + 2, j + n + 1], 1)]), B, L=np.c_[lit(P - [0, 0, .03], dn), np.zeros(len(P))])
    a0, b0, a1, b1 = H.bounds
    for a in CA: beam((a, b0), (a, b1), .42, HB - .02)
    for b in CB: beam((a0, b), (a1, b), .40, HB)
    for b in [*(q - 4.05 for q in CB[:-1]), CB[0] + 4.05 - .45]: beam((a0, b), (a1, b), .24, HB + .16)
    # 기둥: 아래는 노란 칠, 주황 띠
    M = np.eye(4); M[:2, 0], M[:2, 1] = PZ.VB, -PZ.UA; h = .30
    for a, b in COLS:
        o = W(a, b); q = np.array([[-h, -h], [h, -h], [h, h], [-h, h]]) @ M[:2, :2].T + o; wl += [(*q[i], *q[(i + 1) % 4]) for i in range(4)]
        for i in range(4):
            c = np.array([q[i], q[(i + 1) % 4]]); u, s = frame(c[1] - c[0]); s = s if s @ (c.mean(0) - o) > 0 else -s; vn = np.broadcast_to(s, (2, 2))
            for z0, z1, m_ in ((0, .10, C(None, 'char', 4)), (.10, 1.12, C(None, 'epyel', 4)), (1.12, 1.30, C(None, 'eporg', 4)), (1.30, HB, C(None, 'epwhite', 5))): strip(mu, c, vn, np.full(2, ZH + z0), np.full(2, ZH + z1), m_, 2.4, lit)
    # 벽: 뚫린 데(굴, 계단)는 비우고 위만 막는다
    ops = [(g.buffer(.03, join_style=2), TH) for g in CO] + [(s.poly(s.x0, s.x1, s.end - .5, s.end + .02), 2.45) for s in ST]; cut = unary_union([g for g, _ in ops]); WB = ((0, .12, C(None, 'char', 4)), (.12, 1.10, C(None, 'epdado', 4)), (1.10, 1.22, C(None, 'eporg', 4)), (1.22, HC, C(None, 'epwhite', 5)))
    for c, vn in runs(HX.exterior, cut):
        wl.append((*c[0], *c[-1])); [strip(mu, c, vn, np.full(len(c), ZH + z0), np.full(len(c), ZH + z1), m_, 2.4, lit) for z0, z1, m_ in WB]
    for g, z in ops: [strip(mu, c, vn, np.full(len(c), ZH + z), np.full(len(c), ZH + HC), C(None, 'epwhite', 5), 2.4, lit) for c, vn in runs(HX.exterior.intersection(g), None)]
    # 등: 매단 형광등. 켜진 관(아래와 옆) + 흰 등기구 + 매단 줄
    for a, b in LAMPS:
        X = lambda A, B, Z: np.c_[W(np.asarray(A, float) + a, np.asarray(B, float) + b), np.asarray(Z, float) + ZH]; l, w = .62, .035; z0, z1, z2 = 2.86, 2.93, 2.985
        def bx(l, w, z0, z1, m_, L, top): q = [[(-l, s * w, z0), (l, s * w, z0), (l, s * w, z1), (-l, s * w, z1)] for s in (-1, 1)] + [[(-l, -w, z0), (l, -w, z0), (l, w, z0), (-l, w, z0)]] + ([[(-l, -w, z1), (l, -w, z1), (l, w, z1), (-l, w, z1)]] if top else []) + [[(s * l, -w, z0), (s * l, w, z0), (s * l, w, z1), (s * l, -w, z1)] for s in (-1, 1)]; [face(mu, X(*np.array(r).T), m_, np.r_[W(a, b), ZH + (z0 + z1) / 2], L) for r in q]
        bx(l, w, z0, z1, C(None, 'white', 3), 7., False); bx(l + .03, .062, z1, z2, C(None, 'white', 4), .55, True)
        for s in (-.45, .45): p = X([s, s], [0, 0], [z2, HC]); mu.cyl(p[0], p[1], .008, C(None, 'silver', 4), 3, caps=False); mu.L[-1][:] = (.3, 0)
    # 배관: 붉은 소화 배관과 전선 받침이 찻길을 따라간다
    for b in AI:
        for l in lines(LineString([(a0, b - 2.55), (a1, b - 2.55)]).intersection(H.buffer(-.1))):
            c = np.array(l.coords); n = max(1, int(round(l.length / 4.05))); t = np.linspace(0, 1, n + 1)[:, None]; x = np.c_[W(*(c[0] + (c[-1] - c[0]) * t).T), np.full(n + 1, ZH + HB - .09)]
            for p, q in zip(x[:-1], x[1:]): mu.cyl(p, q, .042, C(None, 'hydrant', 4), 6, caps=False); mu.L[-1][:, 0] = lit(mu.P[-1] + mu.N[-1] * .03, mu.N[-1])
        for l in lines(LineString([(a0, b + 2.6), (a1, b + 2.6)]).intersection(H.buffer(-.1))):
            c = np.array(l.coords); n = max(1, int(round(l.length / 4.05))); t = np.linspace(0, 1, n + 1); u = c[0] + (c[-1] - c[0]) * t[:, None]
            for p, q in zip(u[:-1], u[1:]):
                for da, db, zz in (((-.15, -.15), (0, 1), (0, 0)),): pass
                r = [np.r_[W(*(p + [0, -.16])), ZH + HB - .10], np.r_[W(*(q + [0, -.16])), ZH + HB - .10], np.r_[W(*(q + [0, .16])), ZH + HB - .10], np.r_[W(*(p + [0, .16])), ZH + HB - .10]]; face(mu, np.array(r), C(None, 'silver', 4), np.array(r).mean(0) + [0, 0, 1.], None, lit)
                for s in (-.16, .16): r = [np.r_[W(*(p + [0, s])), ZH + HB - .10], np.r_[W(*(q + [0, s])), ZH + HB - .10], np.r_[W(*(q + [0, s])), ZH + HB - .02], np.r_[W(*(p + [0, s])), ZH + HB - .02]]; face(mu, np.array(r), C(None, 'silver', 4), np.r_[W(*((p + q) / 2)), ZH + HB - .06], None, lit)
    # 바퀴 멈춤턱
    for c, f, k in BAYS:
        for s in (-.72, .72):
            o = c - f * 1.62 + k * s; X = lambda A, B, Z: np.c_[W(*(o + np.multiply.outer(A, k) + np.multiply.outer(B, f)).T), np.asarray(Z, float) + ZH]; q = [(-.26, -.07), (.26, -.07), (.26, .07), (-.26, .07)]; t = [(x * .94, y * .55) for x, y in q]; cen = np.r_[W(*o), ZH - .05]
            for i in range(4): j = (i + 1) % 4; face(mu, X([q[i][0], q[j][0], t[j][0], t[i][0]], [q[i][1], q[j][1], t[j][1], t[i][1]], [0, 0, .095, .095]), C(None, 'epyel', 4), cen, None, lit)
            face(mu, X([x for x, _ in t], [y for _, y in t], [.095] * 4), C(None, 'epyel', 4), cen, None, lit)
    # 차 입구 굴
    for i, g in enumerate(CO):
        c, d, z = port[i]; c, d = np.asarray(c, float), np.asarray(d, float); r = np.array([d[1], -d[0]]); mouth = LineString([c + r * a for a in (-RW + .02, RW - .02)]).buffer(.05, cap_style=2); gx = shapely.geometry.polygon.orient(g).exterior; o2 = unary_union([mouth, HW_.buffer(.03, join_style=2)]); zf = lambda v: zcorr(i, v, zp[i]); LI = np.concatenate([lc, lh[np.hypot(*(lh[:, :2] - CORR[i][1]).T) < 14]]); li = lambda p, n: light(p, n, LI, port, i)
        rg = np.array(gx.segmentize(1.1).coords)[:-1]; n = len(rg); t = triangle.triangulate(dict(vertices=rg, segments=np.array([(j, (j + 1) % n) for j in range(n)])), 'pq25a1.2YQ'); v, I = t['vertices'], ccw(t['vertices'], t['triangles']); x = np.c_[v, zf(v)]; mt.add(x, up, v / GS['asphalt'], I, D('asphalt', 'white') if False else (G['asphalt'] / 255., G['asphalt_new'] / 255., .4, 0), L=np.c_[li(x + [0, 0, .03], up), 0 * x[:, 0]]); y = np.c_[v, x[:, 2] + TH]; mt.add(y, dn, v / GS['concrete'], I[:, ::-1], D('concrete', 'pzwall'), L=np.c_[li(y - [0, 0, .03], dn) + .04, 0 * x[:, 0]])
        for q, vn in runs(gx, o2, 1.1):
            wl.append((*q[0], *q[-1])); zz = zf(q)
            for a, b, m_, gs in ((0, 1.05, D('granite', 'offwhite'), 2.), (1.05, 2.1, D('granite', 'offwhite'), 2.), (2.1, TH, D('concrete', 'pzwall'), GS['concrete'])): strip(mt, q, vn, zz + (a or -.03), zz + b, m_, gs, li)
            strip(mt, q + vn * .012, vn, zz + 2.06, zz + 2.14, D('concrete', 'yellow'), 2.4, li)
        for (x, y, zl) in lc[np.array([shapely.distance(g, Point(q[:2])) < .1 for q in lc])]:
            u, s = frame(CORR[i][1] - CORR[i][0]); sl = float(np.diff(zf(np.array([[x, y], [x, y]]) + np.outer((-.65, .65), u)))[0]) / 1.3; q = lambda a, b, dz: (*(np.array([x, y]) + u * a + s * b), zl + .02 + sl * a + dz); mt.face([q(-.65, -.14, 0), q(.65, -.14, 0), q(.65, .14, 0), q(-.65, .14, 0)], D('granite', 'offwhite'), (0, 0, -1.)); mt.L[-1][:] = (9., 0)
            for s_ in (-.14, .14): mt.face([q(-.65, s_, 0), q(.65, s_, 0), q(.65, s_, .10), q(-.65, s_, .10)], D('granite', 'offwhite'), (*(s * s_), 0)); mt.L[-1][:] = (.6, 0)
        u, s = frame(CORR[i][1] - CORR[i][0]); n = int(np.hypot(*(CORR[i][1] - CORR[i][0])) / 2.)      # 가운데 노란 선
        for j in range(0, n, 2): q = np.array([CORR[i][0] + u * (.6 + 2. * j + a) + s * b for a, b in ((0, -.065), (1.9, -.065), (1.9, .065), (0, .065))]); x = np.c_[q, zf(q) + .012]; mt.face(x, D('concrete', 'yellow'), up); mt.L[-1][:, 0] = li(x + [0, 0, .03], up)
        e = CORR[i][1]; q = [np.r_[e + s * a, ZH + b] for a, b in ((-RW, 0), (RW, 0), (RW, TH), (-RW, TH))]; mk.face(q, D('concrete', 'mgrey'), (*(-u), 0)); mk.L[-1][:] = (.12, 0)
    for s in ST: wl += s.mesh(mt, D, GS, mk)
    print('지하주차장', round(H.area), 'm2, 칸', len(BAYS), '차', len(cars()), '기둥', len(COLS), '등', len(LAMPS), '삼각형', mu.tris, '굴·계단', mt.tris, '벽 선', len(wl), '바닥 빛', lit(np.c_[W([30., 30., 43.8], [54.3, 58.35, 62.4]), np.full(3, ZH + .02)], up).round(2)); return wl, CO, lh
def face(mb, q, C, cen, L=None, lit=None):
    """cen 에서 멀어지는 쪽이 앞면인 사각형"""
    q = np.asarray(q, float); n = np.cross(q[1] - q[0], q[3] - q[0]); n /= np.linalg.norm(n) + 1e-12
    if n @ (q.mean(0) - cen) < 0: q, n = q[::-1], -n
    mb.quads(q[None], C, L=None); mb.L[-1][:, 0] = lit(q + n * .03, n) if lit is not None else L
