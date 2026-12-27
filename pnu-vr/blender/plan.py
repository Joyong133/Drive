"""건물 평면: 윤곽 -> 직사각형 날개(wing) -> 띠(방/복도/코어) -> 연결 -> 칸(bay) 격자."""
from common import *
import layout, terrain, itertools
from btable import B as BT
BAY = 4.0
def edges(P): c = np.array(P.exterior.coords); e = np.diff(c, axis=0); return e, np.hypot(e[:, 0], e[:, 1])
def directions(P):
    """우세 방향들(0~90도). 길이 가중 군집."""
    e, l = edges(P); th = np.degrees(np.arctan2(e[:, 1], e[:, 0])) % 90; out = []; left = np.ones(len(l), bool)
    while left.any() and len(out) < 3:
        d = lambda a: np.abs((th - a + 45) % 90 - 45); best = max(th[left], key=lambda a: (l * left * (d(a) < 5)).sum()); s = left & (d(best) < 6)
        a = best + (((th[s] - best + 45) % 90 - 45) * l[s]).sum() / l[s].sum(); w = l[s].sum() / l.sum()
        if out and w < .17: break
        out.append(a % 90); left &= ~s
    return out
def cluster(v, w, tol):
    o = np.argsort(v); v = v[o]; w = w[o]; g = [[0]]
    for i in range(1, len(v)):
        if v[i] - v[g[-1][0]] < tol: g[-1].append(i)
        else: g.append([i])
    return np.array([(v[k] * w[k]).sum() / w[k].sum() for k in g])
