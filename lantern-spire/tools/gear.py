"""Swords (grip at origin, blade along +Y, edge along X), hand lantern (ring at origin), gauntlet (right fist around Y), dark crystal, townsfolk."""
import sys, os
from sculpt import *
import biped
from anim import *
OUT = '../game/assets/gear'; R0 = 'root'; L = {}
def reg(f): L[f.__name__] = f; return f
def new(n, seed=1): s = Sculpt(n, seed); s.bone('root', V(0, 0, 0)); return s
def static(s, tris, vox, size, ao=.12):
    s.build(OUT, tris=tris, vox=vox, size=size, nsize=None, sigma=.05, ao=ao); o = {k: v for k, v in s.out.items() if k in 'vfnt' or k == 'uv'}; g = GLB(); g.static(s.name, [('m', o)]+([('blade', loft(s.bl, s.seed))] if hasattr(s, 'bl') else [])); g.write(f'{OUT}/{s.name}.glb')
# ---------------------------------------------------------------- swords
def blade(s, prof, y0, y1, th, curve=(0, 0), core=.20, fuller=.55, n=34, facet=0, tip=None, serr=0):
    """remember a lofted blade: prof = half-widths sampled evenly from y0 to y1"""
    s.bl = dict(prof=prof, y0=y0, y1=y1, th=th, curve=curve, core=core, fuller=fuller, n=n, facet=facet, serr=serr)
def loft(b, seed):
    from scipy.interpolate import PchipInterpolator as PI
    r = np.random.default_rng(seed); n = 13 if b['facet'] else b['n']; t = np.linspace(0, 1, n); t = t**.92; w = PI(np.linspace(0, 1, len(b['prof'])), b['prof'])(t); cx = b['curve'][0]*t*t+b['curve'][1]*np.sin(np.pi*t); y = b['y0']+(b['y1']-b['y0'])*t
    c = b['core']; U = np.array([-1, -.62, -c-.10, -c, c, c+.10, .62, 1]) if c > 0 else np.array([-1, -.5, 0, .5, 1.]); Z = np.array([0, .86, 1, b['fuller'], b['fuller'], 1, .86, 0]) if c > 0 else np.array([0, .7, 1, .7, 0]); th = b['th']*np.clip(w/max(b['prof'])*1.5, .12, 1)*(1-.35*t)
    P = np.zeros((n, len(U), 3)); P[..., 0] = cx[:, None]+w[:, None]*U; P[..., 1] = y[:, None]; P[..., 2] = th[:, None]*Z
    if b['serr']: k = np.sin(t*b['serr']*2*np.pi)*.10; P[:, 0, 0] += k*w; P[:, -1, 0] -= k*w
    if b['facet']: j = r.normal(0, 1, (n, len(U), 3))*np.array([.0030, .012, .0034]); j[0] = j[-1] = 0; j[:, [0, -1], 2] = 0; P += j
    V_, N_, C_, UV, F_ = [], [], [], [], []
    for sg in (1, -1):
        Q = P*np.array([1, 1, sg])
        for u in range(len(U)-1):
            for i in range(n-1):
                q = [Q[i, u], Q[i, u+1], Q[i+1, u+1], Q[i+1, u]]; e = np.cross(Q[i+1, u]-Q[i, u]+Q[i+1, u+1]-Q[i, u+1], q[1]-q[0]+q[2]-q[3])
                if b['facet']: nn = [e]*4
                else: g = lambda i: np.cross(Q[min(n-1, i+1), u]-Q[max(0, i-1), u]+Q[min(n-1, i+1), u+1]-Q[max(0, i-1), u+1], Q[i, u+1]-Q[i, u] if np.linalg.norm(Q[i, u+1]-Q[i, u]) > 1e-5 else q[1]-q[0]); nn = [g(i), g(i), g(i+1), g(i+1)]
                f = lambda a: a/(np.linalg.norm(a)+1e-12)*(1 if a[2]*sg >= 0 else -1); k = len(V_); core = 1.0 if c > 0 and abs(U[u]+c) < .01 else 0.0
                for p_, n_, (uu, ii) in zip(q, nn, ((u, i), (u+1, i), (u+1, i+1), (u, i+1))): V_.append(p_); N_.append(f(n_)); C_.append([core, t[ii], abs(U[uu])**3, 1]); UV.append([U[uu]*.5+.5, y[ii]*4])
                F_ += [[k, k+1, k+2], [k, k+2, k+3]] if sg > 0 else [[k, k+2, k+1], [k, k+3, k+2]]
    return dict(v=np.array(V_), n=np.array(N_), c=np.array(C_), uv=np.array(UV), f=np.array(F_))
