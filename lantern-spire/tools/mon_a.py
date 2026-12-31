from sculpt import *
from anim import *
import quad, biped, bug, misc

def mosshound():
    s = Sculpt('mosshound', 3); quad.skeleton(s, tail=5)
    s.mat('bark', '#5a4330', '#33261b', 3, .88, cav=.95, edge='#a98a62', edgea=.5, det=[(3, 34, .010), (1, 14, .008)])
    s.mat('moss', '#4a5f2a', '#26351a', 5, .95, cav=.9, edge='#8fa55a', edgea=.45, det=[(6, 42, .016), (1, 22, .008)])
    s.mat('leaf', '#5f7a34', '#2f4a22', 4, .7, cav=.8, edge='#cfe07a', edgea=.5, det=[(8, 17, .014)])
    s.mat('bone', '#cdbb95', '#8d7753', 5, .6, cav=.9, edge='#fff3d2', edgea=.5, det=[(4, 9, .004), (1, 20, .003)])
    s.mat('dark', '#1c1712', '#0d0b08', 4, .9, det=[(1, 20, .004)])
    s.mat('core', '#ffb347', '#ff7a1c', 6, .4, cav=.2, emis='#ff8a1e', em_mode=2, em_f=7, det=[(2, 16, .010)])
    s.mat('eye', '#ffd27a', None, 3, .2, cav=0, emis='#ffb02e')
    s.mat('claw', '#2b2018', '#5b4a35', 6, .45, cav=.5, edge='#b79c70')
    p = s.pos; H = .86
    s.grp(.012)                                            # hind + spine core
    s.ell('hips', V(0, .87, -.44), (.155, .165, .20), 'bark', .07); s.ell('spine', V(0, .92, -.18), (.115, .10, .24), 'bark', .08)
    s.cone('chest', V(0, 1.0, .02), V(0, 1.0, .36), .09, .115, 'bark', .06)
    s.limb(['neck1', 'neck2', 'head'], [p('neck1')+V(0, -.03, -.08), p('neck2'), p('head')+V(0, 0, -.02)], [.135, .115, .095], 'bark', .07)
    s.limb([f'tail{i+1}' for i in range(5)], [p('hips')+V(0, .03, -.10)]+[p(f'tail{i+1}') for i in range(1, 5)]+[p('tail5')+V(0, -.03, -.20)], [.075, .055, .045, .035, .028, .010], 'bark', .05)
    # root ribs wrapping the ember fruit
    m = s.mark()
    for i, z in enumerate(np.linspace(-.06, .34, 6)):
        w = .175-.03*abs(i-3)/3; y = .99
        s.horn('chest' if i > 1 else 'spine', [V(.02, y+.06, z-.02), V(w*1.5, y-.02, z+.02*(i % 2)), V(w*1.15, y-.30, z+.03), V(.015, y-.36, z+.05)], .034, .020, 'bark', 9, .02, rigid=False)
    s.horn('chest', [V(.05, 1.03, .40), V(.20, .92, .36), V(.17, .74, .10), V(.09, .80, -.30)], .036, .022, 'bark', 9, .03, rigid=False)
    s.horn('spine', [V(.08, .98, -.36), V(.21, .92, -.14), V(.13, .72, .12), V(.06, .66, .34)], .032, .018, 'bark', 9, .03, rigid=False)
    # legs: braided roots
    for tw in (0, 1):
        o = .018 if tw else -.018
        s.limb(['fhip.L', 'fknee.L', 'fank.L'], [p('fhip.L')+V(o, .06, -o), p('fknee.L')+V(-o, 0, o), p('fank.L')+V(o, 0, -o), p('fpaw.L')], [.088-.02*tw, .052, .036, .040], 'bark', .035)
        s.limb(['hhip.L', 'hknee.L', 'hank.L'], [p('hhip.L')+V(o, .02, -o), p('hknee.L')+V(-o, 0, o), p('hank.L')+V(o, 0, -o), p('hpaw.L')], [.118-.03*tw, .060, .034, .040], 'bark', .035)
    for a in ('fpaw.L', 'hpaw.L'):
        c = p(a); s.ell(a, c+V(0, -.01, .03), (.062, .038, .078), 'bark', .03)
        for dx in (-.040, -.013, .014, .040): s.cone(a, c+V(dx*.8, -.005, .06), c+V(dx*1.25, -.025, .115), .024, .019, 'bark', .02)
    s.mirror(m)
    s.grp(.010); s.ball('chest', V(0, .84, .15), .118, 'core', .02); s.ball('spine', V(0, .84, -.02), .070, 'core', .03)
    # skull mask
    h = p('head'); s.grp(.008)
    s.ell('head', h+V(0, .035, .05), (.088, .082, .115), 'bone', .03); s.cone('head', h+V(0, .015, .12), h+V(0, -.005, .285), .058, .036, 'bone', .04)
    m = s.mark()
    s.ell('head', h+V(.050, .062, .085), (.040, .024, .055), 'bone', .025, rot(12, 14, -18)); s.ell('head', h+V(.056, .0, .085), (.026, .024, .075), 'bone', .03)
    s.ball('head', h+V(.054, .036, .128), .025, 'dark', .012, op=1); s.ell('head', h+V(.017, .012, .312), (.009, .008, .018), 'dark', .006, op=1)
    s.mirror(m)
    s.grp(.002); m = s.mark(); s.ball('head', h+V(.050, .034, .118), .0165, 'eye', .002, rigid=True); s.mirror(m)
    s.grp(.004); m = s.mark()
    for i, z in enumerate((.285, .255, .225, .19, .155)): s.claw('head', h+V(.022+.007*i, -.022, z), (0.15, -1, .1), (.050 if i == 0 else .030), .009, 'bone', .1, (0, 0, -1))
    s.mirror(m)
    j = p('jaw'); s.grp(.006); m = s.mark()
    s.limb('jaw', [j+V(.050, .0, .0), j+V(.040, -.028, .10), j+V(.010, -.022, .225)], [.024, .020, .018], 'bone', .02)
    for i, z in enumerate((.225, .19, .155, .12)): s.claw('jaw', j+V(.015+.008*i, -.010, z), (.1, 1, .1), (.040 if i == 0 else .022), .008, 'bone', .1, (0, 0, -1))
    s.mirror(m); s.ell('jaw', j+V(0, -.012, .10), (.030, .012, .09), 'dark', .02)
    # twig antlers + ears
    s.grp(.006); m = s.mark()
    s.horn('head', [h+V(.045, .085, .02), h+V(.10, .22, -.04), h+V(.16, .28, -.16), h+V(.13, .40, -.20)], .022, .006, 'bark', 9, .008)
    s.horn('head', [h+V(.095, .19, -.035), h+V(.17, .23, .0), h+V(.20, .31, .01)], .012, .004, 'bark', 5, .010); s.horn('head', [h+V(.135, .27, -.12), h+V(.21, .30, -.15), h+V(.23, .36, -.20)], .010, .004, 'bark', 5, .010)
    s.ell('head', h+V(.098, .065, -.02), (.018, .034, .080), 'leaf', .010, rot(-28, 40, -32))
    s.mirror(m)
    # moss mane, haunch tufts
    s.grp(.02)
    for i in range(24):
        t = s.rng.uniform(0, 1); a = s.rng.uniform(-1.75, 1.75); c = p('chest')*(1-t)+p('neck2')*t+V(0, .05, .02); r = .125*(1-.25*t); d = V(np.sin(a), np.cos(a), -.2); b = c+d*r*.75
        e = b+(d*.45+V(0, -.10, -.95))*s.rng.uniform(.12, .21); s.cone('neck1' if t > .5 else 'chest', b, e, .042, .010, 'moss', .035, 1.7, (d[0], d[1], 0))
    for i in range(10):
        a = s.rng.uniform(-1.3, 1.3); z = s.rng.uniform(-.56, -.28); d = V(np.sin(a), np.cos(a), 0); b = V(0, .88, z)+d*.13; s.cone('hips', b, b+(d*.35+V(0, -.2, -.9))*.15, .045, .012, 'moss', .04, 1.7, (d[0], d[1], 0))
    m = s.mark(); s.cone('fhip.L', p('fhip.L')+V(.03, .05, -.02), p('fknee.L')+V(.03, .10, -.07), .066, .020, 'moss', .04); s.cone('hhip.L', p('hhip.L')+V(.05, .04, 0), p('hknee.L')+V(.03, .06, -.06), .080, .022, 'moss', .04); s.mirror(m)
    s.ell('tail5', p('tail5')+V(0, -.02, -.12), (.050, .045, .13), 'leaf', .03)
    # mushrooms growing on the back
    for x, z, r in ((.07, -.36, .05), (-.05, -.48, .06), (-.08, -.28, .036), (.05, .02, .034)):
        b = V(x, 1.0, z); s.grp(.006); s.cone('hips' if z < -.2 else 'spine', b-V(0, .03, 0), b+V(x*.2, .055, 0), .012, .010, 'bone', .01); s.ell('hips' if z < -.2 else 'spine', b+V(x*.2, .058, 0), (r, r*.55, r), 'core', .005)
    # claws
    s.grp(.004); m = s.mark()
    for a in ('fpaw.L', 'hpaw.L'):
        for dx in (-.040, -.013, .014, .040): s.claw(a, p(a)+V(dx*1.25, -.022, .115), (dx*2, -.1, 1), .060, .015, 'claw', .5)
    s.mirror(m)
    quad.animate(s); s.meta = dict(attacks=quad.QATK, weak=['chest'], speed=3.4, walk=1.15, radius=.55, kind='ground', voice='beast')
    return dict(s=s, tris=10000, vox=.0075, size=1024)

