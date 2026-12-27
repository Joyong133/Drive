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
import styles; STY.update({k: {**(STY.get(v.get('base') or v.get('fam')) or styles.STY.get(v.get('base') or v.get('fam'), {})), **v} for k, v in styles.STY.items()})
import btable
for _v in btable.T.values():                                                   # 층이 높은 건물도 문짝은 사람 키에 맞춘다(2.5 m)
    if _v[5] > 4.5: [STY[_s].__setitem__('dl', min(STY[_s].get('dl', 1.), round(2.5 / (2.32 * _v[5] / 3.6), 3))) for _s in {_v[6], *(q for r in _v[7].get('sty', ()) for q in (r[0] if isinstance(r[0], tuple) else (r[0],)))}]
TRIM = ('band', 'bands', 'col', 'vall', 'zones', 'curtain'); OWNK = ('corr', 'small', 'stair')
def alias(s, k):
    """가족 양식(fam)과 벽이 같으면 문, 계단실 창, 화장실 창, 민벽은 가족의 모듈을 같이 쓴다. 반환: 그 모듈의 양식 이름"""
    S = STY[s]; f = S.get('fam')
    if not f or f == s or k in ('win', 'win2'): return s
    F_ = STY[f]; V = styles.STY[s]; dr = k in ('door', 'cdoor', 'main')
    if dr and (S.get('dl'), S.get('dh')) != (F_.get('dl'), F_.get('dh')): return s
    if dr: return s if V.get('dr') or tuple(S['wall']) != tuple(F_['wall']) and not S.get('curtain') and not F_.get('curtain') else f
    if k in V or tuple(S['wall']) != tuple(F_['wall']) or S.get('curtain') or F_.get('curtain') or any(S.get(q) != F_.get(q) for q in TRIM) or any(len(q) > 6 for q in S.get('acc', [])): return s
    return f
def trim(k, S, corr=False, bw=4.0, fins=True, holes=()):
    """기둥, 띠, 세로 핀, 루버, 발코니처럼 벽에서 튀어나온 것"""
    if 'col' in S:
        l, p, w, pr = S['col']; w = w * (.5 if corr else 1); pr += .012 if any(abs(q[3] - pr) < .006 for q in [*([S['band']] if 'band' in S else []), *S.get('bands', ())]) else 0      # 띠와 같은 면이면 깜박이므로 살짝 앞으로
        for a, b, sk in ((0, w / 2, 'x'), (bw - w / 2, bw, 'X')): k.o.box((a, -pr, 0), (b, 0, BH), m(l, p), skip='YzZ' + sk, us=1 / SIZE['facade'][l])
    for l, p, h, pr, *z in ([S['band']] if 'band' in S else []) + list(S.get('bands', ())):
        z1 = z[0] if z else BH
        if pr > .004: k.o.box((0, -pr, z1 - h), (bw, 0, z1), m(l, p), skip='YxX', us=1 / SIZE['facade'][l])
    for x in S.get('fins', []) if fins and not corr else []:
        if S.get('curtain'): k.o.box((x - .03 if x else 0, -.34, 0), (x + .03, 0, BH), m('metal_paint', 'white'), skip='YzZ', us=1)
        else: k.o.box((x - .05, -.30, .6), (x + .05, .30, BH - .2), m(S['wall'][0], S['wall'][1]), skip='Y', us=.33)
    if corr: return
    for x, w, pr, l, p, z0, z1 in S.get('vfin', []) if fins or S.get('vall') else []:         # 세로 핀: 가운데 x, 폭, 돌출, 재질, 높이. 칸 끝(0, 4)이면 반쪽씩
        a, b = max(0., x - w / 2), min(bw, x + w / 2); k.o.box((a, -pr, z0), (b, 0, z1), m(l, p), skip='Y' + ('z' if z0 < .01 else '') + ('Z' if z1 > BH - .01 else '') + ('x' if a < .001 else '') + ('X' if b > bw - .001 else ''), us=1 / SIZE['facade'][l])
    if not fins: return
    for x0, x1, z0, z1, p, st, pr in S.get('louv', []):                                       # 가로 루버: 칸 폭, 높이, 색, 간격, 돌출
        for z in np.arange(z0 + st / 2, z1, st): k.o.face([(x0, -pr - .10, z - .05), (x1, -pr - .10, z - .05), (x1, -pr, z + .06), (x0, -pr, z + .06)], m('metal_paint', p), (0, -1, .5)); k.o.face([(x0, -pr - .10, z - .055), (x1, -pr - .10, z - .055), (x1, -pr, z + .055), (x0, -pr, z + .055)], m('metal_paint', p), (0, .4, -1))
        for x in (x0, x1 - .05): k.o.box((x, -pr - .12, z0), (x + .05, 0, z1), m('metal_paint', p), skip='Y', us=.5)
    if 'balc' in S: balcony(k, bw, **S['balc'])
