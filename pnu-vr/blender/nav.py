"""걷기 데이터: 바깥 높이표(0.5 m), 벽·담·소품 충돌선, 나무 기둥, 실내 가구 막힘표, 지도 목록.
출력 export/nav/nav.json(머리말) + nav.bin(이어붙인 배열)"""
from common import *
import pickle, cv2, layout, ground, gridz, trees, halls
from bake_ext import readbin
O = f'{WORK}/export/nav'; os.makedirs(O, exist_ok=True); RES = .5; CELL = 4.; W, H = int((X1 - X0) / RES) + 1, int((Y1 - Y0) / RES) + 1
def heights(L):
    g = gridz.grid(); z, m, bz = g['z'], g['m'], g['bz']; h, w = z.shape
    def node(a, bad=-900):
        v = a > bad; s = np.zeros((h + 1, w + 1), 'f8'); c = np.zeros((h + 1, w + 1)); A = np.where(v, a, 0.)
        for i in (0, 1):
            for j in (0, 1): s[i:h + i, j:w + j] += A; c[i:h + i, j:w + j] += v
        return np.where(c > 0, s / np.maximum(c, 1), -999.)[::2, ::2]
    N = node(z); E = N < -900; n0 = E.mean()
    for _ in range(5):                                             # 건물 가장자리 안쪽으로 조금 번지게
        E = N < -900; V = np.where(E, 0, N); k = np.ones((3, 3), 'f8'); s = cv2.filter2D(V, -1, k, borderType=cv2.BORDER_CONSTANT); c = cv2.filter2D((~E).astype('f8'), -1, k, borderType=cv2.BORDER_CONSTANT); N = np.where(E & (c > .5), s / np.maximum(c, 1), N)
    B = node(bz); soft = np.isin(m, [IDXG[k] for k in ('grass', 'grass_dry', 'forest', 'dirt', 'turf')])[::2, ::2]; S = np.zeros((H, W), bool); S[:soft.shape[0], :soft.shape[1]] = soft
    wat = np.zeros((H, W), 'u1')
    for p in polys(L['regions']['water']): cv2.fillPoly(wat, [np.round((np.array(r.coords)[:, :2] - [X0, Y0]) / RES).astype(np.int32) for r in (p.exterior, *p.interiors)], 1)
    q = lambda a: np.where(a < -900, 0, np.clip(np.round(a * 100), 1, 32767)).astype('<u2'); r = q(N); r = np.where(wat > 0, 0, r).astype('<u2'); r |= (S.astype('<u2') << 15); print('높이표', r.shape, '빈칸', round(float(n0), 3), '->', round(float((N < -900).mean()), 3)); return r, q(B)
def slices(P, I, zs=(.35, .75, 1.15), grow=.035, simp=.05):
    """메시를 몇 높이에서 잘라 평면 윤곽(다각형)으로"""
    out = []; T = P[I]
    for z in zs:
        d = T[:, :, 2] - z; k = (d.min(1) < 0) & (d.max(1) > 0); t, d = T[k], d[k]
        for a, e in zip(t, d):
            q = []
            for i in range(3):
                j = (i + 1) % 3
                if e[i] * e[j] < 0: s = e[i] / (e[i] - e[j]); q.append(a[i, :2] + (a[j, :2] - a[i, :2]) * s)
            if len(q) == 2 and np.hypot(*(q[1] - q[0])) > 1e-4: out.append(LineString(q))
    return [p for p in polys(unary_union([l.buffer(grow, cap_style=3) for l in out])) if p.area > .001] if out else []
def shapes_of(P, I, zs=(.35, .75, 1.15)):
    """소품 하나 -> (선분들, 원들)"""
    S, C = [], []
    for p in slices(P, I, zs):
        h = p.convex_hull; r = h.minimum_rotated_rectangle; c = np.array(r.exterior.coords) if r.geom_type == 'Polygon' else None
        if c is None: continue
        a, b = np.hypot(*(c[1] - c[0])), np.hypot(*(c[2] - c[1]))
        if max(a, b) < .55: C.append((h.centroid.x, h.centroid.y, max(a, b) / 2)); continue
        g = h if h.area / max(p.area, 1e-6) < 1.6 or min(a, b) < .5 else Polygon(p.exterior); q = np.array(g.simplify(.06).exterior.coords); S += [(*q[i], *q[i + 1]) for i in range(len(q) - 1)]
    return S, C
