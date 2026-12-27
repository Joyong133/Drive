"""건물 외관 조립: 칸 모듈 배치(LOD0 인스턴스), 원거리 메시(LOD1), 옥상/난간/기단(정적), 라이트맵 아틀라스."""
from common import *
from meshlib import *
import pickle, kit, slots, plan, layout, terrain, triangle, sys
from kit import m, STY, KINDS, BH
from slots import sty, modname
from slots import MOD
from btable import T as T_
AW, AH, CELL = LMW, LMH, LMC
class Atlas:
    """두 번 돌린다: 1회차는 크기만 모으고, 높이순으로 채운 뒤 2회차에 같은 순서로 자리를 돌려준다."""
    def __init__(s, pos=None): s.q = []; s.pos = pos; s.i = 0
    def get(s, w, h):
        w = int(np.ceil(w / 4)) * 4 + 4; h = int(np.ceil(h / 4)) * 4 + 4; s.q.append((w, h)); s.i += 1; return s.pos[s.i - 1] if s.pos else (0, 0)
    def pack(s):
        P = [None] * len(s.q); sh = []                       # 선반: [y, 높이, 채운 x]
        for i in sorted(range(len(s.q)), key=lambda i: (-s.q[i][1], -s.q[i][0])):
            w, h = s.q[i]; best = next((r for r in sh if r[2] + w <= AW and r[1] >= h and r[1] <= h * 1.35 + 8), None)
            if best is None: best = [sh[-1][0] + sh[-1][1] if sh else 4, h, 4]; sh.append(best)
            P[i] = (best[2], best[0]); best[2] += w
        s.top = sh[-1][0] + sh[-1][1]; assert s.top <= AH, f'라이트맵 아틀라스 초과 {s.top}'; print('atlas', s.top, '/', AH, 'fill', round(sum(w * h for w, h in s.q) / AW / s.top, 2)); return Atlas(P)
def slotmap(b):
    M = {}
    for k, S in b.slots.items():
        for wi, i, j, n, md in S:
            for q in range(n): M[k, wi, i, j + q] = (md, q, n)
    return M
class Ids:
    """모듈 이름 -> 번호. 1회차에 쓰인 이름만 모아 다시 번호를 매긴다"""
    def __init__(s): s.used = set(); s.id = None
    def __getitem__(s, nm): s.used.add(nm); return s.id[nm] if s.id else 0
    def fix(s): s.id = {nm: i for i, nm in enumerate(q for q in ('_'.join(q) for q in kit.names()) if q in s.used)}; assert len(s.id) == len(s.used), s.used - set(s.id); return s
def reg(S, kd): return 'win' if kd == 'small' and S.get('reg') or kd == 'stair' and S.get('reg') == 2 else kd        # reg 1: 화장실도 같은 창, 2: 계단실까지
def bayfloor(b, f, k, M, dm, rnd):
    """(종류, 방코드[, 밖에서만 창으로 보이는 벽인가]) 또는 None(땅속)"""
    z = b.z0 + k * b.H; g = f['g']; w = b.wings[f['w']]; x = w.bands[f['band']]; H = b.H
    if not slots.here(b, f, k) or w.pas and k < min(w.vf): return None
    if (id(f), k) in dm: e = dm[id(f), k]; return ('main' if e['main'] and f['w_'] > 3 else 'cdoor' if f['w_'] < 3.1 else 'door'), ('lobby3', 1, 3)
    if g > z + H - .25: return None
    bur = g > z + .85
    if f.get('trim'): return 'blank', None
    if x[0] == 'poly': return ('blank', None) if bur else ('win' if f['w_'] > 3 else 'corr', ('open', 0, 1))
    if x[0] == 'one':
        if bur: return 'blank', None
        if w.W < 6.4 and len(b.wings) > 1: return ('small' if (rnd.random() < .35 and f['w_'] > 3) else 'blank'), None
        return ('win' if f['w_'] > 3 else 'corr'), ('lect2', 0, 1)
    if x[0] == 'corr':
        if bur: return 'blank', None
        return ('corr' if f['side'] > 1 or f['w_'] < 3.1 else 'win'), ('corr', 0, 1)
    if x[0] == 'open': return ('blank', None) if bur else ('win', ('open', 0, 1))
    if x[0] == 'hall': return ('blank', None) if bur or (k == b.kmin and len(b.floors) > 1 and not STY[sty(b, f, k)].get('lo')) else ('win', ('hall', 0, 1))
    if f['side'] > 1: return ('blank', None) if bur else ('blank', None, True)       # 방 옆벽
    j = next((j for j, q in enumerate(w.grid[f['band']]) if abs(q[0] - f['a']) < .02), None); s = M.get((k, f['w'], f['band'], j))
    if s is None or s[0] in ('dead',) or bur: return 'blank', s
    md = s[0]
    if md in ('ev1', 'serv1', 'clean2'): return 'blank', s, True
    if md == 'link1' and f['w_'] < 3.1: return 'corr', s
    if md == 'store1': return ('small' if rnd.random() < .6 else 'win'), s
    if md == 'wc2': return 'small', s
    if md == 'stair1': return 'stair', s
    if md in ('lab2', 'wet2', 'wet3', 'elab2', 'mlab3', 'prof1', 'grad2', 'dorm1', 'club1') and rnd.random() < (.22 if md != 'dorm1' else .8): return 'win2', s
    return 'win', s
