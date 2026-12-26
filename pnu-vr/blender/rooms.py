"""방 모듈. 좌표: x = 복도 방향 0..W, y = 0(복도 벽) .. D(외벽), z = 바닥 0, 천장 2.7, 층고 3.6.
sh = 라이트맵을 쓰는 껍데기, fu = 정점 조명 가구, fr = 복도 쪽에서 보이는 앞벽.
K(CUSTOM0) = (닻 x, 닻 y, 차트 번호, 0): 방 크기가 달라지면 닻만 옮기고 물건 모양은 유지한다."""
from furn import *
import slots
HC, BHN = 2.7, 3.6
FS = 0        # 껍데기(라이트맵)  1 가구(정점)  2 발광 등  3 발광 화면  4 복도 쪽(해석적 조명)  6 거울  7 표지(방 이름/번호)
V3 = lambda *a: np.array(a, float)
class Room:
    dens = 20.
    def __init__(s, W, D, back=True, H=HC): s.W, s.D, s.H = W, D, H; s.sh, s.fu, s.fr = G(), G(), G(); s.charts = []; s.blk = []; s.doors = []; s.opens = []; s.back = back; s.lamps = []; s.zs = 0; s.vis = 0; s.tile = None; s.nm = 0; s.rail = []; s.bx = [i * 4. for i in range(int(round(W / 4)) + 1)]
    # --- 껍데기 판: o + u*a + v*b, 법선 = u x v
    def rect(s, o, u, v, l, p='none', hole=(), dens=None, mb=None, f=FS, anc=None, uo=0., vo=0.):
        o, u, v = V3(*o), V3(*u), V3(*v); lu, lv = np.linalg.norm(u), np.linalg.norm(v); mb = s.sh if mb is None else mb; ch = -1
        if f == FS: ch = len(s.charts); s.charts.append((lu, lv, dens or s.dens))
        X = sorted({0., lu, *[min(lu, max(0, h[0])) for h in hole], *[min(lu, max(0, h[1])) for h in hole]}); Y = sorted({0., lv, *[min(lv, max(0, h[2])) for h in hole], *[min(lv, max(0, h[3])) for h in hole]}); n = np.cross(u, v); n /= np.linalg.norm(n)
        for a, b in zip(X[:-1], X[1:]):
            run = []
            for c_, e in zip(Y[:-1], Y[1:]):
                if any(h[0] < (a + b) / 2 < h[1] and h[2] < (c_ + e) / 2 < h[3] for h in hole): run.append(None); continue
                if run and run[-1]: run[-1][1] = e
                else: run.append([c_, e])
            for r in run:
                if not r: continue
                q = [(a, r[0]), (b, r[0]), (b, r[1]), (a, r[1])]; P = np.array([o + u / lu * x + v / lv * y for x, y in q]); K = np.c_[P[:, :2], np.full(4, ch), np.zeros(4)]
                if anc is not None:
                    for k in range(4):
                        for cx, hw in anc:
                            if abs(P[k, 0] - cx) < hw + .1: K[k, 0] = cx
                mb.add(P, n, np.array(q) + [uo, vo], [(0, 1, 2), (0, 2, 3)], c(l, p, f), np.array(q), K)
        return ch
    def put(s, g, x, y, a=0, z=0, blk=True, mb=None, fl=None, sc=None):
        M = T(x, y, z) @ Rz(np.radians(a)); M = M @ S(sc) if sc else M; d0 = dict(g.arrays()); d0['cus'] = np.tile([x, y, -1, 0], (len(d0['pos']), 1)).astype(float)
        if fl is not None: d0['col'] = d0['col'].copy(); k = np.isclose(d0['col'][:, 1] * 255, 1); d0['col'][k, 1] = fl / 255.
        (s.fu if mb is None else mb).merge(d0, M)
        if blk:
            q = xf(M, d0['pos']); q = q[(q[:, 2] < 1.6) & (q[:, 2] > .05)]
            if len(q): s.blk.append((q[:, 0].min(), q[:, 1].min(), q[:, 0].max(), q[:, 1].max()))
    def g(s, fn, blk=False):
        """제자리 형상(닻 = 형상 중심)"""
        g = G(); fn(g); d0 = g.arrays(); P = d0['pos']; m = (P.min(0) + P.max(0)) / 2; d0['cus'] = np.tile([m[0], m[1], -1, 0], (len(P), 1)).astype(float); s.fu.merge(d0)
        if blk: s.blk.append((*P.min(0)[:2], *P.max(0)[:2]))
    def lampgrid(s, xs=None, ys=None, w=1.2, h=.3, z=None):
        z = s.H if z is None else z; xs = [4 * i + 2. for i in range(int(round(s.W / 4)))] if xs is None else xs; ys = [s.D * .28, s.D * .72] if ys is None else ys
        for x in xs:
            for y in ys: s.lamp(x, y, w, h, z)
    def lamp(s, x, y, w=1.2, h=.3, z=None):
        z = s.H if z is None else z; g = G(); g.b((-w / 2 - .025, -h / 2 - .025, z - .012), (w / 2 + .025, h / 2 + .025, z), 'plastic', 'white', 'Z'); g.b((-w / 2, -h / 2, z - .014), (w / 2, h / 2, z - .012), 'plastic', 'lampw', 'xXyYZ', f=2); s.put(g, x, y, blk=False); s.lamps.append((x - w / 2, y - h / 2, x + w / 2, y + h / 2, z - .015))
    # --- 기본 방
    def shell(s, floor='f_room', wall='f_wall', wl='wall', ceil='ceiling', cp='none', dado=None, side=(1, 1), x0=.06, y0=.16, yb=.30, base=True, fl=None, frontwall=True, hole=()):
        W, D, H = s.W, s.D, s.H; x1, y1 = W - x0, D - yb; L = x1 - x0; B = y1 - y0; mats = lambda nm: (('vinyl', nm) if nm.startswith('f_') else (nm, 'none')); fm = fl or mats(floor)
        s.rect((x0, y0, 0), (L, 0, 0), (0, B, 0), *fm, uo=x0, vo=y0)
        if ceil: s.rect((x0, y1, H), (L, 0, 0), (0, -B, 0), ceil, cp, dens=s.dens * .5, uo=x0, vo=-y1)
        A = [(cx, w / 2) for cx, w, *_ in s.doors + s.opens]; hl = [(x1 - cx - w / 2, x1 - cx + w / 2, -1, h) for cx, w, h, *_ in s.doors + s.opens]
        if frontwall: s.rect((x1, y0, 0), (-L, 0, 0), (0, 0, H), wl, wall, hole=[*hl, *hole], anc=A)
        for k, (o, u) in enumerate((((x0, y0, 0), (0, B, 0)), ((x1, y1, 0), (0, -B, 0)))):
            if side[k]: s.rect(o, u, (0, 0, H), wl, wall)
        if s.back: s.bw = s.rect((x0, y1, 0), (L, 0, 0), (0, 0, H), wl, wall, hole=[(4 * i + .4 - x0, 4 * i + 3.6 - x0, .9, 2.75) for i in range(int(round(W / 4)))] if s.back == 1 else (), mb=(s.bk if hasattr(s, 'bk') else s.__dict__.setdefault('bk', G())))
        if base:
            for k, x in ((0, x0), (1, x1)):
                if side[k]: s.fu_strip((x, y0), (x, y1), .09, 1 if k == 0 else -1)
            cur = x0
            for cx, w, *_ in sorted(s.doors + s.opens): s.fu_strip((cur, y0), (cx - w / 2 - .05, y0), .09, 0); cur = cx + w / 2 + .05
            s.fu_strip((cur, y0), (x1, y0), .09, 0)
        for cx, w, h, *_ in [] if frontwall else s.opens:   # 넓은 개구부의 위·옆: 방 쪽을 보는 벽(앞벽 조각에는 복도 쪽 면뿐이다)
            a, b = cx - w / 2, cx + w / 2; xs = np.linspace(a, b, max(2, round(w / 1.4) + 1)); F = [(p, q, 0, h) for p, q in ((x0, a), (b, x1))] + ([(p, q, h, H) for p, q in ((x0, a), *zip(xs[:-1], xs[1:]), (b, x1))] if h < H - .01 else []); g = G()
            for p, q, z0, z1 in F:
                if q - p > .004: g.face([(p, y0, z0), (q, y0, z0), (q, y0, z1), (p, y0, z1)], c(wl, wall), (0, 1, 0))
            d0 = g.arrays(); P = d0['pos']; n_ = len(P); d0['cus'] = np.c_[np.where(np.minimum(abs(P[:, 0] - a), abs(P[:, 0] - b)) < 1e-6, cx, P[:, 0]), np.full(n_, y0), np.full(n_, -1), np.zeros(n_)]; s.fu.merge(d0)
    def fu_strip(s, a, b, h, side):
        """걸레받이"""
        a, b = np.array(a, float), np.array(b, float); 
        if np.hypot(*(b - a)) < .05: return
        n = np.array([[0, 1], [1, 0]][abs(side)], float) * (1 if side >= 0 else -1); n = n * .012; m = 6; g = G()
        for i in range(m):
            p, q = a + (b - a) * i / m, a + (b - a) * (i + 1) / m; g.face([(*(p + n), 0), (*(q + n), 0), (*(q + n), h), (*(p + n), h)], c('plastic', 'f_base'), (*n, 0))
        g.face([(*(a), h), (*(b), h), (*(b + n), h), (*(a + n), h)], c('plastic', 'f_base'), (0, 0, 1)); d0 = g.arrays(); d0['cus'] = np.c_[d0['pos'][:, :2], np.full(len(d0['pos']), -1), np.zeros(len(d0['pos']))]; s.fu.merge(d0)
    # --- 복도 쪽 앞벽
    def front(s, dado=True, wall='f_wall', kick=True, win=(), deco=(), sign=True, glass=False):
        """win: 복도창 (x0,x1,z0,z1). deco: (부품, x, z?) 복도 벽에 거는 것"""
        W, H, t = s.W, s.H, .16; D_ = s.doors + s.opens; A = [(cx, w / 2) for cx, w, *_ in D_]; hl = [(cx - w / 2, cx + w / 2, -1, h) for cx, w, h, *_ in D_] + list(win); zd = 1.15
        if dado: s.rect((0, 0, 0), (W, 0, 0), (0, 0, zd), 'wall', 'f_dado', hole=hl, mb=s.fr, f=4, anc=A); s.rect((0, 0, zd), (W, 0, 0), (0, 0, H - zd), 'wall', wall, hole=[(a, b, c_ - zd, e - zd) for a, b, c_, e in hl], mb=s.fr, f=4, anc=A, vo=zd)
        else: s.rect((0, 0, 0), (W, 0, 0), (0, 0, H), 'wall', wall, hole=hl, mb=s.fr, f=4, anc=A)
        def loc(cx, fn):
            g = G(); fn(g); d0 = g.arrays(); d0['cus'] = np.tile([cx, 0, -1, 0], (len(d0['pos']), 1)).astype(float); d0['col'][np.isclose(d0['col'][:, 1] * 255, 1), 1] = 4 / 255.; s.fr.merge(d0, T(cx, 0, 0))
        cur = 0.
        for cx, w, *_ in sorted(D_) + [(W + 9, 18.)]:       # 걸레받이
            a, b = cur, min(W, cx - w / 2 - .05); cur = cx + w / 2 + .05
            if b - a > .05: s.rect((a, -.012, 0), (b - a, 0, 0), (0, 0, .10), 'plastic', 'f_base', mb=s.fr, f=4); s.rect((a, -.012, .10), (b - a, 0, 0), (0, .012, 0), 'plastic', 'f_base', mb=s.fr, f=4)
        for cx, w, h, ty, *_ in s.doors:
            fp = 'f_frame'
            def fr(g, w=w, h=h):
                x = w / 2
                for a, b in (((-x - .05, -.02, 0), (-x + .02, t + .02, h + .05)), ((x - .02, -.02, 0), (x + .05, t + .02, h + .05)), ((-x + .02, -.02, h - .02), (x - .02, t + .02, h + .05))): g.b(a, b, 'plastic', fp)
                g.b((-x + .02, 0, 0), (x - .02, t, .012), 'metal', 'frame', 'zxX')
            loc(cx, fr)
            if sign: loc(cx, lambda g, w=w: (g.b((w / 2 + .14, -.012, 1.52), (w / 2 + .44, 0, 1.76), 'plastic', 'white', 'Y'), g.q((w / 2 + .15, -.0125), (w / 2 + .43, -.0125), 1.53, 1.75, d(DSIGN, 7)), g.b((w / 2 + .14, -.013, 1.505), (w / 2 + .44, 0, 1.52), 'plastic', 'pnublue', 'Y')))
        for cx, w, h, *_ in s.opens:                          # 문 없는 개구부: 벽 두께
            loc(cx, lambda g, w=w, h=h: (g.face([(-w / 2, 0, 0), (-w / 2, t, 0), (-w / 2, t, h), (-w / 2, 0, h)], c('wall', wall), (1, 0, 0)), g.face([(w / 2, 0, 0), (w / 2, t, 0), (w / 2, t, h), (w / 2, 0, h)], c('wall', wall), (-1, 0, 0)), g.face([(-w / 2, 0, h), (w / 2, 0, h), (w / 2, t, h), (-w / 2, t, h)], c('wall', wall), (0, 0, -1)) if h < s.H - .01 else None, g.face([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, t, 0), (-w / 2, t, 0)], c('vinyl', 'f_corr'), (0, 0, 1))))
        for a, b, z0, z1 in win:
            def wf(g, a=a, b=b, z0=z0, z1=z1):
                x = (b - a) / 2
                for p, q in (((-x, -.015, z0 - .04), (x, t + .01, z0)), ((-x, -.015, z1), (x, t + .01, z1 + .04)), ((-x - .04, -.015, z0 - .04), (-x, t + .01, z1 + .04)), ((x, -.015, z0 - .04), (x + .04, t + .01, z1 + .04))): g.b(p, q, 'plastic', 'f_frame')
                for k in range(1, max(1, int(2 * x / 1.1))): xx = -x + 2 * x * k / max(1, int(2 * x / 1.1)); g.b((xx - .02, .05, z0), (xx + .02, .10, z1), 'plastic', 'f_frame')
                if not glass: g.q((-x, .08), (x, .08), z0, z1, d(DMISC, 1), uv=cell(11))
            loc((a + b) / 2, wf)
            if not glass:                                      # 방 안에서도 보이는 반투명 창
                bars = [((a - .04, z0 - .04), (b + .04, z0)), ((a - .04, z1), (b + .04, z1 + .04)), ((a - .04, z0), (a, z1)), ((b, z0), (b + .04, z1))] + [((a + (b - a) * k / n_ - .02, z0), (a + (b - a) * k / n_ + .02, z1)) for n_ in [max(1, int((b - a) / 1.1))] for k in range(1, n_)]
                s.g(lambda g, a=a, b=b, z0=z0, z1=z1, bars=bars: (g.q((b, t + .004), (a, t + .004), z0, z1, d(DMISC, 1), uv=cell(11)), [g.b((p[0], t, p[1]), (q[0], t + .018, q[1]), 'plastic', 'f_frame', 'y') for p, q in bars]))
        for it in deco: g, x, *r = it; s.put(g, x, -.002 if len(r) < 2 else r[1], r[2] if len(r) > 2 else 0, r[0] if r else 0, blk=False, mb=s.fr, fl=4)
    def finish(s): s.lamps = s.lamps; return s
