"""상징물과 광장 시설. 원점 = 바닥 가운데, 앞 = -y, 단위 m.
치수는 학교 홈페이지 풍경 사진과 2026 년 캠퍼스 지도를 보고 잰 값이다(사진은 재는 데만 썼고 앱에는 넣지 않았다)."""
from furn import *
import glyphs, shapely.affinity
from glyphs import SERIF, SQ, tri
STONE = ('gran', 'lgran'); ROCK = ('gran', 'rockc')                                # 밝은 화강석, 자연석
SHEET = 4                                                                          # ONAME(0) + 4 = 정문 글자·시계·안내판 그림판
def gc(x0, y0, x1, y1): return (x0 / 1024 + .001, 1 - y1 / 1024 + .001, x1 / 1024 - .001, 1 - y0 / 1024 - .001)
def fr(d):
    """x 축이 평면 방향 d 를 보는 틀"""
    d = np.asarray(d, float); d = d / np.hypot(*d); M = np.eye(4); M[:2, 0] = d; M[:2, 1] = (-d[1], d[0]); return M
def tx(g, t, o, x, z, h, l='metal', p='gold', **k): glyphs.text(g, t, o, x, z, h, c(l, p), **k); return g
def ext(g, P, y0, y1, l, p, M=None, f=1, ang=28., back=True):
    """(x, z) 다각형을 y0..y1 로 민 덩어리. y0, y1 은 숫자나 함수(x, z). 완만한 둘레는 부드럽게"""
    from shapely.geometry.polygon import orient
    Y = [(lambda x, z, v=v: np.full(len(x), float(v))) if not callable(v) else v for v in (y0, y1)]; C = c(l, p, f); add = lambda V, N, U, I: g.add(V if M is None else xf(M, V), N if M is None else np.asarray(N) @ M[:3, :3].T, U, I, C)
    for q in polys(P):
        q = orient(q); v, I = tri(q); n = len(v)
        for y, sg in ((Y[0], -1), (Y[1], 1)):
            if sg < 0 or back: add(np.c_[v[:, 0], y(*v.T), v[:, 1]], np.tile([0., sg, 0], (n, 1)), v, I if sg < 0 else I[:, ::-1])
        for r in [q.exterior, *q.interiors]:
            a = np.array(r.coords)[:-1]; b = np.roll(a, -1, 0); e = b - a; ln = np.hypot(*e.T); e = e / ln[:, None]; nr = np.c_[e[:, 1], -e[:, 0]]; k = np.degrees(np.arccos(np.clip((nr * np.roll(nr, 1, 0)).sum(1), -1, 1))) < ang; m = nr + np.roll(nr, 1, 0); m /= np.hypot(*m.T)[:, None] + 1e-9; n0 = np.where(k[:, None], m, nr); n1 = np.where(np.roll(k, -1)[:, None], np.roll(m, -1, 0), nr); s = np.r_[0, np.cumsum(ln)]
            for i in range(len(a)):
                A, B = a[i], b[i]; ya, yb = [w(np.array([A[0], B[0]]), np.array([A[1], B[1]])) for w in Y]; V = np.array([(A[0], ya[0], A[1]), (B[0], ya[1], B[1]), (B[0], yb[1], B[1]), (A[0], yb[0], A[1])]); N = np.array([(n0[i][0], 0, n0[i][1]), (n1[i][0], 0, n1[i][1]), (n1[i][0], 0, n1[i][1]), (n0[i][0], 0, n0[i][1])]); add(V, N, [(s[i], ya[0]), (s[i + 1], ya[1]), (s[i + 1], yb[1]), (s[i], yb[0])], [(0, 2, 1), (0, 3, 2)])
    return g
def sweep(g, C_, w, z0, z1, l, p, ends=True, bot=False):
    """평면 곡선 C_ 를 따라 선 담. 폭·아래·위 높이는 점마다 달라도 된다. 옆면 법선은 부드럽게"""
    C_ = np.asarray(C_, float); n = len(C_); w, z0, z1 = [np.broadcast_to(np.asarray(v, float), n) for v in (w, z0, z1)]; e = np.gradient(C_, axis=0); e /= np.hypot(*e.T)[:, None]; m = np.c_[-e[:, 1], e[:, 0]]; A, B = C_ + m * w[:, None] / 2, C_ - m * w[:, None] / 2; s = np.r_[0, np.cumsum(np.hypot(*np.diff(C_, axis=0).T))]; C = c(l, p); i = np.arange(n - 1); I = np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1)]); O = np.zeros(n)
    g.add(np.r_[np.c_[B, z0], np.c_[B, z1]], np.tile(np.c_[-m, O], (2, 1)), np.r_[np.c_[s, z0], np.c_[s, z1]], I, C); g.add(np.r_[np.c_[A, z0], np.c_[A, z1]], np.tile(np.c_[m, O], (2, 1)), np.r_[np.c_[s, z0], np.c_[s, z1]], I[:, ::-1], C)
    dz = np.gradient(z1, s); N = np.c_[-e * dz[:, None], O + 1]; N /= np.linalg.norm(N, axis=1)[:, None]; g.add(np.r_[np.c_[B, z1], np.c_[A, z1]], np.r_[N, N], np.r_[np.c_[s, O], np.c_[s, w]], I, C)
    if bot: g.add(np.r_[np.c_[B, z0], np.c_[A, z0]], np.tile([0, 0, -1.], (2 * n, 1)), np.r_[np.c_[s, O], np.c_[s, w]], I[:, ::-1], C)
    if ends:
        for k, sg in ((0, -1), (n - 1, 1)): g.face([(*A[k], z0[k]), (*B[k], z0[k]), (*B[k], z1[k]), (*A[k], z1[k])], C, (*(e[k] * sg), 0), [(0, z0[k]), (w[k], z0[k]), (w[k], z1[k]), (0, z1[k])])
    return g
def rock(g, seed, sx, sy, sz, o=(0, 0, 0), l='gran', p='rockc', nu=18, nv=9, sharp=9., rough=.05, low=-.25, box=0., cut=None):
    """둥글게 닳은 바위: 무작위 평면으로 깎은 볼록 덩어리. low: 땅에 묻히는 깊이(높이의 비율), box: 0..1 네모진 정도, cut: 앞면을 자르는 y"""
    r = np.random.RandomState(seed); K = r.randn(13, 3); K[:, 2] *= .75; K /= np.linalg.norm(K, axis=1)[:, None]; D = r.uniform(.78, 1.12, 13)
    if box: A = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float) + r.randn(6, 3) * .07; K = np.r_[A / np.linalg.norm(A, axis=1)[:, None], K]; D = np.r_[r.uniform(.94, 1.03, 6), D * (1 + .42 * box)]
    u, v = np.meshgrid(np.linspace(0, 2 * PI, nu + 1), np.linspace(-.30 if low > -.9 else -.5, .5, nv + 1) * PI, indexing='ij'); d = np.stack([np.cos(u) * np.cos(v), np.sin(u) * np.cos(v), np.sin(v)], -1); q = np.clip(d @ K.T, 0, None) / D; R = (q ** sharp).sum(-1) ** (-1 / sharp); R = np.clip(R, .6, 1.35 + .35 * box)
    F = [(r.randn(3) * f, r.uniform(0, 6.28), a) for f, a in ((2.6, .5), (4.5, .35), (8., .22))]; R = R * (1 + rough * sum(a * np.sin(d @ w + ph) for w, ph, a in F)); P = d * R[..., None]; P[-1] = P[0]; P = P * [sx, sy, sz]; P[..., 2] = np.maximum(P[..., 2], low * sz); P[..., 1] = P[..., 1] if cut is None else np.maximum(P[..., 1], cut); P = P + np.array(o, float)
    du = np.roll(P[:-1], -1, 0) - np.roll(P[:-1], 1, 0); du = np.concatenate([du, du[:1]]); dv = np.gradient(P, axis=1); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; N[:, -1] = [0, 0, 1.]; i, j = np.meshgrid(np.arange(nu), np.arange(nv), indexing='ij'); k = (i * (nv + 1) + j).ravel(); I = np.concatenate([np.stack([k, k + nv + 1, k + nv + 2], 1), np.stack([k, k + nv + 2, k + 1], 1)]); m = (sx + sy) / 2
    return g.add(P.reshape(-1, 3), N.reshape(-1, 3), np.stack([u * m, v * sz * 1.1], -1).reshape(-1, 2), I, c(l, p))
_IC = {}
def ico(n):
    """정이십면체를 n 번 쪼갠 단위 구: 고르게 퍼진 점"""
    if n in _IC: return _IC[n]
    if n == 0:
        t = (1 + 5 ** .5) / 2; V = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float); I = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    else:
        V, I = ico(n - 1); e = np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1); u, k = np.unique(e, axis=0, return_inverse=True); k = k.reshape(3, -1).T + len(V); V = np.r_[V, V[u].mean(1)]; I = np.concatenate([np.c_[I[:, 0], k[:, 0], k[:, 2]], np.c_[I[:, 1], k[:, 1], k[:, 0]], np.c_[I[:, 2], k[:, 2], k[:, 1]], k])
    _IC[n] = (V / np.linalg.norm(V, axis=1)[:, None], I); return _IC[n]
def vn(P, f, seed):
    """3차원 값 잡음 -1..1"""
    T_ = np.random.RandomState(seed).uniform(-1, 1, (24, 24, 24)); q = P * f + 50.; i = np.floor(q).astype(int); w = q - i; w = w * w * (3 - 2 * w); o = 0.
    for a in (0, 1):
        for b in (0, 1):
            for d in (0, 1): o = o + T_[(i[:, 0] + a) % 24, (i[:, 1] + b) % 24, (i[:, 2] + d) % 24] * (w[:, 0] if a else 1 - w[:, 0]) * (w[:, 1] if b else 1 - w[:, 1]) * (w[:, 2] if d else 1 - w[:, 2])
    return o
def vnorm(P, I): f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); N = np.zeros_like(P); [np.add.at(N, I[:, k], f) for k in range(3)]; return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)
def crag(g, seed, sx, sy, sz, o=(0, 0, 0), l='rock', p='rockc', tris=260, sharp=26., low=-.28, box=.25, flat=0., us=1.):
    """각지고 갈라진 자연석: 무작위 평면으로 쪼갠 덩어리에 결(층)과 금, 거친 요철을 더하고 삼각형 수를 줄인다"""
    from lod import simplify; r = np.random.RandomState(seed); d, I = ico(5); m = 15; K = r.randn(m, 3); K /= np.linalg.norm(K, axis=1)[:, None]; D = r.uniform(.74, 1.06, m); A = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float) + r.randn(6, 3) * .16; K = np.r_[A / np.linalg.norm(A, axis=1)[:, None], K]; D = np.r_[r.uniform(.86, 1., 6), D * (1 + .35 * box)]
    q = np.clip(d @ K.T, 0, None) / D; R = np.clip((q ** sharp).sum(-1) ** (-1 / sharp), .5, 1.5); P = d * R[:, None]; h = np.array([r.uniform(-.35, .35), r.uniform(-.35, .35), 1.]); h /= np.linalg.norm(h); t = (P @ h) * 3.1 + .5 * vn(P, 1.6, seed + 1); s = t - np.floor(t); k = .050 * (s ** 3) * np.clip(.5 + vn(P, 1.3, seed + 2), 0, 1) + .075 * vn(P, 1.7, seed + 3) + .040 * vn(P, 4.1, seed + 4) + .018 * vn(P, 9.3, seed + 5)
    for j in range(3): n = r.randn(3); n /= np.linalg.norm(n); e = (P @ n - r.uniform(-.4, .4) + .10 * vn(P, 2.3, seed + 6 + j)) / .035; k = k - .085 * np.exp(-e * e) * np.clip(.6 + vn(P, 1.1, seed + 9 + j), 0, 1)
    P = d * (R + k)[:, None] * [sx, sy, sz]; P[:, 2] = np.maximum(P[:, 2], low * sz); P[:, 2] = np.where(flat > 0, np.minimum(P[:, 2], sz * (1 - flat) + .15 * (P[:, 2] - sz * (1 - flat))), P[:, 2]); N = vnorm(P, I); S = max(sx, sy, sz); J_ = simplify(I.astype(np.uint32).ravel().copy(), (P / S).astype('f4').copy(), (N * .10).astype('f4').copy(), np.zeros(len(P), np.uint8), tris * 3, .5, 0); J_ = J_[~(P[J_][:, :, 2] <= low * sz + 1e-6).all(1)]
    a = P[J_]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); ax = np.abs(fn).argmax(1); of = r.uniform(0, 2, 2)
    for x, (u, v) in enumerate(((1, 2), (0, 2), (0, 1))):
        k = J_[ax == x]
        if len(k): w, i = np.unique(k, return_inverse=True); g.add(P[w] + np.array(o, float), N[w], P[w][:, [u, v]] * us + of, i.reshape(-1, 3), c(l, p))
    return g
