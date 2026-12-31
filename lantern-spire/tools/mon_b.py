from sculpt import *
from anim import *
import quad, biped, bug, misc

def inkeel():
    s = Sculpt('inkeel', 11); n = 9; H = 1.25; z = [(-.30+.21*i) for i in range(n)]; s.bone('root', V(0, 0, 0)); s.bone('hips', V(0, H, -.42), 'root'); prev = 'hips'
    b = s.chain('b', [V(0, H+.035*sin(i*.9), z[i]) for i in range(n)], 'hips'); s.bone('head', V(0, H+.05, 1.58), 'b9'); s.bone('jaw', V(0, H+.0, 1.62), 'head'); t = s.chain('tail', [V(0, H-.02*i, -.52-.19*i) for i in range(7)], 'hips')
    s.bone('fin.L', V(.12, H, 1.10), 'b7'); s.mirror_bones()
    s.mat('ink', '#1d2036', '#0a0b16', 2.5, .18, cav=.7, edge='#5c6fb8', edgea=.4, det=[(8, 22, .009)]); s.mat('belly', '#6a6f9c', '#30335a', 4, .35, cav=.7, edge='#c0c8f0', det=[(9, 18, .007)]); s.mat('fin', '#28306a', '#6a3a98', 2.2, .3, cav=.6, edge='#a7b6ff', edgea=.5, emis='#2a3ce0', em_mode=3, det=[(3, 30, .005)])
    s.mat('rune', '#bfe4ff', None, 4, .3, cav=0, emis='#4a9cff', em_mode=0); s.mat('eye', '#fff2c0', None, 3, .2, cav=0, emis='#ffd45a'); s.mat('tooth', '#e6e2d0', '#a09a80', 8, .35, cav=.4, edge='#ffffff'); s.mat('maw', '#4a1238', '#1c0616', 5, .3, cav=.7, det=[(9, 24, .008)])
    pts = [s.pos(q) for q in t[::-1]]+[s.pos('hips')]+[s.pos(q) for q in b]+[s.pos('head')]; bn = t[::-1]+['hips']+b; rad = [.012, .032, .050, .066, .082, .098, .112, .125, .132, .138, .142, .145, .146, .142, .132, .122, .112, .118]
    s.grp(.02); s.limb(bn, pts, rad, 'ink', .05); s.grp(.015); s.limb(bn, [q+V(0, -.40*r, 0) for q, r in zip(pts, rad)], [r*.78 for r in rad], 'belly', .05)
    h = s.pos('head'); s.grp(.012); s.ell('head', h+V(0, .03, .05), (.125, .105, .16), 'ink', .05); s.cone('head', h+V(0, .03, .12), h+V(0, .015, .36), .095, .050, 'ink', .05, 1.2, (0, 1, 0)); s.ell('head', h+V(0, -.035, .20), (.072, .035, .19), 'maw', .02, op=1)
    j = s.pos('jaw'); s.grp(.008); s.cone('jaw', j+V(0, -.06, -.02), j+V(0, -.045, .30), .068, .036, 'ink', .04, 1.7, (0, 1, 0)); s.ell('jaw', j+V(0, -.015, .16), (.045, .020, .15), 'maw', .015)
    m = s.mark(); s.grp(.003); s.ball('head', h+V(.092, .075, .125), .028, 'eye', .003); s.grp(.006); s.horn('head', [h+V(.05, .13, .06), h+V(.12, .145, .14), h+V(.115, .10, .20)], .030, .014, 'ink', 5, .02)
    for i in range(8): zz = .36-.036*i; x = .030+.0075*i; s.grp(.003); s.claw('head', h+V(x, -.012, zz), (.15, -1, .15), .070 if i < 2 else .042, .008, 'tooth', .15, (0, 0, -1)); s.claw('jaw', j+V(x*.9, -.035, zz-.07), (.1, 1, .15), .055 if i < 2 else .036, .007, 'tooth', .15, (0, 0, -1))
    # whisker tendrils and frilled gills (page-like fins)
    s.horn('head', [h+V(.06, .0, .30), h+V(.20, .06, .38), h+V(.30, -.06, .22), h+V(.40, .02, .02)], .012, .002, 'fin', 9, .004)
    for i in range(4):
        a = .5+.55*i; d = V(sin(a), cos(a), 0); q = h+V(0, 0, -.05)+d*.09; s.grp(.004); s.horn('head', [q, q+d*.16+V(0, 0, -.05), q+d*.24+V(0, 0, -.20)], .024, .004, 'fin', 6, .006, 2.4, (0, 0, 1)); q2 = h+V(0, 0, -.05)+V(sin(a+.55), cos(a+.55), 0)*.09
        if i < 3: d2 = V(sin(a+.55), cos(a+.55), 0); s.tri('head', q, q+d*.17+V(0, 0, -.09), q2+d2*.17+V(0, 0, -.09), .005, 'fin'); s.tri('head', q, q2, q2+d2*.17+V(0, 0, -.09), .005, 'fin')
    f = s.pos('fin.L'); R = [f+V(.24, .12, -.02), f+V(.34, .03, -.10), f+V(.33, -.08, -.20), f+V(.22, -.16, -.27)]; s.grp(.004)
    for i, q in enumerate(R):
        s.horn('fin.L', [f, (f+q)/2+V(0, .03, 0), q], .018, .004, 'ink', 4, .006)
        if i < 3: s.tri('fin.L', f, q*.96+f*.04, R[i+1]*.96+f*.04, .005, 'fin', .012)
    for i in range(1, 8): r = rad[7+i]; q = pts[7+i]; s.grp(.002); s.ell(b[i-1] if i else 'hips', q+V(r*.93, .02, 0), (.012, .020, .038), 'rune', .003); s.ell(b[i-1], q+V(r*.80, .075, .05), (.010, .010, .016), 'rune', .003)
    s.mirror(m)
    # dorsal sail
    sp = [(q+V(0, r*.8, 0), q+V(0, r+.10+.12*sin(pi*i/16), -.10), bn[min(i, len(bn)-1)]) for i, (q, r) in enumerate(zip(pts, rad))]; s.grp(.004)
    for i in range(1, 16):
        a, u, k = sp[i]; s.horn(k, [a, (a+u)/2, u], .012, .004, 'ink', 3, .005, rigid=False)
        if i < 15: a2, u2, k2 = sp[i+1]; s.tri(k, a, u, a2, .005, 'fin', .012); s.tri(k2, a2, u, u2, .005, 'fin', .012)
    tq = pts[0]; s.tri('tail7', tq+V(0, 0, .05), tq+V(0, .20, -.22), tq+V(0, 0, -.10), .006, 'fin', .01); s.tri('tail7', tq+V(0, 0, .05), tq+V(0, -.16, -.24), tq+V(0, 0, -.10), .006, 'fin', .01)
    misc.serpent(s, n, 11, 1.0, 1.0); s.meta = dict(attacks=[dict(clip='attack1', t0=.56, t1=.72, bones=['head', 'jaw'], dmg=1.1, reach=2.1, kind='melee', dir='t'), dict(clip='attack2', t0=.56, t1=.74, bones=['head', 'b7'], dmg=1.0, reach=1.9, kind='melee', dir='h'), dict(clip='cast', t0=.58, t1=.60, bones=['jaw'], dmg=.8, reach=10, kind='shot', shot='ink')], weak=['head'], speed=2.6, walk=1.2, radius=.5, kind='float', voice='hiss'); return dict(s=s, tris=11000, vox=.0075, size=1024, ao=.7)