LR = 90; FWD = 0
def exit_sign(): g = G(); g.b((-.18, -.03, 2.28), (.18, 0, 2.46), 'plastic', 'white', 'Y'); u = cell(6); g.q((-.17, -.0305), (.17, -.0305), 2.29, 2.45, d(DMISC, 3), uv=u); return g
def swplate(): g = G(); g.q((-.05, -.004), (.05, -.004), 1.15, 1.25, d(DMISC), uv=cell(10)); return g
# ================================================================ 모듈
def lecture(n, D, T2=False, kind='white', seed=0, nt=None):
    W = 4. * n; s = Room(W, D); s.doors = [(1.25, .95, 2.1, 'a', -1), (W - 1.25, .95, 2.1, 'a', 1)] if n < 4 else [(1.5, 1.6, 2.1, 'b', 0), (W - 1.5, 1.6, 2.1, 'b', 0)]; s.shell('f_room'); s.lampgrid()
    y = (D - .14) / 2 + .0; bw = 3.6 if D > 6.5 else 3.0; s.put(board(bw, kind), .06, y, 90, blk=False); s.put(pscreen(2.1), .10, y + bw / 2 - 1.1 + .35, 90, blk=False); s.put(lectern(), 1.25, y - bw / 2 + .45, -90); s.put(clock(), .065, y, 90, 2.38, blk=False); s.put(projector(), 3.3, y + .4, 90, HC, blk=False)
    s.g(lambda g: g.rb((.06, y - bw / 2 - .4, 0), (2.0 if n > 2 else 1.75, y + bw / 2 + .3, .12), .01, 'veneer', 'walnut'), False) if D > 6.5 else None
    if n >= 3: nt = nt or (3 if D > 6.5 else 2); tw = 1.4 if 6.5 < D < 7.4 and nt == 3 else 1.65; gap = ((D - .46) - nt * tw) / (nt + .6); ys = [.16 + gap * .8 + tw / 2 + i * (tw + gap) for i in range(nt)]; x = 3.15; 
    if n >= 3:
        while x < W - 1.0:
            for yy in ys:
                s.put(desk2(tw), x, yy, 90)
                for q in (-1, 1): s.put(chair_s(), x + .46 + ((seed * 7 + int(x * 10) + q * 3 + int(yy * 5)) % 5) * .02, yy + q * tw / 4, 90 + ((int(x * 13 + yy * 7) + q) % 7 - 3) * 2, blk=False)
            x += 1.22
    else:
        ny = int((D - 1.0) / 1.02); x = 2.9
        while x < W - .7:
            for i in range(ny): yy = .85 + (D - 1.95) * i / max(1, ny - 1); s.put(desk_s(), x, yy, 90); s.put(chair_s(), x + .40, yy, 90 + ((int(x * 13) + i * 5) % 9 - 4) * 2, blk=False)
            x += 1.05
    s.put(noticeb(1.8 if D > 6 else 1.4, seed + 3), W - .06, y, -90, blk=False); s.put(cassette(), W * .33 if n > 2 else W * .55, D * .5, 0, HC, blk=False); s.put(cassette(), W * .75, D * .5, 0, HC, blk=False) if n > 2 else None; s.put(bin2(), W - 2.3, .36, 180) if n > 2 else None; s.put(swplate(), 2.05, .165, 180, blk=False)
    s.front(win=[(3.0, 5.2, 1.75, 2.35), (W - 5.2, W - 3.0, 1.75, 2.35)] if n > 2 else [(2.9, W - 2.9, 1.75, 2.35)], deco=[(noticeb(2.0, seed + 9, .9), W / 2)] if n > 2 else ()); s.nm = 0 if n == 3 else 1 if n == 2 else 2; return s
def seminar(D):
    s = Room(8, D); s.doors = [(1.25, .95, 2.1, 'a', -1)]; s.shell('f_room'); s.lampgrid(); y = D / 2; L = 4.4
    for i in (-1, 1):
        for j in (-1, 1): s.put(table(L / 2, .75, .73, 'veneer', 'oakl'), 4.4 + i * L / 4, y + j * .38)
    for k in range(4): x = 4.4 - L / 2 + .55 + k * 1.1; s.put(chair_o('seatgrey', False), x, y - 1.10, (k * 37 % 21) - 10, blk=False); s.put(chair_o('seatgrey', False), x, y + 1.10, 180 + (k * 53 % 25) - 12, blk=False)
    s.put(chair_o('seatgrey', False), 4.4 + L / 2 + .45, y, 90, blk=False); s.put(board(2.4), .06, y, 90, blk=False); s.put(tv(1.4, 0), 7.94, y, -90, blk=False); s.put(shelf_b(.9, 1.9, .3, 5, 4), 7.2, .33, 180); s.put(plant(1), 7.5, D - .75); s.put(papers(1), 3.6, y - .4, 0, .73, blk=False); s.put(papers(2), 5.2, y + .35, 150, .73, blk=False); s.put(cassette(), 4, D * .5, 0, HC, blk=False); s.front(win=[(3.0, 6.0, 1.75, 2.35)], deco=[(poster(5), 6.9), (poster(1), 7.4)]); s.nm = 3; return s
