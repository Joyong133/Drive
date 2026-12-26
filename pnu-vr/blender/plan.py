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
    """o: 원점(세계), u: 길이 방향, v: 폭 방향. (s,t) -> o+u*s+v*t"""
    def __init__(w, o, th, L, W): w.o = np.array(o, float); w.th = th; a = np.radians(th); w.u = np.array([np.cos(a), np.sin(a)]); w.v = np.array([-np.sin(a), np.cos(a)]); w.L = L; w.W = W; w.links = []; w.bands = []
    def p(w, s, t): return w.o + w.u * np.asarray(s, float)[..., None] + w.v * np.asarray(t, float)[..., None] if np.ndim(s) or np.ndim(t) else w.o + w.u * s + w.v * t
    def st(w, q): d = np.asarray(q, float) - w.o; return d @ w.u, d @ w.v
    @property
    def poly(w): return Polygon([w.p(0, 0), w.p(w.L, 0), w.p(w.L, w.W), w.p(0, w.W)])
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

def corr_w(W, use): return (1.9 if use == 'dorm' else 2.3 if W < 16 else 2.7 if W < 20 else 3.0)
def mkbands(w, use, align=None):
    """띠: (종류, t0, t1, 앞면방향) 앞면 = 복도에 닿는 쪽(-1: t0, +1: t1)"""
    W = w.W; c = corr_w(W, use); small = use in ('dorm', 'research')
    if W < 6.4 or (W < 9 and w.L < 13) or w.L < 9: return [('one', 0, W, 0)]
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
def bridge(a, sa, tb, w, Ws): pass
class Bld: pass
def mrr(g, wmin):
    """같은 넓이의 최소 회전 사각형"""
    c = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; e = np.diff(np.r_[c, c[:1]], axis=0); l = np.hypot(e[:, 0], e[:, 1]); i = int(l[0] < l[1]); L = l[i]; th = np.degrees(np.arctan2(e[i][1], e[i][0]))
    W = max(wmin, g.area / L); m = np.array(g.centroid.coords[0]); a = np.radians(th); u = np.array([np.cos(a), np.sin(a)]); v = np.array([-u[1], u[0]]); return Wing(m - u * L / 2 - v * W / 2, th, L, W)
OPENUSE = {'gym', 'gym2', 'lib', 'hall', 'factory', 'plant', 'museum', 'cafe', 'store', 'clean', 'tank', 'small'}
def make(k, D):
    nm, use, nf, nb, H, style, opt = BT[k]; b = Bld(); b.id = k; b.name = nm; b.use = use; b.style = style; b.H = H; b.opt = opt; g = max(polys(D[k][0]), key=lambda q: q.area); b.foot = g; b.nf = nf; b.nb = nb
    if opt.get('mrr') or k in (106, 108): Ws = [mrr(g, 12.0)]
    else: Ws, _ = decompose(g)
    if not Ws: Ws = [mrr(g, 2.4)]
    Ws = [q for w in Ws for q in (ring(w) if w.W > 31.5 and use not in OPENUSE and not opt.get('noring') else [w])]; snap(Ws); b.wings = Ws
    A = [w.poly.area for w in Ws]; order = sorted(range(len(Ws)), key=lambda i: -A[i]); done = []
    for i in order:
        w = Ws[i]; w.id = i; w.north0 = w.v[1] < 0       # t=0 쪽이 북쪽인가(편복도는 북쪽에)
        w.open = use in OPENUSE and w.W > 9.5 and w.L > 9.5; al = None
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
    for w in Ws: w.links = []; w.endopen = set(); w.gate = []; w.taken = []
    def link(a, side, s0, s1):                            # a 의 side(0: t=0, 1: t=W) 에서 가장 가까운 복도까지 뚫기
        n = len(a.bands); rng = range(n) if side == 0 else range(n - 1, -1, -1)
        if a.open or a.bands[0][0] == 'one': a.gate.append((side, s0, s1)); return
        for i in rng:
            if a.bands[i][0] == 'corr': a.gate.append((side, s0, s1)) if i in (0, n - 1) and i == rng[0] else None; break
            a.links.append((i, s0, s1))
    for i, w in enumerate(Ws):
        for j, a in enumerate(Ws):
            if i == j or (min(i, j), max(i, j)) in E: continue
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
                        side = 0 if np.dot(d, a.v) > 0 else 1; s0 = float(np.clip(sa - hw, 0, a.L - 2 * hw)); link(a, side, s0, s0 + 2 * hw); w.endopen.add((e, c[1])); ok = True
                    else:
                        i2 = reach(a, ta, sa)
                        if a.open: a.gate.append((2 if sa < a.L / 2 else 3, ta - hw, ta + hw)); w.endopen.add((e, c[1])); ok = True
                        elif a.bands[i2][0] == 'corr': a.endopen.add((0 if sa < a.L / 2 else 1, a.bands[i2][1])); w.endopen.add((e, c[1])); ok = True
            if ok: E.append((min(i, j), max(i, j)))
    ed = set(E)
    for i, w in enumerate(Ws):                              # 옆면끼리 닿는 경우
        for j, a in enumerate(Ws):
            if j <= i or (i, j) in ed or (w.bands[0][0] == 'one' and a.bands[0][0] == 'one'): continue
            I = a.poly.buffer(.35, join_style=2).intersection(w.poly.buffer(.35, join_style=2))
            if I.area < 1.2: continue
            m = np.array(I.centroid.coords[0]); r = []
            for q in (w, a):
                s, t = q.st(m); d = [abs(t), abs(t - q.W), abs(s), abs(s - q.L)]; r.append((int(np.argmin(d)), s, t))
            ln = max(np.ptp([w.st(c)[0] for c in I.exterior.coords]), np.ptp([w.st(c)[1] for c in I.exterior.coords]))
            if ln < 3: continue
            def okp(q, sd, p):                              # 이 자리로 뚫으면 양쪽 다 복도(또는 열린 공간)에 닿는가
                s, t = q.st(p)
                return True if q.open or q.bands[0][0] == 'one' else .9 < s < q.L - .9 if sd < 2 else any(c[1] + .45 < t < c[2] - .45 for c in corrs(q))
            cp = [m] + [p for q, (sd, _, _) in zip((w, a), r) if sd > 1 and q.bands[0][0] != 'one' and not q.open for c in corrs(q) for p in [q.p(0 if sd == 2 else q.L, (c[1] + c[2]) / 2)] if I.distance(Point(p)) < .6]
            p = next((p for p in cp if okp(w, r[0][0], p) and okp(a, r[1][0], p)), None)
            if p is None: continue
            r = [(r[0][0], *w.st(p)), (r[1][0], *a.st(p))]
            for q, (sd, s, t) in zip((w, a), r):
                hw = min(1.3, ln / 2 - .3)
                if sd < 2: s0 = float(np.clip(s - hw, .0, q.L - 2 * hw)); link(q, sd, s0, s0 + 2 * hw)
                else: q.gate.append((sd, t - hw, t + hw)); q.taken.append(sd)
            ed.add((i, j))
    return sorted(ed)
def comps(b):
    import networkx as nx; G = nx.Graph(); G.add_nodes_from(range(len(b.wings))); G.add_edges_from(b.adj); return list(nx.connected_components(G))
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