RM = ['none', 'lect', 'off', 'lab', 'corr', 'stair', 'lobby', 'dorm', 'open', 'hall']        # 창 너머 방 그림 종류
def roomlayer(md):
    if md is None: return 0
    for p, r in (('lect', 1), ('sem', 1), ('comp', 1), ('court', 1), ('rotc', 1), ('ens', 1), ('prof', 2), ('grad', 2), ('off', 2), ('meet', 2), ('group', 2), ('lounge', 2), ('club', 2), ('wet', 3), ('elab', 3), ('mlab', 3), ('paint', 3), ('craft', 3), ('kit', 3), ('corr', 4), ('stair', 5), ('lobby', 6), ('link', 6), ('dorm', 7), ('dl', 7), ('laun', 7), ('open', 8), ('read', 8), ('hall', 9)):
        if md.startswith(p): return r
    return 2
def lod1layer(sn, kd, KID): return KID.get(f'{sn}_{kd}', KID.get(f'{sn}_win'))
def quadgrid(p0, p1, z0, z1): return np.array([(*p0, z0), (*p1, z0), (*p1, z1), (*p0, z1)], float)
def roofmesh(mb, P, z, mat, uvf, scale, C=None):
    """다각형 지붕/바닥 삼각분할"""
    for q in polys(P):
        q = q.simplify(.02); V = []; seg = []; hol = []
        for r in [q.exterior, *q.interiors]: c = np.array(r.coords)[:-1]; n = len(V); V += c.tolist(); seg += [(n + i, n + (i + 1) % len(c)) for i in range(len(c))]
        for r in q.interiors: hol.append(list(Polygon(r).representative_point().coords[0]))
        d = dict(vertices=np.array(V), segments=np.array(seg)); 
        if hol: d['holes'] = np.array(hol)
        t = triangle.triangulate(d, 'pQ'); v = t['vertices']; I = t['triangles']; a = v[I]; cr = np.cross(np.c_[a[:, 1] - a[:, 0], np.zeros(len(a))], np.c_[a[:, 2] - a[:, 0], np.zeros(len(a))])[:, 2]; I = np.where(cr[:, None] < 0, I[:, ::-1], I)
        mb.add(np.c_[v, np.full(len(v), z)], (0, 0, 1), v / scale, I, mat, L=uvf(v))
def obox(mb, o, u, v, L, W, z0, z1, mat, uv2=None, skip='z', us=.5):
    """방향 상자"""
    M = np.eye(4); M[:3, 0] = (*u, 0); M[:3, 1] = (*v, 0); M[:3, 3] = (*o, 0); mb.box((0, 0, z0), (L, W, z1), mat, skip=skip, us=us, M=M)
    if uv2 is not None: k = len(mb.P) - 1; mb.L[k][:] = uv2(mb.P[k][:, :2])
def roofsty(b, wi):
    """그 날개 맨 위층에서 가장 많이 쓰인 양식"""
    from collections import Counter; w = b.wings[wi]; c = Counter(sty(b, f, w.kt) for f in b.fb if f['w'] == wi and slots.here(b, f, w.kt)); return c.most_common(1)[0][0] if c else b.style
def rooftop(b, mb, uvr, rnd):
    """옥탑, 실외기, 물탱크, 배관"""
    H = b.H; used = []
    for (wi, i, j) in b.stairs + b.evs if not b.opt.get('flat') else []:
        w = b.wings[wi]; ztop = w.zt + .02; wl, wp = b.opt.get('pent') or STY[roofsty(b, wi)]['wall']; mt = m(wl, wp); g = w.grid[i][j]; x = w.bands[i]; ev = (wi, i, j) in b.evs; h = 3.9 if ev else 2.9; d0, d1 = x[1] + .15, x[2] - .15
        if ev: d1 = min(d1, d0 + 4.2) if x[3] < 0 else d1; d0 = d0 if x[3] < 0 else max(d0, d1 - 4.2)
        g = (max(g[0], .6), min(g[1], w.L - .6)); d0, d1 = max(d0, .6), min(d1, w.W - .6)      # 외벽·난간과 겹치지 않게 안쪽으로
        obox(mb, w.p(g[0], d0), w.u, w.v, g[1] - g[0], d1 - d0, ztop, ztop + h, mt, uvr(wi), us=.33); obox(mb, w.p(g[0] - .2, d0 - .2), w.u, w.v, g[1] - g[0] + .4, d1 - d0 + .4, ztop + h, ztop + h + .18, m('concrete_wall'), uvr(wi), skip=''); used.append(Polygon([w.p(g[0], d0), w.p(g[1], d0), w.p(g[1], d1), w.p(g[0], d1)]).buffer(.8))
    U = unary_union(used) if used else Polygon()
    for wi, w in enumerate(b.wings):
        if w.W < 8 or w.L < 10 or b.opt.get('bare') and (b.opt['bare'] is True or wi in b.opt['bare']): continue
        k = int(w.L * w.W / 130); s = 3.; ztop = w.zt + .02
        for q in range(k):
            t = w.W * .5 + rnd.uniform(-.2, .2) * w.W; s = rnd.uniform(2.5, w.L - 4.5); n = rnd.choice((2, 3, 4)); ty = rnd.random(); P = Polygon([w.p(s, t), w.p(s + n * 1.15, t), w.p(s + n * 1.15, t + .9), w.p(s, t + .9)])
            if P.buffer(.5).intersects(U) or not w.poly.buffer(-1.5).contains(P) or any(o.kt > w.kt and o.poly.intersects(P) for o in b.wings): continue
            U = U.union(P.buffer(.5))
            if ty < .72:
                obox(mb, w.p(s - .1, t - .05), w.u, w.v, n * 1.15 + .1, 1.0, ztop, ztop + .18, m('concrete_wall'), uvr(wi), skip='z')
                for e in range(n):
                    o = w.p(s + e * 1.15, t); obox(mb, o, w.u, w.v, .98, .78, ztop + .18, ztop + 1.72, m('metal_paint', 'offwhite'), uvr(wi)); c = w.p(s + e * 1.15 + .49, t + .39); mb.cyl((*c, ztop + 1.72), (*c, ztop + 1.80), .33, m('metal_paint', 'dgrey'), 10); mb.L[-1][:] = uvr(wi)(mb.P[-1][:, :2]); mb.L[-2][:] = uvr(wi)(mb.P[-2][:, :2]) if len(mb.P[-2]) == len(mb.L[-2]) else mb.L[-2]
                    q4 = [w.p(s + e * 1.15 + .05, t - .004), w.p(s + e * 1.15 + .93, t - .004)]; mb.face([(*q4[0], ztop + .5), (*q4[1], ztop + .5), (*q4[1], ztop + 1.6), (*q4[0], ztop + 1.6)], m('corrugated', 'dgrey'), (*-w.v, 0)); mb.L[-1][:] = uvr(wi)(mb.P[-1][:, :2])
            elif ty < .82:
                c = w.p(s + 1.2, t + .5); mb.cyl((*c, ztop + .4), (*c, ztop + 2.5), 1.15, m('metal_paint', 'yellow' if rnd.random() < .5 else 'sky'), 16); mb.L[-1][:] = uvr(wi)(c[None]); mb.L[-2][:] = uvr(wi)(c[None]); mb.L[-3][:] = uvr(wi)(c[None]); obox(mb, w.p(s + .1, t - .6), w.u, w.v, 2.2, 2.2, ztop, ztop + .4, m('concrete_wall'), uvr(wi))
            else:
                for e in range(n):                               # 태양광
                    o = w.p(s + e * 1.15, t - .4); a, bb = np.array(o), np.array(w.p(s + e * 1.15 + 1.05, t - .4)); d = w.v * 1.5
                    if w.v[1] < 0: a, bb, d = a + w.v * 1.5, bb + w.v * 1.5, -d
                    mb.face([(*a, ztop + .35), (*bb, ztop + .35), (*(bb + d), ztop + 1.2), (*(a + d), ztop + 1.2)], m('panel_dark', 'navy'), (0, 0, 1)); mb.L[-1][:] = uvr(wi)(mb.P[-1][:, :2]); mb.face([(*a, ztop + .33), (*bb, ztop + .33), (*(bb + d), ztop + 1.18), (*(a + d), ztop + 1.18)], m('metal_paint', 'grey'), (0, 0, -1)); mb.L[-1][:] = uvr(wi)(mb.P[-1][:, :2])
