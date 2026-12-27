"""실제 크기로 짓는 큰 공간(도서관/체육관/공연장/공장/식당/박물관)과 작은 날개용 방(nook).
좌표: x = 날개 길이 s, y = 띠 안의 깊이 t - t0, z = 그 층 바닥 0. 가구는 같은 부품을 여러 번 놓는 방식(pl)."""
from rooms import *
import pickle, plan, kit, slots
KJ = json.load(open(f'{WORK}/export/kit.json'))
def ceilh(H): return 2.7 + (H - 3.6) * .6
# ---------------------------------------------------------------- 반복 부품
def pcdesk():
    g = G(); g.merge(desk2(1.8, 'deskgrey', .65))
    for q in (-1, 1): g.merge(monitor(8 if q > 0 else 2, .50), T(q * .45, .12, .73)); g.merge(keyset(), T(q * .45, -.14, .73))
    return g
def bleach(w=4., n=6):
    """관람석 한 칸: 앞(-y)에서 뒤로 올라감, 단 .42 x .85"""
    g = G()
    for i in range(n):
        g.b((-w / 2, i * .85, 0), (w / 2, (i + 1) * .85, .42 * (i + 1)), 'concrete_in', 'none', 'zY' if i < n - 1 else 'z')
        for k in range(int(w / .5)): x = -w / 2 + .25 + k * .5; g.b((x - .21, i * .85 + .30, .42 * (i + 1) + .30), (x + .21, i * .85 + .72, .42 * (i + 1) + .35), 'plastic', 'pnublue' if (i + k) % 7 else 'offwhite', 'zY'); g.b((x - .21, i * .85 + .68, .42 * (i + 1) + .33), (x + .21, i * .85 + .74, .42 * (i + 1) + .66), 'plastic', 'pnublue' if (i + k) % 7 else 'offwhite', 'z')
    return g
def turnst(): g = G(); g.rb((-.12, -.75, 0), (.12, .75, .98), .03, 'metal', 'steel'); g.b((-.11, -.70, .98), (.11, .70, 1.0), 'plastic', 'black'); g.flat(-.06, -.6, .06, -.45, 1.003, d(DMISC, 3), uv=cell(9)); g.b((.12, -.02, .55), (.42, .02, .90), 'plastic', 'aqua'); return g
def newsr(): g = G(); [g.b((-.45, -.18 + k * .11, .25 + k * .28), (.45, -.16 + k * .11, .30 + k * .28), 'veneer', 'oakl') for k in range(4)]; [g.b((x, -.2, 0), (x + .03, .25, 1.45), 'veneer', 'oakl') for x in (-.48, .45)]; [g.q((-.42, -.19 + k * .11), (.42, -.19 + k * .11), .30 + k * .28, .55 + k * .28, d(DPOST), uv=cell(3 + k * 4)) for k in range(4)]; return g
def catal(): g = G(); g.b((-.30, -.28, 0), (.30, .28, 1.0), 'plastic', 'offwhite'); g.b((-.34, -.30, 1.0), (.34, .30, 1.03), 'veneer', 'oakl'); g.merge(monitor(8, .5), T(0, .05, 1.03)); g.merge(keyset(), T(0, -.18, 1.03)); return g
def aisle_sign(): g = G(); g.b((-.01, -.3, 2.24), (.01, .3, 2.44), 'plastic', 'pnublue'); return g
def crane(D=14.): g = G(); g.b((-.25, -D / 2, 0), (.25, D / 2, .55), 'metal', 'yellow'); g.b((-.6, -1.0, .55), (.6, .4, .95), 'metal', 'yellow'); g.y((0, -.3, 0), (0, -.3, -1.2), .02, 'metal', 'steel', 5); g.rb((-.12, -.42, -1.6), (.12, -.18, -1.2), .03, 'metal', 'red'); [g.b((-1.2, s_ * D / 2 - .2, -.1), (1.2, s_ * D / 2 + .2, .15), 'metal', 'yellow') for s_ in (-1, 1)]; return g
def truss(D=28., h=1.6):
    g = G(); n = max(4, int(D / 2.2)); g.y((0, -D / 2, 0), (0, D / 2, 0), .055, 'metal', 'offwhite', 6, None, False); g.y((0, -D / 2, h), (0, D / 2, h), .055, 'metal', 'offwhite', 6, None, False)
    for k in range(n): a, b = -D / 2 + D * k / n, -D / 2 + D * (k + 1) / n; g.y((0, a, 0 if k % 2 else h), (0, b, h if k % 2 else 0), .035, 'metal', 'offwhite', 5, None, False)
    return g
def highbay(): g = G(); g.y((0, 0, .25), (0, 0, 1.0), .012, 'metal', 'frame', 4, None, False); g.lathe([(.24, 0), (.20, .12), (.08, .25), (0, .26)], 'metal', 'silver', 14); g.lathe([(0, .012), (.23, .012)], 'plastic', 'lampw', 14, f=2); return g
def pendant(): g = G(); g.b((-.6, -.10, 0), (.6, .10, .06), 'metal', 'white', 'z'); g.b((-.58, -.08, -.002), (.58, .08, .004), 'plastic', 'lampw', 'xXyYZ', f=2); [g.y((x, 0, .06), (x, 0, .9), .004, 'metal', 'frame', 3, None, False) for x in (-.5, .5)]; return g
def press():
    """만능 시험기"""
    g = G(); g.b((-.9, -.6, 0), (.9, .6, .7), 'metal', 'bluegrey'); [g.y((x, 0, .7), (x, 0, 4.2), .11, 'metal', 'steel', 12) for x in (-.7, .7)]; g.b((-.95, -.35, 4.2), (.95, .35, 4.8), 'metal', 'bluegrey'); g.b((-.9, -.3, 2.6), (.9, .3, 3.05), 'metal', 'pipe_y'); g.y((0, 0, 2.6), (0, 0, 2.1), .13, 'metal', 'steel', 14); g.y((0, 0, .7), (0, 0, 1.1), .16, 'metal', 'steel', 14); g.b((-.18, -.18, 1.1), (.18, .18, 2.1), 'concrete_in'); return g
def carr():
    """예인 전차"""
    g = G(); [g.b((x, -4.6, 0), (x + .25, 4.6, .45), 'metal', 'offwhite') for x in (-2.4, 2.15)]; [g.b((-2.4, y, .05), (2.4, y + .2, .35), 'metal', 'offwhite') for y in (-4.6, -2.0, 1.8, 4.4)]; g.b((-2.3, -1.9, .45), (-.2, 1.9, .50), 'metal', 'frame'); g.b((-2.2, -1.2, .5), (-1.4, 1.2, 1.5), 'metal', 'putty'); g.q((-1.39, 1.0), (-1.39, -1.0), .9, 1.45, d(DAPP), uv=(0, .5, .5, 1)); [g.y((x, y, .45), (x, y, 1.45), .02, 'metal', 'yellow', 5, None, False) for x in (-2.35, -.2) for y in (-1.9, 0, 1.9)]; [g.y((x, -1.9, 1.45), (x, 1.9, 1.45), .02, 'metal', 'yellow', 5, None, False) for x in (-2.35, -.2)]; g.y((1.2, 0, .4), (1.2, 0, -1.0), .05, 'metal', 'steel', 8); return g
def hull(L=5.):
    """모형선"""
    def f(u, v): a = (u - .5) * 2; w = .42 * (1 - abs(a) ** 3.2); t = (v - .5) * PI; return (a * L / 2 * (1 + .06 * math.cos(t)), w * math.sin(t), .34 - .34 * math.cos(t) ** .6 * (1 - .5 * abs(a) ** 6))
    g = G(); g.surf(f, 18, 10, 'plastic', 'red'); g.surf(lambda u, v: ((u - .5) * L * 1.0, .42 * (1 - abs((u - .5) * 2) ** 3.2) * (v - .5) * 2, .34), 18, 2, 'plastic', 'oakl'); return g