# ---------------------------------------------------------------- 시계탑(2025 년 말 복원, 13 m)
def clockt():
    """화강석 틀에 스테인리스 관을 채운 날개벽 넷, 45도 돌려 끼운 네모 시계, 둘레 담(기부자 이름을 새긴 담과 관을 세운 담)"""
    g = G(); r0, r1, th = .25, 2.15, .175
    for dv, zo, zi in (((.527, -.85), 13., 10.9), ((-.85, -.527), 12.3, 10.5), ((.85, .527), 10.9, 9.6), ((-.527, .85), 10.8, 9.5)):
        M = fr(dv); zt = lambda x: zi + (zo - zi) * (x - r0) / (r1 - r0); q = [(r0, 0), (.47, 0), (.47, zt(.47) - .30), (1.85, zt(1.85) - .30), (1.85, 0), (r1, 0), (r1, zo), (r0, zi)]; ext(g, Polygon(q), -th, th, *STONE, M=M)
        g.b((.47, -.10, 0), (1.85, .10, .10), 'metal', 'dgrey', 'zxX', M=M)
        for s in (-1, 1): x0, x1 = .47, 1.85; V = np.array([(x0, .004 * s, .1), (x1, .004 * s, .1), (x1, .004 * s, zt(x1) - .29), (x0, .004 * s, zt(x0) - .29)]); g.face(xf(M, V), c('metal', 'char'), M[:3, 1] * s)
        for x in np.linspace(.545, 1.775, 12): g.cyl(xf(M, np.array([[x, 0, .10]]))[0], xf(M, np.array([[x, 0, zt(x) - .30 - .16]]))[0], .047, c('metal', 'silver'), 8, None, False)
        for z in np.arange(2.1, zi - .6, 2.1): g.b((.48, -.049, z - .012), (1.84, .049, z + .012), 'metal', 'char', 'zZxX', M=M); [g.b((a - .003, -th - .003, z - .005), (b + .003, th + .003, z + .005), 'metal', 'dgrey', 'zZ', M=M) for a, b in ((r0, .47), (1.85, r1))]
        g.b((1.62, -.62, 0), (1.80, -.48, .14), 'metal', 'black', 'z', M=M)
    M = fr((.527, -.85)) @ Rz(PI / 4); h = .53; g.b((-h, -h, 9.0), (h, h, 10.06), 'metal', 'char', M=M); g.b((-.3, -.3, 8.62), (.3, .3, 9.0), 'metal', 'dgrey', 'Z', M=M); uv = gc(0, 256, 256, 512)
    for k in range(4): g2 = G(); g2.q((-.47, -h - .006), (.47, -h - .006), 9.06, 10.0, d(SHEET), uv=uv); [g2.b(a, b, 'metal', 'char', 'Y') for a, b in (((-h, -h - .035, 9.0), (h, -h, 9.055)), ((-h, -h - .035, 10.005), (h, -h, 10.06)), ((-h, -h - .035, 9.055), (-.475, -h, 10.005)), ((.475, -h - .035, 9.055), (h, -h, 10.005)))]; g.merge(g2, M @ Rz(k * PI / 2))
    # 앞 왼쪽에서 뒤로 돌아 오르는 화강석 담. 바깥쪽 끝에 이름으로 그린 독수리
    o = np.array([.2, -1.2]); A = np.radians(np.linspace(243, 104, 28)); C_ = o + 6.0 * np.c_[np.cos(A), np.sin(A)]; t = np.linspace(0, 1, 28); z1 = .46 + 1.32 * t ** 1.5; sweep(g, C_, np.interp(t, [0, .5, 1], [.62, .48, .34]), -.9, z1, *STONE); sweep(g, o + 6.0 * np.c_[np.cos(A), np.sin(A)], np.interp(t, [0, .5, 1], [.74, .62, .54]), -.9, .10, 'gran', 'bright')
    u0, v0, u1, v1 = gc(0, 0, 512, 256); K = np.radians(np.linspace(109, 141, 9)); R = 6.0 + .19; q = o + R * np.c_[np.cos(K), np.sin(K)]; U = np.linspace(u0, u1, 9)
    for i in range(8): a, b = q[i], q[i + 1]; g.face([(*b, .14), (*a, .14), (*a, 1.44), (*b, 1.44)], d(SHEET), (*(a + b - 2 * o), 0), [(U[8 - i - 1], v0), (U[8 - i], v0), (U[8 - i], v1), (U[8 - i - 1], v1)])
    # 관을 세운 담: 탑 뒤에서 시작해 오른쪽으로 낮아진다
    B = LineString([(-.6, 5.75), (1., 5.62), (2.7, 5.3), (4.4, 4.95), (6.2, 4.5), (8.1, 3.9), (10., 3.2), (11.9, 2.45), (13.7, 1.7), (15.4, .9)]).segmentize(.65); C_ = np.array(B.coords); L = np.r_[0, np.cumsum(np.hypot(*np.diff(C_, axis=0).T))]; H = np.interp(L, [0, 1.5, 4, 7.5, 11, 14.6, 17], [2.95, 2.95, 2.75, 2.05, 1.35, .66, .42]); sweep(g, C_, .5, -.9, .30, *STONE); k = H > .72; sweep(g, C_[k], .46, H[k] - .20, H[k], *STONE, bot=True); k2 = ~k; k2[np.nonzero(k)[0][-1]] = True; sweep(g, C_[k2], .46, .30, np.minimum(H[k2], .72), *STONE)
    a = C_[0]; g.b((a[0] - .10, a[1] - .24, .3), (a[0] + .16, a[1] + .24, 2.94), 'metal', 'steel', 'z'); Lm = L[k][-1]; sweep(g, C_[k], .02, .30, H[k] - .19, 'metal', 'char', False)
    for s in np.arange(.30, Lm - .05, .135): p = B.interpolate(s).coords[0]; h = np.interp(s, L, H); g.cyl((*p, .30), (*p, h - .20), .046, c('metal', 'silver'), 6, None, False)
    return g
# ---------------------------------------------------------------- 정문 문주
def gatep():
    """두 겹 화강석 판과 그 사이 검은 돌벽, 한자 현판, 등, 길 쪽 큰 액자. 앞뒤가 같아 돌려 세우면 길 건너편 것이 된다. 길은 +x 쪽"""
    g = G(); S = ('gran', 'mgran'); C = c(*S); W = 1.5; g.b((-1.22, -1.75, -.7), (1.22, 1.75, .30), 'gran', 'warm', 'z'); g.b((-1.18, -1.71, .30), (1.18, 1.71, .325), 'gran', 'bright', 'z'); z0, zt, x0, xt = .325, 4.22, .95, 1.46
    pr = lambda z, zs: x0 + (xt - x0) * (1 - np.sqrt(np.clip(1 - np.clip((z - zs) / (zt - zs), 0, 1) ** 2, 0, 1)))                    # 위로 갈수록 바깥으로 벌어지는 부채꼴 골
    n = 5; k = 8; Z = np.r_[z0, 1.36, 2.46, 3.34, np.linspace(3.44, zt, 10)]; fr_ = np.linspace(0, 1, k + 1); rb = np.sin(PI * fr_) ** .55; zs = 3.34 + .50 * rb; deep = np.clip((Z[:, None] - z0) * 4, 0, 1) * (.018 + .13 * np.clip((Z[:, None] - 3.0) / 1.2, 0, 1)); X = np.array([pr(z, zs) for z in Z]) - deep * rb
    for s in (1, -1):
        for f_ in range(n):
            y_ = -W + (f_ + fr_) * 2 * W / n; V = np.stack([X * s, np.broadcast_to(y_, X.shape), np.broadcast_to(Z[:, None], X.shape)], -1); N = np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0)) * s; N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; m = k + 1; a, b = np.meshgrid(np.arange(len(Z) - 1), np.arange(k), indexing='ij'); q = (a * m + b).ravel(); I = np.concatenate([np.stack([q, q + 1, q + m + 1], 1), np.stack([q, q + m + 1, q + m], 1)]); g.add(V.reshape(-1, 3), N.reshape(-1, 3), np.stack([V[..., 1], V[..., 2]], -1).reshape(-1, 2), I if s > 0 else I[:, ::-1], C)
        o = [(.40, z0), (x0 - .002, z0), (x0 - .002, 3.42), *[(float(pr(z, 3.42)), z) for z in np.linspace(3.5, zt, 9)], (xt, 4.40), (xt - .03, 4.47), (xt - .10, 4.50), (.66, 4.50), (.53, 4.47), (.43, 4.39), (.40, 4.28)]; ext(g, Polygon([(x * s, z) for x, z in o[:3] + o[3:]]), -W, W, *S, ang=40.)
        for z in (1.36, 2.46): [g.b((min(.40 * s, .955 * s), y - .004, z), (max(.40 * s, .955 * s), y + .004, z + .010), 'concrete_in', 'dgrey', 'zZ') for y in (-W, W)]; g.b((min(.93 * s, .956 * s), -W, z), (max(.93 * s, .956 * s), W, z + .010), 'concrete_in', 'dgrey', 'zZ')
    r = np.random.RandomState(4)
    for sd in (-1, 1):                                                    # 사이에 낀 검푸른 돌: 거친 돌을 층층이
        for i in range(20):
            z = z0 + i * .195; w = r.uniform(-.14, .14)
            for a, b in ((-.40, w), (w, .40)): dp_ = r.uniform(1.24, 1.32); g.b((a + .004, min(sd * 1.0, sd * dp_), z + .006), (b - .004, max(sd * 1.0, sd * dp_), z + .190), 'gran', ('gstone2', 'dgreen2', 'dgrey')[r.randint(3)], 'xX' + ('Y' if sd < 0 else 'y'))
    g.b((-.40, -1.2, z0), (.40, 1.2, 4.2), 'concrete_in', 'char', 'zxX')
    for s in (-1, 1):
        y = 1.38 * s; g.b((-.19, min(y, y - .10 * s), 1.42), (.19, max(y, y - .10 * s), 3.16), 'metal', 'dgreen'); g.b((-.215, min(y - .02 * s, y - .10 * s), 1.395), (.215, max(y - .02 * s, y - .10 * s), 3.185), 'metal', 'dgrey'); tx(g, '釜山大學校', (0, y + .006 * s, 3.12), (-s, 0, 0), (0, 0, 1), .245, vert=True, font=SERIF, step=1.36)
        g.pipe([(0, 1.30 * s, 3.45), (0, 1.55 * s, 3.62), (0, 1.55 * s, 4.62)], .022, 'metal', 'dgrey', 7); g.lathe([(.02, 4.60), (.06, 4.63), (.07, 4.66)], 'metal', 'dgrey', 10, (0, 1.55 * s, 0)); a = np.linspace(-PI / 2, PI / 2, 9); g.lathe([(.165 * np.cos(v), 4.82 + .165 * np.sin(v)) for v in a], 'plastic', 'cream', 16, (0, 1.55 * s, 0), f=2)
        for k_ in range(4): e = k_ * PI / 2 + PI / 4; g.pipe([(np.cos(e) * r_, 1.55 * s + np.sin(e) * r_, z) for r_, z in ((.03, 4.56), (.20, 4.62), (.255, 4.78), (.24, 4.93))], .010, 'metal', 'dgrey', 4)
    # 길 쪽 액자
    g.b((.94, -.98, .62), (1.03, .98, 3.36), 'metal', 'silver', 'x'); u0, v0, u1, v1 = gc(0, 512, 256, 868); g.quads(np.array([[(1.034, -.93, .67), (1.034, .93, .67), (1.034, .93, 3.31), (1.034, -.93, 3.31)]]), d(SHEET), np.array([[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]])); return g
