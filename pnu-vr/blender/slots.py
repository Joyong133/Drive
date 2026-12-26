"""평면(plan) 위에 층, 칸, 방 종류, 출입구를 배정한다."""
from common import *
import plan, layout, terrain, random
from shapely.strtree import STRtree
from shapely.prepared import prep
# 방 모듈: 이름 -> (칸 수, 한글 이름)
MOD = dict(lect3=(3,'강의실'), lect2=(2,'소강의실'), lectT=(4,'대형강의실'), sem2=(2,'세미나실'), prof1=(1,'교수연구실'), grad2=(2,'대학원연구실'), wet2=(2,'실험실'), wet3=(3,'학생실험실'), elab2=(2,'전자실험실'), mlab3=(3,'기계실험실'),
  comp3=(3,'전산실습실'), off2=(2,'학과사무실'), off3=(3,'행정실'), meet2=(2,'회의실'), wc2=(2,'화장실'), store1=(1,'기자재실'), lounge2=(2,'학생휴게실'), lobby3=(3,'로비'), link1=(1,''), stair1=(1,'계단'), ev1=(1,'승강기'),
  club1=(1,'동아리방'), paint2=(2,'회화실기실'), craft3=(3,'조형실기실'), prac1=(1,'연습실'), ens3=(3,'합주실'), dorm1=(1,'호실'), dlounge2=(2,'휴게실'), laun1=(1,'세탁실'), serv1=(1,'서버실'), court3=(3,'모의법정'), read3=(3,'열람실'),
  fit3=(3,'체력단련실'), cafe2=(2,'카페'), store2=(2,'편의점'), kit2=(2,'주방'), rotc3=(3,'교육장'), mech2=(2,'기계실'), animal2=(2,'사육실'), group1=(1,'그룹스터디룸'), clean2=(2,'클린룸'))
PROG = dict(   # (모듈, 가중치)
 hum=[('lect3',4),('lect2',4),('sem2',2),('prof1',7),('off2',1),('lounge2',.6),('grad2',1.2)], lecture=[('lect3',6),('lectT',1),('lect2',3),('comp3',1.5),('sem2',1),('lounge2',.8),('off2',.6)],
 edu=[('lect3',5),('lect2',3),('prof1',5),('sem2',1.5),('off2',1),('comp3',.7)], law=[('lect3',3),('lectT',.8),('prof1',6),('sem2',2),('read3',1.2),('off2',.8),('court3',.35)], lang=[('lect2',5),('lect3',2),('comp3',1.2),('sem2',2),('prof1',3),('lounge2',1)],
 sci=[('wet2',5),('wet3',2.5),('prof1',4),('grad2',2.5),('lect3',1.3),('store1',.8),('sem2',.8),('elab2',1)], eng=[('elab2',4),('mlab3',2),('grad2',3),('prof1',5),('lect3',2),('comp3',1),('sem2',1),('off2',.6),('store1',.6),('lectT',.5)],
 research=[('prof1',8),('grad2',4),('sem2',1.6),('elab2',2),('meet2',.9),('off2',.7),('lounge2',.5)], admin=[('off3',5),('off2',3),('meet2',2),('prof1',1),('store1',.5)], student=[('club1',8),('off2',1),('meet2',1),('lounge2',1.5),('sem2',1),('store1',.6)],
 art=[('paint2',5),('craft3',2.5),('prof1',2),('lect2',1),('store1',.6),('sem2',.5)], music=[('prac1',9),('ens3',2),('prof1',3),('lect2',1.2)], it=[('comp3',4),('off2',2),('serv1',2),('meet2',1),('grad2',1)], dorm=[('dorm1',30),('dlounge2',.8)],
 rotc=[('rotc3',3),('off2',2),('store1',1.2),('lect2',1)], animal=[('animal2',4),('wet2',2),('store1',1),('prof1',1)], museum=[('off2',2),('store1',2),('meet2',1)], lib=[('group1',5),('off2',1),('store1',.7),('comp3',1)], gym=[('off2',1),('fit3',1),('store1',2),('sem2',.6)], gym2=[('store1',2),('off2',1)],
 hall=[('off2',1),('store1',1),('meet2',1)], factory=[('off2',1),('store1',2),('elab2',2)], plant=[('off2',1),('store1',2)], cafe=[('kit2',4),('store1',1),('off2',.7)], store=[('store1',1)], clean=[('clean2',3),('store1',1),('serv1',1)], tank=[('off2',1),('grad2',1),('elab2',1)], small=[('off2',1),('store1',1)])