def corners(b, mb, uvw, PAR):
    """볼록 모서리 기둥으로 돌출부 틈을 메움(층 묶음마다)"""
    lv = sorted({w.dt for w in b.wings}, reverse=True); r_ = .15 if b.man else .02
    for q_, d in enumerate(lv):
        ks = [k for k in b.floors if k <= b.kmax - d and (q_ == 0 or k > b.kmax - lv[q_ - 1])]
        if not ks: continue
        S_ = [w for w in b.wings if w.dt <= d]; U = b.poly if len(S_) == len(b.wings) else unary_union([w.poly.buffer(r_, join_style=2) for w in S_]).buffer(-r_, join_style=2)
        for P in polys(U):
            for r in [P.exterior, *P.interiors]:
                c = np.array(r.coords)[:-1]; n = len(c)
                for i in range(n):
                    a, q, d_ = c[i - 1], c[i], c[(i + 1) % n]; e, f = q - a, d_ - q
                    if np.hypot(*e) < .5 or np.hypot(*f) < .5: continue
                    e = e / np.hypot(*e); f = f / np.hypot(*f); cr = e[0] * f[1] - e[1] * f[0]
                    if cr < .7: continue
                    wi = min(range(len(b.wings)), key=lambda j: (b.wings[j].poly.exterior.distance(Point(q)) if b.wings[j] in S_ else 99, j)); w = b.wings[wi]; L = {}
                    for k in ks: L.setdefault(sty(b, dict(w=wi, n=np.array([e[1], -e[0]]), **dict(zip(('u', 'ul'), slots.upos(w, q - e * .5, np.array([e[1], -e[0]]))))), k), []).append(k)
                    for sn, kk in L.items():
                        S = STY[sn]; pr = max([S['col'][3] if 'col' in S else 0, S['band'][3] if 'band' in S else 0]); mt = S['col'] if 'col' in S else S.get('band')
                        if pr < .03 or S.get('curtain') or S.get('nocorner'): continue
                        kk = sorted(kk); z0 = b.z0 + kk[0] * b.H; z1 = b.z0 + (kk[-1] + 1) * b.H + (PAR if kk[-1] == w.kt else 0)
                        if kk[0] == b.kmin: z0 = max(terrain.height(np.array([q[0]]), np.array([q[1]]))[0] - .4, z0 - 6)
                        obox(mb, q, e, -f, pr, pr, z0, z1, m(mt[0], mt[1]), lambda p, u=uvw: np.tile(u(q), (len(p), 1)), skip='zxY', us=.33)
DRS = []                                                                 # 모든 바깥문 (x, y, 문턱 높이, 반폭): ground.pads 가 문 앞 땅을 깎아 내린 만큼 기단도 내린다
def cutz(p):
    c = 1e9
    for x, y, z, r in DRS:
        d = np.hypot(p[0] - x, p[1] - y)
        if d < 15.: q = max(0., d - r); c = min(c, z - .035 + .16 * q + .1 * q * q)
    return c