def hilt(s, wrap, metal, gem, gl=.17, r=.0155, pommel='ball'):
    s.grp(.002); s.cone(R0, V(0, -gl*.52, 0), V(0, gl*.50, 0), r*.94, r, wrap, .002, 1.22, (0, 0, 1))
    for i in range(9): y = -gl*.48+gl*.96*i/8; s.torus(R0, V(0, y, 0), r*1.02, .0028, wrap, .003, rot(0, 0, 14))
    s.grp(.002); q = V(0, -gl*.52-.016, 0)
    if pommel == 'ball': s.ball(R0, q, .023, metal, .004); s.torus(R0, q+V(0, .017, 0), .017, .005, metal); s.grp(.001); s.ball(R0, q+V(0, -.012, 0), .015, gem, .002)
    elif pommel == 'ring': s.torus(R0, q-V(0, .016, 0), .021, .006, metal, .003, rot(90)); s.ball(R0, q+V(0, .008, 0), .014, metal, .004)
    elif pommel == 'claw': [s.claw(R0, q+V(0, .012, 0), V(sin(a)*.8, -1, cos(a)*.8), .045, .009, metal, -.0) for a in (0, TAU/3, 2*TAU/3)]; s.grp(.001); s.ball(R0, q-V(0, .006, 0), .014, gem)
    elif pommel == 'crystal': s.ball(R0, q+V(0, .006, 0), .017, metal, .004); s.grp(.001); s.crystal(R0, q, q-V(0, .05, 0), .014, gem, .6)
def steel(s, name='steel', c='#9aa2ac', c2='#6c747e', e='#eef2f8', **k): return s.mat(name, c, c2, 4, k.pop('rough', .30), k.pop('metal', .95), cav=.7, edge=e, edgea=k.pop('edgea', .55), **k)
def std(s, wrap='#4a2c1c', metal='#b08a44', gem='#ff9a30', gemd=None):
    s.mat('wrap', wrap, None, 8, .75, 0, cav=.8, edge='#c09a70', edgea=.35, det=[(6, 90, .0012)]); s.mat('gold', metal, None, 5, .32, .95, cav=.85, edge='#ffe8a8', edgea=.6, det=[(1, 60, .0008)]); s.mat('gem', gemd or gem, None, 5, .15, 0, cav=0, emis=gem)
P01 = [.10, .22, .38, .54, .70, .80, .87]
@reg
def sword01():   # 견습 점등검: plain, honest, ember fuller
    s = new('sword01'); std(s); steel(s); s.mat('hot', '#ff9a40', None, 5, .4, 0, cav=0, emis='#ff7a18'); blade(s, [.026, .0255, .0245, .0235, .022, .019, .012, .0004], .095, .87, .0048); s.grp(.003); s.box(R0, V(0, .098, 0), (.082, .009, .013), 'gold', .004); [s.ball(R0, V(x, .098, 0), .013, 'gold', .003) for x in (-.084, .084)]; s.ell(R0, V(0, .104, 0), (.026, .020, .015), 'gold', .006); s.grp(.001); [s.ell(R0, V(0, .104, z), (.010, .012, .006), 'gem') for z in (-.013, .013)]; hilt(s, 'wrap', 'gold', 'gem'); return s
@reg
def sword02():   # 가지치기 검: pruned branch guard, green edge
    s = new('sword02', 2); std(s, '#3c4a28', '#6a5438', '#a8ff60'); steel(s, c='#8ea08c', c2='#5c7060'); s.mat('vine', '#5c7a34', '#3a5424', 20, .7, cav=.8, edge='#c0e080', det=[(3, 60, .002)]); blade(s, [.020, .028, .023, .021, .025, .029, .021, .0004], .095, .87, .0046, (0, .010), .13); s.grp(.004)
    for x in (-1, 1): s.horn(R0, [V(0, .10, 0), V(x*.05, .085, .008), V(x*.10, .12, -.004), V(x*.085, .165, 0)], .011, .004, 'vine', 8, .004); s.horn(R0, [V(x*.01, .10, 0), V(x*.028, .14, .010), V(-x*.02, .20, .009), V(x*.004, .27, .007)], .006, .002, 'vine', 8, .002)
    s.ell(R0, V(0, .102, 0), (.022, .018, .016), 'vine', .008); s.grp(.001); [s.ell(R0, V(0, .104, z), (.009, .011, .006), 'gem') for z in (-.015, .015)]; hilt(s, 'wrap', 'vine', 'gem', pommel='claw'); return s
@reg
def sword03():   # 소금결정검
    s = new('sword03', 3); std(s, '#3a4450', '#8a929c', '#80e0ff'); s.mat('salt', '#cfe6f2', '#9cc4dc', 14, .16, .1, cav=.4, edge='#ffffff', edgea=.8, emis='#1c5a78', em_mode=4, det=[(5, 26, .003)]); s.grp(.002)
    blade(s, [.024, .031, .027, .029, .024, .024, .015, .0006], .095, .88, .0085, (0, 0), 0, .5, 34, 1); [s.crystal(R0, V(x, y, 0), V(x*2.2, y+l, 0), .010, 'salt', .6) for x, y, l in ((.018, .11, .13), (-.018, .11, .10), (.021, .19, .09))]; s.grp(.003); [s.crystal(R0, V(0, .10, 0), V(x*.10, .125+.02*abs(x), 0), .013, 'salt', .6) for x in (-1, 1)]; s.box(R0, V(0, .094, 0), (.030, .010, .018), 'gold', .004); hilt(s, 'wrap', 'gold', 'gem', pommel='crystal'); return s