def furniture(IJ):
    """방/큰 공간마다 0.1 m 막힘표: 허리 높이 윗면(책상·카운터)이나 1.45 m 를 지나는 것(책장·기둥)"""
    R = 10.; out = {}; blob = []; off = 0; pm = {}
    def tri(nm):
        if nm not in pm: f = f'{WORK}/export/int/{nm}.bin'; d = readbin(f) if os.path.exists(f) else None; pm[nm] = None if d is None else (d['pos'].astype(float), d['idx'].reshape(-1, 3))
        return pm[nm]
    for m, J in IJ.items():
        if m in ('ev1',) or m.startswith('stair') or m.startswith('link'): continue
        w, h = int(np.ceil(J['W'] * R)), int(np.ceil(J['D'] * R)); im = np.zeros((h, w), 'u1'); it = im.copy(); sets = []
        d = tri('m_' + m); sets += [(d[0], d[1], 0.)] if d else []
        for p in J.get('pl', []):
            d = tri('p_' + p[0])
            if d is None: continue
            a = np.radians(p[3]); c, s = np.cos(a) * p[5], np.sin(a) * p[5]; q = d[0]; sets.append((np.c_[p[1] + c * q[:, 0] - s * q[:, 1], p[2] + s * q[:, 0] + c * q[:, 1], p[4] + q[:, 2] * p[5]], d[1], p[4]))
        hf = J.get('hf') or []
        def fl(x, y):                                              # 무대/경사 객석 바닥 높이
            z = np.zeros(len(x)); done = z > 1
            for f in hf:
                a, c = min(f[1], f[3]), max(f[1], f[3]); q = ~done & (x >= f[0]) & (x <= f[2]) & (y >= a) & (y <= c)
                if len(f) == 5: v = np.full(len(x), f[4])
                elif f[4] == 'r': v = f[5] + (f[6] - f[5]) * (x - f[0]) / (f[2] - f[0])
                else: t = np.clip((y - f[1]) / (f[3] - f[1]), 0, .999); v = (np.floor(t * f[5]) + 1) * f[6]
                z = np.where(q, v, z); done |= q
            return z
        for P, I, z0 in sets:
            T = P[I]; z0 = max(z0, 0) if not hf else fl(T[:, :, 0].mean(1), T[:, :, 1].mean(1))[:, None]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1) + 1e-12; up = n[:, 2] / L; zm = T[:, :, 2] - z0; top = (np.abs(up) > .9) & (zm.min(1) > .58) & (zm.max(1) < 1.36); tall = (zm.min(1) < 1.45) & (zm.max(1) > 1.45)
            for t in T[top]: cv2.fillConvexPoly(it, np.round(t[:, :2] * R * 16 - 8).astype(np.int32), 1, shift=4)
            for t, e in zip(T[tall], (zm - 1.45)[tall]):
                q = [t[i, :2] + (t[(i + 1) % 3, :2] - t[i, :2]) * e[i] / (e[i] - e[(i + 1) % 3]) for i in range(3) if e[i] * e[(i + 1) % 3] < 0]
                if len(q) == 2: cv2.line(im, *[tuple(int(v) for v in np.clip(np.floor(x * R), -5, 5000)) for x in q], 1)
        im |= cv2.morphologyEx(it, cv2.MORPH_OPEN, np.ones((3, 3), 'u1'))      # 의자 등받이 같은 얇은 윗면은 뺌
        if 'pool' in J: x0, y0, x1, y1 = [int(v * R) for v in J['pool'][:4]]; im[y0:y1, x0:x1] = 1
        for x in J['doors']: a, b = x[0] - x[1] / 2, x[0] + x[1] / 2; im[:int(1.0 * R), max(0, int(a * R)):int(b * R) + 1] = 0     # 문 앞은 비움
        for x in J['opens']: a, b = x[0] - x[1] / 2, x[0] + x[1] / 2; im[:int(.8 * R), max(0, int(a * R)):int(b * R) + 1] = 0
        n, lab, st, _ = cv2.connectedComponentsWithStats(im, connectivity=8); [im.__setitem__(lab == i, 0) for i in range(1, n) if st[i, 4] < 6]; im[:2] = 0; im[-2:] = 0; im[:, :2] = 0; im[:, -2:] = 0
        b = np.packbits(im, axis=1, bitorder='little'); out[m] = [off, w, h, b.shape[1], round(float(im.mean()), 3)]; blob.append(b.tobytes()); off += b.size
    print('가구 막힘표', len(out), off, '바이트, 평균 막힘', round(float(np.mean([v[4] for v in out.values()])), 3)); return out, b''.join(blob)