def pagewraith():
    s = Sculpt('pagewraith', 13); biped.skeleton(s, hip=1.05, sh=1.62, w=.17, arm=(.23, .22), out=.44, head=.2, neck=.10, legs=False, lean=.03); sk = s.chain('skirt', [V(0, 1.02-.24*i, -.02-.05*i) for i in range(4)], 'hips'); p = s.pos
    s.mat('paper', '#d9c9a0', '#a68a5c', 3, .85, cav=.75, edge='#fff4d4', edgea=.45, det=[(1, 30, .0015), (10, 60, .0012)]); s.mat('robe', '#3a2c4a', '#1c1628', 2.5, .85, cav=.8, edge='#8a72a8', edgea=.35, det=[(3, 26, .008)]); s.mat('cover', '#5a2230', '#2e0f1a', 4, .5, cav=.7, edge='#b8707a', edgea=.45, det=[(1, 40, .003), (7, 40, .003)]); s.mat('gold', '#c89a4a', '#7a5426', 6, .3, .9, cav=.6, edge='#ffe6a4', edgea=.6)
    s.mat('bone', '#cfc4a4', '#8c7e60', 5, .55, cav=.8, edge='#fff', det=[(1, 26, .004)]); s.mat('glow', '#c8a0ff', None, 4, .3, cav=0, emis='#8a4aff', em_mode=0); s.mat('ink', '#0d0a14', None, 4, .25)
    s.grp(.012); s.shell(['hips']+sk, V(0, 1.12, 0), V(0, .10, -.14), .115, .40, .012, 'robe', 1.3, 11, .045, .34); s.grp(.01); s.shell(['chest', 'spine', 'hips'], V(0, 1.55, .0), V(0, .98, 0), .135, .15, .014, 'robe', 1.0, 8, .010)
    s.ell('chest', V(0, 1.50, .02), (.165, .13, .105), 'robe', .05); s.cone('neck', V(0, 1.56, .02), V(0, 1.70, .05), .045, .036, 'bone', .03)
    for k, (y0, y1, r0, r1, bs) in enumerate(((1.05, .52, .150, .335, ['hips', 'skirt1', 'skirt2']), (1.16, .80, .145, .255, ['hips', 'skirt1']))):
        N = 13
        for i in range(N):
            a = TAU*(i+.5*k)/N; d = V(sin(a), 0, cos(a)); u = V(cos(a), 0, -sin(a)); q0 = V(0, y0, 0)+d*r0; q1 = V(0, y1+s.rng.uniform(-.07, .05), -.05)+d*r1; s.grp(.002); w = .046+.012*k; mid = (q0+q1)/2+d*.030; ti = u*s.rng.uniform(-.03, .03)
            for a0, a1, b0 in ((q0, mid, bs[0] if k else bs[1]), (mid, q1, bs[-1])): s.tri(b0, a0-u*w*.7, a0+u*w*.7, a1+u*w+ti, .0065, 'paper', .004); s.tri(b0, a0-u*w*.7, a1+u*w+ti, a1-u*w+ti, .0065, 'paper', .004)
    # head: an open grimoire with an eye between the pages
    h = p('head'); m = s.mark(); s.grp(.003); Rr = rot(-8, 34, 0); c = h+V(.115, .10, -.02); s.box('head', c, (.118, .150, .011), 'cover', .006, R=Rr); s.box('head', c+Rr @ V(-.006, 0, .026), (.104, .136, .018), 'paper', .008, R=Rr)
    for y in (-.13, .13): s.box('head', c+Rr @ V(.095, y, .006), (.028, .028, .016), 'gold', .006, R=Rr)
    for i in range(5): R2 = rot(-8+4*i, 34-13*i, 6*i); s.box('head', h+V(.02, .10, .0)+R2 @ V(.092, 0, .024+.016*i), (.092-.005*i, .128, .0062), 'paper', .004, .002, R2)
    s.mirror(m); s.grp(.006); s.cone('head', h+V(0, -.06, -.035), h+V(0, .26, -.035), .024, .024, 'cover', .01); s.grp(.003); s.ball('head', h+V(0, .10, .055), .052, 'ink', .004); s.torus('head', h+V(0, .10, .070), .050, .009, 'gold', R=rot(90)); s.ell('head', h+V(0, .10, .092), (.017, .034, .020), 'glow', .003)
    s.horn('head', [h+V(0, -.02, .02), h+V(.01, -.14, .10), h+V(-.02, -.26, .06), h+V(.03, -.36, .10)], .014, .010, 'cover', 7, .004, 2.5, (0, 0, 1))
    m = s.mark(); s.grp(.008); s.limb(['arm.L', 'fore.L'], [p('arm.L'), p('fore.L')], [.070, .060], 'robe', .03); s.shell(['fore.L'], p('fore.L')*.85+p('arm.L')*.15, p('hand.L')+V(.02, -.02, 0), .055, .115, .010, 'robe', 1.3, 6, .016, .28); s.grp(.006); s.limb(['fore.L'], [p('fore.L'), p('hand.L')], [.026, .020], 'bone', .01); q = p('hand.L'); s.ell('hand.L', q+V(0, -.03, .01), (.020, .040, .034), 'bone', .015)
    for i in range(4): z = -.022+.018*i; s.limb('hand.L', [q+V(.005, -.055, z), q+V(.026, -.13, z*1.5+.02), q+V(.006, -.215+.014*abs(i-1.5), z*1.8+.05)], [.012, .010, .0045], 'bone', .008)
    s.limb('hand.L', [q+V(-.01, -.02, .03), q+V(-.03, -.08, .07), q+V(-.03, -.13, .09)], [.012, .009, .004], 'bone', .008)
    s.grp(.004)
    for i in range(6): a = -.9+.42*i; b0 = p('arm.L')+V(-.02, .02, 0); d = V(.8, .3-.1*i, sin(a)*.9); s.cone('arm.L', b0+d*.03, b0+d*.19+V(0, -.07, 0), .042, .016, 'paper', .004, 6, (.3, 1, 0))
    s.mirror(m); s.grp(.004); s.shell(['chest'], V(0, 1.67, .015), V(0, 1.58, .01), .070, .165, .010, 'cover', 1.0, 0, 0, 0); s.torus('chest', V(0, 1.60, .01), .150, .010, 'gold'); s.ball('chest', V(0, 1.535, .125), .026, 'glow', .003); s.torus('chest', V(0, 1.535, .122), .030, .007, 'gold', R=rot(90))
    # orbiting loose pages
    s.bone('orbit', V(0, 1.35, 0), 'root')
    for i in range(9): a = TAU*i/9; R2 = rot(s.rng.uniform(-40, 40), np.degrees(a)+s.rng.uniform(-40, 40), s.rng.uniform(-30, 30)); s.grp(.001); s.box('orbit', V(.62*sin(a), 1.35+.34*sin(a*2+1), .62*cos(a)), (.060, .082, .0065), 'paper', .003, R=R2)
    base = P(arm_R=(-46, 0, 4), fore_R=(-52, 0, 0), arm_L=(-46, 0, -4), fore_L=(-52, 0, 0), spine=(6, 0, 0), chest=(6, 0, 0)); r = biped.animate(s, 1.05, 1.1, False, 'claws', base, float_h=.05, springs=[(sk, 40, 6, 1.3)])
    for k, (Q, X, S, d) in s.anims.items():
        i = s.bidx['orbit']; n = len(Q)
        for f in range(n): Q[f, i] = qeul(0, 360*f/(n-1)*(1 if k in ('idle', 'walk', 'run') else 2), 0) if f % 1 == 0 else Q[f, i]
        for f in range(1, n):
            if (Q[f, i]*Q[f-1, i]).sum() < 0: Q[f, i] *= -1
    s.meta = dict(attacks=biped.CATK[:2]+[dict(clip='cast', t0=.50, t1=.52, bones=['head'], dmg=.85, reach=11, kind='shot', shot='page')], weak=['head'], speed=2.0, walk=1.0, radius=.4, kind='float', voice='ghost'); return dict(s=s, tris=12000, vox=.0068, size=1024, ao=.7)