def gbox():
    """정문 수위실: 유리 네 면의 작은 초소"""
    g = G(); w, dp, h = 1.25, 1.0, 2.55; g.b((-w - .15, -dp - .15, -.5), (w + .15, dp + .15, .15), 'concrete_in', 'grey', 'z'); g.b((-w, -dp, .15), (w, dp, .95), 'metal', 'offwhite', 'z'); g.b((-w + .03, -dp + .03, .95), (w - .03, dp - .03, 2.2), 'plastic', 'black', 'zZ', f=5)
    for x in np.linspace(-w, w, 4): [g.b((x - .035, y - .035, .95), (x + .035, y + .035, 2.2), 'metal', 'offwhite', 'zZ') for y in (-dp, dp)]
    for y in np.linspace(-dp, dp, 3): [g.b((x - .035, y - .035, .95), (x + .035, y + .035, 2.2), 'metal', 'offwhite', 'zZ') for x in (-w, w)]
    g.b((-w, -dp, 2.2), (w, dp, h), 'metal', 'offwhite'); g.rb((-w - .45, -dp - .45, h), (w + .45, dp + .45, h + .18), .05, 'metal', 'pnublue'); g.b((w - .02, -.4, .15), (w + .015, .4, 2.15), 'metal', 'silver'); g.b((w, -.32, 1.0), (w + .02, .32, 2.05), 'plastic', 'black', f=5); return g
def stbol(): g = G(); g.lathe([(.21, -.1), (.21, .40), (.19, .45), (0, .47)], 'gran', 'bright', 16); return g
# ---------------------------------------------------------------- 무지개문, 옛 수위실
def arch():
    """무지개문: 폭 15.8 m, 높이 12.3 m. 다리 밑동은 두 갈래로 갈라진다. 꼭대기에 종"""
    g = G(); t = np.linspace(-1, 1, 81); t = np.sign(t) * np.abs(t) ** .8; x, z = 7.9 * t, 12.3 * (1 - np.abs(t) ** 2.45); d = np.gradient(np.c_[x, z], axis=0); d /= np.hypot(*d.T)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; th = .44 + 1.50 * np.abs(t) ** 3.2; O, I = np.c_[x, z], np.c_[x, z] - n * th[:, None]; I[:, 1] = np.maximum(I[:, 1], 0); I[0, 1] = I[-1, 1] = 0; ex = lambda Q, k: Q[k] + (Q[k] - Q[k + (1 if k == 0 else -1)]) / max(.05, abs(Q[k][1] - Q[k + (1 if k == 0 else -1)][1])) * 1.2
    P = Polygon([(O[0][0] - .22, -1.2), *O, (O[-1][0] + .22, -1.2), (I[-1][0] - .02, -1.2), *I[::-1], (I[0][0] + .02, -1.2)]).buffer(0)
    for s in (-1, 1): P = P.difference(Polygon([(s * 6.66, -1.3), (s * 6.66, 0), (s * 6.68, 1.2), (s * 6.78, 2.1), (s * 6.98, 1.2), (s * 7.24, 0), (s * 7.5, -1.3)]))
    dp = lambda x, z: .42 + .22 * np.clip(1 - np.asarray(z, float) / 12.3, 0, 1) ** 1.2; ext(g, P, lambda x, z: -dp(x, z), dp, 'wall', 'white', ang=40.)
    zc = 11.8; g.b((-.55, -.30, zc - .02), (.55, .30, zc + .03), 'metal', 'offwhite'); g.y((0, 0, zc), (0, 0, zc - .28), .03, 'metal', 'dgrey', 8); g.lathe([(.05, 0), (.15, -.03), (.20, -.12), (.225, -.32), (.27, -.52), (.34, -.63), (.35, -.68), (.31, -.68), (.23, -.5), (0, -.26)][::-1], 'metal', 'brass', 18, (0, 0, zc - .26)); g.y((0, 0, zc - .5), (0, 0, zc - 1.02), .018, 'metal', 'dgrey', 6); g.lathe([(0, 0), (.05, .03), (.06, .08), (0, .12)], 'metal', 'dgrey', 8, (0, 0, zc - 1.10)); g.y((0, 0, 12.25), (0, 0, 12.62), .02, 'metal', 'dgrey', 6); return g
def ghouse():
    """옛 수위실: 살짝 벌어진 타원 통, 두 줄 창"""
    g = G(); sy = .757; n = 48; L = lambda pr, l, p, f=1: g.lathe(pr, l, p, n, (0, 0, 0), 1., sy, f); L([(3.80, -.6), (3.76, 0), (3.68, 1.0), (3.68, 1.06), (3.60, 1.06)], 'wall', 'white'); L([(3.60, 1.06), (3.57, 3.02)], 'plastic', 'gteal', 4); L([(3.57, 3.00), (3.66, 3.0), (3.64, 3.62), (3.50, 3.62), (3.50, 3.50), (0, 3.52)], 'wall', 'white')
    for i in range(30):
        a = 2 * PI * i / 30 + .03; M = T(3.60 * np.cos(a), 3.60 * sy * np.sin(a), 0); v = np.array([np.cos(a), np.sin(a) / sy]); M = M @ Rz(np.arctan2(v[1], v[0])); w = .045 if i % 2 else .07; g.b((-.04, -w, 1.06), (.035, w, 3.01), 'metal', 'offwhite', 'xzZ', M=M)
    for z, w in ((1.09, .05), (1.80, .06), (2.97, .05)): L([(3.57, z - w), (3.635, z - w), (3.63, z + w), (3.57, z + w)], 'metal', 'offwhite')
    a = -.62; M = T(3.70 * np.cos(a), 3.70 * sy * np.sin(a), 0) @ Rz(np.arctan2(np.sin(a) / sy, np.cos(a))); g.b((-.25, -.5, -.02), (.05, .5, 2.12), 'metal', 'offwhite', 'z', M=M); g.b((-.2, -.42, .08), (.06, .42, 2.04), 'plastic', 'gteal', 'z', M=M, f=4); g.b((.05, -.7, -.5), (.75, .7, .02), 'concrete_in', 'grey', 'z', M=M); return g
# ---------------------------------------------------------------- 웅비의 탑
BZ = ('metal', 'bronze')
def eagle(g, M):
    """날아오르는 독수리(청동). 앞 = -y, 원점 = 발"""
    q = G(); el = lambda a, b, r0, r1, n=12: None
    sp = [(np.array([0, .62, .55]), .02, .05), (np.array([0, .40, .60]), .17, .13), (np.array([0, .10, .74]), .27, .24), (np.array([0, -.18, .95]), .29, .27), (np.array([0, -.40, 1.18]), .21, .20), (np.array([0, -.54, 1.36]), .15, .15), (np.array([0, -.66, 1.47]), .14, .13), (np.array([0, -.78, 1.47]), .10, .10), (np.array([0, -.88, 1.42]), .05, .06), (np.array([0, -.95, 1.34]), .008, .01)]
    P = np.array([s[0] for s in sp]); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; u = np.cross(np.tile([1., 0, 0], (len(P), 1)), d); t = np.linspace(0, 2 * PI, 13); V = np.array([[p + np.array([1., 0, 0]) * rx * np.cos(a) + k * rz * np.sin(a) for a in t] for (p, rx, rz), k in zip(sp, u)]); i, j = np.meshgrid(np.arange(len(P) - 1), np.arange(12), indexing='ij'); k = (i * 13 + j).ravel(); N = np.array([[np.array([1., 0, 0]) * np.cos(a) + k_ * np.sin(a) for a in t] for k_ in u]); I = np.concatenate([np.stack([k, k + 13, k + 14], 1), np.stack([k, k + 14, k + 1], 1)]); W = V.reshape(-1, 3); n_ = np.cross(W[I[:, 1]] - W[I[:, 0]], W[I[:, 2]] - W[I[:, 0]]); fl = (n_ * N.reshape(-1, 3)[I[:, 0]]).sum(1) < 0; I[fl] = I[fl][:, ::-1]; q.add(W, N.reshape(-1, 3), np.zeros((len(W), 2)), I, c(*BZ))
    def blade(a, b, up, w0, w1, sag, m=4):
        """깃털 하나: a->b, 폭 w0->w1, 끝은 둥글게, 앞뒤 두 겹"""
        a, b, up = (np.asarray(v, float) for v in (a, b, up)); e = b - a; L = np.linalg.norm(e); s = np.cross(e / L, up); s /= np.linalg.norm(s); t = np.linspace(0, 1, m + 1); w = (w0 + (w1 - w0) * t) * np.where(t > .99, .35, 1.); C_ = a + e * t[:, None] - up * (sag * t * t)[:, None]; A, B = C_ + s * w[:, None] / 2, C_ - s * w[:, None] / 2; V = np.r_[A, C_ + up * .012, B]; n = m + 1; i = np.arange(m); I = np.concatenate([np.stack([i + o, i + o + 1, i + o + n + 1], 1) for o in (0, n)] + [np.stack([i + o, i + o + n + 1, i + o + n], 1) for o in (0, n)]); N = np.r_[np.tile(up + s * .35, (n, 1)), np.tile(up, (n, 1)), np.tile(up - s * .35, (n, 1))]; N /= np.linalg.norm(N, axis=1)[:, None]; k = np.cross(V[I[0, 1]] - V[I[0, 0]], V[I[0, 2]] - V[I[0, 0]]) @ up < 0; I = I[:, ::-1] if k else I
        q.add(V, N, np.zeros((len(V), 2)), I, c(*BZ)); q.add(V - up * .004, -N, np.zeros((len(V), 2)), I[:, ::-1], c(*BZ))
    for s, el_ in ((-1, 1.02), (1, .42)):                                # 한쪽은 높이 들고 한쪽은 펼친 날개
        ce, se = np.cos(el_), np.sin(el_); X = np.array([s * ce, .12, se]); X /= np.linalg.norm(X); Yb = np.array([0, .66, -.75]); up = np.cross(X, Yb) * s; up /= np.linalg.norm(up); up = up if up[2] > 0 or el_ > .9 else -up; o = np.array([s * .20, -.16, 1.02]); bone = lambda t: o + X * 2.05 * t + Yb * (-.30 * np.sin(PI * min(t, 1.) * .62)) + up * (.22 * np.sin(PI * t * .8)); Tn = 13
        for i in range(Tn): t = .10 + .86 * i / (Tn - 1); k = max(0., (t - .45) / .55); dr = Yb * (1 - k * .80) + X * (k * 1.05 + .06); dr /= np.linalg.norm(dr); ln = .72 + .16 * np.sin(PI * t) + .22 * k; blade(bone(t) - Yb * .06, bone(t) + dr * ln, up, .24, .15, .10 + .06 * k)
        for i in range(9): t = .06 + .84 * i / 8; k = max(0., (t - .5) / .5); dr = Yb * (1 - k * .7) + X * (k * .8); dr /= np.linalg.norm(dr); blade(bone(t) - Yb * .09 + up * .035, bone(t) + dr * .40 + up * .02, up, .27, .20, .03, 2)
        for a, b in zip(np.linspace(0, .97, 9)[:-1], np.linspace(0, .97, 9)[1:]): q.cyl(bone(a) - Yb * .05, bone(b) - Yb * .05, .085 * (1 - a * .72) + .01, c(*BZ), 7, .085 * (1 - b * .72) + .01, False)
    for i in range(7): a = (i - 3) * .17; blade((0, .50, .60), (np.sin(a) * .62, .50 + np.cos(a) * .62, .42), (0, .25, 1.), .13, .17, .03, 3)
    for s in (-1, 1): q.cyl((s * .11, .02, .62), (s * .13, -.04, .08), .055, c(*BZ), 7, .035, False); [q.cyl((s * .13, -.04, .07), (s * .13 + np.sin(a) * .16, -.04 - np.cos(a) * .16, .02), .022, c(*BZ), 5, .008, False) for a in (-.5, 0, .5, PI)]
    return g.merge(q, M)
def cylx(g, V, I, r, z, C):
    """평면 글자를 원기둥에 감는다"""
    a = V[:, 0] / r; g.add(np.c_[r * np.sin(a), -r * np.cos(a), z + V[:, 1]], np.c_[np.sin(a), -np.cos(a), 0 * a], V, I, C)
