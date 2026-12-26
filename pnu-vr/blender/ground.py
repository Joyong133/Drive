"""바닥 메시: 구획 분할 -> 제약 삼각분할 -> 청크 메시, 연석, 계단, 다리, 노면표시."""
from common import *
import layout, terrain, pickle, triangle
from terrain import height
from meshlib import *
from mats import IDX, SIZE, PNAME
from shapely.strtree import STRtree
G = IDX['ground']; GS = SIZE['ground']; CH = 96.0
OFF = dict(road=0, steps=0, water=-.45, walk=.13, apron=.13, pave=.13, grass=.15, grass2=.15, forest=.15, path=.11, pitch=.13, track=.13, block=.10, bridge=0, pad=.13)
MAT = dict(road='asphalt', walk='paver_grey', apron='paver_sq', pave='paver_sq', grass='grass', grass2='grass', forest='forest', path='dirt', pitch='turf', track='track', block='concrete', steps='concrete', water='rubble', pad='granite')
MIX = dict(grass='grass_dry', grass2='forest', forest='dirt', road='asphalt_new', walk='paver_grey', apron='paver_sq', path='dirt')
AREA = dict(road=14., walk=7., apron=9., pave=6., grass=9., grass2=9., forest=16., path=5., pitch=40., track=30., block=24., steps=3., water=6., pad=2.5)
def col(a, b=None, w=0., t=0): return (G[a] / 255., G[b or a] / 255., w, t / 255.)
def snoise(x, y, seed=0):
    """값 노이즈(0..1)"""
    r = np.random.RandomState(seed).rand(256, 256); o = 0; a = .5; s = 0
    for f in (1, 2.03, 4.1):
        X = np.asarray(x) * f; Y = np.asarray(y) * f; i = np.floor(X).astype(int); j = np.floor(Y).astype(int); u = X - i; v = Y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v)
        q = lambda di, dj: r[(j + dj) % 256, (i + di) % 256]
        o = o + a * ((q(0, 0) * (1 - u) + q(1, 0) * u) * (1 - v) + (q(0, 1) * (1 - u) + q(1, 1) * u) * v); s += a; a *= .5
    return o / s
def normal(x, y, e=1.5):
    gx = (height(x + e, y) - height(x - e, y)) / (2 * e); gy = (height(x, y + e) - height(x, y - e)) / (2 * e)
    n = np.stack([-gx, -gy, np.ones_like(gx)], 1); return n / np.linalg.norm(n, axis=1, keepdims=True), np.hypot(gx, gy)
def partition(L, extra=None):
    """겹침/틈 없는 평면 분할"""
    R = {k: v for k, v in L['regions'].items() if not v.is_empty}
    if extra: R = {**extra, **R}
    keys = list(R); D = L['D']
    wg = L.get('wings'); B = unary_union([p for p in polys(D.difference(unary_union(list(R.values())))) if p.area > 12 or (wg is not None and wg.intersection(p).area > .5 * p.area)])      # 12 m2 아래 틈은 메우되, 작은 건물 자리는 비운다
    R = {k: v.simplify(.12) for k, v in R.items()}
    ln = [shapely.set_precision(g.boundary, .05) for k in keys for g in polys(R[k])] + [shapely.set_precision(D.boundary, .05)] + [shapely.set_precision(p.boundary, .05) for p in polys(B)]
    ln = [l for l in ln if not l.is_empty]
    U = shapely.union_all(ln, grid_size=.05); faces = [f for f in polys(shapely.polygonize(lines(U)))]
    pr = [(g, i) for i, k in enumerate(keys) for g in polys(R[k])]; T = STRtree([g for g, _ in pr])
    out = []
    for f in faces:
        q = f.representative_point()
        if B.contains(q) or not D.contains(q): continue
        c = [pr[j][1] for j in T.query(q, predicate='within')]
        out.append([f, keys[min(c)] if c else None])
    # 자투리 면은 이웃에 흡수
    tr = STRtree([f for f, _ in out])
    for it in range(2):
        for o in out:
            f, k = o
            if k is None or f.area < .5 or (f.area / (f.length + 1e-6) < .06 and k not in ('steps',)):
                best, bl = None, 0
                for j in tr.query(f):
                    if out[j][0] is f or out[j][1] is None: continue
                    l = out[j][0].boundary.intersection(f.boundary).length
                    if l > bl: best, bl = out[j][1], l
                if best: o[1] = best
    return [(f, k or 'pave') for f, k in out], B