def rustraptor():
    s = Sculpt('rustraptor', 15); s.bone('root', V(0, 0, 0)); s.bone('hips', V(0, 1.05, -.05), 'root'); s.bone('chest', V(0, 1.12, .22), 'hips'); s.bone('neck1', V(0, 1.22, .42), 'chest'); s.bone('neck2', V(0, 1.40, .52), 'neck1'); s.bone('neck3', V(0, 1.58, .56), 'neck2'); s.bone('head', V(0, 1.70, .62), 'neck3'); s.bone('jaw', V(0, 1.68, .68), 'head'); tl = s.chain('tail', [V(0, 1.08+.01*i, -.32-.18*i) for i in range(4)], 'hips')
    s.bone('thigh.L', V(.14, 1.00, -.04), 'hips'); s.bone('shin.L', V(.18, .66, .14), 'thigh.L'); s.bone('foot.L', V(.18, .32, -.14), 'shin.L'); s.bone('toe.L', V(.18, .05, .0), 'foot.L'); s.bone('wing.L', V(.18, 1.16, .24), 'chest'); s.bone('wtip.L', V(.34, 1.04, -.02), 'wing.L'); s.mirror_bones(); p = s.pos
    s.mat('rust', '#9c4f24', '#4a2615', 4, .75, .45, cav=.9, edge='#e0a070', edgea=.5, det=[(8, 15, .016), (7, 34, .004)]); s.mat('plate', '#8a9692', '#8a4a26', 3, .42, .8, cav=.8, edge='#f0eee4', edgea=.65, det=[(3, 30, .0014)], mixb=.08); s.mat('skin', '#c08a3a', '#7a4a20', 5, .55, cav=.8, edge='#ffe0a0', det=[(2, 34, .005)]); s.mat('beak', '#3a3632', '#191715', 5, .35, .6, cav=.5, edge='#e8dcc4', edgea=.6, det=[(3, 50, .002)]); s.mat('eye', '#ffe28a', None, 3, .2, cav=0, emis='#ffb52a'); s.mat('dark', '#141110', None, 3, .7); s.mat('red', '#b8322a', '#6a1a1c', 4, .55, cav=.6, edge='#ff9a80', det=[(3, 40, .004)])
    s.grp(.012); s.ell('hips', V(0, 1.06, -.10), (.165, .18, .24), 'rust', .08); s.ell('chest', V(0, 1.10, .22), (.175, .20, .22), 'rust', .10); s.limb(['neck1', 'neck2', 'neck3'], [V(0, 1.16, .36), p('neck2'), p('neck3'), p('head')], [.135, .088, .070, .066], 'rust', .06); s.limb(tl, [V(0, 1.08, -.22)]+[p(q) for q in tl[1:]]+[V(0, 1.12, -1.0)], [.12, .085, .06, .042, .02], 'rust', .05)
    # tail fan of blades
    for i in range(7): a = (-3+i)*.24; d = V(sin(a), .16-.04*abs(i-3), -cos(a)); q = V(0, 1.12, -.82); s.grp(.003); s.cone('tail4', q, q+d*.42, .030, .062, 'plate', .01, 6, (0, 1, .2), rigid=True); s.cone('tail4', q+d*.42, q+d*.72, .062, .006, 'plate', .004, 6, (0, 1, .2), rigid=True)
    m = s.mark(); s.grp(.010); s.limb(['thigh.L'], [p('thigh.L')+V(-.01, .04, 0), p('shin.L')], [.135, .064], 'rust', .06); s.grp(.006); s.limb(['shin.L', 'foot.L'], [p('shin.L'), p('foot.L'), p('toe.L')], [.054, .034, .034], 'skin', .02); s.ell('shin.L', p('shin.L')+V(0, 0, .03), (.05, .06, .045), 'plate', .01, rigid=True)
    t = p('toe.L'); s.ell('toe.L', t+V(0, -.005, .01), (.045, .035, .055), 'skin', .02)
    for dx, dz, L in ((0, 1, .17), (.55, .85, .14), (-.50, .87, .14), (.1, -1, .09)): d = V(dx, 0, dz); d /= np.linalg.norm(d); s.limb('toe.L', [t, t+d*L*.55+V(0, .012, 0), t+d*L+V(0, -.022, 0)], [.028, .024, .019], 'skin', .015); s.claw('toe.L', t+d*L+V(0, -.018, 0), d, .085, .016, 'beak', .45)
    s.grp(.004); s.claw('toe.L', t+V(-.05, .03, .04), V(-.2, .9, .8), .13, .020, 'beak', .3, (0, -.2, 1))
    w = p('wing.L'); wt = p('wtip.L'); s.grp(.008); s.limb(['wing.L', 'wtip.L'], [w, wt, wt+V(.06, -.10, -.24)], [.075, .050, .022], 'rust', .03)
    for i in range(9):
        k = i/8; b = w*(1-k)+wt*k if i < 5 else wt+V(.06, -.10, -.24)*((i-4)/4); d = V(.20+.05*i, -.75+.055*i, -.55-.08*i); d /= np.linalg.norm(d); L = .34+.055*i; s.grp(.002); bn = 'wing.L' if i < 4 else 'wtip.L'; s.cone(bn, b, b+d*L*.68, .030, .052, 'plate', .006, 5, (1, .2, 0), rigid=True); s.cone(bn, b+d*L*.68, b+d*L, .052, .006, 'plate', .004, 5, (1, .2, 0), rigid=True)
    s.mirror(m)
    # riveted breast plate + spine fins
    s.grp(.004)
    for i in range(4): s.ell('chest' if i < 3 else 'hips', V(0, .985+.050*i, .385-.055*i-.06*(i == 3)), (.115-.006*i, .064, .050), 'plate', .003, rot(-24-8*i), rigid=True)
    for i in range(9): z = .34-.115*i; y = 1.30-.075*min(i, 2)-.012*max(0, i-2); s.grp(.003); s.cone('chest' if i < 3 else ('hips' if i < 6 else tl[i-6]), V(0, y-.06, z), V(0, y+.13, z-.13), .056, .006, 'plate', .004, 5, (1, 0, 0), rigid=True)
    h = p('head'); s.grp(.008); s.ell('head', h+V(0, .035, .035), (.068, .070, .10), 'rust', .03); s.horn('head', [h+V(0, .045, .09), h+V(0, .055, .24), h+V(0, .005, .36), h+V(0, -.055, .37)], .056, .008, 'beak', 8, .02, 1.3); j = p('jaw'); s.grp(.005); s.horn('jaw', [j+V(0, -.028, -.02), j+V(0, -.040, .12), j+V(0, -.030, .23)], .040, .010, 'beak', 6, .015, 1.4); m = s.mark(); s.grp(.002); s.ball('head', h+V(.056, .055, .075), .020, 'dark', .003); s.ball('head', h+V(.062, .056, .080), .0145, 'eye', .002); s.grp(.004); s.cone('head', h+V(.052, .085, .11), h+V(.082, .085, .0), .016, .010, 'plate', .006, rigid=True); s.mirror(m)
    for i in range(6): a = -.25+.28*i; d = V(0, cos(a), -sin(a)); L = .40-.04*abs(i-2); q = h+V(0, .07, .06-.03*i); s.grp(.002); s.cone('head', q, q+d*L*.6, .016, .030, 'red' if i % 2 else 'plate', .004, 5, (1, 0, 0), rigid=True); s.cone('head', q+d*L*.6, q+d*L, .030, .004, 'red' if i % 2 else 'plate', .004, 5, (1, 0, 0), rigid=True)
    s.horn('neck3', [h+V(0, -.05, .06), h+V(0, -.14, .08), h+V(0, -.22, .02)], .030, .012, 'red', 5, .02, 1.6)
    misc.strider(s, 1.05, 1.0, tail=4); s.meta = dict(attacks=[dict(clip='attack1', t0=.53, t1=.68, bones=['head', 'jaw'], dmg=1.0, reach=1.6, kind='melee', dir='t'), dict(clip='attack2', t0=.48, t1=.74, bones=['toe_L', 'toe_R'], dmg=1.35, reach=2.5, kind='leap', leap=1.9, dir='v'), dict(clip='attack3', t0=.54, t1=.70, bones=['wtip_R', 'wing_R'], dmg=1.0, reach=1.5, kind='melee', dir='h')], weak=['head'], speed=4.2, walk=1.5, radius=.5, kind='ground', voice='bird'); return dict(s=s, tris=12000, vox=.0070, size=1024, ao=.7)

