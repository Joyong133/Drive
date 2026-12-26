"""야외 소품 부품. 원점 = 바닥 가운데, 앞 = -y. 재질은 실내 배열을 같이 쓰고 그림판(100+)은 odec."""
from furn import *
ONAME, OBAN, OSIGN, OFLAG, OMARK = 0, 5, 6, 7, 8
CARP = 'carpaint'
def oc(i, n=4): return cell(i, n, n)
def lampA():
    g = G(); g.b((-.17, -.17, 0), (.17, .17, .03), 'metal', 'grey'); g.y((0, 0, .03), (0, 0, .55), .085, 'metal', 'dgrey', 10); g.y((0, 0, .55), (0, 0, 6.2), .062, 'metal', 'dgrey', 10, .042, False); g.pipe([(0, 0, 6.15), (0, -.35, 6.42), (0, -1.05, 6.52)], .030, 'metal', 'dgrey', 7); g.rb((-.13, -1.62, 6.48), (.13, -.98, 6.56), .03, 'metal', 'dgrey'); g.b((-.10, -1.58, 6.470), (.10, -1.06, 6.480), 'plastic', 'offwhite', 'Z'); g.b((-.045, -.09, .9), (.045, -.06, 1.15), 'metal', 'grey'); return g
def lampB():
    g = G(); g.lathe([(.12, 0), (.12, .05), (.07, .12), (.05, .30), (.038, .60), (.034, 3.1), (.06, 3.13), (.06, 3.16)], 'metal', 'dgrey', 10); g.lathe([(.06, 3.16), (.15, 3.26), (.17, 3.44), (.16, 3.56)], 'plastic', 'offwhite', 12); g.lathe([(.20, 3.55), (.21, 3.58), (.10, 3.68), (0, 3.70)], 'metal', 'dgrey', 12); return g
def benchw(w=1.7):
    g = G()
    for s in (-1, 0, 1): x = s * (w / 2 - .15); g.pipe([(x, -.22, 0), (x, -.20, .40), (x, .20, .42), (x, .30, .84)], .020, 'metal', 'frame', 6); g.pipe([(x, .20, .42), (x, .24, 0)], .020, 'metal', 'frame', 6)
    for i in range(5): y = -.22 + i * .098; g.b((-w / 2, y, .425), (w / 2, y + .085, .455), 'veneer', 'walnut')
    for i in range(3): z = .53 + i * .115; y = .225 + i * .027; g.b((-w / 2, y, z), (w / 2, y + .028, z + .095), 'veneer', 'walnut')
    return g
def benchs(): g = G(); [g.b((s * .52 - .11, -.17, 0), (s * .52 + .11, .17, .34), 'concrete_in', 'grey', 'zZ') for s in (-1, 1)]; g.rb((-.80, -.22, .34), (.80, .22, .45), .015, 'marble', 'silver'); return g
def bins():
    g = G()
    for i in range(2): x = -.34 + i * .68; g.rb((x - .30, -.24, .06), (x + .30, .24, .98), .02, 'metal', 'silver'); g.b((x - .32, -.26, .98), (x + .32, .26, 1.02), 'metal', 'dgrey'); g.b((x - .17, -.246, .78), (x + .17, -.238, .90), 'plastic', 'black', 'Y'); g.q((x - .15, -.2415), (x + .15, -.2415), .40, .70, d(OSIGN), uv=oc(12 + i)); [g.b((x + q * .24 - .03, -.2, 0), (x + q * .24 + .03, .2, .06), 'metal', 'dgrey') for q in (-1, 1)]
    return g
def bollard(): g = G(); g.lathe([(.075, 0), (.075, .84), (.066, .88), (0, .89)], 'metal', 'steel', 12); g.y((0, 0, .66), (0, 0, .74), .0765, 'plastic', 'yellow', 12, None, False); return g
def oboard():
    g = G(); [g.b((s * 1.28 - .04, -.04, 0), (s * 1.28 + .04, .04, 2.2), 'metal', 'dgrey') for s in (-1, 1)]; g.b((-1.24, -.035, .75), (1.24, .035, 2.05), 'metal', 'silver'); g.b((-1.45, -.30, 2.2), (1.45, .30, 2.25), 'metal', 'dgrey'); r = random.Random(3)
    for i in range(7): x = -1.13 + i * .325; z = .88 + r.uniform(0, .5); k = r.randrange(8); g.q((x, -.0365), (x + .30, -.0365), z, z + .42, d(OFLAG), uv=((k * 128 + 1) / 1024, 1 - 852 / 1024, (k * 128 + 127) / 1024, 1 - 685 / 1024))
    return g
