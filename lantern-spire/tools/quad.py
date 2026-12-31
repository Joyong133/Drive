"""Shared quadruped skeleton + animation set (parameterised)."""
import numpy as np
from sculpt import V, bez
from anim import *

def skeleton(s, H=0.86, L=0.44, W=0.17, neck=((0, .14, .24), (0, .16, .26)), tail=5, tl=0.16, tdrop=-0.05, fz=0.30, foot=0.10):
    """H hip height, L half body length"""
    s.bone('root', V(0, 0, 0)); s.bone('hips', V(0, H, -L), 'root'); s.bone('spine', V(0, H*1.03, -L*.33), 'hips'); s.bone('chest', V(0, H*1.04, L*.42), 'spine')
    p = V(0, H*1.10, L*.95); s.bone('neck1', p, 'chest'); s.bone('neck2', p+V(*neck[0]), 'neck1'); s.bone('head', p+V(*neck[0])+V(*neck[1]), 'neck2')
    s.bone('jaw', s.pos('head')+V(0, -.05, .03), 'head')
    s.chain('tail', [V(0, H*1.02+tdrop*i, -L*1.28-tl*i) for i in range(tail)], 'hips')
    s.bone('fhip.L', V(W, H*.93, L*.62), 'chest'); s.bone('fknee.L', V(W*1.12, H*.55, L*.44), 'fhip.L'); s.bone('fank.L', V(W*1.12, H*.16, L*.66), 'fknee.L'); s.bone('fpaw.L', V(W*1.12, H*.06, L*.74), 'fank.L')
    s.bone('hhip.L', V(W*.95, H*.95, -L*.98), 'hips'); s.bone('hknee.L', V(W*1.15, H*.58, -L*.66), 'hhip.L'); s.bone('hank.L', V(W*1.15, H*.30, -L*1.30), 'hknee.L'); s.bone('hpaw.L', V(W*1.15, H*.07, -L*1.10), 'hank.L')
    s.mirror_bones()