def triang(faces):
    V = {}; seg = set(); reg = []
    def vid(c):
        k = (round(c[0] * 20), round(c[1] * 20)); return V.setdefault(k, len(V))
    for i, (f, k) in enumerate(faces):
        for r in [f.exterior, *f.interiors]:
            c = [vid(p) for p in r.coords]
            for a, b in zip(c[:-1], c[1:]):
                if a != b: seg.add((min(a, b), max(a, b)))
        p = f.representative_point(); reg.append([p.x, p.y, i + 1, AREA[k]])
    P = np.array(sorted(V, key=V.get), float) / 20
    print('pslg', len(P), len(seg))
    # 긴 변 잘라 지형을 따르게
    t = triangle.triangulate(dict(vertices=P, segments=np.array(sorted(seg)), regions=reg), 'pq6aAQ')
    A = t['triangle_attributes'][:, 0].astype(int) - 1; k = A >= 0          # 건물 안쪽(씨앗 없는 구역)은 버린다
    return t['vertices'], t['triangles'][k], A[k]
def lowered(L):
    """횡단보도·차량 진입부에서 연석을 낮추는 계수(0=낮음 1=보통)"""
    c = unary_union([g.buffer(w / 2) for g, w in L['cross']]) if L['cross'] else Polygon()
    def f(x, y):
        if c.is_empty: return np.ones(len(x))
        d = shapely.distance(c, shapely.points(x, y)); return np.clip((d - .4) / 1.6, .12, 1)
    return f
def ang(f):
    r = f.minimum_rotated_rectangle
    if r.geom_type != 'Polygon': return 0.
    c = np.array(r.exterior.coords); e = np.diff(c, axis=0); k = np.argmax(np.hypot(e[:, 0], e[:, 1])); return float(np.arctan2(e[k, 1], e[k, 0]))
def doors():
    """바깥문: [x, y, 바깥 방향 nx ny, 칸 폭, 문턱 높이, 정문인가, 건물, 층]"""
    import halls; o = []
    for b in halls.bld().values():
        for e in b.doors:
            f = e['f']
            if f.get('kd', {}).get(e['k']) is None: continue
            p = (f['p0'] + f['p1']) / 2; o.append((float(p[0]), float(p[1]), float(f['n'][0]), float(f['n'][1]), float(f['w_']), float(b.z0 + e['k'] * b.H), bool(e['main']), int(b.id), int(e['k'])))
    return o
def rectp(x, y, nx, ny, a0, a1, d0, d1):
    """문 앞 사각형: 옆으로 a0..a1, 바깥으로 d0..d1"""
    u = np.array([ny, -nx]); n = np.array([nx, ny]); p = np.array([x, y]); return Polygon([p + u * a0 + n * d0, p + u * a1 + n * d0, p + u * a1 + n * d1, p + u * a0 + n * d1])
def pads(L):
    """문 앞 마당 자리와, 땅이 문턱보다 높으면 깎아 내리는 상한 함수"""
    D = doors(); R = L['regions']; g = [rectp(x, y, nx, ny, -w / 2 - .3, w / 2 + .3, -.05, 2.2) for x, y, nx, ny, w, *_ in D]; from_ = __import__('landmark').plaza(); g = g + from_; ban = unary_union([R[k] for k in ('road', 'steps', 'water', 'pitch', 'track') if k in R] + [L['wings']]); pd = clean_(unary_union(g).intersection(L['D']).difference(ban))
    def cap(V):
        c = np.full(len(V), 1e9); q = shapely.points(V)
        for i, (x, y, nx, ny, w, z, *_) in enumerate(D):
            k = np.abs(V[:, 0] - x) + np.abs(V[:, 1] - y) < 14; k[k] = (V[k] - [x, y]) @ [nx, ny] > -.3
            if k.any(): c[k] = np.minimum(c[k], z - .035 + (lambda d: .16 * d + .10 * d * d)(shapely.distance(g[i], q[k])))
        return c
    return pd, cap