def wheel(g, y, z, r=.33, x=0.):
    t = np.linspace(0, 2 * PI, 19); P = np.stack([0 * t + x, y + r * np.cos(t), z + r * np.sin(t)], 1)
    for a, b in zip(P[:-1], P[1:]): g.y(a, b, .017, 'plastic', 'black', 5, None, False); a2, b2 = (a - [x, y, z]) * .93 + [x, y, z], (b - [x, y, z]) * .93 + [x, y, z]; g.y(a2, b2, .009, 'metal', 'silver', 4, None, False)
    [g.y((x, y, z), (x, y + r * .92 * np.cos(q), z + r * .92 * np.sin(q)), .0022, 'metal', 'silver', 3, None, False) for q in np.linspace(0, 2 * PI, 13)[:-1]]
def bike(p='blue'):
    g = G(); w1, w2 = -.52, .52; wheel(g, w1, .33); wheel(g, w2, .33); c = 'metal'; [g.y(a, b, r, c, p, 6, None, False) for a, b, r in (((0, -.30, .82), (0, .05, .30), .016), ((0, -.28, .74), (0, .22, .76), .014), ((0, .05, .30), (0, .26, .86), .015), ((0, .05, .30), (0, w2, .33), .010), ((0, .20, .72), (0, w2, .33), .009), ((0, -.33, .92), (0, w1, .33), .012))]; g.y((-.27, -.30, .98), (.27, -.30, .98), .012, c, 'dgrey', 6); g.y((0, -.33, .92), (0, -.31, .99), .012, c, 'steel', 6); [g.y((s * .27, -.30, .98), (s * .24, -.18, .99), .015, 'plastic', 'black', 6) for s in (-1, 1)]
    g.rb((-.07, .14, .86), (.07, .40, .92), .025, 'leather', 'black'); g.y((-.02, .05, .30), (.02, .05, .30), .09, c, 'dgrey', 14); [g.b((s * .11 - .035, .05 + s * .16 - .03, .30 - s * .02), (s * .11 + .035, .05 + s * .16 + .03, .32 - s * .02), 'plastic', 'black') for s in (-1, 1)]; g.b((-.13, w1 - .22, .66), (.13, w1 + .06, .67), c, 'steel'); [g.b((-.13, w1 - .22 + q * .27, .67), (.13, w1 - .21 + q * .27, .86), c, 'steel') for q in (0, 1)]; g.pipe([(0, w2, .33), (.10, w2 + .10, .02)], .008, c, 'steel', 4); return g
def kick(p='seatgreen'):
    g = G(); [g.y((-.025, y, .11), (.025, y, .11), .11, 'plastic', 'black', 14) for y in (-.52, .48)]; [g.y((-.027, y, .11), (.027, y, .11), .06, 'metal', 'silver', 10) for y in (-.52, .48)]; g.rb((-.075, -.36, .12), (.075, .42, .17), .015, 'plastic', p); g.b((-.06, -.30, .1705), (.06, .34, .173), 'plastic', 'char', 'z'); g.pipe([(0, -.52, .13), (0, -.45, .26), (0, -.38, 1.10)], .024, 'plastic', p, 8); g.y((-.22, -.375, 1.12), (.22, -.375, 1.12), .013, 'metal', 'dgrey', 6); [g.y((s * .14, -.375, 1.12), (s * .23, -.375, 1.12), .018, 'plastic', 'black', 6) for s in (-1, 1)]; g.b((-.04, -.42, .98), (.04, -.36, 1.16), 'plastic', 'char'); g.b((-.05, .46, .22), (.05, .60, .25), 'plastic', p); return g
