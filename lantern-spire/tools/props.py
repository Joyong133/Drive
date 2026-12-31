"""All environment props. python3 props.py [name...]"""
import sys, os
from prop import *
from anim import TAU, sin, cos, pi
R = 'root'; L = {}
def reg(tris=1500, vox=.03, ao=1.5):
    def d(f): L[f.__name__] = (f, tris, vox, ao); return f
    return d
def base(s):
    s.tm('stone', 'cobblestone_floor_08', '#8a8680', '#6a6c70', 1.6, det=[(1, 1.6, .03)]); s.tm('brass', '~brass', '#b08a48', '#6a5a3c', 1); s.tm('iron', '~iron', '#4a4c54', '#38302c', 1); s.tm('wood', 'medieval_wood', '#8a7458', '#6c5a48', 1.4)
def disc(s, c, r, h, m, k=.02, n=(0, 1, 0)): c = V(*c); n = V(*n); s.cone(R, c, c+n*h, r, r, m, k)
def cyl(s, a, b, r0, r1, m, k=.02): s.cone(R, V(*a), V(*b), r0, r1, m, k)
def box(s, c, h, m, r=.02, Rm=None, k=.01): s.box(R, V(*c), h, m, r, k, Rm)

# ---------------------------------------------------------------- common
@reg(5200, .035, 2.5)
def great_lantern(s):
    base(s); s.em('glass', 'lantern', 4.6); s.tm('carve', 'castle_brick_07', '#9a948a', '#75706c', 1.8, det=[(1, 1.5, .04)])
    for r, y, h in ((2.6, 0, .30), (2.15, .30, .30), (1.75, .6, .26)): s.grp(.02); s.ell(R, V(0, y, 0), (r, h, r), 'carve', .05); box(s, (0, y+h/2-.05, 0), (r*.80, h/2, r*.80), 'carve', .06); box(s, (0, y+h/2-.05, 0), (r*.80, h/2, r*.80), 'carve', .06, rot(0, 45))
    s.grp(.05); cyl(s, (0, .7, 0), (0, 2.1, 0), .85, .55, 'carve', .1); s.torus(R, V(0, 2.15, 0), .72, .16, 'carve'); s.torus(R, V(0, 1.0, 0), .95, .12, 'carve'); s.grp(.01); s.torus(R, V(0, 2.42, 0), 1.06, .10, 'brass'); disc(s, (0, 2.34, 0), .90, .10, 'brass'); s.ell(R, V(0, 3.45, 0), (.80, 1.0, .80), 'glass', .01)
    for i in range(8): a = TAU*i/8; d = V(sin(a), 0, cos(a)); s.grp(.01); s.horn(R, [V(0, 2.42, 0)+d*1.02, V(0, 3.2, 0)+d*1.22, V(0, 4.3, 0)+d*1.0, V(0, 4.75, 0)+d*.35], .055, .05, 'brass', 8, .01)
    for y, r in ((3.0, 1.10), (4.0, 1.02)): s.torus(R, V(0, y, 0), r, .04, 'brass')
    s.grp(.02); s.shell([R], V(0, 5.25, 0), V(0, 4.60, 0), .12, 1.05, .06, 'brass', .7, 0, 0, 0); cyl(s, (0, 5.2, 0), (0, 5.8, 0), .12, .03, 'brass', .05); s.torus(R, V(0, 5.95, 0), .16, .04, 'brass', R=rot(90)); [s.claw(R, V(sin(a), 0, cos(a))*1.0+V(0, 4.62, 0), V(sin(a), .5, cos(a)), .40, .07, 'brass', -.4) for a in np.linspace(0, TAU, 9)[:-1]]
@reg(1500, .022)
def brazier(s):
    base(s); s.em('coal', 'lantern', .7); s.grp(.02); disc(s, (0, 0, 0), .42, .06, 'stone', .03); cyl(s, (0, .1, 0), (0, .75, 0), .16, .11, 'stone', .06); s.torus(R, V(0, .42, 0), .15, .035, 'brass'); s.grp(.01); s.ell(R, V(0, .98, 0), (.44, .26, .44), 'brass', .01); s.ell(R, V(0, 1.10, 0), (.38, .25, .38), 'brass', .01, op=1); s.torus(R, V(0, 1.06, 0), .43, .035, 'brass'); s.grp(.01); s.ell(R, V(0, 1.0, 0), (.33, .10, .33), 'coal', .02)
    for i in range(4): a = TAU*i/4; d = V(sin(a), 0, cos(a)); s.grp(.01); s.horn(R, [V(0, .10, 0)+d*.34, V(0, .5, 0)+d*.48, V(0, 1.05, 0)+d*.44, V(0, 1.32, 0)+d*.56], .03, .012, 'iron', 7, .01)
@reg(4200, .045, 2.5)
def gate(s):
    base(s); s.tm('carve', 'castle_brick_07', '#a09888', '#78726c', 2.0, det=[(1, 1.2, .05)]); m = s.mark()
    for y, w, h in ((.35, .62, .35), (1.0, .50, .35), (2.4, .42, 1.2), (3.75, .52, .22)): s.grp(.02); box(s, (1.85, y, 0), (w, h, w*.95), 'carve', .05)
    s.grp(.01); s.torus(R, V(1.85, 1.42, 0), .46, .06, 'brass'); s.crystal(R, V(1.85, 3.9, 0), V(1.85, 4.9, 0), .20, 'brass', .7); s.mirror(m)
    A = [V(1.85*cos(t), 3.75+1.85*sin(t), 0) for t in np.linspace(0, pi, 13)]; s.grp(.03)
    for i in range(12): c = (A[i]+A[i+1])/2; t = np.degrees(np.arctan2(c[1]-3.75, c[0])); box(s, c, (.42+(.10 if i in (5, 6) else 0), .235, .40), 'carve', .05, rot(0, 0, t))
    s.grp(.01); s.torus(R, V(0, 3.75, .40), 1.42, .05, 'brass', R=rot(90)) if False else None; s.ball(R, V(0, 5.78, .1), .26, 'brass', .02); [s.cone(R, V(0, 5.78, .1), V(.62*sin(a), 5.78+.62*cos(a), .1), .06, .01, 'brass', .02) for a in np.linspace(-1.6, 1.6, 7)]
    for i, r in enumerate((2.9, 2.5)): s.grp(.02); box(s, (0, .08+.16*i-.1, 0), (r, .10, 1.3-.25*i), 'carve', .03)
@reg(1700, .016, .8)
def chest(s):
    base(s); s.grp(.006); box(s, (0, .22, 0), (.42, .21, .28), 'wood', .02); box(s, (0, .30, 0), (.37, .20, .23), 'wood', .01) if False else None
    for x in (-.40, 0, .40): box(s, (x, .22, 0), (.035, .225, .30), 'brass', .01)
    box(s, (0, .03, 0), (.45, .035, .31), 'brass', .01); box(s, (0, .42, 0), (.44, .022, .30), 'brass', .008); box(s, (0, .34, .30), (.075, .09, .02), 'brass', .01); [s.ball(R, V(sx*.42, .05, sz*.28), .055, 'brass', .01) for sx in (-1, 1) for sz in (-1, 1)]
@reg(1300, .016, .8)
def chest_lid(s):
    base(s); s.grp(.006); cyl(s, (-.40, 0, .28), (.40, 0, .28), .27, .27, 'wood', .01); s.box(R, V(0, -.30, .28), (.6, .30, .4), 'wood', .01, .005, op=1); [s.torus(R, V(x, 0, .28), .275, .034, 'brass', R=rot(0, 0, 90)) for x in (-.40, 0, .40)]; s.box(R, V(0, -.33, .28), (.6, .30, .4), 'brass', .01, .005, op=1); s.ball(R, V(0, .02, .57), .05, 'brass', .01)
