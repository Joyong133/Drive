"""먼 풍경: 캠퍼스 밖 지형(실측 고도), 부산 시가지(실제 건물 윤곽), 금정산 숲.
출력 export/far/{g,b_XX}.bin, export/far_{near,wide}.png, export/tree/far.bin(먼 나무), cache/farplants.npz(경계 바로 밖 나무)"""
from common import *
import layout, terrain, gridz, triangle, cv2, trees, zlib
from meshlib import save
from plant import poisson, noise
from scipy.ndimage import grey_opening, gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
import matplotlib.tri as mt
O = f'{WORK}/export/far'; os.makedirs(O, exist_ok=True); R0 = 9000.; r = np.random.RandomState(11); SD = np.array([.6691, -.7431])      # 해 쪽(방위 138도) 수평 방향
def feats(n): return [(shapely.transform(shape(f['geometry']), lambda c: np.stack(ll2xy(c[:, 0], c[:, 1]), 1)), f['properties']) for f in json.load(open(f'{DATA}/far_{n}.geojson'))['features']]
def floors(g, p, A):
    if p.get('num_floors'): return float(p['num_floors'])
    if p.get('height'): return p['height'] / 2.9
    c = p.get('class'); q = np.random.RandomState(zlib.crc32(f'{int(g.centroid.x // 260)}_{int(g.centroid.y // 260)}'.encode()))
    if c == 'apartments': return (q.choice([13, 15, 15, 18, 20, 25, 29]) + r.randint(-1, 2)) if A > 230 else 5
    if c in ('school', 'university', 'public', 'hospital', 'office'): return 5
    if c in ('roof', 'garage', 'shed'): return 1
    if c == 'house': return 2
    if A < 60: return 2
    if A < 130: return r.choice([2, 3, 4, 4])
    if A < 260: return r.choice([4, 4, 5, 5, 6])
    if A < 700: return r.choice([4, 5, 6, 7, 9])
    return r.choice([3, 4, 6])