def hydr(): g = G(); g.lathe([(.16, 0), (.16, .04), (.10, .05), (.10, .62), (.13, .64), (.13, .68), (.10, .78), (.03, .84), (.03, .90), (0, .90)], 'plastic', 'red', 14); [g.y((s * .10, 0, .50), (s * .19, 0, .50), .055, 'plastic', 'red', 10) for s in (-1, 1)]; [g.y((s * .19, 0, .50), (s * .205, 0, .50), .062, 'metal', 'silver', 10) for s in (-1, 1)]; return g
def mirr(): g = G(); g.y((0, 0, 0), (0, 0, 2.9), .038, 'metal', 'orange', 8); g.lathe([(0, 0), (.40, .02), (.42, .05), (.40, .06)], 'plastic', 'orange', 20); a = g.P[-1]; a[:] = np.stack([a[:, 0], -a[:, 2] - .03 + 0 * a[:, 1], a[:, 1] + 2.55], 1); n = g.N[-1]; n[:] = np.stack([n[:, 0], -n[:, 2], n[:, 1]], 1); g.lathe([(.37, .055), (.20, .078), (0, .085)], 'metal', 'silver', 20, f=6); a = g.P[-1]; a[:] = np.stack([a[:, 0], -a[:, 2] - .04, a[:, 1] + 2.55], 1); n = g.N[-1]; n[:] = np.stack([a[:, 0] * .5, 0 * a[:, 0] - 1, (a[:, 2] - 2.55) * .5], 1); n /= np.linalg.norm(n, axis=1)[:, None]; g.I[-1] = g.I[-1]; return g
def tsign(k, round_=True):
    g = G(); g.y((0, .03, 0), (0, .03, 2.75), .030, 'metal', 'silver', 8); z = 2.45; h = .30; g.b((-h, -.004, z - h), (h, .006, z + h), 'metal', 'silver', 'y') if not round_ else g.y((0, .006, z), (0, -.002, z), h, 'metal', 'silver', 24)
    if round_: t = np.linspace(0, 2 * PI, 25); u0, v0, u1, v1 = oc(k); C = np.c_[h * np.cos(t), 0 * t - .005, z + h * np.sin(t)]; U = np.c_[(u0 + u1) / 2 + (u1 - u0) / 2 * np.cos(t), (v0 + v1) / 2 + (v1 - v0) / 2 * np.sin(t)]; i = np.arange(24); g.add(np.r_[[(0, -.005, z)], C], (0, -1, 0), np.r_[[((u0 + u1) / 2, (v0 + v1) / 2)], U], np.stack([0 * i, i + 1, i + 2], 1), d(OSIGN))
    else: g.q((-h, -.0045), (h, -.0045), z - h, z + h, d(OSIGN), uv=oc(k))
    return g
def guide(k=0):
    g = G(); g.y((0, 0, 0), (0, 0, 3.0), .045, 'metal', 'dgrey', 10)
    for i in range(2): z = 2.35 + (1 - i) * .36; v = ((856, 940), (940, 1024))[i]; [(g.b((-.62, s * .05 - .012, z), (.62, s * .05 + .012, z + .33), 'metal', 'dgrey')) for s in (-1, 1)]; [g.q((-s * -.61, s * .0625), (-s * .61, s * .0625), z + .01, z + .32, d(OFLAG), uv=(k * .25 + .002, 1 - v[1] / 1024, k * .25 + .248, 1 - v[0] / 1024)) for s in (-1, 1)]
    return g
def bannerp(k=0, w=5.4):
    g = G(); [g.y((s * (w / 2 + .1), 0, 0), (s * (w / 2 + .1), 0, 2.9), .025, 'metal', 'silver', 7) for s in (-1, 1)]; v1, v0 = 1 - k / 8, 1 - (k + 1) / 8; n = 10
    for sd in (-1, 1): X = np.linspace(-w / 2, w / 2, n + 1); f = lambda x: .06 * math.sin(x * 1.3 + k) + .03 * math.sin(x * 3.1); [g.quads(np.array([[(X[i], f(X[i]) + sd * .003, 1.95 + .02 * math.cos(X[i] * .6)), (X[i + 1], f(X[i + 1]) + sd * .003, 1.95 + .02 * math.cos(X[i + 1] * .6)), (X[i + 1], f(X[i + 1]) + sd * .003, 2.75 + .03 * math.cos(X[i + 1] * .6)), (X[i], f(X[i]) + sd * .003, 2.75 + .03 * math.cos(X[i] * .6))]][0][::(1 if sd < 0 else -1)])[None], d(OBAN), np.array([[(q[0], q[1]) for q in ((i / n, v0), ((i + 1) / n, v0), ((i + 1) / n, v1), (i / n, v1))][::(1 if sd < 0 else -1)]])[...] if sd < 0 else np.array([[(1 - q[0], q[1]) for q in ((i / n, v0), ((i + 1) / n, v0), ((i + 1) / n, v1), (i / n, v1))][::-1]])) for i in range(n)]
    return g
