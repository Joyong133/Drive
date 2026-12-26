"""문짝, 승강기 문/칸. 경첩 = x 0, 폭 +x, 두께 가운데 y = 0, -y 가 복도 쪽. *_p = 유리면만."""
from furn import *
from meshlib import *
EXP = f'{WORK}/export/int'
def lever(g, x, z=1.0, s=1):
    for q in (-1, 1): g.b((x - .022, q * .020, z - .10), (x + .022, q * .026, z + .10), 'metal', 'steel'); g.y((x, q * .02, z), (x, q * .062, z), .009, 'metal', 'steel', 6); g.y((x + .008, q * .058, z), (x - .115, q * .058, z), .010, 'metal', 'steel', 6)
def door_a(w=.95, h=2.08, big=False):
    g = G(); t = .020; x0, x1, z0, z1 = (w - .30, w - .14, 1.18, 1.86) if not big else (w * .5 - .16, w * .5 + .16, 1.0, 1.86)
    for y, sg in ((-t, -1), (t, 1)):                          # 앞/뒤 판: 창 구멍을 뺀 네 조각
        for a, b, c_, e in ((0, x0, 0, h), (x1, w, 0, h), (x0, x1, 0, z0), (x0, x1, z1, h)): g.face([(a, y, c_), (b, y, c_), (b, y, e), (a, y, e)], c('veneer', 'f_door'), (0, sg, 0), [(c_, a), (c_, b), (e, b), (e, a)])
        g.face([(x0, y * .3, z0), (x1, y * .3, z0), (x1, y * .3, z1), (x0, y * .3, z1)], c('plastic', 'char'), (0, sg, 0))
        for a, b in (((x0 - .02, z0 - .02), (x1 + .02, z0)), ((x0 - .02, z1), (x1 + .02, z1 + .02)), ((x0 - .02, z0), (x0, z1)), ((x1, z0), (x1 + .02, z1))): g.b((a[0], y, a[1]), (b[0], y + sg * .008, b[1]), 'metal', 'silver')
        g.face([(.03, y + sg * .001, .02), (w - .03, y + sg * .001, .02), (w - .03, y + sg * .001, .17), (.03, y + sg * .001, .17)], c('metal', 'steel'), (0, sg, 0))
    for x, n in ((0, -1), (w, 1)): g.face([(x, -t, 0), (x, t, 0), (x, t, h), (x, -t, h)], c('veneer', 'f_door'), (n, 0, 0))
    g.face([(0, -t, h), (w, -t, h), (w, t, h), (0, t, h)], c('veneer', 'f_door'), (0, 0, 1))
    lever(g, w - .07) if not big else [g.y((w - .07, q * .06, .82), (w - .07, q * .06, 1.22), .012, 'metal', 'steel', 8) for q in (-1, 1)] + [g.y((w - .07, q * .02, z), (w - .07, q * .06, z), .008, 'metal', 'steel', 5) for q in (-1, 1) for z in (.86, 1.18)]
    g.b((.10, t, h - .13), (.36, t + .055, h - .06), 'metal', 'grey'); g.pipe([(.23, t + .03, h - .05), (.44, t + .09, h - .02)], .008, 'metal', 'steel', 4); return g
def door_g(w=.80, h=2.08, bar=.055, p='silver', handle=True):
    g = G(); t = .022; [g.b(a, b, 'metal', p) for a, b in (((0, -t, 0), (bar, t, h)), ((w - bar, -t, 0), (w, t, h)), ((bar, -t, 0), (w - bar, t, .10)), ((bar, -t, h - bar), (w - bar, t, h)))]
    if handle:
        for q in (-1, 1): g.y((w - .10, q * .065, .75), (w - .10, q * .065, 1.35), .014, 'metal', 'steel', 8); [g.y((w - .10, q * .0, z), (w - .10, q * .065, z), .008, 'metal', 'steel', 5) for z in (.82, 1.28)]
    pn = MB(); [pn.face([(bar, y, .10), (w - bar, y, .10), (w - bar, y, h - bar), (bar, y, h - bar)], (0, 0, 0, 0), (0, sg, 0), [(0, 0), (1, 0), (1, 1), (0, 1)]) for y, sg in ((-.004, -1), (.004, 1))]; return g, pn
