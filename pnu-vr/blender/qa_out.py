"""야외 구멍 찾기: 걸어 다닐 수 있는 자리 여러 곳에서 아래쪽으로 광선을 쏜다. 앱처럼 뒷면은 통과시켜, 땅 밑으로 새거나 아무것도 안 맞으면 틈이다.
사용: qa_out.py [자리 수] [자리마다 광선 수] [씨앗] [하늘|벽] -> 틈이 몰린 자리 목록. '벽': 벽에 뚫린 틈(건물 안으로 들어가 벽 뒷면을 보는 광선)"""
from common import *
import sys, glob, collections, pickle, layout, gridz, infill as INF
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
E = f'{WORK}/export'
def raw(f):
    b = open(f, 'rb').read(); n = int.from_bytes(b[:4], 'little'); h = json.loads(b[4:4 + n]); o = 4 + n; g = lambda k, d, w: np.frombuffer(b, d, count=h['arrays'][k][1] // 4, offset=o + h['arrays'][k][0]).reshape(-1, w); return g('pos', '<f4', 3), g('idx', '<i4', 3)[:, ::-1]
def main(n=6000, m=100, seed=1):
    r = np.random.RandomState(seed); T, G, nm = [], [], []
    for pat in ('ground/g_*', 'ground/p_*', 'ground/b_*', 'fac/s_*', 'fac/l_*', 'fac/tl_*', 'fac/ts_*', 'far/*'):
        for f in sorted(glob.glob(f'{E}/{pat}.bin')):
            try: P, I = raw(f)
            except Exception: continue
            T.append(P[I]); G.append(np.full(len(I), len(nm))); nm.append(os.path.basename(f)[:-4])
    T = np.concatenate(T).astype('f4'); G = np.concatenate(G); Ng = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); s = rs.EmbreeScene(); TriangleMesh(s, T.copy())
    L = layout.get(); INF.wild(L); B = unary_union([g for g, p in load('building') if g.intersects(L['D'])] + [b.gpoly for b in pickle.load(open(f'{CACHE}/bld.pkl', 'rb')).values()]).buffer(.6); shapely.prepare(B); D = L['D'].buffer(-6); shapely.prepare(D); W = L['regions']['water'].buffer(1.); shapely.prepare(W)
    P = np.stack([r.uniform(X0, X1, n * 6), r.uniform(Y0, Y1, n * 6)], 1); P = P[shapely.contains_xy(D, *P.T) & ~shapely.contains_xy(B, *P.T) & ~shapely.contains_xy(W, *P.T)][:n]; z = gridz.hz(*P.T) + 1.6; k = np.isfinite(z); P, z = P[k], z[k]; n = len(P)
    a = r.uniform(0, 2 * np.pi, (n, m)); wl = '벽' in sys.argv; e = np.radians(r.uniform(*((-50, 20) if wl else (2, 80)), (n, m))); d = np.stack([np.sin(a) * np.cos(e), -np.sin(e), -np.cos(a) * np.cos(e)], -1).reshape(-1, 3).astype('f4'); o = np.repeat(np.c_[P[:, 0], z, -P[:, 1]], m, 0).astype('f4'); t = np.zeros(len(o), 'f4'); live = np.arange(len(o)); hit = np.full(len(o), -1)
    FW = np.array([q[:2] in ('l_', 'tl') for q in nm])[G]; inw = np.full(len(o), -1); tin = np.zeros(len(o), 'f4')
    for it in range(12):                                            # 뒷면은 통과
        q = s.run(o[live] + d[live] * (t[live] + (1e-3 if it else 0.))[:, None], d[live], query='INTERSECT', output=True); pi = q['primID']; ok = pi >= 0; t[live] += np.where(ok, q['tfar'] + (1e-3 if it else 0.), 1e4); fr = ok & ((Ng[np.maximum(pi, 0)] * d[live]).sum(1) < 0); w = live[ok & ~fr & FW[np.maximum(pi, 0)]]; w = w[inw[w] < 0]; inw[w] = s.run(o[w] + d[w] * (t[w] - .01)[:, None], d[w], query='INTERSECT'); tin[w] = t[w]; hit[live[fr]] = pi[fr]; hit[live[~ok]] = -2; live = live[ok & ~fr]
        if not len(live): break
    if wl:
        bs = pickle.load(open(f'{CACHE}/bld.pkl', 'rb')); j = np.nonzero(inw >= 0)[0]; C = collections.defaultdict(list); print('광선', len(o), '벽 틈으로 들어감', len(j)); PB = {i: b.poly.buffer(-.05) for i, b in bs.items()}; [shapely.prepare(q) for q in PB.values()]
        for i in j:
            k = nm[G[inw[i]]]; u = np.arange(0, tin[i] + .02, .05); q = o[i] + d[i] * u[:, None]; P_ = PB.get(int(k[2:]) if k[:2] == 'l_' and k[2:].isdigit() else -1); w = np.nonzero(shapely.contains_xy(P_, q[:, 0], -q[:, 2]))[0] if P_ is not None else []; v = q[w[0]] if len(w) else q[-1]; C[k, round(v[0]), round(-v[2])].append((v[0], -v[2], v[1], *P[i // m], a[i // m, i % m]))
        for (k, x, y), v in sorted(C.items(), key=lambda q: -len(q[1]))[:40]: v = np.array(v); print(len(v), k, np.median(v[:, :3], 0).round(1).tolist(), '본 자리', v[0, 3:5].round(1).tolist(), '방위', round(np.degrees(v[0, 5]) % 360))
        return C
    X = o + d * np.minimum(t, 600.)[:, None]; h = gridz.hz(X[:, 0], -X[:, 2]); inD = shapely.contains_xy(D, X[:, 0], -X[:, 2]); bad = (hit == -2) & (o[:, 1] + d[:, 1] * 300 < 0) | (hit >= 0) & inD & (X[:, 1] < h - .6) | (hit == -1); stair = np.array([q[:2] in ('p_', 'b_') for q in nm])[G[np.maximum(hit, 0)]] & (hit >= 0); UN = L['regions']['ramp'].buffer(4.); shapely.prepare(UN); bad &= ~(stair & (X[:, 1] > h - 2.)) & ~shapely.contains_xy(UN, X[:, 0], -X[:, 2])       # 계단 옆벽과 지하차도는 원래 땅보다 낮다
    bad &= ~shapely.contains_xy(B, X[:, 0], -X[:, 2]) | (hit < 0)
    i = np.nonzero(bad)[0]; print('광선', len(o), '하늘이 비침', int((bad & (hit < 0)).sum()), '땅 밑 면이 보임', int((bad & (hit >= 0)).sum())); C = collections.defaultdict(list)
    for j in i:                                                     # 땅 밑으로 들어가는 자리
        u = np.linspace(0, min(t[j], 90.), 1800); q = o[j] + d[j] * u[:, None]; g = gridz.hz(q[:, 0], -q[:, 2]); w = np.nonzero(q[:, 1] < g - .04)[0]
        if len(w): v = q[w[0]]; C[(round(v[0] / 2) * 2, round(-v[2] / 2) * 2)].append((float(v[0]), float(-v[2]), float(v[1] - g[w[0]]), nm[G[hit[j]]] if hit[j] >= 0 else '하늘', float(u[w[0]]), float(o[j][0]), float(-o[j][2])))
    RG = L['regions']
    if '하늘' in sys.argv: C = {c: [q for q in v if q[3] == '하늘'] for c, v in C.items()}; C = {c: v for c, v in C.items() if v}
    for c, v in sorted(C.items(), key=lambda q: -len(q[1]))[:40]: p = shapely.Point(np.median([q[0] for q in v]), np.median([q[1] for q in v])); near = [k for k, g in RG.items() if g.distance(p) < .5]; v0 = min(v, key=lambda q: q[4]); print(len(v), (round(p.x, 1), round(p.y, 1)), near, collections.Counter(q[3] for q in v).most_common(2), '본 자리', round(v0[5], 1), round(v0[6], 1), '거리', round(v0[4], 1))
    return C
if __name__ == '__main__': main(*[int(v) for v in sys.argv[1:4] if v.isdigit()])