def busstop():
    g = G(); w = 4.2; [g.b((x - .05, .85, 0), (x + .05, .95, 2.45), 'metal', 'dgrey') for x in (-w / 2 + .1, 0, w / 2 - .1)]; g.b((-w / 2, -.55, 2.45), (w / 2, 1.05, 2.53), 'metal', 'dgrey'); g.b((-w / 2 + .15, .885, .35), (-.05, .90, 2.3), 'plastic', 'char'); g.b((.05, .885, .35), (w / 2 - .15, .90, 2.3), 'plastic', 'char'); g.merge(benchw(1.7), T(-.9, .45, 0)); g.b((w / 2 + .3, -.4, 0), (w / 2 + .38, -.32, 2.9), 'metal', 'silver'); g.b((w / 2 + .05, -.385, 2.25), (w / 2 + .63, -.335, 2.85), 'metal', 'silver', 'yY'); [g.q((w / 2 + .34 - s * -.29, -.36 + s * .0265), (w / 2 + .34 - s * .29, -.36 + s * .0265), 2.25, 2.85, d(OSIGN), uv=oc(8)) for s in (-1, 1)]; g.b((.4, .84, 1.0), (1.5, .88, 2.0), 'metal', 'silver'); [g.q((.45 + q * .34, .8395), (.76 + q * .34, .8395), 1.05, 1.95, d(OFLAG), uv=(((q + 2) * 128 + 1) / 1024, 1 - 852 / 1024, ((q + 2) * 128 + 127) / 1024, 1 - 685 / 1024)) for q in range(3)]; return g
def flagp(k=0):
    g = G(); g.lathe([(.30, 0), (.30, .25), (.10, .27), (.07, .5), (.055, 1.), (.035, 9.6), (.06, 9.65), (.05, 9.75), (0, 9.78)], 'metal', 'silver', 10); u0, v0, u1, v1 = ((0, 1 - 341 / 1024, .5, 1), (.5, 1 - 341 / 1024, 1, 1), (0, 1 - 682 / 1024, .5, 1 - 342 / 1024))[k]; w, h = 2.0, 1.33; f = lambda u: .10 * math.sin(u * 5.5 + k) * u; n = 9
    for sd in (-1, 1):
        for i in range(n):
            a, b = i / n, (i + 1) / n; q = [(.04 + w * a * .96, f(a) + sd * .004, 9.45 - h - .28 * a * a), (.04 + w * b * .96, f(b) + sd * .004, 9.45 - h - .28 * b * b), (.04 + w * b * .96, f(b) + sd * .004, 9.45 - .28 * b * b), (.04 + w * a * .96, f(a) + sd * .004, 9.45 - .28 * a * a)]; uv = [(u0 + (u1 - u0) * a, v0), (u0 + (u1 - u0) * b, v0), (u0 + (u1 - u0) * b, v1), (u0 + (u1 - u0) * a, v1)]; uv = uv if sd < 0 else [(u1 - (p[0] - u0), p[1]) for p in uv]
            g.quads(np.array([q if sd < 0 else q[::-1]]), d(OFLAG), np.array([uv if sd < 0 else uv[::-1]]))
    return g