def drum(p='pipe_b'): g = G(); g.lathe([(0, 0), (.29, 0), (.29, .28), (.30, .29), (.29, .30), (.29, .58), (.30, .59), (.29, .60), (.29, .88), (.27, .88), (.27, .86), (0, .86)], 'metal', p, 16); return g
def pallet(seed=0): g = G(); r = random.Random(seed); [g.b((-.6, y, .10), (.6, y + .12, .13), 'plywood') for y in np.arange(-.5, .5, .17)]; [g.b((x, -.5, 0), (x + .1, .5, .10), 'plywood') for x in (-.6, -.05, .5)]; [g.b((x * .55 - .27, y * .5 - .24, .13 + z * .4), (x * .55 + .27, y * .5 + .24, .13 + z * .4 + .39), 'plywood', r.choice(('wood', 'beige', 'warm'))) for x in (-.5, .5) for y in (-.5, .5) for z in range(r.randint(1, 3))]; return g
def panelbd(k=0): g = G(); g.b((-.6, -.02, .0), (.6, .02, 2.1), 'metal', 'offwhite'); [g.q((s_ * -.55, s_ * -.021), (s_ * .55, s_ * -.021), .55, 2.0, d(DPAINT if k < 16 else DPOST), uv=cell((k + (s_ < 0) * 5) % 16)) for s_ in (1, -1)]; [g.b((x, -.25, 0), (x + .04, .25, .03), 'metal', 'frame') for x in (-.5, .46)]; return g
def frame(k=0): g = G(); g.b((-.55, -.04, 1.05), (.55, 0, 1.95), 'veneer_dark', 'none', 'Y'); g.q((-.50, -.041), (.50, -.041), 1.10, 1.90, d(DPAINT), uv=cell(k % 16)); return g
def stele(): g = G(); g.b((-.55, -.35, 0), (.55, .35, .25), 'concrete_in', 'grey'); g.rb((-.38, -.14, .25), (.38, .14, 1.9), .05, 'marble', 'grey'); return g
def bigjar(): g = G(); g.b((-.45, -.45, 0), (.45, .45, .45), 'plastic', 'char'); g.lathe([(.15, 0), (.20, .02), (.36, .35), (.38, .55), (.26, .82), (.20, .88), (.24, .95), (.22, .95), (.17, .88), (0, .86)], 'concrete_in', 'rust', 26, (0, 0, .45)); return g
def pcar(kind, p):
    """주차장 안의 차: 야외 차를 실내 재질 규칙(표시 1, 그림 없는 번호판)으로"""
    import outprop as o; P, D = o.CARP, o.d; o.CARP, o.d = p, lambda *a, **k: c('plastic', 'offwhite')
    try: g = o.car(kind, 1)
    finally: o.CARP, o.d = P, D
    for q in g.C: q[:, 1] = 1 / 255.
    return g
PR = dict(stack0=lambda: libstack(3.6, 0), stack1=lambda: libstack(3.6, 1), stack2=lambda: libstack(3.6, 2), rtp=lambda: readtable(3.2, True), rtl=lambda: readtable(3.2, False, True), chw=lambda: chair_w(), cho=lambda: chair_o('seatgrey', False), chs=lambda: chair_s(), pc=pcdesk, sofa3=lambda: sofa(3, 'orange', 'fabric'), sofa2=lambda: sofa(2, 'seatblue', 'fabric'), sofa1=lambda: sofa(1, 'seatgrey', 'fabric'), tbl=lambda: table(1.1, .6, .42, 'veneer', 'oakl'), trd=lambda: tround(.42), pl0=lambda: plant(0), pl1=lambda: plant(1), pl2=lambda: plant(2), cnt=lambda: counter(3.0, 'wood', 'marble', 1.05), cntw=lambda: counter(2.4, 'white', 'marble', .95, True), cafe=cafeset, vend0=lambda: vending(0), vend1=lambda: vending(1), bin=bin2, puri=purifier, turn=turnst, news=newsr, cata=catal, asign=aisle_sign, shelf=lambda: shelf_b(.9, 2.1, .32, 6, 31), bl=bleach, seat=audseat, vit0=lambda: vitrine(1.8, 2.1, 0), vit1=lambda: vitrine(1.8, 2.1, 1), vit2=lambda: vitrine(1.8, 2.1, 2), jar=bigjar, stele=stele, fr0=lambda: frame(0), fr1=lambda: frame(1), fr2=lambda: frame(2), fr3=lambda: frame(4), fr4=lambda: frame(6), pb0=lambda: panelbd(0), pb1=lambda: panelbd(17), bench=lambda: bench(1.6), benchb=lambda: bench(1.8, True), gond0=lambda: gondola(1.8, 1), gond1=lambda: gondola(1.8, 5), show0=lambda: showcase(2.4, 0), show1=lambda: showcase(2.4, 2), wb0=lambda: workbench(2.0, 1), wb1=lambda: workbench(2.0, 2), lath=lathe_m, lath2=lambda: lathe_m('bluegrey'), cnc=cnc, drill=drillp, rs0=lambda: rackshelf(1.8, 2., .55, 7), rs1=lambda: rackshelf(1.8, 2., .55, 8), gasg=gascyl, gasb=lambda: gascyl('bluegrey'), pump=pump, pumpg=lambda: pump('pipe_g'), tnk=lambda: tankv(.7, 2.6), tnk2=lambda: tankv(.6, 2.2, 'pipe_b'), pan=lambda: panelb(.8, 2., 3), drm=drum, drm2=lambda: drum('yellow'), pal0=lambda: pallet(1), pal1=lambda: pallet(4), press=press, hbay=highbay, pend=pendant, hoop=hoop, ball=ball, tv=lambda: tv(1.4, 3), mstand=mstand, piano=piano, lock=lambda: lockers(4, 'bluegrey'), ext=exting, clk=clock,
    car0=lambda: pcar('sedan', 'white'), car1=lambda: pcar('suv', 'char'), car2=lambda: pcar('mini', 'silver'), car3=lambda: pcar('sedan', 'navy'), car4=lambda: pcar('suv', 'offwhite'), car5=lambda: pcar('sedan', 'dgrey'))
@lru_cache(None)
def pbox(nm): a = PR[nm]().arrays()['pos']; q = a[(a[:, 2] < 1.6)]; q = q if len(q) else a; return (*q.min(0)[:2], *q.max(0)[:2], a[:, 2].max())
class Hall(Room):
    """b: 건물, wi: 날개, band: 띠 번호. k0: 이 방이 놓이는 층, nf: 천장까지 층수"""
    def __init__(s, b, wi, band, k, nf=1, dens=9.):
        w = b.wings[wi]; x = w.bands[band]; s.b, s.w, s.wi, s.band, s.k = b, w, wi, band, k; L, D = w.L, x[2] - x[1]; s.t0 = x[1]; Hc = ceilh(b.H) + (nf - 1) * b.H; Room.__init__(s, L, D, H=Hc); s.dens = dens; s.nf = nf; s.pl = []; s.hf = []; s.zs = 2; s.nm = 40; s.vis = 1; s.bk = G(); s.hs = True
        s.fac = [x[1] < .01, abs(x[2] - w.W) < .01, True, True]; s.x0, s.x1, s.y0, s.y1 = .30, L - .30, .30 if s.fac[0] else .0, D - (.30 if s.fac[1] else 0.); s.win = []; s.wch = {}
        for f in b.fb:                                        # 창 구멍: (면, a0, a1, z0, z1)
            if f['w'] != wi or f['band'] != band: continue
            for q in range(nf):
                kd = f.get('kd', {}).get(k + q)
                if kd is None: continue
                J = KJ[kit.inner(slots.modname(b, f, k + q, kd))]; e = f['w_'] / J['bw']; rev = f['side'] in (1, 2)
                for h in J['holes']:
                    a0, a1 = f['a'] + h[0] * e, f['a'] + h[1] * e
                    if rev: a0, a1 = f['c'] - h[1] * e, f['c'] - h[0] * e
                    z0, z1 = q * b.H + h[2] * b.H / 3.6, q * b.H + h[3] * b.H / 3.6; off = s.t0 if f['side'] > 1 else 0; s.win.append((f['side'], a0 - off, a1 - off, max(z0, 0), min(z1, Hc)))
        s.gates = [(sd, a - (s.t0 if sd > 1 else 0), c - (s.t0 if sd > 1 else 0)) for sd, a, c in w.gate if sd > 1 or s.fac[sd]]
    def pt(s, side, a, off=0.):
        """벽 위의 점(안쪽으로 off)"""
        return (a, s.y0 + off) if side == 0 else (a, s.y1 - off) if side == 1 else (s.x0 + off, a) if side == 2 else (s.x1 - off, a)
    def box(s, floor=('vinyl', 'f_corr'), wl='wall', wall='f_wall', ceil='ceiling', cp='none', cd=5., wd=8., hole=(), fz=0.):
        L, B, H = s.x1 - s.x0, s.y1 - s.y0, s.H; hl = [(a - s.x0, c_ - s.x0, b - s.y0, e - s.y0) for a, b, c_, e in hole]; s.rect((s.x0, s.y0, fz), (L, 0, 0), (0, B, 0), *floor, uo=s.x0, vo=s.y0, hole=hl)
        if ceil: s.rect((s.x0, s.y1, H), (L, 0, 0), (0, -B, 0), ceil, cp, dens=cd, uo=s.x0, vo=-s.y1)
        for sd in range(4):                                   # 벽 차트: u = a 방향, v = z
            h = [(a - (s.x0 if sd < 2 else s.y0), c_ - (s.x0 if sd < 2 else s.y0), z0, z1) for q, a, c_, z0, z1 in s.win if q == sd]; W = L if sd < 2 else B; o = [(s.x0, s.y0, 0), (s.x0, s.y1, 0), (s.x0, s.y0, 0), (s.x1, s.y0, 0)][sd]; u = (W, 0, 0) if sd < 2 else (0, W, 0); s.wch[sd] = s.rect(o, u, (0, 0, H), wl, wall, dens=wd, hole=h, mb=s.bk)
        return s
    def P(s, nm, x, y, a=0, z=0., blk=True, sc=1.):
        s.pl.append((nm, float(x), float(y), float(a), float(z), float(sc)))
        if blk and z < 1.2:
            b = pbox(nm); q = xf(T(x, y) @ Rz(np.radians(a)) @ S(sc), np.array([(b[0], b[1], 0), (b[2], b[1], 0), (b[2], b[3], 0), (b[0], b[3], 0)])); s.blk.append((*q.min(0)[:2], *q.max(0)[:2]))
    def lamps2(s, nx, ny, w=1.2, h=.3, z=None):
        for i in range(nx):
            for j in range(ny): s.lamp(s.x0 + (s.x1 - s.x0) * (i + .5) / nx, s.y0 + (s.y1 - s.y0) * (j + .5) / ny, w, h, z)
    def cols(s, nx, ny, r=.32, sq=True, z1=None, skip=()):
        s.cxy = []
        for i in range(1, nx):
            for j in range(1, ny):
                if (i, j) in skip: continue
                x, y = s.x0 + (s.x1 - s.x0) * i / nx, s.y0 + (s.y1 - s.y0) * j / ny; s.cxy.append((x, y)); m = 6; Z = z1 or s.H
                def f(g):
                    for k in range(m): g.b((x - r, y - r, Z * k / m), (x + r, y + r, Z * (k + 1) / m), 'wall', 'f_wall', 'zZ')
                    g.b((x - r - .01, y - r - .01, 0), (x + r + .01, y + r + .01, .10), 'plastic', 'f_base', 'zZ')
                s.g(f, True)
    def free(s, x, y, r=.5): return all(abs(x - a) > r or abs(y - b) > r for a, b in getattr(s, 'cxy', []))