BASE = [('mech2',3),('store1',4),('serv1',.6),('elab2',1.2),('grad2',.8)]
HALL = dict(gym='arena', gym2='gym2', hall='audit', factory='work', plant='plant', tank='tank')
def walkgeo():
    L = layout.get(); seg = [(g, c) for g, c, sc, w, f, n in L['segs'] if c != 'steps' or 1]; return L, seg
def openbands(w, use):
    """열린 평면 날개의 띠"""
    W, L = w.W, w.L
    if use == 'gym' and W > 30: return [('room',0,6.6,1),('corr',6.6,9.4,0),('hall',9.4,W-9.4,0),('corr',W-9.4,W-6.6,0),('room',W-6.6,W,-1)]
    if use in HALL: d = 5.6 if W > 17 else 4.6 if W > 13 else 0; return [('hall',0,W-d,0),('room',W-d,W,-1)] if d else [('hall',0,W,0)]
    if use == 'clean' or use == 'small' and W < 9: return plan.mkbands(w, 'eng') if use == 'clean' else [('one',0,W,0)]
    d = 6.4 if W > 24 else 5.4 if W > 14.5 else 4.6 if W > 12.4 else 0
    return ([('room',0,d,1),('open',d,W,0)] if w.v[1] < 0 else [('open',0,W-d,0),('room',W-d,W,-1)]) if d else [('open',0,W,0)]
def grid(w, i, b, others):
    """띠 i 의 칸 경계. 반환 [(s0,s1,고정종류|None)]"""
    x = w.bands[i]; hard = sorted((max(0., a), min(w.L, c)) for j, a, c in w.links if j == i); H = []
    for a, c in hard:
        if H and a < H[-1][1] + .6: H[-1] = (H[-1][0], max(H[-1][1], c))
        else: H.append((a, c))
    H = [(0. if a < 1.1 else a, w.L if c > w.L - 1.1 else c) for a, c in H]; soft = []
    if i in (0, len(w.bands) - 1):
        t = 0 if i == 0 else w.W
        for o in others:
            for q in np.array(o.poly.exterior.coords)[:4]:
                s, tt = w.st(q)
                if abs(tt - t) < .8 and 2 < s < w.L - 2: soft.append(s)
    out = []; cur = 0.
    def fill(a, c):
        if c - a < .9: 
            if c - a > .05: out.append((a, c, 'dead'))
            return
        if c - a < 2.3: out.append((a, c, 'dead')); return
        p = [a]
        for s in sorted(soft):
            if s - p[-1] > 2.4 and c - s > 2.4: p.append(s)
        p.append(c); bw = 3.4 if b.use == 'dorm' else 4.0
        for u, v in zip(p[:-1], p[1:]):
            n = max(1, int(round((v - u) / bw))); g = np.linspace(u, v, n + 1); out.extend((g[k], g[k + 1], None) for k in range(n))
    for a, c in H: fill(cur, a); out.append((a, c, 'link')); cur = c
    fill(cur, w.L); return out