def animate(s, H=0.86, stride=0.62, lift=0.16, run=True, heavy=1.0, tailn=5, breath=1.0, neckup=0, lunge=0.55):
    r = Rig(s)
    r.leg('F.L', 'fhip.L', 'fknee.L', 'fank.L', (0, 0, -1)); r.leg('F.R', 'fhip.R', 'fknee.R', 'fank.R', (0, 0, -1))
    r.leg('B.L', 'hhip.L', 'hknee.L', 'hank.L', (0, 0, 1)); r.leg('B.R', 'hhip.R', 'hknee.R', 'hank.R', (0, 0, 1))
    r.spring([f'tail{i+1}' for i in range(tailn)], 55, 6, 1.1)
    N = neckup
    def tailw(t, a=10, f=1, d=0): return {f'tail{i+1}': (6*osc(t, f, -.12*i)+d, a*osc(t, f, -.13*i), 0) for i in range(tailn)}
    def idle(t):
        b = osc(t); return P(pos=dict(hips=(0, .010*b*breath, 0)), spine=(1.2*b*breath, 0, 0), chest=(-1.5*b*breath, 2*osc(t, 1, .2), 0), neck1=(3*osc(t, 1, .1)+N, 5*osc(t, 1, .35), 0), neck2=(2*osc(t, 1, .2), 6*osc(t, 1, .4), 0), head=(-3*osc(t, 1, .3), 5*osc(t, 1, .5), 3*osc(t, 1, .1)), jaw=(4+3*osc(t, 2), 0, 0), **tailw(t))
    r.clip('idle', 2.6, idle, True)
    def alert(t):
        return add_pose(idle(t), P(neck1=(-14, 0, 0), head=(10, 0, 0), pos=dict(hips=(0, -.03*H, 0))))
    def gait(t, st, lf, ph, bob, duty):
        ik = {k: Rig.step(t, p, st, lf, duty) for k, p in zip(('F.L', 'F.R', 'B.L', 'B.R'), ph)}
        hr = {k: v for k, v in zip(('fank_L', 'fank_R', 'hank_L', 'hank_R'), [(50*ik[q][1]/lf, 0, 0) for q in ('F.L', 'F.R', 'B.L', 'B.R')])}
        return P(ik=ik, pos=dict(hips=(0, bob*osc(t, 2, .1), 0)), hips=(0, 3*osc(t), 3*osc(t, 1, .25)), spine=(2*osc(t, 2), -3*osc(t), 0), chest=(2*osc(t, 2, .3), -3*osc(t), -3*osc(t, 1, .25)), neck1=(5*osc(t, 2, .2)+N, 0, 0), neck2=(-3*osc(t, 2, .35), 0, 0), head=(-4*osc(t, 2, .3), 2*osc(t), 0), jaw=(6, 0, 0), **tailw(t, 12), **hr)
    r.clip('walk', 1.05*heavy, lambda t: gait(t, stride, lift, (0, .5, .75, .25), -.012, .64), True)
    def gallop(t):
        st = stride*1.75; ik = {'F.L': Rig.step(t, .0, st, lift*1.5, .42), 'F.R': Rig.step(t, .12, st, lift*1.5, .42), 'B.L': Rig.step(t, .52, st, lift*1.5, .42), 'B.R': Rig.step(t, .62, st, lift*1.5, .42)}
        a = osc(t, 1, .08); return P(ik=ik, pos=dict(hips=(0, .06*osc(t, 1, .55), 0)), hips=(13*a, 0, 0), spine=(-13*a, 0, 0), chest=(-10*a, 0, 0), neck1=(12*a+8+N, 0, 0), neck2=(5*a, 0, 0), head=(-10*a-6, 0, 0), jaw=(14, 0, 0), fank_L=(45*max(0, ik['F.L'][1]/lift), 0, 0), fank_R=(45*max(0, ik['F.R'][1]/lift), 0, 0), hank_L=(40*max(0, ik['B.L'][1]/lift), 0, 0), hank_R=(40*max(0, ik['B.R'][1]/lift), 0, 0), **{f'tail{i+1}': (-8+6*osc(t, 1, -.12*i), 5*osc(t, 1, -.1*i), 0) for i in range(tailn)})
    r.clip('run', .56*heavy, gallop, True)
    base = P(neck1=(N, 0, 0), jaw=(4, 0, 0)); h = H
    # bite lunge
    wind = P(pos=dict(hips=(0, -.13*h, -.20*h)), hips=(6, 0, 0), chest=(8, 0, 0), neck1=(-30+N, 0, 0), neck2=(-18, 0, 0), head=(34, 0, 0), jaw=(8, 0, 0), tail1=(18, 0, 0))
    snapo = P(pos=dict(hips=(0, .02*h, lunge*.8*h)), hips=(-6, 0, 0), spine=(-4, 0, 0), chest=(4, 0, 0), neck1=(22+N, 0, 0), neck2=(12, 0, 0), head=(-26, 0, 0), jaw=(46, 0, 0), ik={'F.L': (0, .10*h, lunge*h), 'F.R': (0, 0, lunge*.8*h), 'B.L': (0, 0, .1), 'B.R': (0, 0, 0)})
    bite = P(pos=dict(hips=(0, -.05*h, lunge*h)), hips=(4, 0, 0), chest=(8, 0, 0), neck1=(26+N, 6, 0), neck2=(16, 6, 0), head=(-10, 8, 14), jaw=(-3, 0, 0), ik={'F.L': (0, 0, lunge*h), 'F.R': (0, 0, lunge*.9*h), 'B.L': (0, 0, lunge*.4), 'B.R': (0, 0, lunge*.3)})
    r.clip('attack1', 1.25*heavy, keys((0, base), (.40, wind, 'out'), (.50, wind), (.60, snapo, 'in2'), (.67, bite, 'out'), (.76, bite), (1, base)))
    # claw swipe: rear up and rake
    up = P(pos=dict(hips=(0, -.10*h, -.12*h)), hips=(-26, 0, 0), spine=(-14, 10, 0), chest=(-10, 14, 0), neck1=(20+N, -8, 0), head=(18, -8, 0), jaw=(30, 0, 0), ik={'F.L': (.18*h, .80*h, .22*h), 'F.R': (-.02, .38*h, .12*h)}, fank_L=(-30, 0, 0))
    rake = P(pos=dict(hips=(0, -.06*h, .22*h)), hips=(4, 0, 0), spine=(4, -14, 0), chest=(8, -20, 0), neck1=(6+N, 8, 0), head=(-6, 8, 0), jaw=(18, 0, 0), ik={'F.L': (-.36*h, .12*h, .72*h), 'F.R': (0, 0, .20*h)}, fank_L=(40, 0, 20))
    r.clip('attack2', 1.45*heavy, keys((0, base), (.40, up, 'out'), (.50, up), (.62, rake, 'in2'), (.76, rake), (1, base)))
    # leap
    cr = P(pos=dict(hips=(0, -.30*h, -.12*h)), hips=(4, 0, 0), chest=(6, 0, 0), neck1=(-10+N, 0, 0), head=(12, 0, 0), jaw=(10, 0, 0))
    air = P(pos=dict(hips=(0, .55*h, .5*h)), hips=(-16, 0, 0), chest=(-8, 0, 0), neck1=(12+N, 0, 0), head=(4, 0, 0), jaw=(40, 0, 0), ik={'F.L': (.05, .85*h, 1.0*h), 'F.R': (-.05, .85*h, .95*h), 'B.L': (0, .35*h, .1*h), 'B.R': (0, .35*h, .1*h)}, tail1=(20, 0, 0))
    land = P(pos=dict(hips=(0, -.22*h, .6*h)), hips=(12, 0, 0), chest=(6, 0, 0), neck1=(18+N, 0, 0), head=(-8, 0, 0), jaw=(0, 0, 0), ik={'F.L': (.04, 0, .85*h), 'F.R': (-.04, 0, .8*h), 'B.L': (0, 0, .5*h), 'B.R': (0, 0, .5*h)})
    r.clip('attack3', 1.55*heavy, keys((0, base), (.36, cr, 'out'), (.46, cr), (.58, air, 'out'), (.68, land, 'in2'), (.80, land), (1, base)))
    hit = P(pos=dict(hips=(0, -.05*h, -.10*h)), hips=(4, 6, 0), chest=(-10, 12, 6), neck1=(-22+N, 18, 0), neck2=(-10, 12, 0), head=(-14, 14, 12), jaw=(32, 0, 0))
    r.clip('hit', .42, keys((0, base), (.22, hit, 'out'), (1, base)))
    st = P(pos=dict(hips=(0, -.34*h, -.05*h)), hips=(4, 0, 6), chest=(16, 0, -6), neck1=(34+N, 10, 0), neck2=(20, 8, 0), head=(16, 6, 14), jaw=(26, 0, 0), ik={'F.L': (.12*h, 0, .15*h), 'F.R': (-.12*h, 0, .1*h)})
    r.clip('stagger', 1.9, lambda t: keys((0, base), (.10, st, 'out'), (.80, add_pose(st, P(neck1=(5*sin(t*30)*.6, 4*sin(t*22), 0)))), (1, base))(t))
    ro1 = P(pos=dict(hips=(0, -.06*h, -.1*h)), chest=(6, 0, 0), neck1=(20+N, 0, 0), head=(20, 0, 0)); ro2 = P(pos=dict(hips=(0, .02, .05)), hips=(-4, 0, 0), chest=(-10, 0, 0), neck1=(-34+N, 0, 0), neck2=(-20, 0, 0), head=(-18, 0, 0), jaw=(44, 0, 0), tail1=(24, 0, 0))
    r.clip('roar', 1.8, lambda t: add_pose(keys((0, base), (.22, ro1), (.38, ro2, 'out'), (.78, ro2), (1, base))(t), P(head=(2*sin(t*90), 3*sin(t*70), 0)), 1 if .38 < t < .8 else 0))
    d1 = P(pos=dict(hips=(0, -.1*h, -.1*h)), chest=(-14, 8, 0), neck1=(-36+N, 10, 0), neck2=(-20, 0, 0), head=(-20, 0, 10), jaw=(44, 0, 0))
    d2 = P(pos=dict(hips=(.18*h, -.70*h, 0)), hips=(0, 0, -64), spine=(0, 6, -8), chest=(8, 8, -8), neck1=(30+N, 0, 0), neck2=(20, 0, 0), head=(12, 0, 0), jaw=(20, 0, 0), ik={'F.L': (.62*h, .12*h, .15*h), 'F.R': (.55*h, .02, .2*h), 'B.L': (.62*h, .12*h, 0), 'B.R': (.55*h, .02, .05)}, tail1=(-8, 20, 0))
    r.clip('death', 1.7, keys((0, base), (.22, d1, 'out'), (.62, d2, 'in2'), (.72, add_pose(d2, P(pos=dict(hips=(0, .03*h, 0))))), (.80, d2), (1, d2)))
    return r
QATK = [dict(clip='attack1', t0=.54, t1=.72, bones=['head', 'jaw'], dmg=1.0, reach=1.55, kind='melee'), dict(clip='attack2', t0=.52, t1=.70, bones=['fpaw_L', 'fank_L'], dmg=1.15, reach=1.35, kind='melee'), dict(clip='attack3', t0=.50, t1=.74, bones=['head', 'fpaw_L', 'fpaw_R'], dmg=1.35, reach=2.6, kind='leap', leap=2.0)]
