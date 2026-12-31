"""Many-legged creatures: any number of leg pairs, optional pincers and stinger tail."""
from sculpt import V
from anim import *
import numpy as np
def skeleton(s, body=.45, hipsz=0.0, legs=(), abd=(0, .02, -.25), head=(0, 0, .25), pincer=None, tail=None):
    """legs: list of (hip, knee, foot) for the left side"""
    s.bone('root', V(0, 0, 0)); c = V(0, body, hipsz); s.bone('hips', c, 'root'); s.bone('abdomen', c+V(*abd), 'hips'); s.bone('head', c+V(*head), 'hips'); s.bone('jaw.L', c+V(*head)+V(.03, -.04, .05), 'head')
    for i, (a, b, d) in enumerate(legs): s.bone(f'l{i}a.L', V(*a), 'hips'); s.bone(f'l{i}b.L', V(*b), f'l{i}a.L'); s.bone(f'l{i}c.L', V(*d), f'l{i}b.L')
    if pincer:
        for n, p, q in zip(('pa', 'pb', 'pc', 'pd'), pincer, (None, 'pa.L', 'pb.L', 'pc.L')): s.bone(n+'.L', V(*p), q or 'hips')
    s.mirror_bones()
    if tail: s.chain('tail', [V(*p) for p in tail], 'abdomen')
