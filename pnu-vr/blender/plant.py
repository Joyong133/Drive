"""나무 심기: 구획별 수종/간격, 가로수, 생울타리. 출력 cache/plants.npz (종류, x, y, z, 방향, 크기)"""
from scipy.spatial import cKDTree
from common import *
import layout, terrain, pickle, trees, zlib, os, sys, json, shutil
from shapely.strtree import STRtree
from shapely.prepared import prep
SN = trees.SN; LOW = trees.LOW
def poisson(P, d, r, maxn=99999):
    """영역 안 포아송 원판(격자 가속)"""
    x0, y0, x1, y1 = P.bounds; n = int((x1 - x0) * (y1 - y0) / d / d * 5) + 8; q = np.c_[r.uniform(x0, x1, n), r.uniform(y0, y1, n)]; q = q[shapely.contains_xy(P, q[:, 0], q[:, 1])]; G = {}; out = []; c = d / 1.4143
    for p in q:
        k = (int(p[0] // c), int(p[1] // c))
        if any((k[0] + i, k[1] + j) in G and np.hypot(*(p - G[k[0] + i, k[1] + j])) < d for i in range(-2, 3) for j in range(-2, 3)): continue
        G[k] = p; out.append(p)
        if len(out) >= maxn: break
    return np.array(out).reshape(-1, 2)
def noise(x, y, s): from_ = np.sin(x * .031 + s) * np.cos(y * .027 - s * 1.7) + .5 * np.sin(x * .071 - y * .053 + s * 3); return from_
def main():
    L = layout.get(); R = L['regions']; r = np.random.RandomState(3); out = []; bs = pickle.load(open(f'{CACHE}/bld.pkl', 'rb'))
    B = unary_union([g for g, p in load('building') if g.intersects(L['D'])] + [b.poly for b in bs.values()]); keep = [B.buffer(3.0)]
    for b in bs.values():                                   # 출입구 앞은 비움
        for e in b.doors: f = e['f']; m = (f['p0'] + f['p1']) / 2; keep.append(LineString([m, m + f['n'] * (14 if e['main'] else 7)]).buffer(4.5 if e['main'] else 2.5))
    keep += [g.buffer(w / 2 + 1.0) for g, w in L['steps']] + [g.buffer(w / 2 + 1.5) for g, p, w in L['bridge']] + [R['ramp'].buffer(1.4), R['pz_wall'].buffer(1.)]; K = unary_union(keep); T = []
    def add(P, names, w, s0=.85, s1=1.15, seed=0.):
        if not len(P): return
        w = np.array(w, float); w /= w.sum(); cw = np.cumsum(w); q = noise(P[:, 0], P[:, 1], seed); q = np.argsort(np.argsort(q)) / max(1, len(q) - 1); q = np.clip(q * .7 + r.rand(len(P)) * .3, 0, .9999)
        for p, a in zip(P, q): T.append((SN.index(names[int(np.searchsorted(cw, a, side='right'))]), p[0], p[1], r.uniform(s0, s1)))
    hard = unary_union([R[k] for k in ('road', 'walk', 'steps', 'path', 'pitch', 'track', 'water')])
    F = R['forest'].difference(K).difference(hard.buffer(1.2)); add(np.concatenate([poisson(g, 5.9, r) for g in polys(F) if g.area > 20]), ['pine1', 'pine2', 'zelkova2', 'zelkova1', 'cherry1', 'maple1', 'cedar1'], [.22, .22, .18, .14, .10, .09, .05], .8, 1.25, 1.)
    big = [g for g, p in load('land_use') if name(p) == '넉넉한터']; NG = unary_union(big).buffer(3) if big else Polygon()
    G2 = R['grass2'].difference(K).buffer(-1.6).difference(NG); add(np.concatenate([poisson(g, 10.8, r) for g in polys(G2) if g.area > 12]), ['cedar1', 'zelkova1', 'cherry2', 'ginkgo1', 'cherry1', 'maple1', 'mapler1', 'pine1', 'meta1'], [.12, .15, .16, .14, .13, .07, .05, .10, .08], .85, 1.2, 2.)
    G1 = R['grass'].difference(K).difference(NG); G1 = G1.buffer(-1.6).difference(G1.buffer(-9)); add(np.concatenate([poisson(g, 12.5, r) for g in polys(G1) if g.area > 12]), ['zelkova1', 'cherry1', 'pine1', 'cedar1', 'meta1', 'ginkgo1', 'cherry2'], [.2, .2, .15, .1, .12, .1, .13], .85, 1.2, 3.)
    # 가로수: 차도 가장자리 보도 쪽 1.1 m
    P0 = np.array([t[1:3] for t in T]); tr = STRtree(shapely.points(P0)); okr = prep(unary_union([R[k] for k in ('walk', 'pave', 'apron', 'grass2', 'grass', 'block')]).difference(K).difference(R['road'].buffer(.7))); S = []
    for g, c, sc, w, f, n in L['segs']:
        if c not in layout.CAR or g.length < 14: continue
        sp = 'cherry1' if (zlib.crc32((n or '').encode()) + int(g.length)) % 3 else 'ginkgo1'
        for sd in (-1, 1):
            o = g.parallel_offset(w / 2 + 1.15, 'left' if sd > 0 else 'right')
            for l in lines(o):
                for s in np.arange(5, l.length - 3, 9.5):
                    q = l.interpolate(s)
                    if r.rand() < .8 and okr.contains(q) and len(tr.query(q, predicate='dwithin', distance=4.5)) == 0 and all(np.hypot(q.x - a, q.y - b_) > 6 for a, b_ in S[-60:]): S.append((q.x, q.y)); T.append((SN.index(sp), q.x, q.y, r.uniform(.85, 1.1)))
    nt = len(T); H = []                                      # 생울타리/관목: 녹지와 보도/마당 경계
    edge = unary_union([R['walk'], R['apron'], R['road'], R['pave']]).boundary; gr = R['grass2'].union(R['grass'])
    for l in lines(gr.buffer(-.75).boundary):
        if l.length < 6: continue
        on = False
        for s in np.arange(0, l.length, .96):
            if int(s) % 14 == 0: on = noise(*l.interpolate(s).coords[0], 5.) > .25
            if not on: continue
            q = l.interpolate(s); a = l.interpolate(min(l.length, s + .3)); b2 = l.interpolate(max(0, s - .3))
            if K.contains(q) or edge.distance(q) > 1.3: continue
            H.append((SN.index('hedge1'), q.x, q.y, 1.02, np.arctan2(a.y - b2.y, a.x - b2.x)))
    SH = np.concatenate([poisson(g, 3.6, r) for g in polys(R['grass2'].difference(K).buffer(-.9)) if g.area > 10]); SH = SH[noise(SH[:, 0], SH[:, 1], 9.) > .55]; H += [(SN.index('shrub1'), x, y, r.uniform(.8, 1.5), r.uniform(0, 6.28)) for x, y in SH]
    A = np.array([(t, x, y, s, r.uniform(0, 6.283)) for t, x, y, s in T] + H); T = []; r = np.random.RandomState(29)          # 캠퍼스 둘레 숲과 풀밭(따로 뽑아서 위 나무들의 자리가 바뀌지 않게)
    import infill as INF; wf, wg = INF.wild(L); K2 = unary_union([K, hard.buffer(1.3), *[g.buffer(3.2) for g, _ in infill()]])
    q = [poisson(g, 5.9, r) for g in polys(wf.difference(K2)) if g.area > 12]; add(np.concatenate(q) if q else np.zeros((0, 2)), ['pine1', 'pine2', 'zelkova2', 'zelkova1', 'cherry1', 'maple1', 'cedar1'], [.24, .24, .18, .12, .08, .07, .07], .8, 1.25, 1.)
    q = [poisson(g, 11., r) for g in polys(wg.difference(K2).buffer(-1.2)) if g.area > 12]; add(np.concatenate(q) if q else np.zeros((0, 2)), ['zelkova1', 'cherry1', 'pine1', 'cherry2', 'maple1'], [.3, .25, .2, .15, .1], .8, 1.15, 2.); print('둘레 나무', len(T), '숲', round(wf.area), '풀밭', round(wg.area))
    A = np.concatenate([A, np.array([(t, x, y, s, r.uniform(0, 6.283)) for t, x, y, s in T]).reshape(-1, 5)]); nt += len(T); off = np.where(np.isin(A[:, 0], [SN.index(k) for k in LOW]), .12, .02); z = terrain.height(A[:, 1], A[:, 2])
    if os.path.exists(f'{CACHE}/gridz.npz'): import gridz; h = gridz.hz(A[:, 1], A[:, 2]); z = np.where(np.abs(h - z) < 4, np.minimum(h, z + .3), z)      # 현관 앞에서 낮춘 바닥 따라가기
    z = z + off
    np.savez(f'{CACHE}/plants0.npz', t=A[:, 0].astype(int), p=np.c_[A[:, 1:3], z], s=A[:, 3], a=A[:, 4]); from collections import Counter; print(nt, 'trees', len(H), 'shrubs', {SN[int(k)]: v for k, v in Counter(A[:, 0]).items()})
def clear():
    """걷는 길을 막는 나무 정리: 보행로 한가운데 선 가로수는 옆으로 비키고(자리가 없으면 뺀다), 가지가 땅까지 늘어진 삼나무·단풍이 길을 덮으면 가지 높은 나무로 바꾼다"""
    L = layout.get(); infill_ = __import__('infill'); infill_.wild(L); R = L['regions']
    if not os.path.exists(f'{CACHE}/plants0.npz'): shutil.copy(f'{CACHE}/plants.npz', f'{CACHE}/plants0.npz')                    # 처음 심은 상태(다시 돌려도 여기서 시작)
    z = np.load(f'{CACHE}/plants0.npz'); import monuset; Z = monuset.zones(R); k = ~shapely.contains_xy(Z, z['p'][:, 0], z['p'][:, 1]) & ~shapely.contains_xy(unary_union([R['road'], R['pz_wall'].buffer(.8)]), z['p'][:, 0], z['p'][:, 1]); print('새 정원·광장 자리에서 걷어 낸 옛 나무', int((~k).sum())); z = {v: z[v][k] for v in ('t', 'p', 's', 'a')}; t, P, s, a = z['t'].copy(), z['p'].copy(), z['s'].copy(), z['a'].copy(); J = json.load(open(f'{WORK}/export/tree/tree.json'))['info']; n0 = len(t); keep = np.ones(n0, bool); bs = pickle.load(open(f'{CACHE}/bld.pkl', 'rb'))
    foot = [(g, w) for g, c, sc, w, fl, n in L['segs'] if c not in layout.CAR and c != 'steps' and sc != 'crosswalk']; FL = [q for g, _ in foot for q in lines(g)]; FW = [w for g, w in foot for _ in lines(g)]; tr = STRtree(FL); allw = unary_union([g for g, c, sc, w, fl, n in L['segs']]); shapely.prepare(allw)
    ok = prep(unary_union([R[k] for k in ('walk', 'pave', 'apron', 'grass2', 'grass', 'block', 'forest')]).difference(R['road'].buffer(.45)).difference(unary_union([b.poly for b in bs.values()] + [g for g, p in load('building') if g.intersects(L['D'])]).buffer(1.6)).difference(unary_union([ln.buffer(w / 2 + .8) for ln, w in L['steps']])))
    if L.get('stadf'):                                      # 대운동장 관람석 뒤 나무 줄(이미 있으면 그대로)
        import stad as ST; q = np.array([ST.at(L['stadf'], *v) for v in ST.trees()]); d = min(np.hypot(*(P[:, :2] - v).T).min() for v in q)
        if d > 3: r = np.random.RandomState(5); k = np.array([SN.index(n) for n in ('zelkova1', 'zelkova2', 'cherry2')])[r.randint(0, 3, len(q))]; t = np.r_[t, k]; P = np.r_[P, np.c_[q, 0 * q[:, 0]]]; s = np.r_[s, r.uniform(.8, 1.02, len(q))]; a = np.r_[a, r.uniform(0, 6.28, len(q))]; n0 = len(t); keep = np.ones(n0, bool); print('대운동장 나무', len(q))
    small = np.array([k in LOW for k in SN])[t]; mv = rm = sw = 0
    for i in np.nonzero(~small)[0]:
        x, y = P[i, :2]; q = shapely.Point(x, y); j = tr.query(q, predicate='dwithin', distance=1.05)
        if len(j):
            best = None
            for m in j:
                g = FL[m]; u = g.project(q); c0, c1 = g.interpolate(max(0, u - .4)), g.interpolate(min(g.length, u + .4)); d = np.array([c1.x - c0.x, c1.y - c0.y]); d /= np.hypot(*d) + 1e-9; c = g.interpolate(u)
                for o in (1.3, 1.6, 2.0, 2.5):
                    for sd in (1, -1):
                        v = np.array([c.x - d[1] * o * sd, c.y + d[0] * o * sd]); w = np.hypot(v[0] - x, v[1] - y)
                        if (best is None or w < best[0]) and ok.contains(shapely.Point(v)) and len(tr.query(shapely.Point(v), predicate='dwithin', distance=1.15)) == 0: best = (w, v)
            if best is None or best[0] > 2.6: keep[i] = False; rm += 1; continue
            P[i, :2] = best[1]; mv += 1; x, y = best[1]
        k = SN[t[i]]; dl = float(shapely.distance(allw, shapely.Point(x, y)))
        if k == 'cedar1' and dl < J[k]['R'] * s[i] * .85 + 1.2: t[i] = SN.index('meta1'); s[i] *= .92; sw += 1
        elif k in ('maple1', 'mapler1') and dl < J[k]['R'] * s[i] * .6 + .8: t[i] = SN.index('cherry1'); sw += 1
    import gridz; h = terrain.height(P[:, 0], P[:, 1]); q = gridz.hz(P[:, 0], P[:, 1]); h = np.where(np.abs(q - h) < 4, np.minimum(q, h + .3), h) + np.where(small, .12, .02); P[:, 2] = h
    # 포장 위와 지하주차장 계단실 문 앞에는 덤불을 두지 않는다
    import park; N = monuset.plants(R); hard = unary_union([R[k] for k in ('pz_br', 'pz_gr', 'pz_gd') if k in R] + [Polygon([S.p(-1.9, -7.), S.p(2.6, -7.), S.p(2.6, .1), S.p(-1.9, .1)]) for S in park.ST]); q = np.array([v[1:3] for v in N]); k = shapely.contains_xy(hard, q[:, 0], q[:, 1]) & np.array([v[0] in ('shrub1', 'hedge1') for v in N]); print('포장 위의 덤불 뺌', int(k.sum())); N = [v for v, w in zip(N, k) if not w]
    q = np.array([v[1:] for v in N]); nt = np.array([SN.index(v[0]) for v in N]); lz = np.array([v[0] in LOW for v in N]); zz = gridz.hz(q[:, 0], q[:, 1]); th = terrain.height(q[:, 0], q[:, 1]) + .13; zz = np.where((np.abs(zz - th) < 1.) & (q[:, 4] == 0), zz, th) - np.where(lz, .02, .10) + q[:, 4]; oz = cKDTree(P[keep & np.array([SN[i] not in LOW for i in t]), :2]); dq = oz.query(q[:, :2])[0]; k = lz | (dq > 2.4); N = [v for v, w in zip(N, k) if w]; q, nt, lz, zz = q[k], nt[k], lz[k], zz[k]; print('정원·광장에 심은 것', dict(__import__('collections').Counter(v[0] for v in N)))
    np.savez(f'{CACHE}/plants.npz', t=np.r_[t[keep], nt], p=np.r_[P[keep], np.c_[q[:, :2], zz]], s=np.r_[s[keep], q[:, 2]], a=np.r_[a[keep], q[:, 3]]); print('길을 막던 나무: 옮김', mv, '뺌', rm, '종류 바꿈', sw, '남은 수', int(keep.sum()))
if __name__ == '__main__':
    if sys.argv[1:] != ['clear']: main()
    clear()