def thornling():
    s = Sculpt('thornling', 5); s.bone('root', V(0, 0, 0)); s.bone('hips', V(0, .02, 0), 'root'); s.bone('stem', V(0, .26, 0), 'hips'); s.bone('head', V(0, .50, .03), 'stem')
    n = 6
    for i in range(n): a = TAU*i/n+.52; s.bone(f'pet{i}', V(.10*sin(a), .60, .05+.10*cos(a)), 'head')
    s.mat('stem', '#4d6b32', '#2c4120', 4, .7, cav=.8, edge='#9fb86a', det=[(3, 30, .007), (1, 14, .008)])
    s.mat('root', '#5b4531', '#352719', 4, .9, cav=.9, edge='#a88a62', edgea=.5, det=[(3, 36, .010), (1, 16, .006)])
    s.mat('petal', '#8c2f4a', '#4a1730', 3, .55, cav=.7, edge='#e88a96', edgea=.5, det=[(3, 40, .005)])
    s.mat('petin', '#e0a24a', '#b84a3a', 6, .5, cav=.6, edge='#ffe0a0', det=[(7, 34, .006)])
    s.mat('maw', '#3a0d18', '#1a0610', 6, .35, cav=.6, det=[(9, 22, .010)]); s.mat('glow', '#ffd070', None, 4, .3, cav=0, emis='#ffae3a', em_mode=0)
    s.mat('thorn', '#d9c79a', '#8f7a4c', 8, .5, cav=.4, edge='#fff1cc', edgea=.5); s.mat('leaf', '#55732f', '#2c4a22', 5, .65, cav=.8, edge='#a5bd6a', edgea=.5, det=[(3, 26, .006)])
    s.grp(.01); s.ell('hips', V(0, .17, 0), (.135, .115, .135), 'root', .06); s.limb(['hips', 'stem', 'stem', 'head'], [V(0, .20, 0), V(.02, .30, -.03), V(-.01, .42, -.02), V(0, .53, .02)], [.075, .052, .046, .07], 'stem', .05)
    for i in range(9):
        a = TAU*i/9+.2*(i % 2); r = .30+.07*(i % 3); d = V(sin(a), 0, cos(a)); s.horn('hips', [V(0, .20, 0)+d*.06, V(0, .24, 0)+d*r*.6, V(0, .04, 0)+d*r*.85, V(0, .012, 0)+d*r*1.2+V(cos(a), 0, -sin(a))*.07], .046, .010, 'root', 9, .03, rigid=False)
    # head bulb with toothed maw
    c = V(0, .60, .05); s.grp(.012); s.ell('head', c+V(0, .01, 0), (.145, .125, .145), 'stem', .04); s.ell('head', c+V(0, .055, .06), (.095, .10, .10), 'maw', .02, op=1)
    s.grp(.006); s.ell('head', c+V(0, -.01, .03), (.105, .07, .105), 'maw', .02); s.ell('head', c+V(0, .03, .05), (.030, .030, .030), 'glow', .01)
    for i in range(14):
        a = TAU*i/14; R0 = rot(-32, 0, 0); b = c+V(0, .055, .035)+R0 @ V(.105*sin(a), .02, .105*cos(a)); s.claw('head', b, R0 @ V(-.45*sin(a), 1, -.45*cos(a)), .058, .010, 'thorn', .1, tuple(R0 @ V(sin(a), 0, cos(a))))
    # petals: layered blades hinged around the maw
    for ring in (0, 1):
        for i in range(n):
            a = TAU*i/n+.52+(.52 if ring else 0); d = V(sin(a), 0, cos(a)); L = .30-.05*ring; s.grp(.004); b = V(0, .57, .04)+d*(.115+.012*ring); up = V(0, 1, 0); p = [b, b+d*.10+up*.06, b+d*(.19-.05*ring)+up*.19, b+d*(.14-.05*ring)+up*L]
            q = bez(p, 6); wd = [.030, .068, .082, .070, .040, .008]
            for j in range(5): s.cone(f'pet{i}', q[j], q[j+1], wd[j], wd[j+1], 'petal' if ring == 0 else 'petin', .02, 5.5, d*.75+up*(-.5+.25*j))
            if ring == 0: s.claw(f'pet{i}', q[4], q[5]-q[4], .09, .012, 'thorn', .3, tuple(-d))
    s.grp(.006)
    for i, (y, a) in enumerate(((.30, .6), (.34, 3.3), (.24, 4.9), (.40, 2.0), (.42, 5.2))):
        d = V(sin(a), .15, cos(a)); b = V(0, y, -.02)+d*.035
        if i < 3:
            q = bez([b, b+d*.14+V(0, .08, 0), b+d*.30+V(0, .04, 0), b+d*.38-V(0, .08, 0)], 6); w = [.012, .05, .066, .058, .034, .006]
            for j in range(5): s.cone('stem', q[j], q[j+1], w[j], w[j+1], 'leaf', .02, 6, V(-d[0]*.4, 1, -d[2]*.4))
        else: s.claw('stem', b, d, .08, .016, 'thorn', .3)
    for i in range(16): a = s.rng.uniform(0, TAU); y = s.rng.uniform(.10, .24); d = V(sin(a), .25, cos(a)); s.claw('hips', V(0, y, 0)+d*.10, d, .055, .012, 'thorn', .2)
    jaws = [(f'pet{i}', (48*cos(TAU*i/n+.52), 0, -48*sin(TAU*i/n+.52))) for i in range(n)]
    misc.hopper(s, .5, 1.0, jaws); s.meta = dict(attacks=[dict(clip='attack1', t0=.55, t1=.72, bones=['head'], dmg=1.0, reach=1.1, kind='melee', dir='v'), dict(clip='attack2', t0=.50, t1=.74, bones=['head', 'hips'], dmg=1.2, reach=2.2, kind='leap', leap=1.6), dict(clip='cast', t0=.60, t1=.62, bones=['head'], dmg=.8, reach=9, kind='shot', shot='seed')], weak=['head'], speed=2.0, walk=.9, radius=.35, kind='ground', voice='plant')
    return dict(s=s, tris=9000, vox=.0055, size=1024, ao=.6)