def animate(s, n, H=.45, stride=.34, lift=.12, heavy=1.0, pincer=False, tail=0, jumpy=True, springs=()):
    r = Rig(s); L = {}
    for i in range(n):
        for sd in 'LR':
            a = f'l{i}a.{sd}'; f = s.pos(f'l{i}c.{sd}')-s.pos(a); r.leg(f'{i}{sd}', a, f'l{i}b.{sd}', f'l{i}c.{sd}', (f[0]*.5, 2.0, f[2]*.5), True); L[f'{i}{sd}'] = ((i+(sd == 'L')) % 2)*.5+i*.06
    for sp in springs: r.spring(*sp)
    tl = lambda t, a=4, d=0: {f'tail{i+1}': (a*osc(t, 1, -.1*i)+d, a*.8*osc(t, 1, .2-.1*i), 0) for i in range(tail)}
    pin = lambda x=0, y=0, op=0: P(pa_L=(x, y, 0), pa_R=(x, -y, 0), pd_L=(0, op, 0), pd_R=(0, -op, 0)) if pincer else P()
    def idle(t):
        b = osc(t); return add_pose(P(pos=dict(hips=(0, .012*b, 0)), hips=(1.2*osc(t, 1, .2), 0, 0), abdomen=(3*osc(t, 1, .3), 0, 0), head=(3*osc(t, 2), 5*osc(t, 1, .4), 0), jaw_L=(0, 10*osc(t, 2), 0), jaw_R=(0, -10*osc(t, 2), 0), **tl(t)), pin(3*b, 4*osc(t, 1, .2), 8+8*osc(t, 2, .1)))
    r.clip('idle', 2.2*heavy, idle, True)
    def gait(t, st, lf, duty):
        ik = {k: Rig.step(t, p, st, lf, duty) for k, p in L.items()}
        return add_pose(P(ik=ik, pos=dict(hips=(0, .012*osc(t, 2), 0)), hips=(1.5*osc(t, 2, .2), 3*osc(t), 2*osc(t, 1, .2)), abdomen=(3*osc(t, 2, .3), -5*osc(t), 0), head=(0, 4*osc(t, 1, .3), 0), **tl(t, 5)), pin(4*osc(t, 2), 0, 14))
    r.clip('walk', .95*heavy, lambda t: gait(t, stride, lift, .6), True); r.clip('run', .50*heavy, lambda t: gait(t, stride*1.5, lift*1.3, .5), True)
    B = pin(0, 0, 8); h = H
    # 1 bite / pincer grab
    w = add_pose(P(pos=dict(hips=(0, .05*h, -.45*h)), hips=(-12, 0, 0), head=(-14, 0, 0), jaw_L=(0, 34, 0), jaw_R=(0, -34, 0), abdomen=(8, 0, 0), **{f'tail{i+1}': (-6, 0, 0) for i in range(tail)}), pin(-24, 26, 44))
    k = add_pose(P(pos=dict(hips=(0, -.10*h, .75*h)), hips=(10, 0, 0), head=(16, 0, 0), jaw_L=(0, -12, 0), jaw_R=(0, 12, 0), abdomen=(-8, 0, 0)), pin(4, -16, -8))
    r.clip('attack1', 1.2*heavy, keys((0, B), (.40, w, 'out'), (.52, w), (.62, k, 'in2'), (.76, k), (1, B)))
    # 2 front legs / tail sting
    if tail:
        w = add_pose(P(pos=dict(hips=(0, -.10*h, -.2*h)), hips=(-6, 0, 0), **{f'tail{i+1}': (-13 if i < tail-1 else 24, 0, 0) for i in range(tail)}), pin(-10, 34, 40))
        k = add_pose(P(pos=dict(hips=(0, -.06*h, .45*h)), hips=(14, 0, 0), abdomen=(10, 0, 0), **{f'tail{i+1}': (26 if i < 3 else (8 if i < tail-1 else -20), 0, 0) for i in range(tail)}), pin(8, 26, 30))
        r.clip('attack2', 1.4*heavy, keys((0, B), (.44, w, 'out'), (.56, w), (.64, k, 'in'), (.76, k), (1, B)))
    else:
        up = {'0L': (-.02, 1.5*h, .35*h), '0R': (.02, 1.5*h, .35*h)}
        w = add_pose(P(pos=dict(hips=(0, .35*h, -.35*h)), hips=(-30, 0, 0), head=(18, 0, 0), jaw_L=(0, 30, 0), jaw_R=(0, -30, 0), ik=up), pin(-60, 14, 30))
        k = add_pose(P(pos=dict(hips=(0, -.20*h, .45*h)), hips=(12, 0, 0), head=(4, 0, 0), ik={'0L': (-.05, 0, .75*h), '0R': (.05, 0, .75*h)}), pin(18, -6, 0))
        r.clip('attack2', 1.5*heavy, keys((0, B), (.42, w, 'out'), (.55, w), (.64, k, 'in'), (.80, k), (1, B)))
    # 3 pounce
    allu = lambda y, z: {q: (0, y*h, z*h) for q in L}
    w = add_pose(P(pos=dict(hips=(0, -.42*h, -.2*h)), hips=(-8, 0, 0), jaw_L=(0, 24, 0), jaw_R=(0, -24, 0)), pin(-10, 20, 30)); a = add_pose(P(pos=dict(hips=(0, 1.1*h, .9*h)), hips=(-14, 0, 0), ik=allu(.9, .9)), pin(-40, 20, 40)); e = add_pose(P(pos=dict(hips=(0, -.30*h, 1.1*h)), hips=(10, 0, 0), ik=allu(0, 1.1)), pin(10, -10, 0))
    r.clip('attack3', 1.5*heavy, keys((0, B), (.38, w, 'out'), (.48, w), (.58, a, 'out'), (.69, e, 'in2'), (.82, e), (1, B)))
    r.clip('hit', .4, keys((0, B), (.22, add_pose(P(pos=dict(hips=(0, -.10*h, -.25*h)), hips=(-12, 8, 6), head=(-10, 10, 0)), pin(-10, 10, 20)), 'out'), (1, B)))
    st = add_pose(P(pos=dict(hips=(0, -.55*h, 0)), hips=(6, 0, 8), head=(20, 0, 10), jaw_L=(0, 20, 0), jaw_R=(0, -20, 0), **{f'tail{i+1}': (10, 6, 0) for i in range(tail)}), pin(26, 14, 24))
    r.clip('stagger', 1.9, lambda t: keys((0, B), (.10, st, 'out'), (.82, add_pose(st, P(hips=(2*osc(t, 3), 0, 3*osc(t, 2))))), (1, B))(t))
    ro = add_pose(P(pos=dict(hips=(0, .30*h, -.1*h)), hips=(-24, 0, 0), head=(-8, 0, 0), jaw_L=(0, 34, 0), jaw_R=(0, -34, 0), ik={'0L': (.1*h, .9*h, .2*h), '0R': (-.1*h, .9*h, .2*h)}), pin(-46, 30, 46))
    r.clip('roar', 1.7, lambda t: add_pose(keys((0, B), (.3, ro, 'back'), (.78, ro), (1, B))(t), P(head=(0, 4*sin(t*80), 0)), 1 if .3 < t < .8 else 0))
    r.clip('cast', 1.7, lambda t: add_pose(keys((0, B), (.3, ro, 'back'), (.78, ro), (1, B))(t), P(abdomen=(4*sin(t*50), 0, 0))))
    cur = {q: (-.45*(s.pos(f'l{q[0]}c.{q[1]}')[0]), 1.15*h, -.3*s.pos(f'l{q[0]}c.{q[1]}')[2]) for q in L}
    d = P(pos=dict(hips=(0, -.35*h, 0)), hips=(0, 0, 176), head=(20, 0, 0), ik=cur, **{f'tail{i+1}': (12, 0, 0) for i in range(tail)}); m = P(pos=dict(hips=(.2*h, 1.0*h, 0)), hips=(0, 0, 80), ik={q: (v[0], v[1]*.8, v[2]) for q, v in cur.items()})
    r.clip('death', 1.6, keys((0, B), (.25, m, 'out'), (.52, d, 'in2'), (.62, add_pose(d, P(pos=dict(hips=(0, .1*h, 0))))), (.70, d), (1, d)))
    return r
BATK = [dict(clip='attack1', t0=.53, t1=.70, bones=['head'], dmg=1.0, reach=1.35, kind='melee', dir='h'), dict(clip='attack2', t0=.56, t1=.72, bones=['l0c_L', 'l0c_R'], dmg=1.2, reach=1.35, kind='melee', dir='v'), dict(clip='attack3', t0=.50, t1=.74, bones=['head'], dmg=1.3, reach=2.6, kind='leap', leap=1.8)]