def balcony(k, bw, x0=0., x1=4., d=1.1, h=1.1, kind='solid', l='white_paint', p='white', side=None, t=.10, rail='grey', slab=None, lift=0., floor=True):
    """발코니: 바닥판 + 난간(solid 벽 / glass 유리 / rail 쇠 난간). side: 양옆 벽 높이(m)"""
    M_ = m(l, p); S_ = m(*(slab or (l, p))); us = 1 / SIZE['facade'][l]; E = ('x' if x0 < .001 else '') + ('X' if x1 > bw - .001 else ''); floor and k.o.box((x0, -d, lift - .02), (x1, 0, lift + .14), S_, skip='Y' + E, us=us)
    if kind == 'half': xm = (x0 + x1) / 2; k.o.box((x0, -d, lift + .14), (xm, -d + t, lift + h), M_, skip='z' + E.replace('X', ''), us=us); balcony(k, bw, xm, x1, d, h, 'rail', l, p, None, t, rail, slab, lift, False)
    elif kind == 'solid': k.o.box((x0, -d, lift + .14), (x1, -d + t, lift + h), M_, skip='z' + E, us=us)
    elif kind == 'glass':
        q = np.array([(x0, -d + .03, lift + .2), (x1, -d + .03, lift + .2), (x1, -d + .03, lift + h - .05), (x0, -d + .03, lift + h - .05)], float); k.o.face(q, (1., (1 + 16) / 255., 0, 0), (0, -1, 0), np.stack([q[:, 0] / bw, q[:, 2] / BH], 1)); k.o.box((x0, -d, lift + h - .05), (x1, -d + .06, lift + h), m('metal_paint', rail), skip=E, us=.5)
    else:
        for z in (lift + h - .04, *np.linspace(lift + .3, lift + h - .25, 4)): k.o.box((x0, -d + .02, z), (x1, -d + .05, z + .035), m('metal_paint', rail), skip='zx' + E, us=.5)
        for x in np.arange(x0 + .02, x1, 1.0): k.o.box((x, -d + .01, lift + .14), (x + .04, -d + .06, lift + h), m('metal_paint', rail), skip='zZ', us=.5)
    if side:
        for a, b, sk in ((x0, x0 + .14, 'x'), (x1 - .14, x1, 'X')): k.o.box((a, -d, lift + .14 if side < 3.4 else 0), (b, 0, lift + side if side < 3.4 else BH), M_, skip='Yz' + ('Z' if side > 3.4 else '') + (sk if (a < .001 if sk == 'x' else b > bw - .001) else ''), us=us)