def isgate(s, side, a, m=2.2): return any(sd == side and g0 - m < a < g1 + m for sd, g0, g1 in s.gates)
# ---------------------------------------------------------------- 도서관
def lib(b, wi, band, k, var, seed=0):
    s = Hall(b, wi, band, k); L, D = s.W, s.D; s.box(('vinyl', 'f_corr') if var == 'lobby' else ('carpet', 'none') if var == 'stack' else ('laminate', 'none')); nx, ny = max(2, round(L / 7.6)), max(1, round(D / 7.6)); s.cols(nx, ny); s.lamps2(int(L / 2.6), int(D / 2.6), 1.2, .3); s.nm = 40; r = random.Random(seed + k); X0, X1, Y0, Y1 = s.x0, s.x1, s.y0, s.y1
    if var == 'stack':
        yl, yh = Y0 + 3.4, Y1 - 2.4; n = max(1, int((yh - yl + 1.4) / 5.0)); xs = np.arange(X0 + 3.2, X1 - 3.0, 1.55)
        for j in range(n):
            y = yl + 1.8 + j * 5.0
            for i, x in enumerate(xs):
                if s.free(x, y, .62) or True: 
                    if all(not (abs(x - a) < .62 and abs(y - q) < 2.15) for a, q in s.cxy): s.P(f'stack{(i * 7 + j * 3) % 3}', x, y); s.P('asign', x, y - 1.82, 0, 0, False) if i % 2 == 0 else None
        for x in np.arange(X0 + 2.6, X1 - 2, 4.6):
            if not isgate(s, 0, x): s.P('rtl', x, Y0 + 1.25); [s.P('chw', x - 1.2 + q * .8, Y0 + 1.25 + e * .82, 0 if e < 0 else 180, 0, False) for q in range(4) for e in (-1, 1)]
        for y in np.arange(Y0 + 4.5, Y1 - 3, 5.2): [s.P('sofa1', X0 + .8, y, 90), s.P('cata', X1 - 1.0, y, -90)]
    elif var == 'read':
        ys = np.arange(Y0 + 1.5, Y1 - 1.6, 2.75)
        for j, y in enumerate(ys):
            for i, x in enumerate(np.arange(X0 + 2.6, X1 - 2.0, 4.3)):
                if any(abs(x - a) < 2.0 and abs(y - q) < .95 for a, q in s.cxy): y2 = y
                if any(abs(x - a) < 1.95 and abs(y - q) < .5 for a, q in s.cxy) or (isgate(s, 0, x, 1.5) and j == 0) or (isgate(s, 1, x, 1.5) and j == len(ys) - 1): continue
                p = 'rtp' if (j % 4 < 2) else 'rtl'; s.P(p, x, y); [s.P('chw', x - 1.2 + q * .8 + r.uniform(-.06, .06), y + e * (.82 + r.uniform(0, .10)), (0 if e < 0 else 180) + r.uniform(-12, 12), 0, False) for q in range(4) for e in (-1, 1)]
        for y in np.arange(Y0 + 3, Y1 - 2, 4.): s.P('pl1' if int(y) % 2 else 'pl0', X0 + .6, y)
    else:
        cx = L * .5; s.P('cnt', cx, Y1 - 3.2, 0); s.P('cnt', cx + 3.0, Y1 - 3.2, 0); s.P('cnt', cx - 3.0, Y1 - 3.2, 0); [s.P('cho', cx - 3 + q * 2, Y1 - 2.4, 180, 0, False) for q in range(4)]; [s.P('turn', cx - 2.0 + q * .85, D * .42, 0) for q in range(5)] if D > 20 else None
        for x in np.arange(X0 + 3, cx - 5, 2.0):
            for y in np.arange(Y0 + 2.2, Y1 - 5, 2.1):
                if s.free(x, y, 1.3): s.P('pc', x, y); [s.P('chs', x + q * .45, y - .70, r.uniform(-15, 15), 0, False) for q in (-1, 1)]
        for x in np.arange(cx + 5.5, X1 - 3, 5.2):
            for y in np.arange(Y0 + 3.0, Y1 - 5.5, 5.0):
                if not s.free(x, y, 2.0): continue
                s.P('sofa3', x, y + 1.35); s.P('sofa2', x, y - 1.35, 180); s.P('tbl', x, y); s.P('pl2', x + 2.0, y + 1.3)
        for x in np.arange(cx + 6, X1 - 1.5, 1.2): s.P('news', x, Y1 - .5) if s.fac[1] else s.P('news', x, Y1 - 3.0)
        [s.P('cata', X0 + 1.2 + q * .9, Y1 - 3.4, 0) for q in range(4)]; [s.P('pb0' if q % 2 else 'pb1', cx - 4 + q * 1.6, D * .22, 0) for q in range(5)] if D > 15 else None
    s.name = '자료실' if var == 'stack' else '열람실' if var == 'read' else '로비'; return s
def cafet(b, wi, band, k, seed=0):
    s = Hall(b, wi, band, k); s.box(('tile_floor', 'offwhite')); L, D = s.W, s.D; s.cols(max(2, round(L / 7.6)), 2 if D > 11 else 1); s.lamps2(int(L / 2.8), int(D / 2.8), .6, .6); r = random.Random(seed); lo = s.fac[0]; yr = s.y0 if not lo else s.y1; sg = 1 if not lo else -1      # yr: 방(주방) 쪽
    ys = np.arange(3.6, D - 1.2, 2.3)
    for x in np.arange(s.x0 + 1.6, s.x1 - 1.2, 2.05):
        for q in ys:
            y = yr + sg * q
            if s.free(x, y, 1.0) and not (isgate(s, 2, y) and x < s.x0 + 3) and not (isgate(s, 3, y) and x > s.x1 - 3): s.P('cafe', x, y)
    for i, x in enumerate(np.arange(L * .30, L * .72, 3.05)): s.P('cnt', x, yr + sg * 1.7, 0 if sg > 0 else 180); s.P('cntw', x, yr + sg * .45, 0) if False else None
    s.P('vend0', s.x0 + 1.0, yr + sg * .55, 180 if sg > 0 else 0); s.P('vend1', s.x0 + 2.2, yr + sg * .55, 180 if sg > 0 else 0); s.P('puri', s.x0 + 3.1, yr + sg * .35, 180 if sg > 0 else 0); s.P('puri', s.x0 + 3.5, yr + sg * .35, 180 if sg > 0 else 0); s.P('bin', s.x1 - 1.0, yr + sg * .6, 180 if sg > 0 else 0); [s.P('pl1', x, yr + sg * (D - .8), 0) for x in (s.x0 + .7, s.x1 - .7)]; s.P('tv', s.x0 + .02, D / 2, 90, .4, False); s.name = '식당'; s.nm = 41; return s