def floorgrid(JJ):
    """층마다 4 m 칸 -> 닿는 충돌선 번호, 걸치는 공간 번호(큰 공간 먼저, 다음 방)"""
    G = 4.; e = .45; heads = {}; ss, si = [], []
    for b, J in JJ.items():
        for k, F in J['floors'].items():
            S = np.array(F['seg'], float).reshape(-1, 4); Q = [Polygon(r['q']).buffer(.05) for r in F['halls'] + F['rooms']]; W_ = np.concatenate([np.array(w) for w in J['wings']]); W_ = np.r_[W_, S.reshape(-1, 2)]; x0, y0 = np.floor(W_.min(0) - 1); x1, y1 = W_.max(0) + 1; nx, ny = int((x1 - x0) // G) + 1, int((y1 - y0) // G) + 1; c = [[] for _ in range(nx * ny)]; r = [[] for _ in range(nx * ny)]
            for i, (ax, ay, bx, by) in enumerate(S):
                for j in range(max(0, int((min(ay, by) - e - y0) // G)), min(ny - 1, int((max(ay, by) + e - y0) // G)) + 1):
                    for q in range(max(0, int((min(ax, bx) - e - x0) // G)), min(nx - 1, int((max(ax, bx) + e - x0) // G)) + 1):
                        m = np.array([x0 + (q + .5) * G, y0 + (j + .5) * G]); a, d = np.array([ax, ay]), np.array([bx - ax, by - ay]); t = np.clip((m - a) @ d / max(d @ d, 1e-9), 0, 1)
                        if np.hypot(*(a + d * t - m)) < G * .7072 + e: c[j * nx + q].append(i)
            for i, P in enumerate(Q):
                a, b0, c0, d0 = P.bounds
                for j in range(max(0, int((b0 - y0) // G)), min(ny - 1, int((d0 - y0) // G)) + 1):
                    for q in range(max(0, int((a - x0) // G)), min(nx - 1, int((c0 - x0) // G)) + 1):
                        if P.intersects(box(x0 + q * G, y0 + j * G, x0 + q * G + G, y0 + j * G + G)): r[j * nx + q].append(i)
            heads[f'{b}:{k}'] = [float(x0), float(y0), nx, ny, len(ss), len(F['halls'])]
            if not len(S): print('  벽 없는 층', b, k, len(Q))
            for L, R in zip(c, r): ss += [len(si), len(L)]; si += L + [len(R)] + R
    return heads, np.array(ss, '<i4'), np.array(si, '<i4')
def more_spots(L):
    g = [g for g, p, w in L['bridge'] if ((p.get('names') or {}).get('primary') or '').startswith('콰이강')][0]; c = np.array(g.coords)[:, :2]; a, b = c[0], c[min(2, len(c) - 1)]; u = (b - a) / np.hypot(*(b - a)); p = a - u * 4.; F = max(polys(L['regions']['track']), key=lambda g: g.area).convex_hull; f = F.centroid; q = np.array([F.bounds[2] - 3., f.y]); yaw = lambda d: float(np.degrees(np.arctan2(d[0], d[1])))
    print('다리', a.round(1), b.round(1), '운동장', q.round(1)); return dict(bridge=[*map(float, p), yaw(u)], field=[*map(float, q), yaw(np.array([f.x, f.y]) - q)])
def stoop(F):
    """지하주차장 계단실 문턱이 바깥보다 높으면 디딤돌 자리를 비스듬한 길로 잇는다"""
    import gridz
    for f in F:
        h = float(np.ravel(gridz.hz(*(np.array([v]) for v in np.asarray(f['o']) + np.asarray(f['x']) * .52 - np.asarray(f['y']) * 1.1)))[0]); d = f['top'] - h; print('계단실 문턱', round(d, 2))
        if d > .45: f['p'] = [[-.98, -.30, h, f['top']], [-.30, *f['p'][0][1:]], *f['p'][1:]]
    return F
import cars; CARB = {f'car{v["k"]}': v for n, v in cars.SP.items() if n != 'bus'}; CARB['bus'] = cars.SP['bus']
def carbox(k):
    """차의 충돌선: 모서리를 깎은 네모"""
    v = CARB[k]; w, h, e = v['W'] + .02, v['L'] / 2, .28; q = [(-w + e, -h), (w - e, -h), (w, -h + e), (w, h - e), (w - e, h), (-w + e, h), (-w, h - e), (-w, -h + e)]; return [(*a, *b) for a, b in zip(q, q[1:] + q[:1])]
def main():
    global IDXG
    from mats import IDX; IDXG = IDX['ground']; L = layout.get(); ground.wingcut(L); bs = halls.bld(); JJ = json.load(open(f'{WORK}/export/int/inter.json')); IJ = json.load(open(f'{WORK}/export/int/int.json')); S, C = [], []; A = {}
    A['h'], A['bz'] = heights(L)
    # 건물 둘레(문 자리는 뺌)
    nd = 0; GW = lambda J: [w for i, w in enumerate(J['wings']) if i not in J.get('pas', [])]; own0 = unary_union([Polygon(w) for J in JJ.values() for w in GW(J)]); cit0 = [g for g, p in load('building') if g.intersects(L['D']) and g.intersection(own0).area < .3 * g.area]; solid = unary_union([own0] + cit0); dead = {}
    def midway(J, q):                                         # 문 안쪽이 계단 중간참이면(바닥이 반 층 어긋난다) 잠근 문으로 둔다
        for s in J.get('stairs', []):
            X, Y = np.array(s['X']), np.array(s['Y']); r = q - s['O']; x, y = r @ X / (X @ X), r @ Y / (Y @ Y)
            if 0 <= x <= s['W'] and s['ya'] + .3 < y <= s['D']: return True
        return False
    for b, J in JJ.items():
        for k, F in J['floors'].items():
            for i, e in enumerate(F.get('ext', [])):
                c, n = np.array(e[:2]), np.array(e[2:4]); a = LineString([c + n * .25, c + n * 2.0])
                if solid.intersects(a) or midway(J, c - n * .6): dead[f'{b}:{k}:{i}'] = 1
    print('막힌 문', dead)
    for b, J in JJ.items():
        C += [tuple(c) for c in J.get('cols', [])]; S += [tuple(q) for q in J.get('sol', [])]; U = unary_union([Polygon(w).buffer(.01, join_style=2) for w in GW(J)]); g = unary_union([LineString(r.simplify(.03).coords) for P in polys(U) for r in (P.exterior, *P.interiors)]); cut = []
        for k, F in J['floors'].items():
            for i, e in enumerate(F.get('ext', [])):
                if f'{b}:{k}:{i}' in dead: continue
                c, n = np.array(e[:2]), np.array(e[2:4]); u = np.array([n[1], -n[0]]); w = e[4] / 2; cut.append(Polygon([c + u * w - n * .5, c + u * w + n * .5, c - u * w + n * .5, c - u * w - n * .5])); nd += 1
        for l in lines(g.difference(unary_union(cut)) if cut else g): c = np.array(l.coords); S += [(*c[i], *c[i + 1]) for i in range(len(c) - 1)]
    own = unary_union([Polygon(w).buffer(.3) for J in JJ.values() for w in J['wings']]); city = [g for g, p in load('building') if g.intersects(L['D']) and g.intersection(own).area < .3 * g.area]
    for g in city:
        for P in polys(g): c = np.array(P.simplify(.1).exterior.coords)[:, :2]; S += [(*c[i], *c[i + 1]) for i in range(len(c) - 1)]
    n1 = len(S)
    # 현관 기둥처럼 벽에서 튀어나온 외벽 칸 부품
    KJ = json.load(open(f'{WORK}/export/kit.json')); FJ = json.load(open(f'{WORK}/export/fac/bld.json')); raw = open(f'{WORK}/export/fac/inst.dat', 'rb').read(); nm = {int(v['id']): k for k, v in KJ.items()}; KS = {}; prot = 0
    for b, J in FJ.items():
        for g in J['inst']:
            k = nm[int(g[0])]
            if k not in KS:
                f = f'{WORK}/export/kit/{k}.bin'; d = readbin(f); P = d['pos'].astype(float); I = d['idx'].reshape(-1, 3); t = P[I][:, :, 1].max(1) < -.22; KS[k] = shapes_of(P, I[t]) if t.any() else ([], [])
            s, c = KS[k]
            if not s and not c: continue
            f = np.frombuffer(raw, '<f4', int(g[2]) * 16, int(g[1])).reshape(-1, 16)
            for r in f:
                M = np.array([[r[0], -r[2], r[3]], [-r[8], r[10], -r[11]]]); z = r[7]; x, y = M[0, 2], M[1, 2]; h = gridz.hz(x, y)[0]
                if abs(z - h) > 1.2: continue
                q = lambda u, v: (M[0, 0] * u + M[0, 1] * v + x, M[1, 0] * u + M[1, 1] * v + y); S += [(*q(a[0], a[1]), *q(a[2], a[3])) for a in s]; C += [(*q(a[0], a[1]), a[2]) for a in c]; prot += 1
    un = pickle.load(open(f'{CACHE}/ground.pkl', 'rb')).get('under') or {}; C += un.get('posts', [])
    for c in un.get('rails', []): S += [tuple(c)] if np.ndim(c) == 1 else [(*a, *b) for a, b in zip(c[:-1], c[1:])]      # 주차장 경사로 난간(점 줄), 정원과 테니스장의 담과 난간(선분)
    n2 = len(S)
    # 소품
    from monu import LT; tow = []; w_, D_, a0_, a1_, y3_ = LT['w'], LT['dp'], *LT['lx'], LT['sy'][3]; ym_ = (LT['sy'][1] + LT['sy'][2]) / 2          # 유리 승강기 탑: 바깥벽(앞문·뒷문은 비움), 승강기, 계단 벽과 가운데 난간
    TWS = [(-w_, .1, -3.72, .1), (-1.55, .1, w_, .1), (-w_, 0, -w_, D_), (w_, 0, w_, D_), (-w_, D_ - .12, -.6, D_ - .12), (1.4, D_ - .12, w_, D_ - .12), (-3.6, 2.82, -1.6, 2.82), (-1.6, 2.82, -1.6, 4.8), (-1.6, 4.8, -3.6, 4.8), (a0_, y3_ + .14, w_, y3_ + .14), (a1_, ym_, LT['rx'], ym_)]
    P = pickle.load(open(f'{CACHE}/oplace.pkl', 'rb'))['plc']; SK = ('fencen', 'goaln', 'sgoaln', 'tnetn', 'plate', 'bikeb', 'biker', 'bikew')
    for k, V in P.items():
        if k in ('goaln', 'sgoaln', 'tnetn', 'plate', 'ltng', 'pbsg', 'pbng') or k.startswith('flag') and False: continue
        if k == 'fencen': s, c = [(-1.5, 0, 1.5, 0)], []
        elif k == 'fencep': continue
        elif k == 'ltn': s, c = TWS, []; tow = [dict(o=[float(p[0]), float(p[1])], x=[float(v) for v in np.asarray(M)[:2, 0]], y=[float(v) for v in np.asarray(M)[:2, 1]], z=float(p[2]) + .012, w=LT['w'], d=LT['dp'], h=LT['z1'] / 4, a0=LT['lx'][0], a1=LT['lx'][1], rx=LT['rx'], ym=(LT['sy'][1] + LT['sy'][2]) / 2, y3=LT['sy'][3]) for M, p, _ in V]
        elif k in CARB: s, c = carbox(k), []
        elif k in ('pbn', 'pbs'): L_, w = (7.4, 3.8) if k == 'pbn' else (8.8, 4.8); f = -L_ / 2 + .14; s, c = [(-w / 2, f, -.12, f), (1.17, f, w / 2, f), (-w / 2 + .08, f, -w / 2 + .08, L_ / 2 - .14), (w / 2 - .08, f, w / 2 - .08, L_ / 2 - .14), (-w / 2, L_ / 2 - .14, w / 2, L_ / 2 - .14)], []          # 지하주차장 계단실: 문 자리는 비운다
        elif k == 'tnet': s, c = [(-6.4, 0, 6.4, 0)], []
        elif k.startswith('bike'): s, c = [(0, -.8, 0, .8)], []
        else: d = readbin(f'{WORK}/export/oprop/{k}.bin'); s, c = shapes_of(d['pos'].astype(float), d['idx'].reshape(-1, 3))
        for M, p, _ in V:
            M = np.asarray(M); q = lambda u, v: (M[0, 0] * u + M[0, 1] * v + p[0], M[1, 0] * u + M[1, 1] * v + p[1]); S += [(*q(a[0], a[1]), *q(a[2], a[3])) for a in s]; C += [(*q(a[0], a[1]), a[2]) for a in c]
    n3 = len(S); Z = np.load(f'{CACHE}/plants.npz'); tr = np.array([trees.SP[k][8] if k not in trees.LOW else 0 for k in trees.SN]); r = tr[Z['t']] * Z['s']; C += [(x, y, q * 1.1 + .02) for (x, y, _), q in zip(Z['p'], r) if q > 0]
    for g in polys(L['D'].buffer(-1.5)):                           # 바깥 한계
        c = np.array(g.simplify(.5).exterior.coords)[:, :2]; S += [(*c[i], *c[i + 1]) for i in range(len(c) - 1)]
    S = np.array(S, 'f4'); k = np.hypot(S[:, 2] - S[:, 0], S[:, 3] - S[:, 1]) > .02; S = S[k]; C = np.array(C, 'f4'); nx, ny = int((X1 - X0) / CELL), int((Y1 - Y0) / CELL)
    def hashed(B, R):
        """칸마다 닿는 것들의 번호를 이어 붙임"""
        c = [[] for _ in range(nx * ny)]
        for i, (x0, y0, x1, y1) in enumerate(B):
            a0, a1 = int((x0 - X0) // CELL), int((x1 - X0) // CELL); b0, b1 = int((y0 - Y0) // CELL), int((y1 - Y0) // CELL)
            for j in range(max(0, b0), min(ny - 1, b1) + 1):
                for i2 in range(max(0, a0), min(nx - 1, a1) + 1):
                    if R is None or R(i, X0 + i2 * CELL, Y0 + j * CELL): c[j * nx + i2].append(i)
        s = np.r_[0, np.cumsum([len(q) for q in c])].astype('<i4'); return s, np.array([v for q in c for v in q], '<i4')
    e = .45; SB = np.c_[np.minimum(S[:, 0], S[:, 2]) - e, np.minimum(S[:, 1], S[:, 3]) - e, np.maximum(S[:, 0], S[:, 2]) + e, np.maximum(S[:, 1], S[:, 3]) + e]; CB = np.c_[C[:, 0] - C[:, 2] - e, C[:, 1] - C[:, 2] - e, C[:, 0] + C[:, 2] + e, C[:, 1] + C[:, 2] + e]
    def near(i, x, y):                                             # 긴 선은 지나는 칸만
        a, b = S[i, :2], S[i, 2:]; m = np.array([x + CELL / 2, y + CELL / 2]); d = b - a; t = np.clip((m - a) @ d / (d @ d), 0, 1); return np.hypot(*(a + d * t - m)) < CELL * .7072 + e
    A['ss'], A['si'] = hashed(SB, near); A['cs'], A['ci'] = hashed(CB, None); A['seg'] = S.astype('<f4'); A['cir'] = C.astype('<f4'); F, A['fur'] = furniture(IJ); FG, A['fs'], A['fi'] = floorgrid(JJ)
    print('선분: 건물', n1, '돌출', n2 - n1, f'({prot}칸)', '소품', n3 - n2, '전체', len(S), '원', len(C), '문', nd)
    # 지도/이동 목록: 건물마다 대표 문 앞
    import landmark as LM, plaza as PZ; yaw_ = lambda d: float(np.degrees(np.arctan2(d[0], d[1]))); sp3 = lambda p, d: [float(p[0]), float(p[1]), yaw_(d)]; K_ = PZ.K + 14.5 * np.array([.60, .80])
    PL = []
    for b, J in JJ.items():
        E = [(e, int(k)) for k, F in J['floors'].items() for i, e in enumerate(F.get('ext', [])) if f'{b}:{k}:{i}' not in dead]
        if not E: continue
        e, k = max(E, key=lambda q: (q[0][7], q[0][4])); B = bs[int(b)]; c = np.mean([np.mean(w, 0) for w in J['wings']], 0); n = np.array(e[2:4]); p = np.array(e[:2]) + n * 4.0; PL.append(dict(id=int(b), name=B.name or '', x=round(float(p[0]), 2), y=round(float(p[1]), 2), yaw=round(float(np.degrees(np.arctan2(-n[0], -n[1]))), 1), z=round(float(B.z0 + k * B.H), 2), cx=round(float(c[0]), 1), cy=round(float(c[1]), 1), area=round(float(unary_union([Polygon(w) for w in J['wings']]).area)), nf=len(J['floors']), use=str(getattr(B, 'use', ''))))
    # 지하주차장: 벽·기둥에 세워 둔 차를 더하고, 계단 둘과 드나드는 구멍(바깥 끝, 안쪽 끝, 반폭, 멀리서도 보이는 거리)
    import park; TU = [tuple(q) for q in un.get('walls', [])]
    for k, V in pickle.load(open(f'{CACHE}/oplace.pkl', 'rb')).get('pk', {}).items():
        if k in CARB: s = carbox(k); TU += [(M[0, 0] * a[0] + M[0, 1] * a[1] + p[0], M[1, 0] * a[0] + M[1, 1] * a[1] + p[1], M[0, 0] * a[2] + M[0, 1] * a[3] + p[0], M[1, 0] * a[2] + M[1, 1] * a[3] + p[1]) for M, p, *_ in V for a in s]
    mouths = [[*map(float, c), *map(float, e), park.RW, r] for (c, e), r in zip(park.CORR, (45., 40., 95.))] + [[*map(float, S.o), *map(float, S.p(0., S.end)), S.x1, 0.] for S in park.ST]; print('지하주차장 벽 선', len(TU))
    H_ = dict(tow=tow, flights=stoop(un.get('flights', [])), mouths=mouths, hall=[[round(float(x), 3), round(float(y), 3)] for x, y in park.HW_.exterior.coords[:-1]], zhall=park.ZH + park.HC, tun=[round(float(v), 3) for q in TU for v in q], res=RES, w=W, h=H, x0=X0, y0=Y0, cell=CELL, nx=nx, ny=ny, fur=F, floors=FG, dead=dead, places=PL, spots=dict(**more_spots(L), gate=sp3(PZ.Q(PZ.SE + 15., 0), -PZ.DL), arch=sp3(LM.rq(LM.AS + 21., -4.7), -LM.RU), clock=sp3(K_, PZ.K - K_), hill=sp3(LM.at(LM.HC, LM.HA, 15.5, -.6), -LM.HA), yew=sp3([106.3, 291.], [0, -1.]), tower=sp3([173.4, -297.2], [.03, 1.]), plaza=sp3(PZ.P(38., 84.), [-.95, .32]), park=[*sp3(park.W(60., park.AI[2]), -PZ.UA), park.ZH]))
    from PIL import Image
    h = A.pop('h'); bz = A.pop('bz'); Image.fromarray(np.dstack([h & 255, (h >> 8) & 127, (h >> 15) * 255]).astype('u1')).save(f'{O}/h.webp', lossless=True, quality=100, method=6); i = np.where(bz.ravel() > 0)[0]; A['bi'] = i.astype('<i4'); A['bh'] = (bz.ravel()[i] / 100.).astype('<f4')
    o = 0; H_['arrays'] = {}; bl = []
    for k, a in A.items(): b = a if isinstance(a, bytes) else a.tobytes(); H_['arrays'][k] = [o, len(b)]; o += len(b); bl.append(b)
    json.dump(H_, open(f'{O}/nav.json', 'w'), ensure_ascii=False); open(f'{O}/nav.bin', 'wb').write(b''.join(bl)); print({k: v[1] for k, v in H_['arrays'].items()}, '이름 있는 곳', sum(1 for p in PL if p['name']))
if __name__ == '__main__': import time; t = time.time(); main(); print(round(time.time() - t, 1), 's')