def utow():
    """웅비의 탑: 흰 벽돌 기둥 15.6 m, 네 사람 돋을새김, 雄飛의 塔, 꼭대기의 청동 독수리"""
    g = G(); r = .84; g.lathe([(1.55, -.8), (1.55, .16), (1.50, .20), (1.25, .20), (1.25, .42), (1.20, .46), (r, .46)], *STONE, 32); g.lathe([(r, .46), (r - .02, 15.0)], 'tile_wall_w', 'white', 32); g.lathe([(r - .02, 14.75), (.92, 14.80), (.92, 15.05), (.97, 15.10), (.97, 15.52), (.92, 15.58), (0, 15.60)], 'wall', 'white', 32); eagle(g, T(0, 0, 15.60) @ Rz(.35) @ S(1.12))
    for i, ch in enumerate('雄飛의塔'): V, I, w = glyphs.glyph(ch, SERIF); h = .56; cylx(g, (V - [w / 2, 0]) * h, I, r + .012, 11.0 - i * .86, c('metal', 'char'))
    for k in range(4):                                                   # 돋을새김 넷: 두루마기 차림 사람
        q = G(); W = ('wall', 'white'); q.lathe([(.30, 0), (.29, .5), (.22, 1.15), (.25, 1.55), (.27, 1.80), (.20, 1.98), (.085, 2.06), (.08, 2.14)], *W, 12, (0, 0, 0), 1., .72); a = np.linspace(-PI / 2, PI / 2, 8); q.lathe([(.125 * np.cos(v), 2.27 + .155 * np.sin(v)) for v in a], *W, 12)
        for s in (-1, 1): e = (k * 5 + (s > 0) * 3) % 4; hnd = ((s * .20, -.24, 1.30), (s * .30, -.20, 2.45), (s * .10, -.28, 1.55), (s * .36, -.10, .95))[e]; q.pipe([(s * .25, 0, 1.82), (s * .36, -.08, 1.48 if e != 1 else 2.05), hnd], .062, *W, 7)
        q.b((-.34, -.16, -.16), (.34, .30, 0), *W); g.merge(q, Rz(k * PI / 2) @ T(0, -r - .02, 2.55))
    V = np.array([(-.42, .75), (-.14, .28), (-.05, .42), (0, .9), (.05, .42), (.14, .28), (.42, .75), (.30, .20), (.10, .02), (.16, -.30), (0, -.18), (-.16, -.30), (-.10, .02), (-.30, .20)]); v, I = tri(Polygon(V)); cylx(g, v, I, r + .012, 5.6, c('metal', 'char')); return g
def uwall():
    """웅비의 탑 밑 길모퉁이의 굽은 흰 벽. 앞(-y) = 모퉁이"""
    g = G(); A = np.radians(np.linspace(-152, -28, 25)); C_ = np.c_[4.3 * np.cos(A), 4.3 * np.sin(A) + .4]; sweep(g, C_, .30, -2.6, .42, 'wall', 'offwhite'); sweep(g, C_, .40, .42, .52, *STONE, bot=True); [g.b((-.5 + 0 * i, -4.12, -.62 + 0 * i), (.5, -4.09, -.12), 'metal', 'dgreen', 'Y') for i in (0,)]; tx(g, '웅비의 탑', (0, -4.122, -.46), (1, 0, 0), (0, 0, 1), .15); return g
# ---------------------------------------------------------------- 문창대
def mstone():
    """文昌臺: 둥근 바위 위에 바위 받침, 그 위에 세운 선돌"""
    g = G(); rock(g, 21, 1.32, .74, .66, (0, .05, .60), nu=24, nv=10, sharp=8., low=-1., box=.8); rock(g, 32, .70, .46, 1.06, (.05, .05, 2.20), nu=24, nv=14, sharp=10., rough=.03, low=-1.0, box=.9, cut=-.37); tx(g, '文昌臺', (.05, -.326, 2.98), (1, 0, 0), (0, 0, 1), .37, 'concrete_in', 'char', vert=True, font=SERIF, step=1.38)
    rock(g, 5, 2.4, 1.3, 1.0, (-1.6, -1.05, 0), nu=24, nv=9, sharp=6.); rock(g, 9, 1.5, .95, .70, (1.55, -1.25, 0), sharp=7.); rock(g, 2, .75, .55, 1.05, (2.35, .35, 0), sharp=9.); return g
def mplaq():
    """문창대 오르는 길목의 안내석: 거친 돌에 검은 돌판"""
    g = G(); P = Polygon([(-.52, -.4), (-.56, .5), (-.60, 1.35), (-.50, 1.72), (-.22, 1.95), (.10, 2.02), (.42, 1.86), (.58, 1.50), (.56, .8), (.50, 0), (.48, -.4)]).buffer(-.05, quad_segs=2).buffer(.05, quad_segs=2); ext(g, P, -.17, .17, 'gran', 'mgran', ang=50.); g.b((-.36, -.185, .55), (.40, -.165, 1.62), 'marble', 'black', 'Y'); g.q((-.34, -.187), (.38, -.187), .57, 1.60, d(SHEET), uv=gc(768, 0, 948, 256)); return g
def _rk(seed, s, p, n=260, **k): return lambda: crag(G(), seed, s[0] / 2, s[1] / 2, s[2] * .62, (0, 0, s[2] * .24), p=p, tris=n, low=-.55, **k)
def lstone(t, h=2.1, w=1.1, th=.62, seed=4, font=SERIF, k=.27, q='char'):
    """글자를 새긴 선돌: 네모진 자연석과 받침돌"""
    g = G(); rock(g, seed, w / 2, th / 2, h / 2, (0, 0, .22 + h / 2), 'rock', 'warm', nu=28, nv=16, sharp=13., rough=.05, low=-1., box=1., cut=-th * .41); n = len(t); z = .22 + h * .5 + (n - 1) / 2 * 1.45 * k + k * .5; tx(g, t, (0, -th * .41 - .004, z), (1, 0, 0), (0, 0, 1), k, 'concrete_in', q, vert=True, font=font, step=1.45); crag(g, seed + 7, w * .74, th * 1.0, .34, (0, 0, .02), p='gstone', tris=200, low=-.5); return g
def s1016():
    """10.16 부마민중항쟁탑: 화강석 받침 위의 비틀린 청동 조각"""
    g = G(); g.b((-.62, -.48, -.4), (.62, .48, 2.25), *STONE, 'z'); g.b((-.50, -.50, 1.86), (.50, -.47, 2.10), 'metal', 'bronze', 'Y'); tx(g, '10.16부마민중항쟁탑', (0, -.503, 1.95), (1, 0, 0), (0, 0, 1), .066); [g.b((-.36, -.484, 1.50 - i * .095), (-.36 + w, -.480, 1.53 - i * .095), 'concrete_in', 'dgrey', 'Y') for i, w in enumerate((.42, .30, .50, .58, .44, .52, .36, .55, .40, .28))]
    PT = ('gran', 'patina')
    def f(u, v):                                                         # 비틀려 솟는 몸: 세로 주름과 거친 덩어리
        a = 2 * PI * u; z = 2.55 * v; tw = 2.6 * v + .4; R = (.36 + .22 * math.sin(PI * min(1, v * 1.12)) - .16 * v) * (1 + .20 * math.sin(3 * a + 5 * v) + .13 * math.sin(5 * a - 9 * v) + .07 * math.sin(9 * a + 14 * v) + .05 * math.sin(13 * a - 21 * v)); k = min(1., (1 - v) / .10); R *= math.sqrt(max(0., 1 - (1 - k) ** 2)); x = R * math.cos(a) * 1.12; y = R * math.sin(a) * .74
        return (x * math.cos(tw) - y * math.sin(tw) + .52 * v * v + .10 * math.sin(4 * v), x * math.sin(tw) + y * math.cos(tw) + .05 * math.sin(6 * v), 2.22 + z + .05 * math.sin(7 * a + 11 * v) * v)
    g.surf(f, 40, 26, *PT)
    def limb(P, r, seed):                                                # 끝이 둥글게 줄어드는 울퉁불퉁한 가지
        P = np.array(P, float); t = np.linspace(0, 1, 13); Q = np.stack([np.interp(t, np.linspace(0, 1, len(P)), P[:, i]) for i in range(3)], 1); Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4; rs = random.Random(seed); W = [r * (1 + .28 * rs.uniform(-1, 1)) * math.sqrt(max(.02, 1 - max(0, (v - .72) / .28) ** 2)) * (1.25 - .5 * v) for v in t]
        W[-1] = .004; tube(g, Q, W, *PT, 9)
    limb([(.42, 0, 3.9), (.62, -.03, 4.45), (.86, -.05, 4.80), (1.14, .02, 4.86)], .15, 3); limb([(.10, 0, 3.4), (.52, .06, 2.95), (.80, .06, 2.40), (.88, .02, 1.72)], .13, 5); limb([(.20, .05, 4.3), (.02, .10, 4.75), (-.22, .06, 4.95)], .10, 9); return g
def lets(t, h=.62):
    """잔디에 세운 흰 글자"""
    g = G(); w = [0. if ch == ' ' else glyphs.glyph(ch)[2] for ch in t]; W = sum((q if q else .5) + .14 for q in w) * h; x = -W / 2; g.b((-W / 2 - .1, -.12, -.25), (W / 2 + .1, .12, .04), 'concrete_in', 'grey', 'z')
    for ch, q in zip(t, w):
        if q:
            for P in polys(glyphs.shape(ch)): ext(g, shapely.affinity.translate(shapely.affinity.scale(P, h, h, origin=(0, 0)), x, .10 + .09 * h), -.06, .06, 'metal', 'white')
        x += ((q if q else .5) + .14) * h
    return g