def prof(D, seed=0):
    s = Room(4, D); s.doors = [(.95, .92, 2.1, 'a', -1)]; s.shell('f_room'); s.lampgrid(); n = 2 if D < 6.5 else 4
    for k in range(n): s.put(shelf_b(.9, 2.1, .32, 6, seed * 9 + k, ('oakl', 'walnut')[seed % 2]), .24, D - 1.0 - .45 - k * .92, 90)
    yd = D - 1.75; s.put(desk_o(1.6, .75, 'deskgrey' if seed else 'oakl', False), 2.55, yd, 180); s.put(monitor(2 + seed, .58), 2.35, yd - .12, 180, .73, blk=False); s.put(monitor(4, .52), 2.98, yd - .06, 160, .73, blk=False); s.put(keyset(), 2.5, yd + .16, 180, .73, blk=False); s.put(phone(), 1.95, yd + .05, 170, .73, blk=False); s.put(papers(seed), 3.15, yd + .2, 170, .73, blk=False); s.put(tower(), 3.6, yd - .1, 180); s.put(chair_o('char', True, True), 2.5, yd + .72, 172, blk=False)
    if D < 6.5: s.put(tround(.42), 2.95, 1.75); s.put(chair_o('seatgrey', False), 2.95, 1.05, 8, blk=False); s.put(chair_o('seatgrey', False), 2.95, 2.5, 175, blk=False)
    else: s.put(sofa(2, 'char' if seed else 'brown'), 3.50, 2.1, -90); s.put(table(1.0, .55, .42, 'veneer', 'walnut'), 2.55, 2.1, 90); s.put(sofa(1, 'char' if seed else 'brown'), 1.65, 2.1, 90); s.put(papers(7), 2.5, 2.0, 40, .42, blk=False)
    s.put(filecab(.85, 1.85), 3.45, .42, 180) if D >= 6.5 else s.put(fridge(), 3.62, .45, 180); s.put(plant(seed % 3), 3.55, D - .68); s.put(cassette(), 2.0, D * .5, 0, HC, blk=False); s.put(clock(), 3.94, D * .62, -90, 2.15, blk=False); s.g(lambda g: (g.y((1.85, .45, 0), (1.85, .45, 1.75), .015, 'metal', 'char', 6), [g.y((1.85, .45, 1.72), (1.85 + .13 * math.cos(a), .45 + .13 * math.sin(a), 1.80), .008, 'metal', 'char', 5) for a in (0, 1.6, 3.1, 4.7)], g.lathe([(.17, 0), (.17, .02), (0, .03)], 'metal', 'char', 12, (1.85, .45, 0)), g.rb((1.74, .36, .95), (1.93, .52, 1.70), .06, 'fabric', 'navy')))
    s.front(deco=[(poster((seed * 5 + 4) % 16, .3, .42, 1.5), 2.6)] if seed % 2 == 0 else ()); s.nm = 4; return s
def grad(D):
    s = Room(8, D); s.doors = [(1.25, .95, 2.1, 'a', -1)]; s.shell('f_room'); s.lampgrid(); k = 0
    for y, a in ((D - .85, 0), (D * .5 + .42 if D < 6.5 else D * .5 + .36, 180), (D * .5 - .42 if D < 6.5 else D * .5 - .36, 0)):
        for x in ((1.9, 3.45, 5.0, 6.55) if D > 6.5 or a == 0 and y > 4 else (3.9, 5.4, 6.9)):
            if D < 6.5 and y < D - 1 and a == 0: continue
            sg = 1 if a == 0 else -1; s.put(desk_o(1.45, .7), x, y, a); s.put(monitor((2, 4, 5)[k % 3], .54), x - .1 * sg, y + .12 * sg, a + (k * 17 % 13) - 6, .73, blk=False); s.put(keyset(), x - .05 * sg, y - .16 * sg, a, .73, blk=False); s.put(tower(), x - .5 * sg, y + .05, a, 0, blk=False); s.put(papers(k), x + .45 * sg, y - .05 * sg, a + k * 20, .73, blk=False); s.put(chair_o('char' if k % 3 else 'seatblue'), x, y - .62 * sg, a + (k * 41 % 40) - 20, blk=False); k += 1
    s.put(shelf_b(.9, 2.1, .3, 6, 21), 7.3, .34, 180); s.put(shelf_b(.9, 2.1, .3, 6, 22), 6.38, .34, 180); s.put(filecab(), 5.35, .40, 180); s.put(fridge(.5, 1.3), 4.55, .44, 180); s.put(purifier(), 4.0, .42, 180); s.put(board(1.8), .06, D * .55, 90, blk=False); s.put(plant(0, 1), 7.55, D * .5 if D > 6.5 else 1.4); s.put(bin2(), 2.7, .36, 180); s.put(cassette(), 4, D * .5, 0, HC, blk=False); s.front(win=[(3.2, 5.6, 1.75, 2.35)], deco=[(poster(11), 6.6), (poster(9), 7.1)]); s.nm = 5; return s
def wet(n, D):
    W = 4. * n; s = Room(W, D); s.doors = [(1.4, 1.5, 2.1, 'b', 0)]; s.shell('f_lab'); s.lampgrid()
    if n == 2:
        L = 3.0 if D > 6.5 else 2.4; s.put(labbench(L, True, 1), 3.9, D * .54, 90); s.put(hood(), 7.50, D * .38, -90); s.put(hood(1.2), 7.50, D * .38 + 1.55, -90) if D > 6.5 else None; [s.put(stool(), 3.9 + q * 1.05, D * .54 + y, 0, blk=False) for q in (-1, 1) for y in (-.7, .5)]; s.put(ktable(1.6) if False else table(1.6, .7, .85, 'plastic', 'char', 'white'), 1.0, D - .72); s.put(filecab(.9, 1.85, .42, 'offwhite'), .32, D * .45, 90); s.put(filecab(.9, 1.85, .42, 'offwhite'), .32, D * .45 + .95, 90); s.put(gascyl('pipe_g'), 6.6, .42); s.put(gascyl('bluegrey'), 6.95, .42); s.put(gascyl('orange'), 7.3, .42); s.put(fridge(.7, 1.75), 5.6, .46, 180); s.put(rackshelf(1.4, 2., .45, 3), 4.3, .42, 180)
        g = G(); [bottle(g, -.6 + k * .11, .1 * (k % 2), .85, 1.1, ('white', 'brown', 'sky')[k % 3]) for k in range(9)]; g.rb((.25, -.2, .85), (.65, .2, 1.2), .02, 'plastic', 'offwhite'); g.q((.28, -.201), (.62, -.201), .9, 1.12, d(DAPP), uv=cell(2)); s.put(g, 1.0, D - .72, 0, blk=False)
    else:
        for i in range(3): s.put(labbench(min(3.6, D - 2.6), True, 5 + i), 3.4 + i * 3.1, D * .54, 90); [s.put(stool(), 3.4 + i * 3.1 + q * 1.05, D * .54 + y, 0, blk=False) for q in (-1, 1) for y in (-1.2, -.4, .4, 1.2)]
        s.put(board(2.4), .06, D * .5, 90, blk=False); s.put(lectern(), 1.15, D * .5 + .8, -90); s.put(hood(), W - .5, D * .5, -90); s.put(filecab(.9, 1.85, .42, 'offwhite'), W - 1.0, .40, 180); s.put(filecab(.9, 1.85, .42, 'offwhite'), W - 1.95, .40, 180); s.put(projector(), 3.0, D / 2, 90, HC, blk=False)
    s.g(lambda g: (g.pipe([(2.6, .20, 0), (2.6, .20, 2.15), (2.6, .55, 2.15)], .02, 'metal', 'pipe_g', 6), g.lathe([(.12, 2.02), (.03, 2.10), (.02, 2.15)], 'plastic', 'pipe_y', 14, (2.6, .55, 0)), g.lathe([(.05, 1.0), (.14, 1.04), (.15, 1.07)], 'plastic', 'pipe_g', 14, (2.6, .42, 0)))); s.put(poster(9), .065 if n == 2 else W - .065, 1.2, 90 if n == 2 else -90, .1, blk=False); s.put(cassette(), W / 2, D * .5, 0, HC, blk=False)
    s.front(win=[(3.2, W - 1.2, 1.55, 2.35)], deco=[(poster(9), W - .6)]); s.nm = 6 if n == 2 else 7; return s
def elab(D):
    s = Room(8, D); s.doors = [(1.25, .95, 2.1, 'a', -1)]; s.shell('f_lab'); s.lampgrid(); 
    for i, x in enumerate((1.6, 3.5, 5.4)): s.put(ebench(1.8, i), x, D - .78); s.put(chair_o('char', False), x, D - 1.45, i * 23 - 20, blk=False)
    yy = D * .5 - .2; [s.put(ebench(1.8, 5 + i), 3.2 + i * 1.85, yy, 180) for i in range(2)]; [s.put(ebench(1.8, 8 + i), 3.2 + i * 1.85, yy - .80, 0) for i in range(2)] if D > 6.5 else None; [s.put(stool(), 3.0 + i * 1.8, yy + .75, blk=False) for i in range(2)]; s.put(rack(), 7.55, D - 1.0, -90); s.put(rack(1.6), 7.55, D - 1.75, -90); s.put(rackshelf(1.6, 2., .5, 4), 7.0, .44, 180); s.put(filecab(), 5.6, .40, 180); s.put(board(1.8), .06, D * .5, 90, blk=False); s.put(cassette(), 4, D * .5, 0, HC, blk=False); s.front(win=[(3.2, 5.6, 1.75, 2.35)], deco=[(poster(9), 6.8)]); s.nm = 8; return s