def shopb(b, wi, band, k):
    s = Hall(b, wi, band, k); s.box(('tile_floor', 'offwhite')); L, D = s.W, s.D; s.lamps2(int(L / 2.4), int(D / 2.4), 1.2, .3); ys = np.arange(3.2, D - 2.0, 2.0)
    for j, y in enumerate(ys): [s.P(f'gond{(i + j) % 2}', x, y) for i, x in enumerate(np.arange(3.0, L - 3.4, 1.85))]
    [s.P(f'show{i % 2}', x, s.y1 - .40) for i, x in enumerate(np.arange(1.7, L - 1.5, 2.45))]; s.P('cntw', L - 2.2, 2.6, 90); s.P('cntw', L - 2.2, 5.1, 90); s.P('cafe', 1.4, 1.6) if False else None; s.name = '편의점'; s.nm = 33; return s
def museum(b, wi, band, k, seed=0):
    s = Hall(b, wi, band, k); s.box(('laminate', 'none'), wall='beige' if seed else 'f_wall', ceil='plastic', cp='offwhite'); L, D = s.W, s.D; r = random.Random(seed); s.lamps2(int(L / 2.2), 3, .3, .3); s.nm = 42; s.name = '전시실'
    for i, x in enumerate(np.arange(2.8, L - 2.2, 3.6)): s.P(('vit0', 'vit1', 'vit2')[(i + seed) % 3], x, D * .36); s.P(('vit1', 'vit2', 'vit0')[(i + seed) % 3], x, D * .66) if D > 9.5 else None
    for i, x in enumerate(np.arange(1.8, L - 1.4, 1.9)): s.P(f'fr{(i + seed) % 5}', x, s.y1 - .0, 0, 0, False) if not isgate(s, 1, x, 1.) else None
    s.P('jar', 1.2, D * .5); s.P('stele', L - 1.2, D * .5, 90); s.P('jar', L - 1.3, 1.3); s.P('benchb', L * .5, D * .5) if D > 9.5 else None; return s
# ---------------------------------------------------------------- 큰 홀
def stripes(s, R, z=.004, p='yellow', w=.05):
    """바닥 선. R: (x0,y0,x1,y1) 사각 테두리 또는 원 (cx,cy,r)"""
    for q in R:
        def f(g):
            if len(q) == 3:
                t = np.linspace(0, 2 * PI, 49)
                for a, b in zip(t[:-1], t[1:]): P = [(q[0] + (q[2] + e) * math.cos(c_), q[1] + (q[2] + e) * math.sin(c_), z) for c_, e in ((a, 0), (a, w), (b, w), (b, 0))]; g.quads(np.array([P]), c('plastic', p))
            else:
                x0, y0, x1, y1 = q
                for a in ((x0, y0, x1, y0 + w), (x0, y1 - w, x1, y1), (x0, y0, x0 + w, y1), (x1 - w, y0, x1, y1)):
                    n = max(1, int(max(a[2] - a[0], a[3] - a[1]) / 3)); hx = a[2] - a[0] > a[3] - a[1]
                    for i in range(n): b = (a[0] + (a[2] - a[0]) * i / n, a[1], a[0] + (a[2] - a[0]) * (i + 1) / n, a[3]) if hx else (a[0], a[1] + (a[3] - a[1]) * i / n, a[2], a[1] + (a[3] - a[1]) * (i + 1) / n); g.flat(*b, z, c('plastic', p))
        s.g(f)
def arena(b, wi, band, k, nf):
    s = Hall(b, wi, band, k, nf, 7.); s.box(('gymwood', 'none'), wl='wall', ceil='corrugated_in' if False else 'metal', cp='offwhite', cd=3., wd=5.); L, D, H = s.W, s.D, s.H; s.nm = 43; s.name = '체육관'; cx, cy = L / 2, D / 2; stripes(s, [(cx - 14, cy - 7.5, cx + 14, cy + 7.5), (cx, cy, 1.8)], p='white'); stripes(s, [(cx - .025, cy - 7.5, cx + .025, cy + 7.5)], p='white', w=.025)
    for q in (-1, 1): stripes(s, [(min(cx + q * 14, cx + q * 8.2), cy - 2.45, max(cx + q * 14, cx + q * 8.2), cy + 2.45), (cx + q * 8.2, cy, 1.8)], p='white'); s.P('hoop', cx + q * 12.8, cy, -90 * q, 0, False); s.g(lambda g: (g.b((cx + q * 14.6 - .5, cy - .8, 0), (cx + q * 14.6 + .5, cy + .8, .5), 'metal', 'pnublue'), g.pipe([(cx + q * 14.6, cy, .4), (cx + q * 13.9, cy, 2.9), (cx + q * 12.9, cy, 3.4)], .09, 'metal', 'pnublue', 8)), True)
    stripes(s, [(cx - 9, cy - 4.5, cx + 9, cy + 4.5)], p='yellow'); stripes(s, [(cx - 6.7, cy - 3.05, cx + 6.7, cy + 3.05)], p='green')
    for q in (-1, 1):
        for x in np.arange(cx - 24, cx + 24.1, 4.0): s.P('bl', x, cy + q * 9.0, 0 if q > 0 else 180, 0, False); 
        s.blk.append((cx - 26, cy + 9.0, cx + 26, cy + 14.1) if q > 0 else (cx - 26, cy - 14.1, cx + 26, cy - 9.0)); s.hf.append((cx - 26, cy + q * 9.0, cx + 26, cy + q * 14.1, 'st', 6, .42))
    for x in np.arange(4., L - 2, 6.): s.g(lambda g: g.merge(truss(D - .6, 1.5), T(x, D / 2, H - 1.7)))
    for i in range(8):
        for j in range(4): x, y = L * (i + .5) / 8, D * (j + .5) / 4; s.P('hbay', x, y, 0, H - 2.4, False); s.lamps.append((x - .25, y - .25, x + .25, y + .25, H - 2.42))
    s.lpow = 3.2; s.g(lambda g: (g.b((s.x0, cy - 5, 0), (s.x0 + 4.2, cy + 5, .9), 'veneer_dark', 'none'), g.surf(lambda u, v: (s.x0 + .4 + .08 * math.sin(u * 60), cy - 5 + 10 * u, .9 + 5.6 * v), 60, 3, 'fabric', 'maroon', .01)), True); s.g(lambda g: (g.b((s.x1 - .5, cy - 2.4, 5.6), (s.x1 - .2, cy + 2.4, 7.6), 'plastic', 'black'), g.q((s.x1 - .51, cy + 2.2), (s.x1 - .51, cy - 2.2), 5.8, 7.4, d(DAPP, 3), uv=(.25, .75, .5, 1)))); [s.P('ball', cx + x, cy + y, 0, 0, False) for x, y in ((1.2, 3.1), (-7, 2), (9.4, -1.2))]; return s
def gym2(b, wi, band, k, nf):
    s = Hall(b, wi, band, k, nf, 8.); s.box(('gymwood', 'none'), ceil='metal', cp='offwhite', cd=3., wd=5.); L, D, H = s.W, s.D, s.H; s.nm = 43; s.name = '체육관'; [stripes(s, [(x - 3.05, D / 2 - 6.0, x + 3.05, D / 2 + 6.0)] if D > 13 else [(x - 3.05, 1., x + 3.05, D - 1.)], p='green') for x in (7., 15.5, 24., 32.5)]
    for x in (7., 15.5, 24., 32.5): s.g(lambda g: ([g.y((x + q * 3.05, D / 2, 0), (x + q * 3.05, D / 2, 1.55), .02, 'metal', 'char', 6) for q in (-1, 1)], [g.b((x - 3.05, D / 2 - .003, z), (x + 3.05, D / 2 + .003, z + .012), 'fabric', 'char') for z in np.arange(.8, 1.5, .06)], g.b((x - 3.05, D / 2 - .006, 1.50), (x + 3.05, D / 2 + .006, 1.55), 'fabric', 'white')))
    for x in np.arange(3., L, 5.): s.g(lambda g: g.merge(truss(D - .6, .9), T(x, D / 2, H - 1.1)))
    for i in range(7):
        for j in range(2): x, y = L * (i + .5) / 7, D * (j + .5) / 2; s.P('hbay', x, y, 0, H - 1.7, False); s.lamps.append((x - .25, y - .25, x + .25, y + .25, H - 1.72))
    s.lpow = 1.9; [s.P('benchb', x, s.y0 + .5 if s.fac[0] else s.y1 - .5, 180 if s.fac[0] else 0) for x in np.arange(4, L - 3, 6.)]; return s