def arch(k, h, d, l, p, rl, n=6, full=False):
    """둥근 창머리: 네모 구멍의 위 두 모서리를 채운다. full: 동그란 창"""
    if full:
        x0, x1, z0, z1 = h; r = (x1 - x0) / 2; c = (x0 + x1) / 2; e = (z0 + z1) / 2; f = (z1 - z0) / 2
        for q in range(24):
            t0, t1 = q * np.pi / 12, (q + 1) * np.pi / 12; tm = (t0 + t1) / 2; cx, cz = (x1 if np.cos(tm) > 0 else x0), (z1 if np.sin(tm) > 0 else z0); A, B = [(c + r * np.cos(t), e + f * np.sin(t)) for t in (t0, t1)]; pq = np.array([(A[0], 0, A[1]), (B[0], 0, B[1]), (cx, 0, cz)]); s_ = np.cross(pq[1] - pq[0], pq[2] - pq[0])[1]; k.o.add(pq, (0, -1, 0), wuv(pq, l, bw=k.bw), [(0, 1, 2) if s_ < 0 else (0, 2, 1)], m(l, p)); k.o.face([(A[0], 0, A[1]), (A[0], d, A[1]), (B[0], d, B[1]), (B[0], 0, B[1])], m(*rl), (-np.cos(tm), 0, -np.sin(tm)), None, h)
        return
    x0, x1, z0, z1 = h; r = (x1 - x0) / 2; c = (x0 + x1) / 2; f = min(1., (z1 - z0) * .5 / r); a = np.linspace(0, np.pi / 2, n + 1)
    for sg, cx in ((1, x1), (-1, x0)):
        P = [(c + sg * r * np.cos(t), z1 - r * f + r * f * np.sin(t)) for t in a]
        for (xa, za), (xb, zb) in zip(P[:-1], P[1:]):
            q = np.array([(xa, 0, za), (cx, 0, za), (cx, 0, zb), (xb, 0, zb)], float) if True else None; k.o.face(q, m(l, p), (0, -1, 0), wuv(q, l, bw=k.bw)); q = np.array([(xa, 0, za), (xa, d, za), (xb, d, zb), (xb, 0, zb)], float); k.o.face(q, m(*rl), (-sg * .7, 0, -.7), None, h)
def bandhole(S, bw):
    """돌출이 없는 띠는 벽 재질만 바꿈"""
    return S['band'][2] if 'band' in S and S['band'][3] <= .004 else 0
def zones(S, bw=4.0):
    """높이마다 벽 재질: [(z0, z1, 재질, 색)]"""
    if 'zones' in S: return S['zones']
    bh = bandhole(S, bw); l, p = S['wall']; return ([(0, BH - bh, l, p), (BH - bh, BH, *S['band'][:2])] if bh else [(0, BH, l, p)])
def curtainwall(k, S, kind, bw):
    """유리 커튼월. cw = dict(n 세로 나눔, z [(z0, z1, 'sp' 막힌 띠 | 'v' 보이는 유리)], cap 세로 캡 돌출, hcap 가로 캡 돌출, sp 막힌 띠 재질(재질, 색) 또는 없음)"""
    C = S.get('cw', {}); c = C.get('n', 3) if bw > 3 else max(1, C.get('n', 3) - 1); t = S['tint']; fc = S['fc']; h = (0, bw, 0, BH); d = .02; cv, ch = C.get('cap', .07), C.get('hcap', .05); wv = C.get('w', .06) / 2
    g = C.get('z') or [(0., .42, 'sp'), (.42, 1.1, 'v'), (1.1, 3.05, 'v'), (3.05, BH, 'sp')]; xx = np.linspace(0, bw, c + 1); sp = C.get('sp')
    for z0, z1, ty in g:
        for a, b in zip(xx[:-1], xx[1:]):
            q = np.array([(a, d + .01, z0), (b, d + .01, z0), (b, d + .01, z1), (a, d + .01, z1)])
            if ty == 'sp' and sp: k.o.face(q, m(*sp), (0, -1, 0), wuv(q, sp[0], bw=bw))
            elif ty == 'sp' or kind == 'blank': k.o.face(q, (1., (t + 16) / 255., 0, 0), (0, -1, 0), np.stack([q[:, 0] / bw, q[:, 2] / BH], 1))
            else: k.glass(a, b, z0, z1, d + .01, t, (0, 0, 0, 0))
        k.bar((0, -ch, z0 - .03 if z0 else 0), (bw, d + .10, z0 + .03), C.get('hfc', fc), back=True, skip='xX')
    for x in xx[:-1]: k.bar((x - wv if x else 0, -cv, 0), (x + wv, d + .12, BH), fc, back=True, skip='zZ')
    for a, b, z0, z1 in C.get('op', ()) if bw > 3 else ():                                     # 짙은 여닫이 창
        if kind != 'blank': k.o.box((a, d - .03, z0), (b, d + .01, z1), (1., (4 + 16) / 255., 0, 0), skip='YxXzZ'); [k.bar(lo, hi, 'frame', skip='') for lo, hi in (((a - .03, d - .05, z0 - .03), (a, d, z1 + .03)), ((b, d - .05, z0 - .03), (b + .03, d, z1 + .03)), ((a, d - .05, z0 - .03), (b, d, z0)), ((a, d - .05, z1), (b, d, z1 + .03)))]
    k.bar((bw - .001, -cv, 0), (bw, d + .12, BH), fc, back=False, skip='zZX'); v = [z for z in g if z[2] != 'sp']; z0, z1 = v[0][0], v[-1][1]; k.holes = [(0, bw, z0, z1)] if kind != 'blank' else []
    if kind != 'blank' and z0 > .1: k.i.box((0, d + .1, z0 - .04), (bw, T + .04, z0), n('marble'), skip='yxX', us=.4)