@reg
def sword04():   # 먹빛 서검: ink blade, page guard
    s = new('sword04', 4); std(s, '#20202c', '#a89060', '#70a0ff'); steel(s, c='#20222e', c2='#10121a', e='#90a0e0', rough=.18); s.mat('page', '#d8c8a0', '#a89468', 9, .85, cav=.8, edge='#fff4d8', det=[(9, 90, .0014)]); blade(s, [.019, .021, .022, .022, .021, .018, .010, .0004], .095, .89, .0044, (.035, 0), .10); s.grp(.002)
    for i in range(5): a = -.9+.45*i; s.tri(R0, V(-.012, .092, .002*i), V(.012, .092, .002*i), V(sin(a)*.10, .098+.022*cos(a*1.5), .004*(i-2)), .0025, 'page', .002); s.tri(R0, V(-.012, .092, .002*i), V(sin(a)*.10, .098+.022*cos(a*1.5), .004*(i-2)), V(sin(a+.3)*.085, .115+.03*cos(a), .004*(i-2)), .0025, 'page', .002)
    s.grp(.002); s.box(R0, V(0, .094, 0), (.030, .010, .016), 'gold', .004); hilt(s, 'wrap', 'gold', 'gem', pommel='ring'); return s
@reg
def sword05():   # 태엽검: gears in the guard
    s = new('sword05', 5); std(s, '#5a3820', '#b48840', '#ffc850'); steel(s, c='#a89c8c', c2='#746858'); s.mat('rust', '#8a5030', '#5c3420', 30, .7, .5, cav=.8, edge='#e0a070'); blade(s, [.030, .030, .029, .029, .028, .027, .021, .0010], .095, .87, .0054, (0, 0), .30, .45); s.grp(.0015); [s.box(R0, V(0, .19+.10*i, 0), (.013, .004, .0068), 'gold', .0015) for i in range(6)]
    for x, r in ((-.046, .034), (.046, .034), (0, .026)): s.grp(.001); s.torus(R0, V(x, .100, 0), r*.74, .0062, 'gold', .002, rot(90)); s.ball(R0, V(x, .10, 0), .009, 'gold'); [s.box(R0, V(x+r*sin(a), .10+r*cos(a), 0), (.0045, .006, .006), 'gold', .0015, .001, rot(0, 0, -np.degrees(a))) for a in np.linspace(0, TAU, 11)[:-1]]; [s.cone(R0, V(x, .10, 0), V(x+r*.7*sin(a), .10+r*.7*cos(a), 0), .003, .003, 'gold', .001) for a in (0, 2.1, 4.2)]
    hilt(s, 'wrap', 'gold', 'gem'); return s
@reg
def sword06():   # 포자빛 곡도
    s = new('sword06', 6); std(s, '#3a2c50', '#7c5ca8', '#60f0ff'); steel(s, c='#7c6ca8', c2='#504878', e='#d0c0ff'); s.mat('cap', '#7a4ac0', '#4a2c88', 20, .5, cav=.7, edge='#d0a0ff', edgea=.5); blade(s, [.017, .020, .024, .029, .035, .037, .026, .0004], .09, .85, .0044, (.14, -.045), .10, .6); s.grp(.003); s.ell(R0, V(0, .098, 0), (.052, .020, .040), 'cap', .003); s.ell(R0, V(0, .084, 0), (.050, .012, .038), 'cap', .003, op=1); s.grp(.001); [s.ell(R0, V(.040*sin(a), .108, .031*cos(a)), (.008, .005, .008), 'gem') for a in np.linspace(0, TAU, 8)[:-1]]; hilt(s, 'wrap', 'cap', 'gem', pommel='claw'); return s
@reg
def sword07():   # 서리종 검
    s = new('sword07', 7); std(s, '#243448', '#8c98b0', '#90e8ff'); s.mat('ice', '#a8d8f0', '#70b0e0', 12, .12, .15, cav=.4, edge='#ffffff', edgea=.8, emis='#1c6aa0', em_mode=4, det=[(5, 22, .002)]); blade(s, [.028, .030, .027, .027, .025, .022, .014, .0004], .095, .89, .0062, (0, 0), .12, .5, 34, 1); s.grp(.002); [s.crystal(R0, V(x*.02, y, 0), V(x*(.045+.01*(y < .3)), y+.055, 0), .009, 'ice', .8) for y in (.18, .32, .46, .60) for x in (-1, 1)]
    s.grp(.002); s.shell([R0], V(0, .135, 0), V(0, .082, 0), .014, .040, .004, 'gold', 1.6); s.torus(R0, V(0, .086, 0), .039, .005, 'gold'); s.grp(.002); [s.crystal(R0, V(x*.03, .09, 0), V(x*.10, .125, 0), .010, 'ice', .8) for x in (-1, 1)]; hilt(s, 'wrap', 'gold', 'gem', pommel='crystal'); return s