def audit(b, wi, band, k, nf):
    """강당: 무대는 x 큰 쪽, 객석은 뒤로 갈수록 높아짐"""
    s = Hall(b, wi, band, k, nf, 8.); s.box(('carpet', 'maroon'), wl='veneer', wall='walnut', ceil='wall', cp='offwhite', cd=4., wd=6.); L, D, H = s.W, s.D, s.H; s.nm = 44; s.name = '공연장'; xs = L - 10.5; s.stage = xs
    ya, yb = (s.y0, s.y1 - 1.75) if not s.fac[1] else (s.y0 + 1.75, s.y1) if not s.fac[0] else (s.y0, s.y1)      # 분장실 쪽 벽을 따라 바닥 높이 통로
    s.g(lambda g: (g.b((xs, ya, 0), (s.x1, yb, .95), 'gymwood', 'none', 'zXyY'), [g.flat(xs + i * 2.05, ya + j * 3.1, xs + i * 2.05 + 2.05, min(yb, ya + j * 3.1 + 3.1), .952, c('gymwood')) for i in range(5) for j in range(5)])); s.hf.append((xs, ya, s.x1, yb, .95)); [s.g(lambda g: [g.b((xs - .30 * (3 - i), y - .7, 0), (xs - .30 * (2 - i), y + .7, .32 * (i + 1)), 'gymwood') for i in range(3)]) for y in (ya + 3.2, yb - 3.2)]; s.hf += [(xs - .9, y - .7, xs, y + .7, 'r', 0., .95) for y in (ya + 3.2, yb - 3.2)]          # 무대 계단은 옆막 안쪽으로
    s.g(lambda g: (g.surf(lambda u, v: (s.x1 - .8 + .12 * math.sin(u * 110), ya + .2 + (yb - ya - .4) * u, .95 + (H - 2.2) * v), 90, 3, 'carpet', 'maroon', .01), [g.surf(lambda u, v, y=y, q=q: (xs + .5 + .10 * math.sin(u * 40), y + q * 2.2 * u, .95 + (H - 1.9) * v), 26, 3, 'carpet', 'red', .01) for y, q in ((ya + .1, 1), (yb - .1, -1))], g.surf(lambda u, v: (xs + .4 + .10 * math.sin(u * 90), ya + (yb - ya) * u, H - 1.4 + 1.4 * v), 80, 2, 'carpet', 'red', .01)))
    n = 0; nr = int((xs - 6.5) / .98); r0 = xs - 3.2
    for i in range(nr):
        x = r0 - i * .98; z = max(0, i - 3) * .11
        if z > 0: s.g(lambda g: [g.b((x - .55, ya + (yb - ya) * q / 6, z - .11), (x + .43, ya + (yb - ya) * (q + 1) / 6, z), 'carpet', 'maroon', 'zXyY') for q in range(6)]); 
        for y in np.arange(ya + 1.75, yb - 1.6, .56):
            if abs(y - (ya + yb) / 2) < .75: continue
            s.P('seat', x, y, 90 + 180, z, False)
    zt = max(0, nr - 4) * .11; xe = r0 - (nr - 1) * .98 - .55; s.hf.append((xe, ya, r0 - 3 * .98 - .5, yb, 'r', zt, 0.)); s.g(lambda g: [g.b((s.x0, ya + (yb - ya) * q / 6, zt - .11), (xe, ya + (yb - ya) * (q + 1) / 6, zt), 'carpet', 'maroon', 'zyY') for q in range(6)]); s.hf.append((s.x0, ya, xe, yb, zt)); ye, qy = (yb, 1) if yb < s.y1 - .1 else (ya, -1)
    if ya > s.y0 + .1 or yb < s.y1 - .1:                      # 통로 쪽 옆벽과 난간
        s.g(lambda g: [g.b((xs + (s.x1 - xs) * q / 5, min(ye, ye - qy * .03), 0), (xs + (s.x1 - xs) * (q + 1) / 5, max(ye, ye - qy * .03), .94), 'veneer_dark', 'walnut', 'zZxX' + ('y' if qy > 0 else 'Y')) for q in range(5)])          # 무대 옆면
        s.g(lambda g: [g.b((x0, min(ye, ye + qy * .06), 0), (x1, max(ye, ye + qy * .06), z0 + 1.0), 'veneer', 'walnut') for x0, x1, z0 in [(s.x0, xe, zt)] + [(r0 - i * .98 - .55, r0 - i * .98 + .43, max(0, i - 3) * .11) for i in range(4, nr)]])
        yl = s.y1 - .12 if qy > 0 else s.y0 + .12          # 통로 벽등
        for x in np.arange(s.x0 + 2.2, s.x1 - 1, 4.2): s.lamp(x, yl, .6, .06, 2.72); s.g(lambda g: g.b((x - .36, yl - .07, 2.72), (x + .36, yl + .12 * qy if qy > 0 else yl + .07, 2.77) if qy > 0 else (x + .36, yl + .07, 2.77), 'metal', 'steel'))
    xb = r0 - (nr - 1) * .98 - .6
    for y0, y1 in ((ya + 1.5, (ya + yb) / 2 - .7), ((ya + yb) / 2 + .7, yb - 1.35)): s.blk.append((xb, y0, r0 + .35, y1))
    s.lamps2(8, 4, .5, .5); s.lpow = 1.5; s.P('piano', xs + 4, yb - 2.6, 20, .95); [s.P('mstand', xs + 3 + q * 1.2, D / 2 + (q % 2) * 1.2 - .6, 90, .95, False) for q in range(4)]; g = G(); g.merge(lectern()); s.P('chs', xs + 5.5, D / 2, 90, .95, False); return s
def factory(b, wi, band, k, nf, seed=0):
    s = Hall(b, wi, band, k, nf, 8.); s.box(('concrete_in', 'cool'), wl='wall', ceil='metal', cp='offwhite', cd=3., wd=5.); L, D, H = s.W, s.D, s.H; s.nm = 45; s.name = '실습공장'; r = random.Random(seed); a0, a1 = (2.4, D - 3.0) if s.fac[0] else (3.0, D - 2.4); yc = (a0 + a1) / 2; stripes(s, [(1.5, yc - 1.4, L - 1.5, yc + 1.4)], w=.10)
    pool = (['lath', 'cnc', 'wb0', 'lath2', 'drill', 'wb1', 'cnc', 'lath'], ['press', 'wb0', 'pan', 'wb1', 'press', 'pal0'])[seed % 2]
    for q, y in ((0, (s.y0 + yc - 1.4) / 2 + .2), (1, (s.y1 + yc + 1.4) / 2 - .2)):
        for i, x in enumerate(np.arange(4.0, L - 3, 4.2)):
            if any(sd == (0 if q == 0 else 1) and g0 - 2 < x < g1 + 2 for sd, g0, g1 in s.gates): continue
            nm = pool[(i + q * 3) % len(pool)]
            if nm == 'press' and H < 5.5: nm = 'wb0'
            s.P(nm, x, y, 0 if q else 180); s.P('gasg', x + 1.6, y + (.6 if q else -.6), 0) if i % 4 == 1 else None; s.P('drm' if i % 2 else 'drm2', x + 1.75, y - (.5 if q else -.5), 0) if i % 3 == 0 else None
    for i, x in enumerate(np.arange(3, L - 2, 5.4)): s.P(f'rs{i % 2}', x, s.y0 + .35, 180) if s.fac[0] and not isgate(s, 0, x) else None
    for x in np.arange(3.5, L - 1, 5.5): s.g(lambda g: g.merge(truss(D - .6, 1.0), T(x, D / 2, H - 1.2)))
    if nf > 1: s.g(lambda g: g.merge(crane(D - 1.), T(L * .62, D / 2, H - 2.6))); s.g(lambda g: [g.b((x, y - .15, H - 2.85), (x + 4, y + .15, H - 2.6), 'metal', 'yellow') for y in (.65, D - .65) for x in np.arange(.4, L - 4, 4.)])
    nx, ny = max(2, round(L / 7)), max(2, round(D / 6.5))
    for i in range(nx):
        for j in range(ny): x, y = L * (i + .5) / nx, D * (j + .5) / ny; s.P('hbay', x, y, 0, H - 1.9, False); s.lamps.append((x - .25, y - .25, x + .25, y + .25, H - 1.92))
    s.lpow = 1.8 if nf > 1 else 1.2; s.P('pal0', 2.2, yc + 2.4) if D > 12 else None; s.P('pal1', L - 2.4, yc - 2.4) if D > 12 else None; return s
