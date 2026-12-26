"""외벽 칸 모듈 LOD0. 폭 4 m(복도 끝은 2.6 m) x 높이 3.6 m, 벽면 y=0, 건물 안쪽이 +y, 밖에서 볼 때 x 가 오른쪽.
o = 바깥에서 보는 면(FACADE 재질), i = 안에서 보는 면(INTERIOR 재질)
COLOR.r = 1(255) 이면 유리: g=색조, a=창 번호. CUSTOM = 홈 표면이 하늘을 보는 개구부(x0,x1,z0,z1)"""
from common import *
from meshlib import *
from mats import IDX, SIZE, PNAME
F, N_ = IDX['facade'], IDX['interior']; BH = 3.6; T = .30
def m(l, p='none', l2=None, w=0.): return (F[l] / 255., F[l2 or l] / 255., w, PNAME[p] / 255.)
def n(l, p='none'): return (N_[l] / 255., N_[l] / 255., 0., PNAME[p] / 255.)
def wuv(P, l, S=SIZE['facade'], bw=4.0):
    """칸/층 경계에서 이어지도록 정수 배 타일링"""
    s = S[l]; nu = max(1, round(bw / s)); nv = max(1, round(BH / s)); return np.stack([P[..., 0] / bw * nu, P[..., 2] / BH * nv], -1)