@reg
def sword08():   # 용비늘 대검
    s = new('sword08', 8); std(s, '#301818', '#5a4a44', '#ff6a18'); steel(s, c='#4a3c3c', c2='#2a2224', e='#ffb080', rough=.4, det=[(2, 70, .0014)]); s.mat('hot', '#ff8020', None, 5, .4, 0, cav=0, emis='#ff5a10', em_mode=0); s.mat('horn', '#3a2a24', '#6a4c38', 20, .5, cav=.8, edge='#d8a880', det=[(9, 80, .0012)]); blade(s, [.030, .037, .040, .042, .043, .040, .027, .0006], .095, .96, .0066, (0, 0), .15, .4, 44, 0, None, 9); s.grp(.002); [s.horn(R0, [V(-x*.030, y, 0), V(-x*.045, y+.01, 0), V(-x*.054, y+.035, 0)], .008, .001, 'steel', 4, .003) for y in (.26, .38, .50, .62) for x in (1, -1)]
    s.grp(.003); [s.horn(R0, [V(0, .10, 0), V(x*.07, .080, 0), V(x*.115, .115, .0), V(x*.10, .175, 0)], .015, .003, 'horn', 9, .004) for x in (-1, 1)]; s.ell(R0, V(0, .102, 0), (.030, .024, .021), 'horn', .008); s.grp(.001); [s.ell(R0, V(0, .106, z), (.012, .007, .007), 'gem') for z in (-.019, .019)]; hilt(s, 'wrap', 'horn', 'gem', .19, .0165, 'claw'); return s
@reg
def sword09():   # 신기루 유리검
    s = new('sword09', 9); std(s, '#5a3a28', '#d0a050', '#ffe0a0'); s.mat('gl', '#c8dcd0', '#e0c090', 10, .06, .25, cav=.3, edge='#ffffff', edgea=.9, emis='#5a4818', em_mode=4, det=[(5, 14, .0025)]); blade(s, [.020, .030, .027, .025, .026, .021, .012, .0004], .095, .88, .0058, (0, 0), .0, .5, 34, 1); s.grp(.002); s.torus(R0, V(0, .118, 0), .036, .005, 'gold', .003, rot(90)); s.grp(.001); [s.crystal(R0, V(0, .118, 0), V(.075*sin(a), .118+.05*cos(a), 0), .008, 'gl', .8) for a in np.linspace(-1.9, 1.9, 6)]; s.ball(R0, V(0, .118, 0), .013, 'gem'); s.box(R0, V(0, .088, 0), (.022, .006, .014), 'gold', .003); hilt(s, 'wrap', 'gold', 'gem'); return s
@reg
def sword10():   # 앙코르: stage rapier
    s = new('sword10', 10); std(s, '#601820', '#c09040', '#ff4060'); steel(s, c='#b0a8b8', c2='#706878', e='#ffffff', rough=.2); blade(s, [.0165, .0155, .0145, .0135, .012, .0105, .008, .0004], .09, .97, .0056, (0, 0), .16); s.grp(.002)
    for x in (-1, 1): s.horn(R0, [V(0, .095, 0), V(x*.10, .10, 0), V(x*.085, .03, .0), V(x*.02, -.09, 0)] if x > 0 else [V(0, .095, 0), V(-.05, .11, 0), V(-.095, .10, 0), V(-.09, .06, 0)], .0062, .0045, 'gold', 12, .003)
    s.shell([R0], V(0, .112, 0), V(0, .070, 0), .012, .046, .0035, 'gold', .55, 0); s.grp(.002); [s.torus(R0, V(0, .10, 0), .05, .003, 'gold', .002, rot(90+a)) for a in (-30, 30)]; s.grp(.001); [s.ell(R0, V(0, .106, z), (.008, .008, .006), 'gem') for z in (-.026, .026)]; hilt(s, 'wrap', 'gold', 'gem', pommel='ball'); return s
@reg
def sword11():   # 별조각 검
    s = new('sword11', 11); std(s, '#1c2044', '#c0c8e8', '#a0b8ff'); steel(s, c='#3a4478', c2='#1c2248', e='#d0dcff', rough=.18, emis='#5068ff', em_mode=3, em_f=80); blade(s, [.019, .027, .022, .021, .024, .029, .020, .0004], .095, .93, .0050, (0, 0), .11); s.grp(.002); [s.torus(R0, V(0, y, 0), r, .003, 'gold', .002, rot(12, 0, 16)) for y, r in ((.30, .040), (.50, .034))]; s.grp(.002); [s.crystal(R0, V(0, .10, 0), V(.095*sin(a), .10+.075*cos(a), 0), .012, 'gold', .85) for a in (-1.57, 1.57, -.8, .8)]; s.ball(R0, V(0, .10, 0), .017, 'gold', .004); s.grp(.001); [s.crystal(R0, V(0, .092, z), V(0, .124, z*1.1), .009, 'gem', .5) for z in (-.014, .014)]; hilt(s, 'wrap', 'gold', 'gem', pommel='crystal'); return s
@reg
def sword12():   # 백등(百燈)
    s = new('sword12', 12); std(s, '#e8dcc0', '#e0b050', '#ffd070'); steel(s, c='#f0ece4', c2='#c8c0b4', e='#ffffff', rough=.18); s.mat('hot', '#ffd890', None, 5, .3, 0, cav=0, emis='#ffa838'); blade(s, [.026, .031, .028, .027, .029, .031, .021, .0004], .095, .95, .0054, (0, 0), .20); 
    s.grp(.003); [s.horn(R0, [V(0, .10, 0), V(x*.06, .085, 0), V(x*.12, .12, 0), V(x*.125, .19, 0)], .011, .003, 'gold', 9, .003) for x in (-1, 1)]; [s.horn(R0, [V(0, .10, 0), V(x*.04, .105, 0), V(x*.07, .14, 0), V(x*.062, .185, 0)], .008, .002, 'gold', 8, .003) for x in (-1, 1)]; s.grp(.002); s.torus(R0, V(0, .115, 0), .027, .005, 'gold', .003, rot(90)); s.grp(.001); s.ell(R0, V(0, .115, 0), (.018, .024, .014), 'hot'); hilt(s, 'wrap', 'gold', 'gem', .185, .0155, 'ball'); return s