def clean_(g): return unary_union([p for p in polys(shapely.make_valid(g)) if p.area > .3])
def wingcut(L):
    """실제로 세운 건물 윤곽만 바닥에서 도려내고, 지도 윤곽과의 차이(필로티, 통로, 오목한 곳)는 마당으로 채운다"""
    import halls; bs = halls.bld(); R = L['regions']; W = unary_union([b.poly for b in bs.values()]).buffer(-.04, join_style=2); F = unary_union([b.foot for b in bs.values()]).buffer(.05, join_style=2); D = L['D']
    for k in R: R[k] = shapely.make_valid(R[k].difference(W))
    fill = shapely.make_valid(F.intersection(D).difference(W).difference(unary_union([R[k] for k in R]))); fill = unary_union([p for p in polys(fill) if p.area > .4]); R['apron'] = unary_union([*polys(R['apron']), *polys(fill)])
    core = R['road'].buffer(-1.3).buffer(1.35, join_style=2); thin = [p for p in polys(shapely.make_valid(R['road'].difference(core))) if p.area > 1.5 and p.distance(W) < .4] + [p.buffer(.06, join_style=2).intersection(R['road']) for p in polys(core) if p.area < 420 and p.distance(W) < .4]      # 건물에 잘려 벽 옆에 남은 가는 찻길 조각은 마당으로
    if thin: t_ = unary_union(thin); R['road'] = shapely.make_valid(R['road'].difference(t_)); R['apron'] = unary_union([*polys(R['apron']), *polys(t_)]); print('벽 옆 찻길 조각', len(thin), round(t_.area))
    print('마당으로 채운 넓이', round(fill.area), '도려낸 넓이', round(W.area)); L['wings'] = W
def build(extra=None, pilotis=None):
    L = layout.get(); wingcut(L); pd, cap = pads(L); faces, holes = partition(L, {**(extra or {}), 'pad': pd}); V, T, A = triang(faces); low = lowered(L)
    kind = np.array([k for _, k in faces]); print('faces', len(faces), 'tris', len(T), 'verts', len(V))
    H0 = height(V[:, 0], V[:, 1]); H = np.minimum(H0, cap(V) - OFF['pad']); print('문 앞에서 깎은 정점', int((H < H0 - .01).sum()), '최대', round(float((H0 - H).max()), 2)); N, SL = normal(V[:, 0], V[:, 1]); lf = low(V[:, 0], V[:, 1])
    ch = {}
    C = V[T].mean(1); key = np.floor(C / CH).astype(int)
    Z = lambda k, vi: H[vi] + (OFF[k] * (lf[vi] if OFF[k] > 0 else 1))
    fa = np.array([ang(f) for f, _ in faces])
    # 구획별 정점 분리
    order = np.lexsort((A, key[:, 1], key[:, 0])); grp = np.stack([key[order, 0], key[order, 1], A[order]], 1)
    cut = np.r_[0, np.nonzero(np.any(np.diff(grp, axis=0) != 0, 1))[0] + 1, len(order)]
    water_z = {i: float(height(*np.array(f.exterior.coords).T).min()) - .25 for i, (f, k) in enumerate(faces) if k == 'water'}
    for s, e in zip(cut[:-1], cut[1:]):
        t = T[order[s:e]]; kx, ky, a = grp[s]; k = faces[a][1]
        if k == 'steps': continue
        # 급경사 녹지는 석축
        P3 = np.concatenate([V[t], H[t][:, :, None]], 2); fn = np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0]); fs = np.hypot(fn[:, 0], fn[:, 1]) / (np.abs(fn[:, 2]) + 1e-9)
        steep = (fs > .72) & (k in ('grass', 'grass2', 'forest', 'pave', 'block', 'apron', 'path')) & (k != 'x')
        mb = ch.setdefault((kx, ky), MB())
        for sel, st in ((~steep, 0), (steep, 1)):
            if not sel.any(): continue
            tt = t[sel]
            if st:
                f3 = P3[sel]; n3 = fn[sel]; n3 = n3 / np.linalg.norm(n3, axis=1, keepdims=True); hd = np.stack([-n3[:, 1], n3[:, 0]], 1); hd /= np.linalg.norm(hd, axis=1, keepdims=True) + 1e-9
                f3 = f3 + np.array([0, 0, OFF[k]]); u = (f3[:, :, :2] * hd[:, None]).sum(2) / GS['stonewall']; v = f3[:, :, 2] * 1.15 / GS['stonewall']
                m = len(tt); mb.add(f3.reshape(-1, 3), np.repeat(n3, 3, 0), np.stack([u, v], 2).reshape(-1, 2), np.arange(3 * m).reshape(-1, 3), col('stonewall')); continue
            vi, inv = np.unique(tt, return_inverse=True); inv = inv.reshape(-1, 3); x, y = V[vi].T
            z = np.full(len(vi), water_z[a]) if k == 'water' else Z(k, vi)
            m = MAT[k]; mx = MIX.get(k, m); c, sn = np.cos(fa[a]), np.sin(fa[a])
            uv = np.stack([(x * c + y * sn), (-x * sn + y * c)], 1) / GS[m]
            n = snoise(x / 17, y / 17, 3) * .65 + snoise(x / 5, y / 5, 5) * .35
            w = {'grass': np.clip((n - .45) * 3, 0, .8), 'grass2': np.clip((n - .35) * 2.6, .1, .95), 'forest': np.clip((n - .5) * 2.5, 0, .7), 'road': np.clip((n - .4) * 2, .1, .9)}.get(k, 0 * n)
            Cc = np.tile(col(m, mx), (len(vi), 1)); Cc[:, 2] = w
            mb.add(np.stack([x, y, z], 1), N[vi], uv, inv, Cc)
    curbs(ch, faces, V, T, A, H, lf, kind); L['faces'] = faces; L['far'] = farmesh(V, T, A, H, faces, N, fa)
    return L, ch, (V, T, A, H, faces, holes)
