"""Hopper, serpent, flyer and strider animation sets."""
from sculpt import V
from anim import *
import numpy as np
def hopper(s, H=.5, heavy=1.0, jaws=(), extra=lambda t: P()):
    """squash & stretch plant/blob: bones hips, stem, head + optional petal jaws [(bone, axis tuple open)]"""
    r = Rig(s); J = lambda a: dict(rot={b: tuple(x*a for x in ax) for b, ax in jaws}); sq = lambda y: P(scl=dict(hips=(1/np.sqrt(y), y, 1/np.sqrt(y))))
    idle = lambda t: add_pose(add_pose(add_pose(sq(1+.03*osc(t)), P(stem=(3*osc(t, 1, .2), 4*osc(t, 1, .4), 4*osc(t, 1, .1)), head=(4*osc(t, 1, .4), 5*osc(t, 1, .6), 3*osc(t, 1, .3)))), J(.12+.08*osc(t, 1, .2))), extra(t))
    r.clip('idle', 2.2, idle, True); B = add_pose(idle(0), P())
    def hop(t, hgt, ln):
        return add_pose(add_pose(keys((0, sq(1)), (.2, sq(.80)), (.38, add_pose(sq(1.16), P(pos=dict(hips=(0, hgt*.7, 0)), hips=(ln, 0, 0))), 'out'), (.55, add_pose(sq(1.06), P(pos=dict(hips=(0, hgt, 0))))), (.75, add_pose(sq(1.0), P(pos=dict(hips=(0, 0, 0)), hips=(-ln*.4, 0, 0))), 'in2'), (.84, sq(.82), 'out'), (1, sq(1)))(t), J(.15)), extra(t))
    r.clip('walk', .72*heavy, lambda t: hop(t, .16*H, 6), True); r.clip('run', .55*heavy, lambda t: hop(t, .34*H, 14), True)
    w = add_pose(add_pose(sq(.84), P(pos=dict(hips=(0, 0, -.2*H)), stem=(-26, 0, 0), head=(-30, 0, 0))), J(1.0)); k = add_pose(add_pose(sq(1.12), P(pos=dict(hips=(0, 0, .55*H)), hips=(16, 0, 0), stem=(44, 0, 0), head=(26, 0, 0))), J(-.1))
    r.clip('attack1', 1.15*heavy, keys((0, B), (.42, w, 'out'), (.54, w), (.63, add_pose(k, J(.9)), 'in2'), (.68, k, 'out'), (.80, k), (1, B)))
    w = add_pose(add_pose(sq(.70), P(stem=(16, 0, 0), head=(20, 0, 0))), J(.0)); a = add_pose(add_pose(sq(1.2), P(pos=dict(hips=(0, 1.3*H, .9*H)), hips=(20, 0, 0), stem=(10, 0, 0))), J(1.0)); e = add_pose(add_pose(sq(.72), P(pos=dict(hips=(0, 0, 1.3*H)), stem=(24, 0, 0))), J(.0))
    r.clip('attack2', 1.45*heavy, keys((0, B), (.38, w, 'out'), (.48, w), (.58, a, 'out'), (.70, e, 'in2'), (.82, e), (1, B)))
    w = add_pose(add_pose(sq(.86), P(stem=(-10, 0, 0), head=(-46, 0, 0))), J(.3)); k = add_pose(add_pose(sq(1.1), P(stem=(18, 0, 0), head=(14, 0, 0))), J(1.1))
    r.clip('cast', 1.5*heavy, keys((0, B), (.45, w, 'out'), (.55, w), (.62, k, 'in2'), (.78, k), (1, B))); r.clip('roar', 1.4, lambda t: add_pose(keys((0, B), (.3, add_pose(sq(1.12), J(1.0)), 'back'), (.8, add_pose(sq(1.12), J(1.0))), (1, B))(t), P(head=(0, 8*sin(t*60), 0))))
    r.clip('hit', .4, keys((0, B), (.22, add_pose(sq(.8), P(stem=(-24, 14, 0), head=(-20, 10, 10))), 'out'), (1, B)))
    st = add_pose(add_pose(sq(.78), P(stem=(30, 0, 14), head=(34, 0, 16))), J(.5)); r.clip('stagger', 1.8, lambda t: keys((0, B), (.1, st, 'out'), (.82, add_pose(st, P(stem=(5*osc(t, 2), 0, 6*osc(t, 2, .25))))), (1, B))(t))
    d = add_pose(add_pose(P(scl=dict(hips=(1.12, .55, 1.12))), P(hips=(0, 0, 8), stem=(50, 0, 40), head=(50, 0, 30))), J(.8)); r.clip('death', 1.4, keys((0, B), (.2, add_pose(sq(1.2), P(stem=(-20, 0, 0)))), (.6, d, 'in2'), (1, d)))
    return r