# ---------------------------------------------------------------- lantern, gauntlet, crystal
@reg
def handlantern():
    s = new('handlantern', 20); std(s, metal='#b88c44'); s.mat('glass', '#ffc070', None, 5, .2, 0, cav=0, emis='#ff9428'); s.mat('iron', '#3c3a40', '#54402c', 30, .5, .85, cav=.8, edge='#c8c0b0'); s.grp(.002); s.torus(R0, V(0, -.028, 0), .034, .0058, 'gold', .002, rot(90)); s.ball(R0, V(0, -.066, 0), .012, 'gold', .004); s.shell([R0], V(0, -.070, 0), V(0, -.118, 0), .012, .078, .005, 'gold', .75, 0); s.torus(R0, V(0, -.119, 0), .077, .006, 'gold'); [s.claw(R0, V(.074*sin(a), -.118, .074*cos(a)), V(sin(a), .55, cos(a)), .030, .006, 'gold', -.4) for a in np.linspace(0, TAU, 7)[:-1]]
    s.grp(.001); s.ell(R0, V(0, -.195, 0), (.046, .070, .046), 'glass', .002); s.grp(.002); [s.horn(R0, [V(.066*sin(a), -.120, .066*cos(a)), V(.074*sin(a), -.18, .074*cos(a)), V(.064*sin(a), -.262, .064*cos(a))], .0045, .0045, 'iron', 6, .002) for a in np.linspace(0, TAU, 7)[:-1]]; [s.torus(R0, V(0, y, 0), r, .0036, 'iron') for y, r in ((-.165, .071), (-.222, .069))]
    s.grp(.003); s.torus(R0, V(0, -.264, 0), .064, .007, 'gold'); s.cone(R0, V(0, -.262, 0), V(0, -.282, 0), .066, .058, 'gold', .003); s.cone(R0, V(0, -.284, 0), V(0, -.300, 0), .045, .018, 'gold', .006); s.ball(R0, V(0, -.312, 0), .012, 'gold', .003); return s
@reg
def gauntlet():   # right hand closed on a +Y handle at the origin; forearm runs to +Z(back) in engine after rotation
    s = new('gauntlet', 21); s.mat('leather', '#5a3a26', '#38241a', 14, .72, cav=.85, edge='#b08058', edgea=.4, det=[(1, 60, .0012), (6, 130, .0005)]); s.mat('steel', '#8c94a0', '#5c6470', 10, .34, .92, cav=.85, edge='#eef2f8', edgea=.6, det=[(1, 60, .0007)]); s.mat('gold', '#b08a44', None, 5, .32, .95, cav=.85, edge='#ffe8a8', edgea=.6); s.mat('gem', '#ff9a30', None, 5, .15, 0, cav=0, emis='#ff7a18'); s.mat('cloth', '#6a2c24', '#401a18', 10, .9, cav=.85, edge='#c07058', det=[(6, 160, .0006)])
    # palm sits at +X..; fingers wrap around the y axis from +x over -z to -x.  fist centre (0,0,0)
    s.grp(.006); s.ell(R0, V(.030, .0, .030), (.024, .046, .040), 'leather', .02); s.ell(R0, V(.022, .0, .058), (.030, .040, .030), 'leather', .02)
    for i in range(4):
        y = .034-.0225*i; r = .0112-.0007*abs(i-1); s.grp(.003); pts = [V(.036, y, .012), V(.034, y, -.020), V(.008, y-.001, -.034), V(-.020, y-.002, -.022), V(-.020, y-.002, .002)]; s.limb(R0, pts, [r*1.12, r*1.1, r*1.05, r, r*.9], 'leather', .006); s.grp(.0015); [s.ell(R0, q+d*.004, (.0125, .0105, .0125), 'steel', .002) for q, d in ((pts[1], V(.8, 0, -.6)), (pts[2]*.5+pts[1]*.5, V(.7, 0, -.8)), (pts[2]*.6+pts[3]*.4, V(-.1, 0, -1)))]
    s.grp(.004); s.limb(R0, [V(.012, .044, .048), V(-.012, .050, .028), V(-.026, .046, .002), V(-.018, .040, -.018)], [.0155, .0140, .0125, .0105], 'leather', .008); s.grp(.002); s.ell(R0, V(-.024, .052, .012), (.012, .008, .016), 'steel', .003)
    s.grp(.003); s.ell(R0, V(.052, .0, .028), (.012, .044, .036), 'steel', .006); s.ell(R0, V(.040, 0, .024), (.014, .06, .05), 'steel', .004, op=1); s.grp(.0015); s.torus(R0, V(.063, 0, .030), .014, .003, 'gold', .002, rot(0, 0, 90)); s.ell(R0, V(.062, 0, .030), (.004, .009, .009), 'gem')
    w = V(.020, 0, .085); e = V(.022, .0, .27); s.grp(.004); s.cone(R0, w, e-V(0, 0, .055), .029, .034, 'cloth', .01); s.grp(.003); s.torus(R0, w+V(0, 0, .004), .032, .008, 'leather', .004, rot(90)); s.shell([R0], w+V(0, 0, .012), V(.022, 0, .235), .036, .054, .0045, 'steel', .8, 0, 0, 0, 4.0); [s.torus(R0, w+V(0, 0, z), r, .0045, 'gold', .003, rot(90)) for z, r in ((.016, .037), (.148, .053))]; s.grp(.002); [s.box(R0, V(.058+.004*i, 0, .115+.04*i), (.006, .012, .012), 'gold', .003) for i in range(3)]; return s