class K:
    def __init__(s, bw=4.0): s.o = MB(); s.i = MB(); s.bw = bw; s.pane = 0; s.holes = []; s.doors = []
    def wall(s, holes, l, p='none', y=0., z0=0., z1=BH, x0=0., x1=None, mb=None, inner=False):
        """구멍 뚫린 벽"""
        x1 = s.bw if x1 is None else x1; X = sorted({x0, x1, *[h[0] for h in holes], *[h[1] for h in holes]}); Z = sorted({z0, z1, *[h[2] for h in holes], *[h[3] for h in holes]})
        X = [v for v in X if x0 - 1e-6 <= v <= x1 + 1e-6]; Z = [v for v in Z if z0 - 1e-6 <= v <= z1 + 1e-6]
        for a, b in zip(Z[:-1], Z[1:]):
            run = None; R = []
            for c, d in zip(X[:-1], X[1:]):
                if any(h[0] < (c + d) / 2 < h[1] and h[2] < (a + b) / 2 < h[3] for h in holes): run = None; continue
                if run is None: run = [c, d]; R.append(run)
                else: run[1] = d
            for c, d in R:
                q = np.array([(c, y, a), (d, y, a), (d, y, b), (c, y, b)], float)
                if inner: s.i.face(q, n(l, p), (0, 1, 0), np.stack([q[:, 0], q[:, 2]], 1) / SIZE['interior'][l])
                else: s.o.face(q, m(l, p), (0, -1, 0), wuv(q, l, bw=s.bw))
    def reveal(s, h, y0, y1, l, p='none', inner=False, sides='LRBT'):
        x0, x1, z0, z1 = h; Q = dict(L=([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (1, 0, 0)), R=([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (-1, 0, 0)),
            B=([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, 1)), T=([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, -1)))
        S = SIZE['interior' if inner else 'facade'][l]
        for k in sides:
            q, o = Q[k]; q = np.array(q, float); uv = np.stack([q[:, 0] + q[:, 1], q[:, 2] + (q[:, 1] if k in 'BT' else 0)], 1) / S; (s.i if inner else s.o).face(q, n(l, p) if inner else m(l, p), o, uv, None if inner else (x0, x1, z0, z1))
    def bar(s, lo, hi, p='none', l='metal_paint', hole=None, back=False, skip=''):
        """프레임 막대. 바깥 면은 o, 안쪽 면은 i"""
        s.o.box(lo, hi, m(l, p), skip='Y' + skip, us=.5, K=hole)
        if back: s.i.box(lo, hi, n('plastic', p), skip='y' + skip, us=.5)
    def glass(s, x0, x1, z0, z1, y, tint, hole):
        s.pane += 1; q = np.array([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], float); s.o.face(q, (1., tint / 255., 0., (s.pane % 64) / 255.), (0, -1, 0), np.stack([q[:, 0] / s.bw, q[:, 2] / BH], 1), hole)
    def win(s, h, cols=2, rows=(1.,), d=.14, fc='silver', tint=0, slide=True, rl='metal_paint', rp='none', fw=.05, sill=None, head=None, inner=True, mull=.05, back=True, fd=.07, silldepth=.05):
        x0, x1, z0, z1 = h; s.holes.append(h); s.reveal(h, 0, d, rl, rp); y1 = d + fd
        b = lambda lo, hi, sk='': s.bar(lo, hi, fc, hole=h, back=back, skip=sk)
        b((x0, d, z0), (x0 + fw, y1, z1), 'x'); b((x1 - fw, d, z0), (x1, y1, z1), 'X'); b((x0 + fw, d, z0), (x1 - fw, y1, z0 + fw), 'zxX'); b((x0 + fw, d, z1 - fw), (x1 - fw, y1, z1), 'ZxX')
        zz = np.r_[0, np.cumsum(rows)] / sum(rows) * (z1 - z0 - 2 * fw) + z0 + fw; xx = np.linspace(x0 + fw, x1 - fw, cols + 1)
        for r in range(len(rows)):
            if r: b((x0 + fw, d + .005, zz[r] - mull / 2), (x1 - fw, y1, zz[r] + mull / 2), 'xX')
            for c in range(cols):
                a0, a1 = xx[c], xx[c + 1]; c0, c1 = zz[r] + (mull / 2 if r else 0), zz[r + 1] - (mull / 2 if r < len(rows) - 1 else 0)
                if slide and r == 0:
                    yy = d + (.012 if c % 2 else .036); ov = .022; e0 = a0 - (ov if c else 0); e1 = a1 + (ov if c < cols - 1 else 0); w = .042
                    for lo, hi, sk in (((e0, yy, c0), (e0 + w, yy + .024, c1), ''), ((e1 - w, yy, c0), (e1, yy + .024, c1), ''), ((e0 + w, yy, c0), (e1 - w, yy + .024, c0 + w), 'xXz'), ((e0 + w, yy, c1 - w), (e1 - w, yy + .024, c1), 'xXZ')): b(lo, hi, sk)
                    s.glass(e0 + w, e1 - w, c0 + w, c1 - w, yy + .012, tint, h)
                else:
                    if c: b((a0 - mull / 2, d + .005, c0), (a0 + mull / 2, y1, c1), 'zZ')
                    s.glass(a0 + (mull / 2 if c else 0), a1 - (mull / 2 if c < cols - 1 else 0), c0, c1, d + .03, tint, h)
        if sill: l, p, pr = sill; s.o.box((x0 - .06, -pr, z0 - silldepth), (x1 + .06, .02, z0), m(l, p), skip='Y', us=.5)
        if head: l, p, pr = head; s.o.box((x0 - .06, -pr, z1), (x1 + .06, .02, z1 + .08), m(l, p), skip='Y', us=.5)
        if inner: s.reveal(h, y1, T, 'wall', inner=True, sides='LRT'); s.i.box((x0 - .04, y1, z0 - .03), (x1 + .04, T + .04, z0 + .002), n('marble'), skip='yz' if False else 'y', us=.4)
    def inner(s, fcu=False, blind=True):
        """안쪽 벽면"""
        H = [h for h in s.holes]; s.wall(H, 'wall', y=T, inner=True)
        s.i.box((0, T, 0), (s.bw, T + .012, .09), n('plastic', 'dgrey'), skip='yzxX', us=1)
        if blind:
            for h in H:
                if h[1] - h[0] > .8 and h[3] - h[2] > .8: s.i.box((h[0] - .03, T, h[3] - .02), (h[1] + .03, T + .07, h[3] + .07), n('plastic', 'offwhite'), skip='y', us=1)
        if fcu and H: s.i.box((.55, T, .06), (s.bw - .55, T + .24, .70), n('plastic', 'offwhite'), skip='y', us=1); s.i.box((.65, T + .03, .70), (s.bw - .65, T + .17, .705), n('metal', 'dgrey'), skip='yz', us=4)
def acunit(s, x, z):
    """실외기 + 받침 + 배관"""
    o = s.o; c = m('metal_paint', 'offwhite'); o.box((x, -.42, z), (x + .82, -.10, z + .60), c, us=.5); g = m('metal_paint', 'dgrey')
    o.cyl((x + .33, -.425, z + .30), (x + .33, -.43, z + .30), .235, g, 14); o.cyl((x + .33, -.432, z + .30), (x + .33, -.436, z + .30), .05, c, 8)
    for a in range(6): t = a * np.pi / 6; d = np.array([np.cos(t), 0, np.sin(t)]) * .235; o.cyl(np.array([x + .33, -.436, z + .30]) - d, np.array([x + .33, -.436, z + .30]) + d, .004, c, 3, caps=False)
    for u in (x + .1, x + .68): o.box((u, -.44, z - .05), (u + .035, 0, z), g, us=1); o.box((u, -.03, z - .4), (u + .035, 0, z), g, us=1)
    o.cyl((x + .86, -.05, z + .2), (x + .86, -.05, z + 1.5), .03, m('metal_paint', 'white'), 6); o.cyl((x + .8, -.12, z + .2), (x + .86, -.05, z + .2), .03, m('metal_paint', 'white'), 6)
def louver(s, h, d=.1, p='grey'):
    s.holes.append(h) if False else None; x0, x1, z0, z1 = h; s.reveal(h, 0, d + .06, 'metal_paint', p); k = int((z1 - z0) / .09)
    for i in range(k): z = z0 + (i + .5) * (z1 - z0) / k; q = [(x0, d - .02, z - .05), (x1, d - .02, z - .05), (x1, d + .05, z + .035), (x0, d + .05, z + .035)]; s.o.face(q, m('metal_paint', p), (0, -1, .4), None, (x0, x1, z0, z1))
    s.o.face([(x0, d + .06, z0), (x1, d + .06, z0), (x1, d + .06, z1), (x0, d + .06, z1)], m('metal_paint', 'black'), (0, -1, 0), None, h)
# --- 외관 스타일
W = lambda *a: a
STY = dict(
 white60=dict(wall=('white_paint','white'), wins=[(.28,3.72,.95,2.95,4,(1.45,.55))], d=.20, rl=('white_paint','white'), sill=('concrete_wall','offwhite',.07), col=('white_paint','white',.52,.20), band=('white_paint','offwhite',.42,.12), fc='silver', ac=1),
 white80=dict(wall=('white_paint','ivory'), wins=[(.38,1.86,.95,2.85,2,(1.4,.5)),(2.14,3.62,.95,2.85,2,(1.4,.5))], d=.14, rl=('white_paint','ivory'), sill=('concrete_wall','offwhite',.06), head=('white_paint','white',.30), band=('white_paint','beige',.30,.05), fc='silver', ac=1),
 brick_red=dict(wall=('brick_red','none'), wins=[(.42,1.78,.90,2.80,2,(1.4,.5)),(2.22,3.58,.90,2.80,2,(1.4,.5))], d=.16, rl=('brick_red','none'), sill=('concrete_wall','white',.06), head=('concrete_wall','white',.03), band=('concrete_wall','offwhite',.34,.05), fc='white', ac=1),
 brick_brown=dict(wall=('brick_brown','none'), wins=[(.55,1.65,.55,2.95,1,(.7,1.5,.0001)),(2.35,3.45,.55,2.95,1,(.7,1.5,.0001))], d=.20, rl=('brick_brown','none'), sill=('concrete_wall','none',.05), band=('concrete_wall','beige',.30,.08), fc='brown', slide=False, tint=3),
 brick_lib=dict(wall=('brick_red','warm'), wins=[(.70,3.30,.60,3.05,3,(.55,1.6,.45))], d=.28, rl=('concrete_wall','white'), sill=('concrete_wall','white',.05), col=('brick_red','warm',.80,.22), band=('concrete_wall','offwhite',.40,.14), fc='dgrey', slide=False, tint=1),
 tile_beige=dict(wall=('brick_beige','cream'), wins=[(0,4,1.0,2.75,4,(1.35,.4))], d=.10, rl=('metal_paint','grey'), sill=('concrete_wall','offwhite',.05), fc='silver', ac=1, ribbon=1),
 tile_white=dict(wall=('tile_white','none'), wins=[(0,4,.95,2.70,4,(1.3,.45))], d=.10, rl=('metal_paint','grey'), sill=('metal_paint','grey',.05), band=('metal_paint','sky',.16,.03), fc='white', tint=2, ribbon=1),
 granite=dict(wall=('granite_wall','none'), wins=[(.36,1.74,.70,2.90,1,(.55,1.65)),(2.26,3.64,.70,2.90,1,(.55,1.65))], d=.18, rl=('granite_wall','none'), sill=('granite_wall','none',.03), band=('granite_dark','none',.20,.0), fc='dgrey', slide=False, tint=1),
 granite_bg=dict(wall=('granite_wall','beige'), wins=[(.62,3.38,.80,2.85,3,(.5,1.55))], d=.18, rl=('granite_wall','beige'), sill=('granite_wall','warm',.05), band=('granite_wall','warm',.36,.06), col=('granite_wall','warm',.50,.08), fc='dgrey', slide=False, tint=2),
 panel_grey=dict(wall=('panel_alu','none'), wins=[(.45,1.45,.45,3.05,1,(.7,1.9)),(1.95,2.55,.45,3.05,1,(2.6,.0001)),(3.05,3.65,.45,3.05,1,(2.6,.0001))], d=.16, rl=('metal_paint','dgrey'), band=('panel_dark','none',.12,.0), fc='dgrey', slide=False, tint=4),
 panel_mix=dict(wall=('panel_dark','none'), wins=[(.0,1.25,.30,3.12,1,(.6,2.2)),(1.60,3.15,.30,3.12,2,(.6,2.2))], d=.14, rl=('metal_paint','dgrey'), band=('panel_alu','white',.42,.06), col=('panel_alu','white',.40,.06), fc='dgrey', slide=False, tint=4),
 hq=dict(wall=('granite_wall','warm'), wins=[(.55,3.45,.55,3.05,3,(.55,1.95))], d=.30, rl=('granite_wall','warm'), sill=('granite_dark','none',.02), col=('granite_wall','none',.90,.16), band=('granite_wall','none',.34,.10), fc='dgrey', slide=False, tint=2),
 inmun=dict(wall=('white_paint','white'), wins=[(.12,3.88,.82,3.18,4,(.5,1.4,.46))], d=.34, rl=('white_paint','white'), sill=('white_paint','white',.05), col=('white_paint','white',.24,.36), band=('white_paint','white',.22,.36), fins=[1.0,2.0,3.0], fc='white', slide=False),
 dorm_old=dict(wall=('white_paint','cream'), wins=[(.95,3.05,.90,2.45,2,(1.,))], d=.14, rl=('white_paint','cream'), sill=('concrete_wall','offwhite',.06), band=('brick_red','none',.36,.02), fc='white', ac=1),
 dorm_new=dict(wall=('panel_alu','warm'), wins=[(.90,2.70,.75,2.65,2,(.45,1.45))], d=.14, rl=('metal_paint','dgrey'), band=('panel_alu','white',.16,.03), accent=(2.70,3.35,.75,2.65,'wood_ext','none'), fc='dgrey', slide=False, tint=1),
 gym=dict(wall=('panel_alu','white'), wins=[(.0,4.,1.5,3.0,3,(1.,))], d=.12, rl=('metal_paint','dgrey'), band=('panel_dark','none',.24,.06), fc='dgrey', slide=False, tint=2, ribbon=1),
 factory=dict(wall=('corrugated','none'), wins=[(.4,3.6,1.7,2.9,4,(1.,))], d=.08, rl=('metal_paint','grey'), sill=('metal_paint','grey',.04), fc='silver'),
 expo=dict(wall=('concrete_wall','none'), wins=[(.5,3.5,.6,3.0,3,(.6,1.8))], d=.26, rl=('concrete_wall','none'), band=('concrete_wall','warm',.12,.04), fc='black', slide=False, tint=4),
 stone=dict(wall=('granite_wall','grey'), wins=[(.55,1.65,.85,2.95,2,(1.5,.6)),(2.35,3.45,.85,2.95,2,(1.5,.6))], d=.26, rl=('granite_wall','warm'), sill=('granite_wall','warm',.07), head=('granite_wall','warm',.04), band=('granite_wall','warm',.26,.07), fc='white', slide=False),
 hall1016=dict(wall=('white_paint','white'), wins=[(.4,3.6,.3,3.3,3,(.7,2.3))], d=.36, rl=('white_paint','white'), col=('white_paint','white',.60,.40), band=('white_paint','white',.30,.40), fc='dgrey', slide=False, tint=1),
 curtain=dict(curtain=1, tint=2, fc='dgrey', wall=('panel_dark','none')), glass_lib=dict(curtain=1, tint=1, fc='silver', wall=('panel_alu','white'), fins=[0.,1.,2.,3.]),
)
def trim(k, S, corr=False, bw=4.0, fins=True):
    if 'col' in S:
        l, p, w, pr = S['col']; w = w * (.5 if corr else 1)
        for a, b, sk in ((0, w / 2, 'x'), (bw - w / 2, bw, 'X')): k.o.box((a, -pr, 0), (b, 0, BH), m(l, p), skip='YzZ' + sk, us=1 / SIZE['facade'][l])
    if 'band' in S:
        l, p, h, pr = S['band']
        if pr > .004: k.o.box((0, -pr, BH - h), (bw, 0, BH), m(l, p), skip='YxX', us=1 / SIZE['facade'][l])
    for x in S.get('fins', []) if fins and not corr else []:
        if S.get('curtain'): k.o.box((x - .03 if x else 0, -.34, 0), (x + .03, 0, BH), m('metal_paint', 'white'), skip='YzZ', us=1)
        else: k.o.box((x - .05, -.30, .6), (x + .05, .30, BH - .2), m(S['wall'][0], S['wall'][1]), skip='Y', us=.33)
def bandhole(S, bw):
    """돌출이 없는 띠는 벽 재질만 바꿈"""
    return S['band'][2] if 'band' in S and S['band'][3] <= .004 else 0
def curtainwall(k, S, kind, bw):
    c = 3 if bw > 3 else 2; t = S['tint']; fc = S['fc']; h = (0, bw, 0, BH); d = .02
    g = [(0., .42, 'sp'), (.42, 1.1, 'v'), (1.1, 3.05, 'v'), (3.05, BH, 'sp')]; xx = np.linspace(0, bw, c + 1)
    for z0, z1, ty in g:
        for a, b in zip(xx[:-1], xx[1:]):
            if ty == 'sp' or kind == 'blank': q = np.array([(a, d + .01, z0), (b, d + .01, z0), (b, d + .01, z1), (a, d + .01, z1)]); k.o.face(q, (1., (t + 16) / 255., 0, 0), (0, -1, 0), np.stack([q[:, 0] / bw, q[:, 2] / BH], 1))
            else: k.glass(a, b, z0, z1, d + .01, t, (0, 0, 0, 0))
        k.bar((0, -.05, z0 - .03 if z0 else 0), (bw, d + .10, z0 + .03), fc, back=True, skip='xX')
    for x in xx[:-1]: k.bar((x - .03 if x else 0, -.07, 0), (x + .03, d + .12, BH), fc, back=True, skip='zZ')
    k.bar((bw - .001, -.07, 0), (bw, d + .12, BH), fc, back=False, skip='zZX'); k.holes = [(0, bw, .42, 3.05)] if kind != 'blank' else []
    if kind != 'blank': k.i.box((0, d + .1, .38), (bw, T + .04, .42), n('marble'), skip='yxX', us=.4)
def bay(sn, kind):
    S = STY[sn]; bw = 2.6 if kind in ('corr', 'cdoor') else 4.0; k = K(bw); l, p = S['wall']; fc = S['fc']; tint = S.get('tint', 0); cw = S.get('curtain')
    kw = dict(d=S.get('d', .1), fc=fc, tint=tint, slide=S.get('slide', True), rl=S.get('rl', ('metal_paint', 'none'))[0], rp=S.get('rl', ('metal_paint', 'none'))[1], sill=S.get('sill'), head=S.get('head'))
    H = []; bh = bandhole(S, bw)
    if cw and kind in ('win', 'win2', 'corr', 'small', 'stair', 'blank'): curtainwall(k, S, kind, bw)
    elif kind in ('win', 'win2'):
        for w in S['wins']: k.win(w[:4], w[4], w[5], **kw); H.append(w[:4])
        if kind == 'win2' and S.get('ac'): acunit(k, .5 if len(S['wins']) == 1 else 2.45, .12)
    elif kind == 'small':
        for a in ((.9, 1.9), (2.1, 3.1)): w = (*a, 1.75, 2.65); k.win(w, 1, (1.,), **{**kw, 'slide': False}); H.append(w)
    elif kind == 'stair': w = (1.15, 2.85, .0, BH); k.win(w, 2, (1., 1.1, 1.1, .4), **{**kw, 'slide': False, 'sill': None, 'head': None, 'd': .12}); H.append(w)
    elif kind == 'corr': w = (.45, 2.15, .85, 2.85); k.win(w, 2, (1.4, .5) if S.get('slide', True) else (.5, 1.5), **kw); H.append(w)
    elif kind in ('door', 'cdoor', 'main'):
        x0, x1 = dict(door=(.7, 3.3), cdoor=(.35, 2.25), main=(.12, 3.88))[kind]; w = (x0, x1, 0., 2.95 if kind != 'main' else 3.15); H.append(w); k.holes.append(w); d = .16; k.reveal(w, 0, d, kw['rl'], kw['rp'], sides='LRT'); k.reveal(w, d + .1, T, 'wall', inner=True, sides='LRT'); f = 'silver' if kind == 'main' else 'dgrey'
        cx = (x0 + x1) / 2; dw = .95 if kind != 'cdoor' else .85; a0, a1 = cx - dw, cx + dw; zt = 2.32; b = lambda lo, hi, sk='': k.bar(lo, hi, f, hole=w, back=True, skip=sk)
        b((x0, d, 0), (x0 + .06, d + .1, w[3])); b((x1 - .06, d, 0), (x1, d + .1, w[3])); b((x0 + .06, d, w[3] - .06), (x1 - .06, d + .1, w[3]), 'xX'); b((x0 + .06, d, zt), (x1 - .06, d + .1, zt + .07), 'xX'); b((a0 - .06, d, 0), (a0, d + .1, zt), 'zZ'); b((a1, d, 0), (a1 + .06, d + .1, zt), 'zZ')
        k.glass(x0 + .06, x1 - .06, zt + .07, w[3] - .06, d + .04, tint, w)
        if a0 - .06 - x0 - .06 > .15: k.glass(x0 + .06, a0 - .06, .02, zt, d + .04, tint, w); k.glass(a1 + .06, x1 - .06, .02, zt, d + .04, tint, w)
        k.doors = [(a0, a1, zt, d + .05)]
    if not (cw and kind in ('win', 'win2', 'corr', 'small', 'stair', 'blank')):
        ac = S.get('accent'); A = [ac[:4]] if ac and kind in ('win', 'win2') else []
        if bh: k.wall([], S['band'][0], S['band'][1], z0=BH - bh); k.wall(H + A, l, p, z1=BH - bh)
        else: k.wall(H + A, l, p)
        if A: k.wall([], ac[4], ac[5], x0=ac[0], x1=ac[1], z0=ac[2], z1=ac[3])
        trim(k, S, bw < 3, bw, kind in ('win', 'win2'))
    elif 'fins' in S: trim(k, S, bw < 3, bw)
    k.inner(fcu=kind in ('win', 'win2') and not cw and min([h[2] for h in k.holes] + [9]) > .72); return k
def piece(sn, w):
    """폭 w m 의 민벽 한 층(바깥 면만). 옆 날개에 걸려 칸을 못 놓은 자투리 자리"""
    S = STY[sn]; k = K(w); l, p = S['wall']; bh = bandhole(S, w)
    for z0, z1, l_, p_ in [(BH - bh, BH, *S['band'][:2]), (0, BH - bh, l, p)] if bh else [(0, BH, l, p)]: s = SIZE['facade'][l_]; q = np.array([(0, 0, z0), (w, 0, z0), (w, 0, z1), (0, 0, z1)], float); k.o.face(q, m(l_, p_), (0, -1, 0), np.stack([q[:, 0] / s, q[:, 2] / BH * max(1, round(BH / s))], 1))
    if not S.get('curtain'): trim(k, S if w > .6 else {a: b for a, b in S.items() if a != 'col'}, True, w)
    return k.o.arrays()
KINDS = ('win', 'win2', 'blank', 'small', 'stair', 'corr', 'door', 'cdoor', 'main')
def allkit():
    R = []
    for s in STY:
        for k in KINDS:
            if k == 'win2' and not STY[s].get('ac'): continue
            R.append((s, k, bay(s, k)))
    return R
if __name__ == '__main__':
    R = allkit(); E = f'{WORK}/export/kit'; os.makedirs(E, exist_ok=True); [os.remove(f'{E}/{f}') for f in os.listdir(E)]; J = {}; to = ti = 0
    for q, (s, k, b) in enumerate(R):
        o, i = weld(b.o.arrays()), weld(b.i.arrays()); save(f'{E}/{s}_{k}.bin', o, dict(id=q)); save(f'{E}/in_{s}_{k}.bin', i, dict(id=q)); to += len(o['idx']); ti += len(i['idx']); J[f'{s}_{k}'] = dict(id=q, bw=b.bw, holes=b.holes, doors=b.doors, tris=len(o['idx']))
    json.dump(J, open(f'{WORK}/export/kit.json', 'w')); print(len(R), 'modules', to, 'outer tris', ti, 'inner tris', 'max', max(J.items(), key=lambda r: r[1]['tris'])[0])