def serpent(s, n, amp=9, heavy=1.0, H=1.0, up=False, jaw=True):
    """chain b1..bn from hips to head; up: raised cobra (boss), else swimming through air"""
    r = Rig(s); jw = lambda a: P(jaw=(a, 0, 0)); N = range(1, n+1); fin = lambda t: P(fin_L=(0, 0, 14*osc(t, 2)), fin_R=(0, 0, -14*osc(t, 2)))
    def wave(t, a=amp, f=1, v=.35):
        return P(**{f'b{i}': (a*v*osc(t, f, -.09*i+.2), a*osc(t, f, -.09*i), 0) for i in N}, **{f'tail{i}': (0, a*1.2*osc(t, f, .09*i), 0) for i in range(1, 9)})
    idle = lambda t: add_pose(add_pose(wave(t, amp*.8), P(pos=dict(hips=(0, .05*H*osc(t, 1, .1), 0)), head=(-4*osc(t, 1, .3), -6*osc(t, 1, .1), 0), jaw=(5+4*osc(t, 2), 0, 0))), fin(t))
    r.clip('idle', 2.8*heavy, idle, True); r.clip('walk', 1.5*heavy, lambda t: add_pose(add_pose(wave(t, amp*1.4), jw(6)), fin(t)), True); r.clip('run', .9*heavy, lambda t: add_pose(add_pose(wave(t, amp*1.7), jw(16)), fin(t)), True)
    B = idle(0); c = lambda x, y=0, k=0.0: P(**{f'b{i}': (x*(1-k*i/n), y, 0) for i in N})
    S = (lambda a: P(**{f'b{i}': ((-a if i <= n*.5 else a*1.15), 0, 0) for i in N})) if up else (lambda a: P(**{f'b{i}': ((-a if i <= n*.45 else a*.8), 0, 0) for i in N}))
    w = add_pose(add_pose(S(15 if up else 24), P(pos=dict(hips=(0, .10*H, -.35*H)), head=(-14, 0, 0))), jw(42)); k = add_pose(add_pose(c(15 if up else 3), P(pos=dict(hips=(0, -.12*H, .7*H)), head=(-22 if up else 4, 0, 0))), jw(50)); e = add_pose(k, jw(-52))
    r.clip('attack1', 1.4*heavy, keys((0, B), (.42, w, 'out'), (.54, w), (.62, k, 'in2'), (.67, e), (.80, e), (1, B)))
    w = add_pose(c(-2, -9), P(head=(0, 40, 0), pos=dict(hips=(0, 0, -.1*H)))); k = add_pose(c(6 if up else 0, 13), P(head=(-6, -30, 0), pos=dict(hips=(0, -.1*H, .3*H)))); r.clip('attack2', 1.5*heavy, keys((0, B), (.42, w, 'out'), (.54, w), (.68, add_pose(k, jw(20)), 'in2'), (.80, k), (1, B)))
    w = add_pose(add_pose(S(17), P(head=(-30, 0, 0))), jw(10)); k = add_pose(add_pose(S(6), P(head=(16, 0, 0), pos=dict(hips=(0, 0, .15*H)))), jw(48)); r.clip('cast', 1.9*heavy, lambda t: add_pose(keys((0, B), (.40, w, 'out'), (.52, w), (.60, k, 'in2'), (.82, k), (1, B))(t), P(head=(2*sin(t*70), 2*sin(t*90), 0)), 1 if .55 < t < .85 else 0))
    r.clip('attack3', 1.9*heavy, keys((0, B), (.40, w, 'out'), (.52, w), (.62, add_pose(c(17 if up else 4), jw(46)), 'in'), (.80, c(17 if up else 4)), (1, B)))
    ro = add_pose(add_pose(S(12), P(head=(-26, 0, 0))), jw(52)); r.clip('roar', 1.9, lambda t: add_pose(keys((0, B), (.32, ro, 'back'), (.8, ro), (1, B))(t), P(head=(3*sin(t*80), 3*sin(t*60), 0)), 1 if .3 < t < .82 else 0))
    r.clip('hit', .42, keys((0, B), (.22, add_pose(add_pose(S(9), P(head=(-20, 20, 14))), jw(30)), 'out'), (1, B)))
    st = add_pose(add_pose(c(10 if up else 4), P(head=(20, 10, 16), pos=dict(hips=(0, -.25*H, 0)))), jw(28)); r.clip('stagger', 2.0, lambda t: keys((0, B), (.12, st, 'out'), (.82, add_pose(st, wave(t, 3, 2))), (1, B))(t))
    d = add_pose(add_pose(c(19 if up else 5, 6), P(head=(10, 0, 40), pos=dict(hips=(0, (-.1 if up else -.95)*H, 0)))), jw(24)); r.clip('death', 2.0, keys((0, B), (.25, ro, 'out'), (.72, d, 'in2'), (1, d)))
    return r