@reg
def sleeve():   # gathered coat sleeve behind the gauntlet, z .17 -> .56
    s = new('sleeve', 23); s.mat('cloth', '#5a2020', '#2c1014', 7, .94, cav=.9, edge='#b06048', edgea=.35, det=[(6, 260, .0007), (1, 26, .0035), (1, 60, .0014)]); s.mat('trim', '#b88c44', '#6a4a20', 12, .45, .8, cav=.85, edge='#ffe0a0', edgea=.6); s.mat('leather', '#4a3020', '#2a1a12', 12, .75, cav=.85, edge='#a07850', edgea=.4); r = s.rng
    c = V(.022, 0, 0); s.grp(.012); s.cone(R0, c+V(0, 0, .19), c+V(0, 0, .56), .044, .066, 'cloth', .01)
    for i in range(5): z = .235+.072*i+r.normal(0, .010); q = .043+.0092*i; s.grp(.030); s.torus(R0, c+V(r.normal(0, .003), r.normal(0, .003), z), q, .0085, 'cloth', .030, rot(90+r.normal(0, 17), r.normal(0, 17), 0))
    for i in range(9): a = 2.4*i; z = .24+.03*i; q = .046+.018*(z-.2)/.36; d = V(sin(a), cos(a), 0); s.grp(.016); s.horn(R0, [c+d*q+V(0, 0, z-.05), c+d*(q+.004)+V(.01*cos(a), -.01*sin(a), z), c+d*q+V(.02*cos(a), -.02*sin(a), z+.06)], .0065, .003, 'cloth', 5, .016)
    s.grp(.004); s.torus(R0, c+V(0, 0, .186), .044, .0065, 'trim', .003, rot(90)); s.torus(R0, c+V(0, 0, .200), .047, .0040, 'leather', .003, rot(90)); s.grp(.003)
    s.torus(R0, c+V(0, 0, .330), .061, .0060, 'leather', .004, rot(90, 7)); s.box(R0, c+V(.064, 0, .330), (.006, .016, .014), 'trim', .003); return s
@reg
def darkcrystal():
    s = new('darkcrystal', 22); s.mat('c', '#1c1430', '#0c0818', 4, .15, .2, cav=.4, edge='#9060ff', edgea=.7, emis='#5a18c0', em_mode=1, det=[(4, 5, .012)]); s.mat('core', '#a050ff', None, 5, .2, 0, cav=0, emis='#8a30ff'); r = s.rng; s.grp(.004); s.crystal(R0, V(0, -.1, 0), V(.04, 2.1, .02), .30, 'c', .5)
    for i in range(9): a = 2.4*i; u = .16+.045*i; s.crystal(R0, V(sin(a)*u*.8, -.1, cos(a)*u*.8), V(sin(a)*u*2.1, 1.45-.13*i, cos(a)*u*2.1), .16-.010*i, 'c', .7)
    s.grp(.002); [s.crystal(R0, V(sin(a)*.27, .5+.25*k, cos(a)*.27), V(sin(a)*.36, .85+.25*k, cos(a)*.36), .05, 'core', .8) for k, a in enumerate((.4, 2.4, 4.4, 5.6))]; return s