def assign(b, L, seg, tree, allpoly):
    rnd = random.Random(b.id); b.wings = [w for w in b.wings]; W = b.wings
    for w in W:
        if w.open: w.bands = openbands(w, b.use)
    if any(w.open for w in W): b.adj = plan.connect(b)
    for w in W: w.grid = {i: grid(w, i, b, [o for o in W if o is not w]) for i, x in enumerate(w.bands) if x[0] in ('room', 'core')}; w.poly2 = w.poly
    r = .15 if b.man else .02; b.poly = unary_union([w.poly.buffer(r, join_style=2) for w in W]).buffer(-r, join_style=2); b.gpoly = unary_union([w.poly.buffer(r, join_style=2) for w in W if not w.pas]).buffer(-r, join_style=2)          # gpoly: 땅에 닿는 윤곽(필로티 제외)
    # --- 외벽 칸: (날개, 면, a0, a1, 띠번호) 면 0:t=0 1:t=W 2:s=0 3:s=L
    b.fb = []
    for wi, w in enumerate(W):
        ob = prep(unary_union([o.poly.buffer(.12, join_style=2) for o in W if o is not w and not o.pas])) if len(W) > 1 else None; n = len(w.bands); pv = [o.poly.buffer(.12, join_style=2) for o in W if o is not w and o.pas]; pv = prep(unary_union(pv)) if pv else None
        for side in (range(4) if not plan.ispol(w) else range(4, 4 + len(w.E))):
            iv = []
            if side > 3:
                if side - 4 in w.jn: continue
                l = w.side(side)[3]; m = max(1, int(round(l / 4))); g = np.linspace(0, l, m + 1); iv = [(g[k], g[k + 1], 0) for k in range(m)]
            elif side < 2:
                i = 0 if side == 0 else n - 1; x = w.bands[i]
                if i in w.grid: iv = [(a, c, i) for a, c, _ in w.grid[i]]
                else: m = max(1, int(round(w.L / 4))); g = np.linspace(0, w.L, m + 1); iv = [(g[k], g[k + 1], i) for k in range(m)]
            else:
                for i, x in enumerate(w.bands): m = 1 if x[0] == 'corr' else max(1, int(round((x[2] - x[1]) / 4))); g = np.linspace(x[1], x[2], m + 1); iv += [(g[k], g[k + 1], i) for k in range(m)]
            for a, c, i in iv:
                f = lambda q, o: w.at(side, q, o); N = w.side(side)[2]; run = [(a, c, False)]
                if ob is not None and b.man:                     # 옆 날개에 가려지지 않은 부분만 남긴다
                    q = np.linspace(a, c, 61); o = [Point(f(v, .25)) for v in (q[:-1] + q[1:]) / 2]; o = [2 if ob.contains(v) else 1 if pv and pv.contains(v) else 0 for v in o]; run = []      # 2: 옆 날개, 1: 필로티(뚫린 층에만 벽)
                    for v0, v1, h in zip(q[:-1], q[1:], o):
                        if h == 2: continue
                        if run and abs(run[-1][1] - v0) < 1e-6 and run[-1][3] == h: run[-1] = (run[-1][0], v1, True, h)
                        else: run.append((v0, v1, True, h))
                    run = [(a, c, False, o[0])] if len(set(o)) == 1 and o[0] < 2 else [r for r in run if r[1] - r[0] > .3]
                elif ob is not None:
                    ins = np.mean([ob.contains(Point(f(q, .25))) for q in np.linspace(a, c, 7)[1:-1]])
                    if ins > .55: continue
                for a, c, tr, *on in run:
                    P0, P1 = f(a, 0), f(c, 0); rt = np.array([-N[1], N[0]])          # 밖에서 볼 때 오른쪽
                    if np.dot(P1 - P0, rt) < 0: P0, P1 = P1, P0
                    b.fb.append(dict(w=wi, side=side, a=a, c=c, band=i, p0=P0, p1=P1, n=N, w_=float(np.hypot(*(P1 - P0))), **(dict(trim=True) if tr else {}), **(dict(only=True) if on and on[0] else {})))
    for f in b.fb: m = (f['p0'] + f['p1']) / 2; q = np.array([m + f['n'] * o for o in (.6, 1.6)]); h = terrain.height(q[:, 0], q[:, 1]); f['g'] = float(h[0]); f['g2'] = float(h[1])
    # --- 정문 고르기
    best = None
    for f in b.fb:
        w = W[f['w']]; m = (f['p0'] + f['p1']) / 2
        if w.bands[0][0] == 'poly' or f.get('trim') or f.get('only') or w.pas or w.bands[0][0] == 'one' and len(W) > 1 and b.use != 'small': continue
        if f['w_'] < 2.2: continue
        j = tree.nearest(Point(m + f['n'] * 2)); g = seg[j][0]; d = g.distance(Point(m)); q = np.array(shapely.ops.nearest_points(g, Point(m))[0].coords[0]); dr = q - m; dd = np.hypot(*dr) + 1e-6; face = np.dot(dr / dd, f['n'])
        blk = LineString([m + f['n'] * .8, q]).crosses(allpoly) if dd > 1.5 else False
        near = LineString([m + f['n'] * .8, m + f['n'] * 3.]).intersects(allpoly)      # 코앞이 다른 건물이면 피한다
        kind = w.bands[f['band']][0]; mid = abs((f['a'] + f['c']) / 2 / (w.L if f['side'] < 2 else w.W) - .5)
        cost = d + (12 if face < .3 else 0) + (40 if blk else 0) + (30 if near else 0) + mid * 14 + (9 if f['side'] > 1 and kind != 'corr' else 0) + (-3 if seg[j][1] in plan.layout.CAR else 0) - min(w.L, 60) * .12 + (6 if kind == 'hall' else 0)
        if best is None or cost < best[0]: best = (cost, f)
    b.main = best[1]; gs = np.array([f['g'] for f in b.fb]); b.z0 = b.main['g2'] + .30; zmin, zmax = gs.min(), gs.max(); H = b.H
    dn = max(0, int(np.ceil((b.z0 - zmin - 1.3) / H))); b.kmin = -max(b.nb, dn) if b.use not in ('small',) else 0; b.kmax = max(b.nf - 1 - max(0, dn - b.nb), int(np.ceil((zmax - b.z0) / H - .15)), 0)
    if b.use in ('small', 'store', 'gym2', 'plant'): b.kmin = 0; b.kmax = max(b.nf - 1, 0)
    b.floors = list(range(b.kmin, b.kmax + 1)); ps = [w for w in W if w.pas]
    if ps:                                               # 필로티: 길 위로 2.6 m 가 비도록 걸리는 층을 비운다
        q = np.concatenate([[w.p(s, t) for s in np.linspace(.5, w.L - .5, 7) for t in np.linspace(.3, w.W - .3, 9)] for w in ps]); h = terrain.height(q[:, 0], q[:, 1]); vf = frozenset(k for k in b.floors if b.z0 + (k + 1) * H > h.min() + .8 and b.z0 + k * H < h.max() + 2.6); print('필로티', b.id, '빈 층', sorted(vf), '바닥', round(float(h.min()), 2), round(float(h.max()), 2), '문턱', round(b.z0, 2))
        for w in W: w.vf = vf
    comp = plan.comps(b); b.comp = [next(i for i, c in enumerate(comp) if wi in c) for wi in range(len(W))]
    # --- 부출입구: 복도 끝/긴 면에서 바닥 높이가 어느 층과 맞는 곳
    b.doors = [dict(f=b.main, k=0, main=True)]; cand = []
    for f in b.fb:                                       # 필로티 쪽 복도 끝에는 계단을 놓고 문을 낸다
        if f.get('only') and not f.get('trim') and W[f['w']].bands[f['band']][0] == 'corr' and f['side'] > 1: b.doors += [dict(f=f, k=k, main=False) for k in W[f['w']].vf if -.12 < b.z0 + k * H - f['g2'] < 1.9]
    for f in b.fb:
        w = W[f['w']]; kd = w.bands[f['band']][0]
        if f is b.main or f['w_'] < 1.8 or w.bands[0][0] == 'poly' or f.get('trim') or w.bands[0][0] == 'one' and len(W) > 1: continue
        for k in b.floors:
            dz = b.z0 + k * H - f['g2']
            if -.12 < dz < .95 and here(b, f, k):
                j = tree.nearest(Point((f['p0'] + f['p1']) / 2)); d = seg[j][0].distance(Point((f['p0'] + f['p1']) / 2)); cand.append((d + (0 if kd == 'corr' and f['side'] > 1 else 9 if f['side'] < 2 else 25) + abs(dz) * 6, id(f), f, k))
    for co in sorted(cand, key=lambda r: r[0]):
        f, k = co[2], co[3]; m = (f['p0'] + f['p1']) / 2
        if len(b.doors) >= (5 if b.foot.area > 2500 else 4 if b.foot.area > 900 else 2) or co[0] > 60: break
        if all(np.hypot(*(m - (e['f']['p0'] + e['f']['p1']) / 2)) > (18 if e['k'] == k else 9) for e in b.doors): b.doors.append(dict(f=f, k=k, main=False))
    for ci in range(len(comp)):                          # 따로 떨어진 덩어리도 문이 하나는 있어야 한다
        if not any(b.comp[e['f']['w']] == ci for e in b.doors) and any(W[i].bands[0][0] != 'one' for i in comp[ci]):
            c2 = [r for r in cand if b.comp[r[2]['w']] == ci]
            if c2: r = min(c2, key=lambda r: r[0]); b.doors.append(dict(f=r[2], k=r[3], main=False))
    for ci in range(len(comp)):                          # 외딴 작은 채
        if all(W[i].bands[0][0] == 'one' for i in comp[ci]) and len(W) > 1 and not any(b.comp[e['f']['w']] == ci for e in b.doors):
            c3 = [(abs(b.z0 + k * H - f['g2'] - .2) - f['w_'] * .1, id(f), f, k) for f in b.fb if b.comp[f['w']] == ci and f['w_'] > 2.2 for k in b.floors if here(b, f, k) and -.5 < b.z0 + k * H - f['g2'] < 1.6]
            if c3: r = min(c3); b.doors.append(dict(f=r[2], k=r[3], main=False))
    fixed(b, rnd); corelinks(b); rooms(b, rnd); through(b); b.fx = gaps(b); return b