def plantb(b, wi, band, k, nf):
    s = Hall(b, wi, band, k, nf, 9.); s.box(('concrete_in', 'cool'), wl='concrete_in', wall='none', ceil='metal', cp='grey', cd=4., wd=6.); L, D, H = s.W, s.D, s.H; s.nm = 36; s.name = '기계실'; s.lamps2(int(L / 4), 3, 1.2, .3)
    for i, x in enumerate(np.arange(3.5, L - 3, 4.4)): s.P(('tnk', 'tnk2')[i % 2], x, D * .30); s.P(('pump', 'pumpg')[i % 2], x, D * .55); [s.P(('drm', 'drm2')[(i + q) % 2], x - 1 + q * .65, D * .78) for q in range(4)]
    s.P('pan', L - 3, s.y0 + .4 if s.fac[0] else s.y1 - .4, 180 if s.fac[0] else 0); s.g(lambda g: [g.pipe([(1, D * .30 + q * .35, H - .5 - .1 * (q % 2)), (L - 1, D * .30 + q * .35, H - .5 - .1 * (q % 2))], (.12, .08, .1)[q], 'metal', ('pipe_g', 'pipe_y', 'steel')[q], 10) for q in range(3)]); return s
def tank(b, wi, band, k, nf):
    """선박예인수조: 폭 8 m 수로 + 양옆 통로"""
    s = Hall(b, wi, band, k, nf, 5.); L, D, H = s.W, s.D, s.H; y0, y1 = D / 2 - 4., D / 2 + 4.; xa, xb = 7., L - 5.; s.box(('concrete_in', 'cool'), ceil='metal', cp='offwhite', cd=2.5, wd=4., hole=[(xa, y0, xb, y1)]); s.nm = 46; s.name = '수조실'; zw = -.55; s.pool = (xa, y0, xb, y1, zw)
    s.rect((xa, y0, zw), (xb - xa, 0, 0), (0, y1 - y0, 0), 'plastic', 'teal', dens=4.)
    for o, u in (((xb, y0, zw), (xa - xb, 0, 0)), ((xa, y1, zw), (xb - xa, 0, 0)), ((xa, y0, zw), (0, y1 - y0, 0)), ((xb, y1, zw), (0, y0 - y1, 0))): s.rect(o, u, (0, 0, -zw), 'tile_wall_w', 'none', dens=4.)
    s.g(lambda g: [g.b((x, y - .12, 0), (x + 4, y + .12, .22), 'metal', 'steel') for y in (y0 - .25, y1 + .25) for x in np.arange(xa, xb - 3.9, 4.)]); s.g(lambda g: g.merge(carr(), T(L * .30, D / 2, .24))); s.g(lambda g: g.merge(hull(5.), T(L * .30 + 1.2, D / 2, zw - .12))); s.g(lambda g: g.merge(hull(4.), T(3.0, D / 2 + 2.2, .55) @ Rz(.4))); s.g(lambda g: [g.b((3.0 - .9 + q * 1.6, D / 2 + 1.5 + q * .7, 0), (3.2 - .9 + q * 1.6, D / 2 + 2.3 + q * .7, .58), 'plywood') for q in (0, 1)]); s.g(lambda g: [(g.b((L - 5. + q * .5, y0, -.4 + q * .02), (L - 4.9 + q * .5, y1, .12), 'metal', 'pipe_y')) for q in range(3)])
    s.blk += [(xa, y0 - .4, xb, y1 + .4)]; s.P('pan', 1.2, D / 2 - 3, 90); s.P('wb0', 3.2, D / 2 - 3.6); s.P('rs0', .9, D / 2 + 1, 90)
    for i in range(18):
        for j in range(2): x, y = L * (i + .5) / 18, D * (.25 + .5 * j); s.P('pend', x, y, 0, H - .95, False); s.lamps.append((x - .58, y - .08, x + .58, y + .08, H - .96))
    s.lpow = 2.2; return s
def deck(b, wi, band, k):
    """철골 주차장 한 층: 콘크리트 바닥, H형강 기둥과 보, 칸 선, 세워 둔 차"""
    s = Hall(b, wi, band, k, 1, 6.); s.box(('concrete_in', 'cool'), wl='concrete_in', wall='none', ceil='metal', cp='offwhite', cd=3., wd=5.); L, D, H = s.W, s.D, s.H; s.nm = 50; s.name = '주차장'; r = random.Random(b.id); two = D > 29; W = 2.5; Lb = 5.0
    rows = [(s.y0 + .15, 1), (s.y1 - .15 - Lb, -1)] + ([(D / 2 - Lb - .1, -1), (D / 2 + .1, 1)] if two else []); n = int((L - 3.6) / W); x0 = (L - n * W) / 2; free = lambda x, y: not any((sd < 2 and g0 - 1.6 < x < g1 + 1.6 and abs(y - (s.y0 if sd == 0 else s.y1)) < 6.5) or (sd > 1 and g0 - 2.4 < y < g1 + 2.4 and abs(x - (s.x0 if sd == 2 else s.x1)) < 5.) for sd, g0, g1 in s.gates); cx = [x0 + i * 3 * W for i in range(n // 3 + 1)]
    for y, sg in rows:
        ok = [free(x0 + (i + .5) * W, y + Lb / 2) for i in range(n)]
        for i in range(n + 1):
            if (i < n and ok[i]) or (i and ok[i - 1]): s.g(lambda g: [g.flat(x0 + i * W - .05, y + q * Lb / 2, x0 + i * W + .05, y + (q + 1) * Lb / 2, .004, c('plastic', 'white')) for q in (0, 1)])
        for i in range(n):
            if not ok[i]: continue
            x = x0 + (i + .5) * W; ye = y + .55 if sg > 0 else y + Lb - .55; s.g(lambda g: [g.b((x + q - .28, ye - .07, 0), (x + q + .28, ye + .07, .10), 'plastic', 'black' if False else 'yellow') for q in (-.5, .5)])
            if r.random() < .62: s.P(f'car{r.choice([0, 0, 1, 1, 2, 3, 4, 4, 5])}', x + r.uniform(-.12, .12), y + Lb / 2 + sg * .12, (0 if sg > 0 else 180) + r.uniform(-1.5, 1.5))
    ys = [s.y0 + Lb + .2, s.y1 - Lb - .2] + ([D / 2] if two else [])
    for x in cx:                                              # 기둥과 보
        for y in ys:
            if not free(x, y): continue
            s.g(lambda g: ([g.b((x - .15, y + q * .14 - .012, 0), (x + .15, y + q * .14 + .012, H - .3), 'metal', 'offwhite', 'zZ') for q in (-1, 1)], g.b((x - .01, y - .14, 0), (x + .01, y + .14, H - .3), 'metal', 'offwhite', 'zZ'), [g.b((x - .17, y - .17, .12 + q * .22), (x + .17, y + .17, .34 + q * .22), 'plastic', ('yellow', 'black')[q % 2], 'zZ') for q in range(4)], g.b((x - .2, y - .2, 0), (x + .2, y + .2, .12), 'concrete_in', 'grey')), True)
        s.g(lambda g: [g.b((x - .10, s.y0 + (D - .6) * q / 6, H - .34), (x + .10, s.y0 + (D - .6) * (q + 1) / 6, H - .001), 'metal', 'offwhite', 'yYZ') for q in range(6)])
    ay = [(s.y0 + Lb + (D / 2 - Lb)) / 2, (D / 2 + Lb + s.y1 - Lb) / 2] if two else [D / 2]
    for y in ay:
        for x in np.arange(s.x0 + 2.4, s.x1 - 1.4, 4.8): s.lamp(x, y, 1.2, .14, H - .02)
        for x, a in ((L * .3, 1), (L * .7, 1)): s.g(lambda g: (g.flat(x - 1.1, y - .07, x + .5, y + .07, .004, c('plastic', 'white')), g.quads(np.array([[(x + .5, y - .3, .004), (x + 1.2, y, .004), (x + 1.2, y, .004), (x + .5, y + .3, .004)]], float), c('plastic', 'white'))))
    s.lpow = 1.3; [s.P('ext', x, s.y0 + .12, 180, 0, False) for x in (s.x0 + .4, s.x1 - .4)]; return s
# ---------------------------------------------------------------- 꺾인 모퉁이 로비(다각형)
class PolyHall(Room):
    """plan.PolyW 하나. 좌표 = 둘러싼 사각형의 (s, t). 벽 차트 i = 변 i, u 는 안쪽 꼭짓점 i 에서 잰다"""
    def __init__(s, b, wi, dens=11.):
        w = b.wings[wi]; Room.__init__(s, w.L, w.W, H=ceilh(b.H)); s.b, s.w, s.wi = b, w, wi; s.dens = dens; s.nf = 1; s.pl = []; s.hf = []; s.zs = 2; s.nm = 40; s.vis = 1; s.bk = G(); s.hs = True; s.pol = True; s.win = []; s.wch = {}
        s.E = np.stack(w.st(w.E), 1); s.I = np.stack(w.st(w.I), 1); s.n = len(s.E); d = np.roll(s.E, -1, 0) - s.E; s.d = d / np.hypot(*d.T)[:, None]; s.nn = np.c_[s.d[:, 1], -s.d[:, 0]]; s.eo, s.il = w.eo, w.il; s.x0, s.y0 = s.I.min(0); s.x1, s.y1 = s.I.max(0); s.poly = Polygon(s.I)
        for f in b.fb:
            kd = f.get('kd', {}).get(w.kt)
            if f['w'] != wi or kd is None: continue
            J = KJ[kit.inner(slots.modname(b, f, w.kt, kd))]; e = f['w_'] / J['bw']; s.win += [(f['side'] - 4, f['a'] + h[0] * e, f['a'] + h[1] * e, max(0, h[2] * b.H / 3.6), min(s.H, h[3] * b.H / 3.6)) for h in J['holes']]
        s.gates = [(sd - 4, a, c_) for sd, a, c_ in w.gate]
    def pt(s, e, a, off=0.): return s.E[e] + s.d[e] * a - s.nn[e] * (.3 + off)
    def flat(s, z, up, l, p, dens):
        import triangle
        t = triangle.triangulate(dict(vertices=s.I, segments=np.array([(i, (i + 1) % s.n) for i in range(s.n)])), 'p'); V, F = t['vertices'], t['triangles']; a = V[F]; k = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0]) < 0; F = np.where((k == (up > 0))[:, None], F[:, ::-1], F)
        ch = len(s.charts); s.charts.append((s.x1 - s.x0, s.y1 - s.y0, dens)); q = np.c_[V[:, 0] - s.x0, V[:, 1] - s.y0 if up > 0 else s.y1 - V[:, 1]]; n = len(V); s.sh.add(np.c_[V, np.full(n, z)], (0, 0, up), V if up > 0 else np.c_[V[:, 0], -V[:, 1]], [tuple(v) for v in F], c(l, p, FS), q, np.c_[V, np.full(n, ch), np.zeros(n)])
    def box(s, floor=('terrazzo', 'none'), cd=6., wd=10.):
        s.flat(0., 1, *floor, s.dens); s.flat(s.H, -1, 'ceiling', 'none', cd)
        for e in range(s.n): s.wch[e] = s.rect((*s.I[e], 0), (*(s.d[e] * s.il[e]), 0), (0, 0, s.H), 'wall', 'f_wall', dens=wd, mb=s.bk, hole=[(a - s.eo[e], c_ - s.eo[e], z0, z1) for q, a, c_, z0, z1 in s.win if q == e])
        return s
    P = Hall.P