def gearbeetle():
    s = Sculpt('gearbeetle', 17); lg = [((.18, .36, .20), (.42, .52, .40), (.50, .03, .52)), ((.20, .36, .0), (.50, .54, .02), (.64, .03, .02)), ((.18, .36, -.20), (.46, .52, -.38), (.58, .03, -.52))]; bug.skeleton(s, .38, 0, lg, abd=(0, .06, -.14), head=(0, .0, .30)); s.bone('key', V(0, .72, -.22), 'abdomen'); s.bone('ely.L', V(.02, .60, .06), 'abdomen'); s.mirror_bones() if False else None; s.bone('ely.R', V(-.02, .60, .06), 'abdomen')
    s.mat('brass', '#b98a3e', '#6e4a20', 4, .32, .95, cav=.85, edge='#ffe9ac', edgea=.6, det=[(7, 16, .004)]); s.mat('copper', '#a8552c', '#3f7a68', 3, .45, .8, cav=.85, edge='#ffc09a', edgea=.5, det=[(7, 20, .004)], mixb=.12); s.mat('iron', '#4a4a50', '#2a2a2e', 5, .45, .9, cav=.8, edge='#c8ccd4', edgea=.6, det=[(1, 22, .003)]); s.mat('glow', '#8affc8', None, 4, .2, cav=0, emis='#2affa0', em_mode=0); s.mat('glass', '#2f8f78', '#1c5a50', 3, .08, cav=.2, emis='#18a878', em_mode=3)
    c = V(0, .38, 0); s.grp(.006); s.ell('hips', c+V(0, .02, .08), (.225, .125, .19), 'brass', .02); s.ell('hips', c-V(0, .055, .02), (.18, .08, .28), 'iron', .02); q = c+V(0, .07, -.16); m = s.mark()
    s.grp(.004); s.ell('ely.L', q+V(.095, .055, 0), (.155, .165, .30), 'copper', .01, rot(0, 6, -12)); s.ell('ely.L', q+V(.095, .02, 0), (.125, .125, .27), 'iron', .005, rot(0, 6, -12), op=1)
    for i in range(4): a = .2+.42*i; s.horn('ely.L', [q+V(.03+.05*i, .20-.028*i*i*.5, .22), q+V(.05+.065*i, .245-.035*i*i*.45, -.02), q+V(.03+.052*i, .15-.03*i, -.28)], .011, .008, 'brass', 7, .004)
    for a in range(5): s.ball('ely.L', q+V(.235, .05, .16-.085*a), .013, 'brass', .003)
    s.grp(.003); s.ell('ely.L', q+V(.150, .150, .075), (.044, .030, .044), 'glass', .004); s.torus('ely.L', q+V(.150, .158, .075), .046, .010, 'brass', R=rot(0, 0, -38))
    for i, (a, b, d) in enumerate(lg):
        a, b, d = V(*a), V(*b), V(*d); s.grp(.004); s.cone(f'l{i}a.L', a, b, .030, .024, 'iron', .004); s.ball(f'l{i}b.L', b, .046, 'brass', .004, rigid=True); s.torus(f'l{i}b.L', b, .046, .010, 'iron', R=rot(0, 0, 90) @ rot(0, 0, 0)); s.cone(f'l{i}b.L', b, d+V(0, .10, 0)*.9+(b-d)*.1, .034, .022, 'brass', .004, 1.5, (0, 0, 1)); s.cone(f'l{i}b.L', d+(b-d)*.30, d, .018, .005, 'iron', .004); s.ball(f'l{i}a.L', a, .052, 'copper', .004)
    h = s.pos('head'); s.grp(.004); s.ball('head', h+V(.075, .045, .055), .036, 'glow', .003); s.torus('head', h+V(.075, .045, .062), .037, .010, 'brass', R=rot(90, 0, 0) @ rot(0, 0, -30)); s.horn('jaw.L', [h+V(.055, -.04, .08), h+V(.16, -.035, .19), h+V(.12, -.03, .31), h+V(.02, -.03, .34)], .030, .006, 'iron', 8, .006, 1.5, (0, 1, 0))
    for i in range(3): s.claw('jaw.L', h+V(.118-.014*i, -.034, .20+.036*i), (-1, 0, .2), .030, .009, 'brass', 0)
    s.horn('head', [h+V(.05, .08, .04), h+V(.10, .22, .12), h+V(.20, .25, .20)], .010, .004, 'brass', 7, .003); s.ball('head', h+V(.20, .25, .20), .016, 'glow', .003); s.mirror(m)
    s.grp(.005); s.ell('head', h+V(0, .01, .02), (.125, .090, .095), 'copper', .01); s.horn('head', [h+V(0, .07, .06), h+V(0, .12, .20), h+V(0, .28, .27), h+V(0, .36, .20)], .040, .006, 'brass', 8, .01, 1.5, (1, 0, 0)); s.box('head', h+V(0, .01, .105), (.045, .022, .016), 'iron', .006)
    for k, (cc, R0, t, Rm, bn) in enumerate(((c+V(0, .155, .10), .105, 12, rot(-14), 'hips'), (c+V(0, .02, .262), .060, 9, rot(90), 'hips'))):   # exposed gears
        s.grp(.003); s.torus(bn, cc, R0*.80, R0*.17, 'brass', R=Rm); s.torus(bn, cc, R0*.25, R0*.14, 'iron', R=Rm)
        for i in range(t): a = TAU*i/t; s.box(bn, cc+Rm @ V(R0*sin(a), 0, R0*cos(a)), (R0*.13, R0*.12, R0*.16), 'brass', .003, R=Rm @ rot(0, np.degrees(a)))
        for i in range(4): a = TAU*i/4; s.cone(bn, cc, cc+Rm @ V(R0*.7*sin(a), 0, R0*.7*cos(a)), R0*.09, R0*.09, 'iron', .003)
    k = s.pos('key'); s.grp(.003); s.cone('key', k-V(0, .10, 0), k+V(0, .10, 0), .017, .017, 'iron', .004, rigid=True); s.torus('key', k+V(.065, .15, 0), .052, .017, 'brass', R=rot(90)); s.torus('key', k+V(-.065, .15, 0), .052, .017, 'brass', R=rot(90)); s.ball('key', k+V(0, .115, 0), .030, 'brass', .006)
    for x in (.06, -.06): s.cone('abdomen', q+V(x, .12, -.24), q+V(x*1.4, .26, -.30), .024, .030, 'iron', .004); s.torus('abdomen', q+V(x*1.4, .26, -.30), .028, .010, 'brass', R=rot(-24))
    bug.animate(s, 3, .38, .28, .11, 1.0)
    for kk, (Q, X, S, d) in s.anims.items():
        i = s.bidx['key']; n = len(Q); L, R_ = s.bidx['ely.L'], s.bidx['ely.R']
        for f in range(n):
            Q[f, i] = qeul(0, 360*f/(n-1)*(2 if kk in ('run', 'attack3') else 1), 0)
            if f and (Q[f, i]*Q[f-1, i]).sum() < 0: Q[f, i] *= -1
            o = {'roar': 34*sin(pi*f/(n-1)), 'cast': 34*sin(pi*f/(n-1)), 'attack3': 28*sin(pi*f/(n-1))}.get(kk, 0); Q[f, L] = qeul(-o*.4, 0, o); Q[f, R_] = qeul(-o*.4, 0, -o)
    s.meta = dict(attacks=[dict(bug.BATK[0], bones=['jaw_L', 'jaw_R', 'head']), bug.BATK[1], bug.BATK[2]], weak=['key'], speed=2.6, walk=1.0, radius=.55, kind='ground', voice='clock', armor=.35); return dict(s=s, tris=12000, vox=.0062, size=1024, ao=.6)