@reg(900, .014, .6)
def urn(s):
    base(s); s.tm('clay', 'clay_roof_tiles_02', '#b07a58', '#7a5444', 1.2, det=[(9, 6, .006)]); s.grp(.02); s.ell(R, V(0, .30, 0), (.24, .28, .24), 'clay', .05); cyl(s, (0, .52, 0), (0, .66, 0), .11, .13, 'clay', .06); s.torus(R, V(0, .68, 0), .13, .03, 'clay'); disc(s, (0, .03, 0), .13, .04, 'clay', .04); s.ell(R, V(0, .70, 0), (.10, .10, .10), 'clay', .02, op=1); s.grp(.005); s.torus(R, V(0, .36, 0), .235, .014, 'brass'); [s.horn(R, [V(x*.13, .62, 0), V(x*.32, .60, 0), V(x*.23, .40, 0)], .024, .02, 'clay', 5, .015) for x in (-1, 1)]
@reg(1500, .02)
def lamppost(s):
    base(s); s.em('glass', 'warm', 2.4); s.grp(.02); disc(s, (0, 0, 0), .20, .10, 'stone', .04); cyl(s, (0, .1, 0), (0, 2.5, 0), .055, .04, 'iron', .05); [s.torus(R, V(0, y, 0), .062, .02, 'brass') for y in (.4, 1.2, 2.3)]; s.horn(R, [V(0, 2.45, 0), V(0, 2.95, 0), V(.45, 2.95, 0), V(.48, 2.62, 0)], .038, .02, 'iron', 9, .02); q = V(.48, 2.28, 0); s.grp(.006); s.ell(R, q, (.12, .17, .12), 'glass', .01); s.shell([R], q+V(0, .33, 0), q+V(0, .16, 0), .02, .18, .014, 'brass', .8, 0, 0, 0); disc(s, q-V(0, .20, 0), .11, .02, 'brass'); [s.cone(R, q+V(.13*sin(a), -.18, .13*cos(a)), q+V(.14*sin(a), .17, .14*cos(a)), .011, .011, 'iron', .004) for a in np.linspace(0, TAU, 7)[:-1]]

# ---------------------------------------------------------------- 1 greenhouse
@reg(2600, .05, 3)
def g_arch(s):
    base(s); s.tm('mossy', 'mossy_cobblestone', '#8a9478', '#6c7c5c', 2); s.tm('vine', 'moss_wood', '#7a8c54', '#54682c', 1); m = s.mark(); s.grp(.03); box(s, (3.2, .5, 0), (.5, .55, .5), 'mossy', .08); s.grp(.02); B = bez([V(3.2, .9, 0), V(3.3, 4.4, 0), V(1.6, 6.4, 0), V(0, 6.6, 0)], 13); [s.cone(R, B[i], B[i+1], .11, .10, 'iron', .02) for i in range(12)]; B2 = B*V(.86, .93, 1)+V(0, 0, 0); [s.cone(R, B2[i], B2[i+1], .05, .05, 'iron', .02) for i in range(1, 12)]; [s.cone(R, B[i], B2[min(12, i+1)], .03, .03, 'iron', .02) for i in range(1, 12, 1)]; s.mirror(m); s.torus(R, V(0, 6.1, 0), .42, .05, 'brass', R=rot(90)); s.grp(.03); r = s.rng
    for k in range(5): pts = [B[i]+r.normal(0, .14, 3) for i in range(k % 3, 11, 2)]; [s.cone(R, a, b, .055, .045, 'vine', .05) for a, b in zip(pts, pts[1:])]
    for i in range(12): b = B[2+i % 9]*V(1 if i % 2 else -1, 1, 1); s.cone(R, b, b+V(r.normal(0, .15), -r.uniform(.4, 1.2), r.normal(0, .15)), .06, .015, 'vine', .05)
@reg(1500, .035)
def g_fern(s):
    s.tm('leaf', 'forest_leaves_03', '#6c9a44', '#4a7a34', .8); s.tm('leaf2', 'forest_leaves_03', '#8ab050', '#5c8a3a', .8)
    for i in range(13):
        a = 2.4*i; d = V(sin(a), 0, cos(a)); H = 1.25-.05*i; W = .5+.075*i; q = bez([V(0, 0, 0), d*W*.35+V(0, H*.9, 0), d*W*.9+V(0, H, 0), d*W*1.5+V(0, H*.45, 0)], 6); w = [.03, .10, .15, .14, .09, .015]; s.grp(.01); [s.cone(R, q[j], q[j+1], w[j], w[j+1], 'leaf' if i % 2 else 'leaf2', .03, 5, V(-d[0]*.5, 1, -d[2]*.5)) for j in range(5)]
@reg(1500, .07, 2.5)
def g_rock(s):
    s.tm('r', 'mossy_rock', '#8c9080', '#707a64', 2.4, det=[(1, .9, .20), (5, .8, .22), (1, 3, .05)]); s.grp(.05); s.ell(R, V(0, .5, 0), (1.3, 1.0, 1.0), 'r', .3); s.ell(R, V(.8, .3, .4), (.8, .7, .8), 'r', .3); s.ell(R, V(-.6, 1.0, -.2), (.7, .7, .6), 'r', .3)
@reg(4600, .06, 3)
def g_tree(s):
    s.tm('bark', 'moss_wood', '#8a7a60', '#6a7048', 1.6, det=[(3, 5, .05), (1, 1.6, .08)]); s.tm('leaf', 'forest_leaves_03', '#74984a', '#4c7034', 1.3, det=[(2, 3.2, .16), (1, 1.2, .20)]); s.grp(.08); r = s.rng; T = bez([V(0, 0, 0), V(.5, 1.8, .1), V(-.4, 3.2, .2), V(.3, 5.0, 0)], 9); rr = np.linspace(.50, .17, 9); [s.cone(R, T[i], T[i+1], rr[i], rr[i+1], 'bark', .1) for i in range(8)]
    for i in range(7): a = TAU*i/7; d = V(sin(a), 0, cos(a)); s.horn(R, [d*.15+V(0, .7, 0), d*.6+V(0, .35, 0), d*(1.1+.3*(i % 2))+V(0, -.1, 0)], .20, .05, 'bark', 5, .12)
    ends = []
    for i in range(6): a = 2.4*i; d = V(sin(a), .55, cos(a)); b = T[4+i % 4]; e = b+d*r.uniform(1.2, 1.9); s.horn(R, [b, b+d*.6+V(0, .1, 0), e], .13, .05, 'bark', 5, .06); ends.append(e)
    for e in ends+[T[-1]+V(0, .4, 0)]: s.grp(.12); q = r.uniform(.75, 1.15); s.ell(R, e+V(0, .2, 0), (q*1.2, q*.72, q*1.2), 'leaf', .3)
@reg(1400, .035)
def g_planter(s):
    base(s); s.tm('mossy', 'mossy_cobblestone', '#90987c', '#70805c', 1.5); s.tm('soil', 'forrest_ground_01', '#6a6050', None, 1.2); s.tm('leaf', 'forest_leaves_03', '#7aa04c', '#a85a78', .7); s.grp(.03); box(s, (0, .32, 0), (1.1, .34, .45), 'mossy', .06); s.box(R, V(0, .62, 0), (.94, .20, .31), 'mossy', .02, .02, op=1); box(s, (0, .40, 0), (.96, .1, .33), 'soil', .02); r = s.rng
    for i in range(20): b = V(r.uniform(-.85, .85), .45, r.uniform(-.24, .24)); d = V(r.normal(0, .35), 1, r.normal(0, .35)); s.grp(.01); q = [b, b+d*.25, b+d*.45+V(d[0]*.3, -.05, d[2]*.3)]; s.cone(R, q[0], q[1], .02, .065, 'leaf', .02, 3, V(1, 0, .3)); s.cone(R, q[1], q[2], .065, .01, 'leaf', .02, 3, V(1, 0, .3))