def polyhall(b, wi, var):
    s = PolyHall(b, wi).box(); s.nm = 40; s.name = '로비' if var == 'a' else '라운지'; P = s.poly; r = random.Random(b.id * 7 + wi + ord(var)); cen = np.array(P.representative_point().coords[0]); m0 = [s.pt(e, (a + c_) / 2) for e, a, c_ in s.gates]; mid = np.mean(m0, 0) if P.buffer(-.8).contains(Point(np.mean(m0, 0))) else cen
    keep = unary_union([Point(q).buffer(1.5) for q in m0] + [LineString([q, mid]).buffer(.95) for q in m0]); used = [keep]
    if len(m0) > 1 and not P.buffer(-.2).contains(LineString([m0[0], m0[1]])): pass
    elif len(m0) > 1: keep = keep.union(LineString([m0[0], m0[1]]).buffer(.95)); used = [keep]
    def fit(nm, x, y, a, gap=.12):
        q = pbox(nm); B = shapely.affinity.translate(shapely.affinity.rotate(box(*q[:4]), a, origin=(0, 0)), x, y)
        if not P.buffer(.02).contains(B) or any(B.buffer(gap).intersects(u) for u in used): return False
        used.append(B); s.P(nm, x, y, a); return True
    dg = lambda v: float(np.degrees(np.arctan2(v[1], v[0]))) + 90
    if P.area > 90:                                            # 기둥
        s.cxy = []
        for x in np.arange(s.x0 + 3.4, s.x1, 6.8):
            for y in np.arange(s.y0 + 3.2, s.y1, 6.4):
                if P.buffer(-2.0).contains(Point(x, y)) and not keep.buffer(.35).contains(Point(x, y)): s.cxy.append((x, y)); used.append(Point(x, y).buffer(.45))
        for x, y in s.cxy: s.g(lambda g: [g.b((x - .3, y - .3, s.H * k / 5), (x + .3, y + .3, s.H * (k + 1) / 5), 'wall', 'f_wall', 'zZ') for k in range(5)] + [g.b((x - .31, y - .31, 0), (x + .31, y + .31, .1), 'plastic', 'f_base', 'zZ')], True)
    if var == 'a':                                             # 1층: 안내대
        e = max(range(s.n), key=lambda q: s.il[q] if q in s.w.jn else 0); [fit('cnt', *s.pt(e, s.eo[e] + s.il[e] * f, 1.35), dg(-s.nn[e]), .5) and s.P('cho', *s.pt(e, s.eo[e] + s.il[e] * f, .55), dg(-s.nn[e]) + 180, 0, False) for f in (.5, .7, .3)[:1]]
    W_ = (('sofa3', .55), ('benchb', .45), ('sofa2', .55), ('cafe', 1.0)) if var == 'a' else (('cafe', 1.0), ('sofa3', .55), ('rtl', 1.5), ('sofa2', .55)); J_ = (('pb0', .22), ('vend0', .45), ('vend1', .45), ('news', .3), ('pb1', .22), ('bench', .4), ('shelf', .2)) if var == 'a' else (('shelf', .2), ('shelf', .2), ('vend1', .45), ('puri', .3), ('pb1', .22), ('shelf', .2), ('bench', .4))
    k = r.randint(0, 3)
    for e in range(s.n):
        jn = e in s.w.jn; n = max(1, int(s.il[e] / (2.2 if jn else 3.2)))
        for q in range(n):
            nm, off = (J_ if jn else W_)[k % (len(J_) if jn else len(W_))]; k += 1; a = s.eo[e] + s.il[e] * (q + .5) / n; x, y = s.pt(e, a, off + .06)
            if fit(nm, x, y, dg(-s.nn[e])) and nm[:4] == 'sofa': fit('tbl', *s.pt(e, a, off + 1.15), dg(-s.nn[e])) 
    for i, v in enumerate(s.I):                                # 구석 화분
        e = s.d[i] - s.d[i - 1]; l = np.hypot(*e); fit(f'pl{i % 3}', *(v + e / l * .85), 0.) if l > .3 and s.d[i - 1] @ s.nn[i] < 0 else None
    for x in np.arange(s.x0 + 1.5, s.x1, 2.7):                 # 가운데 탁자
        for y in np.arange(s.y0 + 1.5, s.y1, 2.7): P.buffer(-1.9).contains(Point(x, y)) and fit('cafe', x, y, r.randint(0, 5) * 15, .55)
    for e in range(s.n):
        if e in s.w.jn and s.il[e] > 4: [s.P(f'fr{(e + q) % 5}', *s.pt(e, s.eo[e] + s.il[e] * (q + .5) / 3, 0.), dg(-s.nn[e]), 0, False) for q in range(3) if all(abs(s.eo[e] + s.il[e] * (q + .5) / 3 - (a + c_) / 2) > 2.1 for g, a, c_ in s.gates if g == e)]
    for x in np.arange(s.x0 + 1.2, s.x1, 2.6):
        for y in np.arange(s.y0 + 1.1, s.y1, 2.4): P.buffer(-.75).contains(Point(x, y)) and all(abs(x - a) > .95 or abs(y - c_) > .5 for a, c_ in getattr(s, 'cxy', [])) and s.lamp(x, y, 1.2, .3)
    return s