def gaps(b):
    """윤곽선에서 벽 칸이 덮지 않는 자투리(옆 날개에 절반 넘게 가린 칸은 통째로 빠진다). 바깥 면만 있으면 되므로 b.fb 와 따로 둔다"""
    R = []; W = b.wings; F = [f for f in b.fb if not f.get('only')]
    for P in polys(b.poly.buffer(.25, join_style=2).buffer(-.25, join_style=2)):          # 날개 사이 50 cm 아래 틈은 양 끝을 막는다
        P = shapely.geometry.polygon.orient(P.simplify(.02))
        for r in [P.exterior, *[i for i in P.interiors if Polygon(i).area > 2]]:
            c = np.array(r.coords)
            for a, e in zip(c[:-1], c[1:]):
                l = np.hypot(*(e - a)); d = (e - a) / l; N = np.array([d[1], -d[0]]); I = []; v = 0.
                for f in F:
                    if np.dot(f['n'], N) > .95 and abs(np.dot(f['p0'] - a, N)) < .25 and abs(np.dot(f['p1'] - a, N)) < .25: I.append((*sorted((np.dot(f['p0'] - a, d), np.dot(f['p1'] - a, d))), f))
                def free(lo, hi, J):                                    # [lo, hi] 에서 J 가 덮지 않는 구간
                    v = lo; r = []
                    for s, t, _ in sorted(J, key=lambda q: q[0]) + [(hi, hi, None)]:
                        if min(s, hi) - v > .015: r.append((v, min(s, hi)))
                        v = max(v, t)
                    return r
                for ks, J in [(None, free(0., l, I))] + [(f['thru'], free(max(s, 0.), min(t, l), [q for q in I if q[2] is not f])) for s, t, f in I if f.get('thru')]:       # 통로로 비운 칸이 옆 날개보다 넓으면 남는 만큼
                    for v, s in J:
                        p0, p1 = a + d * v, a + d * s; m = (p0 + p1) / 2; D = [w.poly.exterior.distance(Point(m)) + (.1 if w.pas else 0) for w in W]; h = terrain.height(*(m + np.outer((.6, 1.6), N)).T); R.append(dict(w=int(np.argmin(D)), side=-1, p0=p0, p1=p1, n=N, w_=float(s - v), g=float(h[0]), g2=float(h[1]), ks=ks))
    return R