def saltcrab():
    s = Sculpt('saltcrab', 7); lg = []
    for i, (z, sp, f) in enumerate(((.16, .52, .34), (.0, .60, .02), (-.16, .54, -.30))): lg.append(((.17, .34, z), (.40, .50, z+f*.35), (sp, .03, z+f)))
    bug.skeleton(s, .34, 0, lg, abd=(0, .10, -.10), head=(0, .02, .20), pincer=((.17, .32, .20), (.38, .36, .34), (.36, .34, .56), (.31, .36, .66)))
    s.mat('shell', '#a8563c', '#5c2a22', 3, .45, cav=.85, edge='#f0b08a', edgea=.45, det=[(7, 26, .008), (1, 12, .008)]); s.mat('belly', '#d8b08a', '#a06a4a', 5, .6, cav=.8, det=[(9, 14, .006)])
    s.mat('salt', '#dfe9ee', '#a9c4d6', 4, .22, cav=.35, edge='#ffffff', edgea=.6, emis='#4aa8d8', em_mode=3, det=[(5, 9, .016)]); s.mat('rock', '#7d7a78', '#4c4a4c', 3, .92, cav=.9, edge='#d5d2c8', edgea=.5, det=[(1, 9, .030), (10, 13, .012)])
    s.mat('eye', '#101014', None, 3, .1, cav=0, emis='#5ad0ff'); s.mat('dark', '#2a1512', None, 3, .6)
    c = V(0, .34, 0); s.grp(.01); s.ell('hips', c, (.215, .105, .20), 'shell', .04); s.ell('hips', c-V(0, .05, 0), (.17, .08, .17), 'belly', .03); s.ell('head', c+V(0, .01, .17), (.115, .075, .075), 'shell', .04)
    m = s.mark()
    for i, (a, b, d) in enumerate(lg):
        a, b, d = V(*a), V(*b), V(*d); s.grp(.006); s.limb([f'l{i}a.L', f'l{i}b.L'], [a, b, d+V(0, .10, 0)+(b-d)*.12], [.044, .040, .026], 'shell', .012); s.cone(f'l{i}b.L', d+(b-d)*.32, d, .027, .006, 'dark', .01); s.ball(f'l{i}b.L', b, .043, 'shell', .01); s.claw(f'l{i}a.L', (a+b)/2+V(0, .03, 0), V(.4, 1, 0), .05, .014, 'shell', .1)
    # great pincers
    p = s.pos; s.grp(.008); s.limb(['pa.L', 'pb.L'], [p('pa.L'), p('pb.L'), p('pc.L')], [.052, .058, .062], 'shell', .02); s.ball('pb.L', p('pb.L'), .062, 'shell', .01)
    k = p('pc.L'); s.grp(.006); s.ell('pc.L', k+V(.0, .0, .07), (.082, .105, .135), 'shell', .03); s.horn('pc.L', [k+V(.045, -.02, .13), k+V(.10, -.02, .25), k+V(.06, -.01, .36), k+V(-.03, 0, .39)], .058, .008, 'shell', 7, .03)
    s.grp(.004); s.horn('pd.L', [k+V(-.045, .02, .10), k+V(-.12, .02, .20), k+V(-.12, .01, .31), k+V(-.045, 0, .37)], .044, .007, 'shell', 7, .02)
    for j in range(5): s.claw('pc.L', k+V(.062-.012*j, -.01, .19+.036*j), V(-1, 0, .1), .030, .012, 'salt', .1); s.claw('pd.L', k+V(-.085+.004*j, .015, .17+.036*j), V(1, 0, .1), .026, .010, 'salt', .1)
    for j in range(4): a = -.5+.4*j; s.crystal('pc.L', k+V(.05*sin(a), .08, .02+.04*j), k+V(.09*sin(a)+.02, .17+.02*(j % 2), .0+.05*j), .020, 'salt')
    s.grp(.004); s.limb('head', [c+V(.055, .05, .20), c+V(.075, .14, .23)], [.018, .014], 'shell', .01); s.ball('head', c+V(.077, .155, .235), .024, 'eye', .003)
    for j in range(3): s.limb('jaw.L', [c+V(.03+.02*j, -.02, .23), c+V(.035+.022*j, -.06, .27), c+V(.01+.02*j, -.10, .26)], [.013, .010, .005], 'belly', .006)
    s.horn('head', [c+V(.03, .05, .23), c+V(.10, .14, .42), c+V(.22, .16, .52), c+V(.34, .06, .56)], .008, .002, 'shell', 8, .004)
    s.mirror(m)
    # rock shell crowned with salt crystals
    q = c+V(0, .10, -.10); s.grp(.012); s.ell('abdomen', q+V(0, .05, -.03), (.27, .21, .27), 'rock', .06); s.ell('abdomen', q+V(.05, .20, -.10), (.17, .14, .17), 'rock', .06); s.ell('abdomen', q+V(-.12, .08, -.12), (.15, .14, .16), 'rock', .06)
    for i in range(26):
        a = s.rng.uniform(0, TAU); e = s.rng.uniform(.15, 1.35); d = V(np.cos(e)*np.sin(a), np.sin(e), np.cos(e)*np.cos(a)-.15); b = q+V(0, .06, -.05)+d*V(.20, .20, .20); L = s.rng.uniform(.10, .30)*(.55+.6*np.sin(e)); s.crystal('abdomen', b, b+(d+s.rng.normal(0, .16, 3))*L, L*.17+.012, 'salt', .3)
    for L, a in ((.46, .2), (.40, 1.9), (.38, 4.1)): d = V(.35*sin(a), 1, .35*cos(a)-.15); s.crystal('abdomen', q+V(.04*sin(a), .16, -.08+.04*cos(a)), q+V(0, .12, -.08)+d*L, .056, 'salt', .3)
    bug.animate(s, 3, .34, .26, .10, 1.05, True); A = [dict(bug.BATK[0], bones=['pc_L', 'pc_R'], reach=1.35), dict(bug.BATK[1], bones=['pc_L', 'pc_R'], reach=1.3), bug.BATK[2]]
    s.meta = dict(attacks=A, weak=['head'], speed=1.9, walk=.8, radius=.5, kind='ground', voice='bug', armor=.25); return dict(s=s, tris=11000, vox=.0065, size=1024, ao=.6)

