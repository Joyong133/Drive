"""빈 시가지 채우기: 자료에 건물이 빠진 동네 구획을 필지로 나눠 건물 윤곽을 만든다(추정). 출력 data/infill.json [{c: [[x,y]..], n: 층수}]"""
from common import *
import layout, cv2
from shapely.prepared import prep
from scipy.ndimage import gaussian_filter
RW = dict(motorway=26, trunk=28, primary=24, secondary=15, tertiary=11, residential=6.5, living_street=6, unclassified=7, service=5, pedestrian=6, unknown=6, track=4)
def feats(n): return [(shapely.transform(shape(f['geometry']), lambda c: np.stack(ll2xy(c[:, 0], c[:, 1]), 1)), f['properties']) for f in json.load(open(f'{DATA}/far_{n}.geojson'))['features']]
def main(R=1300.):
    if os.path.exists(f'{DATA}/infill.json'): os.remove(f'{DATA}/infill.json')
    RG = layout.build()['regions']                         # 채우기 전 구획: 길·보도·녹지는 비워 둔다
    r = np.random.RandomState(17); C = layout.campus(); D = C.buffer(48).intersection(box(X0 + 8, Y0 + 8, X1 - 8, Y1 - 8)); Z = C.buffer(R); BL = [(shapely.make_valid(g).buffer(0), p) for g, p in feats('building') if g.intersects(Z)]; SG = [(g, p) for g, p in feats('segment') if g.intersects(Z)]
    n = 420; S = 10.; cov = np.zeros((n, n), 'u1'); [cv2.fillPoly(cov, [np.round((np.array(q.exterior.coords)[:, :2] + n * S / 2) / S).astype(np.int32)], 1) for g, _ in BL for q in polys(g)]; cv = gaussian_filter(cov.astype('f4'), 6); urb = lambda x, y: cv[np.clip(((y + n * S / 2) / S).astype(int), 0, n - 1), np.clip(((x + n * S / 2) / S).astype(int), 0, n - 1)] > .14
    roads = [g.buffer(RW[p['class']] / 2 + (2.4 if RW[p['class']] >= 6.5 else 1.1), cap_style=2) for g, p in SG if p.get('subtype') == 'road' and p.get('class') in RW and 'is_tunnel' not in json.dumps(p.get('road_flags') or '')] + [g.buffer(9) for g, p in SG if p.get('subtype') == 'rail' and 'is_tunnel' not in json.dumps(p.get('rail_flags') or '')]
    bad = [g for g, p in feats('land_use') if p.get('class') in ('school', 'university', 'park', 'pitch', 'playground', 'grass', 'meadow', 'garden', 'construction', 'stadium', 'hospital', 'driving_range', 'farmland', 'plaza', 'pedestrian') and g.geom_type.endswith('Polygon')] + [g for g, p in feats('land') if p.get('class') in ('forest', 'wood', 'scrub', 'grassland') and g.geom_type.endswith('Polygon')] + [g.buffer(8) for g, p in feats('water')] + [g.buffer(1) for g, p in load('infrastructure') if p.get('class') in ('parking', 'motorcycle_parking') and g.geom_type != 'Point']
    bad += [RG[k].buffer(.4) for k in ('road', 'walk', 'path', 'steps', 'pitch', 'grass', 'forest', 'water')]
    apt = [g.buffer(27) for g, p in BL if p.get('class') == 'apartments' or ('파트' in (name(p) or '')) or (p.get('num_floors') or 0) > 9]; free = Z.difference(C.buffer(5)).difference(unary_union(roads)).difference(unary_union([shapely.make_valid(g) for g in bad])).difference(unary_union(apt)); BU = unary_union([g for g, _ in BL]); out = []; own = 0
    for bl in polys(free):
        if bl.area < 130 or bl.area > 70000: continue
        rr = np.array(bl.minimum_rotated_rectangle.exterior.coords); e = np.diff(rr, axis=0); k = np.argmax(np.hypot(*e.T)); u = e[k] / np.hypot(*e[k]); v = np.array([-u[1], u[0]]); q = np.array(bl.exterior.coords)[:, :2]; a, b = q @ u, q @ v; near = D.buffer(60).intersects(bl); ok = prep(bl.difference(BU.intersection(bl.envelope.buffer(5)).buffer(1.1)).buffer(.05)); W_, H_ = np.ptp(a), np.ptp(b); nu, nv = max(1, round(W_ / 13.5)), max(1, round(H_ / 14.5)); du, dv = W_ / nu, H_ / nv
        for i in range(nu):
            for j in range(nv):
                s0, s1, t0, t1 = a.min() + i * du, a.min() + (i + 1) * du, b.min() + j * dv, b.min() + (j + 1) * dv; m0 = u * (s0 + s1) / 2 + v * (t0 + t1) / 2
                if not urb(*m0) or r.rand() < .05: continue
                g = r.uniform(.5, 1.0); s0 += g; s1 -= g; t0 += g + (1.6 if j % 2 == 0 and j and nv > 2 else 0); t1 -= g + (1.6 if j % 2 and j < nv - 1 and nv > 2 else 0); s0 += 1.7 if i % 5 == 0 and i and nu > 6 else 0; s1 -= 1.7 if i % 5 == 4 and i < nu - 1 and nu > 6 else 0; ds, dt = s1 - s0, t1 - t0; T = [(s0, s1, t0, t1), (s0, s1, t0, t1 - dt * .3), (s0, s1, t0 + dt * .3, t1), (s0 + ds * .3, s1, t0, t1), (s0, s1 - ds * .3, t0, t1), (s0, s0 + ds * .5, t0, t1), (s1 - ds * .5, s1, t0, t1), (s0, s1, t0, t0 + dt * .5), (s0, s1, t1 - dt * .5, t1), (s0 + ds * .3, s1, t0 + dt * .3, t1), (s0, s1 - ds * .3, t0, t1 - dt * .3), (s0 + ds * .3, s1, t0, t1 - dt * .3), (s0, s1 - ds * .3, t0 + dt * .3, t1)]
                for x in T:
                    P = Polygon([u * x[0] + v * x[2], u * x[1] + v * x[2], u * x[1] + v * x[3], u * x[0] + v * x[3]])
                    if P.area > 42 and ok.contains(P):
                        c = np.array(P.exterior.coords)[:-1]; c = c if shapely.is_ccw(shapely.linearrings(np.r_[c, c[:1]])) else c[::-1]; A = P.area; nf = int(r.choice([2, 3, 4, 5], p=[.15, .3, .35, .2]) if A < 110 else r.choice([3, 4, 5, 6, 8], p=[.2, .3, .28, .14, .08])); out.append(dict(c=c.round(3).tolist(), n=nf)); own += D.intersects(P); break
    json.dump(out, open(f'{DATA}/infill.json', 'w')); print('채운 건물', len(out), '상세 구역 안', own)