# ---------------------------------------------------------------- townsfolk
def folk(n, seed, coat, coat2, trim, hip=.86, sh=1.36, girth=1.0):
    s = Sculpt(n, seed); biped.skeleton(s, hip=hip, sh=sh, w=.21*girth, hw=.10, arm=(.27, .26), out=.12, head=.24, neck=.06, armz=.05); p = s.pos
    s.mat('coat', coat, coat2, 3, .9, cav=.85, edge='#e0c8a0', edgea=.3, det=[(6, 110, .0016), (1, 9, .009)]); s.mat('trim', trim, None, 5, .5, .6, cav=.8, edge='#ffe8b0', edgea=.5); s.mat('leather', '#5a3a26', '#38241a', 6, .7, cav=.85, edge='#b08058', det=[(1, 26, .004)]); s.mat('skin', '#c8a080', '#a07860', 6, .6, cav=.7, edge='#f0d0b0'); s.mat('brass', '#b08a48', '#7a5c34', 6, .35, .9, cav=.85, edge='#ffe8a8', edgea=.6, det=[(1, 20, .003)]); s.mat('fire', '#ffc070', None, 5, .3, cav=0, emis='#ff9428')
    s.grp(.012); s.ell('hips', V(0, hip+.02, 0), (.17*girth, .13, .14*girth), 'coat', .06); s.ell('spine', V(0, hip+.16, .01), (.155*girth, .15, .13*girth), 'coat', .06); s.ell('chest', V(0, sh-.15, .01), (.19*girth, .17, .135*girth), 'coat', .06); s.cone('neck', V(0, sh-.03, 0), V(0, sh+.08, .01), .06, .05, 'coat', .03); m = s.mark()
    s.limb(['clav.L', 'arm.L', 'fore.L'], [V(.10, sh-.04, .0), p('arm.L'), p('fore.L'), p('hand.L')+V(0, .02, 0)], [.08, .078, .062, .070], 'coat', .04); s.limb(['thigh.L', 'shin.L'], [p('thigh.L'), p('shin.L'), p('foot.L')], [.095, .072, .060], 'leather', .04); s.grp(.006); s.cone('shin.L', p('foot.L')+V(0, .02, 0), p('foot.L')+V(0, .22, 0), .068, .082, 'leather', .02); s.ell('foot.L', p('foot.L')+V(0, -.035, .06), (.062, .048, .125), 'leather', .04); s.torus('fore.L', p('hand.L')+V(0, .02, 0), .068, .012, 'trim')
    h = p('hand.L'); s.grp(.006); s.ell('hand.L', h+V(0, -.045, .012), (.028, .048, .040), 'leather', .02); [s.limb('hand.L', [h+V(.004, -.075, z), h+V(.008, -.115, z*1.1+.01), h+V(-.006, -.145, z*1.1+.028)], [.015, .013, .010], 'leather', .01) for z in (-.022, .001, .024, .044)]; s.limb('hand.L', [h+V(-.012, -.03, .04), h+V(-.02, -.068, .07), h+V(-.02, -.10, .078)], [.015, .013, .010], 'leather', .012); s.mirror(m)
    s.grp(.01); s.shell(['hips'], V(0, hip+.10, 0), V(0, hip*.42, 0), .165*girth, .27*girth, .012, 'coat', .8, 9, .02, .10); s.torus('hips', V(0, hip+.09, 0), .175*girth, .022, 'leather'); s.box('hips', V(0, hip+.09, .18*girth), (.034, .028, .012), 'brass', .006); return s, p
def finish(s): biped.animate(s, s.pos('hips')[1], 1.1, arms='cast', wob=1.2); s.meta = {}; s.anims = {k: v for k, v in s.anims.items() if k in ('idle', 'cast', 'roar', 'walk')}; s.build(OUT, tris=9000, vox=.0095, size=1024, sigma=.05, ao=1.0); s.save(OUT)
@reg
def npc_elder():   # candle-headed keeper of the first flame
    s, p = folk('npc_elder', 31, '#4a4468', '#302c48', '#c0a050', .84, 1.34, .92); s.mat('wax', '#ecdcb8', '#d0b480', 5, .4, cav=.5, edge='#fff8e0', edgea=.4, det=[(1, 14, .008)]); s.mat('beard', '#e8e0d0', '#b8b0a0', 5, .9, cav=.8, edge='#ffffff', det=[(3, 40, .006)]); s.mat('eye', '#ffe0a0', None, 5, .3, cav=0, emis='#ffb040'); s.mat('wood', '#6b4a2c', '#3e2a19', 5, .85, cav=.8, edge='#b08a5a', det=[(3, 40, .005)]); h = p('head')
    s.grp(.012); s.cone('head', h+V(0, -.02, .0), h+V(0, .22, 0), .098, .090, 'wax', .02); s.torus('head', h+V(0, .225, 0), .078, .020, 'wax', .02); [s.cone('head', h+V(.095*sin(a), .22, .095*cos(a)), h+V(.102*sin(a), .22-l, .102*cos(a)), .016, .021, 'wax', .02) for a, l in ((.6, .10), (1.5, .16), (2.4, .07), (3.6, .18), (4.6, .11), (5.6, .15))]; m = s.mark(); s.ell('head', h+V(.036, .115, .088), (.019, .026, .018), 'eye', .004); s.horn('head', [h+V(.012, .155, .10), h+V(.038, .168, .098), h+V(.066, .150, .080)], .010, .006, 'beard', 5, .006); s.mirror(m); s.grp(.01); [s.horn('jaw', [h+V(x, .055, .085), h+V(x*1.4, -.03, .115), h+V(x*1.1, -.12-.22*(1-abs(x)*13), .085)], .019, .003, 'beard', 7, .010) for x in np.linspace(-.066, .066, 9)]
    s.grp(.004); s.cone('head', h+V(0, .22, 0), h+V(0, .265, 0), .008, .006, 'leather'); s.horn('head', [h+V(0, .255, 0), h+V(.012, .30, 0), h+V(-.004, .36, 0)], .026, .002, 'fire', 6, .01); s.grp(.01); s.shell(['chest'], V(0, 1.38, -.01), V(0, 1.12, -.01), .09, .235, .014, 'coat', .7, 7, .02, .2, 4.0); s.torus('chest', V(0, 1.375, -.01), .092, .020, 'trim')
    w = p('hand.L')+V(-.004, -.085, .03); s.grp(.006); s.horn('hand.L', [V(w[0], .03, w[2]), V(w[0]+.02, .7, w[2]), V(w[0]-.01, 1.62, w[2])], .020, .018, 'wood', 9, .006); s.horn('hand.L', [V(w[0]-.01, 1.60, w[2]), V(w[0]-.12, 1.78, w[2]), V(w[0]-.02, 1.92, w[2]+.02), V(w[0]+.10, 1.76, w[2])], .018, .010, 'wood', 9, .006); s.grp(.003); s.ell('hand.L', V(w[0]-.01, 1.72, w[2]), (.035, .048, .035), 'fire'); finish(s)