def minerghoul():
    s = Sculpt('minerghoul', 9); biped.skeleton(s, hip=.80, sh=1.24, w=.23, hw=.11, arm=(.31, .30), out=.12, head=.24, neck=.03, lean=.10, armz=.03); p = s.pos
    s.mat('skin', '#8d8a86', '#5d5562', 3, .6, cav=.85, edge='#d5cfc4', edgea=.3, det=[(3, 24, .007), (1, 14, .008)]); s.mat('cloth', '#4a3d33', '#2b2522', 3, .95, cav=.85, edge='#8a7560', det=[(6, 40, .007), (1, 10, .010)]); s.mat('leather', '#6a4326', '#3a2415', 4, .7, cav=.8, edge='#b98a56', edgea=.45, det=[(1, 26, .005)])
    s.mat('wax', '#e8d6a8', '#c79f60', 5, .35, cav=.5, edge='#fff6da', edgea=.4, det=[(1, 12, .010)]); s.mat('iron', '#6d6a68', '#4a3a30', 5, .5, .85, cav=.8, edge='#d8d4cc', edgea=.6, det=[(7, 20, .006)]); s.mat('wood', '#6b4a2c', '#3e2a19', 5, .85, cav=.8, edge='#b08a5a', det=[(3, 40, .005)])
    s.mat('flame', '#ffd080', None, 5, .4, cav=0, emis='#ff9a30', em_mode=0); s.mat('dark', '#0c0a0c', None, 3, .9); s.mat('salt', '#dfe9ee', '#a9c4d6', 5, .25, cav=.35, edge='#ffffff', edgea=.6, emis='#2a7898', em_mode=3)
    s.grp(.012); s.ell('hips', V(0, .82, 0), (.155, .12, .125), 'cloth', .06); s.ell('spine', V(0, .98, .02), (.125, .13, .105), 'skin', .06); s.ell('chest', V(0, 1.12, .04), (.195, .165, .150), 'skin', .06); s.ell('chest', V(0, 1.19, -.05), (.17, .12, .12), 'skin', .08)
    for i in range(5): s.ell('chest' if i < 3 else 'spine', V(0, 1.27-.09*i, -.115+.012*abs(i-1)-.01), (.028, .032, .030), 'skin', .02)
    s.cone('neck', V(0, 1.20, .08), V(0, 1.32, .15), .085, .07, 'skin', .05); m = s.mark()
    for i in range(4): s.horn('chest', [V(.02, 1.17-.055*i, .185-.012*i), V(.14, 1.18-.055*i, .15), V(.19, 1.17-.05*i, .02), V(.13, 1.18-.05*i, -.09)], .015, .014, 'skin', 7, .018, rigid=False)
    s.limb(['clav.L', 'arm.L', 'fore.L', 'hand.L'], [V(.10, 1.21, .06), p('arm.L'), p('fore.L'), p('hand.L')], [.075, .082, .052, .040], 'skin', .04); s.ell('arm.L', p('arm.L')+V(.012, -.10, .01), (.055, .10, .060), 'skin', .04); s.ell('fore.L', p('fore.L')*.65+p('hand.L')*.35, (.050, .10, .054), 'skin', .04)
    s.limb(['thigh.L', 'shin.L'], [p('thigh.L'), p('shin.L'), p('foot.L')], [.098, .062, .050], 'cloth', .04)
    h = p('hand.L'); s.ell('hand.L', h+V(.0, -.05, .015), (.032, .055, .046), 'skin', .03)
    for i, z in enumerate((-.022, .002, .026, .048)): s.limb('hand.L', [h+V(.006, -.085, z), h+V(.012, -.135, z*1.1+.012), h+V(-.004, -.175+.012*abs(i-1.5), z*1.1+.034)], [.016, .013, .010], 'skin', .012)
    s.limb('hand.L', [h+V(-.012, -.03, .045), h+V(-.022, -.07, .080), h+V(-.022, -.105, .090)], [.016, .014, .010], 'skin', .015)
    s.grp(.006); s.cone('shin.L', p('foot.L')+V(0, .02, 0), p('foot.L')+V(0, .20, .01), .068, .078, 'leather', .02); s.ell('foot.L', p('foot.L')+V(0, -.035, .055), (.062, .048, .125), 'leather', .04); s.torus('shin.L', p('foot.L')+V(0, .185, .01), .072, .012, 'iron')
    s.mirror(m)
    # ragged kilt, belt, straps
    s.grp(.008); s.shell(['hips'], V(0, .86, 0), V(0, .52, .0), .150, .225, .011, 'cloth', .8, 9, .022, .45); s.torus('hips', V(0, .865, 0), .150, .022, 'leather', R=np.eye(3)); s.box('hips', V(0, .865, .152), (.034, .028, .012), 'iron', .006)
    s.horn('chest', [V(.16, 1.26, .08), V(.05, 1.16, .24), V(-.10, .98, .20), V(-.17, .86, .06)], .020, .020, 'leather', 10, .004, 1.0, rigid=False); s.horn('chest', [V(.16, 1.26, .06), V(.08, 1.20, -.22), V(-.10, 1.0, -.18), V(-.17, .86, .0)], .020, .020, 'leather', 10, .004, rigid=False)
    # head: eyeless face drowned in candle wax, a burning wick on the skull
    h = p('head'); s.grp(.01); s.ell('head', h+V(0, .055, .01), (.092, .105, .105), 'skin', .04); s.ell('jaw', h+V(0, -.030, .055), (.058, .040, .062), 'skin', .03); m = s.mark(); s.ell('head', h+V(.034, .055, .100), (.026, .020, .022), 'dark', .02, op=1); s.mirror(m); s.ell('head', h+V(0, .0, .105), (.045, .016, .040), 'dark', .012, op=1); s.cone('head', h+V(0, .06, .10), h+V(0, .028, .122), .012, .016, 'skin', .015)
    m = s.mark(); s.grp(.003)
    for i in range(4): s.claw('head', h+V(.008+.012*i, .016, .098-.005*i), (0, -1, .1), .022, .0055, 'wax', .0); s.claw('jaw', h+V(.012+.012*i, -.018, .098-.006*i), (0, 1, .0), .018, .005, 'wax', .0)
    s.mirror(m); s.grp(.012); s.ell('head', h+V(0, .125, -.005), (.092, .055, .098), 'wax', .03); s.cone('head', h+V(0, .13, -.01), h+V(.005, .235, -.02), .066, .052, 'wax', .02); s.ell('head', h+V(.005, .262, -.02), (.034, .020, .034), 'wax', .014, op=1)
    for i in range(13):
        a = TAU*i/13+s.rng.uniform(-.1, .1); L = s.rng.uniform(.04, .15)*(1.0 if cos(a) < .4 else .75); b = h+V(.088*sin(a), .125, .096*cos(a)); s.cone('head', b, b+V(.012*sin(a), -L, .010*cos(a)), .016, .013, 'wax', .02); s.ball('head', b+V(.012*sin(a), -L, .010*cos(a)), .0155, 'wax', .01)
    s.grp(.003); s.cone('head', h+V(.005, .23, -.02), h+V(.007, .285, -.02), .006, .005, 'dark', .003); s.cone('head', h+V(.006, .285, -.02), h+V(.012, .36, -.028), .024, .003, 'flame', .01)
    # salt growing through the back and shoulder
    for i in range(12): a = s.rng.uniform(-1.0, 1.0); y = s.rng.uniform(1.06, 1.28); b = V(.15*sin(a), y, -.08-.05*cos(a)); d = V(sin(a)*.8, .55, -1)+s.rng.normal(0, .15, 3); s.crystal('chest', b, b+d*s.rng.uniform(.06, .17), .024, 'salt')
    for i in range(5): b = p('arm.R')+V(-.04, .03, 0); d = V(-.6, 1, 0)+s.rng.normal(0, .4, 3); s.crystal('arm.R', b, b+d*s.rng.uniform(.07, .14), .022, 'salt')
    # pickaxe
    w = p('wpn'); s.grp(.004); s.cone('wpn', w+V(0, .0, -.24), w+V(0, .0, .60), .017, .020, 'wood', .004); q = w+V(0, 0, .58); s.box('wpn', q, (.026, .036, .036), 'iron', .008); s.horn('wpn', [q, q+V(0, -.14, .03), q+V(0, -.27, -.02), q+V(0, -.34, -.10)], .034, .005, 'iron', 7, .006, 1.7); s.horn('wpn', [q, q+V(0, .12, .02), q+V(0, .20, -.01)], .032, .012, 'iron', 5, .006, 1.7); s.torus('wpn', w+V(0, 0, .50), .021, .008, 'leather', R=rot(90))
    base = P(spine=(12, 0, 0), chest=(12, 0, 0), neck=(-8, 0, 0), head=(-12, 0, 0), arm_R=(-22, 0, -8), fore_R=(-40, 0, 0), arm_L=(-16, 0, 6), fore_L=(-26, 0, 0), pos=dict(hips=(0, -.05, 0))); biped.animate(s, .80, 1.1, arms='weapon', base=base, stride=.42)
    s.meta = dict(attacks=biped.WATK, weak=['head'], speed=2.1, walk=.8, radius=.42, kind='ground', voice='ghoul'); return dict(s=s, tris=12000, vox=.0060, size=1024, ao=.7)

ALL = dict(mosshound=mosshound, thornling=thornling, saltcrab=saltcrab, minerghoul=minerghoul)