def here(b, f, k):
    """외벽 칸 f 가 층 k 에 있는가(필로티)"""
    w = b.wings[f['w']]; return k in w.vf if f.get('only') else w.here(k)
def through(b):
    """날개 사이 통로 자리에 남은 바깥벽 칸은 비운다: f['thru'] = 그 칸을 비울 층"""
    for k in b.floors:
        C = [(wi, g, g0, g1) for wi, w in enumerate(b.wings) if w.here(k) for g, g0, g1 in w.gate] + [(wi, 2 + e, x[1], x[2]) for wi, w in enumerate(b.wings) if w.here(k) for e, t0 in w.ends(k) for x in w.bands if x[0] == 'corr' and abs(x[1] - t0) < 1e-6]
        for wi, i, j, n, md in b.slots.get(k, []):
            if md != 'link1': continue
            w = b.wings[wi]; x = w.bands[i]; far = x[2] if x[3] < 0 else x[1]; G = w.grid[i]; a, c = G[j][0], G[j + n - 1][1]
            if (far < .01 or far > w.W - .01) and any(v[0] == i and abs((v[1] + v[2] - a - c) / 2) < 1 for v in w.links): C.append((wi, 0 if far < .01 else 1, a, c))
        S = [LineString([b.wings[wi].at(sd, a), b.wings[wi].at(sd, c)]) for wi, sd, a, c in C]
        for (wi, sd, a, c), L in zip(C, S):
            if not any(q[0] != wi and Q.distance(L) < 1. and Q.buffer(1.).intersection(L).length > .8 for q, Q in zip(C, S)): continue
            for f in b.fb:
                if f['w'] == wi and f['side'] == sd and min(c, f['c']) - max(a, f['a']) > .35: f.setdefault('thru', set()).add(k)