# ---------------------------------------------------------------- 넉넉한터 시설
MINT = ('metal', 'lmint')
def tube(g, P, r, l, p, n=8, closed=False, f=1):
    """이음매 없이 부드러운 관. r 은 숫자나 점마다의 굵기"""
    P = np.asarray(P, float); m = len(P); r = np.broadcast_to(np.asarray(r, float), m); D = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; a = np.array([0, 0, 1.]) if abs(D[0, 2]) < .8 else np.array([1., 0, 0]); U = []
    for d in D: a = a - d * (a @ d); a = a / np.linalg.norm(a); U.append(a)
    U = np.array(U); V = np.cross(D, U)
    if closed:                                                             # 한 바퀴 돌아온 틀의 비틀림을 고르게 나눈다
        q = U[-1] - D[0] * (U[-1] @ D[0]); tw = math.atan2(q @ V[0], q @ U[0]); w = -tw * np.arange(m) / m; U, V = U * np.cos(w)[:, None] + V * np.sin(w)[:, None], V * np.cos(w)[:, None] - U * np.sin(w)[:, None]; P, U, V, r = [np.concatenate([x, x[:1]]) for x in (P, U, V, r)]; m += 1
    t = np.linspace(0, 2 * PI, n + 1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; N = U[:, None] * np.cos(t)[None, :, None] + V[:, None] * np.sin(t)[None, :, None]; X = P[:, None] + N * r[:, None, None]; i, j = [v.ravel() for v in np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij')]; k = i * (n + 1) + j; I = np.concatenate([np.stack([k, k + 1, k + n + 2], 1), np.stack([k, k + n + 2, k + n + 1], 1)])
    uv = np.stack(np.broadcast_arrays(t[None] * r.mean(), s[:, None]), -1); g.add(X.reshape(-1, 3), N.reshape(-1, 3), uv.reshape(-1, 2), I, c(l, p, f)); return g
def pane(g, a, b, z0, z1, p='lmint', n=None, f=7):
    """비치는 유리 한 장(onet 셰이더 f=7)"""
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); n = np.array([(b - a)[1], -(b - a)[0], 0]) / L; z = z0 if np.ndim(z0) else (z0, z0); y = z1 if np.ndim(z1) else (z1, z1); g.add([(*a, z[0]), (*b, z[1]), (*b, y[1]), (*a, y[0])], n, [(0, z[0]), (L, z[1]), (L, y[1]), (0, y[0])], [(0, 1, 2), (0, 2, 3)], c('plastic', p, f)); return g
def tiles(g, x0, y0, x1, y1, z, l='granite_floor', p='grey'): return g.b((x0, y0, z - .02), (x1, y1, z), l, p, 'zxXyY')
LT = dict(w=4.0, dp=5.8, z1=5.85, zr=8.55, sx=(-.1, 4.0), lx=(-1.3, -.1), rx=2.85, sy=(.22, 1.36, 1.50, 2.64))          # 북쪽 승강기 탑: 반폭, 깊이, 위층 바닥, 지붕 밑, 계단 구멍·왼참·오른참, 앞뒤 계단 폭
def ltn():
    """북쪽 승강기 탑(틀·계단·바닥·승강기). 앞 = 광장, 왼쪽에 승강기, 오른쪽에 꺾인 계단"""
    g = G(); w, D, Z, R = LT['w'], LT['dp'], LT['z1'], LT['zr']; CO = ('concrete_in', 'offwhite'); a0, a1 = LT['lx']; rx = LT['rx']; y0, y1, y2, y3 = LT['sy']; g.b((-w, 0, -.6), (w, D, 0), *CO, 'z'); tiles(g, -w, 0, w, D, .012)
    g.b((-w - .30, .02, -.6), (-w, D, Z - .3), *CO, 'z'); g.b((w, .02, -.6), (w + .32, D, Z - .3), *CO, 'z'); g.b((-w, D - .3, 0), (w, D, Z - .3), *CO, 'zxX'); g.b((a0, y3 + .06, 0), (w, y3 + .22, Z - .3), *CO, 'z')
    for x0, x1, q0, q1 in ((-w - .45, a0, -.5, D + .1), (a0, a1, -.5, y1 + .06), (a0, w + .45, y3 + .05, D + .1), (a1, w + .45, -.5, y0 - .04), (w - .02, w + .45, y0 - .04, y3 + .05)): g.b((x0, q0, Z - .34), (x1, q1, Z), *CO)          # 위층 바닥: 계단 자리만 뚫림
    tiles(g, -w, .1, a0, D, Z + .012); tiles(g, a0, .1, a1, y1 + .05, Z + .012); tiles(g, a0, y3 + .06, w, D, Z + .012); g.b((-w - .5, -.55, R), (w + .5, D + .3, R + .30), *CO)
    for x in (-w + .10, a0, w - .10):                                     # 기둥과 테
        for q0, q1 in ((0., Z - .34), (Z, R)): g.b((x - .08, .02, q0), (x + .08, .18, q1), *MINT, 'zZ')
    for x in (-w + .10, w - .10): g.b((x - .08, D - .20, Z), (x + .08, D - .04, R), *MINT, 'zZ')
    for z in (.06, 2.93, Z - .40, Z + .06, R - .06): g.b((-w, .04, z - .06), (w, .16, z + .06), *MINT, 'xX') if z != .06 else g.b((a0, .04, z - .06), (w, .16, z + .06), *MINT, 'xX')
    for z in (Z + .06, R - .06): g.b((-w, D - .18, z - .06), (w, D - .06, z + .06), *MINT, 'xX') if z > Z + 1 else [g.b((p, D - .18, z - .06), (q, D - .06, z + .06), *MINT, 'xX') for p, q in ((-w, -.6), (1.4, w))]; [g.b((x - .06, 0.1, z - .06), (x + .06, D - .1, z + .06), *MINT, 'yY') for x in (-w + .08, w - .08)]
    g.b((-3.75, .05, 2.25), (-1.5, .15, 2.35), 'metal', 'steel'); [g.b((x - .05, .05, 0), (x + .05, .15, 2.35), 'metal', 'steel') for x in (-3.72, -1.55)]          # 드나드는 문틀
    # 계단: 앞 계단 둘은 오른쪽 참에서 왼쪽으로, 뒤 계단 둘은 왼쪽에서 오른쪽 참으로 오른다
    def flight(xa, xb, za, zb, q0, q1):
        n = 9; dx, dz = (xb - xa) / n, (zb - za) / n
        for i in range(n): x = xa + dx * i; z = za + dz * (i + 1); g.b((x, q0 + .04, z - .045), (x + dx * 1.12, q1 - .04, z), 'metal', 'dgrey')
        for y in (q0, q1): P = Polygon([(xa, za - .16), (xb, zb - .16), (xb, zb + .12), (xa, za + .12)]); ext(g, P, y - .025, y + .025, *MINT)
        for y in (q0, q1): g.pipe([(xa, y, za + .92), (xb, y, zb + .92)], .022, 'metal', 'steel', 6); [g.y((xa + (xb - xa) * t, y, za + (zb - za) * t + .1), (xa + (xb - xa) * t, y, za + (zb - za) * t + .92), .012, 'metal', 'steel', 5, None, False) for t in (.02, .34, .66, .98)]
    h = Z / 4; flight(a1, rx, 0, h, y2, y3); flight(rx, a1, h, 2 * h, y0, y1); flight(a1, rx, 2 * h, 3 * h, y2, y3); flight(rx, a1, 3 * h, 4 * h, y0, y1)
    for z in (h, 3 * h): g.b((rx, y0, z - .16), (w - .1, y3, z), 'metal', 'dgrey'); g.b((rx - .02, y0 - .02, z - .18), (w - .1, y0 + .02, z + .10), *MINT); g.pipe([(rx, y0, z + .92), (w - .16, y0, z + .92), (w - .16, y3, z + .92), (rx, y3, z + .92)], .022, 'metal', 'steel', 6)
    g.b((a0, y0, 2 * h - .16), (a1, y3, 2 * h), 'metal', 'dgrey'); g.b((a0 - .02, y0 - .02, 2 * h - .18), (a1, y0 + .02, 2 * h + .10), *MINT); g.b((a0 - .04, y0, 2 * h - .18), (a0, y3, 2 * h + .10), *MINT); g.pipe([(a0, y3, 2 * h + .92), (a0, y0, 2 * h + .92), (a1, y0, 2 * h + .92)], .022, 'metal', 'steel', 6); g.b((a0, y1 + .02, 0), (a0 + .06, y1 + .08, 2 * h - .16), *MINT, 'zZ'); g.b((a0, y0, 0), (a0 + .05, y1 + .05, 1.05), 'metal', 'steel')
    g.pipe([(a0, y1 + .10, Z + 1.05), (a0, y3 + .02, Z + 1.05), (w - .15, y3 + .02, Z + 1.05), (w - .15, y0, Z + 1.05), (a1 + .05, y0, Z + 1.05)], .024, 'metal', 'steel', 6); [g.y((x, y, Z), (x, y, Z + 1.05), .016, 'metal', 'steel', 5, None, False) for x, y in ((a0, y1 + .1), (a0, y3 + .02), (1.2, y3 + .02), (2.6, y3 + .02), (w - .15, y3 + .02), (w - .15, y0), (2.6, y0), (1.2, y0), (a1 + .05, y0))]; g.pipe([(a0, y1 + .10, Z + .55), (a0, y3 + .02, Z + .55), (w - .15, y3 + .02, Z + .55), (w - .15, y0, Z + .55), (a1 + .05, y0, Z + .55)], .014, 'metal', 'steel', 5)
    # 승강기: 통과 문
    for q0, q1 in ((0., Z - .34), (Z, R + 1.35)): [g.b((x - .06, y - .06, q0), (x + .06, y + .06, q1), *MINT, 'zZ') for x in (-3.55, -1.65) for y in (2.9, 4.8)]
    for z in (0, Z): g.b((-3.6, 2.82, z), (-1.6, 2.86, z + 2.55), *MINT); g.b((-3.05, 2.78, z), (-2.15, 2.82, z + 2.10), 'metal', 'silver'); g.b((-2.605, 2.774, z), (-2.595, 2.79, z + 2.10), 'metal', 'dgrey'); g.b((-1.92, 2.79, z + 1.0), (-1.80, 2.825, z + 1.32), 'metal', 'dgrey'); g.b((-3.15, 2.79, z + 2.10), (-2.05, 2.82, z + 2.20), 'metal', 'steel')
    g.b((-3.45, 2.98, .1), (-1.75, 4.7, 2.4), 'metal', 'grey'); g.b((-3.65, 2.8, R + 1.30), (-1.55, 4.9, R + 1.40), *MINT); [g.b((x - .05, 2.85, R + .32), (x + .05, 4.85, R + .42), *MINT) for x in (-3.6, -1.6)]; g.b((-3.2, 3.2, R + .55), (-2.3, 4.2, R + 1.05), 'metal', 'dgrey')
    for z in (1.12, Z + 1.12): [g.b((p, .085, z - .06), (q, .095, z + .06), 'plastic', 'blue', 'xXzZ') for p, q in (((-w + .2, w - .2),) if z > 5 else ((a0 + .1, w - .2),))]
    for q0, q1 in ((.12, Z - .46), (Z + .12, R - .12)): [g.b((x - .012, .08, q0), (x + .012, .12, q1), 'metal', 'offwhite', 'zZ') for x in np.linspace(a0, w - .1, 6)[1:-1]]; [g.b((x - .012, .08, 2.5 if q0 < 1 else q0), (x + .012, .12, q1), 'metal', 'offwhite', 'zZ') for x in (-2.65,)]
    g.b((3.35, -.75, 0), (3.85, -.35, .95), 'metal', 'char'); return g
def ltng():
    g = G(); w, D, Z, R = LT['w'], LT['dp'], LT['z1'], LT['zr']; a0 = LT['lx'][0]; pane(g, (a0, .10), (w - .1, .10), .12, Z - .46); pane(g, (-w + .1, .10), (a0, .10), 2.35, Z - .46); pane(g, (-w + .1, .10), (w - .1, .10), Z + .12, R - .12); pane(g, (-w + .08, D - .1), (-w + .08, .1), Z + .12, R - .12); pane(g, (w - .08, .1), (w - .08, D - .1), Z + .12, R - .12); pane(g, (1.4, D - .12), (-w + .1, D - .12), Z + 2.3, R - .12); pane(g, (w - .1, D - .12), (1.4, D - .12), Z + .12, R - .12); pane(g, (-.6, D - .12), (-w + .1, D - .12), Z + .12, Z + 2.3)
    for z0, z1 in ((0, Z - .34), (Z, R), (R + .4, R + 1.3)): pane(g, (-3.55, 4.8), (-3.55, 2.9), z0, z1); pane(g, (-1.65, 2.9), (-1.65, 4.8), z0, z1); [pane(g, (-3.55, 2.9), (-1.65, 2.9), z0 + (2.55 if z0 < R else 0), z1)]; pane(g, (-1.65, 4.8), (-3.55, 4.8), z0, z1) if z0 >= Z else None
    return g
def lts():
    """남쪽 승강기 탑: 흰 밑동(plaza.py) 위의 유리 통. 원점 = 밑동 윗면의 앞(광장 쪽) 가운데, 뒤로 길게 큰길까지"""
    g = G(); w, D, D2, Z, R = 1.45, 5.3, 8.9, 3.45, 6.1; CO = ('concrete_in', 'offwhite'); g.b((-w - .45, -.45, Z - .34), (w + .45, D2, Z), *CO); g.b((-w - .5, -.5, R), (w + .5, D2 + .2, R + .30), *CO); tiles(g, -w, 0, w, D2, Z + .012)
    for x in (-w, w):
        for y, z0, z1 in ((.08, 0, Z - .34), (2.6, 0, Z - .34), (D - .08, 0, Z - .34), (.08, Z, R), (2.6, Z, R), (D, Z, R), (D2 - .08, Z, R)): g.b((x - .08, y - .08, z0), (x + .08, y + .08, z1), *MINT, 'zZ')
        for z, y1 in ((.05, D), (Z - .40, D), (Z + .05, D2), (R - .05, D2)): g.b((x - .06, 0, z - .06), (x + .06, y1, z + .06), *MINT, 'yY')
        for y in (1.3, 3.9, 7.0): g.b((x - .012, y - .015, Z + .1), (x + .012, y + .015, R - .1), 'metal', 'offwhite', 'zZ')
    for z in (.05, Z - .40, Z + .05, R - .05): g.b((-w, .02, z - .06), (w, .14, z + .06), *MINT, 'xX')
    g.b((-w, D - .2, 0), (w, D, Z - .34), *CO, 'z'); [g.b((x - .06, y - .06, 0), (x + .06, y + .06, R + 1.4), *MINT, 'z') for x in (-.95, .95) for y in (.35, 2.3)]; g.b((-1.05, .25, R + 1.35), (1.05, 2.4, R + 1.45), *MINT); g.b((-.85, .45, Z + .02), (.85, 2.2, Z + 2.3), 'metal', 'grey', 'z'); g.b((-.45, 2.32, Z), (.45, 2.36, Z + 2.1), 'metal', 'silver'); g.b((-.6, .7, R + .5), (.3, 1.7, R + 1.0), 'metal', 'dgrey')
    g.b((-w + .1, .075, Z + 1.05), (w - .1, .085, Z + 1.18), 'plastic', 'blue', 'xXzZ'); [g.b((x - .006, .1, Z + 1.05), (x + .006, D2 - .2, Z + 1.18), 'plastic', 'blue', 'yYzZ') for x in (-w, w)]; return g
def ltsg():
    g = G(); w, D, D2, Z, R = 1.45, 5.3, 8.9, 3.45, 6.1; pane(g, (-w, .08), (w, .08), .1, Z - .46); pane(g, (-w, .08), (w, .08), Z + .1, R - .1)
    for z0, z1, y1 in ((.1, Z - .46, D - .2), (Z + .1, R - .1, D2)): pane(g, (w, .08), (w, y1), z0, z1); pane(g, (-w, y1), (-w, .08), z0, z1)
    for a, b in (((-.95, .35), (.95, .35)), ((.95, .35), (.95, 2.3)), ((.95, 2.3), (-.95, 2.3)), ((-.95, 2.3), (-.95, .35))): pane(g, a, b, R + .3, R + 1.35)
    return g
def booth(L, W, H, steps=0):
    """지하주차장 계단실: 콘크리트 앞뒤 벽과 지붕, 옆은 유리. 앞(-y)에 문. 안쪽 계단은 park.Stair 가 만들어서 바닥은 뚫어 둔다"""
    g = G(); CO = ('concrete_in', 'offwhite'); t = .28; e = .16; g.b((-W / 2, -L / 2, -.5), (W / 2, -L / 2 + t, .22), *CO, 'z'); g.b((-W / 2, L / 2 - t, -.5), (W / 2, L / 2, .22), *CO, 'Z'); [g.b((x, -L / 2 + t, -.5), (x + e, L / 2 - t, .22), *CO, 'yYz' + k) for x, k in ((-W / 2, 'X'), (W / 2 - e, 'x'))]; g.b((-W / 2, L / 2 - t, .22), (W / 2, L / 2, H), *CO, 'z'); a, b = -.10, 1.15
    for x0, x1, z0, z1 in ((-W / 2, a, .22, H), (b, W / 2, .22, H), (a, b, 2.45, H)): g.b((x0, -L / 2, z0), (x1, -L / 2 + t, z1), *CO, 'zZ' if z0 < 1 else 'Z')
    g.b((-W / 2 - .06, -L / 2 - .06, H), (W / 2 + .06, L / 2 + .06, H + .20), *CO); g.b((a, -L / 2, .22), (b, -L / 2 + t, .235), 'granite_floor', 'grey', 'z'); [g.b((x, -L / 2 + .06, .235), (x + .05, -L / 2 + .16, 2.45), 'metal', 'dgrey') for x in (a, b - .05)]; g.b((W / 2 - .42, -L / 2 - .01, .62), (W / 2 - .24, -L / 2, .84), 'metal', 'char')
    M = T(a + .06, -L / 2 + .14, 0) @ Rz(1.44); [g.b(lo, hi, 'metal', 'dgrey', M=M) for lo, hi in (((0, -.02, .25), (.05, .02, 2.40)), ((1.08, -.02, .25), (1.13, .02, 2.40)), ((.05, -.02, .25), (1.08, .02, .34)), ((.05, -.02, 2.31), (1.08, .02, 2.40)))]; g.b((.05, -.03, 1.05), (1.08, .03, 1.15), 'plastic', 'blue', M=M)          # 안쪽으로 열려 있는 유리문의 틀
    n = max(3, int(L / 1.3))
    for x in (-W / 2 + .06, W / 2 - .06):
        for y in np.linspace(-L / 2 + t, L / 2 - t, n): g.b((x - .035, y - .03, .22), (x + .035, y + .03, H), 'metal', 'dgrey', 'zZ')
        g.b((x - .035, -L / 2 + t, H - .10), (x + .035, L / 2 - t, H), 'metal', 'dgrey'); g.pipe([(x * .93, -L / 2 + .4, 1.10), (x * .93, L / 2 - .4, 1.10)], .025, 'plastic', 'blue', 6)
    [g.b((x - .3, y - .06, H - .07), (x + .3, y + .06, H - .001), 'plastic', 'white', 'Z', f=2) for x in (-W / 5, W / 5) for y in (-L / 2 + 1.7, L / 2 - 2.4)]; [g.b((-.35, -L / 2 - .34 * (i + 1), -.75), (1.40, -L / 2 - .34 * i, .235 - .198 * (i + 1)), 'granite_floor', 'grey', 'zY') for i in range(steps)]; return g          # steps: 바깥 땅이 낮은 쪽의 디딤돌
def boothg(L, W, H):
    g = G(); t = .28
    for x, s in ((-W / 2 + .06, -1), (W / 2 - .06, 1)): a, b = (x, -L / 2 + t), (x, L / 2 - t); pane(g, *((a, b) if s > 0 else (b, a)), .22, H - .1)
    o, u = np.array([-.04, -L / 2 + .14]), np.array([math.cos(1.44), math.sin(1.44)]); pane(g, tuple(o + u * .05), tuple(o + u * 1.08), .34, 2.31); return g
def psign(k):
    """지하주차장에 매단 불 켜진 안내판. k 0 입구, 1 출구, 2 P"""
    g = G(); w, h = (.62, .31) if k < 2 else (.30, .30); z = 2.52; [g.y((x, 0, z + h), (x, 0, 3.70), .009, 'metal', 'silver', 5) for x in (-w * .8, w * .8)]; g.b((-w - .02, -.075, z - .02), (w + .02, .075, z + h + .02), 'metal', 'dgrey', 'yY'); C = d(4 if k < 2 else 6, 2); uv = ((.25, .375, .5, .5) if k == 0 else (.25, .25, .5, .375)) if k < 2 else (0, .5, .25, .75)
    g.q((-w, -.075), (w, -.075), z, z + h, C, uv=uv); g.q((w, .075), (-w, .075), z, z + h, C, uv=uv); return g
def gbal():
    """유리 난간 2 m 토막의 기둥과 손잡이"""
    g = G(); [g.b((x - .025, -.045, -.12), (x + .025, .045, 1.02), 'metal', 'dgrey', 'z') for x in (-1.,)]; g.b((-1., -.03, 1.02), (1., .03, 1.055), 'metal', 'steel', 'xX'); [g.b((x - .03, -.03, z), (x + .03, .03, z + .07), 'metal', 'steel') for x in (-.93, .93) for z in (.18, .80)]; return g
def gbalg(): return pane(G(), (-.95, 0), (.95, 0), .08, .98)
def tlamp():
    """광장의 흰 T 자 등"""
    g = G(); g.b((-.17, -.17, 0), (.17, .17, .05), 'metal', 'silver', 'z'); g.b((-.075, -.075, .05), (.075, .075, 4.25), 'metal', 'white', 'zZ'); g.b((-.62, -.20, 4.25), (.62, .20, 4.36), 'metal', 'white'); g.b((-.52, -.14, 4.235), (.52, .14, 4.25), 'plastic', 'lampw', 'Z', f=2); return g
def blkb(): g = G(); g.rb((-.80, -.24, -.05), (.80, .24, .43), .02, 'granite_floor', 'bright'); return g
def floodp():
    """광장 조명 기둥 12 m: 가로대 둘에 등 여섯"""
    g = G(); g.lathe([(.24, 0), (.24, .06), (.13, .09), (.115, 3), (.075, 12.0), (0, 12.02)], 'metal', 'white', 12); g.b((-.20, -.20, 0), (.20, .20, .05), 'metal', 'silver')
    for z, y in ((11.7, -.0), (10.7, 0)):
        g.b((-1.35, -.05, z), (1.35, .05, z + .10), 'metal', 'white')
        for x in (-1.1, 0, 1.1):
            for s in (-1, 1): M = T(x, .30 * s, z + .02) @ Rx(.42 * s); g.rb((-.30, -.24, -.06), (.30, .24, .06), .03, 'metal', 'offwhite', M=M); g.b((-.25, -.19, -.066), (.25, .19, -.06), 'plastic', 'lampw', 'Z', M=M)
    return g
def fgoal():
    """운동장의 작은 골대: 흰 틀, 파란 기둥"""
    g = G(); w, h, dp = 3., 2., 1.0
    for s in (-1, 1): x = s * w / 2; g.y((x, 0, 0), (x, 0, h), .05, 'plastic', 'blue', 10); g.pipe([(x, 0, h), (x, dp * .5, h), (x, dp, .03), (x, 0, .03)], .025, 'plastic', 'white', 6)
    g.y((-w / 2, 0, h), (w / 2, 0, h), .05, 'plastic', 'white', 10); g.y((-w / 2, dp, .03), (w / 2, dp, .03), .025, 'plastic', 'white', 6); return g
def tshel(w=3.05):
    """코트 옆 긴 그늘막 한 칸: 기둥, 골판 지붕(코트 쪽이 높다), 긴 의자"""
    g = G(); [g.b((x - .035, y - .035, 0), (x + .035, y + .035, h), 'metal', 'dgreen', 'zZ') for x in (-w / 2, w / 2) for y, h in ((.62, 2.16), (-.72, 2.45))]; [g.b((-w / 2, y - .03, h - .06), (w / 2, y + .03, h), 'metal', 'dgreen', 'xX') for y, h in ((.62, 2.18), (-.72, 2.47))]
    g.surf(lambda u, v: ((u - .5) * w, -1.05 + 2.0 * v, 2.56 - .43 * v + .016 * np.sin(u * w * 2 * np.pi / .16)), 76, 1, 'metal', 'mgrey', .006); g.b((-w / 2 + .08, .18, .40), (w / 2 - .08, .52, .44), 'plywood', 'wood'); [g.b((x - .03, .22, 0), (x + .03, .48, .40), 'metal', 'dgrey', 'zZ') for x in (-w / 2 + .3, w / 2 - .3)]; return g
def tnet3(w=3., h=3.4): g = G(); g.y((-w / 2, 0, -.4), (-w / 2, 0, h), .035, 'metal', 'offwhite', 7); [g.y((-w / 2, 0, z), (w / 2, 0, z), .014, 'metal', 'teal', 4, None, False) for z in (.05, h * .5, h - .03)]; return g
def tnet3g(w=3., h=3.4): g = G(); g.add([(-w / 2, 0, .04), (w / 2, 0, .04), (w / 2, 0, h - .03), (-w / 2, 0, h - .03)], (0, -1, 0), [(0, 0), (w, 0), (w, h), (0, h)], [(0, 1, 2), (0, 2, 3)], c('plastic', 'teal', 10)); return g
def bgate():
    """주차 차단기: 주황 기둥과 빨강·하양 막대"""
    g = G(); g.rb((-.18, -.15, 0), (.18, .15, 1.05), .03, 'metal', 'orange2'); g.rb((-.20, -.17, 1.05), (.20, .17, 1.16), .02, 'metal', 'orange'); g.b((-.02, -.20, .92), (.12, -.15, 1.0), 'metal', 'dgrey')
    for i in range(8): g.b((.10 + i * .36, -.215, .925), (.10 + (i + 1) * .36, -.185, .995), 'plastic', 'red' if i % 2 else 'white', 'xX' if 0 < i < 7 else '')
    return g
def bbooth():
    """주차 정산소"""
    g = G(); w, dp, h = .75, 1.35, 2.45; g.b((-w - .2, -dp - .2, -.05), (w + .2, dp + .2, .16), 'concrete_in', 'offwhite'); g.b((-w, -dp, .16), (w, dp, .98), 'metal', 'offwhite'); g.b((-w + .03, -dp + .03, .98), (w - .03, dp - .03, 2.12), 'plastic', 'black', 'zZ', f=5); [g.b((x - .03, y - .03, .98), (x + .03, y + .03, 2.12), 'metal', 'offwhite', 'zZ') for x in (-w, w) for y in np.linspace(-dp, dp, 4)]; g.b((-w, -dp, 2.12), (w, dp, h), 'metal', 'offwhite'); g.rb((-w - .3, -dp - .3, h), (w + .3, dp + .3, h + .14), .04, 'metal', 'pnublue'); return g
def gsign():
    """진입로 가운데 섬의 안내판"""
    g = G(); [g.b((x - .03, -.03, 0), (x + .03, .03, 1.75), 'metal', 'silver', 'z') for x in (-.42, .42)]; g.b((-.50, -.05, .45), (.50, -.03, 1.72), 'metal', 'offwhite'); g.b((-.50, -.053, 1.47), (.50, -.05, 1.72), 'plastic', 'pnublue', 'Y'); tx(g, '주차 안내', (0, -.055, 1.545), (1, 0, 0), (0, 0, 1), .10, 'plastic', 'white'); tx(g, '방문 차량은 오른쪽 길로', (0, -.052, 1.28), (1, 0, 0), (0, 0, 1), .055, 'plastic', 'navy'); [g.b((-.38, -.052, 1.12 - i * .13), (-.38 + w, -.05, 1.15 - i * .13), 'plastic', 'grey', 'Y') for i, w in enumerate((.72, .60, .68, .44))]; return g
def gshel():
    """나무 그늘의 쉼터: 쇠기둥, 풀빛 지붕, 나무 의자"""
    g = G(); L, W = 2.4, 1.5; [g.b((x - .05, y - .05, -.05), (x + .05, y + .05, 2.45), 'metal', 'dgrey', 'z') for x in (-L, 0, L) for y in (-W + .15, W - .15)]; [g.b((-L - .3, y - .05, 2.45), (L + .3, y + .05, 2.57), 'metal', 'dgrey') for y in (-W + .15, W - .15)]; [g.b((x - .03, -W - .1, 2.57), (x + .03, W + .1, 2.65), 'veneer', 'walnut') for x in np.linspace(-L - .2, L + .2, 13)]; g.surf(lambda u, v: (-L - .25 + u * (2 * L + .5), -W + v * 2 * W, 2.66 + .16 * math.sin(PI * u) * math.sin(PI * v) + .05 * math.sin(17 * u) * math.sin(11 * v)), 16, 7, 'carpet', 'leaf', .10)
    for y, s in ((-W + .45, 1), (W - .45, -1)): [g.b((-L + .15, y - .22 + i * .15, .41), (L - .15, y - .22 + i * .15 + .13, .45), 'veneer', 'walnut') for i in range(3)]; [g.b((x - .04, y - .2, 0), (x + .04, y + .2, .41), 'metal', 'dgrey', 'z') for x in (-L + .5, 0, L - .5)]
    return g
# ---------------------------------------------------------------- 예원정, 콰이강의 다리, 그 밖
PG = ('plastic', 'dbrown')
def pergc(r0=12.55, r1=15.25, a=34.):
    """예원정 등나무 시렁 한 토막(가운데 = 마당 한가운데, 앞 = -y 쪽 호)"""
    g = G(); A = np.radians(np.linspace(-90 - a, -90 + a, 8)); pt = lambda r, t: np.array([r * np.cos(t), r * np.sin(t)])
    for t in A:
        M = np.eye(4); M[:2, 0] = pt(1, t); M[:2, 1] = (-np.sin(t), np.cos(t))
        for r in (r0 + .15, r1 - .15): g.b((r - .075, -.075, -.4), (r + .075, .075, 2.42), *PG, 'z', M=M); g.b((r - .16, -.16, 0), (r + .16, .16, .12), 'concrete_in', 'grey', 'z', M=M)
        g.b((r0 - .35, -.05, 2.42), (r1 + .35, .05, 2.58), *PG, M=M); [g.pipe([xf(M, np.array([[r, 0, 1.95]]))[0], xf(M, np.array([[r + s * .45, 0, 2.42]]))[0]], .03, *PG, 5) for r, s in ((r0 + .15, 1), (r1 - .15, -1))]
    F = np.radians(np.linspace(-92 - a, -88 + a, 25))
    for r in np.linspace(r0 - .2, r1 + .2, 7): sweep(g, np.array([pt(r, t) for t in F]), .06, 2.58, 2.66, *PG, bot=True)
    for i in range(7):                                                     # 기둥 사이 긴 의자
        t = (A[i] + A[i + 1]) / 2; M = np.eye(4); M[:2, 0] = pt(1, t); M[:2, 1] = (-np.sin(t), np.cos(t)); [g.b((r1 - .72 + k * .14, -.75, .40), (r1 - .60 + k * .14, .75, .44), 'veneer', 'walnut', M=M) for k in range(3)]; [g.b((r1 - .70, y - .04, 0), (r1 - .32, y + .04, .40), *PG, 'z', M=M) for y in (-.55, .55)]
    return g
def perg(L=6.0, W=2.8):
    """곧은 등나무 시렁"""
    g = G(); X = np.linspace(-L / 2 + .2, L / 2 - .2, 4)
    for x in X: [g.b((x - .07, y - .07, -.4), (x + .07, y + .07, 2.42), *PG, 'z') for y in (-W / 2 + .15, W / 2 - .15)]; g.b((x - .05, -W / 2 - .3, 2.42), (x + .05, W / 2 + .3, 2.58), *PG)
    [g.b((-L / 2 - .3, y - .03, 2.58), (L / 2 + .3, y + .03, 2.66), *PG) for y in np.linspace(-W / 2 - .15, W / 2 + .15, 7)]; [g.b((-L / 2 + .5, y0 + k * .14, .40), (L / 2 - .5, y0 + k * .14 + .12, .44), 'veneer', 'walnut') for y0 in (-W / 2 + .35, W / 2 - .75) for k in range(3)]; [g.b((x - .04, y0, 0), (x + .04, y0 + .4, .40), *PG, 'z') for x in (-1.6, 0, 1.6) for y0 in (-W / 2 + .35, W / 2 - .75)]; return g
def sclock():
    """경영관 앞 네 면 시계: 검은 기둥에 금빛 테"""
    g = G(); K, Au = ('metal', 'black'), ('metal', 'gold'); g.lathe([(.34, 0), (.34, .10), (.26, .16), (.22, .42), (.25, .48), (.13, .62), (.085, .95), (.075, 2.75), (.12, 2.82), (.12, 2.90), (.07, 2.98)], *K, 14); [g.lathe([(r, z), (r + .02, z + .02), (r, z + .04)], *Au, 14) for r, z in ((.25, .45), (.12, 2.83), (.10, .92))]; g.rb((-.36, -.36, 3.02), (.36, .36, 3.80), .06, *K); g.lathe([(.30, 3.80), (.20, 3.92), (.07, 3.98), (.05, 4.10), (.07, 4.15), (0, 4.24)], *K, 12); u0, v0, u1, v1 = gc(512, 0, 768, 256); r = .30; t = np.linspace(0, 2 * PI, 25); i = np.arange(24)
    for k in range(4): q = G(); q.cyl((0, -.36, 3.41), (0, -.405, 3.41), r + .045, c(*Au), 24); q.add(np.r_[[(0, -.408, 3.41)], np.c_[r * np.cos(t), 0 * t - .408, 3.41 + r * np.sin(t)]], (0, -1, 0), np.r_[[((u0 + u1) / 2, (v0 + v1) / 2)], np.c_[(u0 + u1) / 2 + (v1 - v0) * .49 * np.cos(t), (v0 + v1) / 2 + (v1 - v0) * .49 * np.sin(t)]], np.stack([0 * i, i + 1, i + 2], 1), d(SHEET)); g.merge(q, Rz(k * PI / 2))
    return g
def blamp(two=True):
    """다리와 숲길 어귀의 갈색 장식등: 골이 진 기둥에 둥근 등 둘(미리마루) 또는 하나(콰이강의 다리)"""
    g = G(); B = ('plastic', 'rbrown'); top = 3.25 if two else 2.95; g.lathe([(.19, 0), (.19, .10), (.12, .18), (.10, .55), (.13, .60), (.065, .72), (.05, 2.75), (.08, 2.80), (.05, 2.86), (.03, top), (0, top + .05)], *B, 12); a = np.linspace(-PI / 2, PI / 2, 8); [g.y((.062 * math.cos(q), .062 * math.sin(q), .74), (.050 * math.cos(q), .050 * math.sin(q), 2.72), .010, *B, 4, None, False) for q in np.linspace(0, 2 * PI, 9)[:-1]]
    for s in (-1, 1) if two else ():
        g.pipe([(0, 0, 2.55), (s * .16, 0, 2.48), (s * .33, 0, 2.55), (s * .38, 0, 2.70)], .020, *B, 6); g.lathe([(.05, 2.70), (.07, 2.74)], *B, 10, (s * .38, 0, 0)); g.lathe([(.145 * np.cos(v), 2.88 + .145 * np.sin(v)) for v in a], 'plastic', 'offwhite', 14, (s * .38, 0, 0), f=2)
    if not two: g.lathe([(.05, 2.95), (.10, 3.0), (.10, 3.04)], *B, 12); g.lathe([(.20 * np.cos(v), 3.22 + .20 * np.sin(v)) for v in a], 'plastic', 'offwhite', 16, f=2)
    return g
def blight():
    """낮은 검은 등: 네모 기둥 위에 빛나는 유리"""
    g = G(); g.b((-.085, -.085, -.1), (.085, .085, .56), 'metal', 'char', 'z'); g.b((-.075, -.075, .56), (.075, .075, .70), 'plastic', 'lampw', 'zZ', f=2); [g.b((x - .008, y - .008, .56), (x + .008, y + .008, .70), 'metal', 'char', 'zZ') for x in (-.077, .077) for y in (-.077, .077)]; g.b((-.09, -.09, .70), (.09, .09, .74), 'metal', 'char'); return g
def ropep():
    """산책로 밧줄 울타리 한 칸(2 m): 나무 말뚝과 늘어진 밧줄"""
    g = G(); g.y((-1, 0, -.2), (-1, 0, .75), .05, 'veneer', 'rust', 7); t = np.linspace(0, 1, 7); g.pipe([(-1 + 2 * v, 0, .62 - .30 * v * (1 - v)) for v in t], .014, 'fabric', 'offwhite', 5); return g
def wrail():
    """미리마루 나무 난간 한 칸(2 m)"""
    g = G(); W = ('veneer', 'dbrown'); g.b((-1.06, -.06, -.3), (-.94, .06, 1.15), *W, 'z'); g.b((-1, -.07, 1.05), (1, .07, 1.11), *W, 'xX'); g.b((-1, -.03, .16), (1, .03, .24), *W, 'xX'); [g.b((x - .025, -.025, .24), (x + .025, .025, 1.05), *W, 'zZ') for x in np.linspace(-.78, .78, 9)]; return g
def mirisgn():
    """미리마루 표지: 둥근 쇠테 안의 노란 판"""
    g = G(); g.y((0, 0, 0), (0, 0, 1.95), .03, 'metal', 'silver', 10); t = np.linspace(0, 2 * PI, 25); tube(g, [(.36 * np.cos(a), 0, 2.31 + .36 * np.sin(a)) for a in t[:-1]], .022, 'metal', 'silver', 7, True); [g.y((-.27, 0, z), (.27, 0, z), .008, 'metal', 'silver', 5, None, False) for z in (2.08, 2.54)]; g.b((-.26, -.008, 2.10), (.26, .008, 2.52), 'plastic', 'yellow'); [tx(g, '미리마루', (0, -.0095 * s, 2.255), (s, 0, 0), (0, 0, 1), .093, 'plastic', 'black') for s in (1, -1)]; return g
def plaqs():
    """비스듬한 안내판(기울인 판에 다리 하나)"""
    g = G(); g.b((-.05, -.03, -.1), (.05, .03, .95), 'veneer', 'dbrown', 'z'); M = T(0, 0, .98) @ Rx(-.95); g.b((-.45, -.03, -.30), (.45, .0, .32), 'veneer', 'dbrown', M=M); g.b((-.40, -.034, -.25), (.40, -.03, .27), 'plastic', 'offwhite', 'Y', M=M); [g.b((-.34, -.037, .16 - i * .07), (-.34 + w, -.034, .185 - i * .07), 'plastic', 'dgrey', 'Y', M=M) for i, w in enumerate((.40, .62, .58, .66, .30))]; return g
def sculp(k=0):
    """조각공원의 조각: 받침 위 사람 모양 덩어리(0), 꼬인 고리(1), 새(2)"""
    g = G(); g.b((-.38, -.38, -.2), (.38, .38, .72), *STONE, 'z'); g.b((-.44, -.44, -.2), (.44, .44, .08), 'concrete_in', 'greige', 'z')
    if k == 0: g.lathe([(.20, .72), (.17, 1.05), (.11, 1.30), (.15, 1.62), (.19, 1.85), (.13, 2.02), (.05, 2.08)], *BZ, 14, (0, 0, 0), 1., .7); a = np.linspace(-PI / 2, PI / 2, 8); g.lathe([(.095 * np.cos(v), 2.19 + .12 * np.sin(v)) for v in a], *BZ, 12); [g.pipe([(s * .17, 0, 1.88), (s * .27, -.05, 1.60), (s * .16, -.17, 1.42)], .042, *BZ, 7) for s in (-1, 1)]
    elif k == 1: t = np.linspace(0, 2 * PI, 41); tube(g, [((.42 + .14 * np.cos(2 * a)) * np.cos(a), .16 * np.sin(2 * a), 1.36 + (.42 + .14 * np.cos(2 * a)) * np.sin(a)) for a in t[:-1]], .085 + .02 * np.sin(3 * t[:-1]), 'marble', 'white', 12, True); g.y((0, 0, .70), (0, 0, 1.02), .05, 'metal', 'dgrey', 10)
    else: g.surf(lambda u, v: ((.10 + .30 * math.sin(PI * v) ** .8) * math.cos(2 * PI * u) * .8 + .18 * v, (.10 + .30 * math.sin(PI * v) ** .8) * math.sin(2 * PI * u) * .55, .72 + 1.35 * v), 16, 12, 'marble', 'white')
    return g
# ---------------------------------------------------------------- 정원 소품
def ringw(R=2.75, w=.42, h=.58):
    """나무를 둘러싼 여섯모 벽돌 의자(민주언덕 은행나무): 주황 벽돌 사이에 짙은 벽돌이 섞이고 얇은 돌 갓"""
    g = G(); rs = random.Random(4); v = [np.array([R * math.cos(k * PI / 3), R * math.sin(k * PI / 3)]) for k in range(6)]; q = [p * (1 - w / (R * math.cos(PI / 6))) for p in v]; hb = h - .05
    for k in range(6):
        a, b = v[k], v[(k + 1) % 6]; L = float(np.hypot(*(b - a))); M = T(*a, 0) @ fr(b - a); e = c('concrete_in', 'pbeige'); g.face(xf(M, np.array([(0, 0, -.5), (L, 0, -.5), (L, 0, hb), (0, 0, hb)])), e, M[:3, :3] @ (0, -1, 0), [(0, 0), (L, 0), (L, hb), (0, hb)]); n = int(L / .215); bw = L / n
        for j in range(8):
            z = j * hb / 8
            for i in range(n + j % 2):
                x0, x1 = max(0, (i - .5 * (j % 2)) * bw + .005), min(L, (i + 1 - .5 * (j % 2)) * bw - .005); p = 'tan' if rs.random() > .22 else rs.choice(['tan2', 'rbrown', 'umber']); g.face(xf(M, np.array([(x0, -.005, z + .005), (x1, -.005, z + .005), (x1, -.005, z + hb / 8 - .005), (x0, -.005, z + hb / 8 - .005)])), c('concrete_in', p), M[:3, :3] @ (0, -1, 0), [(x0, z), (x1, z), (x1, z + .06), (x0, z + .06)])
        o0, o1 = a * 1.012, b * 1.012; i0, i1 = q[k], q[(k + 1) % 6]; S_ = c(*STONE); g.face([(*o0, h), (*o1, h), (*i1, h), (*i0, h)], S_, (0, 0, 1.)); g.face([(*o0, hb), (*o1, hb), (*o1, h), (*o0, h)], S_, M[:3, :3] @ (0, -1, 0)); g.face([(*i0, -.1), (*i1, -.1), (*i1, h), (*i0, h)], c('concrete_in', 'tan'), M[:3, :3] @ (0, 1, 0))
    return g
def chainp(L=2.):
    """산책로 가의 낮은 쇠말뚝과 사슬 한 칸"""
    g = G(); g.y((-L / 2, 0, -.15), (-L / 2, 0, .46), .016, 'metal', 'dgrey', 6); g.lathe([(.024, .44), (.028, .47), (.018, .50), (0, .51)], 'metal', 'dgrey', 7, (-L / 2, 0, 0)); t = np.linspace(0, 1, 7); g.pipe([(-L / 2 + L * v, 0, .43 - .62 * v * (1 - v)) for v in t], .009, 'metal', 'dgrey', 4); return g
def tdeck(w=3.2, dp=2.4):
    """연못가 나무 마루: 앞(-y)과 양옆에 낮은 난간"""
    g = G(); [g.b((-w / 2 + .01, -dp / 2 + i * .15, .10), (w / 2 - .01, -dp / 2 + i * .15 + .14, .14), 'veneer', 'dbrown') for i in range(int(dp / .15))]; g.b((-w / 2, -dp / 2, -.5), (w / 2, dp / 2, .095), 'veneer', 'dbrown', 'z'); W = ('veneer', 'dbrown'); q = [(-w / 2 + .06, dp / 2 - .06), (-w / 2 + .06, -dp / 2 + .06), (w / 2 - .06, -dp / 2 + .06), (w / 2 - .06, dp / 2 - .06)]
    for a, b in zip(q[:-1], q[1:]):
        a, b = np.array(a), np.array(b); L = np.hypot(*(b - a)); n = max(1, round(L / 1.2)); M = T(*a, 0) @ fr(b - a); [g.b((L * i / n - .045, -.045, .1), (L * i / n + .045, .045, 1.0), *W, 'z', M=M) for i in range(0 if a[1] > 0 else 1, n + 1)]; [g.b((0, -.03, z), (L, .03, z + .07), *W, 'xX', M=M) for z in (.40, .66, .93)]
    return g
def bplant():
    """예원정 앞 둥근 돌 화분: 좁은 발, 넓은 그릇, 봉긋한 풀"""
    g = G(); g.lathe([(.34, 0), (.36, .05), (.22, .12), (.17, .24), (.22, .34), (.48, .46), (.60, .56), (.62, .64), (.55, .64), (.53, .58)], 'gran', 'bronze', 20); g.lathe([(.54, .58), (.46, .72), (.26, .82), (0, .85)], 'gran', 'leaf', 16); return g
def dwall(L=2., h=.80):
    """새벽뜰의 낮은 짙은 화강석 담 한 칸"""
    g = G(); g.b((-L / 2, -.17, -.6), (L / 2, .17, h - .09), 'gran', 'dgran', 'zZ'); g.b((-L / 2 - .001, -.20, h - .09), (L / 2 + .001, .20, h), 'granite_floor', 'dgrey', 'xX'); return g
def wbal(L=2., h=.95):
    """흰 난간벽 한 칸(웅비의 탑 언덕): 아래 받침, 배부른 기둥, 갓돌"""
    g = G(); g.b((-L / 2, -.13, -.8), (L / 2, .13, .14), *STONE, 'z'); g.b((-L / 2, -.12, h - .13), (L / 2, .12, h), *STONE); g.b((-L / 2 - .001, -.12, .14), (-L / 2 + .24, .12, h - .13), *STONE, 'zZ')
    for x in np.linspace(-L / 2 + .42, L / 2 - .18, 7): g.lathe([(.045, .14), (.050, .19), (.075, .32), (.055, .48), (.035, .60), (.045, .70), (.050, h - .13)], *STONE, 9, (x, 0, 0))
    return g
def labels():
    """꽃밭의 흰 이름표 셋"""
    g = G()
    for x, y, a in ((-.8, 0, .1), (.1, .1, -.1), (.9, -.05, .05)): M = T(x, y, 0) @ Rz(a); g.b((-.012, 0, -.1), (.012, .012, .30), 'plastic', 'white', 'z', M=M); g.b((-.09, -.006, .24), (.09, .0, .36), 'plastic', 'white', M=M); g.b((-.07, -.008, .27), (.07, -.006, .285), 'plastic', 'dgrey', 'Y', M=M); g.b((-.07, -.008, .31), (.05, -.006, .33), 'plastic', 'dgreen', 'Y', M=M)
    return g
def nboard():
    """지붕 있는 게시판"""
    g = G(); W = ('veneer', 'dbrown'); [g.b((s * 1.05 - .05, -.05, -.3), (s * 1.05 + .05, .05, 2.05), *W, 'z') for s in (-1, 1)]; g.b((-1.0, -.03, .75), (1.0, .03, 1.95), 'metal', 'dgreen'); g.b((-.95, -.035, .80), (.95, -.03, 1.90), 'cork', 'offwhite', 'Y'); r = random.Random(7)
    for i in range(6): x = -.88 + i * .30; z = .88 + r.uniform(0, .45); g.b((x, -.038, z), (x + .24, -.035, z + .34), 'plastic', r.choice(['white', 'offwhite', 'lgrey', 'cream']), 'Y'); g.b((x + .03, -.0395, z + .20), (x + .21, -.038, z + .30), 'plastic', r.choice(['blue2', 'red', 'teal', 'orange2', 'greenf']), 'Y'); [g.b((x + .03, -.0395, z + .04 + k * .05), (x + .19, -.038, z + .055 + k * .05), 'plastic', 'dgrey', 'Y') for k in range(3)]
    g.b((-1.35, -.55, -.03), (1.35, 0, .02), 'metal', 'dbrown', M=T(0, 0, 2.28) @ Rx(.42)); g.b((-1.35, 0, -.03), (1.35, .55, .02), 'metal', 'dbrown', M=T(0, 0, 2.28) @ Rx(-.42)); return g
MOP = dict(psign0=lambda: psign(0), psign1=lambda: psign(1), psign2=lambda: psign(2), tshel=tshel, clockt=clockt, gatep=gatep, gbox=gbox, stbol=stbol, arch=arch, ghouse=ghouse, utow=utow, uwall=uwall, mstone=mstone, mplaq=mplaq, rock0=_rk(1, (1.1, .85, .8), 'rockc', 220), rock1=_rk(2, (1.9, 1.3, 1.15), 'rockc', 320), rock2=_rk(5, (.66, .55, .46), 'mgran', 110, us=1.3), rock3=_rk(8, (3.1, 1.8, 1.35), 'rockc', 420), rock4=_rk(12, (1.45, 1.05, .62), 'warm', 230, flat=.35), rock5=_rk(16, (.95, .8, 1.15), 'greige', 230), stn0=lambda: lstone('禮源庭', 2.0, 1.15, .95, 6), stn1=lambda: lstone('민주언덕', 1.6, 1.0, .6, 12, SQ, .20), stn2=lambda: lstone('自由', 1.5, .95, .6, 17, SERIF, .30), s1016=s1016, let0=lambda: lets('민주언덕'), let1=lambda: lets('새 벽 뜰'), let2=lambda: lets('진 리 의 뜰'), ltn=ltn, lts=lts, pbs=lambda: booth(8.8, 4.8, 3.65, 2), pbn=lambda: booth(7.4, 3.8, 2.85), gbal=gbal, tlamp=tlamp, blkb=blkb, floodp=floodp, fgoal=fgoal, tnet3=tnet3, bgate=bgate, bbooth=bbooth, gsign=gsign, gshel=gshel, pergc=pergc, perg=perg, sclock=sclock, blamp=blamp, blight=blight, ropep=ropep, wrail=wrail, mirisgn=mirisgn, plaqs=plaqs, sculp0=lambda: sculp(0), sculp1=lambda: sculp(1), sculp2=lambda: sculp(2),
           blamp1=lambda: blamp(False), ringw=ringw, chainp=chainp, tdeck=tdeck, bplant=bplant, dwall=dwall, wbal=wbal, labels=labels, nboard=nboard)
MNET = dict(ltng=ltng, ltsg=ltsg, pbsg=lambda: boothg(8.8, 4.8, 3.65), pbng=lambda: boothg(7.4, 3.8, 2.85), gbalg=gbalg, tnet3g=tnet3g)          # 비치는 것(onet 셰이더)