def lift_leaf(w=.475, h=2.1): g = G(); g.b((0, -.012, 0), (w, .012, h), 'metal', 'steel'); return g
CABW, CABD, CABH = 1.5, 1.45, 2.3
def cab(W=CABW, D=CABD, H=CABH):
    """승강기 칸. 앞(-y)이 문, 원점 = 문턱 가운데. 벽은 헤어라인 스테인리스 판, 뒤에는 거울, 앞기둥에 조작반(화면은 앱이 붙인다)"""
    g = G(); x = W / 2; K = .11
    def pan(o, u, v, n, l, p='none', f=1, s=.22):              # 빛 변화가 보이게 잘게 나눈 판. o + u*a + v*b
        o, u, v = np.array(o, float), np.array(u, float), np.array(v, float); lu, lv = np.linalg.norm(u), np.linalg.norm(v); nu, nv = max(1, round(lu / s)), max(1, round(lv / s))
        for i in range(nu):
            for j in range(nv): a0, a1, b0, b1 = i / nu, (i + 1) / nu, j / nv, (j + 1) / nv; g.face([o + u * a0 + v * b0, o + u * a1 + v * b0, o + u * a1 + v * b1, o + u * a0 + v * b1], c(l, p, f), n, [(a0 * lu, b0 * lv), (a1 * lu, b0 * lv), (a1 * lu, b1 * lv), (a0 * lu, b1 * lv)])
    b = .13; pan((-x + b, b, 0), (W - 2 * b, 0, 0), (0, D - 2 * b, 0), (0, 0, 1), 'granite_floor', 'dgrey')
    for o, u, v in (((-x, 0, 0), (W, 0, 0), (0, b, 0)), ((-x, D - b, 0), (W, 0, 0), (0, b, 0)), ((-x, b, 0), (b, 0, 0), (0, D - 2 * b, 0)), ((x - b, b, 0), (b, 0, 0), (0, D - 2 * b, 0))): pan(o, u, v, (0, 0, 1), 'granite_floor', 'black')
    m = 3; e = .006
    for s in (-1, 1):                                          # 옆벽: 판 셋, 사이 줄눈, 걷어차기판
        pan((s * x, 0, 0), (0, D, 0), (0, 0, H), (-s, 0, 0), 'metal', 'char', s=.5)
        for i in range(m): y0, y1 = D * i / m + e / 2, D * (i + 1) / m - e / 2; pan((s * (x - .004), y0, K), (0, y1 - y0, 0), (0, 0, H - K - .02), (-s, 0, 0), 'metal', 'steel')
        pan((s * (x - .008), 0, 0), (0, D, 0), (0, 0, K - .008), (-s, 0, 0), 'metal', 'frame')
        g.y((s * (x - .062), .16, .90), (s * (x - .062), D - .10, .90), .017, 'metal', 'silver', 12); [g.y((s * x, q, .90), (s * (x - .062), q, .90), .009, 'metal', 'steel', 8, None, False) for q in (.24, D / 2, D - .2)]
    pan((-x, D, 0), (W, 0, 0), (0, 0, H), (0, -1, 0), 'metal', 'char', s=.5); pan((-x, D - .008, 0), (W, 0, 0), (0, 0, K - .008), (0, -1, 0), 'metal', 'frame'); mz0, mz1, mx = 1.0, 2.14, x - .09
    for i in range(m): x0, x1 = -x + W * i / m + e / 2, -x + W * (i + 1) / m - e / 2; pan((x0, D - .004, K), (x1 - x0, 0, 0), (0, 0, mz0 - .012 - K), (0, -1, 0), 'metal', 'steel')
    for a, u, v in (((-x, D - .004, mz0), (x - mx - .008, 0, 0), (0, 0, H - mz0)), ((mx + .008, D - .004, mz0), (x - mx - .008, 0, 0), (0, 0, H - mz0)), ((-mx, D - .004, mz1 + .008), (2 * mx, 0, 0), (0, 0, H - mz1 - .008))): pan(a, u, v, (0, -1, 0), 'metal', 'steel')
    g.face([(-mx, D - .012, mz0), (mx, D - .012, mz0), (mx, D - .012, mz1), (-mx, D - .012, mz1)], c('plastic', 'silver', 6), (0, -1, 0)); [g.b(a, b_, 'metal', 'silver') for a, b_ in (((-mx - .012, D - .02, mz0 - .012), (mx + .012, D, mz0)), ((-mx - .012, D - .02, mz1), (mx + .012, D, mz1 + .012)), ((-mx - .012, D - .02, mz0), (-mx, D, mz1)), ((mx, D - .02, mz0), (mx + .012, D, mz1)))]
    g.y((-x + .12, D - .062, .90), (x - .12, D - .062, .90), .017, 'metal', 'silver', 12); [g.y((q, D, .90), (q, D - .062, .90), .009, 'metal', 'steel', 8, None, False) for q in (-.45, 0, .45)]
    for s in (-1, 1): pan((min(s * .475, s * x), .05, 0), (x - .475, 0, 0), (0, 0, H), (0, 1, 0), 'metal', 'steel', s=.14); g.face([(s * .475, 0, 0), (s * .475, .05, 0), (s * .475, .05, 2.1), (s * .475, 0, 2.1)], c('metal', 'steel'), (-s, 0, 0))
    pan((-.475, .05, 2.1), (.95, 0, 0), (0, 0, H - 2.1), (0, 1, 0), 'metal', 'steel', s=.2); g.face([(-.475, 0, 2.1), (.475, 0, 2.1), (.475, .05, 2.1), (-.475, .05, 2.1)], c('metal', 'steel'), (0, 0, -1))
    px = -.6125; g.rb((px - .124, .048, .815), (px + .124, .060, 1.745), .004, 'metal', 'silver'); g.q((.70, .0525), (.53, .0525), 1.42, 1.59, d(DMISC), uv=cell(13)); g.q((.695, .0525), (.535, .0525), 1.20, 1.36, d(DMISC), uv=cell(14)); g.q((.695, .0525), (.535, .0525), 1.65, 1.81, d(DMISC), uv=cell(12))
    pan((-x, 0, H), (W, 0, 0), (0, D, 0), (0, 0, -1), 'plastic', 'white'); lx, l0, l1 = .52, .26, 1.19; g.b((-lx - .03, l0 - .03, H - .035), (lx + .03, l1 + .03, H), 'metal', 'silver', 'Z'); g.b((-lx, l0, H - .038), (lx, l1, H - .035), 'plastic', 'lampw', 'xXyYZ', f=2)
    for q in np.linspace(-lx, lx, 5)[1:-1]: g.b((q - .004, l0, H - .042), (q + .004, l1, H - .038), 'metal', 'silver', 'Z')
    return g