def fixed(b, rnd):
    """계단/승강기/화장실: 모든 층 같은 자리"""
    nfl = len(b.floors); b.stairs = []; b.evs = []; mz = (b.main['p0'] + b.main['p1']) / 2
    for w in b.wings: w.fix = {i: [g[2] for g in G] for i, G in w.grid.items()}
    for e in b.doors:                                    # 방 띠를 뚫는 출입 통로는 그 층만
        w = b.wings[e['f']['w']]; i = e['f']['band']; e['slot'] = None
        if i in w.grid and e['f']['side'] < 2: j = next(j for j, g in enumerate(w.grid[i]) if abs(g[0] - e['f']['a']) < .01); e['slot'] = (i, j)
    dslots = {(id(b.wings[e['f']['w']]),) + e['slot'] for e in b.doors if e['slot']}
    cs = {c for c in b.comp}; evc = set()
    for c in cs:
        Wc = [w for i, w in enumerate(b.wings) if b.comp[i] == c and w.grid and w.bands[0][0] != 'one' and not w.pas]
        if not Wc: continue
        pts = [w.p(s, (x[1] + x[2]) / 2) for w in Wc for x in w.bands if x[0] in ('corr', 'open', 'hall') for s in np.arange(2, w.L, 4)]; pts = np.array(pts) if pts else np.zeros((0, 2)); cov = np.zeros(len(pts), bool); cand = []
        for w in Wc:
            for i, G in w.grid.items():
                for j, g in enumerate(G):
                    d = w.bands[i][2] - w.bands[i][1]
                    if g[2] is None and 2.6 < g[1] - g[0] < 5.6 and d > 4.4 and (id(w), i, j) not in dslots:
                        q = w.p((g[0] + g[1]) / 2, sum(w.bands[i][1:3]) / 2); ed = min(g[0], w.L - g[1]); cand.append((w, i, j, q, ed, (-6 if w.bands[i][0] == 'core' else 0) + (3 if ed > 1 else 0) + (2 if w.v[1] * (1 if i else -1) < 0 else 0)))
        k = 0
        while cand and (not cov.all() if len(pts) else k < 1) and k < 6:
            def sc(r): n = ((np.hypot(*(pts - r[3]).T) < 32) & ~cov).sum() if len(pts) else 1; return n * 1.0 - r[5] - (np.hypot(*(r[3] - mz)) * .12 if k == 0 else 0)
            r = max(cand, key=sc)
            if len(pts) and ((np.hypot(*(pts - r[3]).T) < 32) & ~cov).sum() < 2 and k: break
            if nfl < 2:                                      # 단층: 계단 없이 화장실만
                w, i, j = r[:3]; F = w.fix[i]; G = w.grid[i]; ok = lambda q: 0 <= q < len(F) and F[q] is None and (id(w), i, q) not in dslots and G[q][1] - G[q][0] > 2.6
                for sg in (1, -1):
                    if w.bands[i][2] - w.bands[i][1] > 4.4 and ok(j) and ok(j + sg): F[j] = F[j + sg] = 'wc2'; break
                break
            w, i, j = r[:3]; w.fix[i][j] = 'stair1'; b.stairs.append((b.wings.index(w), i, j)); cov |= np.hypot(*(pts - r[3]).T) < 32 if len(pts) else False
            F = w.fix[i]; G = w.grid[i]; ok = lambda q: 0 <= q < len(F) and F[q] is None and (id(w), i, q) not in dslots and G[q][1] - G[q][0] > 2.6
            sg = 1 if j < len(F) / 2 else -1; q = j + sg
            if b.nf >= 3 and c not in evc and k < 4:
                if ok(q): F[q] = 'ev1'; b.evs.append((b.wings.index(w), i, q)); q += sg; evc.add(c)
                elif ok(j - sg): F[j - sg] = 'ev1'; b.evs.append((b.wings.index(w), i, j - sg)); evc.add(c)
            if b.use != 'dorm' and k < 3 and w.bands[i][2] - w.bands[i][1] > 4.4:
                if ok(q) and ok(q + sg): F[q] = F[q + sg] = 'wc2'
            cand = [r2 for r2 in cand if r2[0].fix[r2[1]][r2[2]] is None and np.hypot(*(r2[3] - r[3])) > 15]; k += 1
        if any(w.pas for w in b.wings):                  # 필로티로 갈라진 덩어리마다 계단이 하나는 있어야 한다
            import networkx as nx; g_ = nx.Graph(); g_.add_nodes_from(i for i, w in enumerate(b.wings) if not w.pas); g_.add_edges_from(e for e in b.adj if not b.wings[e[0]].pas and not b.wings[e[1]].pas)
            for cc in nx.connected_components(g_):
                if any(s[0] in cc for s in b.stairs): continue
                c2 = [r for r in cand if b.wings.index(r[0]) in cc and r[0].fix[r[1]][r[2]] is None]
                if c2: r = max(c2, key=lambda r: -r[5]); r[0].fix[r[1]][r[2]] = 'stair1'; b.stairs.append((b.wings.index(r[0]), r[1], r[2])); print('  계단 추가', b.id, r[0].id, r[1:3])
                else: print('  계단 없는 덩어리', b.id, sorted(cc))