# ---------------------------------------------------------------- 2 salt mine
@reg(1500, .035)
def s_crystal(s):
    s.tm('salt', '~crystal', '#b8d8e8', '#88b8d8', 1); s.tm('r', 'rock_ground_02', '#8a8a8c', None, 1.6, det=[(1, 1.4, .1)]); r = s.rng; s.grp(.05); s.ell(R, V(0, .05, 0), (.9, .35, .8), 'r', .1)
    for i in range(13): a = 2.4*i; u = .10+.05*i; d = V(sin(a)*u*1.6, 1, cos(a)*u*1.6); LL = 2.3-.13*i+r.uniform(-.2, .2); b = V(sin(a), 0, cos(a))*u*.9; s.grp(.01); s.crystal(R, b, b+d/np.linalg.norm(d)*LL, .26-.011*i, 'salt', .3)
@reg(1500, .06, 2.5)
def s_stalag(s):
    s.tm('r', 'rock_face_03', '#8c8c92', '#70747c', 2.0, det=[(9, .9, .08), (1, 1.2, .14)]); s.tm('salt', '~crystal', '#c0dcea', '#90bcd8', 1); s.grp(.1); s.horn(R, [V(0, -.2, 0), V(.1, 1.8, 0), V(-.05, 3.8, .1)], .95, .06, 'r', 8, .2, pw=1.5, rigid=False); s.horn(R, [V(.9, -.2, .3), V(1.0, .9, .3), V(1.0, 1.8, .35)], .5, .05, 'r', 6, .2, pw=1.4); s.horn(R, [V(-.7, -.2, .6), V(-.75, .5, .6), V(-.8, 1.2, .6)], .4, .05, 'r', 5, .2, pw=1.4); [(s.grp(.01), s.crystal(R, V(.5*sin(a), .5+.4*i, .5*cos(a)), V(1.0*sin(a), .9+.45*i, 1.0*cos(a)), .10, 'salt', .4)) for i, a in enumerate((.5, 2.2, 4.0, 5.4))]
@reg(1700, .045, 2.5)
def s_frame(s):
    base(s); s.em('glass', 'warm', 2.4); m = s.mark(); s.grp(.02); box(s, (1.75, 1.75, 0), (.17, 1.8, .17), 'wood', .03, rot(0, 0, -4)); s.cone(R, V(1.75, 2.4, 0), V(1.0, 3.4, 0), .10, .10, 'wood', .02); [s.torus(R, V(1.76, y, 0), .22, .03, 'iron') for y in (.5, 2.9)]; s.mirror(m); box(s, (0, 3.6, 0), (2.4, .18, .20), 'wood', .03, rot(0, 0, 1.5)); box(s, (.3, 3.86, 0), (1.9, .07, .30), 'wood', .02, rot(0, 0, -2)); s.grp(.01); cyl(s, (.5, 3.45, .12), (.5, 3.0, .12), .012, .012, 'iron'); s.ell(R, V(.5, 2.82, .12), (.085, .13, .085), 'glass', .01); s.torus(R, V(.5, 2.98, .12), .09, .02, 'brass'); s.torus(R, V(.5, 2.68, .12), .09, .02, 'brass')
@reg(1900, .028)
def s_cart(s):
    base(s); s.tm('salt', '~crystal', '#c8e2ee', '#98c4dc', 1); s.tm('rust', 'rusty_metal_02', '#8a7468', None, 1.2); s.grp(.01); box(s, (0, .78, 0), (.82, .40, .52), 'rust', .05); s.box(R, V(0, 1.0, 0), (.74, .46, .44), 'rust', .03, .02, op=1); s.torus(R, V(0, .2, 0), .1, .01, 'iron') if False else None; box(s, (0, .36, 0), (.9, .06, .34), 'iron', .02); [s.cone(R, V(x, .22, z-.04), V(x, .22, z+.04), .21, .21, 'iron', .01) for x in (-.55, .55) for z in (-.42, .42)]; [box(s, (x, .78, 0), (.03, .42, .55), 'iron', .01) for x in (-.5, .5)]; r = s.rng; [(s.grp(.01), s.crystal(R, V(r.uniform(-.55, .55), .85, r.uniform(-.3, .3)), V(r.uniform(-.7, .7), r.uniform(1.25, 1.75), r.uniform(-.45, .45)), .13, 'salt', .4)) for i in range(11)]
# ---------------------------------------------------------------- 3 drowned archive
def books(s, x0, x1, y, z, d, rr, h=.30, m=('bk1', 'bk2', 'bk3')):
    x = x0
    while x < x1-.03:
        w = rr.uniform(.030, .075); hh = h*rr.uniform(.72, 1.0); t = rr.uniform(-5, 5) if rr.random() < .2 else 0
        if rr.random() > .10: box(s, (x+w, y+hh, z+rr.uniform(-.03, .02)), (w*.92, hh, d), m[rr.integers(3)], .012, rot(0, 0, t), .003)
        x += 2*w
def bkm(s): s.tm('bk1', 'velour_velvet', '#8a4a3c', '#6a3a48', .8); s.tm('bk2', 'velour_velvet', '#4a6478', '#3c4a68', .8); s.tm('bk3', 'velour_velvet', '#a08a58', '#6a7a54', .8)
@reg(4200, .034, 2)
def a_shelf(s):
    base(s); s.tm('dw', 'dark_wood', '#8c7a6a', '#6c6058', 1.4); bkm(s); r = s.rng; s.grp(.01); m = s.mark(); box(s, (1.35, 2.1, 0), (.11, 2.1, .34), 'dw', .03); s.ball(R, V(1.35, 4.42, 0), .15, 'brass', .02); s.mirror(m); box(s, (0, 2.1, -.28), (1.35, 2.1, .05), 'dw', .01); box(s, (0, 4.18, 0), (1.52, .11, .40), 'dw', .03); box(s, (0, .10, 0), (1.48, .12, .38), 'dw', .03); [box(s, (0, .22+.79*i, 0), (1.28, .04, .31), 'dw', .01) for i in range(1, 5)]; s.grp(.004); [books(s, -1.22, 1.22, .27+.79*i, .02, .20, r) for i in range(5)]
@reg(1700, .05, 2)
def a_column(s):
    base(s); s.tm('mar', 'marble_01', '#a8a8b0', '#8a909c', 1.8, det=[(1, 1.4, .03)]); s.grp(.03); box(s, (0, .18, 0), (.72, .20, .72), 'mar', .04); s.torus(R, V(0, .48, 0), .55, .13, 'mar'); cyl(s, (0, .5, 0), (0, 4.6, 0), .50, .42, 'mar', .06); [s.cone(R, V(.52*sin(a), .7, .52*cos(a)), V(.44*sin(a), 4.4, .44*cos(a)), .055, .05, 'mar', .03, op=1) for a in np.linspace(0, TAU, 13)[:-1]]; s.torus(R, V(0, 4.62, 0), .50, .12, 'mar'); box(s, (0, 4.92, 0), (.68, .18, .68), 'mar', .05); [s.torus(R, V(sx*.55, 4.74, 0), .16, .06, 'mar', R=rot(90)) for sx in (-1, 1)]; s.ell(R, V(.55, 5.05, .5), (.4, .34, .4), 'mar', .02, op=1)
@reg(1700, .028)
def a_books(s):
    bkm(s); s.tm('pg', 'velour_velvet', '#d8c8a0', '#b8a478', .8); r = s.rng
    for k in range(4):
        cx, cz = [(0, 0), (.55, .25), (-.45, .35), (.1, -.5)][k]; y = 0
        for i in range([7, 4, 5, 3][k]): h = r.uniform(.045, .085); w, d = r.uniform(.22, .32), r.uniform(.16, .24); Rm = rot(0, r.uniform(-40, 40)); c = V(cx+r.uniform(-.04, .04), y+h, cz+r.uniform(-.04, .04)); s.grp(.003); box(s, c+V(0, h*.82, 0), (w, h*.16, d), f'bk{r.integers(3)+1}', .01, Rm); box(s, c-V(0, h*.82, 0), (w, h*.16, d), f'bk{r.integers(3)+1}', .01, Rm); box(s, c, (w*.94, h*.8, d*.94), 'pg', .008, Rm); y += 2*h