MP_ = 'metal_paint'
def bay(sn, kind):
    S = STY[sn]; bw = 2.6 if kind in ('corr', 'cdoor') else 4.0; k = K(bw); l, p = S['wall']; fc = S['fc']; tint = S.get('tint', 0); cw = S.get('curtain'); rl = S.get('rl', ('metal_paint', 'none'))
    kw = dict(d=S.get('d', .1), fc=fc, tint=tint, slide=S.get('slide', True), rl=rl[0], rp=rl[1], sill=S.get('sill'), head=S.get('head')); GL = ('win', 'win2', 'corr', 'small', 'stair', 'blank'); wn = kind in ('win', 'win2')
    H = []; sl = S.get('slide', True); fx = lambda w: (*w[:4], *(w[4:] or (1, (1.,))))
    if cw and kind in GL: curtainwall(k, S, kind, bw)
    elif S.get('open') and kind in GL and kind != 'blank':
        for q in S['wins']: h = (q[0], min(q[1], bw), q[2], q[3]); sd_ = 'BT' + ('L' if h[0] > .01 else '') + ('R' if h[1] < bw - .01 else ''); k.holes.append(h); k.reveal(h, 0, T, *rl, sides=sd_); H.append(h); [k.o.box((h[0], .10, z), (h[1], .14, z + .04), m(MP_, 'steel'), skip='xX', us=.5) for z in S.get('rails', ())]
    elif wn:
        for w in S['wins']: k.win(w[:4], w[4], w[5], **kw); H.append(w[:4])
        if kind == 'win2' and S.get('ac'): acunit(k, .5 if len(S['wins']) == 1 else 2.45, .12)
    elif kind == 'small':
        for w in map(fx, S.get('small', [(.9, 1.9, 1.75, 2.65), (2.1, 3.1, 1.75, 2.65)])): k.win(w[:4], w[4], w[5], **{**kw, 'slide': False}); H.append(w[:4])
    elif kind == 'stair': w = S.get('stair', (1.15, 2.85, .0, BH, 2, (1., 1.1, 1.1, .4))); k.win(w[:4], w[4], w[5], **{**kw, 'slide': False, 'sill': None, 'head': None, 'd': min(.12, kw['d'])}); H.append(w[:4])
    elif kind == 'corr':
        for w in ([S['corr']] if S['corr'] else []) if 'corr' in S else [(.45, 2.15, .85, 2.85, 2, (1.4, .5) if sl else (.5, 1.5))]: k.win(w[:4], w[4], w[5], **kw); H.append(w[:4])
    elif kind in ('door', 'cdoor', 'main'):
        x0, x1 = dict(door=(.7, 3.3), cdoor=(.35, 2.25), main=(.12, 3.88))[kind]; dh = S.get('dh', 1.); w = (x0, x1, 0., (2.95 if kind != 'main' else 3.15) * dh); H.append(w); k.holes.append(w); d = .16; k.reveal(w, 0, d, kw['rl'], kw['rp'], sides='LRT'); k.reveal(w, d + .1, T, 'wall', inner=True, sides='LRT'); f = S.get('dfc') or ('silver' if kind == 'main' else 'dgrey')
        cx = (x0 + x1) / 2; dw = .95 if kind != 'cdoor' else .85; a0, a1 = cx - dw, cx + dw; zt = 2.32 * min(S.get('dl', 1.), dh); b = lambda lo, hi, sk='': k.bar(lo, hi, f, hole=w, back=True, skip=sk)
        b((x0, d, 0), (x0 + .06, d + .1, w[3])); b((x1 - .06, d, 0), (x1, d + .1, w[3])); b((x0 + .06, d, w[3] - .06), (x1 - .06, d + .1, w[3]), 'xX'); b((x0 + .06, d, zt), (x1 - .06, d + .1, zt + .07), 'xX'); b((a0 - .06, d, 0), (a0, d + .1, zt), 'zZ'); b((a1, d, 0), (a1 + .06, d + .1, zt), 'zZ')
        k.glass(x0 + .06, x1 - .06, zt + .07, w[3] - .06, d + .04, tint, w)
        if a0 - .06 - x0 - .06 > .15: k.glass(x0 + .06, a0 - .06, .02, zt, d + .04, tint, w); k.glass(a1 + .06, x1 - .06, .02, zt, d + .04, tint, w)
        k.doors = [(a0, a1, zt, d + .05)]
        if w[3] - zt > 1.1: b((x0 + .06, d, (zt + w[3]) / 2 + .02), (x1 - .06, d + .1, (zt + w[3]) / 2 + .07), 'xX')
        for v in map(fx, S['wins']) if dh < 1 and not cw else ():                            # 낮춘 문 위로 벽의 창이 이어진다
            if v[2] > w[3] + .1: v = (v[0], min(v[1], bw), *v[2:]); k.win(v[:4], v[4], v[5], **kw); H.append(v[:4])
    dr = kind in ('door', 'cdoor', 'main')
    if not (cw and kind in GL):
        A = [S['accent']] if 'accent' in S and wn else []; A = A + [q for q in S.get('acc', []) if wn or kind in ('small', 'blank') and len(q) > 6 and q[6] == 'all']; A = [q for q in A if not any(q[0] < h[1] - .01 and q[1] > h[0] + .01 and q[2] < h[3] - .01 and q[3] > h[2] + .01 for h in H)]
        for z0, z1, l_, p_ in zones(S, bw): k.wall(H + [q[:4] for q in A], l_, p_, z0=z0, z1=z1)
        for q in A: k.wall([], q[4], q[5], x0=q[0], x1=q[1], z0=q[2], z1=q[3])
        if S.get('arch') and not dr: [arch(k, h, kw['d'] if kind != 'stair' else min(.12, kw['d']), l, p, rl, full=S['arch'] == 2) for h in H if h[2] > .05 or kind != 'stair']
        if S.get('surr') and not dr:                                                      # 창 둘레 테: (폭, 돌출, 재질, 색)
            w_, pr, l_, p_ = S['surr']
            for x0, x1, z0, z1 in H: [k.o.box(lo, hi, m(l_, p_), skip='Y', us=.5) for lo, hi in (((x0 - w_, -pr, z0 - w_), (x0, 0, z1 + w_)), ((x1, -pr, z0 - w_), (x1 + w_, 0, z1 + w_)), ((x0, -pr, z0 - w_), (x1, 0, z0)), ((x0, -pr, z1), (x1, 0, z1 + w_)))]
        trim(k, {**S, 'balc': None} if False else S, bw < 3, bw, wn)
    elif any(q in S for q in ('fins', 'vfin', 'bands', 'col', 'balc', 'louv')): trim(k, S, bw < 3, bw, kind != 'blank' or bool(S.get('vall')))
    k.inner(fcu=wn and not cw and min([h[2] for h in k.holes] + [9]) > .72); return k