def flyer(s, H=1.6, heavy=1.0, wf=1.0, wings=('wa', 'wb'), amp=34, segs=0, legs=(), neck=()):
    """wa/wb wing root/tip; body bones hips chest head jaw abdomen"""
    r = Rig(s); a, b = wings[:2]
    if segs: r.spring([f'tail{i+1}' for i in range(segs)], 60, 8, 1.0)
    def flap(t, f=1, A=amp, lift=0, sweep=0):
        u = osc(t, f); v = osc(t, f, -.14); d = {f'{a}_L': (0, sweep, A*u+lift), f'{a}_R': (0, -sweep, -(A*u+lift)), f'{b}_L': (0, 0, A*.7*v), f'{b}_R': (0, 0, -A*.7*v)}
        if len(wings) > 2: d.update({f'{wings[2]}_L': (0, 0, A*.5*osc(t, f, -.25)), f'{wings[2]}_R': (0, 0, -A*.5*osc(t, f, -.25))})
        if 'wh.L' in s.bidx: d.update(wh_L=(0, sweep*.5, A*.8*osc(t, f, -.08)+lift*.6), wh_R=(0, -sweep*.5, -(A*.8*osc(t, f, -.08)+lift*.6)))
        return P(pos=dict(hips=(0, -.035*H*u, 0)), **d)
    nk = lambda x: {q: (x, 0, 0) for q in neck}
    lg = lambda x: {q: (x, 0, 0) for q in legs}
    idle = lambda t: add_pose(flap(t, 2), P(hips=(2*osc(t), 3*osc(t, 1, .3), 0), head=(3*osc(t, 1, .2), 5*osc(t, 1, .5), 0), abdomen=(4*osc(t, 2, .3), 0, 0), jaw=(5, 0, 0), **lg(4*osc(t))))
    r.clip('idle', 1.5*heavy*wf, idle, True); r.clip('walk', 1.3*heavy*wf, lambda t: add_pose(flap(t, 2, amp*1.1), P(hips=(10, 0, 3*osc(t)), head=(-8, 0, 0), **lg(20))), True); r.clip('run', 1.0*heavy*wf, lambda t: add_pose(flap(t, 2, amp*1.25, 0, 12), P(hips=(20, 0, 0), head=(-16, 0, 0), jaw=(12, 0, 0), **lg(34))), True)
    B = lambda t: flap(t, 3)
    fx = lambda *ks: (lambda t: keys(*[(q[0], q[1](t) if callable(q[1]) else q[1], *q[2:]) for q in ks])(t))
    w = lambda t: add_pose(flap(t, 5, amp*.8, 20, -10), P(pos=dict(hips=(0, .28*H, -.35*H)), hips=(-26, 0, 0), head=(20, 0, 0), jaw=(30, 0, 0), **nk(-12))); k = P(pos=dict(hips=(0, -.36*H, .75*H)), hips=(34, 0, 0), head=(-20, 0, 0), jaw=(40, 0, 0), wa_L=(0, 46, 30), wa_R=(0, -46, -30), wb_L=(0, 24, 14), wb_R=(0, -24, -14), abdomen=(-10, 0, 0), **nk(12), **lg(-50)); e = add_pose(k, P(jaw=(-42, 0, 0)))
    r.clip('attack1', 1.5*heavy, fx((0, B), (.42, w, 'out'), (.52, w), (.63, k, 'in2'), (.70, e), (.80, e), (1, B)))
    w = lambda t: add_pose(flap(t, 0, 0, 62, -20), P(pos=dict(hips=(0, .12*H, -.12*H)), hips=(-22, 0, 0), chest=(-8, 0, 0), head=(14, 0, 0), **lg(-10))); k = P(pos=dict(hips=(0, -.12*H, .3*H)), hips=(12, 0, 0), wa_L=(0, 62, -22), wa_R=(0, -62, 22), wb_L=(0, 40, -20), wb_R=(0, -40, 20), head=(-10, 0, 0), jaw=(20, 0, 0))
    r.clip('attack2', 1.4*heavy, fx((0, B), (.40, w, 'out'), (.54, w), (.64, k, 'in2'), (.76, k), (1, B)))
    c = lambda t: add_pose(flap(t, 9, amp*.55, 14), P(hips=(-14, 0, 0), abdomen=(26, 0, 0), head=(-10, 0, 0), jaw=(36, 0, 0), pos=dict(hips=(0, .1*H, 0)), **nk(-8))); r.clip('cast', 1.8*heavy, fx((0, B), (.3, c, 'out'), (.8, c), (1, B))); r.clip('roar', 1.8*heavy, fx((0, B), (.3, lambda t: add_pose(c(t), P(head=(-14+3*sin(t*80), 0, 0))), 'out'), (.8, c), (1, B)))
    r.clip('attack3', 1.8*heavy, fx((0, B), (.3, c, 'out'), (.52, c), (.62, k, 'in2'), (.78, k), (1, B)))
    r.clip('hit', .45, fx((0, B), (.22, lambda t: add_pose(flap(t, 1, 10, 30), P(pos=dict(hips=(0, .05*H, -.2*H)), hips=(-24, 14, 12), head=(-14, 0, 0))), 'out'), (1, B)))
    lo = -.55*H; st = lambda t: add_pose(flap(t, 4, 12, -20), P(pos=dict(hips=(0, lo, 0)), hips=(14, 0, 10), head=(22, 10, 0), jaw=(20, 0, 0))); r.clip('stagger', 2.0, fx((0, B), (.14, st, 'in2'), (.80, st), (1, B)))
    m = lambda t: add_pose(flap(t, 6, 24, 40), P(hips=(-40, 40, 30), pos=dict(hips=(0, .1*H, 0)))); d = P(pos=dict(hips=(0, -.86*H, .1)), hips=(8, 60, 14), head=(20, 0, 20), wa_L=(0, 0, -16), wa_R=(0, 0, 30), wb_L=(0, 0, -6), wb_R=(0, 0, 20), abdomen=(10, 0, 0), jaw=(20, 0, 0)); r.clip('death', 1.7, fx((0, B), (.25, m, 'out'), (.70, d, 'in2'), (1, d)))
    return r