def cablight(P, N, W=CABW, D=CABD, H=CABH):
    """칸 안 빛을 미리 푼다(라디오시티). 반환 (n,2): [천장등 + 되비침, 열린 문으로 드는 빛] (E/pi, 등 밝기 5 / 복도 밝기 1 기준)"""
    def grid(o, u, v, nu, nv, n): o, u, v = map(lambda q: np.array(q, float), (o, u, v)); a, b_ = np.meshgrid((np.arange(nu) + .5) / nu, (np.arange(nv) + .5) / nv, indexing='ij'); q = o + a.reshape(-1, 1) * u + b_.reshape(-1, 1) * v; return q, np.tile(np.array(n, float), (len(q), 1)), np.full(len(q), np.linalg.norm(np.cross(u, v)) / len(q))
    x = W / 2; S = [(*grid((-x, 0, 0), (W, 0, 0), (0, D, 0), 7, 7, (0, 0, 1)), .22), (*grid((-x, 0, H), (W, 0, 0), (0, D, 0), 7, 7, (0, 0, -1)), .70), (*grid((-x, 0, 0), (0, D, 0), (0, 0, H), 7, 11, (1, 0, 0)), .55), (*grid((x, 0, 0), (0, D, 0), (0, 0, H), 7, 11, (-1, 0, 0)), .55), (*grid((-x, D, 0), (W, 0, 0), (0, 0, H), 7, 11, (0, -1, 0)), .60), (*grid((-x, .05, 0), (W, 0, 0), (0, 0, H), 7, 11, (0, 1, 0)), .50)]
    p = np.concatenate([s[0] for s in S]); n = np.concatenate([s[1] for s in S]); A = np.concatenate([s[2] for s in S]); al = np.concatenate([np.full(len(s[0]), s[3]) for s in S])
    def F(q, m, p, n, A): r = p[None] - q[:, None]; r2 = (r * r).sum(-1); L = np.sqrt(r2) + 1e-9; return np.clip((r * m[:, None]).sum(-1) / L, 0, 1) * np.clip(-(r * n[None]).sum(-1) / L, 0, 1) * A[None] / (np.pi * r2 + A[None])
    lamp = grid((-.52, .26, H - .04), (1.04, 0, 0), (0, .93, 0), 9, 8, (0, 0, -1)); door = grid((-.475, 0, 0), (.95, 0, 0), (0, 0, 2.1), 6, 12, (0, 1, 0)); M = F(p, n, p, n, A); M /= np.maximum(M.sum(1, keepdims=True), 1.); out = []
    for src, L in ((lamp, 5.), (door, 1.)):
        E0 = F(p, n, *src).sum(1) * L; E = E0.copy()
        for _ in range(24): E = E0 + M @ (al * E)
        G_ = F(P, N, p, n, A); G_ /= np.maximum(G_.sum(1, keepdims=True), 1.); out.append(F(P, N, *src).sum(1) * L + G_ @ (al * E))
    return np.stack(out, 1)
def export():
    os.makedirs(EXP, exist_ok=True); r = {}
    gg, gp = door_g(); xg, xp = door_g(.95, 2.30, .05, 'silver', False)
    for k, m in dict(a=door_a(), b=door_a(.80, 2.08, True), g=gg, x=xg, e=lift_leaf(), cab=cab(), g_p=gp, x_p=xp).items(): a = weld(m.arrays()); a.update(uv2=cablight(a['pos'] + a['nrm'] * .004, a['nrm'])) if k == 'cab' else None; save(f'{EXP}/l_{k}.bin', a, {}); r[k] = len(a['idx']); print('칸 빛', [(q, a['uv2'][k_].mean(0).round(2)) for q, k_ in (('바닥', a['nrm'][:, 2] > .9), ('벽', abs(a['nrm'][:, 0]) > .9), ('천장', a['nrm'][:, 2] < -.9))]) if k == 'cab' else None
    print('leaf', r)
if __name__ == '__main__': export()
