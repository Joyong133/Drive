"""바닥 메시: 구획 분할 -> 제약 삼각분할 -> 청크 메시, 연석, 계단, 다리, 노면표시."""
from common import *
import layout, terrain, pickle, triangle, plaza, landmark
from terrain import height
from meshlib import *
from mats import IDX, SIZE, PNAME
from shapely.strtree import STRtree
G = IDX['ground']; GS = SIZE['ground']; CH = 96.0
OFF = dict(road=0, steps=0, ramp=0, water=-.45, walk=.13, apron=.13, pave=.13, grass=.135, grass2=.135, forest=.135, path=.135, pitch=.13, track=.13, block=.13, bridge=0, pad=.13)
PZ = dict(pz_wall=('concrete', 0), pz_field=('turf', 0), pz_court=('concrete', 'acgreen'), pz_key=('concrete', 'ackey'), pz_gr=('granite', 'bright'), pz_gd=('granite', 'dgran'), pz_ge=('granite', 'grey'), pz_sett=('paver_sq', 'sett'), pz_settd=('paver_sq', 'settd'), pz_br=('paver_red', 'pzbrick'), pz_bd=('paver_red', 'pzband'), pz_pe=('paver_sq', 'salmon'), pz_gb=('grassblock', 0), pz_sl=('paver_grey', 'bright'), pz_wt=('granite', 'pzblue'),
    gd_sand=('concrete', 'sandc'), gd_bed=('dirt', 0), gd_slab=('stonewall', 'lslab'), gd_slate=('stonewall', 0), gd_peb=('concrete', 'pebc'), gd_mix=('paver_sq', 'bright'), gd_riv=('rock', 'mgrey'), gd_play=('concrete', 'cgreen'), gd_hard=('concrete', 'cblue'), gd_clay=('concrete', 'clayc')); NOCURB = ('gd_play', 'gd_hard', 'pz_wall', 'gd_sand', 'gd_bed', 'gd_slab', 'gd_slate', 'gd_mix', 'gd_riv'); TINT = {k: PNAME[c] if c else 0 for k, (m, c) in PZ.items()}; OFF.update({k: .13 for k in PZ}); HOLE = ('steps', 'ramp', 'pz_wall')          # 넉넉한터(plaza.py)와 정원(landmark.py) 바닥: (재질, 색)
MAT = dict(ramp='asphalt', road='asphalt', walk='paver_grey', apron='paver_sq', pave='paver_sq', grass='grass', grass2='grass', forest='forest', path='dirt', pitch='turf', track='track', block='concrete', steps='concrete', water='rubble', pad='granite', **{k: m for k, (m, c) in PZ.items()})
MIX = dict(grass='grass_dry', grass2='forest', forest='dirt', road='asphalt_new', walk='paver_grey', apron='paver_sq', path='dirt')
HI = ('pad', 'walk', 'apron', 'pave', 'grass', 'grass2', 'forest', 'block', 'pitch', 'track', *[k for k in PZ if k != 'pz_wall']); GR = ('grass', 'grass2', 'forest'); PV = ('pad', 'walk', 'apron', 'pave', 'track', 'pitch', 'block', *[k for k in PZ if k not in NOCURB])     # 찻길 연석 위쪽 / 녹지 / 녹지와 맞닿으면 경계석을 놓는 포장
AREA = dict(ramp=8., road=14., walk=7., apron=9., pave=6., grass=9., grass2=9., forest=16., path=5., pitch=40., track=30., block=24., steps=3., water=6., pad=2.5, **{k: 40. if k in ('pz_field', 'gd_play', 'gd_hard', 'gd_clay') else 1.5 if k == 'gd_riv' else 4. if k[:2] == 'gd' else 16. for k in PZ})
SOFT = ('grass', 'grass2', 'forest', 'path')           # 결을 이어 붙이고 경계를 섞는 자연 바닥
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
    l = plaza.layer(x, y); gx = (height(x + e, y, l) - height(x - e, y, l)) / (2 * e); gy = (height(x, y + e, l) - height(x, y - e, l)) / (2 * e)
    n = np.stack([-gx, -gy, np.ones_like(gx)], 1); return n / np.linalg.norm(n, axis=1, keepdims=True), np.hypot(gx, gy)
def partition(L, extra=None):
    """겹침/틈 없는 평면 분할"""
    R = {k: v for k, v in L['regions'].items() if not v.is_empty}
    if extra: R = {**extra, **R}
    keys = list(R); D = L['D']
    wg = L.get('wings'); B = unary_union([p for p in polys(shapely.difference(D, shapely.union_all([shapely.make_valid(v) for v in R.values()], grid_size=.001), grid_size=.001)) if p.area > 12 or (wg is not None and wg.intersection(p).area > .5 * p.area)])      # 12 m2 아래 틈은 메우되, 작은 건물 자리는 비운다
    R = {k: v.simplify(.02 if k[:3] in ('pz_', 'gd_') else .12) for k, v in R.items()}          # 광장과 정원은 가는 띠가 많아 거의 그대로 둔다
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
            if k is None or f.area < .5 or (f.area / (f.length + 1e-6) < .06 and k not in HOLE and not (k == 'pz_br' and f.area > 6.)):          # 벽돌 띠로 짠 격자는 가늘어도 남긴다
                best, bl = None, 0
                for j in tr.query(f):
                    if out[j][0] is f or out[j][1] is None: continue
                    l = out[j][0].boundary.intersection(f.boundary).length
                    if l > bl: best, bl = out[j][1], l
                if best: o[1] = best
    # 둘레의 절반 넘게 흙·풀·숲에 닿은 작은 포장 조각은 녹지로(숲 한가운데 보도블록이 남지 않게)
    nt = 0
    for it in range(3):
        for o in out:
            f, k = o
            if k not in (None, 'pave') or f.area > 160.: continue
            sh = {}
            for j in tr.query(f):
                g, q = out[j]
                if g is f: continue
                l = g.boundary.intersection(f.boundary).length
                if l > 0: sh[q or 'pave'] = sh.get(q or 'pave', 0.) + l
            na = {q: v for q, v in sh.items() if q in GR}; tot = sum(sh.values())
            if na and tot and sum(na.values()) + sh.get('path', 0.) > .52 * tot: o[1] = max(na, key=na.get); nt += 1
    print('녹지로 바꾼 포장 조각', nt); return [(f, k or 'pave') for f, k in out], B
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
    D = doors(); R = L['regions']; g = [rectp(x, y, nx, ny, -w / 2 - .3, w / 2 + .3, -.05, 2.2) for x, y, nx, ny, w, *_ in D]; ban = unary_union([R[k] for k in (*HOLE, 'road', 'water', 'pitch', 'track', 'pz_field', 'pz_court') if k in R] + [L['wings']]); pd = clean_(unary_union(g).intersection(L['D']).difference(ban))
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
    import halls, infill as INF; INF.wild(L); bs = halls.bld(); R = L['regions']; W = unary_union([b.gpoly for b in bs.values()]).buffer(-.04, join_style=2); F = unary_union([b.foot for b in bs.values()]).buffer(.05, join_style=2); D = L['D']
    for k in R: R[k] = shapely.make_valid(R[k].difference(W))
    pas = unary_union([w.poly.buffer(.05, join_style=2) for b in bs.values() for w in b.wings if w.pas]); L['pas'] = pas
    for nm in ('road', 'walk'):                                    # 필로티 밑을 지나가는 길
        q = [g.buffer(wd / 2, cap_style=2).intersection(pas.buffer(.5)) for g, c, sc, wd, fl, _ in L['segs'] if 'is_tunnel' in fl and g.intersects(pas) and (c in layout.CAR) == (nm == 'road')]
        if q: R[nm] = shapely.make_valid(unary_union([*polys(R[nm]), *q]).difference(W))
    fill = shapely.make_valid(F.intersection(D).difference(W).difference(unary_union([R[k] for k in R]))); fill = unary_union([p for p in polys(fill) if p.area > .4]); R['apron'] = unary_union([*polys(R['apron']), *polys(fill)])
    core = R['road'].buffer(-1.3).buffer(1.35, join_style=2); thin = [p for p in polys(shapely.make_valid(R['road'].difference(core))) if p.area > 1.5 and p.distance(W) < .4] + [p.buffer(.06, join_style=2).intersection(R['road']) for p in polys(core) if p.area < 420 and p.distance(W) < .4]      # 건물에 잘려 벽 옆에 남은 가는 찻길 조각은 마당으로
    if thin: t_ = unary_union(thin); R['road'] = shapely.make_valid(R['road'].difference(t_)); R['apron'] = unary_union([*polys(R['apron']), *polys(t_)]); print('벽 옆 찻길 조각', len(thin), round(t_.area))
    spikes(R)
    print('마당으로 채운 넓이', round(fill.area), '도려낸 넓이', round(W.area)); L['wings'] = W
