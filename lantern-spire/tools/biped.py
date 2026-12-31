"""Humanoid skeleton + animation sets. Rest pose: arms hanging in a relaxed A, facing +Z, .L at +X."""
from sculpt import V
from anim import *
def skeleton(s, hip=.92, sh=1.42, w=.20, hw=.10, arm=(.29, .27), out=.10, head=.22, neck=.08, knee=.5, footz=.0, legs=True, lean=0.0, armz=0.0, tail=None):
    s.bone('root', V(0, 0, 0)); s.bone('hips', V(0, hip, 0), 'root'); s.bone('spine', V(0, hip+(sh-hip)*.32, lean*.3), 'hips'); s.bone('chest', V(0, hip+(sh-hip)*.66, lean*.65), 'spine')
    s.bone('neck', V(0, sh+neck*.3, lean), 'chest'); s.bone('head', V(0, sh+neck, lean*1.15), 'neck'); s.bone('jaw', V(0, sh+neck+head*.25, lean*1.15+.03), 'head')
    s.bone('clav.L', V(w*.35, sh-.02, lean*.9), 'chest'); a = V(w, sh-.02, lean*.9); s.bone('arm.L', a, 'clav.L'); e = a+V(out*.55, -arm[0], -.01+armz*.3); s.bone('fore.L', e, 'arm.L'); h = e+V(out*.45, -arm[1], .04+armz); s.bone('hand.L', h, 'fore.L')
    if legs:
        s.bone('thigh.L', V(hw, hip-.03, 0), 'hips'); s.bone('shin.L', V(hw*1.1, hip*knee, .025), 'thigh.L'); s.bone('foot.L', V(hw*1.15, .085*hip/.92, -.015+footz), 'shin.L')
    s.mirror_bones(); s.bone('wpn', s.pos('hand.R')+V(0, -.05, .02), 'hand.R'); s.bone('wpnL', s.pos('hand.L')+V(0, -.05, .02), 'hand.L')