def build(b, at, KID, out):
    rnd = __import__('random').Random(b.id * 7 + 1); M = slotmap(b); dm = {(id(e['f']), e['k']): e for e in b.doors}; H = b.H; st = MB(); l1 = MB(); inst = {}; walls = []; W = b.wings
    PAR = b.opt.get('par', 1.15 if b.use not in ('factory', 'plant', 'gym2') else .5); runs = []
    for w in W: w.zt = b.z0 + (w.kt + 1) * H
    FB = sorted(b.fb, key=lambda f: (f['w'], f['side'], f['u']))
    for f in FB:
        o = runs[-1][-1] if runs else None
        if o and o['w'] == f['w'] and o['side'] == f['side'] and o.get('hc') == f.get('hc') and bool(o.get('only')) == bool(f.get('only')) and np.hypot(*(o['p1'] - f['p0'])) < .05: runs[-1].append(f)
        else: runs.append([f])
    rects = {}; pasr = []
    for wi, w in enumerate(W): rects[wi] = at.get(w.L * 2 + 2, w.W * 2 + 2)
    def uvr(wi):
        w = W[wi]; X, Y = rects[wi]
        def f(p): s, t = w.st(p); return np.stack([(X + 1 + np.clip(s, 0, w.L) * 2) / AW, (Y + 1 + np.clip(t, 0, w.W) * 2) / AH], -1)
        return f
    def edge(f, u2, low, L, k0, k1, base, par):
        """기단(땅 밑까지) + 난간벽. k0..k1: 이 벽면 라이트맵의 층 범위"""
        w = W[f['w']]; zt = w.zt; low = zt if low is None else low
        if base and not w.pas:                             # 기단
            gmin = min(f['g'], f['g2'], *terrain.height(np.array([f['p0'][0], f['p1'][0]]), np.array([f['p0'][1], f['p1'][1]])), cutz(f['p0']), cutz(f['p1'])) - .5
            if gmin < low:
                q = quadgrid(f['p0'], f['p1'], gmin, low); d = L; uv = np.array([(d, gmin), (d + f['w_'], gmin), (d + f['w_'], low), (d, low)]) / 2.6; h = np.clip((low - gmin) / H, 0, 1); fr = int(round((low - b.z0) / H)) - k0 if low < zt - .1 else k1 - k0 + 1
                st.quads(q[None], m(*b.opt.get('base', ('granite_wall', 'grey'))), uv[None]); st.L[-1][:] = u2(fr + 1 - h, fr + 1)
        if not par: return                                 # 필로티 옆벽에는 난간이 없다
        S = STY[sty(b, f, w.kt)]; wl, wp = b.opt.get('top') or S.get('top') or (S['wall'] if not S.get('curtain') else ('panel_alu', 'white')); r0 = k1 - k0 + 2
        q = quadgrid(f['p0'], f['p1'], zt, zt + PAR); uv = np.stack([np.array([0, f['w_'], f['w_'], 0]) + L, np.array([0, 0, PAR, PAR])], 1) / kit.SIZE['facade'][wl]
        st.quads(q[None], m(wl, wp), uv[None]); st.L[-1][:] = u2(r0, r0 + .3); n3 = np.array([*f['n'], 0]); ext = .06; a, c = np.array([*f['p0'], 0]), np.array([*f['p1'], 0]); top = zt + PAR
        st.quads(np.array([[a + n3 * ext + [0, 0, top], c + n3 * ext + [0, 0, top], c - n3 * .26 + [0, 0, top + .02], a - n3 * .26 + [0, 0, top + .02]], [a + n3 * ext + [0, 0, top - .09], c + n3 * ext + [0, 0, top - .09], c + n3 * ext + [0, 0, top], a + n3 * ext + [0, 0, top]], [c - n3 * .2 + [0, 0, zt], a - n3 * .2 + [0, 0, zt], a - n3 * .2 + [0, 0, top], c - n3 * .2 + [0, 0, top]]]), m(*b.opt.get('cope', ('concrete_wall', 'offwhite') if wl != 'corrugated' else ('metal_paint', 'grey')))); st.L[-1][:] = np.tile(u2(r0 + .05, r0 + .25), (3, 1))
    def cell(X, Y, cl): return lambda r0, r1: np.array([(X / AW, (Y + r0 * cl) / AH), ((X + cl) / AW, (Y + r0 * cl) / AH), ((X + cl) / AW, (Y + r1 * cl) / AH), (X / AW, (Y + r1 * cl) / AH)])
    for R in runs:
        w = W[R[0]['w']]; hc = R[0].get('hc'); on = R[0].get('only'); k1 = min(w.kt, max(w.vf)) if on else w.kt; k0 = min(w.vf) if on else b.kmin if hc is None else b.kmax - hc + 1; nr = k1 - k0 + 3
        X, Y = at.get(len(R) * CELL, nr * CELL); L = 0.
        if on: pasr.append((X, Y, R, k0))
        walls.append((b.id, X, Y, [(f['p0'], f['p1'], f['n']) for f in R], b.z0 + (k0 - 1) * H, H, nr))
        for bi, f in enumerate(R):
            u2 = cell(X + bi * CELL, Y, CELL); low = None
            for k in range(k0, k1 + 1):
                r = bayfloor(b, f, k, M, dm, rnd); z = b.z0 + k * H; fi = k - k0
                if r is None: continue
                low = z if low is None else low; kd, sl = r[:2]; S = STY[sty(b, f, k)]; kd = reg(S, kd); f.setdefault('kd', {})[k] = kd; vk = S['fw'] if len(r) > 2 and S.get('fw') else kd; nm = modname(b, f, k, vk); sl = ('off2', 0, 1) if vk != kd else sl
                bw = 2.6 if nm.endswith(('_corr', '_cdoor')) else 4.0; e = (f['p1'] - f['p0']) / f['w_']; sx = f['w_'] / bw; sz = H / BH; X_ = np.array([*e * sx, 0]); Y_ = np.array([*-f['n'], 0]); Z_ = np.array([0, 0, sz]); o = np.array([*f['p0'], z])
                gv = lambda v: np.array([v[0], v[2], -v[1]]); B = np.stack([gv(X_), gv(Z_), -gv(Y_), gv(o)], 1)
                code = roomlayer(sl[0] if sl else None) + 16 * ((sl[1] if sl else 0) % 4) + 64 * ((min(sl[2], 4) if sl else 1) - 1); sd = rnd.randrange(1024)
                flip = np.dot(e, w_u(b, f)) < 0
                if flip and sl: code = roomlayer(sl[0]) + 16 * (min(sl[2], 4) - 1 - sl[1] % 4) + 64 * (min(sl[2], 4) - 1)
                if k in f.get('thru', ()): f['kd'].pop(k); continue            # 옆 날개로 뚫린 자리
                q_ = KID[nm]; inst.setdefault(q_, []).append(np.r_[B.ravel(), (X + bi * CELL) / 4, (Y + (fi + 1) * CELL) / 4, code, sd + (2048 if bw < 3 else 0)])
                l1.quads(quadgrid(f['p0'], f['p1'], z, z + H)[None], (q_ % 256 / 255., (sd % 256) / 255., code / 255., q_ // 256 / 255.), np.array([[(0, 0), (1, 0), (1, 1), (0, 1)]], float)); l1.L[-1][:] = u2(fi + 1, fi + 2)
            edge(f, u2, low, L, k0, k1, hc is None and not on, not on); L += f['w_']
    PC = {}
    for f in b.fx:                                                         # 자투리 벽
        cl = CELL if f['w_'] > 1.2 else 8; w = W[f['w']]; k0, k1 = min(f['ks']), max(f['ks']); nr = k1 - k0 + 3; X, Y = at.get(cl, nr * cl); walls.append((b.id, X, Y, [(f['p0'], f['p1'], f['n'])], b.z0 + (k0 - 1) * H, H, nr, cl)); low = None; e = (f['p1'] - f['p0']) / f['w_']; u2 = cell(X, Y, cl)
        for k in sorted(f['ks']):
            z = b.z0 + k * H; fi = k - k0
            if not w.here(k) or w.pas and k < min(w.vf) or f['g'] > z + H - .25: continue
            sn = sty(b, f, k); key = (sn, round(f['w_'], 3)); A = PC.get(key) or PC.setdefault(key, kit.piece(sn, f['w_'])); low = z if low is None else low; p = A['pos']; n = A['nrm']; Q = np.c_[f['p0'] + np.outer(p[:, 0], e) - np.outer(p[:, 1], f['n']), z + p[:, 2] * H / BH]; st.add(Q, np.c_[np.outer(n[:, 0], e) - np.outer(n[:, 1], f['n']), n[:, 2]], A['uv'], A['idx'], A['col'], np.c_[(X + np.clip(p[:, 0] / f['w_'], 0, 1) * cl) / AW, (Y + (fi + 1 + p[:, 2] / BH) * cl) / AH])
            kb = KID[slots.mod(sn, 'blank')]; l1.quads(quadgrid(f['p0'], f['p1'], z, z + H)[None], (kb % 256 / 255., 7 / 255., 0, kb // 256 / 255.), np.array([[(0, 0), (f['w_'] / 4, 0), (f['w_'] / 4, 1), (0, 1)]], float)); l1.L[-1][:] = u2(fi + 1, fi + 2)
        edge(f, u2, low, 0., k0, k1, f['base'], f['par'])
    rf = m('roof_' + b.opt['roof']) if 'roof' in b.opt else m('roof_green') if b.style not in ('factory', 'curtain', 'glass_lib', 'hq', 'gym', 'stone', 'inmun') else m('roof_grey')
    done = Polygon()
    for wi in sorted(range(len(W)), key=lambda i: -W[i].kt):               # 높은 날개부터: 낮은 지붕은 탑 자리를 뺀다
        w = W[wi]; P = (w.poly.buffer(.15, join_style=2).intersection(b.poly) if plan.ispol(w) else w.poly).difference(done); done = done.union(w.poly.buffer(.01)); roofmesh(st, P, w.zt + .02, rf, uvr(wi), 4.0)
    if b.use not in ('small',): rooftop(b, st, uvr, rnd)
    for w in W:
        if w.pas: pilotis(b, w, st, pasr)
    corners(b, st, lambda q: np.array([(rects[0][0] + 2) / AW, (rects[0][1] + 2) / AH]), PAR)
    b.zt = b.z0 + (b.kmax + 1) * H; b.rects = rects; import parts; out['roofs'] += parts.make(b, st, at, walls, uvr, PAR)
    out['walls'] += walls; out['roofs'] += [(b.id, wi, rects[wi], w.o, w.u, w.v, w.L, w.W, w.zt + .02) for wi, w in enumerate(W)]
    return st, l1, inst
def pilotis(b, w, st, pasr):
    """길이 지나가는 자리: 천장(윗층 바닥 밑), 보, 둥근 기둥. 빛은 옆벽 라이트맵에서 빌린다"""
    H = b.H; k = max(w.vf); zc = b.z0 + (k + 1) * H; wl, wp = STY[b.style]['wall']; mt = m(wl, wp); c = np.array(w.poly.centroid.coords[0]); X, Y, R, k0_ = max(pasr, key=lambda r: (-min(np.hypot(*((f['p0'] + f['p1']) / 2 - c)) for f in r[2]), len(r[2]))); fi = k - k0_; o, e = R[0]['p0'], R[-1]['p1'] - R[0]['p0']; ln = np.hypot(*e); e = e / ln; cs = np.r_[0, np.cumsum([f['w_'] for f in R])]
    def lm(q, r):                                          # q: (n,2) 세계 좌표, r: 벽 아래에서 몇 층째 높이
        t = np.clip((np.asarray(q, float) - o) @ e, .05, cs[-1] - .05); i = np.clip(np.searchsorted(cs, t) - 1, 0, len(R) - 1); return np.stack([(X + (i + (t - cs[i]) / (cs[i + 1] - cs[i])) * CELL) / AW, np.full(len(t), (Y + (fi + 1 + r) * CELL) / AH)], 1)
    n = max(2, int(round(w.W / 1.2))); g = np.linspace(0, w.W, n + 1); nz = (0, 0, -1.)
    for a, c_ in zip(g[:-1], g[1:]): q = np.array([w.p(0, a), w.p(w.L, a), w.p(w.L, c_), w.p(0, c_)]); st.face([(*v, zc - .03) for v in q], mt, nz, [(0, a / 4), (w.L / 4, a / 4), (w.L / 4, c_ / 4), (0, c_ / 4)]); st.L[-1][:] = lm(st.P[-1][:, :2], .86)
    for t in (-.01, w.W - .39): obox(st, w.p(0, t), w.u, w.v, w.L, .40, zc - .55, zc + .015, mt, lambda p: lm(p, .8), skip='xX', us=.33)          # 외벽 밑단보다 1 cm 나오게(틈이 보이지 않도록)
    for s in sorted({s for s, _ in w.cols}): obox(st, w.p(s - .2, .39), w.u, w.v, .40, w.W - .78, zc - .45, zc - .02, mt, lambda p: lm(p, .8), skip='yYZ', us=.33)
    b.cols = []
    for s, t in w.cols:
        p = w.p(s, t); lo = float(terrain.height(*p)) - .6; j = len(st.P); st.cyl((*p, lo), (*p, zc - .4), .34, mt, 18, caps=False); b.cols.append([round(float(p[0]), 3), round(float(p[1]), 3), .34])
        for q in range(j, len(st.P)): st.L[q][:] = np.where((st.P[q][:, 2:3] > (lo + zc) / 2), lm(st.P[q][:, :2], .7), lm(st.P[q][:, :2], .15))
def w_u(b, f): w = b.wings[f['w']]; return w.u if f['side'] < 2 else w.v
def main():
    KID = Ids(); bs = slots.run(); on = os.environ.get('ONLY', '').split(); bs = {k: b for k, b in bs.items() if not on or T_[k][0] in on or str(k) in on}; E = f'{WORK}/export/fac'; os.makedirs(E, exist_ok=True); [os.remove(f'{E}/{f}') for f in os.listdir(E)]
    DRS[:] = [(*((e['f']['p0'] + e['f']['p1']) / 2), b.z0 + e['k'] * b.H, float(np.hypot(e['f']['w_'] / 2 + .3, 2.2))) for b in bs.values() for e in b.doors]
    at = Atlas()
    for pas in (0, 1):
        out = dict(walls=[], roofs=[]); blob = bytearray(); J = {}; ni = nt = 0
        for k, b in bs.items():
            st, l1, inst = build(b, at, KID, out); g = []
            if not pas: continue
            save(f'{E}/s_{k}.bin', weld(st.arrays()), dict(id=k)); save(f'{E}/l_{k}.bin', weld(l1.arrays()), dict(id=k))
            for q, r in sorted(inst.items()): a = np.array(r, '<f4'); g.append([q, len(blob), len(a)]); blob += a.tobytes(); ni += len(a)
            c = b.poly.envelope.bounds; J[k] = dict(name=b.name, use=b.use, z0=round(b.z0, 3), H=b.H, kmin=b.kmin, kmax=b.kmax, inst=g, box=[round(v, 2) for v in (c[0], c[1], b.z0 + b.kmin * b.H, c[2], c[3], b.zt + 1.2)]); nt += st.tris
        if not on: town(at, KID, out, E if pas else None)            # ONLY="101 306": 미리보기용으로 그 건물만
        if not pas: at = at.pack(); KID.fix()
    open(f'{E}/inst.dat', 'wb').write(bytes(blob)); json.dump(J, open(f'{E}/bld.json', 'w'), ensure_ascii=False); kit.export(KID.id); pickle.dump(bs, open(f'{CACHE}/bld.pkl', 'wb')); pickle.dump(out, open(f'{CACHE}/faclm.pkl', 'wb')); print('inst', ni, 'static tris', nt, 'blob MB', round(len(blob) / 1e6, 2))
def board(st, p0, p1, nn, z0, z1, dp, r, lm, back=False):
    """간판 상자. r = signs.rect, 앞면(back 이면 뒷면도)에 그림"""
    q, u0, v0, u1, v1 = r; mt = m(q); n3 = np.array([*nn, 0]); a, b = np.array([*p0, 0]), np.array([*p1, 0]); z = lambda v: np.array([0, 0, v]); f = n3 * dp; k = [(u0 + .004, v0 + .004)] * 4
    F = [([a + f + z(z0), b + f + z(z0), b + f + z(z1), a + f + z(z1)], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]), ([a + f + z(z1), b + f + z(z1), b + z(z1), a + z(z1)], k), ([a + z(z0), b + z(z0), b + f + z(z0), a + f + z(z0)], k), ([a + z(z0), a + f + z(z0), a + f + z(z1), a + z(z1)], k), ([b + f + z(z0), b + z(z0), b + z(z1), b + f + z(z1)], k)]
    if back: F.append(([b + z(z0), a + z(z0), a + z(z1), b + z(z1)], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]))
    st.quads(np.array([x[0] for x in F]), mt, np.array([x[1] for x in F])); st.L[-1][:] = lm
def shopsigns(st, a, q, nn, nb, z0, H, nf, X, Y, k0, C2, rnd):
    """길 쪽 벽: 1층 가로 간판, 위층 간판, 돌출 세로 간판"""
    from signs import rect; ln = np.hypot(*(q - a)); e = (q - a) / ln; w = ln / nb; t = 0; lm = lambda s, k: np.array([(X + (s / w) * C2) / AW, (Y + (k - k0 + .85) * C2) / AH])
    while t < nb:
        c = 2 if nb - t >= 2 and rnd.random() < .5 else 1; s0, s1 = t * w + .15, (t + c) * w - .15; h = np.clip((s1 - s0) / 6., .60, .95); W = min(s1 - s0, h * 6.6); s = (s0 + s1) / 2; board(st, a + e * (s - W / 2), a + e * (s + W / 2), nn, z0 + H - .12 - h, z0 + H - .12, .20, rect('h', rnd.randrange(30)), lm(s, 0))
        for k in range(1, min(nf, 4)):
            if rnd.random() < (.60, .38, .22)[k - 1]: h2 = .62; W2 = min(s1 - s0, h2 * 6.4); board(st, a + e * (s - W2 / 2), a + e * (s + W2 / 2), nn, z0 + k * H + .06, z0 + k * H + .06 + h2, .12, rect('h', rnd.randrange(30)), lm(s, k))
        if rnd.random() < .62:
            sx = s0 - .10; b = a + e * sx; z = z0 + H + .35
            for j in range(rnd.choice((1, 1, 2, 3))):
                if z + 1.75 > z0 + nf * H + .6: break
                board(st, b + nn * .15, b + nn * .73, -e, z, z + 1.74, .17, rect('v', rnd.randrange(16)), lm(sx + .2, 1), True); z += 1.86
        t += c
def town(at, KID, out, E):
    """캠퍼스 밖 동네 건물: 윤곽 그대로 LOD1 만"""
    from btable import B as BT; L = layout.get(); D = L['D']; rnd = __import__('random').Random(5); ch = {}; n = 0
    TS = ['brick_red', 'tile_beige', 'granite', 'white80', 'brick_brown', 'tile_white', 'dorm_old', 'granite_bg', 'white60']
    road = L['regions']['road'].buffer(1.5); shapely.prepare(road)
    for i, (g, p) in enumerate(load('building')):
        if i in BT or not g.intersects(D) or g.area < 25: continue
        g = max(polys(g), key=lambda q: q.area).simplify(.5); g = shapely.geometry.polygon.orient(g, 1.); c = np.array(g.exterior.coords); h = terrain.height(c[:, 0], c[:, 1]); nm = name(p) or ''; nf = p.get('num_floors') or (int(round(p['height'] / 3.4)) if p.get('height') else None) or (rnd.choice((2, 3, 4, 5)) if g.area < 260 else rnd.choice((4, 5, 6, 7)) if g.area < 900 else 5); H = 3.3 if g.area < 900 else 4.2; sn = 'curtain' if 'NC' in nm or '백화점' in nm else rnd.choice(TS)
        z0 = np.median(h) + .1; kmin = -int(max(0, np.ceil((z0 - h.min() - .8) / H))); key = (int(c[:, 0].mean() // 160), int(c[:, 1].mean() // 160)); l1, st = ch.setdefault(key, (MB(), MB())); wl, wp = STY[sn]['wall']; zt = z0 + nf * H; n += 1
        X0_, Y0_, X1_, Y1_ = g.bounds; rr = at.get((X1_ - X0_) * 1 + 2, (Y1_ - Y0_) * 1 + 2); uvr = lambda v: np.stack([(rr[0] + 1 + v[:, 0] - X0_) / AW, (rr[1] + 1 + v[:, 1] - Y0_) / AH], 1); out['roofs'].append((i, 0, rr, np.array([X0_, Y0_]), np.array([1., 0]), np.array([0, 1.]), X1_ - X0_, Y1_ - Y0_, zt)); out['roofs'][-1] += (1.,)
        for a, q in zip(c[:-1], c[1:]):
            ln = np.hypot(*(q - a)); 
            if ln < .4: continue
            nb = max(1, int(round(ln / 3.8))); e = (q - a) / ln; nn = np.array([e[1], -e[0]]); fl = nf - kmin; C2 = 8; X, Y = at.get(nb * C2, (fl + 1) * C2); out['walls'].append((i, X, Y, [(a + e * ln * t / nb, a + e * ln * (t + 1) / nb, nn) for t in range(nb)], z0 + kmin * H, H, fl + 1, C2))
            md = (a + q) / 2; front = ln > 3.2 and road.intersects(LineString([md + nn, md + nn * 9.5])); shop = front and g.area < 1500 and (p.get('infill') or rnd.random() < .8); gmx = terrain.height(np.array([a[0], q[0]]) + nn[0] * .5, np.array([a[1], q[1]]) + nn[1] * .5).max()
            if shop and gmx < z0 + 1.: shopsigns(st, a, q, nn, nb, z0, H, nf, X, Y, kmin, C2, rnd)
            sk = [10 + (i * 7 + int(X) + q_) % 4 for q_ in range(nb)]                # 가게 종류: 카페, 편의점, 식당, 옷 가게(두 칸에 하나)
            for t in range(nb):
                p0, p1 = a + e * ln * t / nb, a + e * ln * (t + 1) / nb; gh = terrain.height(np.array([(p0 + p1)[0] / 2 + nn[0] * .5]), np.array([(p0 + p1)[1] / 2 + nn[1] * .5]))[0]; gl = min(gh, *(min(cutz(v), float(terrain.height(*(v + nn * o)))) for v in (p0, p1) for o in (0., .5)))
                for fi, k in enumerate(range(kmin, nf)):
                    z = z0 + k * H
                    if gh > z + H - .3:                                       # 거의 묻힌 칸: 비탈 낮은 쪽이 드러나면 막힌 벽으로 채운다(난수는 쓰지 않아 다른 건물이 안 바뀐다)
                        if gl > z + H + .05: continue
                        l1.quads(quadgrid(p0, p1, z, z + H)[None], (KID[f'{sn}_blank'] % 256 / 255., .3, 2 / 255., KID[f'{sn}_blank'] // 256 / 255.), np.array([[(0, 0), (1, 0), (1, 1), (0, 1)]], float)); l1.L[-1][:] = np.array([((X + t * C2) / AW, (Y + fi * C2) / AH), ((X + (t + 1) * C2) / AW, (Y + fi * C2) / AH), ((X + (t + 1) * C2) / AW, (Y + (fi + 1) * C2) / AH), ((X + t * C2) / AW, (Y + (fi + 1) * C2) / AH)]); continue
                    s2 = 'curtain' if k == 0 and g.area < 1500 and (shop or rnd.random() < .25) else sn; kd = 'blank' if gh > z + 1 or (ln < 2.2) or (k > 0 and rnd.random() < .12) else 'win2' if rnd.random() < .3 and STY[s2].get('ac') and k > 0 else 'win'; K2 = KID[f'{s2}_{kd}']; u = np.array([((X + t * C2) / AW, (Y + fi * C2) / AH), ((X + (t + 1) * C2) / AW, (Y + fi * C2) / AH), ((X + (t + 1) * C2) / AW, (Y + (fi + 1) * C2) / AH), ((X + t * C2) / AW, (Y + (fi + 1) * C2) / AH)])
                    l1.quads(quadgrid(p0, p1, z, z + H)[None], (K2 % 256 / 255., rnd.randrange(256) / 255., (sk[t // 2] + 16 * (t % 2) + 64 if k == 0 and s2 == 'curtain' else 2) / 255., K2 // 256 / 255.), np.array([[(0, 0), (1, 0), (1, 1), (0, 1)]], float)); l1.L[-1][:] = u
            ut = np.array([(X / AW, (Y + fl * C2 + 1) / AH), ((X + nb * C2) / AW, (Y + fl * C2 + 1) / AH), ((X + nb * C2) / AW, (Y + fl * C2 + 4) / AH), (X / AW, (Y + fl * C2 + 4) / AH)]); n3 = np.array([*nn, 0]); A, Q = np.array([*a, 0]), np.array([*q, 0])
            st.quads(quadgrid(a, q, zt, zt + 1.)[None], m(wl, wp), (np.array([[(0, 0), (ln, 0), (ln, 1), (0, 1)]]) / 2.)); st.L[-1][:] = ut; st.quads(np.array([[A + n3 * .05 + [0, 0, zt + 1], Q + n3 * .05 + [0, 0, zt + 1], Q - n3 * .2 + [0, 0, zt + 1], A - n3 * .2 + [0, 0, zt + 1]], [Q - n3 * .2 + [0, 0, zt], A - n3 * .2 + [0, 0, zt], A - n3 * .2 + [0, 0, zt + 1], Q - n3 * .2 + [0, 0, zt + 1]]]), m('concrete_wall', 'offwhite')); st.L[-1][:] = np.tile(ut, (2, 1)); lo = h.min() - 1
            st.quads(quadgrid(a, q, lo, z0 + kmin * H)[None], m('concrete_wall'), np.array([[(0, 0), (ln, 0), (ln, 3), (0, 3)]]) / 3.); st.L[-1][:] = ut * [1, 0] + [0, (Y + 1) / AH]
        roofmesh(st, g, zt, m('roof_green') if rnd.random() < .7 else m('roof_grey'), uvr, 4.0)
        if g.area > 60: q = g.representative_point(); a0 = np.radians(ang_(g)); u = np.array([np.cos(a0), np.sin(a0)]); v = np.array([-u[1], u[0]]); o = np.array(q.coords[0]) - u * 1.7 - v * 2.2; obox(st, o, u, v, 3.4, 4.4, zt, zt + 2.7, m(wl, wp), uvr); obox(st, o - u * .15 - v * .15, u, v, 3.7, 4.7, zt + 2.7, zt + 2.85, m('concrete_wall'), uvr, skip='')
    for (a, b_), (l1, st) in ch.items() if E else (): save(f'{E}/tl_{a}_{b_}.bin', weld(l1.arrays()), {}); save(f'{E}/ts_{a}_{b_}.bin', weld(st.arrays()), {})
    if E: print('town', n, 'chunks', len(ch))
def ang_(g): c = np.array(g.minimum_rotated_rectangle.exterior.coords); e = np.diff(c, axis=0); k = np.argmax(np.hypot(e[:, 0], e[:, 1])); return np.degrees(np.arctan2(e[k, 1], e[k, 0]))
if __name__ == '__main__': main()