def bestrect(R, th, tol=1.4):
    """남은 영역 R 에서 방향 th 로 정렬된 최대 직사각형"""
    Q = shapely.affinity.rotate(R, -th, origin=(0, 0)); best = (0, None)
    for q in polys(Q):
        if q.area < 9: continue
        q = q.simplify(.15); X, Y, WX, WY = [], [], [], []
        for r in [q.exterior, *q.interiors]:
            c = np.array(r.coords); e = np.diff(c, axis=0); a = np.abs(e)
            for i in range(len(e)):
                L = np.hypot(*e[i])
                if a[i, 0] < .12 * L + .2: X += [c[i, 0], c[i + 1, 0]]; WX += [L, L]
                elif a[i, 1] < .12 * L + .2: Y += [c[i, 1], c[i + 1, 1]]; WY += [L, L]
                else: m = c[i:i + 2].mean(0); X += [m[0]]; WX += [.3]; Y += [m[1]]; WY += [.3]
        if len(X) < 2 or len(Y) < 2: continue
        x = cluster(np.array(X), np.array(WX), tol); y = cluster(np.array(Y), np.array(WY), tol)
        if len(x) < 2 or len(y) < 2: continue
        F = np.array([[box(x[i], y[j], x[i + 1], y[j + 1]).intersection(q).area / ((x[i + 1] - x[i]) * (y[j + 1] - y[j])) > .62 for j in range(len(y) - 1)] for i in range(len(x) - 1)])
        S = np.pad(F.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        for i0, i1 in itertools.combinations(range(len(x)), 2):
            for j0, j1 in itertools.combinations(range(len(y)), 2):
                if S[i1, j1] - S[i0, j1] - S[i1, j0] + S[i0, j0] == (i1 - i0) * (j1 - j0):
                    A = (x[i1] - x[i0]) * (y[j1] - y[j0]); m = min(x[i1] - x[i0], y[j1] - y[j0]); A *= min(1, m / 9) ** .35
                    if A > best[0]: best = (A, (x[i0], y[j0], x[i1], y[j1]))
    return best
class Wing:
    vf = frozenset(); pas = False; cols = ()                # pas: 1층을 뚫고 길이 지나가는 필로티 날개. vf: 그 날개가 비어 있는 층들
    dt = 0; kt = 99                                         # dt: 건물 꼭대기보다 몇 층 낮은 날개인가(탑 + 낮은 채). kt: 그 날개의 맨 위층
    def here(w, k): return k <= w.kt and not (w.pas and k in w.vf)
    def ends(w, k):
        """층 k 에서 이어지는 복도 끝(그 층에 옆 날개가 없으면 뺀다)"""
        return {e for e in w.endopen if any(a.here(k) for a in w.enb.get(e, ()))}
    """o: 원점(세계), u: 길이 방향, v: 폭 방향. (s,t) -> o+u*s+v*t"""
    def __init__(w, o, th, L, W): w.o = np.array(o, float); w.th = th; a = np.radians(th); w.u = np.array([np.cos(a), np.sin(a)]); w.v = np.array([-np.sin(a), np.cos(a)]); w.L = L; w.W = W; w.links = []; w.bands = []; w.enb = {}
    def p(w, s, t): return w.o + w.u * np.asarray(s, float)[..., None] + w.v * np.asarray(t, float)[..., None] if np.ndim(s) or np.ndim(t) else w.o + w.u * s + w.v * t
    def st(w, q): d = np.asarray(q, float) - w.o; return d @ w.u, d @ w.v
    @property
    def poly(w): return Polygon([w.p(0, 0), w.p(w.L, 0), w.p(w.L, w.W), w.p(0, w.W)])
    def side(w, sd):
        """변: 시작점, 방향, 바깥 법선, 길이. 0: t=0  1: t=W  2: s=0  3: s=L  4+e: 다각형 변"""
        return [(w.o, w.u, -w.v, w.L), (w.o + w.v * w.W, w.u, w.v, w.L), (w.o, w.v, -w.u, w.W), (w.o + w.u * w.L, w.v, w.u, w.W)][sd]
    def at(w, sd, a, off=0.): o, d, n, _ = w.side(sd); return o + d * a + n * off
class PolyW(Wing):
    """각도가 다른 날개들이 만나는 자리의 다각형 로비. o, u, v, L, W 는 둘러싼 사각형, E 는 꼭짓점(반시계)"""
    def __init__(w, P):
        P = shapely.geometry.polygon.orient(Polygon(P), 1); c = np.array(P.exterior.coords)[:-1]; e = np.diff(np.r_[c, c[:1]], axis=0); i = int(np.argmax(np.hypot(*e.T))); Wing.__init__(w, (0, 0), np.degrees(np.arctan2(e[i][1], e[i][0])), 1., 1.); s, t = w.st(c)
        w.o = w.u * s.min() + w.v * t.min(); w.L = float(np.ptp(s)); w.W = float(np.ptp(t)); w.E = c; w.P = P; w.jn = {}; n = len(c)
        d = np.roll(c, -1, 0) - c; w.el = np.hypot(*d.T); d = d / w.el[:, None]; nn = np.c_[d[:, 1], -d[:, 0]]; cr = lambda a, b: a[0] * b[1] - a[1] * b[0]; w.I = []          # I: 벽 두께(.3 m) 안쪽 꼭짓점
        for i in range(n):
            q = cr(d[i - 1], d[i]); a = c[i] - nn[i - 1] * .3; w.I.append(a + d[i - 1] * (cr(c[i] - nn[i] * .3 - a, d[i]) / q if abs(q) > .05 else 0.))
        w.I = np.array(w.I); w.eo = ((w.I - c) * d).sum(1); w.il = ((np.roll(w.I, -1, 0) - w.I) * d).sum(1); assert (w.il > .2).all(), w.il
    @property
    def poly(w): return w.P
    def side(w, sd):
        if sd < 4: return Wing.side(w, sd)
        a, b = w.E[sd - 4], w.E[(sd - 3) % len(w.E)]; d = b - a; l = float(np.hypot(*d)); d = d / l; return a, d, np.array([d[1], -d[0]]), l
def ispol(w): return isinstance(w, PolyW)
def manual(k, g, auto):
    """꺾인 건물은 윤곽 꼭짓점(V)에 맞춰 손으로 나눈다. 없으면 None"""
    if k not in (2050, 1933, 2173, 1930): return None
    V = np.array(shapely.geometry.polygon.orient(max(polys(g), key=lambda q: q.area).simplify(.25), 1).exterior.coords)[:-1]
    def E(a, b, W, s0=0., s1=None, al=None):                # a -> b 를 밑변으로, 안쪽이 왼쪽
        d = b - a; l = float(np.hypot(*d)); w = Wing(a + d / l * s0, np.degrees(np.arctan2(d[1], d[0])), (l if s1 is None else s1) - s0, W); w.al = al; return w
    def X(o, th, L, W, al=None): w = Wing(o, th, L, W); w.al = al; return w
    if k == 2050:                                            # 인문관: 긴 동 + 짧은 동 + 둥근 모퉁이
        assert len(V) == 16; A = E(V[2], V[3], 13.3, 0, 36.6); B = E(V[6], V[7], 14.0, 0, 99.4); C = X(B.p(99.4, 0), B.th + 180, 25.2, 11.0)
        P = E(V[6], V[7], 14.0, 41.6, 57.4); P.pas = True; P.cols = [(s, t) for s in (3.95, 11.85) for t in (.42, 7., 13.58)]          # 찻길과 보도가 지나가는 필로티
        return [E(V[6], V[7], 14.0, 0, 41.6), P, E(V[6], V[7], 14.0, 57.4, 99.4), A, C, PolyW([A.p(A.L, 0), V[3], V[4], V[5], B.p(0, 0), B.p(0, B.W), V[14], V[15], A.p(A.L, A.W)])]
    if k == 1933:                                            # 사회관
        assert len(V) == 17; A = E(V[13], V[14], 17.4); B = E(V[14], V[15], 15.7, 0, 58.5)
        return [A, B, E(V[16], V[0], 8.5), E(V[1], V[2], 5.5), X(A.p(72.2, 21.9), A.th + 180, 6.9, 4.5), E(V[9], V[10], 5.4), PolyW([B.p(0, 0), B.p(0, B.W), V[4], V[5], A.p(72.2, 21.9), A.p(72.2, 17.4)])]
    if k == 2173:                                            # 제2사범관: 남쪽 동 + 52도 돌아간 북쪽 동
        assert len(V) == 30; N = E(V[27], V[28], 9.8); N2 = E(V[1], V[2], 8.6, al=8.); S = X((-399.4, -195.8), 90, 35.6, 10.4); T = X((-417.0, -160.2), 0, 14.7, 9.7)
        return [S, N2, N, T, X((-409.8, -177.8), 90, 11.1, 9.4), X((-399.4, -190.3), 0, 9.9, 9.9), X((-409.8, -189.8), 90, 8.3, 6.4), PolyW([T.p(T.L, 0), N.p(0, 4.6), N.p(0, N.W)]), PolyW([S.p(24.5, 0), V[23], V[24], S.p(35.2, 0)])]
    if k == 1930:                                            # 인문대교수연구동: 24도 틀어진 두 동 사이 삼각 로비
        assert len(V) == 14; N = E(V[0], V[1], 15.5); d = V[11] - V[10]; o = np.array([124.45, -91.48]); M = X(o, np.degrees(np.arctan2(d[1], d[0])), 38.7, 8.5)
        q = auto[2]; P = Wing(q.p(26.2, 0), q.th, q.L - 26.2, q.W); P.pas = True; Q = Wing(q.o, q.th, 26.2, q.W); P.al = Q.al = None          # 보도가 지나가는 필로티
        return [M, N, Q, P, *auto[3:5], PolyW([M.p(0, M.W), N.p(0, N.W), N.p(37.5, N.W)]), PolyW([M.p(M.L, 0), V[12], N.p(0, 6.4), N.p(0, N.W), M.p(M.L, M.W)])]
def decompose(P, minw=3.4, mina=24):
    P = max(polys(P), key=lambda g: g.area).simplify(.25); ths = directions(P); R = P; out = []; A0 = P.area
    for _ in range(14):
        c = [(bestrect(R, t), t) for t in ths]; (a, r), t = max(c, key=lambda q: q[0][0])
        if r is None: break
        x0, y0, x1, y1 = r; w, h = x1 - x0, y1 - y0
        if min(w, h) < minw or w * h < mina:
            R = R.difference(shapely.affinity.rotate(box(x0, y0, x1, y1), t, origin=(0, 0)).buffer(.05)); 
            if R.area < 12: break
            continue
        al = np.radians(t); rot = lambda x, y: (x * np.cos(al) - y * np.sin(al), x * np.sin(al) + y * np.cos(al))
        W = Wing(rot(x0, y0), t, w, h) if w >= h else Wing(rot(x1, y0), t + 90, h, w)
        out.append(W); R = R.difference(W.poly.buffer(.35, join_style=2))
        if R.is_empty or R.area < 14: break
    return out, ths

def corr_w(W, use): return (1.9 if use in ('dorm', 'guest') else 2.3 if W < 16 else 2.7 if W < 20 else 3.0)
def mkbands(w, use, align=None):
    """띠: (종류, t0, t1, 앞면방향) 앞면 = 복도에 닿는 쪽(-1: t0, +1: t1)"""
    W = w.W; c = corr_w(W, use); small = use in ('dorm', 'guest', 'research')
    if (W < 6.4 or (W < 9 and w.L < 13) or w.L < 9) and not w.pas: return [('one', 0, W, 0)]
    if W < 9.4 or (W < 12.2 and not (small and W > 11.4)):       # 편복도
        c = min(c, 2.2) if W < 9.4 else c; s = align if align is not None and (align < .2 * W or align > .8 * W) else None
        lo = (s < W / 2) if s is not None else w.north0
        return [('corr', 0, c, 0), ('room', c, W, -1)] if lo else [('room', 0, W - c, 1), ('corr', W - c, W, 0)]
    if W < 23.6:
        m = W / 2 if align is None else float(np.clip(align, 5.0 + c / 2, W - 5.0 - c / 2)); return [('room', 0, m - c / 2, 1), ('corr', m - c / 2, m + c / 2, 0), ('room', m + c / 2, W, -1)]
    d = float(np.clip((W - 2 * c - 5.5) / 2, 6.6, 8.4)); k = W - 2 * (d + c); B = [('room', 0, d, 1), ('corr', d, d + c, 0)]
    B += [('core', d + c, d + c + k, -1)] if k < 10.4 else [('core', d + c, d + c + k / 2, -1), ('core', d + c + k / 2, W - d - c, 1)]
    return B + [('corr', W - d - c, W - d, 0), ('room', W - d, W, -1)]
def ring(w):
    """아주 두꺼운 날개 -> 중정을 둘러싼 네 날개"""
    r = float(np.clip(w.W * .33, 13.0, 19.0)); O = lambda s, t, th, L, W: Wing(w.p(s, t), w.th + th, L, W)
    return [O(0, 0, 0, w.L, r), O(0, w.W - r, 0, w.L, r), O(r, r, 90, w.W - 2 * r, r), O(w.L, r, 90, w.W - 2 * r, r)]
def snap(Ws):
    """날개 사이 틈 메우기: 이웃을 향한 면을 이웃 안쪽까지 연장"""
    for i, w in enumerate(Ws):
        for j, a in enumerate(Ws):
            if i <= j: continue
            A = a.poly
            for side in range(4):
                e = [(w.p(0, 0), w.p(w.L, 0)), (w.p(w.L, 0), w.p(w.L, w.W)), (w.p(w.L, w.W), w.p(0, w.W)), (w.p(0, w.W), w.p(0, 0))][side]; n = [-w.v, w.u, w.v, -w.u][side]
                q = np.linspace(e[0], e[1], 9)[1:-1]; d = np.array([LineString([p - n * .6, p + n * 3.2]).intersection(A) for p in q], object); hit = [x for x in d if not x.is_empty]
                if len(hit) < 3: continue
                far = max(max(np.dot(np.array(c) - e[0], n) for c in [h.coords[0]]) for h in hit); far = float(np.clip(far, -.5, 3.0))
                if side == 0: w.o = w.o - w.v * far; w.W += far
                elif side == 1: w.L += far
                elif side == 2: w.W += far
                else: w.o = w.o - w.u * far; w.L += far
    return Ws
def split(Ws, S):
    """길이 방향으로 자르기. S = {날개: [(길이, 낮은 층수), ...]} 마지막 길이는 남는 만큼"""
    R = []
    for i, w in enumerate(Ws):
        if i not in S: R.append(w); continue
        s = 0.
        for j, (l, dt) in enumerate(S[i]): l = w.L - s if j == len(S[i]) - 1 else l; q = Wing(w.p(s, 0), w.th, l, w.W); q.dt = dt; R.append(q); s += l
    return R
class Bld: pass
def mrr(g, wmin):
    """같은 넓이의 최소 회전 사각형"""
    c = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; e = np.diff(np.r_[c, c[:1]], axis=0); l = np.hypot(e[:, 0], e[:, 1]); i = int(l[0] < l[1]); L = l[i]; th = np.degrees(np.arctan2(e[i][1], e[i][0]))
    W = max(wmin, g.area / L); m = np.array(g.centroid.coords[0]); a = np.radians(th); u = np.array([np.cos(a), np.sin(a)]); v = np.array([-u[1], u[0]]); return Wing(m - u * L / 2 - v * W / 2, th, L, W)
OPENUSE = {'gym', 'gym2', 'lib', 'hall', 'factory', 'plant', 'museum', 'cafe', 'store', 'clean', 'tank', 'small', 'deck'}
def make(k, D):
    nm, use, nf, nb, H, style, opt = BT[k]; b = Bld(); b.id = k; b.name = nm; b.use = use; b.style = style; b.H = H; b.opt = opt; g = max(polys(D[k][0]), key=lambda q: q.area); b.foot = g; b.nf = nf; b.nb = nb
    ws = opt.get('ws')                                      # 손으로 정한 날개: (x, y, 방향, 길이, 폭[, 낮은 층수[, 복도 자리 t]])
    if ws: Ws = [Wing(q[:2], *q[2:5]) for q in ws]; [setattr(w, 'dt', q[5]) for w, q in zip(Ws, ws) if len(q) > 5]; [setattr(w, 'al', q[6]) for w, q in zip(Ws, ws) if len(q) > 6]
    elif opt.get('mrr'): Ws = [mrr(g, 12.0)]
    else: Ws, _ = decompose(g)
    if not Ws: Ws = [mrr(g, 2.4)]
    mn = None if ws else manual(k, g, Ws); b.man = mn is not None or 'pas' in opt
    if mn is not None: Ws = mn
    elif not ws: Ws = [q for w in Ws for q in (ring(w) if w.W > 31.5 and use not in OPENUSE and not opt.get('noring') else [w])]; snap(Ws)
    if opt.get('split'): Ws = split(Ws, opt['split'])
    for i, d in opt.get('dt', {}).items(): Ws[i].dt = d
    for i, c in opt.get('pas', {}).items(): Ws[i].pas = True; Ws[i].cols = c          # 기둥만 남기고 뚫린 아래층(필로티): {날개: [(s, t) 기둥, ...]}
    m_ = min(w.dt for w in Ws)
    for w in Ws: w.dt -= m_
    b.wings = Ws
    A = [w.poly.area for w in Ws]; order = sorted(range(len(Ws)), key=lambda i: -A[i]); done = []
    for i in order:
        w = Ws[i]; w.id = i; w.north0 = w.v[1] < 0       # t=0 쪽이 북쪽인가(편복도는 북쪽에)
        w.open = use in OPENUSE and w.W > 9.5 and w.L > 9.5; al = getattr(w, 'al', None)
        if ispol(w): w.open = False; w.bands = [('poly', 0, w.W, 0)]; continue
        for j in done:                                    # 끝-끝으로 만나는 날개는 복도 정렬
            q = Ws[j]; cc = [x for x in q.bands if x[0] == 'corr']
            if q.open or not cc or abs(np.dot(q.u, w.u)) < .9: continue
            for qs in (0, q.L):
                for c in cc:
                    s, t = w.st(q.p(qs, (c[1] + c[2]) / 2))
                    if -1.5 < s < w.L + 1.5 and min(abs(s), abs(s - w.L)) < 1.5 and 1 < t < w.W - 1 and al is None: al = t
        w.bands = [('open', 0, w.W, 0)] if w.open else mkbands(w, use, al); done.append(i)
    b.adj = connect(b); return b
def corrs(w): return [x for x in w.bands if x[0] in ('corr',)]
def reach(w, t, s):
    """날개 안의 점이 어느 띠에 있나"""
    for i, x in enumerate(w.bands):
        if x[1] - 1e-6 <= t <= x[2] + 1e-6: return i
    return 0 if t < 0 else len(w.bands) - 1
def connect(b):
    """날개 사이 통로. w.links: (띠번호, s0, s1), w.endopen: 복도 끝 열림, w.sideopen"""
    Ws = b.wings; E = []
    for w in Ws: w.links = []; w.endopen = set(); w.enb = {}; w.gate = []
    def end(w, e, a): w.endopen.add(e); w.enb.setdefault(e, []).append(a)          # 복도 끝 e 가 날개 a 로 이어진다
    def link(a, side, s0, s1):                            # a 의 side(0: t=0, 1: t=W) 에서 가장 가까운 복도까지 뚫기
        n = len(a.bands); rng = range(n) if side == 0 else range(n - 1, -1, -1)
        if a.bands[0][0] == 'one': a.gate.append((side, s0, s1)); return
        for i in rng:                                      # 방 띠는 통로로 지나가고, 복도나 열린 공간에 닿으면 끝
            if a.bands[i][0] in ('corr', 'open', 'hall'): a.gate.append((side, s0, s1)) if i == rng[0] else None; break
            a.links.append((i, s0, s1))
    for i, w in enumerate(Ws):
        for j, a in enumerate(Ws):
            if i == j or (min(i, j), max(i, j)) in E or ispol(w) or ispol(a): continue
            if w.bands[0][0] == 'one' and a.bands[0][0] == 'one': continue
            if a.poly.buffer(.4).intersection(w.poly.buffer(.4)).area < 1.2: continue
            ok = False
            for c in corrs(w):                              # w 의 복도 끝이 a 에 닿는가
                for e, s in ((0, 0.), (1, w.L)):
                    if ok or (e, c[1]) in w.endopen: continue
                    m = w.p(s, (c[1] + c[2]) / 2); d = w.u * (1 if e else -1); q = m + d * .8; sa, ta = a.st(q)
                    if not (-.3 < sa < a.L + .3 and -.3 < ta < a.W + .3): continue
                    cs = abs(np.dot(d, a.v)); hw = (c[2] - c[1]) / 2 / max(cs, .5)
                    if cs > .55:
                        side = 0 if np.dot(d, a.v) > 0 else 1; s0 = float(np.clip(sa - hw, 0, a.L - 2 * hw)); link(a, side, s0, s0 + 2 * hw); end(w, (e, c[1]), a); ok = True
                    else:
                        i2 = reach(a, ta, sa)
                        x = a.bands[i2]; g0, g1 = max(ta - hw, x[1] + .3), min(ta + hw, x[2] - .3)
                        if a.open and x[0] in ('open', 'hall') and g1 - g0 > 1.2: a.gate.append((2 if sa < a.L / 2 else 3, g0, g1)); end(w, (e, c[1]), a); ok = True
                        elif x[0] == 'corr': end(a, (0 if sa < a.L / 2 else 1, a.bands[i2][1]), w); end(w, (e, c[1]), a); ok = True
            if ok: E.append((min(i, j), max(i, j)))
    ed = set(E)
    for i, w in enumerate(Ws):                              # 옆면끼리 닿는 경우
        for j, a in enumerate(Ws):
            if j <= i or (i, j) in ed or ispol(w) or ispol(a) or (w.bands[0][0] == 'one' and a.bands[0][0] == 'one'): continue
            I = a.poly.buffer(.35, join_style=2).intersection(w.poly.buffer(.35, join_style=2))
            if I.area < 1.2: continue
            m = np.array(I.centroid.coords[0]); r = []
            for q in (w, a):
                s, t = q.st(m); d = [abs(t), abs(t - q.W), abs(s), abs(s - q.L)]; r.append((int(np.argmin(d)), s, t))
            ln = max(np.ptp([w.st(c)[0] for c in I.exterior.coords]), np.ptp([w.st(c)[1] for c in I.exterior.coords]))
            if ln < 3: continue
            def okp(q, sd, p):                              # 이 자리로 뚫으면 양쪽 다 복도(또는 열린 공간)에 닿는가
                s, t = q.st(p)
                return True if q.bands[0][0] == 'one' or q.open and sd < 2 else .9 < s < q.L - .9 if sd < 2 else any(c[1] + .45 < t < c[2] - .45 for c in q.bands if c[0] in ('corr', 'open', 'hall'))
            cp = [m] + [p for q, (sd, _, _) in zip((w, a), r) if sd > 1 and q.bands[0][0] != 'one' and not q.open for c in corrs(q) for p in [q.p(0 if sd == 2 else q.L, (c[1] + c[2]) / 2)] if I.distance(Point(p)) < .6]
            p = next((p for p in cp if okp(w, r[0][0], p) and okp(a, r[1][0], p)), None)
            if p is None: continue
            r = [(r[0][0], *w.st(p)), (r[1][0], *a.st(p))]
            for q, o_, (sd, s, t) in zip((w, a), (a, w), r):
                hw = min(1.3, ln / 2 - .3)
                if sd < 2: s0 = float(np.clip(s - hw, .0, q.L - 2 * hw)); link(q, sd, s0, s0 + 2 * hw)
                else:
                    c = next((c for c in corrs(q) if c[1] + .45 < t < c[2] - .45), None)
                    if c: end(q, (sd - 2, c[1]), o_)
                    else: q.gate.append((sd, t - hw, t + hw))
            ed.add((i, j))
    for i, w in enumerate(Ws):                              # 다각형 로비: 맞닿은 변마다 상대 복도로 뚫는다
        for e in range(len(w.E) if ispol(w) else 0):
            P0, d, n, l = w.side(4 + e)
            for j, a in enumerate(Ws):
                for sd in range(0 if ispol(a) else 4):
                    Q0, d2, n2, l2 = a.side(sd); x0, x1 = sorted((np.dot(P0 - Q0, d2), np.dot(P0 + d * l - Q0, d2))); lo, hi = float(max(x0, 0)), float(min(x1, l2))
                    if np.dot(n, n2) > -.98 or abs(np.dot(P0 + d * l / 2 - Q0, n2)) > .6 or hi - lo < 1.2: continue
                    w.jn.setdefault(e, []).append((j, sd, lo, hi)); c = (lo + hi) / 2; op = []; bi = 0 if sd == 0 else len(a.bands) - 1
                    if a.bands[0][0] == 'one': h = min(1.1, (hi - lo) / 2 - .4); op = [(c - h, c + h)]; a.gate.append((sd, c - h, c + h))
                    elif sd > 1:
                        for x in corrs(a):
                            u, v = max(lo, x[1]), min(hi, x[2])
                            if v - u > 1.2: op.append((u, v)); end(a, (sd - 2, x[1]), w)
                    elif hi - lo > 4: op = [(c - 1.15, c + 1.15)]; link(a, sd, c - 1.15, c + 1.15)
                    for u, v in op: g = sorted(float(np.dot(Q0 + d2 * q - P0, d)) for q in (u, v)); g = [max(g[0], w.eo[e] + .06), min(g[1], w.eo[e] + w.il[e] - .06)]; w.gate.append((4 + e, *map(float, g))); ed.add((min(i, j), max(i, j)))
    return sorted(ed)
def comps(b, ks=None):
    """이어진 날개 묶음(ks: 볼 날개만)"""
    import networkx as nx; G = nx.Graph(); ks = set(range(len(b.wings)) if ks is None else ks); G.add_nodes_from(sorted(ks)); G.add_edges_from(e for e in b.adj if e[0] in ks and e[1] in ks); return list(nx.connected_components(G))
def allb(): D = load('building'); return {k: make(k, D) for k in BT}
CB = dict(room='#9cc4e4', corr='#f6e3a1', core='#c9b6e4', open='#b9e0b0', one='#ddd')
def draw(bs, fn, lab=None, c=10, sz=2.3):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    ks = list(bs); r = (len(ks) + c - 1) // c; fig, ax = plt.subplots(r, c, figsize=(c * sz, sz * r)); ax = np.array(ax).ravel(); [a.axis('off') for a in ax]
    for a, k in zip(ax, ks):
        b = bs[k]; a.plot(*b.foot.exterior.xy, 'r', lw=.6)
        for w in b.wings:
            for x in w.bands: q = [w.p(0, x[1]), w.p(w.L, x[1]), w.p(w.L, x[2]), w.p(0, x[2])]; a.fill(*np.array(q).T, fc=CB[x[0]], ec='k', lw=.35)
            for i, s0, s1 in w.links: x = w.bands[i]; q = [w.p(s0, x[1]), w.p(s1, x[1]), w.p(s1, x[2]), w.p(s0, x[2])]; a.fill(*np.array(q).T, fc='#f39', ec='none')
        a.set_aspect('equal'); n = len(comps(b)); a.set_title(f'{k} {b.use} c{n} {[round(w.W) for w in b.wings]}', fontsize=7, color='r' if n > 1 else 'k')
        if lab: lab(a, b)
    fig.tight_layout(pad=.2); fig.savefig(fn, dpi=72)
if __name__ == '__main__':
    bs = allb(); draw({k: b for k, b in bs.items() if b.foot.area > 240}, '/tmp/shots/plan.png'); print({k: [sorted(c) for c in comps(b)] for k, b in bs.items() if len(comps(b)) > 1})