def animate(s, hip=.92, heavy=1.0, legs=True, arms='weapon', base=None, stride=.52, lift=.12, float_h=0.0, springs=(), wob=1.0, legw=0.0, speedy=False):
    """arms: weapon (right hand weapon) | claws | smash (two fisted) | cast"""
    r = Rig(s); h = hip
    if legs:
        r.leg('L', 'thigh.L', 'shin.L', 'foot.L', (0, 0, 1)); r.leg('R', 'thigh.R', 'shin.R', 'foot.R', (0, 0, 1))
    for sp in springs: r.spring(*sp)
    B = base or P(arm_R=(-18, 0, -8), fore_R=(-42, 0, 0), arm_L=(-12, 0, 10), fore_L=(-34, 0, 0), spine=(4, 0, 0), chest=(4, 0, 0), head=(-4, 0, 0))
    fl = lambda t, f=1: (0, float_h*osc(t, f), 0) if not legs else (0, 0, 0)
    def idle(t):
        b = osc(t); return add_pose(B, P(pos=dict(hips=(.012*osc(t, 1, .25)*wob, (.012*b if legs else float_h*b)*wob, 0)), spine=(1.5*b*wob, 0, 0), chest=(-2*b*wob, 2.5*osc(t, 1, .2)*wob, 0), head=(1.5*osc(t, 1, .4), 4*osc(t, 1, .55), 2*osc(t, 1, .15)), arm_L=(3*osc(t, 1, .1), 0, 3*b), arm_R=(3*osc(t, 1, .15), 0, -3*b), fore_L=(-4*osc(t, 1, .3), 0, 0), fore_R=(-4*osc(t, 1, .35), 0, 0), jaw=(3+3*b, 0, 0)))
    r.clip('idle', 2.8*heavy, idle, True)
    def walk(t, st=stride, lf=lift, duty=.6, lean=4, sw=26):
        a = osc(t); ik = dict(L=Rig.step(t, 0, st, lf, duty), R=Rig.step(t, .5, st, lf, duty)) if legs else {}
        ph = dict(foot_L=(40*ik['L'][1]/lf-0, 0, 0), foot_R=(40*ik['R'][1]/lf, 0, 0)) if legs else {}
        p = add_pose(B, P(ik=ik, pos=dict(hips=(.03*osc(t, 1, .05)*h if legs else 0, (-.02*h+.022*h*osc(t, 2, .05)) if legs else float_h*osc(t), 0)), hips=(0, 7*osc(t, 1, .25), 3*osc(t, 1, .0)), spine=(lean, -5*osc(t, 1, .25), -2*a), chest=(lean*.5, -8*osc(t, 1, .25), -2*a), head=(-lean, 6*osc(t, 1, .25), 0), arm_L=(sw*osc(t, 1, .25), 0, 2), arm_R=(-sw*.6*osc(t, 1, .25), 0, -2), fore_L=(-10+8*osc(t, 1, .3), 0, 0), **ph))
        return p
    r.clip('walk', (1.1 if not speedy else .85)*heavy, walk, True)
    r.clip('run', (.68 if not speedy else .55)*heavy, lambda t: add_pose(walk(t, stride*1.9, lift*2.0, .42, 15, 42), P(fore_L=(-35, 0, 0), fore_R=(-15, 0, 0), jaw=(12, 0, 0))), True)
    ft = lambda lz=0, rz=0, lx=0, rx=0, ly=0, ry=0: dict(L=(lx, ly, lz), R=(rx, ry, rz)) if legs else {}
    crouch = -.10*h if legs else -.04
    if arms in ('weapon', 'cast'):
        # 1 overhead chop
        w = add_pose(B, P(pos=dict(hips=(0, .0, -.12*h)), hips=(0, -14, 0), spine=(-10, -10, 0), chest=(-14, -14, 0), head=(12, 20, 0), arm_R=(-148, 0, -10), fore_R=(-28, 0, 0), arm_L=(-34, 0, 18), fore_L=(-30, 0, 0), ik=ft(.10*h, -.24*h)))
        k = add_pose(B, P(pos=dict(hips=(0, crouch*1.4, .30*h)), hips=(6, 16, 0), spine=(18, 10, 0), chest=(20, 14, 0), head=(-18, -14, 0), arm_R=(-38, 0, 14), fore_R=(24, 0, 0), arm_L=(28, 0, 22), ik=ft(.52*h, -.20*h)))
        r.clip('attack1', 1.35*heavy, keys((0, B), (.38, w, 'out'), (.50, add_pose(w, P(arm_R=(-8, 0, 0), chest=(-3, 0, 0)))), (.60, k, 'in'), (.76, add_pose(k, P(chest=(3, 0, 0)))), (1, B)))
        # 2 horizontal slash
        w = add_pose(B, P(pos=dict(hips=(0, crouch*.6, -.08*h)), hips=(0, -24, 0), spine=(4, -18, 0), chest=(2, -26, 0), head=(0, 46, 0), arm_R=(-46, -30, -74), fore_R=(-46, 0, 0), arm_L=(-50, 0, -10), fore_L=(-40, 0, 0), ik=ft(.16*h, -.18*h)))
        k = add_pose(B, P(pos=dict(hips=(0, crouch*.9, .20*h)), hips=(0, 26, 0), spine=(8, 22, 0), chest=(6, 32, 0), head=(-4, -44, 0), arm_R=(-62, 34, 24), fore_R=(8, 0, 0), arm_L=(24, 0, 34), fore_L=(-20, 0, 0), ik=ft(-.06*h, .34*h)))
        r.clip('attack2', 1.30*heavy, keys((0, B), (.36, w, 'out'), (.47, add_pose(w, P(chest=(0, -4, 0)))), (.60, k, 'in2'), (.74, add_pose(k, P(chest=(0, 5, 0)))), (1, B)))
        # 3 leaping thrust / slam
        w = add_pose(B, P(pos=dict(hips=(0, crouch*2.2, -.20*h)), hips=(4, -26, 0), spine=(10, -12, 0), chest=(8, -14, 0), head=(-12, 42, 0), arm_R=(26, 0, -26), fore_R=(-92, 0, 0), arm_L=(-72, 0, 0), fore_L=(-10, 0, 0), ik=ft(.18*h, -.30*h)))
        k = add_pose(B, P(pos=dict(hips=(0, crouch*1.5, .55*h)), hips=(6, 24, 0), spine=(14, 10, 0), chest=(10, 16, 0), head=(-18, -38, 0), arm_R=(-78, 0, 6), fore_R=(38, 0, 0), arm_L=(34, 0, 26), ik=ft(-.10*h, .82*h)))
        r.clip('attack3', 1.55*heavy, keys((0, B), (.40, w, 'out'), (.54, add_pose(w, P(pos=dict(hips=(0, -.03*h, -.03*h))))), (.62, k, 'in2'), (.80, k), (1, B)))
    else:
        cl = arms == 'claws'
        w = add_pose(B, P(pos=dict(hips=(0, crouch*.4, -.08*h)), hips=(0, -16, 0), spine=(-4, -14, 0), chest=(-6, -22, 0), head=(4, 34, 0), arm_R=(-70, -10, -62), fore_R=(-60, 0, 0), arm_L=(-30, 0, 14), fore_L=(-46, 0, 0), jaw=(22, 0, 0), ik=ft(.14*h, -.20*h)))
        k = add_pose(B, P(pos=dict(hips=(0, crouch*1.2, .28*h)), hips=(4, 20, 0), spine=(14, 18, 0), chest=(14, 26, 0), head=(-14, -36, 0), arm_R=(-58, 26, 26), fore_R=(-6, 0, 0), arm_L=(20, 0, 26), jaw=(30, 0, 0), ik=ft(.0, .42*h)))
        r.clip('attack1', 1.2*heavy, keys((0, B), (.38, w, 'out'), (.50, w), (.61, k, 'in2'), (.74, k), (1, B)))
        r.clip('attack2', 1.75*heavy, keys((0, B), (.24, w, 'out'), (.33, w), (.42, k, 'in2'), (.56, flip(add_pose(w, P(pos=dict(hips=(0, 0, .30*h)))))), (.67, flip(add_pose(k, P(pos=dict(hips=(0, 0, .18*h))))), 'in2'), (.80, flip(add_pose(k, P(pos=dict(hips=(0, 0, .18*h)))))), (1, B)))
        w = add_pose(B, P(pos=dict(hips=(0, .03*h, -.12*h)), spine=(-16, 0, 0), chest=(-20, 0, 0), head=(18, 0, 0), arm_R=(-160, 0, -14), fore_R=(-34, 0, 0), arm_L=(-160, 0, 14), fore_L=(-34, 0, 0), jaw=(34, 0, 0), ik=ft(.10*h, -.10*h)))
        k = add_pose(B, P(pos=dict(hips=(0, crouch*2.6, .22*h)), hips=(16, 0, 0), spine=(26, 0, 0), chest=(24, 0, 0), head=(-34, 0, 0), arm_R=(-46, 0, 10), fore_R=(14, 0, 0), arm_L=(-46, 0, -10), fore_L=(14, 0, 0), jaw=(10, 0, 0), ik=ft(.28*h, .05*h)))
        r.clip('attack3', 1.75*heavy, keys((0, B), (.40, w, 'out'), (.53, add_pose(w, P(chest=(-4, 0, 0)))), (.62, k, 'in'), (.80, k), (1, B)))
    # cast / summon
    c1 = add_pose(B, P(pos=dict(hips=(0, crouch*.8, 0)), spine=(12, 0, 0), chest=(14, 0, 0), head=(8, 0, 0), arm_R=(-60, 0, 26), fore_R=(-70, 0, 0), arm_L=(-60, 0, -26), fore_L=(-70, 0, 0)))
    c2 = add_pose(B, P(pos=dict(hips=(0, .02*h, 0)), spine=(-10, 0, 0), chest=(-16, 0, 0), head=(-18, 0, 0), arm_R=(-70, 0, -88), fore_R=(-18, 0, 0), arm_L=(-70, 0, 88), fore_L=(-18, 0, 0), jaw=(36, 0, 0)))
    r.clip('cast', 1.9*heavy, lambda t: add_pose(keys((0, B), (.34, c1), (.50, c2, 'back'), (.78, c2), (1, B))(t), P(head=(2*sin(t*80), 2*sin(t*60), 0)), 1 if .45 < t < .8 else 0))
    r.clip('roar', 1.9*heavy, lambda t: add_pose(keys((0, B), (.28, c1), (.42, c2, 'out'), (.80, c2), (1, B))(t), P(head=(3*sin(t*80), 3*sin(t*60), 0), chest=(1.5*sin(t*70), 0, 0)), 1 if .4 < t < .82 else 0))
    hit = add_pose(B, P(pos=dict(hips=(0, crouch*.4, -.10*h)), spine=(-10, 10, 0), chest=(-16, 18, 4), head=(-18, 14, 10), arm_R=(16, 0, -26), arm_L=(16, 0, 26), jaw=(20, 0, 0)))
    r.clip('hit', .45, keys((0, B), (.22, hit, 'out'), (1, B)))
    st = add_pose(B, P(pos=dict(hips=(0, crouch*3.0, -.05*h)), hips=(10, 0, 0), spine=(22, 0, 6), chest=(20, 6, 6), head=(26, 8, 8), arm_R=(-6, 0, -10), fore_R=(18, 0, 0), arm_L=(-6, 0, 10), fore_L=(18, 0, 0), ik=ft(.20*h, -.16*h)))
    r.clip('stagger', 2.0, lambda t: keys((0, B), (.10, st, 'out'), (.82, add_pose(st, P(chest=(4*osc(t, 2), 4*osc(t, 1.3), 0), head=(4*osc(t, 2, .2), 0, 0)))), (1, B))(t))
    d1 = add_pose(B, P(pos=dict(hips=(0, crouch, -.06*h)), spine=(-16, 0, 0), chest=(-20, 10, 0), head=(-24, 0, 10), arm_R=(-30, 0, -60), arm_L=(-30, 0, 60), jaw=(36, 0, 0)))
    if legs:
        kn = add_pose(B, P(pos=dict(hips=(0, -.46*h, .04*h)), spine=(18, 0, 0), chest=(18, 0, 0), head=(26, 0, 0), arm_R=(-4, 0, -8), fore_R=(20, 0, 0), arm_L=(-4, 0, 8), fore_L=(20, 0, 0), foot_L=(52, 0, 0), foot_R=(52, 0, 0), ik=ft(-.44*h, -.40*h)))
        d2 = P(pos=dict(hips=(0, -.86*h, .42*h)), hips=(84, 0, 0), spine=(-4, 0, 0), chest=(4, 8, 0), neck=(-20, 0, 0), head=(-10, 40, 0), arm_R=(-120, 0, -30), fore_R=(-20, 0, 0), arm_L=(-140, 0, 24), fore_L=(-24, 0, 0), foot_L=(70, 0, 0), foot_R=(70, 0, 0), ik=ft(-.46*h, -.40*h, .04, -.04, 0.02, 0.02))
        r.clip('death', 2.1, keys((0, B), (.18, d1, 'out'), (.42, kn, 'in2'), (.55, kn), (.76, d2, 'in2'), (.82, add_pose(d2, P(pos=dict(hips=(0, .025*h, 0))))), (.88, d2), (1, d2)))
    else:
        d2 = add_pose(B, P(pos=dict(hips=(0, -.75*h, .1)), hips=(30, 20, 10), spine=(24, 0, 0), chest=(26, 0, 0), head=(30, 10, 10), arm_R=(-60, 0, -20), arm_L=(-60, 0, 20)))
        r.clip('death', 1.9, keys((0, B), (.25, d1, 'out'), (.80, d2, 'in2'), (1, d2)))
    return r
WATK = [dict(clip='attack1', t0=.52, t1=.68, bones=['wpn'], dmg=1.15, reach=1.7, kind='melee', dir='v'), dict(clip='attack2', t0=.49, t1=.66, bones=['wpn'], dmg=1.0, reach=1.75, kind='melee', dir='h'), dict(clip='attack3', t0=.55, t1=.70, bones=['wpn'], dmg=1.35, reach=2.4, kind='melee', dir='t', leap=.8)]
CATK = [dict(clip='attack1', t0=.52, t1=.68, bones=['hand_R'], dmg=1.0, reach=1.5, kind='melee', dir='h'), dict(clip='attack2', t0=.34, t1=.72, bones=['hand_R', 'hand_L'], dmg=.9, reach=1.5, kind='melee', dir='h'), dict(clip='attack3', t0=.54, t1=.68, bones=['hand_R', 'hand_L'], dmg=1.4, reach=1.6, kind='melee', dir='v')]
SATK = [CATK[0], CATK[1], dict(CATK[2], kind='slam', radius=2.6)]