@reg(2000, .035)
def a_coral(s):
    s.tm('c1', 'mossy_rock', '#c87a88', '#a85a90', 1.2, det=[(7, 5, .04)]); s.tm('c2', 'mossy_rock', '#6aa0a8', '#4a7898', 1.2, det=[(7, 7, .03)]); s.em('tip', '58d8ff', 1.6); r = s.rng
    def br(p, d, L_, w, dep, m):
        q = p+d*L_; s.cone(R, p, q, w, w*.78, m, .05)
        if dep == 0: s.ball(R, q, w*1.0, 'tip' if r.random() < .35 else m, .02); return
        for k in range(2+(r.random() < .35)): e = d+r.normal(0, .48, 3); e[1] = abs(e[1])*.8+.25; br(q, e/np.linalg.norm(e), L_*.80, w*.78, dep-1, m)
    s.grp(.04); br(V(0, -.05, 0), V(0, 1, 0), .55, .16, 3, 'c1'); s.grp(.04); br(V(.6, -.05, .3), V(.2, 1, 0), .34, .10, 2, 'c2'); br(V(-.5, -.05, .4), V(-.2, 1, 0), .36, .10, 2, 'c2')
# ---------------------------------------------------------------- 4 windmill plains
@reg(4600, .075, 3)
def w_mill(s):
    base(s); s.tm('wall', 'plastered_wall_04', '#b8a080', '#8a7460', 2.2, det=[(1, .8, .05)]); s.tm('roof', 'clay_roof_tiles_02', '#a86a48', '#7a4a38', 1.8); s.tm('sail', 'velour_velvet', '#d8c8a0', '#b09a70', 1.5); s.em('win', 'warm', 1.6); s.grp(.03); cyl(s, (0, -.2, 0), (0, 5.6, 0), 1.75, 1.15, 'wall', .05); [s.torus(R, V(0, y, 0), r, .10, 'wood') for y, r in ((.4, 1.75), (3.0, 1.48), (5.5, 1.20))]; s.shell([R], V(0, 7.4, 0), V(0, 5.55, 0), .06, 1.55, .09, 'roof', .85, 0, 0, 0); s.ell(R, V(0, 5.6, 0), (1.4, .2, 1.4), 'wood', .05); s.grp(.01); box(s, (0, 1.0, 1.62), (.42, 1.0, .20), 'wood', .06); [s.ell(R, V(1.42*sin(a), y, 1.42*cos(a)), (.24, .34, .24), 'win', .01) for a, y in ((.7, 3.6), (-.8, 2.6), (2.6, 4.0), (-2.5, 3.1))]; cyl(s, (0, 5.0, 1.0), (0, 5.0, 1.95), .13, .13, 'wood')
@reg(1700, .035, 2)
def w_vane(s):   # rotating sails, origin at hub
    base(s); s.tm('sail', 'velour_velvet', '#d8c8a0', '#b09a70', 1.5); s.grp(.01); s.ball(R, V(0, 0, 0), .24, 'brass', .02)
    for i in range(4):
        Rm = rot(0, 0, 90*i+8); f = lambda x, y, z=0: Rm @ V(x, y, z); s.grp(.01); s.cone(R, f(0, 0), f(0, 3.6), .075, .05, 'wood', .01); [s.cone(R, f(0, y), f(.85, y, .10), .028, .022, 'wood', .01) for y in np.linspace(.7, 3.5, 7)]; s.cone(R, f(.85, .7, .10), f(.85, 3.5, .10), .028, .028, 'wood', .01)
        if i != 2: s.grp(.005); s.tri(R, f(.04, .75, .03), f(.04, 3.45, .03), f(.84, .75, .12), .05, 'sail', .01); s.tri(R, f(.04, 3.45, .03), f(.84, 3.45 if i else 2.6, .12), f(.84, .75, .12), .05, 'sail', .01)
@reg(1300, .04)
def w_gear(s):
    s.tm('rust', 'rusty_metal_02', '#a08070', '#806050', 1.5); s.tm('r', 'aerial_grass_rock', '#8c8060', None, 1.5); s.grp(.02); Rm = rot(68, 24, 0); c = V(0, .75, 0); s.torus(R, c, 1.05, .16, 'rust', R=Rm); s.torus(R, c, .28, .13, 'rust', R=Rm); [s.box(R, c+Rm @ V(1.28*sin(a), 0, 1.28*cos(a)), (.14, .13, .17), 'rust', .03, .02, Rm @ rot(0, np.degrees(a))) for a in np.linspace(0, TAU, 13)[:-1]]; [s.cone(R, c, c+Rm @ V(sin(a), 0, cos(a)), .09, .09, 'rust', .03) for a in np.linspace(0, TAU, 6)[:-1]]; s.ell(R, V(0, -.08, 0), (1.1, .26, .8), 'r', .1)
@reg(1100, .035)
def w_fence(s):
    base(s); s.grp(.02); [box(s, (x, .55, 0), (.075, .62+.05*(i % 2), .075), 'wood', .02, rot(0, 0, (-4, 3, -2)[i])) for i, x in enumerate((-1.4, 0, 1.4))]; box(s, (-.1, .85, .07), (1.7, .065, .035), 'wood', .015, rot(0, 0, 2)); box(s, (.1, .45, .07), (1.7, .065, .035), 'wood', .015, rot(0, 0, -3)); s.torus(R, V(0, .87, .02), .12, .02, 'iron')
@reg(1500, .07, 2.5)
def w_rock(s):
    s.tm('r', 'rock_face', '#a09078', '#887a64', 2.4, det=[(10, 1.3, .12), (5, .9, .16), (1, 2.4, .05)]); s.grp(.05); s.ell(R, V(0, .6, 0), (1.2, 1.3, .9), 'r', .3); s.ell(R, V(.9, .2, .3), (.8, .7, .7), 'r', .3); s.ell(R, V(-.8, .3, -.2), (.7, .9, .6), 'r', .3)
# ---------------------------------------------------------------- 5 mushroom bazaar
def shroom(s, b, h, r, cap, bend=(0, 0), st='stem'):
    b = V(*b); t = b+V(bend[0], h, bend[1]); q = bez([b, b+V(-bend[0]*.4, h*.5, 0), t], 6); w = np.interp(np.linspace(0, 1, 6), [0, .3, 1], [r*.30, r*.17, r*.13]); s.grp(.03); [s.cone(R, q[i], q[i+1], w[i], w[i+1], st, .06) for i in range(5)]; s.torus(R, q[3], w[3]*1.5, r*.045, st); s.grp(.02); s.ell(R, t+V(0, r*.05, 0), (r, r*.58, r), cap, .02); s.ell(R, t-V(0, r*.25, 0), (r*.95, r*.40, r*.95), 'gill', .03, op=1); s.grp(.01); s.ell(R, t+V(0, r*.02, 0), (r*.86, r*.12, r*.86), 'gill', .02)
    for i in range(9): a = 2.4*i; e = .35+.13*i; rr = r*(.13-.007*i); s.ell(R, t+V(r*.98*cos(e)*sin(a), r*.05+r*.57*sin(e), r*.98*cos(e)*cos(a)), (rr, rr*.5, rr), 'spot', .01, frame_y(V(cos(e)*sin(a), sin(e)*1.4, cos(e)*cos(a))))