# ---------------------------------------------------------------- 어느 건물 어느 층에 무엇을
def kof(b): return 0
def spec(bs):
    """{이름: 만드는 함수}, {(건물, 날개, 층): 이름}"""
    R, U = {}, {}
    def add(nm, ks, fn, b, wi): R[nm] = fn; [U.__setitem__((b.id, wi, k), nm) for k in ks]
    for b in bs.values():
        for wi, w in enumerate(b.wings):
            for i, x in enumerate(w.bands):
                t = f'h{b.id}_{wi}'; F = b.floors
                if x[0] == 'poly':
                    for v, kk in (('a', [k for k in F if k == 0]), ('b', [k for k in F if k != 0])): add(f'{t}_{v}', kk, lambda b=b, wi=wi, v=v: polyhall(b, wi, v), b, wi) if kk else None
                if x[0] == 'open':
                    if b.use == 'lib':
                        big = x[2] - x[1] > 15; V = {k: ('lobby' if k == 0 else ('stack', 'read')[(k + (0 if big else 1)) % 2]) for k in F} if big else {k: ('read' if k % 2 else 'lobby') for k in F}
                        for v in sorted(set(V.values())): kk = [k for k in F if V[k] == v]; add(f'{t}_{v}', kk, lambda b=b, wi=wi, i=i, k=max(kk), v=v: lib(b, wi, i, k, v), b, wi)
                    elif b.use == 'cafe': add(t, F, lambda b=b, wi=wi, i=i: cafet(b, wi, i, F[-1] if False else 0, b.id), b, wi)
                    elif b.use == 'museum': [add(f'{t}_{q}', [k for k in F if (k % 2) == q], lambda b=b, wi=wi, i=i, q=q: museum(b, wi, i, q if q in b.floors else 0, q), b, wi) for q in (0, 1)]
                    elif b.use == 'deck': add(t, F, lambda b=b, wi=wi, i=i: deck(b, wi, i, max(b.floors)), b, wi)
                    else: add(t, F, lambda b=b, wi=wi, i=i: shopb(b, wi, i, 0), b, wi)
                if x[0] == 'hall':
                    nf = w.kt + 1; f = dict(gym=arena, gym2=gym2, hall=audit, plant=plantb, tank=tank).get(b.use); add(t, [0], (lambda b=b, wi=wi, i=i, nf=nf, f=f: f(b, wi, i, 0, nf)) if f else (lambda b=b, wi=wi, i=i, nf=nf: factory(b, wi, i, 0, nf, 0 if b.id == 9109 else 1)), b, wi)
    return R, U
def bld(): return pickle.load(open(f'{CACHE}/bld.pkl', 'rb'))
# ---------------------------------------------------------------- 작은 날개(nook): 칸 수 nL x nW (4 m 칸), 네 벽 모두 창이 있을 수 있음
def nook(nL, nW, var):
    s = Room(4. * nL, 4. * nW, back=0); s.bk = G(); s.vis = 1; s.nook = True; L, D = s.W, s.D; x0, y0, x1, y1 = .30, .30, L - .30, D - .30; s.wch = {}; s.dens = 16.
    s.rect((x0, y0, 0), (x1 - x0, 0, 0), (0, y1 - y0, 0), 'vinyl', 'f_corr' if var == 'loun' else 'f_lab' if var == 'stor' else 'f_room', uo=x0, vo=y0); s.rect((x0, y1, HC), (x1 - x0, 0, 0), (0, y0 - y1, 0), 'ceiling', 'none', dens=8, uo=x0, vo=-y1); s.win = []
    for sd in range(4):
        n = nL if sd < 2 else nW; W = x1 - x0 if sd < 2 else y1 - y0; o0 = .30; h = [(4 * i + .4 - o0, 4 * i + 3.6 - o0, .9, 2.62) for i in range(n)]; o = [(x0, y0, 0), (x0, y1, 0), (x0, y0, 0), (x1, y0, 0)][sd]; u = (W, 0, 0) if sd < 2 else (0, W, 0); s.wch[sd] = s.rect(o, u, (0, 0, HC), 'wall', 'f_wall', hole=h, mb=s.bk, dens=12.); s.win += [(sd, 4 * i + .4, 4 * i + 3.6, .9, 2.62) for i in range(n)]
    s.lampgrid([4 * i + 2. for i in range(nL)], [D * (j + .5) / nW for j in range(nW)]); s.x0, s.x1, s.y0, s.y1 = x0, x1, y0, y1
    if var == 'loun':
        for i in range(nL):
            x = 4 * i + 2.; k = i % 3
            if k == 0: s.put(sofa(2, 'orange' if i else 'seatblue', 'fabric'), x, y1 - .75); s.put(table(1., .55, .42, 'veneer', 'oakl'), x, y1 - 1.75); s.put(plant(1), x + 1.4, y1 - .5)
            elif k == 1: s.put(tround(.42), x, y1 - 1.1); [s.put(chair_w(), x + .70 * math.cos(a), y1 - 1.1 + .70 * math.sin(a), math.degrees(a) + 90, blk=False) for a in (.4, 2.6, 4.7)]
            else: s.put(vending(0), x - .6, y1 - .42); s.put(vending(1), x + .6, y1 - .42); s.put(bin2(), x + 1.5, y1 - .3)
        if nW > 1: [s.put(tround(.42), 4 * i + 2.2, 1.6) for i in range(nL)]; [s.put(chair_w(), 4 * i + 2.2 + q * .7, 1.6, 90 * -q if False else (90 if q > 0 else -90), blk=False) for i in range(nL) for q in (-1, 1)]
    elif var == 'stor':
        for i in range(nL): s.put(rackshelf(1.8, 2., .5, i), 4 * i + 1.2, y1 - .30); s.put(rackshelf(1.8, 2., .5, i + 5), 4 * i + 3.05, y1 - .30)
        s.put(lockers(3), 1.2, y0 + .28, 180) if nW > 1 else None; g = G(); [g.b((-.3 + .1 * k, -.25, .45 * k), (.3 + .1 * k, .25, .45 * k + .42), 'plywood', ('wood', 'beige')[k % 2]) for k in range(2)]; s.put(g, L - .9, D * .45)
    else:
        for i in range(nL): s.put(desk_o(1.5, .7, 'oakl'), 4 * i + 2., y1 - .75); s.put(monitor(2, .54), 4 * i + 1.9, y1 - .62, 0, .73, blk=False); s.put(keyset(), 4 * i + 1.9, y1 - .92, 0, .73, blk=False); s.put(chair_o(), 4 * i + 2.0, y1 - 1.4, 15 * (-1) ** i, blk=False)
        [s.put(shelf_b(.9, 2.1, .3, 6, 41 + i), 4 * i + .8, y1 - .18) if False else None for i in range(nL)]; s.put(tround(.45), L - 1.4, 1.7) if nW > 1 else None; [s.put(chair_o('seatgrey', False), L - 1.4 + q * .75, 1.7, 90 if q > 0 else -90, blk=False) for q in (-1, 1)] if nW > 1 else None; s.put(plant(0), .75, y1 - .5)
    s.nm = 26 if var == 'loun' else 15 if var == 'stor' else 11; return s
NKV = ('loun', 'stor', 'offi')
def nookkey(w): return max(1, min(6, round(w.L / 4))), max(1, min(3, round(w.W / 4)))
if __name__ == '__main__':
    import time; t = time.time(); bs = bld(); R, U = spec(bs); tot = 0
    for k, f in R.items(): s = f(); a = sum(w * h * q * q for w, h, q in s.charts); tot += a; print(k, f'{s.W:.0f}x{s.D:.0f}x{s.H:.1f}', 'sh', s.sh.tris, 'fu', s.fu.tris, 'props', len(s.pl), 'tris', sum(PR[p[0]]().tris for p in s.pl), 'win', len(s.win), 'Ktex', round(a / 1e3))
    ks = sorted({nookkey(w) for b in bs.values() for w in b.wings if w.bands[0][0] == 'one'}); print(ks, round(tot / 1e6, 2), 'Mtexel', len(U), round(time.time() - t, 1), 's'); [nook(*q, v) for q in ks for v in NKV]