def farmesh(V, T, A, H, faces, N, fa):
    """먼 거리용 바닥(192 m 묶음). 턱을 없애 물 샐 틈 없는 한 겹으로 만들고 12 cm 안에서 단순화한다"""
    from lod import simplify, ABS, PRUNE, PERM
    CF = 2 * CH; key = np.floor(V[T].mean(1) / CF).astype(int); out = {}; n0 = n1 = 0; x, y = V.T; sn = snoise(x / 17, y / 17, 3) * .65 + snoise(x / 5, y / 5, 5) * .35; kd = np.array([k for _, k in faces]); reg = kd[A]; edge = {}
    W = {'grass': lambda n: np.clip((n - .45) * 3, 0, .8), 'grass2': lambda n: np.clip((n - .35) * 2.6, .1, .95), 'forest': lambda n: np.clip((n - .5) * 2.5, 0, .7), 'road': lambda n: np.clip((n - .4) * 2, .1, .9)}
    for q in np.unique(key, axis=0):
        s = np.nonzero((key == q).all(1))[0]; mb = MB()
        for a in np.unique(A[s]):
            k = kd[a]; t = T[s[A[s] == a]]; vi, inv = np.unique(t, return_inverse=True); m = MAT[k]; c, w_ = np.cos(fa[a]), np.sin(fa[a]); X, Y = V[vi].T; C = np.tile(col(m, MIX.get(k, m)), (len(vi), 1)); C[:, 2] = W[k](sn[vi]) if k in W else 0.
            mb.add(np.c_[X, Y, H[vi] + .10], N[vi], np.stack([X * c + Y * w_, -X * w_ + Y * c], 1) / GS[m], inv.reshape(-1, 3), C)
        d = weld(mb.arrays()); P = d['pos'].astype('f4').copy(); g = np.unique(np.round(P * 200).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); c = np.round(d['col'] * 255).astype(int); c = c[:, 0] + 256 * c[:, 1]; o = np.lexsort((c, g)); df = (g[o][1:] == g[o][:-1]) & (c[o][1:] != c[o][:-1]); bad = np.zeros(g.max() + 1, bool); bad[g[o][1:][df]] = True; fl = (bad[g] * 2).astype(np.uint8)
        e = np.sort(np.concatenate([d['idx'][:, [0, 1]], d['idx'][:, [1, 2]], d['idx'][:, [2, 0]]]), 1); eg = np.sort(g[e], 1); u, inv, cn = np.unique(eg, axis=0, return_inverse=True, return_counts=True); rim = np.zeros(g.max() + 1, bool); lone = u[cn == 1]; B = np.zeros((g.max() + 1, 3)); B[g] = P; mid = B[lone].mean(1)      # 묶음끼리 닿는 변은 그대로 둔다
        near = np.minimum.reduce([np.abs(mid[:, 0] - q[0] * CF), np.abs(mid[:, 0] - (q[0] + 1) * CF), np.abs(mid[:, 1] - q[1] * CF), np.abs(mid[:, 1] - (q[1] + 1) * CF)]) < 14.; rim[lone[near].ravel()] = True; fl[rim[g]] = 1
        at = np.ascontiguousarray(np.c_[d['nrm'] * .35, d['col'][:, 2:3] * .30], 'f4'); I = simplify(d['idx'].astype(np.uint32).ravel(), P, at, fl, 300, .12, ABS | PRUNE | PERM).astype(int); vi, inv = np.unique(I, return_inverse=True); D = {**{k: v[vi] for k, v in d.items() if k != 'idx'}, 'idx': inv.reshape(-1, 3)}; n0 += len(s)
        # 가장자리 치마: 가까운 조각과 높이가 10 cm 달라도 틈으로 하늘이 안 보이게
        G_ = g.max() + 1; ed = np.concatenate([d['idx'][:, [0, 1]], d['idx'][:, [1, 2]], d['idx'][:, [2, 0]]]); eh = np.sort(g[ed], 1); Es = ed[np.isin(eh[:, 0] * G_ + eh[:, 1], lone[near][:, 0] * G_ + lone[near][:, 1])]; a_, b_ = Es.T; m_ = len(a_); i_ = np.arange(m_) + len(vi)
        if m_: K = {k: np.concatenate([v[a_], v[b_], v[b_], v[a_]]) for k, v in d.items() if k != 'idx'}; K['pos'] = K['pos'].copy(); K['pos'][2 * m_:, 2] -= .7; q4 = np.stack([i_, i_ + m_, i_ + 2 * m_, i_ + 3 * m_], 1); D = {**{k: np.concatenate([D[k], K[k]]) for k in K}, 'idx': np.concatenate([D['idx'], q4[:, [0, 3, 2]], q4[:, [0, 2, 1]]])}
        out[tuple(int(v) for v in q)] = D; n1 += len(D['idx'])
    print('먼 바닥', len(out), '묶음', n0, '->', n1, '삼각형'); return out