def totem():
    """건물 앞 이름 표지: 그림판 칸은 인스턴스가 고른다(f=7)"""
    g = G(); g.b((-1.05, -.05, 0), (-.97, .05, 1.5), 'metal', 'dgrey'); g.b((.97, -.05, 0), (1.05, .05, 1.5), 'metal', 'dgrey'); g.b((-.97, -.035, .95), (.97, .035, 1.45), 'metal', 'dgrey', 'yY'); [g.q((-s * -.97, s * .036), (-s * .97, s * .036), .95 + .075, 1.45 - .075, d(ONAME, 7)) for s in (-1, 1)]; [g.b((-.97, s * .036 - .001, z0), (.97, s * .036 + .001, z1), 'metal', 'pnublue') for s in (-1, 1) for z0, z1 in ((.95, 1.025), (1.375, 1.45))]; return g
def plate(): g = G(); g.b((-1.5, -.06, 0), (1.5, 0, .60), 'metal', 'dgrey', 'Y'); g.q((-1.49, -.0605), (1.49, -.0605), .035, .565, d(ONAME, 7)); return g
def parasol(): g = G(); g.lathe([(.25, 0), (.25, .06), (.03, .08), (.025, 2.45)], 'metal', 'silver', 8); g.lathe([(.55, .70), (.55, .73), (0, .735)], 'plastic', 'white', 20); n = 8; t = np.linspace(0, 2 * PI, n + 1); R = 1.35; [(g.add([(0, 0, 2.55), (R * math.cos(a), R * math.sin(a), 2.12), (R * math.cos(b), R * math.sin(b), 2.12)], (0, 0, 1), [(0, 0), (1, 0), (1, 1)], [(0, 1, 2)], c('fabric', 'seatblue' if i % 2 else 'white')), g.add([(0, 0, 2.54), (R * math.cos(b), R * math.sin(b), 2.11), (R * math.cos(a), R * math.sin(a), 2.11)], (0, 0, -1), [(0, 0), (1, 0), (1, 1)], [(0, 1, 2)], c('fabric', 'seatblue' if i % 2 else 'white'))) for i, (a, b) in enumerate(zip(t[:-1], t[1:]))]; [g.merge(chair_s('white'), T(.95 * math.cos(a), .95 * math.sin(a), 0) @ Rz(a + PI / 2)) for a in (0, PI / 2, PI, 3 * PI / 2)]; return g
def pbox_(): g = G(); g.rb((-.45, -.25, .08), (.45, .25, 1.35), .02, 'metal', 'putty'); g.b((-.5, -.3, 0), (.5, .3, .10), 'concrete_in', 'grey'); g.b((-.005, -.253, .15), (.005, -.25, 1.3), 'metal', 'dgrey'); g.b((-.12, -.262, .7), (-.08, -.25, .85), 'metal', 'dgrey'); return g
# ---------------------------------------------------------------- 자동차
def car(kind='sedan', lod=0):
    """앞 = -y. 차체는 단면을 길이 방향으로 이어 만든다."""
    S_ = dict(sedan=dict(L=4.7, w=.90, belt=.93, roof=1.44, hood=(.70, .90), cab=(-1.05, 1.62, -.30, .98), tr=.98, wh=(-1.42, 1.40), r=.325, z0=.20),
              suv=dict(L=4.6, w=.93, belt=1.05, roof=1.68, hood=(.86, 1.04), cab=(-1.02, 2.12, -.42, 1.78), tr=1.06, wh=(-1.38, 1.36), r=.355, z0=.24),
              mini=dict(L=3.6, w=.80, belt=.95, roof=1.50, hood=(.72, .94), cab=(-1.05, 1.72, -.45, 1.42), tr=.97, wh=(-1.18, 1.20), r=.285, z0=.18),
              van=dict(L=5.1, w=.99, belt=1.12, roof=1.95, hood=(.88, 1.10), cab=(-1.75, 2.46, -1.05, 2.30), tr=1.13, wh=(-1.62, 1.55), r=.34, z0=.22))[kind]
    g = G(); L, W, z0, bl, hz_ = S_['L'], S_['w'], S_['z0'], S_['belt'], S_['hood']; h = L / 2; ya, yb, yc, yd = S_['cab']; ny = 22 if lod == 0 else 9; P = CARP
    def top(y):                                              # 차체 윗선(보닛/트렁크)
        if y < ya: t = (y + h) / (ya + h); return hz_[0] + (hz_[1] - hz_[0]) * min(1, t * 1.6) ** .6 + .02 * math.sin(PI * t)
        if y > yb: t = (y - yb) / (h - yb + 1e-6); return S_['tr'] - .05 * t * t
        return bl
    def wid(y): e = abs(y) / h; return W * (1 - .16 * max(0, (e - .62) / .38) ** 2.2)
    def bot(y): e = abs(y) / h; return z0 + .10 * max(0, (e - .86) / .14) ** 2
    ys = np.linspace(-h, h, ny); nr = [(-.0, 0.), (.90, .0), (1.0, .14), (1.012, .45), (.985, .80), (.93, .97), (.80, 1.0), (.40, 1.015), (0, 1.02)]; V, N_ = [], []
    ring = []
    for y in ys:
        w, b, t = wid(y), bot(y), top(y); ring.append([(q[0] * w, y, b + (t - b) * q[1]) for q in nr])
    R = np.array(ring)
    for s in (-1, 1):
        A = R.copy(); A[:, :, 0] *= s; du = np.gradient(A, axis=0); dv = np.gradient(A, axis=1); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9; o = A - [0, 0, .6]; n *= np.sign((n * o).sum(2, keepdims=True) + 1e-9); m, k = A.shape[:2]; i, j = np.meshgrid(np.arange(m - 1), np.arange(k - 1), indexing='ij'); a = (i * k + j).ravel(); F = np.concatenate([np.stack([a, a + k, a + k + 1], 1), np.stack([a, a + k + 1, a + 1], 1)]); f0 = np.cross(A.reshape(-1, 3)[F[:, 1]] - A.reshape(-1, 3)[F[:, 0]], A.reshape(-1, 3)[F[:, 2]] - A.reshape(-1, 3)[F[:, 0]]); fl = (f0 * n.reshape(-1, 3)[F].mean(1)).sum(1) < 0; F[fl] = F[fl][:, ::-1]; lowr = np.isin(F.min(1) % k, [0]); g.add(A.reshape(-1, 3), n.reshape(-1, 3), np.tile([[0, 0]], (m * k, 1)), F[~lowr], c('plastic', P)); g.add(A.reshape(-1, 3), n.reshape(-1, 3), np.tile([[0, 0]], (m * k, 1)), F[lowr], c('plastic', 'black'))
    for y, nn in ((-h, (0, -1, 0)), (h, (0, 1, 0))):          # 앞뒤 마감면
        q = R[0 if y < 0 else -1]; full = np.r_[q, q[::-1] * [-1, 1, 1]]; ctr = full.mean(0); m = len(full); I = np.array([(0, i + 1, (i + 1) % m + 1) for i in range(m)]); pp = np.r_[[ctr], full]; f0 = np.cross(pp[I[2, 1]] - pp[0], pp[I[2, 2]] - pp[0]); I = I if np.dot(f0, nn) > 0 else I[:, ::-1]; g.add(pp, nn, np.zeros((m + 1, 2)), I, c('plastic', P))
    # 객실(유리집): 아래 테두리(허리선) -> 지붕 테두리
    rf = S_['roof']; wb, wr = W * .955, W * .74; ry0, ry1 = yc, yd; nh = 5 if lod == 0 else 3; prof = [(0., 0.), (.45, .035), (.80, .045), (.95, .03), (1., 0.)][:: (1 if lod == 0 else 2)]
    def rim(t, bulge=0.): w = wb + (wr - wb) * t + bulge; return w, ya + (ry0 - ya) * t, yb + (ry1 - yb) * t, bl - .02 + (rf - .07 - bl + .02) * t
    for a, b in zip(prof[:-1], prof[1:]):
        w0, f0, r0, h0 = rim(a[0], a[1]); w1, f1, r1, h1 = rim(b[0], b[1])
        for s in (-1, 1):
            nn = np.array([s, 0, .35]); g.add([(s * w0, f0 + .10, h0), (s * w0, r0 - .08, h0), (s * w1, r1 - .08, h1), (s * w1, f1 + .10, h1)], nn / np.linalg.norm(nn), [(0, 0)] * 4, [(0, 1, 2), (0, 2, 3)] if s > 0 else [(2, 1, 0), (3, 2, 0)], c('plastic', 'black', 5))
        for y0_, y1_, s, sl in ((f0, f1, -1, (ry0 - ya)), (r0, r1, 1, (yb - ry1))):
            nn = np.array([0, s * (rf - bl), abs(sl)]); nn /= np.linalg.norm(nn); e0, e1 = w0 - .08, w1 - .08; X = np.linspace(-1, 1, 5); bw = lambda u: s * .07 * (1 - u * u)
            for u, v in zip(X[:-1], X[1:]): q = [(u * e0, y0_ + bw(u), h0), (v * e0, y0_ + bw(v), h0), (v * e1, y1_ + bw(v), h1), (u * e1, y1_ + bw(u), h1)]; g.add(q, nn, [(0, 0)] * 4, [(0, 1, 2), (0, 2, 3)] if s < 0 else [(2, 1, 0), (3, 2, 0)], c('plastic', 'black', 5))
    w1, f1, r1, h1 = rim(1.); g.rb((-w1 - .01, f1 - .03, h1 - .03), (w1 + .01, r1 + .03, rf), .065, 'plastic', P, bottom=False)
    for s in (-1, 1):                                         # 기둥
        for (y0_, y1_), pw in (((ya + .06, f1 + .04), .07), ((yb - .05, r1 - .04), .09), (((ya + yb) / 2 - .02, (f1 + r1) / 2), .055)): a = np.array([s * (wb + .028), y0_, bl - .02]); b = np.array([s * (w1 + .018), y1_, h1 + .01]); m = (a + b) / 2 + [s * .030, 0, 0]; [g.y(p, q, pw * .55, 'plastic', P if pw > .06 else 'black', 6, None, False) for p, q in ((a, m), (m, b))]
        if lod == 0:
            for y in ((ya + yb) / 2 - .02, ya + .32, yb - .30): pass
            g.rb((s * (W + .02) if s > 0 else -W - .22, ya + .12, bl + .02), (W + .22 if s > 0 else -W - .02, ya + .27, bl + .16), .03, 'plastic', P); [g.b((s * W * 1.008 - .006, y, bl - .17), (s * W * 1.008 + .006, y + .20, bl - .14), 'metal', 'silver') for y in ((ya + yb) / 2 - .36, (ya + yb) / 2 + .55)]; [g.b((s * W * 1.006 - .004, y - .004, z0 + .16), (s * W * 1.006 + .004, y + .004, bl - .03), 'plastic', 'black') for y in (ya + .28, (ya + yb) / 2, min(yb - .22, S_['wh'][1] - .28))]
    r = S_['r']                                              # 바퀴
    for y in S_['wh']:
        for s in (-1, 1):
            x = s * (W - .02); g.y((x - s * .30, y, r + .02), (x + s * .012, y, r + .02), r + .055, 'plastic', 'black', 16 if lod == 0 else 9); g.y((x - s * .20, y, r), (x + s * .022, y, r), r, 'plastic', 'char', 18 if lod == 0 else 9)
            if lod == 0:
                g.y((x + s * .02, y, r), (x + s * .026, y, r), r * .68, 'metal', 'silver', 16); [g.b((x + s * .026, -.022, .05), (x + s * .036, .022, r * .64), 'metal', 'offwhite', M=T(0, y, r) @ Rx(q)) for q in np.linspace(0, 2 * PI, 6)[:-1]]; g.y((x + s * .026, y, r), (x + s * .040, y, r), .055, 'metal', 'dgrey', 8)
            else: g.y((x + s * .02, y, r), (x + s * .028, y, r), r * .66, 'metal', 'silver', 8)
    yf, yr = -h - .004, h + .004; wl = wid(-h); t0 = top(-h)     # 등, 그릴, 번호판
    for s in (-1, 1): g.rb((s * wl * .62 - .17, yf - .015, t0 - .20), (s * wl * .62 + .17, yf + .10, t0 - .07), .025, 'plastic', 'white'); g.rb((s * wl * .66 - .15, yr - .10, top(h) - .24), (s * wl * .66 + .15, yr + .015, top(h) - .08), .025, 'plastic', 'red')
    g.b((-wl * .42, yf - .010, t0 - .21), (wl * .42, yf + .02, t0 - .09), 'plastic', 'black'); g.b((-wl * .70, yf - .012, z0 + .10), (wl * .70, yf + .02, z0 + .24), 'plastic', 'black'); g.b((-wl * .8, yr - .02, z0 + .08), (wl * .8, yr + .012, z0 + .22), 'plastic', 'black')
    k = dict(sedan=0, suv=1, mini=2, van=3)[kind]
    for q, (y, sg, z) in enumerate(((yf - .014, -1, z0 + .27), (yr + .014, 1, z0 + .36))): i = (k * 2 + q) % 8; u0, v1 = .5 + i % 2 * .25, 1 - (342 + i // 2 * 64) / 1024; g.q((-sg * -.26, y), (-sg * .26, y), z, z + .115, d(OFLAG), uv=(u0 + .002, v1 - .061, u0 + .248, v1 - .001))
    return g
def bus():
    g = G(); W, L, H = 1.05, 7.0, 2.75; g.rb((-W, -L / 2, .32), (W, L / 2, H), .10, 'plastic', 'seatgreen'); g.b((-W * 1.002, -L / 2 + .9, 1.25), (W * 1.002, L / 2 - .3, 2.25), 'plastic', 'black', 'zZyY', f=5); g.b((-W * .92, -L / 2 - .004, 1.15), (W * .92, -L / 2, 2.35), 'plastic', 'black', 'Y', f=5); g.b((-W * .8, L / 2, 1.4), (W * .8, L / 2 + .004, 2.2), 'plastic', 'black', 'y', f=5); g.b((-W * 1.003, -L / 2 + .15, .95), (W * 1.003, L / 2 - .1, 1.12), 'plastic', 'white', 'zZyY'); g.b((-W * .7, -L / 2 - .02, 2.42), (W * .7, -L / 2, 2.66), 'plastic', 'char', 'Y')
    for y in (-L / 2 + 1.25, L / 2 - 1.45):
        for s in (-1, 1): x = s * (W - .02); g.y((x - s * .3, y, .42), (x + s * .012, y, .42), .47, 'plastic', 'black', 16); g.y((x - s * .2, y, .40), (x + s * .024, y, .40), .40, 'plastic', 'char', 18); g.y((x + s * .02, y, .40), (x + s * .03, y, .40), .24, 'metal', 'silver', 14)
    for s in (-1, 1): g.rb((s * .75 - .16, -L / 2 - .03, .62), (s * .75 + .16, -L / 2 + .05, .82), .03, 'plastic', 'white'); g.rb((s * .85 - .10, L / 2 - .05, .7), (s * .85 + .10, L / 2 + .03, 1.1), .03, 'plastic', 'red')
    return g
ODEC = {'totem': 1}
OP = dict(lampA=lampA, lampB=lampB, benchw=benchw, benchs=benchs, bins=bins, bollard=bollard, oboard=oboard, bikeb=lambda: bike('blue'), biker=lambda: bike('red'), bikew=lambda: bike('offwhite'), kick=kick, kicky=lambda: kick('yellow'), hydr=hydr, mirr=mirr, s30=lambda: tsign(0), snop=lambda: tsign(1), scross=lambda: tsign(3, False), spark=lambda: tsign(4, False), ssmoke=lambda: tsign(9, False), scctv=lambda: tsign(10, False), guide0=lambda: guide(0), guide1=lambda: guide(1), guide2=lambda: guide(2), guide3=lambda: guide(3), **{f'ban{k}': (lambda k=k: bannerp(k)) for k in range(8)}, busstop=busstop, flag0=lambda: flagp(0), flag1=lambda: flagp(1), flag2=lambda: flagp(2), totem=totem, plate=plate, parasol=parasol, pbox=pbox_, vend=lambda: vending(0), car0=lambda: car('sedan'), car1=lambda: car('suv'), car2=lambda: car('mini'), car3=lambda: car('van'), bus=bus)
OL = dict(car0=lambda: car('sedan', 1), car1=lambda: car('suv', 1), car2=lambda: car('mini', 1), car3=lambda: car('van', 1))
if __name__ == '__main__':
    for k, f in OP.items(): a = f(); print(k, a.tris, end=' | ')
    for k, f in OL.items(): print(k, 'lod1', f().tris, end=' | ')