def corelinks(b):
    """복도가 두 줄인 날개: 가운데 띠를 가로지르는 통로"""
    for w in b.wings:
        for i, x in enumerate(w.bands):
            if x[0] != 'core' or i in (0, len(w.bands) - 1) or w.bands[i - 1][0] != 'corr' or w.bands[i + 1][0] != 'corr': continue
            F, G = w.fix[i], w.grid[i]; want = [.5] if w.L < 38 else [.22, .78]; have = [(G[j][0] + G[j][1]) / 2 for j in range(len(F)) if F[j] == 'link']
            for q in want:
                if any(abs(h - q * w.L) < w.L * .3 for h in have): continue
                C = [j for j in range(len(F)) if F[j] is None and G[j][1] - G[j][0] > 2.3]
                if not C:
                    P = [j for j in range(len(F) - 1) if F[j] == F[j + 1] == 'wc2']
                    if not P: continue
                    j = P[0]; F[j] = 'link'; F[j + 1] = 'store1'; have.append((G[j][0] + G[j][1]) / 2); continue
                j = min(C, key=lambda j: abs((G[j][0] + G[j][1]) / 2 - q * w.L)); F[j] = 'link'; have.append((G[j][0] + G[j][1]) / 2)
def rooms(b, rnd):
    """층별 슬롯: (날개, 띠, 첫칸, 칸수, 모듈)"""
    b.slots = {}; base = PROG[b.use]
    for k in b.floors:
        S = []; b.slots[k] = S
        for wi, w in enumerate(b.wings):
            if not w.here(k): continue
            for i, G in w.grid.items():
                F = list(w.fix[i])
                for e in b.doors:
                    if e['k'] == k and e['slot'] and e['f']['w'] == wi and e['slot'][0] == i:
                        j = e['slot'][1]; F[j] = 'vest'
                        if e['main'] and b.use not in ('small',):
                            for q in (j - 1, j + 1):
                                if 0 <= q < len(F) and F[q] is None: F[q] = 'vest'
                j = 0
                while j < len(F):
                    f = F[j]; n = 1
                    if f is None:
                        while j + n < len(F) and F[j + n] is None: n += 1
                        fill(b, k, wi, i, j, n, S, rnd, base)
                    else:
                        while f in ('vest', 'wc2') and j + n < len(F) and F[j + n] == f: n += 1
                        S.append((wi, i, j, n, {'link': 'link1', 'vest': 'lobby3' if n > 1 else 'link1'}.get(f, f)))
                    j += n