def main():
    L = layout.get(); D = L['D']; D = max(polys(D), key=lambda g: g.area); BL = feats('building'); BL = [(g, p) for g, p in BL if g.geom_type == 'Polygon' and g.area > 14 and abs(g.centroid.x) < 6000 and abs(g.centroid.y) < 6000] + infill(); SG = feats('segment'); WA = feats('water'); print('건물', len(BL), '길', len(SG))
    f, _, _ = terrain.dem_sampler(); S = 30.; gx = np.arange(-R0, R0 + 1, S); X, Y = np.meshgrid(gx, gx); Z = f(X, Y, 1); n = len(gx)
    cov = np.zeros((n * 3, n * 3), 'u1'); [cv2.fillPoly(cov, [np.round((np.array(g.exterior.coords)[:, :2] + R0) / 10).astype(np.int32)], 1) for g, _ in BL]; cov = gaussian_filter(cov.astype('f4'), 5)[1::3, 1::3]; urb = np.clip((cov - .02) / .06, 0, 1); ro = gaussian_filter(np.abs(Z - gaussian_filter(Z, 3)), 2); lo = gaussian_filter(grey_opening(Z, (7, 7)), 1.4); hi = gaussian_filter(Z, .7) - 7; flat = np.clip((90 - Z) / 40, 0, 1) * (np.hypot(X, Y) > 5500); u = gaussian_filter(np.maximum(urb, flat), 2); ZS = u * lo + (1 - u) * hi; natural = u < .35
    # 경계: 캠퍼스 바닥 높이를 이어받아 90 m 에 걸쳐 실측 지형으로
    e = np.array([D.exterior.interpolate(s).coords[0] for s in np.arange(0, D.length, 6.)])[:, :2]; inn = D.buffer(-1.6); inn = max(polys(inn), key=lambda g: g.area); eb = np.array([inn.exterior.interpolate(inn.exterior.project(Point(*q))).coords[0] for q in e])[:, :2]; ze = gridz.hz(eb[:, 0], eb[:, 1]); ok = ze > -900; T_ = cKDTree(e[ok]); zk = ze[ok]
    def H(x, y):
        x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); z = map_coordinates(ZS, [(y + R0) / S, (x + R0) / S], order=1, mode='nearest'); d, i = T_.query(np.c_[x, y], k=5); w = 1 / (d + .5) ** 2; q = (zk[i] * w).sum(1) / w.sum(1); k = np.clip(d[:, 0] / 95, 0, 1); k = k * k * (3 - 2 * k); return q * (1 - k) + z * k
    P = [np.c_[eb, H(eb[:, 0], eb[:, 1]) - .35]]; sl = max(polys(D.buffer(.8)), key=lambda g: g.area); o1 = np.array([sl.exterior.interpolate(s).coords[0] for s in np.arange(0, sl.length, 7.)])[:, :2]; P.append(np.c_[o1, H(o1[:, 0], o1[:, 1]) - .04]); shapely.prepare(D)
    for a, b, s in ((7, 120, 14), (120, 420, 30), (420, 1300, 62), (1300, 3600, 120), (3600, R0, 235)):
        m = min(R0, 560 + b + 60); q = np.arange(-m, m, s); q = np.stack(np.meshgrid(q, q), -1).reshape(-1, 2) + r.uniform(-.22, .22, (len(q) ** 2, 2)) * s; q = q[np.hypot(*q.T) < R0]; d = shapely.distance(D, shapely.points(q)); q = q[(d > a) & (d <= b)]; P.append(np.c_[q, H(q[:, 0], q[:, 1])])
    V = np.concatenate(P); k = len(eb); sg = np.c_[np.arange(k), (np.arange(k) + 1) % k]; c = inn.representative_point(); t = triangle.triangulate(dict(vertices=V[:, :2], segments=sg, holes=[[c.x, c.y]]), 'pc'); I = t['triangles']; U = t['vertices'][:, :2]; zz = np.r_[V[:, 2], H(U[len(V):, 0], U[len(V):, 1])] if len(U) > len(V) else V[:, 2]; V = np.c_[U, zz]
    a = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]); I = np.where((a[:, 2] < 0)[:, None], I[:, ::-1], I); a *= np.sign(a[:, 2:3]); N = np.zeros_like(V); [np.add.at(N, I[:, q], a) for q in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True); z0 = np.zeros((len(V), 2)); save(f'{O}/g.bin', dict(pos=V, nrm=N, uv=V[:, :2] / 1000, uv2=z0, col=np.ones((len(V), 4)), cus=np.zeros((len(V), 4)), idx=I)); TR = mt.Triangulation(V[:, 0], V[:, 1], I); IP = mt.LinearTriInterpolator(TR, V[:, 2]); hz = lambda x, y: np.ma.filled(IP(x, y), np.nan); print('지형', len(V), '점', len(I), '삼각형')
    # 건물
    own = D.buffer(-3); shapely.prepare(own); B = []
    for g, p in BL:
        if own.intersects(g): continue
        d = D.distance(g); A = g.area; nf = floors(g, p, A); B.append((g, p, d, A, nf))
    PV = [(.285, .125, .080), (.50, .43, .33), (.40, .40, .39), (.62, .61, .58), (.22, .22, .23), (.45, .33, .24), (.56, .52, .45), (.34, .20, .15)]; PA = [(.66, .64, .60), (.60, .60, .60), (.68, .63, .54), (.58, .62, .64)]; PR = [(.40, .40, .39), (.115, .215, .150), (.36, .35, .33), (.23, .17, .13), (.30, .30, .30), (.13, .19, .28), (.50, .50, .48)]
    M = [dict(pos=[], nrm=[], uv=[], col=[], idx=[], n=0) for _ in range(24)]; cnt = 0; painted = []
    def add(m, p, nr, uv, c, ix): m['pos'].append(p); m['nrm'].append(nr); m['uv'].append(uv); m['col'].append(np.tile(c, (len(p), 1))); m['idx'].append(np.array(ix) + m['n']); m['n'] += len(p)
    def prism(m, c, zb, zg, zt, cw, cr, kind):
        k = len(c)
        for i in range(k):
            a, b = c[i], c[(i + 1) % k]; w = np.hypot(*(b - a))
            if w < .3: continue
            q = (b - a) / w; add(m, np.array([[*a, zb], [*b, zb], [*b, zt], [*a, zt]]), np.tile([q[1], -q[0], 0], (4, 1)), np.array([[0, zb - zg], [w, zb - zg], [w, zt - zg], [0, zt - zg]]), (*np.sqrt(cw), kind / 4.), [(0, 1, 2), (0, 2, 3)])
        g = Polygon(c); tr = [np.array(t.exterior.coords)[:3, :2] for t in shapely.constrained_delaunay_triangles(g).geoms]
        for t in tr: t = t if shapely.is_ccw(shapely.linearrings(np.r_[t, t[:1]])) else t[::-1]; add(m, np.c_[t, np.full(3, zt)], np.tile([0, 0, 1.], (3, 1)), t * .1, (*np.sqrt(cr), .75), [(0, 1, 2)])
    for g, p, d, A, nf in B:
        ap = p.get('class') == 'apartments' and nf > 7; far = d > 750; h = nf * 2.9 + 1.0; cr = PR[r.randint(len(PR))] if not ap else PR[(0, 4, 6)[r.randint(3)]]; painted.append((g, h, cr)); q = g.centroid
        if (d > 750 and nf < 5 and A < 260) or (d > 1500 and nf < 8 and A < 900) or (d > 3200 and nf < 13): continue
        s = g.simplify(.7 if not far else 2.5); c = np.array((s if s.geom_type == 'Polygon' and len(s.exterior.coords) <= (11 if not far else 6) else g.minimum_rotated_rectangle).exterior.coords)[:-1, :2]; c = c if shapely.is_ccw(shapely.linearrings(np.r_[c, c[:1]])) else c[::-1]; zc = hz(c[:, 0], c[:, 1])
        if np.isnan(zc).any(): continue
        kind = 1 if ap else 2 if nf > 6 and r.rand() < .55 else 0; cw = PA[zlib.crc32(f'{int(q.x // 260)}_{int(q.y // 260)}'.encode()) % len(PA)] if ap else PV[r.randint(len(PV))] if kind == 0 else (.30, .33, .36); m = M[int((np.arctan2(q.y, q.x) + np.pi) / (2 * np.pi) * 12) % 12 + (12 if d > 750 else 0)]; zg = zc.max(); prism(m, c, zc.min() - 1.5, zg, zg + h, cw, cr, kind); cnt += 1
        if nf > 9 and A > 150:                                      # 옥탑
            rr = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4, :2]; ce = rr.mean(0); rr = ce + (rr - ce) * (.22 if A > 500 else .35); rr = rr if shapely.is_ccw(shapely.linearrings(np.r_[rr, rr[:1]])) else rr[::-1]; prism(m, rr, zg + h - .1, zg + h, zg + h + 5.2, cw, cr, 3)
    tris = 0
    for i, m in enumerate(M):
        if not m['n']: continue
        d = {k: np.concatenate(m[k]) for k in ('pos', 'nrm', 'uv', 'col', 'idx')}; d['uv2'] = np.zeros((len(d['pos']), 2)); d['cus'] = np.zeros((len(d['pos']), 4)); save(f'{O}/b_{i:02d}.bin', d); tris += len(d['idx'])
    print('먼 건물', cnt, '/', len(B), '삼각형', tris)
    # 시가지 마스크(4 m 격자): 건물에서 26 m 안. 사이 틈은 메우고, 건물 없는 비탈은 숲으로
    c4 = np.ones((2048, 2048), 'u1'); [cv2.fillPoly(c4, [np.round((np.array(g.exterior.coords)[:, :2] + 4096) / 4).astype(np.int32)], 0) for g, _ in BL]; el = lambda k: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    c4 = (cv2.distanceTransform(c4, cv2.DIST_L2, 5) * 4 < 26).astype('u1'); c4 = gaussian_filter(cv2.morphologyEx(c4, cv2.MORPH_CLOSE, el(17)).astype('f4'), 2.2); city = lambda x, y: map_coordinates(c4, [(y + 4096) / 4, (x + 4096) / 4], order=1, mode='constant', cval=1.)
    # 항공 그림
    for nm, half, N_ in (('edge', 1024., 2048), ('near', 4096., 2048), ('wide', 9216., 1024)):
        m = 2 * half / N_; gg = (np.arange(N_) + .5) * m - half; XX, YY = np.meshgrid(gg, gg[::-1]); nat = map_coordinates(gaussian_filter((~natural).astype('f4'), .8), [(YY + R0) / S, (XX + R0) / S], order=1, mode='nearest'); nat = np.minimum(nat, city(XX, YY)); nn = lambda s: gaussian_filter(r.normal(0, 1, (N_, N_)).astype('f4'), s) * s * 3.55; j = nn(1.1) * .55 + nn(3.) * .35 + nn(14.) * .4 + nn(50.) * .5; nat = nat + j * .10; fo = np.stack([.046 * (1 + .34 * j), .076 * (1 + .30 * j), .024 * (1 + .26 * j)], -1); gr = np.array([.175, .170, .162]) * (1 + .12 * j[..., None]); k = np.clip((nat - .42) / .16, 0, 1)[..., None]; im = np.clip(fo * (1 - k) + gr * k, .004, 1).astype('f4'); px = lambda c: np.round((np.array(c)[:, :2] - [-half, half]) * [1 / m, -1 / m] * 16 - 8).astype(np.int32)
        pk = np.clip((nn(9.) - 1.1) * 3, 0, 1)[..., None] * k; im = im * (1 - pk * .8) + np.array([.075, .12, .04], 'f4') * pk * .8
        for g, p in WA:
            for q in polys(g):
                if q.area > 200: cv2.fillPoly(im, [px(q.exterior.coords)], (.030, .052, .055), shift=4)
        W_ = dict(motorway=26, trunk=26, primary=22, secondary=14, tertiary=10, residential=6, living_street=6, unclassified=7, service=4)
        for g, p in SG:
            w = W_.get(p.get('class')) if 'is_tunnel' not in json.dumps(p.get('road_flags') or '') else None
            if w is None or (nm == 'wide' and w < 10): continue
            for q in lines(g): cv2.polylines(im, [px(q.coords)], False, (.072, .074, .080), max(1, int(round(w / m))), cv2.LINE_AA, 4)
        if nm != 'wide':
            sh = np.zeros((N_, N_), 'u1')
            for g, h, _ in painted: c = np.array(g.exterior.coords)[:, :2]; q = Polygon(np.r_[c, c - SD * h * .92]) if False else shapely.convex_hull(shapely.multipoints(np.r_[c, c - SD * h * .92])); q.geom_type == 'Polygon' and cv2.fillPoly(sh, [px(q.exterior.coords)], 1, shift=4)
            im *= (1 - .62 * cv2.GaussianBlur(sh.astype('f4'), (0, 0), .6))[..., None]
        for g, h, cr in painted: cv2.fillPoly(im, [px(g.exterior.coords)], tuple(float(v) for v in np.array(cr) * (.75 + .45 * r.rand())), shift=4) if nm != 'wide' or g.area > 250 else None
        cv2.imwrite(f'{WORK}/export/far_{nm}.png', (np.sqrt(np.clip(im, 0, 1)) * 255 + .5).astype('u1')[..., ::-1])
    # 나무: 경계에서 75 m 까지는 진짜 나무 목록에, 그 밖은 판 나무로
    fg = lambda q: (city(q[:, 0], q[:, 1]) < .3) | (map_coordinates(natural.astype('f4'), [(q[:, 1] + R0) / S, (q[:, 0] + R0) / S], order=1) > .55); BU = shapely.union_all([g.buffer(4) for g, *_ in B if D.distance(g) < 900]); shapely.prepare(BU); RD = shapely.union_all([g.buffer(W_.get(p.get('class'), 3) / 2 + 2) for g, p in SG if g.distance(D) < 900]); shapely.prepare(RD); names = ['pine1', 'pine2', 'zelkova2', 'zelkova1', 'cherry1', 'cedar1']; pr = np.cumsum([.27, .27, .18, .14, .08, .06])
    def grow(a, b, s, k0, k1):
        P = poisson(D.buffer(b).difference(D.buffer(a)), s, r); P = P[fg(P)]; q = shapely.points(P); P = P[~shapely.intersects(BU, q) & ~shapely.intersects(RD, q)]; t = np.array([trees.SN.index(names[min(5, int(np.searchsorted(pr, v)))]) for v in r.rand(len(P))], int); z = hz(P[:, 0], P[:, 1]); ok = ~np.isnan(z); return t[ok], np.c_[P, z - .15][ok], r.uniform(k0, k1, ok.sum()), r.uniform(0, 6.283, ok.sum())
    t, P, s, a = grow(1.5, 75, 8.2, .85, 1.25); np.savez(f'{CACHE}/farplants.npz', t=t, p=P, s=s, a=a); A_ = [grow(75, 230, 11., 1., 1.45), grow(230, 700, 19., 1.35, 2.0)]; J = json.load(open(f'{WORK}/export/tree/tree.json')); Wd = np.array([J['info'][k]['W'] for k in trees.SN]); t2, P2, s2 = [np.concatenate([q[i] for q in A_]) for i in range(3)]; z = np.zeros(len(t2)); rn = r.rand(len(t2)) * .98 + .01; S_ = ((np.arctan2(P2[:, 1], P2[:, 0]) + np.pi) / (2 * np.pi) * 10).astype(int) % 10; o = np.argsort(S_, kind='stable')
    F = np.stack([s2, z, z, P2[:, 0], z, s2, z, P2[:, 2], z, z, s2, -P2[:, 1], z + 1, z + 1, z + 1, z + 1, .92 + z, .86 + z, Wd[t2] * s2, t2 + rn], 1).astype('<f4')[o]; F.tofile(f'{WORK}/export/tree/far.bin'); json.dump([int((S_ == i).sum()) for i in range(10)], open(f'{WORK}/export/tree/far.json', 'w')); print('경계 나무', len(t), '먼 나무', len(t2))
if __name__ == '__main__': import time; q = time.time(); main(); print(round(time.time() - q, 1), 's')