def chain(E):
    """방향 간선들을 폴리라인으로"""
    nx = {}
    for a, b in E: nx.setdefault(a, []).append(b)
    indeg = {}
    for a, b in E: indeg[b] = indeg.get(b, 0) + 1
    out = []
    starts = [a for a in nx if indeg.get(a, 0) != len(nx[a])] + list(nx)
    for s in starts:
        while nx.get(s):
            c = [s]; a = s
            while nx.get(a):
                b = nx[a].pop(); c.append(b); a = b
                if a == s: break
            out.append(c)
    return out
def ribbon(ch, P, H, w, top, bot, mat, dz=None):
    """P 의 왼쪽(+법선)으로 폭 w 인 경계석. 앞면은 오른쪽."""
    d = np.diff(P, axis=0); l = np.hypot(d[:, 0], d[:, 1]) + 1e-9; d /= l[:, None]; closed = np.allclose(P[0], P[-1])
    dn = np.concatenate([[d[-1] if closed else d[0]], (d[:-1] + d[1:]) / 2, [d[0] if closed else d[-1]]]); 
    if closed: dn[0] = dn[-1] = (d[0] + d[-1]) / 2
    n = np.stack([-dn[:, 1], dn[:, 0]], 1); q = np.linalg.norm(n, axis=1, keepdims=True); n = n / (q * q + .15) * 1.15
    Q = P + n * w; s = np.r_[0, np.cumsum(l)] / GS[mat]; t = top if dz is None else top * dz
    m = len(P); z0 = H + bot; z1 = H + t; bev = .018
    A0 = np.c_[P, z0]; A1 = np.c_[P, z1 - bev]; A2 = np.c_[P + n * bev, z1]; A3 = np.c_[Q, z1]; A4 = np.c_[Q, H - .05 + 0 * z1]
    key = tuple(np.floor(P.mean(0) / CH).astype(int)); mb = ch.setdefault(key, MB()); i = np.arange(m - 1); cc = col(mat)
    nr = np.c_[-n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9), 0 * s]
    for a, b, nn, va, vb in ((A0, A1, nr, 0, .15), (A1, A2, nr * .7 + [0, 0, .7], .15, .17), (A2, A3, np.tile([0, 0, 1.], (m, 1)), .17, .3), (A3, A4, -nr, .3, .4)):
        PP = np.concatenate([a, b]); I = np.concatenate([np.stack([i, i + 1, i + 1 + m], 1), np.stack([i, i + 1 + m, i + m], 1)])
        mb.add(PP, np.concatenate([nn, nn]), np.concatenate([np.c_[s, 0 * s + va], np.c_[s, 0 * s + vb]]), I, cc)
