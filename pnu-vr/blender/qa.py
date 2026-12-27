"""실내 구멍 찾기: 건물마다 껍데기(벽·바닥·천장·문·창)만 모아 놓고, 사람 눈높이 여러 곳에서 사방으로 광선을 쏜다.
첫 충돌이 벽의 뒷면이거나 아무것도 안 맞으면 틈이다. 사용: qa.py [건물번호...] -> 표, cache/holes.json"""
from common import *
import sys, pickle, collections
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
E = f'{WORK}/export'; KJ = json.load(open(f'{E}/kit.json')); IJ = json.load(open(f'{E}/int/int.json')); JJ = json.load(open(f'{E}/int/inter.json')); DAT = np.fromfile(f'{E}/int/inter.dat', '<f4').reshape(-1, 16); C_ = {}
OPEN = 1 << 20
def raw(f):
    b = open(f, 'rb').read(); n = int.from_bytes(b[:4], 'little'); h = json.loads(b[4:4 + n]); o = 4 + n; g = lambda k, d, w: np.frombuffer(b, d, count=h['arrays'][k][1] // 4, offset=o + h['arrays'][k][0]).reshape(-1, w); return g('pos', '<f4', 3), g('idx', '<i4', 3)[:, ::-1], np.round(g('col', '<f4', 4)[:, 1] * 255).astype(int)
def quad(x0, x1, z0, z1, y=0.): return np.array([[(x0, z0, -y), (x1, z0, -y), (x1, z1, -y)], [(x0, z0, -y), (x1, z1, -y), (x0, z1, -y)]], 'f4')     # 고도 축
def mod(g):
    """(삼각형 (n,3,3) 고도 축 앞면 반시계, 열린곳 표시)"""
    if g in C_: return C_[g]
    k, nm = g[0], g[2:]; f = f'{E}/kit/in_{nm}.bin' if k == 'i' else f'{E}/int/{k}_{nm}.bin'; T = np.zeros((0, 3, 3), 'f4'); O = np.zeros(0, bool)
    if os.path.exists(f):
        P, I, F = raw(f); 
        if k == 'm' and not nm.startswith('stair'): I = I[np.isin(F[I[:, 0]], (0, 2, 4))]
        T = P[I]; O = np.zeros(len(T), bool)
    if k == 'i':
        for h in KJ[nm]['holes']: T = np.concatenate([T, quad(h[0] - .32, h[1] + .32, h[2] - .32, h[3] + .32, y=.02)]); O = np.r_[O, True, True]
    C_[g] = (T, O); return C_[g]
def building(b):
    J = JJ[str(b.id)]; TT, OO, NM = [], [], []; names = []
    def put(T, O, nm): TT.append(T.reshape(-1, 3, 3)); OO.append(O); NM.append(np.full(len(O), len(names))); names.append(nm)
    def group(g, tag):
        T, O = mod(g[0])
        if not len(T): return
        for r in DAT[g[1]:g[1] + g[2]]: M = r[:12].reshape(3, 4); Q = T @ M[:, :3].T + M[:, 3]; Q = Q[:, ::-1] if np.linalg.det(M[:, :3]) < 0 else Q; put(Q, O, tag + g[0])
    for ks, R in J['floors'].items():
        k = int(ks); z = b.z0 + k * b.H; f = f"{E}/int/c_{b.id}_{R.get('mesh', 99)}.bin"
        if os.path.exists(f): P, I, F = raw(f); put((P + [0, z, 0])[I], np.zeros(len(I), bool), f'{k}:corr')
        for g in R['g']: group(g, f'{k}:')
        for r in R['rooms'] + R['halls']: [group(g, f'{k}:') for g in r['g']]
        for d in R['doors']: X = np.array(d[2:4]) * d[6] / 2; c = np.array(d[:2]); a, e = c - X, c + X; h = d[7]; q = [(a[0], z, -a[1]), (e[0], z, -e[1]), (e[0], z + h, -e[1]), (a[0], z + h, -a[1])]; put(np.array([[q[0], q[1], q[2]], [q[0], q[2], q[3]]], 'f4'), np.ones(2, bool), f'{k}:door')
        for e in [e for e in J['evs'] if k <= e['t']]: X = np.array(e['X']); c = np.array(e['O']) + X * 2 + np.array(e['Y']) * .08; X = X / np.hypot(*X) * .5; a, e_ = c - X, c + X; q = [(a[0], z, -a[1]), (e_[0], z, -e_[1]), (e_[0], z + 2.2, -e_[1]), (a[0], z + 2.2, -a[1])]; put(np.array([[q[0], q[1], q[2]], [q[0], q[2], q[3]]], 'f4'), np.ones(2, bool), f'{k}:ev')
    return np.concatenate(TT).astype('f4'), np.concatenate(OO), np.concatenate(NM), names, J
def origins(b, J):
    L = []
    for ks, R in J['floors'].items():
        k = int(ks); z = b.z0 + k * b.H + 1.55
        for wi, w in enumerate(b.wings):
            if not w.here(k): continue                         # 필로티 통로로 비운 층
            for x in w.bands:
                if x[0] == 'corr': L += [(*w.p(s, (x[1] + x[2]) / 2), z, f'corr') for s in np.arange(1.2, w.L - 1, 3.2)]
        for r in R['rooms']:
            m = r['m']; O, X, Y = np.array(r['O'][:2]), np.array(r['X']), np.array(r['Y'])
            if m.startswith(('stair', 'ev1')): continue
            D, W = IJ[m]['D'], IJ[m]['W']; L += [(*(O + X * W * (.5 if m.startswith('link') else .27) + Y * D * t), z, m) for t in ((.12, .5, .88) if m.startswith('link') else (.5,))]
        for h in R['halls']: J_ = IJ[h['m']]; O, X, Y = np.array(h['O'][:2]), np.array(h['X']), np.array(h['Y']); Pg = Polygon(h['q']).buffer(-.9); L += [(*(O + X * a + Y * c), h['O'][2] + 1.6, h['m']) for a in np.arange(3 if len(h['q']) == 4 else 1, J_['W'] - 1, 7. if len(h['q']) == 4 else 3.) for c in np.arange(2.5 if len(h['q']) == 4 else 1, J_['D'] - 1, 6. if len(h['q']) == 4 else 3.) if Pg.contains(Point(*(O + X * a + Y * c)))]
    return L
def run(b, nd=900):
    T, O, N, names, J = building(b); S = rs.EmbreeScene(); c0 = T.reshape(-1, 3).mean(0); TriangleMesh(S, (T - c0).astype('f4')); a = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = origins(b, J); i = np.arange(nd) + .5; ph = np.arccos(1 - 2 * i / nd); th = np.pi * (1 + 5 ** .5) * i; D = np.stack([np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)], 1).astype('f4'); out = []
    if not L: return [], 0
    P = np.array([(x, z, -y) for x, y, z, _ in L], 'f4') - c0; A = np.repeat(P, nd, 0).astype('f4'); B = np.tile(D, (len(P), 1)); 
    A = A.copy(); t0 = np.full(len(A), -1.); trav = np.zeros(len(A)); st = np.zeros(len(A), 'u1'); pr = np.full(len(A), -1); hd = np.full(len(A), 60.); act = np.arange(len(A)); S0 = A.copy()          # 뒷면은 엔진이 안 그리므로 뚫고 간다. 35 cm 안에 앞면이 받쳐 주면 틈이 아니다
    for it in range(8):
        h = S.run(A[act].copy(), B[act].copy(), output=1); q = h['primID'].astype(int); no = q < 0; q_ = np.where(no, 0, q); tf = np.where(no, 1e9, h['tfar']); back = ~no & ~O[q_] & ((a[q_] * B[act]).sum(1) > 0); d = trav[act] + tf; f0 = back & (t0[act] < 0); t0[act[f0]] = d[f0]; pr[act[f0]] = q_[f0]; hd[act[f0]] = d[f0]
        end = ~back; w = act[end]; late = (t0[w] >= 0) & (d[end] - t0[w] > .35); st[w[no[end] & (t0[w] < 0)]] = 1; st[w[late]] = 2; m = act[back]
        if not len(m): break
        A[m] += B[m] * (tf[back][:, None] + .002).astype('f4'); trav[m] = d[back] + .002; act = m
    st[act[t0[act] >= 0]] = np.maximum(st[act[t0[act] >= 0]], 2) if len(act) and back.all() else st[act[t0[act] >= 0]]
    for j in np.nonzero(st)[0]: o = L[j // nd]; hp = S0[j] + B[j] * hd[j] + c0; out.append((o[3], '없음' if st[j] == 1 else names[N[pr[j]]].split(':', 1)[1], [round(float(v), 2) for v in o[:3]], [round(float(hp[0]), 2), round(float(-hp[2]), 2), round(float(hp[1]), 2)]))
    return out, len(A)
if __name__ == '__main__':
    bs = pickle.load(open(f'{CACHE}/bld.pkl', 'rb')); only = [int(v) for v in sys.argv[1:]]; C = collections.Counter(); H = {}; tot = 0; per = {}
    for k, b in bs.items():
        if only and k not in only: continue
        o, n = run(b); tot += n; H[k] = o; per[k] = len(o) / max(n, 1)
        for a, h, *_ in o: C[a if not a[-1] in 'SL' else a[:-1], h.split('_')[0] if h[:2] in ('i:',) else h] += 1
    json.dump(H, open(f'{CACHE}/holes.json', 'w')); print('광선', tot, '틈', sum(C.values()), f'{sum(C.values()) / max(tot, 1):.4%}'); [print(v, *k) for k, v in C.most_common(45)]; print('건물별', [(k, bs[k].name, f'{v:.3%}') for k, v in sorted(per.items(), key=lambda q: -q[1])[:14]])