def mlab(D):
    s = Room(12, D); s.doors = [(1.6, 1.8, 2.1, 'b', 0)]; s.shell('f_lab', fl=('concrete_in', 'cool')); s.lampgrid(); s.put(cnc(), 9.9, D - 1.35); s.put(lathe_m(), 6.6, D - .95); s.put(lathe_m('bluegrey'), 3.4, D - .95); s.put(workbench(2.0, 1), 5.0, D * .48); s.put(workbench(2.0, 2), 7.4, D * .48); s.put(drillp(), 11.4, 1.3, -90); s.put(rackshelf(1.8, 2., .55, 7), 9.6, .46, 180); s.put(rackshelf(1.8, 2., .55, 8), 7.6, .46, 180); s.put(lockers(3, 'bluegrey'), 5.2, .42, 180); s.put(gascyl(), 11.5, 2.4); s.put(gascyl('bluegrey'), 11.5, 2.8); s.put(workbench(1.8, 5), .50, D * .62, 90)
    for x0, y0, x1, y1 in ((2.4, 1.55, 11, 1.62), (2.4, D - 1.95, 8.2, D - 1.88), (2.4, 1.55, 2.47, D - 1.9)): s.g(lambda g: g.flat(x0, y0, x1, y1, .003, c('plastic', 'yellow')))
    s.put(airduct(10, .2), 6.2, D * .75, 0, 2.42, blk=False); s.put(poster(9), .065, 1.4, 90, .1, blk=False); s.front(win=[(3.6, 8, 1.55, 2.35)]); s.nm = 9; return s
def comp(D):
    s = Room(12, D); s.doors = [(1.25, .95, 2.1, 'a', -1), (10.75, .95, 2.1, 'a', 1)]; s.shell('f_room'); s.lampgrid(); y = D / 2; s.put(board(2.4), .06, y - .6, 90, blk=False); s.put(pscreen(2.0), .10, y + 1.0, 90, blk=False); s.put(lectern(), 1.25, y - 1.7, -90); s.put(projector(), 3.3, y + .9, 90, HC, blk=False); nt = 3 if D > 6.5 else 2; tw = 1.8; gap = ((D - .46) - nt * tw) / (nt + .6); x = 3.1; k = 0
    while x < 11.2:
        for i in range(nt):
            yy = .16 + gap * .8 + tw / 2 + i * (tw + gap); s.put(desk2(tw, 'deskgrey', .65), x, yy, 90)
            for q in (-1, 1): s.put(monitor((5, 4, 2, 5)[k % 4], .50, k % 5 > 0), x - .12, yy + q * .45, 90, .73, blk=False); s.put(keyset(), x + .14, yy + q * .45 + .05, 90, .73, blk=False); s.put(chair_o('seatblue', False), x + .72, yy + q * .45, 90 + (k * 31 % 40) - 20, blk=False); k += 1
        x += 1.42
    s.put(rack(1.2), 11.6, .55, 180); s.put(cassette(), 4, y, 0, HC, blk=False); s.put(cassette(), 9, y, 0, HC, blk=False); s.front(win=[(3.0, 5.4, 1.75, 2.35), (6.6, 9.0, 1.75, 2.35)], deco=[(noticeb(1.0, 5, .8), 6.0)]); s.nm = 10; return s
def office(n, D, exe=False):
    W = 4. * n; s = Room(W, D); s.doors = [(1.25, .95, 2.1, 'a', -1)] if n == 2 else [(2.0, 1.6, 2.1, 'g', 0)]; s.shell('f_room'); s.lampgrid(); k = 0; s.put(counter(min(3., W * .3), 'wood', 'marble', 1.05), 3.6 if n > 2 else 3.7, 1.75 if D > 6 else 1.6)
    for y in ((D - 2.1, D - 2.85) if D > 6.5 else (D - 1.6,)):
        for x in np.arange(2.2 if n > 2 else 2.4, W - 1.6, 1.62):
            a = 180 if y == D - 2.1 or D <= 6.5 else 0; sg = -1 if a else 1; s.put(desk_o(1.5, .72), x, y, a); s.put(monitor((2, 3, 2)[k % 3], .54), x, y + .12 * sg, a, .73, blk=False); s.put(keyset(), x, y - .15 * sg, a, .73, blk=False); s.put(phone(), x - .52 * sg, y, a, .73, blk=False); s.put(papers(k), x + .45 * sg, y - .05 * sg, a, .73, blk=False); s.put(chair_o(), x, y - .65 * sg, a + (k * 29 % 30) - 15, blk=False); k += 1
    for i, x in enumerate(np.arange(W - 2.9, W - .4, .92)): s.put(filecab(.9, 1.85, .42, 'putty', i % 2 == 0), x, .40, 180)
    s.put(sofa(2, 'char'), .50, D - 1.5, 90) if D > 6.5 else None; s.put(plant(2), .5, D - .7); s.put(plant(0), W - .5, D - .7); s.put(purifier(), 2.35, .42, 180); g = G(); g.rb((-.32, -.32, 0), (.32, .32, 1.05), .02, 'plastic', 'offwhite'); g.rb((-.33, -.28, 1.05), (.33, .32, 1.18), .02, 'plastic', 'char'); g.q((-.05, -.325), (.28, -.325), .92, 1.02, d(DAPP, 3), uv=cell(7)); s.put(g, W - .5, D * .5, -90); s.put(clock(), W - .062, D * .55, -90, 2.2, blk=False); s.put(tv(1.1, 3), .06, D * .5, 90, blk=False) if n > 2 else None; s.put(cassette(), W * .3, D * .5, 0, HC, blk=False); s.put(cassette(), W * .75, D * .5, 0, HC, blk=False); s.front(win=[(3.0, W - 1.0, 1.05, 2.35)] if n > 2 else [(3.0, 5.4, 1.75, 2.35)], deco=[(noticeb(1.6, 7), 6.9 if n == 2 else W - .5 - .8 + 3)] if n == 2 else ()); s.nm = 11 if n == 2 else 12; return s
def meeting(D):
    s = Room(8, D); s.doors = [(1.4, 1.5, 2.1, 'b', 0)]; s.shell('f_room', fl=('carpet', 'none')); s.lampgrid(); y = D / 2 + .1; g = G(); L = 4.8; w = 1.5; t = np.linspace(0, 2 * PI, 41); P = np.stack([np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .55 * L / 2, np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .55 * w / 2], 1); N = np.c_[np.cos(t), np.sin(t), 0 * t]
    g.add(np.r_[[(0, 0, .74)], np.c_[P, np.full(41, .74)]], (0, 0, 1), np.r_[[(0, 0)], P], [(0, i, i + 1) for i in range(1, 41)], c('veneer_dark', 'walnut')); g.add(np.r_[np.c_[P, np.full(41, .70)], np.c_[P, np.full(41, .74)]], np.r_[N, N], np.r_[np.c_[t, 0 * t], np.c_[t, 0 * t + .04]], [q for i in range(40) for q in ((i, i + 1, i + 42), (i, i + 42, i + 41))], c('veneer_dark', 'walnut')); [g.b((x - .3, -.25, 0), (x + .3, .25, .70), 'veneer_dark', 'walnut') for x in (-1.2, 1.2)]; g.b((-.5, -.10, .74), (.5, .10, .745), 'plastic', 'char'); s.put(g, 4.3, y)
    for k in range(5): x = 4.3 - 1.8 + k * .9; s.put(chair_o('black', True, True), x, y - 1.15, k * 7 % 12 - 6, blk=False); s.put(chair_o('black', True, True), x, y + 1.15, 180 + k * 11 % 14 - 7, blk=False)
    s.put(tv(1.6, 0), 7.94, y, -90, blk=False); s.put(board(1.8), .06, y, 90, blk=False); s.put(plant(1), 7.5, D - .7); s.put(filecab(1.2, .9, .42, 'offwhite', False), 7.0, .40, 180); s.put(coffeem() if False else papers(3), 7.0, .40, 180, .9, blk=False); s.put(cassette(), 4, D * .5, 0, HC, blk=False); s.front(win=[(3.0, 5.4, 1.75, 2.35)]); s.nm = 13; return s
def wc(D):
    s = Room(8, D); s.opens = [(3.0, .95, 2.2), (5.0, .95, 2.2)]; s.shell(wl='tile_wall_w', wall='none', fl=('tile_floor', 'none')); s.lampgrid([1.2, 3.0, 5.0, 6.8], [D * .3, D * .72], .6, .3); y1 = D - .30
    def wall(x0, y0, x1, y1, h=HC): s.rect((x0, y0, 0), (x1 - x0, 0, 0), (0, 0, h), 'tile_wall_w') if y1 - y0 < .2 else None; s.rect((x1, y1, 0), (x0 - x1, 0, 0), (0, 0, h), 'tile_wall_w') if y1 - y0 < .2 else None; s.rect((x1, y0, 0), (0, y1 - y0, 0), (0, 0, h), 'tile_wall_w'); s.rect((x0, y1, 0), (0, y0 - y1, 0), (0, 0, h), 'tile_wall_w'); s.blk.append((x0, y0, x1, y1))
    wall(3.94, .16, 4.06, y1); wall(2.2, 1.40, 3.94, 1.52); wall(4.06, 1.40, 5.8, 1.52)
    s.put(basin(2), .06, 1.35, 90); s.put(basin(2), 7.94, 1.35, -90); k = 3 if D > 6.5 else 2; [s.put(urinal(), 3.94, 2.15 + i * .85, -90, blk=False) for i in range(k)]; [s.g(lambda g, yy=2.57 + i * .85: g.b((3.55, yy - .012, .5), (3.94, yy + .012, 1.35), 'marble', 'none')) for i in range(k - 1)]
    s.put(stall(2), .06 + .93 + .02, y1, 0); s.put(stall(2, 1.35, 'pink'), 4.06 + .93, y1, 0); s.put(stall(2 if D < 6.5 else 3, 1.35, 'pink'), 7.94, 3.05 + (.0 if D < 6.5 else .5), -90) if D > 6 else None; s.put(dryer(), 1.0 + 1.0, .165, 180, blk=False); s.put(dryer(), 6.0, .165, 180, blk=False); g = G(); g.rb((-.15, -.15, 0), (.15, .15, .45), .02, 'plastic', 'grey'); s.put(g, .32, 2.45, blk=False); s.put(g, 7.68, 2.45, blk=False)
    def sg(i): g = G(); g.b((-.15, -.02, 1.45), (.15, 0, 1.75), 'plastic', 'white', 'Y'); g.q((-.145, -.0205), (.145, -.0205), 1.455, 1.745, d(DMISC), uv=cell(7 + i)); return g
    s.front(deco=[(sg(0), 2.2), (sg(1), 5.8), (purifier(), 7.35, 0, -.24)]); s.nm = 14; return s