def rdp(Q, tol):
    if len(Q) < 3: return np.arange(len(Q))
    keep = np.zeros(len(Q), bool); keep[0] = keep[-1] = True; st = [(0, len(Q) - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        d = Q[b] - Q[a]; l = np.linalg.norm(d); v = Q[a + 1:b] - Q[a]
        e = np.linalg.norm(v, axis=1) if l < 1e-6 else np.linalg.norm(v - np.outer(v @ d / l, d / l), axis=1)
        i = int(np.argmax(e))
        if e[i] > tol or (b - a > 1 and l > 9.): 
            i = i if e[i] > tol else (b - a) // 2 - 1; keep[a + 1 + i] = True; st += [(a, a + 1 + i), (a + 1 + i, b)]
    return np.nonzero(keep)[0]
def curbs(ch, faces, V, T, A, H, lf, kind):
    k = kind[A]; E = {}
    for t, a in zip(T, range(len(T))):
        for i in range(3): E[(t[i], t[(i + 1) % 3])] = a
    hi = {'pad', 'walk', 'apron', 'pave', 'grass', 'grass2', 'forest', 'block', 'pitch', 'track'}; gr = {'grass', 'grass2', 'forest'}; pv = {'pad', 'walk', 'apron', 'pave', 'track', 'pitch'}
    e1, e2, seen = [], [], 0
    for (a, b), t in E.items():
        o = E.get((b, a))
        if o is None: continue
        ka, kb = k[t], k[o]
        if ka in hi and kb == 'road': e1.append((a, b))          # 왼쪽이 높은 쪽
        elif ka in gr and kb in pv: e2.append((a, b))
    for e, w, top, bot, mat in ((e1, .16, .150, -.03, 'concrete'), (e2, .11, .19, .05, 'concrete')):
        for c in chain(e):
            if len(c) < 2: continue
            c = np.array(c); c = c[rdp(np.c_[V[c], H[c]], .035)]; P = V[c]
            if len(c) < 2: continue
            for s in range(0, len(c) - 1, 40): ribbon(ch, P[s:s + 41], H[c[s:s + 41]], w, top, bot, mat, lf[c[s:s + 41]] if mat == 'concrete' and top < .16 else None)
def rail(mb, pts, h=.95, r=.024, post=1.8, C=None, bars=1, mid=True):
    """손잡이 난간 (스테인리스)"""
    C = C or (G['concrete'] / 255., G['concrete'] / 255., 0, PNAME['silver'] / 255.); pts = np.asarray(pts, float)
    for a, b in zip(pts[:-1], pts[1:]):
        mb.cyl(a + [0, 0, h], b + [0, 0, h], r, C, 7, caps=False)
        if mid: mb.cyl(a + [0, 0, h * .55], b + [0, 0, h * .55], r * .7, C, 6, caps=False)
        n = max(1, int(round(np.linalg.norm(b - a) / post)))
        for q in np.linspace(0, 1, n + 1): p = a + (b - a) * q; mb.cyl(p - [0, 0, .1], p + [0, 0, h], r * .8, C, 6, caps=False)
def stairs(ch, L, met):
    info = []
    for ln, w in L['steps']:
        for g in lines(ln):
            c = np.array(g.coords)
            if len(c) > 2 and g.length < 14: pass
            for a, b in zip(c[:-1], c[1:]):
                l = np.hypot(*(b - a))
                if l < 1.2: continue
                za, zb = float(height(*a)), float(height(*b))
                if zb < za: a, b, za, zb = b, a, zb, za
                dz = zb - za + 0.0; d = (b - a) / l; n = np.array([-d[1], d[0]]); W = 4.0 if l > 5 else 3.0
                k = max(1, int(round(dz / .155)))
                if dz < .12: continue
                tr = l / k; mb = met.setdefault('stairs', MB()); hw = W / 2; cc = col('granite'); z = za + .06
                Q, UV = [], []
                p = lambda s, o, zz: (*(a + d * s + n * o), zz)
                for i in range(k):
                    s0, s1 = i * tr, (i + 1) * tr; z0 = za + dz * i / k + .06; z1 = za + dz * (i + 1) / k + .06
                    Q += [[p(s0, hw, z0), p(s0, -hw, z0), p(s0, -hw, z1), p(s0, hw, z1)], [p(s0, hw, z1), p(s0, -hw, z1), p(s1 + .01, -hw, z1), p(s1 + .01, hw, z1)]]
                    u = W / 2.4; UV += [[(0, i * .37), (u, i * .37), (u, i * .37 + .07), (0, i * .37 + .07)], [(0, i * .37 + .07), (u, i * .37 + .07), (u, i * .37 + .2), (0, i * .37 + .2)]]
                mb.quads(np.array(Q), cc, np.array(UV))
                for sg in (1, -1):                      # 옆벽(소맷돌)
                    o0, o1 = sg * hw, sg * (hw + .28); e = .45
                    lo, hi_ = lambda s: za + dz * np.clip(s / l, 0, 1) - .6, lambda s: za + dz * np.clip(s / l, 0, 1) + .34
                    s0, s1 = -.3, l + .3; q = lambda s, o, f: p(s, o, f(s)); F = [(s0, 0), (0, 0), (l, 0), (s1, 0)]
                    nn = np.array([*n, 0.]) * sg; cc2 = col('concrete')
                    for x0, x1 in ((s0, 0.), (0., l), (l, s1)):
                        mb.face([q(x0, o0, lo), q(x1, o0, lo), q(x1, o0, hi_), q(x0, o0, hi_)], cc2, -nn)
                        mb.face([q(x0, o1, lo), q(x1, o1, lo), q(x1, o1, hi_), q(x0, o1, hi_)], cc2, nn)
                        mb.face([q(x0, o0, hi_), q(x1, o0, hi_), q(x1, o1, hi_), q(x0, o1, hi_)], cc2, (0, 0, 1.))
                    for x, fl in ((s0, -1.), (s1, 1.)): mb.face([q(x, o0, lo), q(x, o1, lo), q(x, o1, hi_), q(x, o0, hi_)], cc2, np.array([*d, 0.]) * fl)
                    m = (o0 + o1) / 2; rail(mb, [q(0, m, hi_), q(l, m, hi_)], .75)
                if W > 3.5 and l > 4: rail(mb, [(*(a + 0 * d), za + .1), (*(b), zb + .1)], .95)
                info.append(dict(a=a.tolist(), b=b.tolist(), za=za, zb=zb, w=W, k=k))
    return info
def bridges(L, met):
    mb = met.setdefault('bridges', MB()); out = []
    for g, p, w in L['bridge']:
        if not g.within(L['D']): continue
        for ln in lines(g):
            c = np.array([ln.interpolate(s).coords[0] for s in np.linspace(0, ln.length, max(2, int(ln.length / 2)) + 1)]); m = len(c)
            foot = p['class'] == 'footway'; W = 2.0 if foot else 6.2
            za, zb = float(height(*c[0])), float(height(*c[-1])); t = np.linspace(0, 1, m); z = za + (zb - za) * t; gnd = height(c[:, 0], c[:, 1])
            z = np.maximum(z, gnd + .05) if not foot else z
            d = np.gradient(c, axis=0); d /= np.hypot(d[:, 0], d[:, 1])[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1)
            top = 'asphalt' if not foot else 'granite'; s = t * ln.length; th = .35 if foot else .9
            deck = gnd < z - .4
            for i in range(m - 1):
                a0, a1 = c[i] - n[i] * W / 2, c[i] + n[i] * W / 2; b0, b1 = c[i + 1] - n[i + 1] * W / 2, c[i + 1] + n[i + 1] * W / 2
                u0, u1 = s[i] / GS[top], s[i + 1] / GS[top]
                mb.quads([[(*a0, z[i] + .02), (*b0, z[i + 1] + .02), (*b1, z[i + 1] + .02), (*a1, z[i] + .02)]], col(top), [[(u0, 0), (u1, 0), (u1, W / GS[top]), (u0, W / GS[top])]])
                if foot: continue
                for sg in (-1, 1):                       # 방호벽 + 측면
                    o0, o1 = sg * W / 2, sg * (W / 2 + .3); P = lambda j, o, dz: (*(c[j] + n[j] * o), z[j] + dz); nn = np.array([*n[i], 0.]) * sg; cc = col('concrete')
                    mb.face([P(i, o0, 0), P(i + 1, o0, 0), P(i + 1, o0, .55), P(i, o0, .55)], cc, -nn)
                    mb.face([P(i, o1, -th), P(i + 1, o1, -th), P(i + 1, o1, .55), P(i, o1, .55)], cc, nn)
                    mb.face([P(i, o0, .55), P(i + 1, o0, .55), P(i + 1, o1, .55), P(i, o1, .55)], cc, (0, 0, 1.))
                e = W / 2 + .3; mb.face([(*(c[i] - n[i] * e), z[i] - th), (*(c[i + 1] - n[i + 1] * e), z[i + 1] - th), (*(c[i + 1] + n[i + 1] * e), z[i + 1] - th), (*(c[i] + n[i] * e), z[i] - th)], col('concrete'), (0, 0, -1.))
            if foot:                                     # 콰이강의 다리: 녹색 철골 난간 다리
                stl = (G['concrete'] / 255., G['concrete'] / 255., 0, PNAME['dgreen'] / 255.)
                for sg in (-1, 1):
                    e = np.c_[c + n * sg * (W / 2 + .05), z]
                    for i in range(m - 1): mb.cyl(e[i] - [0, 0, .12], e[i + 1] - [0, 0, .12], .12, stl, 6)
                    rail(mb, e, 1.15, .03, 1.0, stl)
            else:
                for sg in (-1, 1): rail(mb, np.c_[c + n * sg * (W / 2 + .15), z + .55], .5, .03, 2.0)
                idx = np.nonzero(deck)[0]                # 아치 교각
                if len(idx) > 2:
                    for j in idx[len(idx) // 3:: max(1, len(idx) // 3)][:2]:
                        a = np.array([*c[j], 0]); zz = gnd[j] - 1; k = np.arctan2(d[j, 1], d[j, 0]); M = T_(c[j]) @ Rz(k); mb.box((-.45, -W / 2 + .2, zz), (.45, W / 2 - .2, z[j] - th), col('concrete'), 'zZ', 1 / 2., M=M)
            out.append(dict(name=name(p), pts=np.c_[c, z].tolist(), w=W, foot=foot))
    return out
def T_(p): return T(p[0], p[1], 0)
if __name__ == '__main__':
    import time; t = time.time(); L, ch, _ = build(); met = {}; st = stairs(ch, L, met); br = bridges(L, met)
    print('chunks', len(ch), 'tris', sum(m.tris for m in ch.values()), {k: m.tris for k, m in met.items()}, 'stairs', len(st), [(b['name'], len(b['pts'])) for b in br], round(time.time() - t, 1), 's')
    pickle.dump(dict(ch={k: weld(m.arrays()) for k, m in ch.items()}, met={k: weld(m.arrays()) for k, m in met.items()}, stairs=st, bridges=br, far=L['far']), open(f'{CACHE}/ground.pkl', 'wb'))