def fill(b, k, wi, i, j, n, S, rnd, base):
    w = b.wings[wi]; core = w.bands[i][0] == 'core'; d = w.bands[i][2] - w.bands[i][1]; und = k < 0 and all(f['g'] > b.z0 + k * b.H + 1.5 for f in b.fb if f['w'] == wi)
    P = BASE if und else base; e = j + n
    while j < e:
        r = e - j; o = [(m, q) for m, q in P if MOD[m][0] <= r and not (m in ('prof1', 'group1', 'prac1', 'club1') and d > 8.7 and rnd.random() < .5) and not (m == 'lectT' and (d < 7 or core)) and not (core and m in ('prof1', 'dorm1', 'lect3') and rnd.random() < .7)]
        if not o: o = [('store1', 1)]
        m = rnd.choices([a for a, _ in o], [q for _, q in o])[0]; c = MOD[m][0]; S.append((wi, i, j, c, m)); j += c
        if m in ('prof1', 'club1', 'prac1', 'dorm1'):          # 같은 종류를 이어서
            q = rnd.randint(1, 5)
            while q and j < e: S.append((wi, i, j, 1, m)); j += 1; q -= 1
def run():
    L, seg = walkgeo(); bs = plan.allb(); tree = STRtree([g for g, _ in seg]); allp = unary_union([g for g, p in load('building') if g.intersects(L['D'])]).buffer(-.5)
    return {k: assign(b, L, seg, tree, allp) for k, b in bs.items()}
CM = dict(lect='#8fc1e8', sem='#a9d6f5', prof='#f5cfa0', grad='#f0b98a', wet='#9fe0c0', elab='#86cfae', mlab='#79bda0', comp='#b8b0ee', off='#e8dd9a', meet='#d9cf8a', wc='#7fd6e0', store='#c8c8c8', lounge='#f3a8c0', lobby='#ff7a6b', link='#ff7a6b', stair='#7a7a7a', ev='#444', dead='#eee', dorm='#f5cfa0', group='#a9d6f5', club='#f5cfa0')
def drawfloor(b, k, a):
    for w in b.wings:
        for i, x in enumerate(w.bands):
            if i not in w.grid: q = [w.p(0, x[1]), w.p(w.L, x[1]), w.p(w.L, x[2]), w.p(0, x[2])]; a.fill(*np.array(q).T, fc=plan.CB.get(x[0], '#efe'), ec='k', lw=.3)
    for wi, i, j, n, m in b.slots[k]:
        w = b.wings[wi]; x = w.bands[i]; G = w.grid[i]; s0, s1 = G[j][0], G[j + n - 1][1]; q = [w.p(s0, x[1]), w.p(s1, x[1]), w.p(s1, x[2]), w.p(s0, x[2])]
        a.fill(*np.array(q).T, fc=next((c for p, c in CM.items() if m.startswith(p)), '#fff'), ec='k', lw=.4)
    for e in b.doors:
        m = (e['f']['p0'] + e['f']['p1']) / 2; a.plot(*m, 'v' if e['main'] else 'o', c='r' if e['k'] == k else '#999', ms=5 if e['main'] else 3)
    a.set_aspect('equal'); a.axis('off'); a.set_title(f'{b.id} {b.use} {k}F [{b.kmin}..{b.kmax}] st{len(b.stairs)} ev{len(b.evs)} d{len(b.doors)}', fontsize=7)
if __name__ == '__main__':
    import time, pickle; t = time.time(); bs = run(); print(round(time.time() - t, 1), 's'); pickle.dump(bs, open(f'{CACHE}/bld.pkl', 'wb'))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from collections import Counter
    ks = [k for k in bs if bs[k].foot.area > 240]; c = 10; r = (len(ks) + c - 1) // c; fig, ax = plt.subplots(r, c, figsize=(23, 2.3 * r)); ax = ax.ravel(); [a.axis('off') for a in ax]
    for a, k in zip(ax, ks): drawfloor(bs[k], 0, a)
    fig.tight_layout(pad=.2); fig.savefig('/tmp/shots/floors.png', dpi=72)
    n = Counter(s[4] for b in bs.values() for S in b.slots.values() for s in S); print(sum(n.values()), 'slots', n.most_common()); print('bays', sum(len(b.fb) * len(b.floors) for b in bs.values()), 'nostair', [k for k, b in bs.items() if not b.stairs and len(b.floors) > 1], 'floors', sum(len(b.floors) for b in bs.values()))