def store(D, seed=0): s = Room(4, D); s.doors = [(1.1, .95, 2.1, 'a', -1)]; s.shell('f_lab'); s.lampgrid(); y1 = D - .3; [s.put(rackshelf(1.7, 2., .5, seed + k), 3.65, 1.3 + k * 1.8, -90) for k in range(int((D - 1.) / 1.85))]; [s.put(rackshelf(1.7, 2., .5, seed + 9 + k), .35, 2.4 + k * 1.8, 90) for k in range(int((D - 2.) / 1.85))]; s.put(rackshelf(1.6, 1.9, .5, seed + 5), 2.0, y1 - .32); s.front(); s.nm = 15; return s
def lounge(D):
    s = Room(8, D); s.opens = [(2.2, 2.4, 2.35)]; s.vis = 1; s.shell('f_corr'); s.lampgrid(); s.put(sofa(3, 'orange', 'fabric'), 4.4, D - .85); s.put(sofa(2, 'seatblue', 'fabric'), .55, D * .62, 90); s.put(table(1.1, .6, .42, 'veneer', 'oakl'), 4.4, D - 2.0); s.put(table(.6, .6, .42, 'veneer', 'oakl'), 1.6, D * .62)
    for x, y in ((6.8, D - 1.2), (6.9, D * .52)): s.put(tround(.42), x, y); [s.put(chair_w(), x + .68 * math.cos(a), y + .68 * math.sin(a), math.degrees(a) + 90, blk=False) for a in (.4, 2.5, 4.6)]
    s.put(vending(0), 7.3, .56, 180); s.put(vending(1), 6.1, .56, 180); s.put(purifier(), 5.2, .42, 180); s.put(bin2(), 4.4, .36, 180); s.put(tv(1.4, 3), 7.94, D * .52, -90, blk=False); s.put(plant(2), .5, D - .7); s.put(plant(1), 7.5, D - .7) if D > 6.5 else None; s.put(noticeb(1.8, 31), .06, 2.0, 90, blk=False); s.put(cassette(), 4, D * .5, 0, HC, blk=False); s.front(deco=[(noticeb(2.4, 14, .9), 5.6)]); s.nm = 16; return s
def dirboard(): g = G(); g.b((-.55, -.05, .75), (.55, 0, 2.15), 'metal', 'steel', 'Y'); g.q((-.52, -.0505), (.52, -.0505), .78, 2.12, d(DDIR, 3), uv=(0, 0, .5, 1)); return g
def mapboard(): g = G(); g.b((-.75, -.05, .85), (.75, 0, 2.05), 'metal', 'steel', 'Y'); g.q((-.72, -.0505), (.72, -.0505), .88, 2.02, d(DDIR), uv=(.5, .5, 1, 1)); return g
def evac(): g = G(); g.q((-.21, -.004), (.21, -.004), 1.25, 1.65, d(DDIR), uv=(.5, 0, 1, .5)); return g
def lobby(n, D):
    W = 4. * n; s = Room(W, D, back=2); s.opens = [(W / 2, W - .5, 2.55)]; s.vis = 1; s.shell('f_corr', frontwall=False, base=False); s.lampgrid([4 * i + q for i in range(n) for q in (1., 3.)], [D * .25, D * .5, D * .75], .6, .6); s.put(dirboard(), .06, D * .36, 90, blk=False); s.put(mapboard(), .06, D * .36 + 1.6, 90, blk=False); s.put(noticeb(2.2, 41), W - .06, D * .42, -90, blk=False); s.put(plant(1), .5, D - .75); s.put(plant(2), W - .5, D - .75); s.put(bench(1.6), W - .45, D * .42, 90) if D > 5.4 else None
    if n > 2: s.put(vending(0), .52, .85, 90); s.put(bench(1.6), .45, D * .36 + 1.2, 90)
    g = G(); g.b((-.95, -.9, 0), (.95, .9, .012), 'carpet', 'none', 'z'); s.put(g, W / 2, D - 1.3, blk=False); s.front(dado=False); s.nm = 17; return s
def link(D): s = Room(4, D, back=0); s.opens = [(2., 3.76, HC)]; s.vis = 1; s.lpow = 1.6; s.shell('f_corr', frontwall=False, base=True); s.lampgrid([2.], [D * .27, D * .77]); s.put(evac(), .06, D * .5, 90, blk=False); s.front(dado=False); s.nm = 17; return s
def stairs(D, kind='mid'):
    """계단. kind: bot/mid/top. 오른쪽(x>W/2)이 올라가는 쪽"""
    s = Room(4, D, back=2, H=BHN); W = 4.; H = BHN; x0, x1 = .10, W - .10; y0, yb = .16, D - .30; s.zs = 1; s.vis = 1; S_ = D < 6.5; ya, yz = (1.55, 4.05) if S_ else (2.35, 5.45); s.st = (ya, yz); s.opens = [(2., 3.3, 2.5)]; th = .16; n = 10; dy = (yz - ya) / n; dz = H / 2 / n; cx = W / 2; tm = ('terrazzo', 'none')
    s.sh.n; s.rect((x0, y0, 0), (0, yb - y0, 0), (0, 0, H), 'wall', 'f_wall'); s.rect((x1, yb, 0), (0, y0 - yb, 0), (0, 0, H), 'wall', 'f_wall'); s.bw = s.rect((x0, yb, 0), (x1 - x0, 0, 0), (0, 0, H), 'wall', 'f_wall', mb=s.__dict__.setdefault('bk', G())); s.rect((x1, y0, 0), (x0 - x1, 0, 0), (0, 0, H), 'wall', 'f_wall', hole=[(x1 - 2 - 1.65, x1 - 2 + 1.65, -1, 2.5)], anc=[(2., 1.65)])
    s.rect((x0, y0, 0), (x1 - x0, 0, 0), (0, (yb if kind == 'bot' else ya) - y0, 0), *tm)
    if kind == 'top': s.rect((x0, yb, HC + .5), (x1 - x0, 0, 0), (0, y0 - yb, 0), 'wall', 'f_wall', dens=10)
    def slab(g, z, a, b):                                       # 참 두께, 아랫면
        g.b((x0, a, z - th), (x1, b, z - .001), 'wall', 'f_wall', 'zZ'); m = 4; [g.face([(x0 + (x1 - x0) * i / m, a, z - th), (x0 + (x1 - x0) * (i + 1) / m, a, z - th), (x0 + (x1 - x0) * (i + 1) / m, b, z - th), (x0 + (x1 - x0) * i / m, b, z - th)], c('wall', 'f_wall'), (0, 0, -1)) for i in range(m)]
    def flight(g, xa, xb, ys, zs, sg):
        for i in range(n):
            y = ys + sg * dy * i; z = zs + dz * (i + 1); g.face([(xa, y, z - dz), (xb, y, z - dz), (xb, y, z), (xa, y, z)], c('terrazzo'), (0, -sg, 0)); g.face([(xa, y, z), (xb, y, z), (xb, y + sg * dy, z), (xa, y + sg * dy, z)], c('terrazzo'), (0, 0, 1)); a_, b_ = sorted((y + sg * .015, y + sg * .055)); g.b((xa + .05, a_, z), (xb - .05, b_, z + .004), 'metal', 'brass', 'zxX')
        for i in range(5):
            a, b = i / 5, (i + 1) / 5; Y = lambda q: ys + sg * dy * n * q; Z = lambda q: zs + H / 2 * q - .17; g.face([(xa, Y(a), Z(a)), (xb, Y(a), Z(a)), (xb, Y(b), Z(b)), (xa, Y(b), Z(b))], c('wall', 'f_wall'), (0, sg, -1))
            for x, nx in ((xa, -1), (xb, 1)): g.face([(x, Y(a), Z(a)), (x, Y(b), Z(b)), (x, Y(b), Z(b) + .17 + dz), (x, Y(a), Z(a) + .17 + dz)], c('wall', 'f_dado'), (nx, 0, 0))
    def railing(g, x, ys, zs, sg, flat=0):
        L = yz - ya; zf = lambda q: zs + (0 if flat else H / 2 * q); m = 9; g.pipe([(x, ys, zf(0) + .92), (x, ys + sg * L, zf(1) + .92)], .025, 'metal', 'steel', 8); g.pipe([(x, ys, zf(0) + .16), (x, ys + sg * L, zf(1) + .16)], .014, 'metal', 'steel', 5); [g.y((x, ys + sg * L * k / m, zf(k / m) + .02), (x, ys + sg * L * k / m, zf(k / m) + .92), .011 if k % 3 else .018, 'metal', 'steel', 5, None, False) for k in range(m + 1)]
    def body(g):
        if kind != 'bot': slab(g, 0, y0, ya)
        if kind != 'top': flight(g, cx + .06, x1, ya, 0, 1); flight(g, x0, cx - .06, yz, H / 2, -1); slab(g, H / 2, yz, yb); g.face([(x0, yz, H / 2), (x1, yz, H / 2), (x1, yb, H / 2), (x0, yb, H / 2)], c('terrazzo'), (0, 0, 1)); railing(g, cx + .03, ya, 0, 1); railing(g, cx - .03, yz, H / 2, -1)
        else: xx = np.linspace(cx, x1, 9); g.pipe([(cx, ya, .95), (x1, ya, .95)], .025, 'metal', 'steel', 8); g.pipe([(cx, ya, .12), (x1, ya, .12)], .014, 'metal', 'steel', 5); [g.y((x, ya, .02), (x, ya, .95), .012, 'metal', 'steel', 5, None, False) for x in xx]
    g = G(); body(g); d0 = g.arrays(); d0['cus'] = np.c_[d0['pos'][:, :2], np.full(len(d0['pos']), -1), np.zeros(len(d0['pos']))]; s.fu.merge(d0); zl = H - th if kind != 'top' else HC + .5; s.lamp(2., (y0 + ya) / 2 + .05, 1.2, .3, zl)
    if kind != 'top':                                            # 중간참 벽등
        g = G(); g.b((-.6, -.06, 0), (.6, 0, .10), 'plastic', 'lampw', 'Y', f=2); s.put(g, 1.0 if S_ else 1.0, yb, 0, H / 2 + 2.2 if H / 2 + 2.3 < H + .2 else H - .2, blk=False)
    s.rail = [(cx - .05, ya, cx + .05, yz)] + ([(cx, ya, x1, ya + .1)] if kind == 'top' else [(x0, ya, cx, ya + .1)] if kind == 'bot' else [])
    fl = G(); fl.b((-.30, -.02, 1.55), (.0, 0, 1.95), 'plastic', 'pnublue', 'Y'); fl.q((-.29, -.0205), (-.01, -.0205), 1.56, 1.94, d(DNUM, 7)); s.H = 3.3; s.front(sign=False, deco=[(exit_sign(), 2., .10), (hydrant(), 3.85 - .0 if False else .30 - .0, 0, 0) if False else (evac(), 3.83, .1), (exting(), 3.82, 0, -.16)]); s.put(fl, x1 if False else 2.0 + 1.0, y0 + .001 if False else yb - .02 if False else y0 + .0, 180, blk=False) if False else None; s.H = BHN; s.nm = 18; return s