def shm(s, c1='#6a4aa0', c2='#3a4a98'): s.tm('stem', 'rock_pitted_mossy', '#c8b8c0', '#a090a8', 1.5, det=[(3, 4, .03)]); s.tm('cap', 'forest_leaves_03', c1, c2, 3, det=[(1, 1.5, .05)]); s.tm('cap2', 'forest_leaves_03', '#a85a78', '#783a68', 3, det=[(1, 1.5, .05)]); s.em('gill', '30b8d8', 1.1); s.em('spot', '7af0ff', 2.0)
@reg(3000, .06, 3)
def m_giant(s): shm(s); shroom(s, (0, 0, 0), 4.4, 1.9, 'cap', (.5, .2)); shroom(s, (1.1, 0, .5), 1.8, .75, 'cap2', (.3, .1)); shroom(s, (-.9, 0, .6), 1.1, .5, 'cap', (-.15, .1))
@reg(1900, .035)
def m_cluster(s): shm(s, '#a05a48', '#7a3a60'); [shroom(s, p, h, r, c, b) for p, h, r, c, b in (((0, 0, 0), .95, .46, 'cap', (.05, 0)), ((.45, 0, .2), .62, .32, 'cap2', (.12, .05)), ((-.4, 0, .25), .45, .27, 'cap', (-.1, 0)), ((.1, 0, .5), .32, .20, 'cap2', (0, .08)))]
@reg(3400, .045, 2)
def m_stall(s):
    base(s); shm(s); s.tm('cloth', 'velour_velvet', '#c86a8a', '#7a4aa0', 1.4); s.em('glass', 'ffb060', 2.4); s.grp(.02); [cyl(s, (x, 0, z), (x*1.03, 2.55+(.35 if z < 0 else 0), z), .075, .06, 'wood') for x in (-1.35, 1.35) for z in (-.7, .7)]; box(s, (0, .55, .55), (1.45, .52, .34), 'wood', .04); box(s, (0, 1.10, .55), (1.58, .05, .45), 'wood', .02); s.grp(.01)
    for i in range(8): x0, x1 = -1.6+.4*i, -1.2+.4*i; a, b, c, d = V(x0, 3.05, -.85), V(x1, 3.05, -.85), V(x0, 2.5-.07*(i % 2), 1.15), V(x1, 2.5-.07*(i % 2), 1.15); mt = 'cloth' if i % 2 else 'stem'; s.tri(R, a, b, c, .03, mt, .01); s.tri(R, b, c, d, .03, mt, .01); s.tri(R, c, d, (c+d)/2-V(0, .26, 0), .03, mt, .01)
    r = s.rng; [(s.grp(.01), s.ell(R, V(-1.2+.3*i, 1.22, .55+r.uniform(-.2, .2)), (.11, .10, .11), ['cap', 'cap2', 'glass'][i % 3], .02)) for i in range(9)]; [(s.grp(.006), cyl(s, (x, 2.55, .9), (x, 2.25, .9), .01, .01, 'iron'), s.ell(R, V(x, 2.10, .9), (.12, .16, .12), 'glass', .01)) for x in (-.9, 0, .9)]
@reg(2200, .06, 3)
def m_root(s):
    s.tm('bark', 'moss_wood', '#7a6a78', '#5a5a70', 1.6, det=[(3, 4, .06), (1, 1.4, .09)]); shm(s); s.grp(.08); [s.horn(R, [V(x0, -.3, z0), V(x0*1.1, 3.4+j*.3, z0), V(-x0*.9, 3.9-j*.4, -z0), V(-x0*1.05, -.3, -z0)], .42-.09*j, .30-.05*j, 'bark', 11, .10, rigid=False) for j, (x0, z0) in enumerate(((2.3, .2), (2.0, -.35), (2.5, .5)))]; [shroom(s, p, .25, r, c) for p, r, c in (((-.9, 2.72, .1), .32, 'cap'), ((.4, 2.85, 0), .42, 'cap2'), ((1.3, 2.42, .1), .27, 'cap'))]
# ---------------------------------------------------------------- 6 frost belfry
@reg(1500, .05, 2)
def f_ice(s):
    s.tm('ice', '~ice', '#c0e0f0', '#90c0e0', 1); s.tm('sn', 'snow_02', '#c8d0d8', None, 1.8, det=[(1, 1, .1)]); s.grp(.1); s.ell(R, V(0, -.05, 0), (1.3, .42, 1.1), 'sn', .2); r = s.rng
    for i in range(10): a = 2.4*i; u = .08+.075*i; d = V(sin(a)*u*1.3, 1, cos(a)*u*1.3); LL = 2.9-.24*i; b = V(sin(a), 0, cos(a))*u; s.grp(.02); s.crystal(R, b, b+d/np.linalg.norm(d)*LL, .27-.013*i, 'ice', .75)
@reg(3000, .055, 3)
def f_pine(s):
    s.tm('bark', 'medieval_wood', '#6a5a50', None, 1.4); s.tm('ndl', 'forest_leaves_03', '#48685c', '#384e50', 1.2, det=[(3, 5, .07), (1, 2, .09)]); s.tm('sn', 'snow_02', '#d4dce4', None, 1.6, det=[(1, 1.6, .06)]); s.grp(.04); cyl(s, (0, -.2, 0), (0, 5.6, 0), .24, .06, 'bark')
    for i in range(6): y = 1.0+.88*i; r0 = 1.62-.235*i; s.grp(.04); s.shell([R], V(0, y+1.05, 0), V(0, y, 0), .05, r0, .13, 'ndl', .9, 9+i % 2, .14, .22, ph=i*1.3); s.shell([R], V(0, y+1.13, 0), V(0, y+.24, 0), .03, r0*.76, .085, 'sn', .9, 9+i % 2, .11, .28, ph=i*1.3)
@reg(3300, .05, 2.5)
def f_bell(s):
    base(s); s.tm('wall', 'castle_brick_02_white', '#a0a8b4', '#7c8698', 1.8, det=[(1, 1.4, .03)]); s.tm('sn', 'snow_02', '#d4dce4', None, 1.6, det=[(1, 1.6, .06)]); m = s.mark(); s.grp(.02); box(s, (1.5, 1.8, 0), (.36, 1.9, .36), 'wall', .05); box(s, (1.5, 3.8, 0), (.48, .14, .48), 'wall', .04); s.grp(.08); s.ell(R, V(1.5, 3.98, 0), (.46, .14, .44), 'sn', .1); s.mirror(m); s.grp(.02); box(s, (0, 3.5, 0), (1.6, .16, .16), 'wood', .03); s.grp(.01); s.shell([R], V(0, 3.15, 0), V(0, 1.75, 0), .30, .80, .06, 'brass', 1.8, 0, 0, 0); s.ell(R, V(0, 3.12, 0), (.36, .20, .36), 'brass', .05); s.torus(R, V(0, 1.80, 0), .80, .075, 'brass'); s.torus(R, V(0, 2.25, 0), .56, .03, 'brass'); s.torus(R, V(0, 3.38, 0), .12, .04, 'iron', R=rot(90)); cyl(s, (0, 2.8, 0), (0, 1.7, 0), .035, .035, 'iron'); s.ball(R, V(0, 1.62, 0), .15, 'iron')
@reg(1600, .05, 2.5)
def f_pillar(s):
    s.tm('wall', 'castle_brick_02_white', '#a0a8b4', '#7c8698', 1.8, det=[(1, 1.4, .04)]); s.tm('ice', '~ice', '#c0e0f0', '#90c0e0', 1); s.tm('sn', 'snow_02', '#d4dce4', None, 1.6, det=[(1, 1.6, .06)]); s.grp(.03); box(s, (0, .2, 0), (.72, .24, .72), 'wall', .05); box(s, (0, 2.2, 0), (.48, 2.0, .48), 'wall', .05); s.ell(R, V(.3, 4.3, .2), (.6, .5, .6), 'wall', .02, op=1); s.grp(.1); s.ell(R, V(-.1, 4.0, -.1), (.5, .22, .5), 'sn', .1); s.ell(R, V(0, 0, .3), (1.1, .34, 1.0), 'sn', .2); [(s.grp(.02), s.crystal(R, V(x, y, z), V(x*1.2, y-l, z*1.2), .10, 'ice', .8)) for x, y, z, l in ((.45, 3.4, .3, 1.0), (-.45, 3.2, .35, .8), (.2, 3.5, .5, 1.3), (-.2, 3.1, .5, .7))]