def strider(s, H=1.0, heavy=1.0, stride=.75, lift=.24, neck=('neck1', 'neck2', 'neck3'), tail=0, arms=False):
    """two-legged bird/raptor"""
    r = Rig(s); r.leg('L', 'thigh.L', 'shin.L', 'foot.L', (0, 0, 1)); r.leg('R', 'thigh.R', 'shin.R', 'foot.R', (0, 0, 1))
    if tail: r.spring([f'tail{i+1}' for i in range(tail)], 60, 8, .9)
    nk = lambda a, b=0: {n: (a*(1 if i < 2 else -1.6), b, 0) for i, n in enumerate(neck)}; wg = lambda a, b=0: dict(wing_L=(0, b, a), wing_R=(0, -b, -a), wtip_L=(0, b*.6, a*.6), wtip_R=(0, -b*.6, -a*.6)); h = H
    idle = lambda t: add_pose(P(pos=dict(hips=(0, .012*osc(t), 0)), hips=(1.5*osc(t), 0, 0), head=(4*osc(t, 2, .3), 14*osc(t, 1, .1), 8*osc(t, 1, .3)), jaw=(4, 0, 0), **nk(3*osc(t), 5*osc(t, 1, .1))), P(**wg(4+4*osc(t, 1, .2))))
    r.clip('idle', 2.6, idle, True); B = add_pose(P(jaw=(4, 0, 0)), P(**wg(4)))
    def gait(t, st, lf, duty, ln, wi):
        ik = dict(L=Rig.step(t, 0, st, lf, duty), R=Rig.step(t, .5, st, lf, duty)); bob = osc(t, 2, .1)
        return add_pose(P(ik=ik, pos=dict(hips=(0, .03*h*bob, 0)), hips=(ln, 5*osc(t, 1, .25), 4*osc(t)), head=(-ln, -5*osc(t, 1, .25), 0), foot_L=(55*ik['L'][1]/lf, 0, 0), foot_R=(55*ik['R'][1]/lf, 0, 0), **nk(6*osc(t, 2, .3)+ln*.4)), P(**wg(wi+5*osc(t, 2))))
    r.clip('walk', .95*heavy, lambda t: gait(t, stride, lift, .58, 2, 6), True); r.clip('run', .52*heavy, lambda t: gait(t, stride*1.7, lift*1.5, .40, 10, 22), True)
    w = add_pose(P(pos=dict(hips=(0, -.06*h, -.2*h)), hips=(-14, 0, 0), head=(20, 0, 0), jaw=(30, 0, 0), **nk(-26)), P(**wg(34, -20))); k = add_pose(P(pos=dict(hips=(0, -.12*h, .45*h)), hips=(16, 0, 0), head=(6, 0, 0), jaw=(36, 0, 0), ik=dict(L=(0, 0, .55*h), R=(0, 0, -.1*h)), **nk(30)), P(**wg(30, -30))); e = add_pose(k, P(jaw=(-38, 0, 0)))
    r.clip('attack1', 1.15*heavy, keys((0, B), (.40, w, 'out'), (.52, w), (.61, k, 'in2'), (.66, e), (.78, e), (1, B)))
    w = add_pose(P(pos=dict(hips=(0, -.22*h, -.15*h)), hips=(4, 0, 0), **nk(-10)), P(**wg(20, -30))); a = add_pose(P(pos=dict(hips=(0, .65*h, .3*h)), hips=(-34, 0, 0), head=(16, 0, 0), jaw=(24, 0, 0), ik=dict(L=(.02, 1.15*h, .95*h), R=(-.02, .95*h, .85*h)), foot_L=(-50, 0, 0), foot_R=(-50, 0, 0)), P(**wg(60, -10))); e = add_pose(P(pos=dict(hips=(0, -.2*h, .6*h)), hips=(10, 0, 0), ik=dict(L=(0, 0, .8*h), R=(0, 0, .6*h))), P(**wg(26)))
    r.clip('attack2', 1.4*heavy, keys((0, B), (.36, w, 'out'), (.46, w), (.58, a, 'out'), (.71, e, 'in2'), (.82, e), (1, B)))
    w = add_pose(P(hips=(-6, -30, 0), **nk(-6, -10)), P(wing_L=(0, -40, 40), wing_R=(0, 60, -70), wtip_R=(0, 30, -30))); k = add_pose(P(pos=dict(hips=(0, -.08*h, .25*h)), hips=(6, 50, 0), **nk(4, -14)), P(wing_L=(0, 40, 50), wing_R=(0, -70, -30), wtip_R=(0, -40, 0))); r.clip('attack3', 1.35*heavy, keys((0, B), (.40, w, 'out'), (.52, w), (.63, k, 'in2'), (.76, k), (1, B)))
    ro = add_pose(P(hips=(-14, 0, 0), head=(-22, 0, 0), jaw=(40, 0, 0), **nk(-16)), P(**wg(66, -20))); r.clip('roar', 1.7, lambda t: add_pose(keys((0, B), (.3, ro, 'back'), (.8, ro), (1, B))(t), P(head=(3*sin(t*80), 0, 0)), 1 if .3 < t < .8 else 0)); r.clip('cast', 1.7, keys((0, B), (.4, ro, 'out'), (.8, ro), (1, B)))
    r.clip('hit', .42, keys((0, B), (.22, add_pose(P(pos=dict(hips=(0, -.05*h, -.14*h)), hips=(-14, 10, 6), jaw=(30, 0, 0), **nk(-20, 12)), P(**wg(34))), 'out'), (1, B)))
    st = add_pose(P(pos=dict(hips=(0, -.35*h, 0)), hips=(18, 0, 8), head=(10, 0, 20), jaw=(24, 0, 0), **nk(26, 6)), P(**wg(-6, 20))); r.clip('stagger', 1.9, lambda t: keys((0, B), (.1, st, 'out'), (.82, add_pose(st, P(hips=(3*osc(t, 2), 0, 4*osc(t, 1.5))))), (1, B))(t))
    d = add_pose(P(pos=dict(hips=(.2*h, -.74*h, .1*h)), hips=(6, 10, -74), head=(0, 0, -10), jaw=(26, 0, 0), ik=dict(L=(.5*h, .24*h, .3*h), R=(.55*h, .06*h, .35*h)), **nk(16, 8)), P(wing_L=(0, 0, 40), wing_R=(0, 0, -10))); r.clip('death', 1.6, keys((0, B), (.22, ro, 'out'), (.64, d, 'in2'), (.72, add_pose(d, P(pos=dict(hips=(0, .04*h, 0))))), (.8, d), (1, d)))
    return r