def elev():
    s = Room(4, 2.0, back=0); s.doors = []; s.shell_none = True; w = .95; s.opens = [(2., w, 2.1)]; s.front(dado=False)
    g = G(); x = w / 2; [g.b(a, b, 'metal', 'steel') for a, b in (((-x - .12, -.025, 0), (-x, .16, 2.22)), ((x, -.025, 0), (x + .12, .16, 2.22)), ((-x, -.025, 2.1), (x, .16, 2.22)))]; g.b((x + .28, -.018, 1.0), (x + .40, 0, 1.30), 'metal', 'steel', 'Y'); g.q((x + .29, -.0185), (x + .39, -.0185), 1.02, 1.28, d(DMISC), uv=cell(9)); g.b((-.18, -.03, 2.27), (.18, 0, 2.42), 'plastic', 'char', 'Y'); g.q((-.06, -.0305), (.06, -.0305), 2.285, 2.405, d(DNUM, 7)); s.put(g, 2., 0, blk=False, mb=s.fr, fl=4); s.opens = []; s.elev = (2., w, 2.1); s.nm = 19; return s
def club(D): s = Room(4, D); s.doors = [(1.1, .95, 2.1, 'a', -1)]; s.shell('f_room'); s.lampgrid(); s.put(sofa(3, 'maroon'), .50, D - 1.7, 90); s.put(table(1.1, .6, .42, 'veneer', 'oakl'), 1.6, D - 1.7, 90); s.put(sofa(1, 'maroon'), 2.65, D - 1.7, -90); s.put(lockers(3, 'seatgreen'), 3.0, .42, 180); s.put(shelf_b(.8, 1.8, .3, 5, 51), 3.75, 1.55, -90); s.put(guitar(), 3.55, D - .60, -40); s.put(guitar(), 3.72, D - 1.05, -80, blk=False); g = G(); g.rb((-.30, -.17, 0), (.30, .17, .55), .02, 'leather', 'black'); g.b((-.27, -.172, .04), (.27, -.17, .42), 'fabric', 'char'); s.put(g, 3.68, 2.9, -90); s.put(table(1.2, .6), 3.55, 3.8 if D > 6 else 3.6, -90); s.put(monitor(5), 3.6, 3.8 if D > 6 else 3.6, -90, .73, blk=False); s.put(chair_o(), 2.85, 3.8 if D > 6 else 3.6, -70, blk=False); [s.put(poster(i), .065, 1.0 + k * .55, 90, .1, blk=False) for k, i in enumerate((0, 2, 6, 10))]; s.put(papers(4), 1.6, D - 1.8, 0, .42, blk=False); s.front(deco=[(poster(0), 2.6), (poster(2), 3.15)]); s.nm = 20; return s
def paint(D):
    s = Room(8, D); s.doors = [(1.4, 1.5, 2.1, 'b', 0)]; s.shell('f_lab', fl=('concrete_in', 'warm')); s.lampgrid(); cx, cy = 4.2, D * .52; s.put(pedestal(.9, 5), cx, cy); n = 7 if D > 6.5 else 5
    for k in range(n): a = 2 * PI * (k + .5) / n; r_ = min(2.3, D * .30); x, y = cx + r_ * 1.15 * math.cos(a), cy + r_ * math.sin(a); s.put(easel(k), x, y, math.degrees(a) - 90 + 180, blk=False); s.put(stool('plywood' if False else 'brown', .5), cx + (r_ * 1.15 + .75) * math.cos(a), cy + (r_ + .72) * math.sin(a), blk=False) if abs(math.sin(a)) < .9 else None
    s.put(rackshelf(1.8, 2., .5, 61), 6.6, .42, 180); g = G(); [g.b((-.8 + k * .16, -.02 * k - .35, 0), (-.8 + k * .16 + .02, .35, .9 + .1 * (k % 3)), 'plywood') for k in range(9)]; s.put(g, .9, D - .75); s.put(basin(2), 7.94, 2.0, -90) if False else None; s.put(table(1.6, .7, .8, 'plywood'), 7.55, D - 1.4, 90); s.put(cassette(), 4, D * .5, 0, HC, blk=False); [s.put(poster(i, .5, .5), .065, 1.6 + k * .7, 90, .1, blk=False) for k, i in enumerate((7, 15))]; s.front(win=[(3.2, 6.6, 1.55, 2.35)], deco=[(poster(7), 7.3)]); s.nm = 21; return s
def craft(D):
    s = Room(12, D); s.doors = [(1.6, 1.8, 2.1, 'b', 0)]; s.shell('f_lab', fl=('concrete_in', 'warm')); s.lampgrid()
    for i, x in enumerate((3.6, 6.4, 9.2)): s.put(workbench(2.2, i), x, D * .55, 90); s.put(pedestal(.0 + .001, i), x, D * .55 + .5, 0, .84, blk=False, sc=.8); s.put(pedestal(.001, 5 if i == 1 else 3), x, D * .55 - .5, 0, .84, blk=False, sc=.8); [s.put(stool('brown', .5), x + q * .7, D * .55 + r_, blk=False) for q in (-1, 1) for r_ in (-.5, .5)]
    s.put(pedestal(1., 4), 11.4, D - .8); s.put(pedestal(.8, 5), 10.6, D - .7); s.put(rackshelf(1.8, 2., .55, 71), 6., .46, 180); s.put(rackshelf(1.8, 2., .55, 72), 8., .46, 180); g = G(); g.rb((-.5, -.45, .2), (.5, .45, 1.6), .03, 'metal', 'steel'); g.b((-.38, -.47, .45), (.38, -.45, 1.4), 'metal', 'frame'); g.y((0, .1, 1.6), (0, .1, 2.7), .10, 'metal', 'steel', 10, None, False); s.put(g, 11.2, .75, 180); s.put(drillp(), .5, D * .6, 90); s.front(win=[(3.6, 8, 1.55, 2.35)]); s.nm = 22; return s
def acou(s, D):
    for k in range(int((D - 1.4) / .75)):
        for x, a in ((.06, 90), (s.W - .06, -90)): g = G(); g.rb((-.33, -.05, .7), (.33, 0, 2.1), .02, 'fabric', ('beige', 'v_fab')[k % 2]); s.put(g, x, 1.1 + k * .75, a, blk=False)
def prac(D): s = Room(4, D); s.doors = [(1.1, .95, 2.1, 'a', -1)]; s.shell(fl=('carpet', 'none')); s.lampgrid(); acou(s, D); s.put(piano(), 3.55, D * .55, -90); s.put(mstand(), 1.7, D * .62, 30, blk=False); s.put(chair_s(), 1.45, D * .45, 20, blk=False); s.put(mstand(), 1.2, D - 1.4, 160, blk=False); s.put(plant(0), .5, D - .7); s.front(); s.nm = 23; return s
def ens(D):
    s = Room(12, D); s.doors = [(1.4, 1.5, 2.1, 'b', 0)]; s.shell('f_room', fl=('gymwood', 'none')); s.lampgrid(); acou(s, D); cy = D * .5; g = G(); g.rb((-.5, -.5, 0), (.5, .5, .20), .01, 'veneer_dark', 'walnut'); s.put(g, 1.7, cy, blk=False); s.put(mstand(), 2.1, cy, 90, .2, blk=False)
    for r_, n in ((2.6, 5), (4.1, 7), (5.6, 8)):
        for k in range(n): a = (k / (n - 1) - .5) * 1.75 * (1.1 if r_ < 3 else .85 if r_ < 5 else .62) * (D / 8.) ; x, y = 1.7 + r_ * math.cos(a), cy + r_ * math.sin(a); s.put(chair_s('char'), x + .3, y, math.degrees(a) + 90, blk=False); s.put(mstand(), x - .25 * math.cos(a), y - .25 * math.sin(a), math.degrees(a) - 90, blk=False)
    s.put(piano(), 9.6, D - .85, 0); s.put(drums(), 10.7, 1.7, 90); s.front(win=[(3.6, 8, 1.75, 2.35)], deco=[(poster(6), 9.4)]); s.nm = 24; return s
