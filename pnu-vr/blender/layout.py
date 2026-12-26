"""캠퍼스 바닥을 재질별 2D 구획으로 분할한다 (실측 도로/보도/녹지/건물)."""
from common import *
from terrain import road_width, usable, height, under
import pickle, stad as ST
CAMPUS = None
def campus():
    global CAMPUS
    if CAMPUS is None: CAMPUS = max((g for g, p in load('land_use') if p.get('class') == 'university'), key=lambda g: g.area)
    return CAMPUS
def fillet(g, r): return g.buffer(r, join_style=1, quad_segs=4).buffer(-2 * r, join_style=1, quad_segs=4).buffer(r, join_style=1, quad_segs=4)
def close(g, r): return g.buffer(r, quad_segs=4).buffer(-r, quad_segs=4)
def clean(g, tol=.06): return shapely.make_valid(g.simplify(tol)).buffer(0)
CAR = ('service', 'residential', 'unclassified', 'tertiary', 'secondary', 'primary', 'trunk', 'living_street', 'track')
RW, RL, RD = 3.3, 26., 3.9                                    # 지하차도: 안쪽 폭의 반, 경사로 길이, 입구 깊이
def ramps(tun, car, cross=()):
    """지하로 들어가는 찻길 입구마다 (입구에서 바깥쪽으로 1 m 간격 점들)"""
    out = []
    for P in {tuple(np.round(c[:2], 1)) for g in tun for c in (g.coords[0], g.coords[-1])}:
        cur = np.array(P); pts = [cur]; used = set(); d0 = None; n = 0.
        while n < RL + 1:
            c = []
            for i, g in enumerate(car):
                q = np.array(g.coords)[:, :2]
                for r in (q, q[::-1]):
                    if i not in used and np.hypot(*(r[0] - cur)) < .7: d = r[1] - r[0]; d = d / np.hypot(*d); c.append((0. if d0 is None else -float(d @ d0), i, r))
            if not c: break
            _, i, r = min(c, key=lambda v: v[0]); used.add(i); pts += list(r[1:]); d0 = r[-1] - r[-2]; d0 = d0 / np.hypot(*d0); cur = r[-1]; n += LineString(r).length
        if n > 14:                                             # 횡단보도 앞에서 끝난다
            l = LineString(pts); k = int(min(RL, l.length - 1., *[max(20., l.project(Point(q.coords[0])) - 3.4) for g, w in cross for q in [g.intersection(l)] if q.geom_type == 'Point'])); out.append(np.array([l.interpolate(s).coords[0][:2] for s in range(k + 1)]))
    return out
def simp(g):
    """계단 선: 잔굴곡을 펴고 2.2 m 보다 짧은 토막을 없앤다(꺾이는 곳마다 참이 하나씩 생긴다)"""
    c = [np.array(q[:2]) for q in g.simplify(.4).coords]
    while len(c) > 2:
        l = [np.hypot(*(b - a)) for a, b in zip(c[:-1], c[1:])]; i = int(np.argmin(l))
        if l[i] >= 2.2: break
        c.pop(1 if i == 0 else len(c) - 2 if i == len(l) - 1 else i if l[i - 1] < l[i + 1] else i + 1)
    return LineString(c)