def piece(sn, w):
    """폭 w m 의 민벽 한 층(바깥 면만). 옆 날개에 걸려 칸을 못 놓은 자투리 자리"""
    S = STY[sn]; k = K(w)
    for z0, z1, l, p in zones(S, w): s = SIZE['facade'][l]; q = np.array([(0, 0, z0), (w, 0, z0), (w, 0, z1), (0, 0, z1)], float); k.o.face(q, m(l, p), (0, -1, 0), np.stack([q[:, 0] / s, q[:, 2] / BH * max(1, round(BH / s))], 1))
    if not S.get('curtain'): trim(k, S if w > .6 else {a: b for a, b in S.items() if a != 'col'}, True, w)
    return k.o.arrays()
KINDS = ('win', 'win2', 'blank', 'small', 'stair', 'corr', 'door', 'cdoor', 'main'); BLANK = 'white60_blank'
def names(): return [(s, k) for s in STY for k in KINDS if (k != 'win2' or STY[s].get('ac')) and alias(s, k) == s]
def inner(nm):
    """안쪽 벽판 이름: 민벽은 모두 같고, 실외기 유무는 안에서 같다"""
    s, k = nm.rsplit('_', 1); return BLANK if k == 'blank' else f'{s}_win' if k == 'win2' else nm