def dorm(D=5.4):
    W = 4.; s = Room(W, D); s.doors = [(.85, .9, 2.05, 'a', -1)]; s.shell('f_room'); s.lamp(2., D * .5, .6, .6); s.lamp(2., 1.1, .3, .3); y1 = D - .30; s.put(bed(1), .60, y1 - 1.12); s.put(bed(2), W - .60, y1 - 1.12); s.put(desk_d(1), .38, y1 - 2.12 - .62 - .02, 90); s.put(desk_d(2), W - .38, y1 - 2.12 - .62 - .02, -90); s.put(chair_o('seatblue', False), 1.12, y1 - 2.70, 110, blk=False); s.put(chair_o('seatgrey', False), W - 1.12, y1 - 2.80, -100, blk=False); s.put(wardrobe(.8), W - .36, .16 + .45, -90) if D < 6 else s.put(wardrobe(.8), W - .36, 1.4, -90); s.put(wardrobe(.8), W - 1.4, .46, 180) if D < 6 else s.put(wardrobe(.8), .36, 2.9, 90); s.put(fridge(), W - .36, .16 + 1.2 if D < 6 else 2.2, -90) if D > 5.5 else None
    s.put(tround(.35, .45), W / 2, y1 - .9) if D > 6 else None; g = G(); [g.rb((x, y, 0), (x + .10, y + .27, .08), .03, 'fabric', p) for x, y, p in ((1.55, .30, 'char'), (1.68, .32, 'char'), (1.95, .28, 'white'), (2.08, .29, 'white'))]; s.put(g, 0, 0, blk=False) if False else s.g(lambda q: q.merge(g)); s.put(poster(12, .42, .3), .065, y1 - 1.2, 90, .3, blk=False); s.put(poster(2, .3, .42), W - .065, y1 - 1.0, -90, .3, blk=False); s.front(dado=False); s.nm = 25; return s
def dlounge(D): s = lounge(D); s.nm = 26; return s
def laundry(D): s = Room(4, D); s.doors = [(1.1, .95, 2.1, 'a', -1)]; s.shell(wl='tile_wall_w', wall='none', fl=('tile_floor', 'none')); s.lampgrid(); [s.put(washer(0), 3.62, 1.2 + k * .64, -90) for k in range(int((D - 1.6) / .64))]; [s.put(washer(1), 3.62, 1.2 + k * .64, -90, .89, blk=False) for k in range(int((D - 1.6) / .64))]; s.put(table(1.6, .6, .85, 'plastic', 'white'), .42, D * .6, 90); s.put(bench(1.2), .42, 1.9, 90); s.put(poster(13), .065, 1.9, 90, .15, blk=False); s.front(); s.nm = 27; return s
def server(D): s = Room(4, D); s.doors = [(1.1, .95, 2.1, 'a', -1)]; s.shell(fl=('vinyl', 'silver')); s.lampgrid(); [s.put(rack(2.1), 2.0 + .62 * (k - 1), D * .62, 0) for k in range(4)]; [s.put(rack(2.1), 2.0 + .62 * (k - 1), D - .8, 0) for k in range(4)] if D > 6.5 else None; g = G(); g.rb((-.45, -.35, 0), (.45, .35, 1.95), .02, 'metal', 'offwhite'); g.b((-.4, -.36, 1.3), (.4, -.35, 1.85), 'metal', 'dgrey'); g.q((-.15, -.361), (.15, -.361), 1.05, 1.22, d(DAPP, 3), uv=cell(7)); s.put(g, 3.45, .55, 180); s.g(lambda g: [g.b((.3, D * .62 - .2 + k * .25, 2.35), (3.8, D * .62 - .18 + k * .25, 2.38), 'metal', 'steel') for k in range(3)]); s.front(); s.nm = 28; return s
def court(D):
    s = Room(12, D); s.doors = [(10.6, 1.6, 2.1, 'b', 0)]; s.shell(fl=('carpet', 'none'), wl='veneer', wall='walnut'); s.lampgrid(); y = D / 2; s.g(lambda g: g.b((.06, .4, 0), (2.4, D - .5, .30), 'veneer_dark')); s.put(judge(min(4.2, D - 1.6)), 1.9, y, -90 + 180 - 0, .30); [s.put(chair_o('maroon', True, True), 1.0, y + q * 1.2, -90, .30, blk=False) for q in (-1, 0, 1)]; s.put(judge(2.0), 4.6, y - 1.7 if D > 6 else y - 1.3, 180 - 90 + 90, 0, sc=.85) if False else None
    for q in (-1, 1): s.put(table(1.8, .6, .74, 'veneer_dark'), 5.0, y + q * min(1.7, D * .24), 90 + q * 0); [s.put(chair_o('black', False), 5.6, y + q * min(1.7, D * .24) + r_, 90, blk=False) for r_ in (-.45, .45)]
    s.put(table(.9, .5, 1.0, 'veneer_dark'), 3.6, y, 90); s.g(lambda g: (g.b((6.7, .5, .75), (6.76, y - .6, .82), 'veneer_dark'), g.b((6.7, y + .6, .75), (6.76, D - .5, .82), 'veneer_dark'), [g.b((6.71, yy, 0), (6.75, yy + .04, .75), 'veneer_dark') for yy in np.r_[np.arange(.5, y - .6, .16), np.arange(y + .6, D - .5, .16)]])); [s.put(bench(min(2.4, D / 2 - 1.2), True, 'none', 'veneer_dark'), x, y + q * (D / 4 + .1), 90) for x in (7.8, 8.8, 9.8) for q in (-1, 1)]; g = G(); g.lathe([(0, 0), (.42, 0), (.42, .03), (0, .035)], 'metal', 'brass', 28); g2 = G(); g2.merge(g, Rx(PI / 2)); s.put(g2, .065, y, 90, 2.1, blk=False); s.front(); s.nm = 29; return s
def gh(W, a, b, z0, z1): return [(W - .06 - b, W - .06 - a, z0, z1)]          # 복도 유리창 자리를 안쪽 앞벽에서도 뚫는다
def reading(D, n=3): 
    W = 4. * n; s = Room(W, D); s.doors = [(1.4, 1.5, 2.1, 'g', 0)]; s.vis = 1; s.shell('f_room', hole=gh(W, 3.0, W - 1, 1.05, 2.35)); s.lampgrid(); L = 3.2; ys = (1.75, 3.75, 5.9) if D > 6.5 else (1.6, 3.8)
    for y in ys:
        for x in np.arange(4.4 if y < 2 else 2.4, W - 1.7, 3.5): s.put(readtable(L, True), x, y); [s.put(chair_w(), x - L / 2 + .4 + k * .8, y + q * .82, 0 if q < 0 else 180, blk=False) for k in range(4) for q in (-1, 1)]
    s.put(shelf_b(.9, 2.1, .3, 6, 81), W - .9, .35, 180); s.put(clock(), .062, D / 2, 90, 2.2, blk=False); s.put(cassette(), 4, D * .5, 0, HC, blk=False); s.put(cassette(), 9, D * .5, 0, HC, blk=False); s.front(win=[(3.0, W - 1, 1.05, 2.35)], glass=True); s.nm = 30; return s
def fit(D): s = Room(12, D); s.doors = [(1.4, 1.5, 2.1, 'g', 0)]; s.vis = 1; s.shell(fl=('carpet', 'dark'), hole=gh(12, 3.0, 11, 1.05, 2.35)); s.lampgrid(); [s.put(treadmill(), 3.0 + k * 1.15, D - 1.5, 0) for k in range(4)]; s.put(benchpress(), 8.6, D - 1.6); s.put(benchpress(), 10.9, D - 1.6); s.put(dumbrack(), 9.6, .60, 180); s.put(dumbrack(), 7.2, .60, 180); s.put(lockers(4, 'bluegrey'), 4.6, .42, 180); g = G(); g.b((-2.6, -.012, .35), (2.6, 0, 2.2), 'metal', 'silver', 'Y', f=6); s.put(g, 11.94, D / 2, -90, blk=False); [s.put(ball(p, .3), 11.4, 1.6 + k * .7, 0, blk=False) for k, p in enumerate(('pipe_b', 'red'))]; s.g(lambda g: [g.b((6.5, 2.1 + k * .7, .0), (7.7, 2.7 + k * .7, .015), 'plastic', ('aqua', 'purple', 'lime')[k]) for k in range(3)]); s.put(purifier(), 3.4, .42, 180); s.front(win=[(3.0, 11, 1.05, 2.35)], glass=True); s.nm = 31; return s
def cafe(D):
    s = Room(8, D); s.opens = [(2.0, 2.4, 2.35)]; s.vis = 1; s.shell(fl=('laminate', 'walnut'), cp='dark'); s.lampgrid(); s.put(counter(3.2, 'wood', 'marble', 1.05, True), 6.0, 2.1, 0); s.put(coffeem(), 5.3, 2.1, 180, 1.05, blk=False); s.put(counter(3.2, 'char', 'marble', .9), 6.2, .55, 180); s.put(coffeem(), 7.0, .55, 180, .9, blk=False); s.put(fridge(.6, 1.8, 'char'), 7.6, 1.25, -90); [s.put(tround(.35, .72, 'oakl'), x, y) for x, y in ((1.2, D - 1.2), (3.2, D - 1.2), (5.2, D - 1.2), (7.0, D - 1.2), (1.2, D * .5))]; [s.put(chair_w('walnut'), x + q * .6, y, -90 * q + 0 if q < 0 else 90, blk=False) for x, y in ((1.2, D - 1.2), (3.2, D - 1.2), (5.2, D - 1.2), (7.0, D - 1.2), (1.2, D * .5)) for q in (-1, 1)]
    g = G(); g.b((-1.3, -.03, 1.75), (1.3, 0, 2.4), 'plastic', 'black', 'Y'); [g.q((-1.25 + k * .85, -.031), (-1.25 + k * .85 + .8, -.031), 1.8, 2.35, d(DSCR, 3), uv=cell(7)) for k in range(3)]; s.put(g, 6.0, .165, 180, blk=False); s.put(plant(1), .5, 1.0) if False else None; s.put(plant(2), 7.5, D - .6); [s.g(lambda g, x=x: (g.y((x, 2.1, 1.9), (x, 2.1, HC), .006, 'plastic', 'black', 4), g.lathe([(.13, 1.72), (.05, 1.88), (.02, 1.92)], 'metal', 'copper', 14, (x, 2.1, 0)), g.lathe([(0, 1.75), (.05, 1.76), (.04, 1.82), (0, 1.84)], 'plastic', 'lampw', 10, (x, 2.1, 0), f=2))) for x in (4.9, 6.0, 7.1)]; s.front(deco=[(poster(15), 4.0)]); s.nm = 32; return s