def spikes(R):
    """다른 구획 속으로 뾰족하게 파고든 30 cm 아래 가시(연석이 길을 가로지르게 된다)와 구획 사이에 남은 가는 포장 띠를 이웃 구획에 넘긴다"""
    n = 0
    for k in list(R):
        if R[k].is_empty or k in ('road', 'water', *HOLE) or k in PZ: continue          # 광장·정원의 가는 벽돌 띠는 일부러 둔 것
        for p in polys(shapely.make_valid(R[k].difference(R[k].buffer(-.15, join_style=2).buffer(.155, join_style=2)))):
            if p.area < .01 or p.length < 1.: continue
            b = p.buffer(.03); f = {q: R[q].intersection(b).area / (b.area - p.area) for q in R if q != k and R[q].intersects(b)}; q = max(f, key=f.get, default=None)
            if q and (f[q] > .62 or k == 'pave'): p = p.buffer(.01, join_style=2); R[k] = shapely.make_valid(R[k].difference(p)); R[q] = shapely.make_valid(unary_union([*polys(R[q]), p])); n += 1
    print('가시 정리', n)
def build(extra=None, pilotis=None):
    L = layout.get(); wingcut(L); pd, cap = pads(L); faces, holes = partition(L, {**(extra or {}), 'pad': pd}); V, T, A = triang(faces); low = lowered(L)
    kind = np.array([k for _, k in faces]); print('faces', len(faces), 'tris', len(T), 'verts', len(V))
    H0 = height(V[:, 0], V[:, 1]); H = np.minimum(H0, cap(V) - OFF['pad']); print('문 앞에서 깎은 정점', int((H < H0 - .01).sum()), '최대', round(float((H0 - H).max()), 2)); N, SL = normal(V[:, 0], V[:, 1]); lf = low(V[:, 0], V[:, 1])
    ch = {}
    C = V[T].mean(1); key = np.floor(C / CH).astype(int)
    Z = lambda k, vi: H[vi] + (OFF[k] * (lf[vi] if OFF[k] > 0 else 1))
    fa = np.array([0. if k in SOFT else ang(f) for f, k in faces]); cf = soft(V, T, A, kind); SL2, SW = splat(V, T, A, kind, faces); ST, FN = steepf(V, T, A, H, kind, L['C'])
    # 구획별 정점 분리
    order = np.lexsort((A, key[:, 1], key[:, 0])); grp = np.stack([key[order, 0], key[order, 1], A[order]], 1)
    cut = np.r_[0, np.nonzero(np.any(np.diff(grp, axis=0) != 0, 1))[0] + 1, len(order)]
    water_z = {i: float(height(*np.array(f.exterior.coords).T).min()) - .25 for i, (f, k) in enumerate(faces) if k == 'water'}
    for s, e in zip(cut[:-1], cut[1:]):
        t = T[order[s:e]]; kx, ky, a = grp[s]; k = faces[a][1]
        if k in HOLE: continue
        r_ = order[s:e]; steep = ST[r_]; fn = FN[r_]; P3 = np.concatenate([V[t], H[t][:, :, None]], 2)
        mb = ch.setdefault((kx, ky), MB())
        for sel, st in ((~steep, 0), (steep, 1)):
            if not sel.any(): continue
            tt = t[sel]
            if st:
                f3 = P3[sel]; n3 = fn[sel]; n3 = n3 / np.linalg.norm(n3, axis=1, keepdims=True); hd = np.stack([-n3[:, 1], n3[:, 0]], 1); hd /= np.linalg.norm(hd, axis=1, keepdims=True) + 1e-9
                f3 = f3.copy(); f3[:, :, 2] = Z(k, tt); u = (f3[:, :, :2] * hd[:, None]).sum(2) / GS['stonewall']; v = f3[:, :, 2] * 1.15 / GS['stonewall']
                m = len(tt); mb.add(f3.reshape(-1, 3), np.repeat(n3, 3, 0), np.stack([u, v], 2).reshape(-1, 2), np.arange(3 * m).reshape(-1, 3), col('stonewall')); continue
            if k in SOFT:                                                    # 자연 바닥: 재질 짝마다 따로, 정점마다 이어지는 비율
                r2 = r_[sel]; pr = SL2[r2] @ [1, 256]; m = MAT[k]
                for q in np.unique(pr):
                    u_ = pr == q; t3 = tt[u_]; vi, f1, inv = np.unique(t3, return_index=True, return_inverse=True); x, y = V[vi].T; Cc = np.tile([int(q) % 256 / 255., int(q) // 256 / 255., 0., 0.], (len(vi), 1)); Cc[:, 2] = SW[r2][u_].ravel()[f1]
                    mb.add(np.stack([x, y, Z(k, vi)], 1), N[vi], np.stack([x, y], 1) / GS['grass'], inv.reshape(-1, 3), Cc)
                continue
            vi, inv = np.unique(tt, return_inverse=True); inv = inv.reshape(-1, 3); x, y = V[vi].T
            z = np.full(len(vi), water_z[a]) if k == 'water' else Z(k, vi)
            m = MAT[k]; c, sn = np.cos(fa[a]), np.sin(fa[a])
            uv = np.stack([(x * c + y * sn), (-x * sn + y * c)], 1) / GS[m]
            Cc = cf(a, vi)
            mb.add(np.stack([x, y, z], 1), N[vi], uv, inv, Cc)
    wz = np.array([water_z.get(i, 0.) for i in range(len(faces))]); of = np.array([OFF[k] for k in kind]); skirts(ch, V, T, A, H, kind, lambda a, v: np.where(kind[a] == 'water', wz[a], H[v] + of[a] * np.where(of[a] > 0, lf[v], 1.)))
    curbs(ch, faces, V, T, A, H, lf, kind); L['faces'] = faces; L['far'] = farmesh(V, T, A, H, faces, N, fa)
    return L, ch, (V, T, A, H, faces, holes)
def soft(V, T, A, kd):
    """흙·숲·잔디 경계가 자로 그은 듯 보이지 않게, 맞닿은 정점에서 양쪽 재질이 같아지도록 섞는 비율을 정한다. f(면 번호, 정점들) -> 정점 색"""
    x, y = V.T; n = snoise(x / 17, y / 17, 3) * .65 + snoise(x / 5, y / 5, 5) * .35; on = {}
    for k in SOFT: q = np.zeros(len(V), bool); q[T[kd[A] == k].ravel()] = True; on[k] = q
    gf = np.zeros(len(kd), bool); gf[A[on['forest'][T].any(1) & (kd[A] == 'grass')]] = True
    W = dict(grass=np.where(on['grass2'], 0., np.clip((n - .45) * 3, 0, .8)), grass2=np.where(on['forest'], 1., np.where(on['grass'], 0., np.where(on['path'], .9, np.clip((n - .35) * 2.6, .1, .95)))), forest=np.where(on['path'], 1., np.where(on['grass'] | on['grass2'], 0., np.clip((n - .5) * 2.5, 0, .7))), road=np.clip((n - .4) * 2, .1, .9)); W['grass_f'] = np.where(on['forest'], 1., 0.)
    def f(a, vi):
        k = kd[a]; m = MAT[k]; mx = MIX.get(k, m)
        if k == 'grass' and gf[a]: mx = 'forest'; k = 'grass_f'
        C = np.tile(col(m, mx, 0, TINT.get(k, 0)), (len(vi), 1)); C[:, 2] = W[k][vi] if k in W else 0.; return C
    return f
def splat(V, T, A, kd, faces):
    """자연 바닥(흙·숲·잔디)의 재질을 정점마다 정해 구획 경계 없이 이어 섞는다. 삼각형마다 (재질 둘, 세 꼭짓점의 섞는 비율)"""
    x, y = V.T; n = snoise(x / 17, y / 17, 3) * .65 + snoise(x / 5, y / 5, 5) * .35; o = 0 * n; M = [G[k] for k in ('grass', 'grass_dry', 'forest', 'dirt')]; on = {}
    pt = shapely.points(x, y); nt = np.zeros(len(V), bool); nt[T[np.isin(kd[A], SOFT)].ravel()] = True
    for k in SOFT: g = unary_union([f for f, q in faces if q == k]); shapely.prepare(g); on[k] = nt & shapely.dwithin(g, pt, .35)         # 몇 cm 폭 조각이 끼어도 이어지게 35 cm 안은 맞닿은 것으로
    a, b, c = np.clip((n - .45) * 3, 0, .8), np.clip((n - .35) * 2.6, .1, .95), np.clip((n - .5) * 2.5, 0, .7); W = dict(grass=[1 - a, a, o, o], grass2=[1 - b, o, b, o], forest=[o, o, 1 - c, c], path=[o, o, o, o + 1.6]); S = sum(np.stack(W[k], 1) * on[k][:, None] for k in SOFT); S /= S.sum(1, keepdims=True) + 1e-9
    R = S[T]; top = np.sort(np.argsort(-R.sum(1), 1)[:, :2], 1); i = np.arange(len(T))[:, None]; q = R[i, :, top]; w = q[:, 1] / (q.sum(1) + 1e-9)      # 재질 순서를 늘 같게 해 이웃과 이어진다
    return np.array(M)[top], w
def steepf(V, T, A, H, kd, C_):
    """급경사 녹지는 석축으로. 캠퍼스 밖 산비탈은 아주 가파를 때만, 조각이 10 m2 보다 작으면 하지 않는다"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    P = np.c_[V, H][T]; fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fs = np.hypot(fn[:, 0], fn[:, 1]) / (np.abs(fn[:, 2]) + 1e-9); k = kd[A]; c = P.mean(1); inC = shapely.contains_xy(C_.buffer(2.), c[:, 0], c[:, 1]); g = np.isin(k, ('grass', 'grass2', 'forest')) & ~shapely.contains_xy(landmark.green(), c[:, 0], c[:, 1])
    s = (g & (fs > np.where(inC & (k != 'forest'), .72, 1.7))) | (np.isin(k, ('pave', 'block', 'apron')) & (fs > .72)); i = np.nonzero(s)[0]
    if not len(i): return s, fn
    E = np.sort(np.concatenate([T[i][:, [0, 1]], T[i][:, [1, 2]], T[i][:, [2, 0]]]), 1); f = np.tile(np.arange(len(i)), 3); o = np.lexsort(E.T); same = (E[o][1:] == E[o][:-1]).all(1); a, b = f[o][1:][same], f[o][:-1][same]
    n, lb = connected_components(coo_matrix((np.ones(len(a)), (a, b)), (len(i), len(i))), False); ar = np.bincount(lb, np.linalg.norm(fn[i], axis=1) / 2, n); s[i] = ar[lb] > 10.; print('석축', n, '곳 중', int((ar > 10).sum()), '곳', round(ar[ar > 10].sum()), 'm2', [(k[i][lb == j][0], *c[i][lb == j].mean(0).round().astype(int).tolist(), round(ar[j])) for j in np.nonzero(ar > 10)[0]]); return s, fn
def skirts(ch, V, T, A, H, kd, zf):
    """높이가 다른 구획이 맞닿는 변에 옆면을 세운다. 없으면 그 틈으로 하늘이 비친다(연석이 덮는 변은 뺀다)"""
    n = len(V); E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); f = np.tile(A, 3); key = E[:, 0] * n + E[:, 1]; rev = E[:, 1] * n + E[:, 0]; o = np.argsort(key); j = np.clip(np.searchsorted(key[o], rev), 0, len(o) - 1); hit = key[o][j] == rev; g = np.where(hit, f[o][j], 0); ka, kb = kd[f], kd[g]
    s = np.nonzero(hit & (f != g) & ~np.isin(ka, HOLE) & ~np.isin(kb, ('ramp', 'pz_wall')) & ~(np.isin(ka, HI) & (kb == 'road')) & ~(np.isin(ka, GR) & np.isin(kb, PV)))[0]; m = 0
    za, zb = np.stack([zf(f[s], E[s, i]) for i in (0, 1)], 1), np.stack([zf(g[s], E[s, i]) for i in (0, 1)], 1); up = ((za - zb).max(1) > .004) | (kb[s] == 'steps'); s, za, zb = s[up], za[up], zb[up]
    for i, e in enumerate(s):
        (a, b), w = E[e], kb[e] == 'water'; p, q = V[a], V[b]; d = q - p; l = float(np.hypot(*d)) + 1e-9; nr = np.array([d[1], -d[0], 0.]) / l; mat = 'stonewall' if w else MAT[ka[e]]; g_ = GS[mat]; u0 = float(p @ d / l) / g_; lo, hi = zb[i] - (.15 if w else .5 if kb[e] == 'steps' else .03), za[i]
        P = np.array([[*p, lo[0]], [*q, lo[1]], [*q, hi[1]], [*p, hi[0]]]); ch.setdefault(tuple(np.floor((p + q) / 2 / CH).astype(int)), MB()).add(P, np.tile(nr, (4, 1)), np.array([[u0, P[0, 2] / g_], [u0 + l / g_, P[1, 2] / g_], [u0 + l / g_, P[2, 2] / g_], [u0, P[3, 2] / g_]]), np.array([[0, 1, 2], [0, 2, 3]]), col(mat)); m += l
    print('옆면', len(s), '변', round(m), 'm')
def farmesh(V, T, A, H, faces, N, fa):
    """먼 거리용 바닥(192 m 묶음). 턱을 없애 물 샐 틈 없는 한 겹으로 만들고 12 cm 안에서 단순화한다"""
    from lod import simplify, ABS, PRUNE, PERM
    CF = 2 * CH; key = np.floor(V[T].mean(1) / CF).astype(int); out = {}; n0 = n1 = 0; x, y = V.T; kd = np.array([k for _, k in faces]); cf = soft(V, T, A, kd)
    for q in np.unique(key, axis=0):
        s = np.nonzero((key == q).all(1))[0]; mb = MB()
        for a in np.unique(A[s]):
            k = kd[a]; t = T[s[A[s] == a]]; vi, inv = np.unique(t, return_inverse=True); m = MAT[k]; c, w_ = np.cos(fa[a]), np.sin(fa[a]); X, Y = V[vi].T; C = cf(a, vi)
            mb.add(np.c_[X, Y, H[vi] + .10], N[vi], np.stack([X * c + Y * w_, -X * w_ + Y * c], 1) / GS[m], inv.reshape(-1, 3), C)
        d = weld(mb.arrays()); P = d['pos'].astype('f4').copy(); g = np.unique(np.round(P * 200).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); c = np.round(d['col'] * 255).astype(int); c = c[:, 0] + 256 * c[:, 1] + 65536 * c[:, 3]; o = np.lexsort((c, g)); df = (g[o][1:] == g[o][:-1]) & (c[o][1:] != c[o][:-1]); bad = np.zeros(g.max() + 1, bool); bad[g[o][1:][df]] = True; fl = (bad[g] * 2).astype(np.uint8)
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
    e1, e2, seen = [], [], 0
    for (a, b), t in E.items():
        o = E.get((b, a))
        if o is None: continue
        ka, kb = k[t], k[o]
        if ka in HI and kb == 'road': e1.append((a, b))          # 왼쪽이 높은 쪽
        elif ka in GR and kb in PV: e2.append((a, b))
    for e, w, top, bot, mat in ((e1, .16, .150, -.12, 'concrete'), (e2, .11, .19, 0., 'concrete')):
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
def flights(g, w):
    """꺾이는 곳에서 옆벽끼리 엇갈리지 않게 물려 자른 계단 토막: [(시작, 끝, 시작 높이, 끝 높이, 시작이 끝점인가, 끝이 끝점인가)]"""
    c = np.array(g.coords)[:, :2]; n = len(c); d = np.diff(c, axis=0); l = np.hypot(*d.T); d = d / l[:, None]; r = np.zeros(n); z = height(c[:, 0], c[:, 1])
    for i in range(1, n - 1):
        th = float(np.arccos(np.clip(d[i - 1] @ d[i], -1, 1)))
        if th > .07: r[i] = min(w / 2 * np.tan(min(th, 2.2) / 2) + .35, .42 * min(l[i - 1], l[i]))
    for i in range(1, n - 2):                                       # 돌아가는 두 꺾임이 너무 가까우면 한 높이의 넓은 참으로
        m = l[i] - r[i] - r[i + 1]
        if m < .9 or m < abs(z[i + 1] - z[i]): z[i] = z[i + 1] = (z[i] + z[i + 1]) / 2
    return [(c[i] + d[i] * r[i], c[i + 1] - d[i] * r[i + 1], float(z[i]), float(z[i + 1]), i == 0, i == n - 2) for i in range(n - 1)]
def stairs(ch, L, met):
    info = []; done = []; tip = []
    for ln, w in L['steps']:
        for g in lines(ln):
            for a, b, za, zb, ea, eb in flights(g, w):
                l = np.hypot(*(b - a)); tip += [(*a, za), (*b, zb)]
                if l < .6: continue
                if zb < za: a, b, za, zb, ea, eb = b, a, zb, za, eb, ea
                dz = zb - za + 0.0; d = (b - a) / l; n = np.array([-d[1], d[0]]); W = float(w)
                k = max(1, int(round(dz / .155)))
                if dz < .12: continue
                tr = l / k; mb = met.setdefault('stairs', MB()); hw = W / 2; cc = col('granite'); z = za + .06
                Q, UV = [], []
                p = lambda s, o, zz: (*(a + d * s + n * o), zz)
                for i in range(k):
                    s0, s1 = i * tr, (i + 1) * tr; z0 = za + dz * i / k + .06; z1 = za + dz * (i + 1) / k + .06
                    if not i: z0 = za - .12                                   # 맨 아래 디딤면과 길 사이 틈
                    Q += [[p(s0, hw, z0), p(s0, -hw, z0), p(s0, -hw, z1), p(s0, hw, z1)], [p(s0, hw, z1), p(s0, -hw, z1), p(s1 + .01, -hw, z1), p(s1 + .01, hw, z1)]]
                    u = W / 2.4; UV += [[(0, i * .37), (u, i * .37), (u, i * .37 + .07), (0, i * .37 + .07)], [(0, i * .37 + .07), (u, i * .37 + .07), (u, i * .37 + .2), (0, i * .37 + .2)]]
                Q.append([p(l + .01, -hw, zb - .25), p(l + .01, hw, zb - .25), p(l + .01, hw, zb + .06), p(l + .01, -hw, zb + .06)]); UV.append([(0, 0), (W / 2.4, 0), (W / 2.4, .13), (0, .13)])      # 맨 위 끝 옆면
                mb.quads(np.array(Q), cc, np.array(UV)); done.append(Polygon([a + n * hw, a - n * hw, b - n * hw, b + n * hw]))
                for sg in (1, -1):                      # 옆벽(소맷돌)
                    o0, o1 = sg * hw, sg * (hw + .28); e = .45
                    lo, hi_ = lambda s: za + dz * np.clip(s / l, 0, 1) - .6, lambda s: za + dz * np.clip(s / l, 0, 1) + .34
                    s0, s1 = -.3 if ea else 0., l + .3 if eb else l; q = lambda s, o, f: p(s, o, f(s)); F = [(s0, 0), (0, 0), (l, 0), (s1, 0)]
                    nn = np.array([*n, 0.]) * sg; cc2 = col('concrete')
                    for x0, x1 in ((s0, 0.), (0., l), (l, s1)):
                        if x1 - x0 < .01: continue
                        mb.face([q(x0, o0, lo), q(x1, o0, lo), q(x1, o0, hi_), q(x0, o0, hi_)], cc2, -nn)
                        mb.face([q(x0, o1, lo), q(x1, o1, lo), q(x1, o1, hi_), q(x0, o1, hi_)], cc2, nn)
                        mb.face([q(x0, o0, hi_), q(x1, o0, hi_), q(x1, o1, hi_), q(x0, o1, hi_)], cc2, (0, 0, 1.))
                    for x, fl in ((s0, -1.), (s1, 1.)): mb.face([q(x, o0, lo), q(x, o1, lo), q(x, o1, hi_), q(x, o0, hi_)], cc2, np.array([*d, 0.]) * fl)
                    m = (o0 + o1) / 2; rail(mb, [q(0, m, hi_), q(l, m, hi_)], .75)
                if W > 3.5 and l > 4: rail(mb, [(*(a + 0 * d), za + .1), (*(b), zb + .1)], .95)
                info.append(dict(a=a.tolist(), b=b.tolist(), za=za, zb=zb, w=W, k=k))
    # 꺾이는 곳의 참: 계단 구역에서 디딤면이 안 덮은 자리를 꺾임점 높이의 판으로 메우고 옆을 막는다
    tp = np.array(tip); rest = [q for q in polys(L['regions']['steps'].difference(unary_union(done).buffer(.02, join_style=2)).buffer(-.03, join_style=2).buffer(.05, join_style=2)) if q.area > .05]; cc = col('granite'); c2 = col('concrete'); ar = 0.
    for q in rest:
        q = q.simplify(.01); c = np.array(q.exterior.coords)[:-1]; assert not any(Polygon(h).area > .2 for h in q.interiors), '계단을 덮는 참'
        if len(c) < 3: continue
        c = c if shapely.is_ccw(shapely.linearrings(np.r_[c, c[:1]])) else c[::-1]; w = max(np.ptp(c[:, 0]), np.ptp(c[:, 1])); m = c.mean(0); z = float(tp[np.argmin(np.hypot(*(tp[:, :2] - m).T)), 2]) + .055; t = triangle.triangulate(dict(vertices=c, segments=np.array([(i, (i + 1) % len(c)) for i in range(len(c))])), 'p'); v, f = t['vertices'], t['triangles']; mb = met.setdefault('stairs', MB())
        mb.add(np.c_[v, np.full(len(v), z)], np.tile([0, 0, 1.], (len(v), 1)), v / 2.4, f, cc); ar += q.area
        for a, b in zip(c, np.roll(c, -1, 0)):
            l = float(np.hypot(*(b - a)))
            if l < .02: continue
            lo = min(float(height(*a)), float(height(*b)), z) - .4; mb.face([(*a, lo), (*b, lo), (*b, z), (*a, z)], c2, np.array([b[1] - a[1], a[0] - b[0], 0.]) / l)
    print('계단 참', len(rest), '곳', round(ar, 1), 'm2'); return info
def bridges(L, met):
    mb = met.setdefault('bridges', MB()); out = []; other = unary_union([g.buffer(w / 2 + .3) for g, c, sc, w, f, n in L['segs'] if not {'is_bridge', 'is_tunnel'} & set(f)]); shapely.prepare(other)
    for g, p, w in L['bridge']:
        if not g.within(L['D']): continue
        for ln in lines(g):
            c = np.array([ln.interpolate(s).coords[0] for s in np.linspace(0, ln.length, max(2, int(ln.length / 2)) + 1)]); m = len(c)
            foot = p['class'] == 'footway'; W = 2.0 if foot else 6.2
            za, zb = float(height(*c[0])), float(height(*c[-1])); t = np.linspace(0, 1, m); z = za + (zb - za) * t; gnd = height(c[:, 0], c[:, 1])
            z = np.maximum(z, gnd + .05) if not foot else z
            d = np.gradient(c, axis=0); d /= np.hypot(d[:, 0], d[:, 1])[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1)
            if foot and name(p) and name(p).startswith('콰이강'): landmark.bridge(mb, met.setdefault('rampx', MB()), c, z, W); out.append(dict(name=name(p), pts=np.c_[c, z].tolist(), w=W, foot=foot)); continue
            top = 'asphalt' if not foot else 'granite'; s = t * ln.length; th = .35 if foot else .9
            deck = gnd < z - .4; cut = {sg: shapely.contains_xy(other, *((c[:-1] + c[1:]) / 2 + (n[:-1] + n[1:]) / 2 * sg * (W / 2 + .15)).T) & ~deck[:-1] & ~deck[1:] for sg in (-1, 1)}       # 땅에서 다른 길과 만나는 데는 난간을 끊는다
            for i in range(m - 1):
                a0, a1 = c[i] - n[i] * W / 2, c[i] + n[i] * W / 2; b0, b1 = c[i + 1] - n[i + 1] * W / 2, c[i + 1] + n[i + 1] * W / 2
                u0, u1 = s[i] / GS[top], s[i + 1] / GS[top]
                mb.quads([[(*a0, z[i] + .02), (*b0, z[i + 1] + .02), (*b1, z[i + 1] + .02), (*a1, z[i] + .02)]], col(top), [[(u0, 0), (u1, 0), (u1, W / GS[top]), (u0, W / GS[top])]])
                if foot: continue
                for sg in (-1, 1):                       # 방호벽 + 측면
                    o0, o1 = sg * W / 2, sg * (W / 2 + .3); P = lambda j, o, dz: (*(c[j] + n[j] * o), z[j] + dz); nn = np.array([*n[i], 0.]) * sg; cc = col('concrete')
                    if cut[sg][i]: mb.face([P(i, o0, -th), P(i + 1, o0, -th), P(i + 1, o0, .02), P(i, o0, .02)], cc, nn); continue
                    for j, k_ in ((i, i - 1), (i + 1, i + 1)):                # 끊긴 자리와 양 끝의 마구리
                        if not 0 <= k_ < m - 1 or cut[sg][k_]: mb.face([P(j, o0, -th), P(j, o1, -th), P(j, o1, .55), P(j, o0, .55)], cc, np.array([*d[j], 0.]) * (1 if k_ > i or j > i else -1))
                    mb.face([P(i, o0, 0), P(i + 1, o0, 0), P(i + 1, o0, .55), P(i, o0, .55)], cc, -nn)
                    mb.face([P(i, o1, -th), P(i + 1, o1, -th), P(i + 1, o1, .55), P(i, o1, .55)], cc, nn)
                    mb.face([P(i, o0, .55), P(i + 1, o0, .55), P(i + 1, o1, .55), P(i, o1, .55)], cc, (0, 0, 1.))
                e = W / 2 + .3; mb.face([(*(c[i] - n[i] * e), z[i] - th), (*(c[i + 1] - n[i + 1] * e), z[i + 1] - th), (*(c[i + 1] + n[i + 1] * e), z[i + 1] - th), (*(c[i] + n[i] * e), z[i] - th)], col('concrete'), (0, 0, -1.))
            if foot:                                     # 걷는 다리: 녹색 철골 난간
                stl = (G['concrete'] / 255., G['concrete'] / 255., 0, PNAME['dgreen'] / 255.)
                for sg in (-1, 1):
                    e = np.c_[c + n * sg * (W / 2 + .05), z]
                    for i in range(m - 1): mb.cyl(e[i] - [0, 0, .12], e[i + 1] - [0, 0, .12], .12, stl, 6)
                    rail(mb, e, 1.15, .03, 1.0, stl)
            else:
                for sg in (-1, 1):
                    q = np.c_[c + n * sg * (W / 2 + .15), z + .55]; s0 = None
                    for i in range(m):
                        on = i < m - 1 and not cut[sg][i]
                        if on and s0 is None: s0 = i
                        if not on and s0 is not None: rail(mb, q[s0:i + 1], .5, .03, 2.0); s0 = None
                idx = np.nonzero(deck)[0]                # 아치 교각
                if len(idx) > 2:
                    for j in idx[len(idx) // 3:: max(1, len(idx) // 3)][:2]:
                        a = np.array([*c[j], 0]); zz = gnd[j] - 1; k = np.arctan2(d[j, 1], d[j, 0]); M = T_(c[j]) @ Rz(k); mb.box((-.45, -W / 2 + .2, zz), (.45, W / 2 - .2, z[j] - th), col('concrete'), 'zZ', 1 / 2., M=M)
            out.append(dict(name=name(p), pts=np.c_[c, z].tolist(), w=W, foot=foot))
    return out
def T_(p): return T(p[0], p[1], 0)
TH = 3.3                                                       # 지하차도 안 높이
def underpass(L, met):
    """넉넉한터 밑 지하차도: 내려가는 경사로(옹벽·난간·높이 제한 틀)와 등이 켜진 터널. 터널 빛은 uv2.x 에 정점마다 계산해 넣는다"""
    from layout import RW, RD
    if not L['ramps']: return None
    mb = met.setdefault('ramps', MB()); mx = met.setdefault('rampx', MB()); tn = met.setdefault("tunnel", MB())      # ramps: 밟는 면, rampx: 난간과 높이 제한 틀(높이표에 넣지 않는다)
    CO, AS = col('concrete', t=PNAME['pzwall']), col('asphalt', 'asphalt_new', .4); WT = (G['granite'] / 255., G['granite'] / 255., 0, PNAME['offwhite'] / 255.); YE, BK = [(G['concrete'] / 255., G['concrete'] / 255., 0, PNAME[p] / 255.) for p in ('yellow', 'black')]; port = []; rails = []; posts = []
    for P in L['ramps']:
        P, hw = P[:, :2], P[:, 2:]; n = len(P); s = np.arange(n, dtype=float); d = np.gradient(P, axis=0); d /= np.hypot(*d.T)[:, None]; r = np.stack([d[:, 1], -d[:, 0]], 1); zs = height(*P.T)          # d: 입구에서 바깥쪽
        e = np.clip(1 - (s - .5) / (n - 2.5), 0, 1); e = np.convolve(np.pad(e, 3, 'edge'), np.ones(7) / 7, 'valid'); zf = zs - RD * e; u = s / GS['asphalt']; port.append((P[0], d[0], zf[0]))
        for a, b in zip(np.linspace(-1, 1, 5)[:-1], np.linspace(-1, 1, 5)[1:]):
            q = np.stack([np.c_[P[:-1] + r[:-1] * b * hw[:-1], zf[:-1]], np.c_[P[1:] + r[1:] * b * hw[1:], zf[1:]], np.c_[P[1:] + r[1:] * a * hw[1:], zf[1:]], np.c_[P[:-1] + r[:-1] * a * hw[:-1], zf[:-1]]], 1); N = np.cross(q[:, 1] - q[:, 0], q[:, 3] - q[:, 0]); q = q if N[:, 2].mean() > 0 else q[:, ::-1]; mb.quads(q, AS, np.stack([q[:, :, 0], q[:, :, 1]], 2) / GS['asphalt'])
        for i in range(1, n - 1):                              # 가운데 선
            q = np.array([(*(P[i + a] + r[i + a] * b), zf[i + a] + .012) for a, b in ((0, .065), (1, .065), (1, -.065), (0, -.065))]); q = q if np.cross(q[1] - q[0], q[3] - q[0])[2] > 0 else q[::-1]; mb.quads(q[None], YE)
        for sg in (-1, 1):                                     # 옹벽과 갓돌
            A, B, O = P + r * sg * hw, P + r * sg * (hw + .35), P + r * sg * (hw + .36); zt = np.maximum(height(*A.T), height(*O.T)) + .30; gl = height(*(P + r * sg * (hw + .8)).T)
            for i in range(n - 1):
                j = i + 1; nn = np.r_[-r[i] * sg, 0]; U = [(s[i], zf[i] - .1), (s[j], zf[j] - .1), (s[j], zt[j]), (s[i], zt[i])]; U = [(a / 2.4, b / 2.4) for a, b in U]
                q4 = np.array([(*A[i], zf[i] - .1), (*A[j], zf[j] - .1), (*A[j], zt[j]), (*A[i], zt[i])]); n4 = np.array([[*(-r[v] * sg), 0] for v in (i, j, j, i)]); g_ = 1 if sg < 0 else -1; mb.quads(q4[None, ::g_], CO, np.array(U)[None, ::g_], n4[None, ::g_]); mb.face([(*A[i], zt[i]), (*A[j], zt[j]), (*B[j], zt[j]), (*B[i], zt[i])], CO, (0, 0, 1.), [(s[i] / 2.4, 0), (s[j] / 2.4, 0), (s[j] / 2.4, .15), (s[i] / 2.4, .15)]); mb.face([(*B[i], gl[i] - .4), (*B[j], gl[j] - .4), (*B[j], zt[j]), (*B[i], zt[i])], CO, -nn, [(s[i] / 2.4, 0), (s[j] / 2.4, 0), (s[j] / 2.4, .3), (s[i] / 2.4, .3)])
            mb.face([(*A[-1], zf[-1] - .1), (*B[-1], zf[-1] - .1), (*B[-1], zt[-1]), (*A[-1], zt[-1])], CO, (*d[-1], 0)); rail(mx, np.c_[(A + B) / 2, zt][::2], 1.0, post=2.); rails.append(((A + B) / 2).tolist())
        p, o = P[0], r[0]; e3 = np.r_[d[0], 0]; w = RW + .35; za = zf[0] + TH; zt = float(height(*p)) + .75; Q = lambda a, b, z: (*(p + o * a + d[0] * b), z)      # 입구 위 벽
        mb.face([Q(-w, 0, za), Q(w, 0, za), Q(w, 0, zt), Q(-w, 0, zt)], CO, e3, [(0, za / 2.4), (2 * w / 2.4, za / 2.4), (2 * w / 2.4, zt / 2.4), (0, zt / 2.4)]); mb.face([Q(-w, 0, zt), Q(w, 0, zt), Q(w, -.35, zt), Q(-w, -.35, zt)], CO, (0, 0, 1.)); mb.face([Q(-w, -.35, zt - 1.4), Q(w, -.35, zt - 1.4), Q(w, -.35, zt), Q(-w, -.35, zt)], CO, -e3); [mb.face([Q(x, 0, zt - 1.4), Q(x, -.35, zt - 1.4), Q(x, -.35, zt), Q(x, 0, zt)], CO, (*(o * np.sign(x)), 0)) for x in (-w, w)]; rail(mx, [Q(-w + .17, -.17, zt), Q(w - .17, -.17, zt)], .62, post=2.)
        for k in range(12): x0 = -w + 2 * w * k / 12; x1 = x0 + 2 * w / 12; mb.face([Q(x0, .012, za + .02), Q(x1, .012, za + .02), Q(x1, .012, za + .32), Q(x0, .012, za + .32)], YE if k % 2 else BK, e3)
        i = n - 5; p, o, zb = P[i], r[i], zf[i] + TH - .15; RW_ = float(hw[i, 0]); posts += [(*(p + o * sg * (RW_ - .12)), .08) for sg in (-1, 1)]; [mx.cyl((*(p + o * sg * (RW_ - .12)), zf[i]), (*(p + o * sg * (RW_ - .12)), zb + .1), .07, (G['concrete'] / 255., G['concrete'] / 255., 0, PNAME['silver'] / 255.), 10) for sg in (-1, 1)]          # 높이 제한 틀
        for k in range(10): x0 = -RW_ + .1 + (2 * RW_ - .2) * k / 10; x1 = x0 + (2 * RW_ - .2) / 10; mx.cyl((*(p + o * x0), zb), (*(p + o * x1), zb), .055, YE if k % 2 else BK, 10, caps=k in (0, 9))
    port.append((plaza.TA, plaza.DL, plaza.ZL)); far_ = [1.7] * (len(port) - 1) + [plaza.MA[3] + 1.7]          # 동쪽 입구는 진입로 옹벽에 뚫린 굴(옹벽은 plaza.build)
    # 터널
    LN = [np.array(g.coords)[:, :2] for g in L['tun']]; J = next(tuple(c) for c in LN[1][[0, -1]] if min(np.hypot(*(np.asarray(c) - p[0])) for p in port) > 5) if len(LN) > 1 else None; J = np.array(J) if J is not None else None; g0 = LineString(LN[0]); sj = g0.project(Point(J)); w = [1 / max(abs((g0.project(Point(p)) - sj) if g0.distance(Point(p)) < 1 else LineString(LN[1]).length), 1.) for p, _, _ in port]; zj = min(float(np.dot(w, [z for *_, z in port]) / sum(w)), float(height(*J)) - TH - .6); lines_ = []
    for p, _, z in port:
        q = LineString(LN[1]) if g0.distance(Point(p)) > 1 else shapely.ops.substring(g0, *sorted((g0.project(Point(p)), sj))); a, b = (z, zj) if Point(q.coords[0]).distance(Point(p)) < 1 else (zj, z); lines_.append((q, a, b))
    def zt(v):                                                 # 바닥 높이: 가까운 갈래를 부드럽게 섞음
        q = shapely.points(v); W_ = []; Z_ = []
        for l, a, b in lines_: x = shapely.line_locate_point(l, q) / l.length; W_.append(1 / (shapely.distance(l, q) ** 2 + .02) ** 2); Z_.append(a + (b - a) * x)
        z = (np.array(W_) * Z_).sum(0) / np.sum(W_, 0); v = np.asarray(v, float)
        for c, d, zp in port: k = np.clip(1 + (v - c) @ d / 3., 0, 1) * (np.abs((v - c) @ [d[1], -d[0]]) < RW + .3) * ((v - c) @ d < .5); z = z * (1 - k) + zp * k      # 입구에서는 경사로 끝과 똑같이
        return z
    U = shapely.make_valid(unary_union([l.buffer(RW, cap_style=2, join_style=1, quad_segs=6) for l, _, _ in lines_] + [Point(J).buffer(RW)] + [LineString([c - d * 2.5, c + d * .3]).buffer(RW, cap_style=2) for c, d, _ in port]))
    for c, d, _ in port: o = np.array([d[1], -d[0]]) * (RW + 2); U = U.difference(Polygon([c + o, c + o + d * 6, c - o + d * 6, c - o]))      # 경사로와 만나는 면에서 똑바로 자름
    U = max(polys(U.simplify(.04)), key=lambda g: g.area); PU = __import__("shapely.prepared", fromlist=["prep"]).prep(U.buffer(.05)); lamp = np.concatenate([[l.interpolate(v).coords[0][:2] for v in np.arange(2.5, l.length, 5.)] for l, _, _ in lines_]); zl = zt(lamp) + TH - .12
    def lit(p, n):
        """등(5 m 마다) + 입구로 들어오는 하늘빛 + 벽 사이 반사"""
        p, n = np.asarray(p, float), np.asarray(n, float); e = np.full(len(p), .055)
        for (x, y), z in zip(lamp, zl): v = np.array([x, y, z]) - p; r2 = (v ** 2).sum(1) + .05; k = r2 < 330; l = np.sqrt(r2); e += np.where(k, 2.3 * np.clip((v * n).sum(1) / l, 0, 1) * np.clip(v[:, 2] / l, 0, 1) ** .7 / (r2 + .35), 0) + np.where(k, .030 / (1 + r2 / 12), 0)
        for c, d, z in port:
            v = np.r_[c, z + TH / 2] - p; r2 = (v ** 2).sum(1) + 3.; l = np.sqrt(r2); v2 = v + np.r_[d, 0] * 4; l2 = np.linalg.norm(v2, axis=1); seen = np.array([PU.contains(LineString([a[:2], c - d * .1])) for a in p]) if len(p) < 40000 else True; e += seen * .55 * (2 * RW * TH) * np.clip((v2 * n).sum(1) / l2 * .8 + .2, 0, 1) * np.clip((v @ np.r_[d, 0]) / l, 0, 1) / (np.pi * r2)
        return np.clip(e, 0, 1.6)
    V = []; sg = []
    for ring in [U.exterior, *U.interiors]: c = np.array(ring.segmentize(1.3).coords)[:-1]; m = len(V); V += c.tolist(); sg += [(m + i, m + (i + 1) % len(c)) for i in range(len(c))]
    dd = dict(vertices=np.array(V), segments=np.array(sg)); h = [Polygon(r).representative_point().coords[0] for r in U.interiors]
    if h: dd['holes'] = np.array(h)
    t = triangle.triangulate(dd, 'pq25a1.6Q'); v, I = t['vertices'], t['triangles']; cr = np.cross(np.c_[v[I[:, 1]] - v[I[:, 0]], 0 * I[:, 0]], np.c_[v[I[:, 2]] - v[I[:, 0]], 0 * I[:, 0]])[:, 2]; I = np.where(cr[:, None] < 0, I[:, ::-1], I); z = zt(v); up = np.tile([0, 0, 1.], (len(v), 1)); P3 = np.c_[v, z]; tn.add(P3, up, v / GS['asphalt'], I, AS, L=np.c_[lit(P3 + [0, 0, .02], up), 0 * z]); C3 = np.c_[v, z + TH]; tn.add(C3, -up, v / GS['concrete'], I[:, ::-1], CO, L=np.c_[lit(C3 - [0, 0, .02], -up) + .05, 0 * z])
    mouth = unary_union([LineString([c + np.array([d[1], -d[0]]) * a for a in (-RW + .02, RW - .02)]).buffer(.06, cap_style=2) for c, d, _ in port])
    wl = []
    for ring in [shapely.geometry.polygon.orient(U).exterior, *shapely.geometry.polygon.orient(U).interiors]:
        for l in lines(ring.difference(mouth)): c = np.array(l.simplify(.05).coords)[:, :2]; wl += [(*a, *b) for a, b in zip(c[:-1], c[1:])]
        for l in lines(shapely.line_merge(ring.segmentize(1.3).difference(mouth)) if ring.intersects(mouth) else LineString(ring.segmentize(1.3).coords)):
            c = np.array(l.coords)[:, :2]; m = (c[0] + c[1]) / 2; e = c[1] - c[0]; e = np.array([-e[1], e[0]]) / np.hypot(*e); c = c if U.contains(Point(m + e * .1)) else c[::-1]; dl = np.diff(c, axis=0); ln = np.hypot(*dl.T); nn = np.stack([-dl[:, 1], dl[:, 0]], 1) / ln[:, None]; vn = np.concatenate([nn[:1], nn[:-1] + nn[1:], nn[-1:]]); vn /= np.hypot(*vn.T)[:, None]; s = np.r_[0, np.cumsum(ln)]; zf = zt(c + vn * .05); N3 = np.c_[vn, 0 * s]
            for a, b, mt, gs in ((0, 1.05, WT, GS['granite']), (1.05, 2.1, WT, GS['granite']), (2.1, TH, CO, GS['concrete'])):
                P0, P1 = np.c_[c, zf + a], np.c_[c, zf + b]; k = len(c); i = np.arange(k - 1); E = np.concatenate([lit(np.c_[q[:, :2] + vn * .03, q[:, 2]], N3) for q in (P0, P1)]); tn.add(np.concatenate([P0, P1]), np.concatenate([N3, N3]), np.concatenate([np.c_[s, 0 * s + a], np.c_[s, 0 * s + b]]) / gs, np.concatenate([np.stack([i, i + 1 + k, i + 1], 1), np.stack([i, i + k, i + 1 + k], 1)]), mt, L=np.c_[E, 0 * E])
            P0, P1 = np.c_[c + vn * .012, zf + 2.06], np.c_[c + vn * .012, zf + 2.14]; k = len(c); i = np.arange(k - 1); E = lit(np.c_[c + vn * .05, zf + 2.1], N3); tn.add(np.concatenate([P0, P1]), np.concatenate([N3, N3]), np.zeros((2 * k, 2)), np.concatenate([np.stack([i, i + 1 + k, i + 1], 1), np.stack([i, i + k, i + 1 + k], 1)]), YE, L=np.c_[np.r_[E, E], np.zeros(2 * k)])
    for l, _, _ in lines_:                                     # 등과 가운데 차선
        for v in np.arange(2.5, l.length, 5.):
            p, q = [np.array(l.interpolate(np.clip(v + o, 0, l.length)).coords[0][:2]) for o in (-.65, .65)]; e = (q - p) / np.hypot(*(q - p)); o = np.array([e[1], -e[0]]) * .14; z0 = float(zt((p + q)[None] / 2)[0]) + TH - .09; tn.quads(np.array([[(*(p + o), z0), (*(q + o), z0), (*(q - o), z0), (*(p - o), z0)][::-1]]), WT, L=(9., 0.)); [tn.quads(np.array([[(*(p + o * k), z0), (*(q + o * k), z0), (*(q + o * k), z0 + .09), (*(p + o * k), z0 + .09)]]), WT, L=(.6, 0.)) for k in (1,)]; tn.quads(np.array([[(*(q - o), z0), (*(p - o), z0), (*(p - o), z0 + .09), (*(q - o), z0 + .09)]]), WT, L=(.6, 0.))
        for v in np.arange(1., l.length - 2., 4.):
            c = np.array([l.interpolate(v + x).coords[0][:2] for x in (0, 1., 2.)]); e = np.gradient(c, axis=0); e /= np.hypot(*e.T)[:, None]; o = np.stack([e[:, 1], -e[:, 0]], 1) * .065; z0 = zt(c) + .012
            for i in (0, 1): q = np.array([(*(c[i] + o[i]), z0[i]), (*(c[i + 1] + o[i + 1]), z0[i + 1]), (*(c[i + 1] - o[i + 1]), z0[i + 1]), (*(c[i] - o[i]), z0[i])]); q = q if np.cross(q[1] - q[0], q[3] - q[0])[2] > 0 else q[::-1]; tn.quads(q[None], YE, L=(float(lit(q[:1], np.array([[0, 0, 1.]]))[0]) * 1.2, 0.))
    # 걷기 바닥(층이 둘인 자리의 아래층): 벽에서 조금 안쪽, 입구 밖으로 1.6 m 까지 겹친다
    F = unary_union([U.buffer(-.30, join_style=2)] + [LineString([c - d * 1.5, c + d * e]).buffer(RW - .30, cap_style=2) for (c, d, _), e in zip(port, far_)]); f = triangle.triangulate(dict(vertices=np.array(F.simplify(.02).exterior.coords)[:-1], segments=np.array([(i, (i + 1) % (len(F.simplify(.02).exterior.coords) - 1)) for i in range(len(F.simplify(.02).exterior.coords) - 1)])), 'pq20a4Q'); v = f['vertices']; zf = zt(v)
    k = (v - port[-1][0]) @ port[-1][1] > 0; k &= np.hypot(*(v - port[-1][0]).T) < 6.; zf[k] = plaza.ZL
    for (c, d, z), P in zip(port, L['ramps']): P = P[:, :2]; k = (v - c) @ d > 0; k &= np.hypot(*(v - c).T) < 6; n = len(P); s = np.arange(n, dtype=float); e = np.clip(1 - (s - .5) / (n - 2.5), 0, 1); e = np.convolve(np.pad(e, 3, 'edge'), np.ones(7) / 7, 'valid'); zf[k] = np.interp((v[k] - c) @ d, s, height(*P.T) - RD * e)
    print('지하차도', len(port), '입구', [round(float(z), 1) for *_, z in port], '갈림길', round(zj, 1), '삼각형', mb.tris, tn.tris, '덮인 흙 최소', round(float((height(*lamp.T) - zt(lamp) - TH).min()), 2)); return dict(pos=np.c_[v, zf], idx=f['triangles'], port=[(c.tolist(), d.tolist(), float(z)) for c, d, z in port], rails=rails, walls=[tuple(map(float, q)) for q in wl + plaza.recess()], posts=[tuple(map(float, q)) for q in posts], lines=[(np.array(l.coords)[:, :2].tolist(), a, b) for l, a, b in lines_])
def stands(L, met):
    """대운동장 관람석: 콘크리트 단, 색칠한 앉는 줄, 통로 계단, 맨 위 통로와 난간. 지붕은 소품(stroof)"""
    if not L.get('stadf'): return
    import stad as S; c, u, v = L['stadf']; mb = met.setdefault('ramps', MB()); mx = met.setdefault('rampx', MB()); M = np.eye(4); M[:2, 0] = u; M[:2, 1] = v; M[:2, 3] = c; CO = col('concrete'); us = 1 / 2.4; SE = (G['concrete'] / 255., G['concrete'] / 255., 0, PNAME['bluegrey'] / 255.); YE = (G['concrete'] / 255., G['concrete'] / 255., 0, PNAME['yellow'] / 255.)
    h = height(*np.array([S.at(L['stadf'], a, b) for a in np.linspace(-S.SL, S.SL, 17) for b in np.linspace(S.V0 - .5, S.VB, 4)]).T); zb = float(h.max()) + OFF['apron']; lo = float(h.min()) - .5; top = zb + S.ROWS * S.RS
    for i in range(S.ROWS):
        b, z0, z1 = S.V0 + i * S.TR, zb + i * S.RS, zb + (i + 1) * S.RS; e = S.VB if i == S.ROWS - 1 else b + S.TR
        mb.box((-S.SL, b, lo if i == 0 else z0 - .01), (S.SL, e, z1), CO, 'xXYz', us, M=M); [mb.box((-S.SL, b, lo), (S.SL, e, z1), CO, 'yYzZ' + ('X' if s else 'x'), us, M=M) for s in (0, 1)]
        for a0, a1 in zip((-S.SL + .3, *[a + .75 for a in S.AISLE]), (*[a - .75 for a in S.AISLE], S.SL - .3)): mb.box((a0, b + .06, z1), (a1, b + .42, z1 + .035), SE, 'z', us, M=M)          # 앉는 줄
        for a in S.AISLE: mb.box((a - .6, b - .42, z0 - (.3 if i == 0 else 0)), (a + .6, b, z0 + S.RS / 2), CO, 'zY', us, M=M); [mb.box((a - .6, b - .42 * k - .001, z - .03), (a + .6, b - .42 * k + .05, z + .003), YE, 'zY', us, M=M) for k, z in ((1, z0 + S.RS / 2), (0, z1))]          # 통로: 반 단씩, 노란 코
    mb.box((-S.SL, S.V0, lo), (S.SL, S.VB, top), CO, 'xXyzZ', us, M=M); Q = lambda a, b, z: xf(M, np.array([[a, b, z]]))[0]
    for s in (-1, 1): x = s * (S.SL - .1); rail(mx, [Q(x, S.V0 + .1, zb + S.RS), Q(x, S.V0 + (S.ROWS - 1) * S.TR + .1, top), Q(x, S.VB - .12, top)], 1.05)
    rail(mx, [Q(-S.SL + .1, S.VB - .12, top), Q(S.SL - .1, S.VB - .12, top)], 1.05, post=2.); L['stand'] = dict(z=top, zb=zb); print('관람석 높이', round(zb, 2), '->', round(top, 2))
if __name__ == '__main__':
    import time; t = time.time(); L, ch, _ = build(); met = {}; st = stairs(ch, L, met); br = bridges(L, met); un = underpass(L, met); stands(L, met); 
    for pz in (plaza.build(met), landmark.build(met)): un['rails'] += pz['rails']; un['posts'] += pz['posts']
    print('chunks', len(ch), 'tris', sum(m.tris for m in ch.values()), {k: m.tris for k, m in met.items()}, 'stairs', len(st), [(b['name'], len(b['pts'])) for b in br], round(time.time() - t, 1), 's')
    pickle.dump(dict(ch={k: weld(m.arrays()) for k, m in ch.items()}, met={k: weld(m.arrays()) for k, m in met.items()}, stairs=st, bridges=br, under=un, far=L['far'], stand=L.get('stand')), open(f'{CACHE}/ground.pkl', 'wb'))