def build():
    C = campus(); D = C.buffer(48).intersection(box(X0 + 8, Y0 + 8, X1 - 8, Y1 - 8))   # 상세 구역
    segs = [(g, p) for g, p in load('segment') if usable(p) and g.intersects(D)]
    bl = [(g, p) for g, p in load('building') if g.intersects(D)]
    from btable import B as BT
    def cut(i, g):                                                  # 바닥을 도려낼 윤곽: 동네 건물은 facade.town 의 벽 윤곽에서 30 cm 안쪽(벽 밑에 틈이 안 생기게), 안 그리는 작은 건물은 도려내지 않는다
        return g.buffer(.02) if i in BT else Polygon() if g.area < 25 else max(polys(g), key=lambda q: q.area).simplify(.5).buffer(-.3, join_style=2)
    B = unary_union([cut(i, g) for i, (g, p) in enumerate(load('building')) if g.intersects(D)])
    road, walk, path, steps, cross, bridge, tun = [], [], [], [], [], [], []
    for g, p in segs:
        f = flags(p); w = road_width(p)
        if 'is_bridge' in f: bridge.append((g, p, w)); continue
        if under(g, p): tun.append(g); continue                 # 지하차도는 땅 위에 그리지 않는다
        if p['class'] == 'steps': q = simp(g); steps.append((q, 2.4 if len(q.coords) > 4 else w)); continue          # 지그재그 계단은 좁게
        if p.get('subclass') == 'crosswalk': cross.append((g, w)); continue
        (road if p['class'] in CAR else path if p['class'] == 'path' else walk).append(g.buffer(w / 2, cap_style=1 if p['class'] in CAR else 3, join_style=1, quad_segs=5))
    infra = load('infrastructure')
    park = [g for g, p in infra if p.get('class') in ('parking', 'motorcycle_parking') and g.geom_type != 'Point' and g.intersects(D)]
    slots = [g for g, p in infra if p.get('class') == 'parking_space' and g.geom_type == 'Polygon' and g.intersects(D)]
    R = clean(fillet(unary_union(road + [g.buffer(.4) for g in park]), 2.2))
    lu = load('land_use'); ld = load('land')
    pitch = [(g, p) for g, p in lu if p.get('class') in ('pitch',) and g.intersects(D)]
    P = unary_union([g for g, _ in pitch]) if pitch else Polygon()
    stad = unary_union([g for g, p in lu if p.get('class') == 'stadium' and g.intersects(D)])
    plaza = unary_union([g for g, p in lu if p.get('class') == 'pedestrian' and g.intersects(D)])
    big = next((g for g, _ in pitch if g.area > 10000 and stad.intersects(g)), None); SF = None; inn = trk = spav = sgr = Polygon()          # 대운동장: 잔디 도형 = 트랙 바깥선
    if big is not None: SF = ST.frame(big); inn, trk, spav, sgr = ST.regions(SF, stad); pitch = [(inn if g is big else g, p) for g, p in pitch]; P = unary_union([g for g, _ in pitch])
    wall = unary_union([g for i, (g, p) in enumerate(load('building')) if i in BT]).buffer(1.6, join_style=2); R = clean(R.difference(R.intersection(wall).buffer(-.3).buffer(.3, join_style=2)).buffer(-.4).buffer(.4, join_style=2))          # 찻길이 건물 벽에 바로 붙은 곳: 벽을 따라 보도 한 줄
    S = unary_union([g.buffer(w / 2, cap_style=2) for g, w in steps])
    W = clean(close(unary_union(walk + [plaza]), .8))
    PT = clean(unary_union(path))
    grass = unary_union([g for g, p in lu if p.get('class') in ('garden', 'grass', 'meadow') and g.intersects(D)] + [g for g, p in ld if p.get('class') == 'grassland' and g.intersects(D)] or [Polygon()])
    parkg = unary_union([g for g, p in lu if p.get('class') == 'park' and name(p) != '넉넉한터' and g.intersects(D)] or [Polygon()])
    forest = unary_union([g for g, p in ld if p.get('class') in ('forest', 'scrub', 'wood') and g.intersects(D)] or [Polygon()])
    water = unary_union([g for g, p in load('water') if p.get('class') in ('pond', 'canal') and g.intersects(D)] or [Polygon()])
    stream = unary_union([g for g, p in load('water') if p.get('class') == 'stream' and g.intersects(D)] or [Polygon()])
    A = D.difference(B); out = {}; car = [g for g, p in segs if p['class'] in CAR and not under(g, p) and 'is_bridge' not in flags(p)]; rp = ramps(tun, car, cross)
    def take(nm, g):
        nonlocal A
        g = clean(g.intersection(A), .03); g = unary_union([q for q in polys(g) if q.area > .25])
        out[nm] = g; A = A.difference(g)
    take('steps', S)
    take('ramp', unary_union([LineString(r).buffer(RW + .35, cap_style=2, join_style=2) for r in rp] or [Polygon()]))
    take('pitch', P.difference(B))
    take('road', R)
    take('water', water)
    take('walk', W)
    take('track', trk if SF else stad)
    take('path', PT)
    # 건물 둘레 4 m 는 보도블록 마당, 나머지는 녹지/숲
    apron = unary_union([g for g, p in bl if g.intersects(C)]).buffer(4.2, join_style=2).buffer(1.5).buffer(-1.5)
    G = grass.union(parkg)
    take('forest', forest.difference(apron.buffer(-2.5)).difference(grass.buffer(-.1)).difference(stad if SF else Polygon()))
    take('grass', G.difference(apron.buffer(-3.0)).difference(spav).union(sgr))
    take('apron', apron.intersection(C).union(spav))
    rest = A
    # 도로와 도로 사이 좁은 자투리는 포장, 넓은 곳은 잔디/숲
    core = rest.buffer(-2.2).buffer(2.4).intersection(rest)
    inC = core.intersection(C); outC = core.difference(C)
    take('grass2', inC)
    take('block', outC)                    # 캠퍼스 밖 도시 블록(콘크리트 마당)
    take('pave', A)
    info = dict(D=D, C=C, regions=out, cross=cross, bridge=bridge, steps=steps, slots=slots, pitch=pitch, stream=stream, park=park, tun=tun, ramps=rp,
                segs=[(g, p['class'], p.get('subclass'), road_width(p), sorted(flags(p)), name(p)) for g, p in segs if not under(g, p)], stad=stad, stadf=SF)
    pickle.dump(info, open(f'{CACHE}/layout.pkl', 'wb')); return info
def get(): return pickle.load(open(f'{CACHE}/layout.pkl', 'rb'))
COL = dict(steps='#c0f', ramp='#222', pitch='#3a7', road='#555', water='#38f', walk='#c9b48a', track='#b54', path='#a86', forest='#274', grass='#7b5', apron='#cbb', grass2='#9c6', block='#ddd', pave='#bba')
if __name__ == '__main__':
    import time; t = time.time(); L = build(); print(round(time.time() - t, 1), 's', {k: (len(polys(v)), round(v.area)) for k, v in L['regions'].items()})
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from matplotlib.path import Path; from matplotlib.patches import PathPatch
    fig = plt.figure(figsize=(15, 13.4), dpi=100); ax = fig.add_axes([0, 0, 1, 1])
    for k, v in L['regions'].items():
        for q in polys(v):
            vs, cs = [], []
            for r in [q.exterior, *q.interiors]: c = list(r.coords); vs += c; cs += [1] + [2] * (len(c) - 2) + [79]
            ax.add_patch(PathPatch(Path(vs, cs), fc=COL[k], ec='k', lw=.15))
    ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1); fig.savefig(f'{OUT}/layout.png')