def shapes(S_):
    """창 구멍 모양(칸마다 최대 2개)을 64가지 아래로 묶는다. 반환 ({양식: 번호}, 모양들)"""
    H = {}
    for s in S_: h = sorted(bay(s, 'win').holes, key=lambda h: -(h[1] - h[0]) * (h[3] - h[2]))[:2]; H[s] = np.array((sorted(h) + [(0, 0, 0, 0)] * 2)[:2], float).ravel()
    C = []; R = {}
    for tol in (.04, .1, .2, .35, .6, 1.2):
        C = []; R = {}
        for s, h in H.items():
            j = next((j for j, c in enumerate(C) if np.abs(c - h).max() < tol), None)
            if j is None: j = len(C); C.append(h)
            R[s] = j
        if len(C) <= 64: break
    assert len(C) <= 64; return R, [c.reshape(2, 4).tolist() for c in C]
def export(ID):
    """쓰인 모듈만 저장. ID = {이름: 번호}"""
    E = f'{WORK}/export/kit'; os.makedirs(E, exist_ok=True); [os.remove(f'{E}/{f}') for f in os.listdir(E)]; J = {}; to = ti = 0; inn = {inner(nm) for nm in ID} | {BLANK}; WS, C = shapes(sorted({nm.rsplit('_', 1)[0] for nm in set(ID) | inn}))
    for nm in sorted(set(ID) | inn, key=lambda n: (ID.get(n, 9999), n)):
        s, kd = nm.rsplit('_', 1); b = bay(s, kd); q = ID.get(nm, -1); o, i = weld(b.o.arrays()), weld(b.i.arrays()); J[nm] = dict(id=q, bw=b.bw, holes=b.holes, doors=b.doors, tris=len(o['idx']), ws=WS[s])
        if q >= 0: save(f'{E}/{nm}.bin', o, dict(id=q)); to += len(o['idx'])
        if nm in inn: save(f'{E}/in_{nm}.bin', i, dict(id=q)); ti += len(i['idx'])
    json.dump(J, open(f'{WORK}/export/kit.json', 'w')); json.dump(C, open(f'{WORK}/export/whole.json', 'w')); print('외벽 모듈', len(ID), '안쪽', len(inn), '삼각형', to, ti, '창 모양', len(C), '가장 무거운 것', max(J.items(), key=lambda r: r[1]['tris'])[0])
if __name__ == '__main__':
    J = {}                                                 # 있는 모듈 전부의 크기표(메시는 facade.py 가 쓰인 것만 저장)
    for q, (s, k) in enumerate(names()): b = bay(s, k); J[f'{s}_{k}'] = dict(id=q, bw=b.bw, holes=b.holes, doors=b.doors)
    J.update({f'{s}_{k}': dict(alias=f'{alias(s, k)}_{k}') for s in STY for k in KINDS if alias(s, k) != s}); json.dump(J, open(f'{WORK}/export/kitall.json', 'w')); print('양식', len(STY), '모듈', len(J))