# ---------------------------------------------------------------- 7 ember foundry
@reg(3200, .06, 3)
def e_furnace(s):
    base(s); s.tm('br', 'dark_brick_wall', '#8a6a5c', '#5c4a48', 2.0, det=[(1, 1.2, .04)]); s.tm('mt', 'rusty_metal_02', '#7a6458', None, 1.5); s.em('lava', 'ff7818', 2.4); s.grp(.04); s.shell([R], V(0, 3.4, 0), V(0, -.1, 0), .85, 1.6, .24, 'br', .8, 0, 0, 0); cyl(s, (0, 3.3, 0), (0, 6.2, 0), .62, .50, 'br', .1); [s.torus(R, V(0, y, 0), r, .09, 'mt') for y, r in ((.5, 1.62), (1.9, 1.34), (3.3, .98), (4.8, .60), (6.2, .56))]; s.ell(R, V(0, .95, 1.5), (.62, .72, .6), 'br', .05, op=1); s.grp(.01); s.ell(R, V(0, .85, .75), (.75, .75, .7), 'lava', .02); [cyl(s, (x, .25, 1.52-abs(x)*.25), (x, 1.65, 1.42-abs(x)*.25), .045, .045, 'mt') for x in (-.4, -.13, .13, .4)]; s.torus(R, V(0, .95, 1.42), .68, .09, 'mt', R=rot(84))
@reg(1500, .06, 2.5)
def e_basalt(s):
    s.tm('b', 'rock_wall_10', '#5c5450', '#48403e', 2.0, det=[(1, 1.6, .04)]); s.em('lava', 'ff6410', 2.0); r = s.rng
    for i in range(12): a = 2.4*i; u = .30*np.sqrt(i)*1.02; c = V(sin(a)*u, -.2, cos(a)*u); h = 2.9*np.exp(-u*.9)+r.uniform(.1, .7); s.grp(.01); q = s._q(CRYSTAL, c, np.eye(3)); q[9] = .30; q[10] = h; q[12] = .04; q[13] = 0; s._add(q, R, 'b', .01, 0, True)
    s.grp(.05); s.ell(R, V(0, .02, 0), (1.35, .14, 1.35), 'lava', .05)
@reg(1700, .035)
def e_crucible(s):
    base(s); s.tm('mt', 'rusty_metal_02', '#8a7264', '#5c5450', 1.4); s.em('lava', 'ff8a20', 2.8); s.grp(.02); s.ell(R, V(0, .85, 0), (.72, .72, .72), 'mt', .02); s.ell(R, V(0, 1.35, 0), (.62, .72, .62), 'mt', .02, op=1); s.torus(R, V(0, 1.15, 0), .67, .075, 'mt'); [s.horn(R, [V(.55*sin(a), .6, .55*cos(a)), V(.95*sin(a), .4, .95*cos(a)), V(.85*sin(a), -.1, .85*cos(a))], .10, .08, 'iron', 6, .03) for a in (0, 2.1, 4.2)]; s.grp(.01); s.ell(R, V(0, .98, 0), (.63, .10, .63), 'lava', .02)
@reg(1700, .045, 2)
def e_pipes(s):
    s.tm('mt', 'rusty_metal_02', '#8a7060', '#5c5048', 1.4); s.tm('mp', 'metal_plate', '#7a7470', None, 1.4); s.em('win', 'ff7a20', 2.2); s.grp(.02); [(s.limb(R, [V(x, -.2, z), V(x, h, z), V(x+dx, h+.3, z), V(x+dx*2, h+.3, z)], [r]*4, 'mt', .02), [s.torus(R, V(x, y, z), r*1.05, .05, 'mp') for y in np.linspace(.3, h-.2, 4)]) for x, z, h, r, dx in ((-.7, 0, 2.8, .24, .25), (0, .3, 2.0, .17, -.25), (.75, -.1, 3.5, .28, -.3))]; s.grp(.01); box(s, (.2, .6, 0), (1.0, .62, .32), 'mp', .05); [s.ell(R, V(x, .75, .32), (.13, .13, .06), 'win', .01) for x in (-.3, .2, .7)]; [s.torus(R, V(x, .75, .34), .14, .03, 'mt', R=rot(90)) for x in (-.3, .2, .7)]
# ---------------------------------------------------------------- 8 mirror desert
@reg(1700, .06, 2.5)
def d_obelisk(s):
    base(s); s.tm('st', 'sandstone_blocks_05', '#b89870', '#98785c', 2.2, det=[(1, 1.2, .04)]); s.em('rune', 'ffc860', 1.6); s.grp(.03); box(s, (0, .3, 0), (.95, .35, .95), 'st', .06); s.crystal(R, V(0, .4, 0), V(0, 5.6, 0), .62, 'st', .16, .02, ang=.5); s.grp(.01); [box(s, (0, 1.6+.72*i, .60), (.13+.05*(i % 2), .035, .05), 'rune', .01, rot(0, 0, 45*(i % 3))) for i in range(4)]; [s.torus(R, V(0, y, 0), .66, .05, 'brass') for y in (.98, 4.35)]
@reg(1500, .05, 2)
def d_glass(s):
    s.tm('gl', '~glass', '#c8b890', '#88b0b0', 1); s.tm('sand', 'sand_02', '#b89a70', None, 1.8, det=[(1, 1, .08)]); r = s.rng; s.grp(.1); s.ell(R, V(0, -.1, 0), (1.5, .4, 1.3), 'sand', .2)
    for i in range(9): a = 2.4*i; u = .15+.10*i; d = V(sin(a)*.55, .9, cos(a)*.55)+r.normal(0, .18, 3); d /= np.linalg.norm(d); b = V(sin(a), 0, cos(a))*u*.8-d*.2; LL = 2.5-.18*i; w = .42-.025*i; s.grp(.01); s.cone(R, b, b+d*LL*.6, w*.6, w, 'gl', .01, 5, V(cos(a), .1, -sin(a))); s.cone(R, b+d*LL*.6, b+d*LL, w, .01, 'gl', .01, 5, V(cos(a), .1, -sin(a)))
@reg(2300, .07, 3)
def d_arch(s):
    s.tm('st', 'cliff_side', '#c09a70', '#a07a58', 2.8, det=[(10, 1.1, .12), (1, 1.0, .16)]); s.grp(.1); s.horn(R, [V(-2.7, -.4, 0), V(-2.6, 4.8, .2), V(2.4, 5.2, -.2), V(2.8, -.4, 0)], 1.0, .85, 'st', 12, .2, rigid=False); s.ell(R, V(-2.8, .1, 0), (1.3, .8, 1.2), 'st', .3); s.ell(R, V(2.9, .1, .1), (1.3, .7, 1.1), 'st', .3)
@reg(1900, .05, 2.5)
def d_ribs(s):
    s.tm('bn', 'marble_01', '#d8c8a4', '#b09a74', 1.8, det=[(3, 3, .03), (1, 2, .04)]); s.tm('sand', 'sand_02', '#b89a70', None, 1.8, det=[(1, 1, .08)]); s.grp(.03); [s.ell(R, V(0, .22+.10*sin(i), -2.1+.7*i), (.24, .22, .27), 'bn', .05) for i in range(7)]; [s.horn(R, [V(x*.18, .30, -1.8+.7*i), V(x*1.5, .9, -1.8+.7*i), V(x*1.35, 2.1-.15*abs(i-2), -1.7+.7*i), V(x*.55, 2.7-.2*abs(i-2), -1.6+.7*i)], .13, .035, 'bn', 8, .03) for i in range(6) for x in (-1, 1) if not (i == 3 and x == 1)]; s.grp(.1); s.ell(R, V(0, -.15, 0), (1.5, .36, 2.6), 'sand', .2)