def shop(D): s = Room(8, D); s.opens = [(1.8, 2.2, 2.35)]; s.vis = 1; s.shell(fl=('tile_floor', 'offwhite')); s.lampgrid(); s.put(counter(2.2, 'white', 'plastic', .95, True), 5.0, 1.3, 180); s.put(showcase(2.4, 0), 3.0, D - .70); s.put(showcase(2.4, 2), 5.5, D - .70); [s.put(gondola(1.9, k), 3.2 + (k % 2) * 2.3, D * .52 + (k // 2) * 1.4 - (.0 if D > 6.5 else .3), 0) for k in range(4 if D > 6.5 else 2)]; s.put(gondola(2.0, 9, False), 7.90, D * .5, -90); s.put(gondola(2.0, 11, False), .10, D * .62, 90); s.put(vending(1), 7.0, .56, 180); s.front(deco=[(poster(3), 4.2), (poster(8), 4.8)]); s.nm = 33; return s
def kitchen(D): s = Room(8, D); s.doors = [(1.4, 1.5, 2.1, 'b', 0)]; s.shell(wl='tile_wall_w', wall='none', fl=('tile_floor', 'none')); s.lampgrid(); s.put(range_k(4), 4.8, D - .72); s.put(ktable(2.0), 3.6, D * .50); s.put(ktable(2.0), 5.8, D * .50); s.put(rackshelf(1.8, 1.9, .5, 91), 6.6, .42, 180); s.put(fridge(1.2, 1.9, 'silver'), 4.6, .42, 180); s.put(ktable(1.6), .45, D * .6, 90); s.front(win=[(3.4, 6.2, 1.55, 2.35)]); s.nm = 34; return s
def rotc(D): s = lecture(3, D, seed=4, nt=2); g = G(); g.y((0, 0, 0), (0, 0, 2.3), .015, 'metal', 'brass', 6); g.surf(lambda u, v: (.02 + .55 * u, .04 * math.sin(u * 7), 2.2 - .75 * v - .10 * u), 6, 4, 'fabric', 'sheet', .004); g.lathe([(.2, 0), (.2, .03), (.03, .06)], 'metal', 'brass', 14); s.put(g, .5, D - .75, blk=False); s.nm = 35; return s
def mech(D, seed=0):
    s = Room(8, D); s.doors = [(1.6, 1.8, 2.1, 'b', 0)]; s.H = HC; s.shell(fl=('concrete_in', 'cool'), wl='concrete_in', wall='none', ceil='concrete_in'); s.lampgrid(); s.put(pump(), 4.2, D * .42); s.put(pump('pipe_g'), 4.2, D * .42 + 1.3); s.put(tankv(.62, 2.1), 7.1, D - 1.2); s.put(tankv(.5, 1.9, 'pipe_b'), 5.8, D - 1.0); s.put(panelb(.8, 2.0, 3), 6.4, .42, 180); s.put(panelb(.8, 2.0, 2), .32, D * .62, 90)
    s.g(lambda g: [g.pipe([(.5, D - .7 - k * .28, 2.42 - .1 * (k % 2)), (7.6, D - .7 - k * .28, 2.42 - .1 * (k % 2))], (.09, .06, .11, .05)[k], 'metal', ('pipe_g', 'red', 'steel', 'pipe_y')[k], 10) for k in range(4)]); s.g(lambda g: (g.pipe([(4.5, D * .42, 1.5), (4.5, D * .42, 2.4), (4.5, D - .7, 2.4)], .055, 'metal', 'pipe_b', 9), g.pipe([(4.5, D * .42 + 1.3, 1.5), (4.5, D * .42 + 1.3, 2.3), (4.5, D - .98, 2.3)], .055, 'metal', 'pipe_g', 9), g.pipe([(7.1, D - 1.2, 2.1), (7.1, D - 1.2, 2.42), (7.1, D - .7, 2.42)], .05, 'metal', 'red', 8))); s.g(lambda g: [g.flat(*q, .003, c('plastic', 'yellow')) for q in ((2.8, D * .42 - .6, 5.6, D * .42 - .52), (2.8, D * .42 + 1.9, 5.6, D * .42 + 1.98), (2.8, D * .42 - .6, 2.88, D * .42 + 1.98), (5.52, D * .42 - .6, 5.6, D * .42 + 1.98))]); s.front(); s.nm = 36; return s
def animal(D): s = Room(8, D); s.doors = [(1.25, .95, 2.1, 'a', -1)]; s.shell(wl='tile_wall_w', wall='none', fl=('tile_floor', 'none')); s.lampgrid(); [s.put(cages(), 2.0 + k * 1.45, D - .75) for k in range(4)]; [s.put(cages(), 3.4 + k * 1.45, D * .48, 180) for k in range(3)]; s.put(ktable(1.8), 6.6, .55, 180); s.put(fridge(.6, 1.7), 4.9, .45, 180); s.front(); s.nm = 37; return s
def group(D): s = Room(4, D); s.doors = [(.95, .92, 2.1, 'g', -1)]; s.vis = 1; s.shell('f_room', hole=gh(4, 1.75, 3.85, .10, 2.35)); s.lampgrid(); s.put(table(2.0, 1.0, .73, 'veneer', 'oakl'), 2.1, D * .56, 90); [s.put(chair_w(), 2.1 + q * .85, D * .56 + y, -90 if q < 0 else 90, blk=False) for q in (-1, 1) for y in (-.55, .55)]; s.put(board(1.8), .06, D * .56, 90, blk=False); s.put(tv(1.0, 0), 3.94, D * .56, -90, blk=False); s.put(plant(0), 3.5, D - .7); s.put(papers(6), 2.0, D * .6, 30, .73, blk=False); s.front(win=[(1.75, 3.85, .10, 2.35)], glass=True); s.nm = 38; return s
def clean(D): s = Room(8, D); s.doors = [(1.4, 1.5, 2.1, 'g', 0)]; s.vis = 1; s.shell(fl=('vinyl', 'white'), wl='plastic', wall='white', hole=gh(8, 3.0, 7.4, .9, 2.35)); s.lampgrid([1., 3., 5., 7.], [D * .3, D * .7], 1.2, .6); [s.put(g, x, y, a) for g, x, y, a in ((hood(1.5), 3.2, D - .75, 0), (hood(1.5), 4.9, D - .75, 0), (rack(1.9, 'offwhite'), 7.5, D - 1.2, -90), (rack(1.9, 'offwhite'), 7.5, D - 1.9, -90), (ktable(1.8), 4.4, D * .42, 0))]; g = G(); g.rb((-.7, -.6, 0), (.7, .6, 1.5), .04, 'metal', 'white'); g.b((-.4, -.61, .7), (.4, -.6, 1.3), 'plastic', 'screen'); g.y((0, .1, 1.5), (0, .1, 2.0), .22, 'metal', 'steel', 18); s.put(g, 6.9, .95, 180); s.front(win=[(3.0, 7.4, .9, 2.35)], glass=True); s.nm = 39; return s
LS = 5.6; LL = 8.0
MODS = {}
def reg():
    M = MODS
    for sfx, D in (('S', LS), ('L', LL)):
        M['lect3' + sfx] = lambda D=D: lecture(3, D, kind='white' if D > 6 else 'black', seed=1); M['lect2' + sfx] = lambda D=D: lecture(2, D, seed=2); M['sem2' + sfx] = lambda D=D: seminar(D); M['prof1' + sfx] = lambda D=D: prof(D, 0); M['prof1b' + sfx] = lambda D=D: prof(D, 1); M['grad2' + sfx] = lambda D=D: grad(D); M['wet2' + sfx] = lambda D=D: wet(2, D); M['elab2' + sfx] = lambda D=D: elab(D); M['off2' + sfx] = lambda D=D: office(2, D); M['wc2' + sfx] = lambda D=D: wc(D); M['store1' + sfx] = lambda D=D: store(D); M['mech2' + sfx] = lambda D=D: mech(D); M['link1' + sfx] = lambda D=D: link(D); M['club1' + sfx] = lambda D=D: club(D); M['comp3' + sfx] = lambda D=D: comp(D); M['dorm1' + sfx] = lambda D=D: dorm(5.4 if D < 6 else 8.0)
        for k in ('bot', 'mid', 'top'): M[f'stair1{k}' + sfx] = lambda D=D, k=k: stairs(D, k)
        M['lobby2' + sfx] = lambda D=D: lobby(2, D); M['lobby3' + sfx] = lambda D=D: lobby(3, D)
    for k, f in dict(lectT=lambda: lecture(4, 8., seed=3), wet3=lambda: wet(3, 7.), mlab3=lambda: mlab(7.6), off3=lambda: office(3, 8.8), meet2=lambda: meeting(6.6), lounge2=lambda: lounge(6.6), ev1=elev, paint2=lambda: paint(8.), craft3=lambda: craft(8.4), prac1=lambda: prac(7.8), ens3=lambda: ens(8.), dlounge2=lambda: dlounge(6.), laun1=lambda: laundry(5.6), serv1=lambda: server(6.6),
        court3=lambda: court(6.), read3=lambda: reading(6.8), fit3=lambda: fit(6.4), cafe2=lambda: cafe(7.), store2=lambda: shop(7.), kit2=lambda: kitchen(5.6), rotc3=lambda: rotc(6.8), animal2=lambda: animal(7.4), group1=lambda: group(6.2), clean2=lambda: clean(6.)).items(): M[k] = f
reg()
if __name__ == '__main__':
    import time; t = time.time(); tot = 0; A = 0
    for k, f in MODS.items(): s = f(); a = sum(w * h * q * q for w, h, q in s.charts); A += a; tot += s.sh.tris + s.fu.tris + s.fr.tris; print(f'{k}:{s.sh.tris}/{s.fu.tris}/{s.fr.tris}', end=' ')
    print('\n', len(MODS), 'modules', tot, 'tris', round(A / 1e6, 2), 'Mtexel', round(time.time() - t, 1), 's')