def wild(L):
    """캠퍼스 밖 '도시 블록' 가운데 동네 건물에서 떨어진 땅: 숲에 이어지면 숲, 아니면 풀밭(자료에는 비어 있는 곳이라 추정). L['regions'] 를 고치고 L['wild'] = (숲, 풀밭) 을 남긴다"""
    if 'wild' in L: return L['wild']
    R, D, C = L['regions'], L['D'], L['C']; T = unary_union([shapely.make_valid(g).buffer(0) for g, _ in list(load('building')) + list(infill()) if g.intersects(D.buffer(20)) and not C.contains(g.centroid)])
    F = R['block'].difference(T.buffer(9., join_style=2)); F = [p for p in polys(F.buffer(-1.2, join_style=2).buffer(1.25, join_style=2).intersection(R['block'])) if p.area > 30]; N = R['forest'].buffer(6.)
    a = unary_union([p for p in F if p.intersects(N)] or [Polygon()]); b = unary_union([p for p in F if not p.intersects(N)] or [Polygon()])
    for k, g in (('forest', a), ('grass2', b)): R[k] = shapely.make_valid(unary_union([*polys(R[k]), *[q.buffer(.02, join_style=2) for q in polys(g)]])); R['block'] = shapely.make_valid(R['block'].difference(R[k]))
    L['wild'] = (a, b); return a, b
if __name__ == '__main__': main()