@reg
def npc_smith():   # furnace-headed smith
    s, p = folk('npc_smith', 32, '#6a4030', '#42281e', '#5a5450', .80, 1.34, 1.28); s.mat('iron', '#4a4648', '#6a4030', 14, .5, .8, cav=.85, edge='#d0c0b0', edgea=.5, det=[(1, 18, .004)]); s.mat('coal', '#ff7a20', None, 5, .4, cav=0, emis='#ff5a10'); h = p('head')
    s.grp(.012); s.cone('head', h+V(0, -.02, 0), h+V(0, .17, 0), .125, .118, 'iron', .02); s.shell(['head'], h+V(0, .30, 0), h+V(0, .17, 0), .045, .135, .014, 'iron', .8, 0); s.cone('head', h+V(0, .28, 0), h+V(0, .44, -.01), .042, .046, 'iron', .012); s.torus('head', h+V(0, .44, -.01), .046, .012, 'iron'); [s.torus('head', h+V(0, y, 0), .126, .012, 'brass') for y in (0, .165)]; s.box('head', h+V(0, .075, .115), (.075, .045, .05), 'iron', .012, .01, op=1); s.grp(.003); s.ell('head', h+V(0, .072, .06), (.080, .050, .055), 'coal'); s.grp(.002); [s.cone('head', h+V(x, .026, .122-abs(x)*.25), h+V(x, .125, .120-abs(x)*.25), .007, .007, 'iron') for x in (-.05, -.017, .017, .05)]; m = s.mark(); s.grp(.003); s.ball('head', h+V(.128, .09, 0), .022, 'brass'); s.mirror(m)
    s.grp(.01); s.box('chest', V(0, 1.12, .175), (.15, .20, .012), 'leather', .02, .01, rot(-4)); s.box('hips', V(0, .66, .235), (.17, .22, .012), 'leather', .02, .01, rot(-10)); [s.horn('chest', [V(x*.12, 1.30, .17), V(x*.14, 1.42, .02), V(x*.08, 1.28, -.16)], .016, .016, 'leather', 6, .004) for x in (-1, 1)]; w = p('hand.R')+V(.004, -.085, .03); s.grp(.005); s.cone('hand.R', w-V(0, .05, .18), w+V(0, .06, .26), .018, .016, 'leather'); s.box('hand.R', w+V(0, .075, .30), (.05, .055, .10), 'iron', .012, .01, rot(-14)); finish(s)
@reg
def npc_shop():   # paper-lantern merchant
    s, p = folk('npc_shop', 33, '#2c6058', '#1c403c', '#d0a850', .88, 1.38, .95); s.mat('paper', '#ff9060', '#e05840', 5, .7, cav=.7, edge='#ffd0a0', edgea=.5, emis='#a02c08', em_mode=4, det=[(9, 24, .010)]); s.mat('ink', '#2a1410', None, 5, .7); s.mat('sack', '#a08058', '#705838', 6, .9, cav=.85, edge='#e0c090', det=[(6, 50, .004), (1, 8, .012)]); h = p('head')
    s.grp(.008); s.ell('head', h+V(0, .12, 0), (.155, .150, .150), 'paper', .01); s.torus('head', h+V(0, -.015, 0), .062, .016, 'brass'); s.torus('head', h+V(0, .258, 0), .062, .016, 'brass'); s.horn('head', [h+V(-.05, .27, 0), h+V(0, .36, 0), h+V(.05, .27, 0)], .008, .008, 'brass', 7, .004); m = s.mark(); s.grp(.002); s.horn('head', [h+V(.030, .135, .150), h+V(.055, .165, .150), h+V(.085, .135, .132)], .008, .006, 'ink', 6, .004); s.mirror(m); s.horn('head', [h+V(-.045, .075, .142), h+V(0, .040, .150), h+V(.045, .075, .142)], .007, .007, 'ink', 7, .004)
    s.grp(.02); s.ell('chest', V(0, 1.18, -.26), (.24, .26, .19), 'sack', .06); s.ell('chest', V(.02, 1.45, -.24), (.13, .12, .11), 'sack', .06); s.grp(.006); s.torus('chest', V(.01, 1.36, -.24), .10, .016, 'leather'); [s.horn('chest', [V(x*.15, 1.30, -.12), V(x*.19, 1.40, .02), V(x*.16, 1.12, .15), V(x*.18, .98, -.10)], .020, .018, 'leather', 9, .005, rigid=False) for x in (-1, 1)]; [s.ell('chest', V(x, y, -.44), (.03, .04, .03), 'fire') for x, y in ((-.14, 1.02), (.15, 1.0), (0, .96))]; finish(s)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); a = sys.argv[1:] or list(L)
    for n in a:
        s = L[n]()
        if s is not None:
            if n.startswith('sword'): static(s, 2600 if n not in ('sword05', 'sword10') else 3400, .0026, 1024)
            elif n == 'gauntlet': static(s, 3600, .0030, 1024)
            elif n == 'sleeve': static(s, 1500, .0040, 512)
            elif n == 'handlantern': static(s, 3400, .0030, 1024)
            else: static(s, 1500, .022, 512, .8)