def sporeling():
    s = Sculpt('sporeling', 19); biped.skeleton(s, hip=.34, sh=.72, w=.18, hw=.085, arm=(.17, .17), out=.08, head=.18, neck=.02, knee=.52); s.bone('cap', V(0, .92, -.01), 'head'); p = s.pos
    s.mat('flesh', '#d8c6b2', '#9a7f86', 4, .6, cav=.75, edge='#fff4e4', edgea=.35, det=[(3, 22, .008), (1, 16, .006)]); s.mat('cap', '#3a4aa8', '#5a2a86', 2.6, .4, cav=.5, edge='#a4b4ff', edgea=.4, det=[(1, 9, .012), (7, 12, .008)]); s.mat('spot', '#aef8ff', '#7ad8ff', 6, .4, cav=.2, emis='#38c8ff', em_mode=0); s.mat('gill', '#7ae0e8', '#3a7ab0', 4, .5, cav=.9, emis='#1f98d0', em_mode=4, det=[(3, 34, .012)]); s.mat('leaf', '#4a5a2c', '#2a3a20', 4, .8, cav=.8, edge='#a4b070', edgea=.5, det=[(3, 28, .006)]); s.mat('eye', '#0c0c14', None, 3, .1, cav=0); s.mat('pup', '#e8ffff', None, 3, .2, cav=0, emis='#7ae8ff'); s.mat('wood', '#6a4a30', '#3a281a', 5, .85, cav=.85, edge='#b89468', det=[(3, 34, .006)]); s.mat('stone', '#8a94a8', '#5a6478', 5, .4, cav=.6, edge='#eef4ff', edgea=.7, det=[(5, 12, .012)])
    s.grp(.012); s.ell('hips', V(0, .37, 0), (.165, .14, .155), 'flesh', .06); s.ell('chest', V(0, .60, 0), (.150, .19, .135), 'flesh', .08); s.ell('head', p('head')+V(0, .06, .01), (.135, .125, .125), 'flesh', .06); m = s.mark(); s.limb(['arm.L', 'fore.L', 'hand.L'], [p('arm.L')+V(-.04, 0, 0), p('fore.L'), p('hand.L'), p('hand.L')+V(0, -.03, .01)], [.056, .048, .052, .058], 'flesh', .035)
    for z in (-.026, .010, .044): s.limb('hand.L', [p('hand.L')+V(0, -.055, z), p('hand.L')+V(.0, -.10, z*1.3+.008)], [.022, .017], 'flesh', .02)
    s.limb(['thigh.L', 'shin.L', 'foot.L'], [p('thigh.L'), p('shin.L'), p('foot.L'), p('foot.L')+V(.01, -.01, .055)], [.086, .068, .062, .060], 'flesh', .04)
    for x in (-.03, .005, .04): s.ball('foot.L', p('foot.L')+V(x+.01, -.024, .105), .024, 'flesh', .015)
    h = p('head'); s.grp(.003); s.ell('head', h+V(.052, .060, .118), (.027, .034, .016), 'eye', .003); s.ball('head', h+V(.056, .066, .131), .0095, 'pup', .002); s.grp(.006); s.horn('head', [h+V(.018, .108, .124), h+V(.055, .122, .125), h+V(.098, .094, .098)], .012, .010, 'flesh', 4, .02); s.mirror(m); s.grp(.006); s.ell('head', h+V(0, .008, .128), (.040, .013, .03), 'eye', .012, op=1); s.ell('head', h+V(0, .034, .136), (.018, .015, .018), 'flesh', .014)
    # huge drooping cap with glowing gills
    c = p('cap'); s.grp(.006); s.ell('cap', c+V(0, .07, -.01), (.34, .20, .34), 'cap', .02); s.ell('cap', c+V(0, .20, -.03), (.17, .13, .17), 'cap', .09); s.ell('cap', c-V(0, .06, -.0), (.325, .115, .325), 'gill', .02, op=1); s.grp(.003); s.torus('cap', c+V(0, .052, -.01), .325, .022, 'cap', R=np.eye(3))
    for i in range(26): a = TAU*i/26; d = V(sin(a), 0, cos(a)); s.tri('cap', c+d*.10+V(0, .035, 0), c+d*.30+V(0, .035, 0), c+d*.16+V(0, .13, 0), .0065, 'gill', .006, True)
    for i in range(15):
        a = 2.4*i; e = .25+.085*i; y = sin(e); r = .335*np.cos(min(e, 1.5)); q = c+V(r*sin(a), .06+.20*y, -.01+r*cos(a)); rr = .050-.0018*i; s.grp(.003); s.ell('cap', q, (rr, rr*.55, rr), 'spot', .004, frame_y(V(sin(a)*.8, .9*y+.35, cos(a)*.8)))
    s.grp(.006); s.shell(['chest', 'spine'], V(0, .735, 0), V(0, .47, 0), .095, .215, .010, 'leaf', .8, 7, .024, .35); s.shell(['hips'], V(0, .45, 0), V(0, .24, 0), .145, .215, .010, 'leaf', .8, 9, .020, .4); s.torus('hips', V(0, .44, 0), .150, .015, 'wood')
    for x, z, r, b in ((.13, -.05, .05, 'chest'), (-.12, -.07, .04, 'chest'), (.03, -.14, .035, 'spine')): q = V(x, .68, z); s.grp(.004); s.cone(b, q, q+V(x*.3, .06, z*.3), .012, .011, 'flesh', .005); s.ell(b, q+V(x*.3, .065, z*.3), (r, r*.6, r), 'spot', .004)
    # stone-headed spear club
    w = p('wpn'); s.grp(.004); s.limb('wpn', [w+V(0, 0, -.22), w+V(.01, .01, .10), w+V(0, 0, .44)], [.018, .021, .024], 'wood', .01, rigid=True); s.crystal('wpn', w+V(0, 0, .40), w+V(0, .0, .74), .052, 'stone', .6); s.torus('wpn', w+V(0, 0, .42), .034, .011, 'leaf', R=rot(90)); s.torus('wpn', w+V(0, 0, .385), .031, .010, 'leaf', R=rot(90))
    base = P(arm_R=(-28, 0, -18), fore_R=(-46, 0, 0), arm_L=(-16, 0, 22), fore_L=(-34, 0, 0)); biped.animate(s, .34, .85, arms='weapon', base=base, stride=.26, lift=.07, speedy=True, springs=[(['cap'], 70, 6, .9)]); s.meta = dict(attacks=[dict(a, reach=a['reach']*.8) for a in biped.WATK], weak=['cap'], speed=2.6, walk=.9, radius=.35, kind='ground', voice='small'); return dict(s=s, tris=11000, vox=.0052, size=1024, ao=.5)