# ---------------------------------------------------------------- 9 umbral theatre
@reg(2600, .055, 2.5)
def t_curtain(s):
    base(s); s.tm('vel', 'velour_velvet', '#a83444', '#6a2030', 1.6, det=[(1, 1, .03)]); s.grp(.03); n = 34
    for i in range(n): x = -2.0+4.0*i/(n-1); z = .13*sin(i*1.35)+.05*sin(i*.6); g = min(1, abs(x)/1.2); s.cone(R, V(x, 4.9, z*.6), V(x+(.20*np.sign(x) if abs(x) < 1.2 else 0), .06, z*1.2), .085, .105, 'vel', .06)
    for i in range(3): x = -1.33+1.33*i; [s.horn(R, [V(x-.68, 5.0, .18), V(x-.4, 5.0-d, .30), V(x+.4, 5.0-d, .30), V(x+.68, 5.0, .18)], .10, .10, 'vel', 7, .05) for d in (.35, .8, 1.25)]
    s.grp(.01); cyl(s, (-2.3, 5.0, 0), (2.3, 5.0, 0), .09, .09, 'brass'); [s.ball(R, V(x, 5.0, 0), .17, 'brass') for x in (-2.35, 2.35)]; [s.horn(R, [V(x-.68, 4.9, .30), V(x-.4, 3.55, .42), V(x+.4, 3.55, .42), V(x+.68, 4.9, .30)], .03, .03, 'brass', 8, .01) for x in (-1.33, 0, 1.33)]
@reg(1500, .028)
def t_candle(s):
    base(s); s.tm('wax', 'marble_01', '#e0d4b8', None, 1); s.em('fl', 'ffa040', 3.0); s.grp(.015); disc(s, (0, 0, 0), .32, .04, 'brass', .02); cyl(s, (0, .05, 0), (0, 1.65, 0), .045, .035, 'brass', .04); [s.ball(R, V(0, y, 0), r, 'brass', .04) for y, r in ((.3, .09), (.9, .07), (1.4, .08))]; s.grp(.01)
    for i in range(7): a = TAU*i/6; e = V(0, 1.95, 0) if i == 6 else V(.48*sin(a), 1.62, .48*cos(a)); s.horn(R, [V(0, 1.35, 0), V(e[0]*.7, 1.15, e[2]*.7), V(e[0]*1.1, 1.35, e[2]*1.1), e], .026, .02, 'brass', 6, .01); s.torus(R, e, .055, .018, 'brass'); cyl(s, e, e+V(0, .20, 0), .032, .030, 'wax'); s.cone(R, e+V(0, .27, 0), e+V(0, .37, 0), .024, .004, 'fl', .005)
@reg(2400, .055, 2.5)
def t_mask(s):   # toppled colossal mask
    base(s); s.tm('msk', 'marble_01', '#c8bca8', '#a0948a', 2, det=[(4, 1.0, .03), (1, 1.5, .03)]); s.tm('dk', 'velour_velvet', '#2a1c28', None, 1); Rm = rot(-24, 0, 14); c = V(0, 1.5, 0); f = lambda *p: c+Rm @ V(*p); s.grp(.03); s.ell(R, c, (1.35, 1.85, .72), 'msk', .05, Rm); s.ell(R, f(0, 0, -.5), (1.3, 1.8, .7), 'msk', .05, Rm, op=1); s.cone(R, f(0, .35, .62), f(0, -.35, .92), .13, .20, 'msk', .15); [s.ell(R, f(x*.55, .35, .65), (.36, .17, .5), 'dk', .08, Rm @ rot(0, 0, x*18), op=1) for x in (-1, 1)]; [s.horn(R, [f(x*.2, .62, .72), f(x*.65, .95, .62), f(x*1.1, .60, .32)], .09, .06, 'msk', 6, .08) for x in (-1, 1)]; q = [f(-.62, -.62, .58), f(0, -1.18, .66), f(.62, -.55, .58)]; B = bez(q, 7); [s.cone(R, B[i], B[i+1], .11, .11, 'dk', .03, op=1) for i in range(6)]; s.grp(.01); ring = [f(1.36*sin(a), 1.86*cos(a), -.02) for a in np.linspace(0, TAU, 25)]; [s.cone(R, ring[i], ring[i+1], .07, .07, 'brass', .01) for i in range(24)]
@reg(2400, .05, 2)
def t_seats(s):
    base(s); s.tm('vel', 'velour_velvet', '#a03848', '#702838', 1.2); s.tm('dw', 'dark_paneled_wood', '#7a5c50', None, 1.4)
    for i in range(4): x = -1.2+.8*i; t = (0, 6, 0, -9)[i]; Rm = rot(-8, 0, t); s.grp(.03); box(s, (x, .48, .08), (.31, .09, .30), 'vel', .06, rot(4, 0, t)); box(s, V(x, 1.0, -.24), (.31, .46, .08), 'vel', .07, Rm); s.ell(R, V(x, 1.42, -.30), (.28, .14, .07), 'vel', .06)
    s.grp(.01); [box(s, (-1.6+.8*i, .42, .02), (.045, .46, .33), 'dw', .02) for i in range(5)]; [s.torus(R, V(-1.6+.8*i, .84, .28), .05, .025, 'brass', R=rot(0, 0, 90)) for i in range(5)]
@reg(1900, .05, 2.5)
def t_column(s):
    base(s); s.tm('dw', 'dark_paneled_wood', '#8a6454', '#6a4a44', 1.6); s.grp(.02); box(s, (0, .3, 0), (.62, .32, .62), 'dw', .05); cyl(s, (0, .6, 0), (0, 5.0, 0), .40, .34, 'dw', .06); [s.torus(R, V(0, y, 0), r, .07, 'brass') for y, r in ((.72, .46), (4.8, .40), (2.6, .40))]; H = [V(.42*sin(t*3.2), .8+t*.99, .42*cos(t*3.2)) for t in np.linspace(0, 4, 32)]; [s.cone(R, a, b, .055, .055, 'brass', .03) for a, b in zip(H, H[1:])]; s.grp(.03); box(s, (0, 5.2, 0), (.60, .20, .60), 'dw', .05)
# ---------------------------------------------------------------- 10 starless crown
@reg(2200, .07, 3)
def c_float(s):
    s.tm('mar', 'patterned_slate_tiles', '#8a90b0', '#686e90', 2, det=[(1, 1, .04)]); s.tm('r', 'marble_cliff_03', '#6a6e90', '#4a4e70', 2.6, det=[(5, 1.0, .20), (1, 1.2, .14)]); s.em('st', '7f9cff', 1.6); s.grp(.04); s.ell(R, V(0, -1.0, 0), (1.55, 1.5, 1.35), 'r', .3); s.box(R, V(0, .9, 0), (3, .9, 3), 'mar', .02, .05, op=1); s.horn(R, [V(.2, -1.6, 0), V(0, -2.7, .1), V(-.2, -3.6, 0)], .9, .1, 'r', 6, .3); r = s.rng; [(s.grp(.01), s.crystal(R, V(1.2*sin(a), -1.0, 1.1*cos(a)), V(1.75*sin(a), -.6+.3*sin(3*a), 1.6*cos(a)), .13, 'st', .6)) for a in (.4, 1.9, 3.3, 4.9)]
@reg(1800, .05, 2.5)
def c_column(s):
    base(s); s.tm('mar', 'marble_01', '#a0a8c8', '#7880a8', 1.8, det=[(1, 1.4, .03)]); s.em('st', '7f9cff', 1.6); s.grp(.03); box(s, (0, .18, 0), (.70, .20, .70), 'mar', .05); s.torus(R, V(0, .46, 0), .54, .12, 'brass'); cyl(s, (0, .5, 0), (0, 2.9, 0), .47, .43, 'mar', .06); [s.cone(R, V(.50*sin(a), .7, .50*cos(a)), V(.46*sin(a), 3.2, .46*cos(a)), .055, .05, 'mar', .03, op=1) for a in np.linspace(0, TAU, 13)[:-1]]; s.ell(R, V(.2, 3.35, .1), (.7, .45, .7), 'mar', .02, op=1); s.grp(.03); s.cone(R, V(.08, 3.9, 0), V(.22, 5.0, .06), .41, .39, 'mar', .05); s.ell(R, V(0, 3.75, -.1), (.6, .32, .6), 'mar', .02, op=1); s.torus(R, V(.24, 5.1, .06), .46, .12, 'brass', R=rot(3, 0, -7)); s.grp(.01); s.crystal(R, V(.05, 3.15, 0), V(.09, 3.72, .01), .11, 'st', .5)