def moth():
    s = Sculpt('moth', 21); H = 1.45; s.bone('root', V(0, 0, 0)); s.bone('hips', V(0, H, 0), 'root'); s.bone('chest', V(0, H+.04, .12), 'hips'); s.bone('head', V(0, H+.08, .32), 'chest'); s.bone('jaw', V(0, H+.02, .40), 'head'); s.bone('abdomen', V(0, H-.02, -.12), 'hips'); s.bone('tail1', V(0, H-.10, -.34), 'abdomen'); s.bone('wa.L', V(.10, H+.12, .14), 'chest'); s.bone('wb.L', V(.52, H+.24, .22), 'wa.L'); s.bone('wh.L', V(.10, H+.09, .0), 'chest'); s.bone('leg.L', V(.07, H-.08, .14), 'chest'); s.mirror_bones(); p = s.pos
    s.mat('fur', '#d8c39a', '#8a6a4c', 4, .95, cav=.8, edge='#fff6de', edgea=.45, det=[(6, 34, .018), (1, 18, .006)]); s.mat('fur2', '#5a3a52', '#2c1c34', 4, .95, cav=.8, edge='#b890a8', edgea=.4, det=[(6, 34, .016)]); s.mat('wing', '#b56a3a', '#5a2a4a', 2.4, .8, cav=.7, edge='#ffdca8', edgea=.4, det=[(3, 30, .003)]); s.mat('wing2', '#e8c88a', '#a86a48', 3, .8, cav=.6, edge='#fff', det=[(3, 34, .003)]); s.mat('vein', '#3a2030', '#1c0f18', 4, .7, cav=.5, edge='#8a6070'); s.mat('spot', '#ffd890', None, 4, .3, cav=0, emis='#ff9a2a', em_mode=0); s.mat('ring', '#1a0f1c', None, 4, .6); s.mat('eye', '#ff9a4a', None, 4, .1, cav=.2, emis='#c83a10', em_mode=0); s.mat('lamp', '#ffe8a8', '#ffc060', 5, .3, cav=.3, emis='#ffa838', em_mode=0, det=[(9, 16, .008)]); s.mat('chit', '#2c2028', '#17101a', 5, .35, cav=.5, edge='#a08898')
    s.grp(.012); s.ell('chest', V(0, H+.05, .12), (.140, .135, .17), 'fur', .05); s.ell('hips', V(0, H, -.02), (.11, .105, .12), 'fur2', .05); s.ell('head', p('head')+V(0, .0, .02), (.082, .078, .080), 'fur', .03)
    for i in range(5): s.grp(.005); k = i/4; q = V(0, H-.02-.075*i, -.14-.085*i); s.ell('abdomen' if i < 3 else 'tail1', q, (.108-.012*i, .098-.010*i, .072), 'fur2' if i % 2 == 0 else 'lamp', .008, rot(-35))
    s.grp(.008); s.ell('tail1', V(0, H-.44, -.54), (.050, .072, .050), 'lamp', .01)
    for i in range(20): a = s.rng.uniform(-2.2, 2.2); d = V(sin(a), cos(a), 0); b = V(0, H+.07, .24)+d*.085; s.cone('chest', b, b+d*.075+V(0, -.02, -.07+.10*s.rng.random()), .034, .008, 'fur', .02)
    m = s.mark(); h = p('head'); s.grp(.003); s.ell('head', h+V(.062, .012, .045), (.038, .048, .044), 'eye', .004)
    ant = bez([h+V(.028, .06, .05), h+V(.08, .22, .12), h+V(.22, .30, .16), h+V(.30, .24, .20)], 9); s.grp(.003)
    for i in range(8):
        s.cone('head', ant[i], ant[i+1], .009, .008, 'chit', .004, rigid=True); u = ant[i+1]-ant[i]; u /= np.linalg.norm(u); L = .085*sin(pi*(i+1)/9)+.012
        for sg in (1, -1): s.cone('head', ant[i], ant[i]+u*L*.55+V(0, 0, sg*L), .0055, .0035, 'fur', .003, rigid=True)
    s.horn('jaw', [p('jaw')+V(.012, .0, .0), p('jaw')+V(.02, -.07, .07), p('jaw')+V(.012, -.13, .04), p('jaw')+V(.01, -.12, -.01)], .010, .004, 'chit', 7, .004)
    for i, (z, zz) in enumerate(((.20, .16), (.12, .02), (.04, -.10))): q = V(.07, H-.05, z); s.grp(.004); s.limb('leg.L', [q, q+V(.10, -.06, zz*.6), q+V(.09, -.21, zz), q+V(.05, -.30, zz+.04)], [.018, .014, .010, .004], 'chit', .006)
    # wings: membranes on veins
    def wing(bns, root, rim, mats, spot=None):
        s.grp(.003); N = len(rim)
        for i, q in enumerate(rim):
            mid = (root+q)/2+V(0, .012, 0); bi = lambda x: bns[0] if x[0] < .50 or len(bns) < 2 else bns[1]
            s.cone(bi(root*.75+q*.25), root, mid, .013, .009, 'vein', .004); s.cone(bi(mid*.5+q*.5), mid, q, .009, .005, 'vein', .004)
            if i < N-1:
                q2 = rim[i+1]; mid2 = (root+q2)/2+V(0, .012, 0); e = (q+q2)/2; e = root+(e-root)*(.93 if i % 2 else .90); t = .0062
                s.tri(bi(mid*.6), root, mid, mid2, t, mats[0], .006); s.tri(bi(mid), mid, q, e, t, mats[1], .006); s.tri(bi(mid2), mid2, e, q2, t, mats[1], .006); s.tri(bi(mid), mid, e, mid2, t, mats[0], .006)
        if spot is not None:
            for sp, r, bn in spot:
                nrm = np.cross(rim[1]-root, rim[-2]-root); R = frame_y(nrm); s.grp(.001); s.ell(bn, sp, (r*1.35, .0105, r*1.35), 'ring', .002, R); s.ell(bn, sp, (r*.95, .0135, r*.95), 'spot', .002, R); s.ell(bn, sp, (r*.42, .0165, r*.42), 'ring', .002, R)
    w = p('wa.L'); T = lambda x, y, z: w+V(x, y, z); rim = [T(.55, .26, .34), T(.86, .36, .30), T(1.02, .36, .10), T(.98, .30, -.10), T(.82, .22, -.22), T(.58, .12, -.24), T(.30, .02, -.22)]; wing(['wa.L', 'wb.L'], w, rim, ('wing2', 'wing'), [(w+V(.62, .218, .085), .085, 'wb.L')])
    w2 = p('wh.L'); T = lambda x, y, z: w2+V(x, y, z); rim = [T(.44, .02, -.12), T(.60, .0, -.26), T(.62, -.05, -.44), T(.50, -.10, -.56), T(.34, -.12, -.62), T(.18, -.10, -.46)]; wing(['wh.L'], w2, rim, ('wing', 'wing2'), [(w2+V(.385, -.030, -.325), .062, 'wh.L')])
    s.grp(.003); s.horn('wh.L', [w2+V(.34, -.12, -.62), w2+V(.36, -.2, -.80), w2+V(.30, -.3, -.92), w2+V(.36, -.36, -1.0)], .012, .016, 'wing', 6, .004, 1.6, (0, 1, 0)); s.mirror(m)
    misc.flyer(s, H, 1.0, .75, ('wa', 'wb'), 34, 1, ('leg_L', 'leg_R')); s.meta = dict(attacks=[dict(clip='attack1', t0=.54, t1=.74, bones=['head', 'jaw'], dmg=1.0, reach=2.0, kind='melee', dir='t'), dict(clip='attack2', t0=.56, t1=.72, bones=['wb_L', 'wb_R', 'wa_L', 'wa_R'], dmg=.9, reach=1.5, kind='melee', dir='h'), dict(clip='cast', t0=.40, t1=.42, bones=['tail1'], dmg=.75, reach=10, kind='shot', shot='dust')], weak=['tail1', 'abdomen'], speed=3.0, walk=1.4, radius=.45, kind='fly', voice='flutter'); return dict(s=s, tris=12000, vox=.0065, size=1024, ao=.6)
ALL = dict(inkeel=inkeel, pagewraith=pagewraith, rustraptor=rustraptor, gearbeetle=gearbeetle, sporeling=sporeling, moth=moth)