@reg(2400, .045, 2.5)
def c_sphere(s):
    base(s); s.tm('mar', 'marble_01', '#a0a8c8', '#7880a8', 1.8); s.em('st', '9cb0ff', 1.8); s.grp(.03); box(s, (0, .2, 0), (.62, .22, .62), 'mar', .05); cyl(s, (0, .4, 0), (0, 1.0, 0), .28, .16, 'mar', .08); c = V(0, 2.35, 0); s.grp(.01); [s.torus(R, c, r, .045, 'brass', R=Rm) for r, Rm in ((1.28, rot(90)), (1.18, rot(28, 0, 20)), (1.08, rot(64, 40, 0)), (.92, rot(-40, 10, 60)))]; s.crystal(R, c-V(0, .28, 0), c+V(0, .34, 0), .19, 'st', .5); cyl(s, (0, 1.0, 0), (0, 1.12, 0), .12, .12, 'brass'); cyl(s, c-V(0, 1.2, 0), c-V(0, .3, 0), .03, .03, 'brass'); [s.ball(R, c+V(1.28*sin(a), 1.28*cos(a), 0), .075, 'brass') for a in np.linspace(0, TAU, 9)[:-1]]
@reg(1300, .04)
def c_star(s):
    s.em('st', '7c98ff', 1.4); s.tm('r', 'marble_cliff_03', '#6a6e90', '#4a4e70', 1.8, det=[(5, 1.4, .12)]); s.grp(.05); s.ell(R, V(0, -.05, 0), (.85, .32, .75), 'r', .1); r = s.rng; c = V(0, .85, 0); [(s.grp(.01), s.crystal(R, c, c+d/np.linalg.norm(d)*L_, w, 'st', .75)) for d, L_, w in [(V(*r.normal(0, 1, 3))+V(0, .35, 0), r.uniform(.55, 1.15), r.uniform(.08, .15)) for i in range(13)]]
# ---------------------------------------------------------------- hub
@reg(4600, .075, 3)
def h_house(s):
    base(s); s.tm('wall', 'plastered_wall_04', '#c0a888', '#a08a74', 2.2, det=[(1, .8, .03)]); s.tm('roof', 'clay_roof_tiles_02', '#a8684c', '#80503e', 1.8); s.tm('st', 'castle_brick_07', '#9a948c', '#7c7670', 1.8); s.em('win', 'warm', 1.8); s.grp(.02); box(s, (0, .45, 0), (2.35, .5, 1.95), 'st', .05); box(s, (0, 2.2, 0), (2.2, 1.5, 1.8), 'wall', .03); q = 3.65
    for y in range(9): z = 1.75*(1-y/9); box(s, (0, q+.10+.20*y, 0), (2.15, .11, z), 'wall', .02)
    for sg in (-1, 1): s.grp(.02); box(s, (0, 4.50, sg*1.05), (2.65, .11, 1.42), 'roof', .04, rot(sg*42))
    s.grp(.01); [box(s, (x, 2.25, sz*1.82), (.10, 1.5, .08), 'wood', .02) for x in (-2.1, -.75, .75, 2.1) for sz in (-1, 1)]; [box(s, (0, y, sz*1.83), (2.2, .10, .08), 'wood', .02) for y in (.95, 2.4, 3.62) for sz in (-1, 1)]; [box(s, (sx*2.2, y, 0), (.08, .10, 1.8), 'wood', .02) for y in (.95, 2.4, 3.62) for sx in (-1, 1)]; box(s, (0, 1.45, 1.86), (.52, 1.05, .08), 'wood', .03); [(box(s, (x, 3.0, 1.84), (.34, .36, .05), 'win', .02), box(s, (x, 3.0, 1.90), (.03, .38, .03), 'wood', .01), box(s, (x, 3.0, 1.90), (.36, .03, .03), 'wood', .01)) for x in (-1.42, 1.42)]; [box(s, (x, 1.7, 1.84), (.34, .40, .05), 'win', .02) for x in (-1.42, 1.42)]; s.grp(.02); box(s, (1.4, 5.4, -.5), (.32, 1.0, .32), 'st', .04); box(s, (1.4, 6.35, -.5), (.40, .10, .40), 'st', .03)
@reg(2600, .045, 2)
def h_forge(s):
    base(s); s.tm('st', 'castle_brick_07', '#9a8c84', '#706660', 1.6, det=[(1, 1.6, .03)]); s.em('lava', 'ff8020', 2.6); s.grp(.02); box(s, (0, .55, 0), (1.05, .58, .72), 'st', .05); s.box(R, V(0, 1.15, .05), (.72, .22, .46), 'st', .03, .02, op=1); s.grp(.03); s.shell([R], V(0, 3.6, -.1), V(0, 2.0, -.05), .28, 1.0, .10, 'st', .8, 0, 0, 0); cyl(s, (0, 3.4, -.1), (0, 4.9, -.1), .32, .28, 'st'); [box(s, (x, 1.55, -.55), (.14, .55, .14), 'st', .03) for x in (-.9, .9)]; s.grp(.02); s.ell(R, V(0, .96, .05), (.70, .12, .45), 'lava', .03); s.grp(.01); q = V(1.75, 0, .5); s.cone(R, q, q+V(0, .55, 0), .26, .24, 'wood', .02); box(s, q+V(0, .72, 0), (.30, .13, .13), 'iron', .03); s.cone(R, q+V(.25, .76, 0), q+V(.55, .78, 0), .10, .02, 'iron', .02); box(s, q+V(0, .60, 0), (.16, .10, .10), 'iron', .02)
@reg(3000, .05, 2.5)
def h_fountain(s):
    base(s); s.tm('mar', 'castle_brick_07', '#aaa294', '#88827a', 1.8, det=[(1, 1.4, .03)]); s.em('w', 'ff9838', .75); s.grp(.03); s.torus(R, V(0, .30, 0), 1.75, .26, 'mar'); s.torus(R, V(0, .12, 0), 1.85, .20, 'mar'); disc(s, (0, 0, 0), 1.7, .06, 'mar'); s.grp(.01); disc(s, (0, .22, 0), 1.6, .04, 'w'); s.grp(.03); cyl(s, (0, .1, 0), (0, 1.5, 0), .38, .22, 'mar', .1); s.ell(R, V(0, 1.6, 0), (.95, .28, .95), 'mar', .05); s.ell(R, V(0, 1.78, 0), (.82, .24, .82), 'mar', .03, op=1); s.grp(.01); s.ell(R, V(0, 1.66, 0), (.78, .06, .78), 'w', .01); s.grp(.02); cyl(s, (0, 1.6, 0), (0, 2.4, 0), .14, .10, 'brass'); s.ell(R, V(0, 2.75, 0), (.26, .36, .26), 'w', .01); [s.horn(R, [V(.20*sin(a), 2.35, .20*cos(a)), V(.42*sin(a), 2.8, .42*cos(a)), V(.05*sin(a), 3.3, .05*cos(a))], .03, .025, 'brass', 7, .01) for a in np.linspace(0, TAU, 7)[:-1]]
if __name__ == '__main__':
    out = '../game/assets/props'; os.makedirs(out, exist_ok=True); names = [a for a in sys.argv[1:]] or list(L)
    for i, (n, (f, t, v, ao)) in enumerate(L.items()):
        if n in names: s = Prop(n, i+3); f(s); s.finish(out, t, v, ao)
