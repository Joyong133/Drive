"""칸 모듈로 안 되는 건물마다의 특수 모양: 곡선 유리벽, 박공·우진각 지붕, 돔, 탑, 현관 처마, 기울어진 기둥, 건물 이름 글자.
facade.build 가 두 번 부르므로(1회차는 라이트맵 자리 크기 모으기) 두 번 다 같은 순서로 자리를 잡아야 한다.
Pt = 도구 모음, Fr = 벽면 하나의 좌표(u: 밖에서 볼 때 왼쪽 끝에서부터 m, d: 벽에서 밖으로 m, z: 높이). 맨 아래 PT 가 건물 번호 -> 함수."""
from common import *
from meshlib import *
import kit, terrain, triangle, shapely, glob
from kit import m, STY
SZ = kit.SIZE['facade']; WP, GW, GD, TW, CW, PA, PD, CG, MP, BR, BB, BE, WD, RB, RT = 'white_paint', 'granite_wall', 'granite_dark', 'tile_white', 'concrete_wall', 'panel_alu', 'panel_dark', 'corrugated', 'metal_paint', 'brick_red', 'brick_brown', 'brick_beige', 'wood_ext', 'rubble', 'roof_tile'
AW, AH = LMW, LMH; UP = np.array([0, 0, 1.])
def tri(P):
    """다각형 -> (점, 반시계 삼각형)"""
    V, seg, hol = [], [], []
    for r in [P.exterior, *P.interiors]: c = np.array(r.coords)[:-1, :2]; n = len(V); V += c.tolist(); seg += [(n + i, n + (i + 1) % len(c)) for i in range(len(c))]
    for r in P.interiors: hol.append(list(Polygon(r).representative_point().coords[0]))
    d = dict(vertices=np.array(V), segments=np.array(seg)); d.update(dict(holes=np.array(hol)) if hol else {}); t = triangle.triangulate(d, 'p' if not hol else 'p'); v, I = t['vertices'], t['triangles']; a = v[I]; cr = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0]); return v, np.where(cr[:, None] < 0, I[:, ::-1], I)
GL_ = {}
def glyph(ch, bold=True):
    """글자 하나의 윤곽을 삼각형으로. 반환 (점, 삼각형, 너비), 높이 1 = 대문자 높이쯤"""
    if ch in GL_: return GL_[ch]
    if '_' not in GL_:
        from fontTools.ttLib import TTFont; f = TTFont(glob.glob('/usr/share/fonts/**/NanumSquareB.ttf', recursive=True)[0]); GL_['_'] = (f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm)
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    gs, cm, em = GL_['_']; g = gs[cm.get(ord(ch), '.notdef')]; pen = DecomposingRecordingPen(gs); g.draw(pen); R, c = [], []
    for op, a in pen.value:
        if op == 'moveTo': c = [a[0]]
        elif op == 'lineTo': c.append(a[0])
        elif op == 'qCurveTo':
            pts = list(a); p0 = c[-1]; off = pts[:-1]; end = pts[-1]; Q = [((off[i][0] + off[i + 1][0]) / 2, (off[i][1] + off[i + 1][1]) / 2) for i in range(len(off) - 1)] + [end]
            for o, e in zip(off, Q):
                n = 3 if np.hypot(e[0] - p0[0], e[1] - p0[1]) > .12 * em else 2; c += [tuple((1 - t) ** 2 * np.array(p0) + 2 * t * (1 - t) * np.array(o) + t * t * np.array(e)) for t in np.linspace(0, 1, n + 1)[1:]]; p0 = e
        elif op == 'curveTo': p0 = c[-1]; c += [tuple((1 - t) ** 3 * np.array(p0) + 3 * t * (1 - t) ** 2 * np.array(a[0]) + 3 * t * t * (1 - t) * np.array(a[1]) + t ** 3 * np.array(a[2])) for t in np.linspace(0, 1, 4)[1:]]
        elif op in ('closePath', 'endPath') and len(c) > 2: R.append(Polygon(c).buffer(0)); c = []
    P = Polygon()
    for r in sorted(R, key=lambda r: -r.area): P = P.difference(r) if P.contains(r.representative_point()) else P.union(r)
    P = P.simplify(em * .006); V, I, n = [], [], 0
    for q in polys(P): v, i = tri(q); V.append(v); I.append(i + n); n += len(v)
    GL_[ch] = (np.concatenate(V) / em / .74 if V else np.zeros((0, 2)), np.concatenate(I) if I else np.zeros((0, 3), int), g.width / em / .74); return GL_[ch]
class Fr:
    """벽면 좌표"""
    def __init__(s, X, a, e, n, L, wi=None): s.X = X; s.a = np.asarray(a, float); s.e = np.asarray(e, float); s.n = np.asarray(n, float); s.L = L; s.wi = wi; s.M = np.eye(4); s.M[:2, 0] = s.e; s.M[:2, 1] = -s.n; s.M[:2, 3] = s.a; s._l = None
    def p(s, u, d=0.): return s.a + s.e * u + s.n * d
    def gz(s, u, d=0.): return s.X.gz(s.p(u, d))
    @property
    def lit(s):
        if s._l is None: s._l = s.X.near(s.p(s.L / 2, .1), s.n)
        return s._l
    def box(s, u0, u1, d0, d1, z0, z1, mat, skip='', us=None, lit=None):
        """상자. skip 글자는 u=x, 안쪽=Y, 바깥쪽=y"""
        X = s.X; k = len(X.st.P); X.st.box((u0, -d1, z0), (u1, -d0, z1), m(*mat) if isinstance(mat[0], str) else mat, skip=skip, us=1 / SZ[mat[0]] if us is None and isinstance(mat[0], str) else us or .5, M=s.M); X.uv2(k, lit or s.lit); return s
    def wall(s, q0, q1, z0, z1, mat, cell=8, **k): return s.X.wall(s.p(*q0), s.p(*q1), z0, z1, mat, cell, **k)
    def cw(s, pts, z0, z1, **k): return s.X.cw([s.p(*q) for q in pts], z0, z1, **k)
    def face(s, q, mat, out, uv=None, lit=None):
        """국소 좌표 (u, d, z) 네 점"""
        X = s.X; k = len(X.st.P); w = np.array([[*s.p(a, b), c] for a, b, c in q]); o = np.r_[s.e * out[0] + s.n * out[1], out[2]]; X.st.face(w, m(*mat) if isinstance(mat[0], str) else mat, o, uv); X.uv2(k, lit or s.lit); return s
    def prism(s, prof, u0, u1, mat, lit=None, cell=8, us=None):
        """옆모습 prof [(d, z) ...] 를 u0..u1 로 민 기둥꼴"""
        X = s.X; P = Polygon(prof); P = P if P.exterior.is_ccw else Polygon(prof[::-1]); c = np.array(P.exterior.coords); t = SZ[mat[0]] if us is None else us; V, I = tri(P); lit = lit or s.lit
        for u, sg in ((u0, -1), (u1, 1)): w = np.array([[*s.p(u, d), z] for d, z in V]); k = len(X.st.P); n = np.r_[s.e * sg, 0]; cr = np.cross(w[I[0, 1]] - w[I[0, 0]], w[I[0, 2]] - w[I[0, 0]]); X.st.add(w, n, V / t, I if cr @ n > 0 else I[:, ::-1], m(*mat)); X.uv2(k, lit)
        ln = 0.
        for (d0, z0), (d1, z1) in zip(c[:-1], c[1:]): l = np.hypot(d1 - d0, z1 - z0); s.face([(u0, d0, z0), (u1, d0, z0), (u1, d1, z1), (u0, d1, z1)], mat, (0, z1 - z0, -(d1 - d0)), np.array([(0, ln), (u1 - u0, ln), (u1 - u0, ln + l), (0, ln + l)]) / t, lit); ln += l
        return s
    def win(s, u0, u1, z0, z1, tint=5, cols=3, rows=3, fc='white', sur=(GW, 'warm', .14, .12), d=0., arch=0):
        """벽 위에 덧댄 큰 창(뒤에 방이 없는 벽용). arch: 둥근 머리 높이"""
        X = s.X; lit = s.lit; t = d + .02; ln = lambda a, b, c, e, w=.05: s.box(a, b, t, t + w, c, e, (MP, fc), skip='Y', lit=lit)
        if arch:
            c = (u0 + u1) / 2; r = (u1 - u0) / 2; A = np.linspace(0, np.pi, 13); T = np.array([(c + r * np.cos(a), z1 - arch + arch * np.sin(a)) for a in A]); P = Polygon([(u0, z0), (u1, z0), *T]); V, I = tri(P); w = np.array([[*s.p(u, t), z] for u, z in V]); k = len(X.st.P); n = np.r_[s.n, 0]; cr = np.cross(w[I[0, 1]] - w[I[0, 0]], w[I[0, 2]] - w[I[0, 0]]); X.st.add(w, n, V / 4, I if cr @ n > 0 else I[:, ::-1], (1., tint / 255., 0., 7 / 255.)); X.uv2(k, lit)
            for (a, b), (e, f) in zip(T[:-1], T[1:]):
                q = np.array([a - c, (b - z1 + arch) * r / arch]); q2 = np.array([e - c, (f - z1 + arch) * r / arch]); g = 1 + sur[2] / r
                s.face([(c + q[0], d + sur[3], z1 - arch + q[1] * arch / r), (c + q2[0], d + sur[3], z1 - arch + q2[1] * arch / r), (c + q2[0] * g, d + sur[3], z1 - arch + q2[1] * g * arch / r), (c + q[0] * g, d + sur[3], z1 - arch + q[1] * g * arch / r)], sur[:2], (0, 1, 0)); s.face([(c + q[0], d, z1 - arch + q[1] * arch / r), (c + q2[0], d, z1 - arch + q2[1] * arch / r), (c + q2[0], d + sur[3], z1 - arch + q2[1] * arch / r), (c + q[0], d + sur[3], z1 - arch + q[1] * arch / r)], sur[:2], (-q[0], 0, -q[1] - .01))
            zt = z1 - arch
        else: s.face([(u0, t, z0), (u1, t, z0), (u1, t, z1), (u0, t, z1)], (1., tint / 255., 0., 5 / 255.), (0, 1, 0), [(0, 0), (1, 0), (1, 1), (0, 1)]); zt = z1; s.box(u0 - sur[2], u1 + sur[2], d, d + sur[3], z1, z1 + sur[2], sur[:2], skip='Y')
        for i in range(1, cols): u = u0 + (u1 - u0) * i / cols; h = zt + (arch * np.sqrt(max(0, 1 - ((u - (u0 + u1) / 2) / ((u1 - u0) / 2)) ** 2)) if arch else 0); ln(u - .025, u + .025, z0, h)
        for i in range(1, rows + (1 if arch else 0)): z = z0 + (zt - z0) * i / rows; ln(u0, u1, z - .025, z + .025, .045)
        s.box(u0 - sur[2], u1 + sur[2], d, d + sur[3] + .04, z0 - sur[2], z0, sur[:2], skip='Y'); [s.box(a, b, d, d + sur[3], z0, zt, sur[:2], skip='YzZ') for a, b in ((u0 - sur[2], u0), (u1, u1 + sur[2]))]; return s
    def text(s, t, u, z, h, mat, d=.05, al='l', gap=.06, vert=False, lit=None):
        """글자. h = 글자 높이(m), al = u 가 왼쪽(l)/가운데(c)/오른쪽(r). vert: 세로쓰기(z = 맨 윗글자의 위)"""
        X = s.X; G = [glyph(c) for c in t]; W = sum(g[2] * h + gap * h for g in G) - gap * h; x = u if al == 'l' or vert else u - W if al == 'r' else u - W / 2; mt = m(*mat); n = np.r_[s.n, 0]
        for c, (V, I, w) in zip(t, G):
            if len(V):
                v = V * h; q = np.array([[*s.p((u - w * h / 2 if vert else x) + a, d), (z - h if vert else z) + b] for a, b in v]); k = len(X.st.P); X.st.add(q, n, v / SZ[mat[0]], I, mt); X.uv2(k, lit or s.lit)
            x += (w + gap) * h; z -= (h * (1.12 if c != ' ' else .5)) if vert else 0
        return W
class Pt:
    def __init__(s, b, st, at, walls, uvr, PAR): s.b = b; s.st = st; s.at = at; s.walls = walls; s.uvr = uvr; s.PAR = PAR; s.H = b.H; s.n0 = len(walls); b.xr = []; b.sol = []; b.cols = getattr(b, 'cols', []) if any(w.pas for w in b.wings) else []; b.can = None; s.zt = b.zt
    def k(s, q): return s.b.z0 + q * s.H
    def gz(s, p): return float(terrain.height(np.array([p[0]]), np.array([p[1]]))[0])
    def uv2(s, k, f):
        """k 번째부터 더해진 덩어리들의 라이트맵 자리"""
        for i in range(k, len(s.st.P)): s.st.L[i][:] = f(s.st.P[i])
    def side(s, wi, az):
        """날개 wi 에서 나침반 방위 az 를 보는 면"""
        w = s.b.wings[wi]; t = np.array([np.sin(np.radians(az)), np.cos(np.radians(az))]); a, d, n, L = max((w.side(q) for q in range(4)), key=lambda r: float(np.dot(r[2], t))); a, d, n = map(np.asarray, (a, d, n)); return Fr(s, a, d, n, L, wi) if d[1] * n[0] - d[0] * n[1] > 0 else Fr(s, a + d * L, -d, n, L, wi)
    def door(s):
        """정문 칸. .z = 문턱 높이"""
        f = s.b.main; e = (f['p1'] - f['p0']) / f['w_']; F = Fr(s, f['p0'], e, f['n'], f['w_'], f['w']); F.z = s.b.z0 + next(q['k'] for q in s.b.doors if q['main']) * s.H; import slots; F.top = F.z + 3.24 * s.H / 3.6 * STY[slots.sty(s.b, f, 0)].get('dh', 1.); return F
    # ---- 빛
    def rec(s, r):
        """벽 기록 r 의 라이트맵 자리: 세계 좌표 (n,3) -> uv2"""
        X, Y, R, z0, FH, nf = r[1:7]; c = r[7] if len(r) > 7 else LMC; o = np.asarray(R[0][0]); e = np.asarray(R[-1][1]) - o; e = e / np.hypot(*e); cs = np.r_[0, np.cumsum([np.hypot(*(np.asarray(q[1]) - q[0])) for q in R])]
        def f(P): t = np.clip((P[:, :2] - o) @ e, .02, cs[-1] - .02); i = np.clip(np.searchsorted(cs, t) - 1, 0, len(R) - 1); return np.stack([(X + (i + (t - cs[i]) / (cs[i + 1] - cs[i])) * c) / AW, (Y + np.clip((P[:, 2] - z0) / FH, .06, nf - .06) * c) / AH], 1)
        return f
    def near(s, p, n):
        """이 점 가까이에서 같은 쪽을 보는 벽의 빛을 빌린다"""
        def far(r): a, c = np.asarray(r[3][0][0]), np.asarray(r[3][-1][1]); d = c - a; t = np.clip((p - a) @ d / (d @ d), 0, 1); return np.hypot(*(a + d * t - p)) + 25 * (1 - float(np.dot(r[3][0][2], n)))
        return s.rec(min(s.walls, key=far))
    def patch(s, p0, p1, z0, z1, cell=8):
        """평평한 세로 벽 조각의 자기 자리"""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = np.hypot(*(p1 - p0)); nc = max(1, int(np.ceil(L / 4 - .02))); nr = max(1, int(np.ceil((z1 - z0) / 4 - .02))); x, y = s.at.get(nc * cell, nr * cell); e = (p1 - p0) / max(L, 1e-6); n = np.array([e[1], -e[0]]); R = [(p0 + (p1 - p0) * i / nc, p0 + (p1 - p0) * (i + 1) / nc, n) for i in range(nc)]; r = (s.b.id, x, y, R, z0, (z1 - z0) / nr, nr, cell); s.walls.append(r); return s.rec(r)
    def roof(s, o, u, v, L, W, z, dn=1.):
        """지붕 조각의 자기 자리(위에서 본 빛)"""
        x, y = s.at.get(L * dn + 2, W * dn + 2); s.b.xr.append((s.b.id, 0, (x, y), np.asarray(o), np.asarray(u), np.asarray(v), L, W, z, dn))
        def f(P): q = P[:, :2] - o; return np.stack([(x + 1 + np.clip(q @ u, 0, L) * dn) / AW, (y + 1 + np.clip(q @ v, 0, W) * dn) / AH], -1)
        return f
    def rooftop(s, P, z, dn=1.): x0, y0, x1, y1 = P.bounds; return s.roof(np.array([x0, y0]), np.array([1., 0]), np.array([0, 1.]), x1 - x0, y1 - y0, z, dn)
    # ---- 모양
    def wall(s, p0, p1, z0, z1, mat, cell=8, u0=0., lit=None, z2=None, nrm=None):
        """평평한 벽(왼쪽 p0 -> 오른쪽 p1, 밖에서 볼 때). z2: 오른쪽 윗변 높이"""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); L = np.hypot(*(p1 - p0)); zb = z1 if z2 is None else z2; f = lit or s.patch(p0, p1, z0, max(z1, zb), cell); t = SZ[mat[0]] if isinstance(mat[0], str) else 2.; k = len(s.st.P)
        s.st.quads(np.array([[(*p0, z0), (*p1, z0), (*p1, zb), (*p0, z1)]]), m(*mat) if isinstance(mat[0], str) else mat, np.array([[(u0, z0), (u0 + L, z0), (u0 + L, zb), (u0, z1)]]) / t, None if nrm is None else np.array([[[*nrm[0], 0], [*nrm[1], 0], [*nrm[1], 0], [*nrm[0], 0]]])); s.uv2(k, f); return f
    def ring(s, P, z0, z1, mat, cell=8, u0=0.):
        """다각형 둘레 벽"""
        P = shapely.geometry.polygon.orient(P); c = np.array(P.exterior.coords); u = u0; F = []
        for a, b in zip(c[:-1], c[1:]): F.append(s.wall(a, b, z0, z1, mat, cell, u)); u += np.hypot(*(b - a))
        return F
    def slab(s, P, z0, z1, mat, side=None, lit=None, top=None, under=True):
        """평판: 윗면, 밑면, 옆면"""
        P = shapely.geometry.polygon.orient(P); V, I = tri(P); t = SZ[mat[0]]; c = np.array(P.exterior.coords); side = side or mat; k = len(s.st.P); s.st.add(np.c_[V, np.full(len(V), z1)], UP, V / t, I, m(*mat)); s.uv2(k, top or lit); k = len(s.st.P)
        if under: s.st.add(np.c_[V, np.full(len(V), z0)], -UP, V / t, I[:, ::-1], m(*mat))
        u = 0.; ts = SZ[side[0]]
        for a, b in zip(c[:-1], c[1:]): l = np.hypot(*(b - a)); s.st.quads(np.array([[(*a, z0), (*b, z0), (*b, z1), (*a, z1)]]), m(*side), np.array([[(u, 0), (u + l, 0), (u + l, z1 - z0), (u, z1 - z0)]]) / ts); u += l
        s.uv2(k, lit); return s
    def vol(s, P, z0, z1, mat, roof=('roof_grey', 'none'), cell=8, par=0., cope=(CW, 'offwhite'), dn=1.):
        """둘레 벽 + 지붕(난간 높이 par)"""
        F = s.ring(P, z0, z1, mat, cell); f = s.rooftop(P, z1, dn); V, I = tri(shapely.geometry.polygon.orient(P)); k = len(s.st.P); s.st.add(np.c_[V, np.full(len(V), z1 - par)], UP, V / SZ[roof[0]], I, m(*roof)); s.uv2(k, f)
        if par:
            q = P.buffer(-.2, join_style=2); k = len(s.st.P); c = np.array(shapely.geometry.polygon.orient(q).exterior.coords)
            for a, b in zip(c[:-1], c[1:]): s.st.quads(np.array([[(*b, z1 - par), (*a, z1 - par), (*a, z1), (*b, z1)]]), m(*mat))
            R = P.buffer(.05, join_style=2).difference(q); V, I = tri(R); s.st.add(np.c_[V, np.full(len(V), z1 + .02)], UP, V / 3, I, m(*cope)); s.uv2(k, f)
        return F
    def cw(s, pts, z0, z1, tint=1, zs=((0, .5, 'sp'), (.5, 1.9, 'v'), (1.9, 3.2, 'v'), (3.2, 3.6, 'sp')), fc='silver', cap=.05, w=.06, hcap=.05, hfc=None, sp=None, nv=1, H=None, base=None, close=False, smooth=True, bar=.05, cell=8, louv=None):
        """꺾은선/곡선 유리벽. 층 높이 H 마다 zs(3.6 m 기준)를 되풀이"""
        H = H or s.H; base = s.b.z0 if base is None else base; pts = [np.asarray(p, float) for p in pts]; n = len(pts) - 1; E = [(pts[i + 1] - pts[i]) / np.hypot(*(pts[i + 1] - pts[i])) for i in range(n)]; N = [np.array([e[1], -e[0]]) for e in E]; Vn = [N[0] if i == 0 else N[-1] if i == n else (N[i - 1] + N[i]) / np.hypot(*(N[i - 1] + N[i])) for i in range(n + 1)]; Vn = Vn if smooth else None; Z = []
        for q in range(int(np.floor((z0 - base) / H + 1e-6)), int(np.ceil((z1 - base) / H - 1e-6))):
            for a, b_, ty in zs: a, b_ = base + (q + a / 3.6) * H, base + (q + b_ / 3.6) * H; a, b_ = max(a, z0), min(b_, z1); Z.append((a, b_, ty)) if b_ - a > .04 else None
        u = 0.; hfc = hfc or fc
        for i in range(n):
            p, q = pts[i], pts[i + 1]; L = np.hypot(*(q - p)); f = s.patch(p, q, z0, z1, cell); nn = np.array([[*(Vn[i] if smooth else N[i]), 0], [*(Vn[i + 1] if smooth else N[i]), 0]]); k = len(s.st.P); F = Fr(s, p, E[i], N[i], L)
            for j, (a, b_, ty) in enumerate(Z):
                mt = m(*sp) if ty == 'sp' and sp else (1., (tint + (16 if ty == 'sp' else 0)) / 255., 0., 0. if ty == 'sp' else ((i * 7 + j * 3) % 64) / 255.); t = SZ[sp[0]] if ty == 'sp' and sp else 4.; s.st.quads(np.array([[(*p, a), (*q, a), (*q, b_), (*p, b_)]]), mt, np.array([[(u, a), (u + L, a), (u + L, b_), (u, b_)]]) / t, nn[None, [0, 1, 1, 0]])
            s.uv2(k, f)
            for z in sorted({round(v, 3) for r in Z for v in r[:2]}): F.box(0, L, 0, hcap, z - bar / 2, z + bar / 2, (MP, hfc), skip='YxX', lit=f)
            for v in range(1, nv): F.box(L * v / nv - w / 2, L * v / nv + w / 2, 0, cap, z0, z1, (MP, fc), skip='YzZ', lit=f)
            if cap: F.box(-w / 2, w / 2, 0, cap, z0, z1, (MP, fc), skip='YzZ', lit=f)
            if i == n - 1 and not close and cap: F.box(L - w / 2, L + w / 2, 0, cap, z0, z1, (MP, fc), skip='YzZ', lit=f)
            for v in np.arange(z0 + .3, z1, louv[1]) if louv else (): F.box(0, L, cap + .02, cap + .12, v, v + louv[2], (MP, louv[0]), skip='YxX', lit=f)
            u += L
        return s
    def roofq(s, q, mat, lit, us=None, flip=False):
        """기울어진 지붕면(삼각형 또는 사각형), 위를 본다"""
        q = np.asarray(q, float); n = np.cross(q[1] - q[0], q[-1] - q[0]); n = n / np.linalg.norm(n); q = q[::-1] if (n[2] < 0) != flip else q; n = np.cross(q[1] - q[0], q[-1] - q[0]); n /= np.linalg.norm(n); a = np.cross(UP, n); a = a / (np.linalg.norm(a) + 1e-9) if np.linalg.norm(a) > 1e-3 else np.array([1., 0, 0]); c = np.cross(n, a); t = SZ[mat[0]] if us is None else us; k = len(s.st.P); s.st.add(q, n, np.c_[q @ a, q @ c] / t, [(0, i, i + 1) for i in range(1, len(q) - 1)], m(*mat)); s.uv2(k, lit)
    def gable(s, o, u, v, L, W, z, h, ov=.6, og=.5, tile=(RT, 'gtile'), wall=None, fas=(WP, 'cream'), t=.2, lit=None, ends=(1, 1)):
        """박공지붕(용마루는 u 방향). wall: 양 끝 세모벽 재질"""
        o, u, v = map(np.asarray, (o, u, v)); g = h / (W / 2); ze = z - ov * g; P = lambda a, b, c: np.array([*(o + u * a + v * b), c]); lit = lit or s.roof(o - v * ov - u * og, u, v, L + 2 * og, W + 2 * ov, z + h / 2, 1.); a0, a1 = -og, L + og; zr = z + h
        for b0, sg in ((-ov, 1), (W + ov, -1)):
            s.roofq([P(a0, b0, ze + t), P(a1, b0, ze + t), P(a1, W / 2, zr + t), P(a0, W / 2, zr + t)], tile, lit); s.roofq([P(a0, b0, ze), P(a1, b0, ze), P(a1, W / 2, zr), P(a0, W / 2, zr)], fas, lit, flip=True); k = len(s.st.P); s.st.face([P(a0, b0, ze), P(a1, b0, ze), P(a1, b0, ze + t), P(a0, b0, ze + t)], m(*fas), np.r_[-v * sg, 0]); [s.st.face([P(a, b0, ze), P(a, W / 2, zr), P(a, W / 2, zr + t), P(a, b0, ze + t)], m(*fas), np.r_[u * q, 0]) for a, q in ((a0, -1), (a1, 1))]; s.uv2(k, lit)
        if tile[0] == RT: k = len(s.st.P); s.st.cyl(P(a0 - .02, W / 2, zr + t), P(a1 + .02, W / 2, zr + t), .16, m(*tile), 8); s.uv2(k, lit)
        if wall:
            for a, sg, en in ((0., -1, ends[0]), (L, 1, ends[1])):
                if not en: continue
                p0, p1 = (P(a, W, 0)[:2], P(a, 0, 0)[:2]) if sg < 0 else (P(a, 0, 0)[:2], P(a, W, 0)[:2]); f = s.patch(p0, p1, z, zr, 8); k = len(s.st.P); q = np.array([(*p0, z), (*p1, z), (*(p0 + p1) / 2, zr)]); n = np.r_[u * sg, 0]; ts = SZ[wall[0]]; s.st.add(q, n, np.array([(0, z), (W, z), (W / 2, zr)]) / ts, [(0, 1, 2)] if np.cross(q[1] - q[0], q[2] - q[0]) @ n > 0 else [(0, 2, 1)], m(*wall)); s.uv2(k, f)
        return lit
    def hip(s, o, u, v, L, W, z, h, ov=1.4, tile=(RT, 'gtile'), fas=(WP, 'cream'), t=.4, lit=None, soff=True):
        """우진각지붕. 용마루 길이 = L - W"""
        o, u, v = map(np.asarray, (o, u, v)); P = lambda a, b, c: np.array([*(o + u * a + v * b), c]); lit = lit or s.roof(o - (u + v) * ov, u, v, L + 2 * ov, W + 2 * ov, z + h / 2, 1.); q = min(L, W) / 2 + ov; A, B, C, D = P(-ov, -ov, z + t), P(L + ov, -ov, z + t), P(L + ov, W + ov, z + t), P(-ov, W + ov, z + t); zr = z + t + h
        if L >= W: E, F = P(-ov + q, W / 2, zr), P(L + ov - q, W / 2, zr); fs = [[A, B, F, E], [B, C, F], [C, D, E, F], [D, A, E]]
        else: E, F = P(L / 2, -ov + q, zr), P(L / 2, W + ov - q, zr); fs = [[A, B, E], [B, C, F, E], [C, D, F], [D, A, E, F]]
        for f in fs: s.roofq([p for i, p in enumerate(f) if not any(np.allclose(p, r) for r in f[:i])], tile, lit)
        k = len(s.st.P)
        for a, b, n in ((A, B, -v), (B, C, u), (C, D, v), (D, A, -u)): d = np.array([0, 0, t]); s.st.face([a - d, b - d, b, a], m(*fas), np.r_[n, 0])
        if soff: d = np.array([0, 0, t]); s.st.face([A - d, B - d, C - d, D - d], m(*fas), -UP)
        if tile[0] == RT: [s.st.cyl(a, b, .14, m(*tile), 7) for a, b in ((E, F), (A, E), (D, E if L >= W else F), (B, F if L >= W else E), (C, F)) if np.linalg.norm(a - b) > .3]
        s.uv2(k, lit); return lit
    def dome(s, c, z, r, mat, n=20, q=6, sq=1., lit=None):
        """돔"""
        f = lit or s.rooftop(Point(c).buffer(r), z + r / 2, 2.); T = np.linspace(0, 2 * np.pi, n + 1); A = np.linspace(0, np.pi / 2, q + 1); P = np.array([[(c[0] + r * np.cos(a) * np.cos(t), c[1] + r * np.cos(a) * np.sin(t), z + r * sq * np.sin(a)) for t in T] for a in A]); N = np.array([[(np.cos(a) * np.cos(t), np.cos(a) * np.sin(t), np.sin(a)) for t in T] for a in A]); U = np.array([[(t / 6.28 * n / 4, a * r / 2) for t in T] for a in A]); I = [t for j in range(q) for i in range(n) for t in ((j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1), (j * (n + 1) + i, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i))]; k = len(s.st.P); s.st.add(P.reshape(-1, 3), N.reshape(-1, 3), U.reshape(-1, 2), I, m(*mat)); s.uv2(k, f)
    def drum(s, c, r, z0, z1, mat, n=20, cell=8, a0=0., a1=360., fn=None):
        """둥근 벽(각 조각이 자기 빛을 갖는다). fn(i, 방위) 가 재질을 돌려주면 그 조각만 바꾼다. 각도는 나침반 방위, 시계 방향"""
        c = np.asarray(c, float); A = np.radians(np.linspace(a1, a0, n + 1)); q = [np.array([np.sin(a), np.cos(a)]) for a in A]; u = 0.
        for i in range(n):
            mt = (fn and fn(i, np.degrees((A[i] + A[i + 1]) / 2))) or mat; s.wall(c + q[i] * r, c + q[i + 1] * r, z0, z1, mt, cell, u, nrm=(q[i], q[i + 1])); u += r * abs(A[1] - A[0])
        return s
    def col(s, p, r, z1, mat=(WP, 'white'), z0=None, n=14, lit=None, hit=True, sq=False, cap=False):
        """기둥(땅 밑까지). sq: 네모 기둥"""
        p = np.asarray(p, float); z0 = s.gz(p) - .5 if z0 is None else z0; k = len(s.st.P); lit = lit or s.near(p, np.array([0, 0.]))
        if sq is not False: s.st.box((p[0] - r, p[1] - r, z0), (p[0] + r, p[1] + r, z1), m(*mat), skip='zZ' if not cap else 'z', us=1 / SZ[mat[0]]) if sq is True else s.st.box((-r, -r, z0), (r, r, z1), m(*mat), skip='zZ' if not cap else 'z', us=1 / SZ[mat[0]], M=T(p[0], p[1]) @ sq)
        else: s.st.cyl((*p, z0), (*p, z1), r, m(*mat), n, caps=cap, us=1 / SZ[mat[0]])
        s.uv2(k, lit)
        if hit: s.b.cols.append([round(float(p[0]), 3), round(float(p[1]), 3), round(r * (1.2 if sq is not False else 1.), 3)])
    def solid(s, P):
        """땅에 닿는 덩어리: 걸어서 못 지나간다"""
        c = np.array(P.exterior.coords if hasattr(P, 'exterior') else P)[:, :2]; s.b.sol += [[round(float(v), 3) for v in (*a, *b)] for a, b in zip(c[:-1], c[1:])]
    def canopy(s, w=5.4, d=2.4, kind='slab', mat=(WP, 'white'), t=.30, F=None, cols=0, off=0., cr=.16, z=None):
        """현관 처마. slab: 평판, glass: 쇠틀 유리"""
        F = F or s.door(); z = F.top if z is None else z; c = F.L / 2 + off; a, b_ = c - w / 2, c + w / 2
        if kind == 'slab': F.box(a, b_, 0, d, z, z + t, mat, skip='Y')
        else:
            k = len(s.st.P); q = np.array([[*F.p(a, 0.05), z + .12], [*F.p(b_, 0.05), z + .12], [*F.p(b_, d), z + .22], [*F.p(a, d), z + .22]]); g = (1., (1 + 16) / 255., 0, 0); s.st.face(q, g, UP, [(0, 0), (1, 0), (1, 1), (0, 1)]); s.st.face(q - [0, 0, .02], g, -UP, [(0, 0), (1, 0), (1, 1), (0, 1)]); s.uv2(k, F.lit); F.box(a, b_, d, d + .08, z + .10, z + .30, mat); [F.box(a + (b_ - a) * i / 4 - .04, a + (b_ - a) * i / 4 + .04, 0, d, z, z + .13, mat, skip='Y') for i in range(5)]
        if cols: [s.col(F.p(a + .35 + (b_ - a - .7) * i / (cols - 1), d - .35), cr, z + .02, mat if kind == 'slab' else (MP, 'silver'), lit=F.lit) for i in range(cols)]
        s.b.can = (round(d + (.08 if kind != 'slab' else 0), 3), round(z + t - .04, 3), off); return F
    def sign(s, F, tx=None, al='r', h=.85, mat=(MP, 'navy'), u=None, z=None, d=.07):
        """꼭대기 난간벽의 건물 번호와 이름"""
        b = s.b; s.signed = True; tx = tx or f"{b.code} {b.name.split('(')[0]}"; W = b.wings[F.wi]; z = (W.zt + (s.PAR - h * .8) / 2 if s.PAR > .7 else W.zt - h * 1.05) if z is None else z; g = 1.4; n = sum(glyph(c)[2] + .06 for c in tx) * h
        if n > F.L - 1.2: h *= (F.L - 1.2) / n
        F.text(tx, u if u is not None else F.L - g if al == 'r' else g if al == 'l' else F.L / 2, z, h, mat, d, al); return s
def arc(F, u0, u1, d, n=10, d0=0.):
    """벽면 앞으로 부푼 활 모양 점들"""
    t = np.linspace(-1, 1, n + 1); return [(u0 + (u1 - u0) * (q + 1) / 2, d0 + d * (np.sqrt(max(0., 1.35 - q * q)) - np.sqrt(.35)) / (np.sqrt(1.35) - np.sqrt(.35))) for q in t]
# ---- Fr / Pt 에 더하는 도구
def _rect(s, u0, u1, d0, d1): return Polygon([s.p(u0, d1), s.p(u1, d1), s.p(u1, d0), s.p(u0, d0)])
def _plate(s, P, d0, d1, mat, back=True, lit=None, own=0):
    """(u, z) 다각형 판을 벽에서 d0..d1 만큼 띄워 세운다. own: 자기 빛 칸 크기"""
    X = s.X; P = shapely.geometry.polygon.orient(P if isinstance(P, Polygon) else Polygon(P)); V, I = tri(P); t = SZ[mat[0]]; mt = m(*mat); a, b, c, e = P.bounds; lit = lit or (X.patch(s.p(a, d1), s.p(c, d1), b, e, own) if own else s.lit)
    for d, sg in ((d1, 1), (d0, -1)) if back else ((d1, 1),):
        w = np.array([[*s.p(u, d), z] for u, z in V]); n = np.r_[s.n * sg, 0]; k = len(X.st.P); cr = np.cross(w[I[0, 1]] - w[I[0, 0]], w[I[0, 2]] - w[I[0, 0]]); X.st.add(w, n, V / t, I if cr @ n > 0 else I[:, ::-1], mt); X.uv2(k, lit)
    if d1 - d0 > .03:
        for r in [P.exterior, *P.interiors]:
            q = np.array(r.coords); ln = 0.
            for (u0, z0), (u1, z1) in zip(q[:-1], q[1:]): l = np.hypot(u1 - u0, z1 - z0); s.face([(u0, d0, z0), (u1, d0, z0), (u1, d1, z1), (u0, d1, z1)], mat, (z1 - z0, 0, -(u1 - u0)), np.array([(ln, 0), (ln + l, 0), (ln + l, d1 - d0), (ln, d1 - d0)]) / t, lit) if l > .01 else None; ln += l
    return s
def _portal(s, u0, u1, d, z1, mat, w=.6, t=.7, d0=0., hit=True):
    """문틀 모양 기둥 둘 + 보. d = 앞으로 나온 깊이"""
    for a, b in ((u0, u0 + w), (u1 - w, u1)):
        g = min(s.gz(a, d), s.gz(b, d), s.gz(a, d0), s.gz(b, d0)) - .4; s.box(a, b, d0, d, g, z1 - t, mat, skip='zZ')
        if hit: s.X.solid(s.rect(a, b, d0, d))
    return s.box(u0, u1, d0, d, z1 - t, z1, mat)
def _awning(s, u0, u1, z, d, h=.9, cols=('red', 'white'), n=None):
    """줄무늬 차양"""
    n = n or int(round((u1 - u0) / .45))
    for i in range(n): a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; mt = (MP, cols[i % len(cols)]); s.face([(a, d, z), (b, d, z), (b, .02, z + h), (a, .02, z + h)], mt, (0, .5, 1)); s.face([(a, d, z - .02), (b, d, z - .02), (b, .02, z + h - .02), (a, .02, z + h - .02)], mt, (0, -.5, -1)); s.face([(a, d, z - .25), (b, d, z - .25), (b, d, z), (a, d, z)], mt, (0, 1, 0)); s.face([(a, d - .01, z - .25), (b, d - .01, z - .25), (b, d - .01, z), (a, d - .01, z)], mt, (0, -1, 0))
    return s
def _clock(s, u, z, r, d=.25, face=(WP, 'white'), rim=(MP, 'dgrey')):
    X = s.X; A = np.linspace(0, 2 * np.pi, 29)[:-1]; c = [(u + r * np.cos(a), z + r * np.sin(a)) for a in A]; s.plate(Polygon(c), 0, d, rim); s.plate(Polygon([(u + .92 * r * np.cos(a), z + .92 * r * np.sin(a)) for a in A]), 0, d + .012, face, back=False)
    for i in range(12): a = i * np.pi / 6; e = np.array([np.sin(a), np.cos(a)]); f = np.array([e[1], -e[0]]); w_, l = (.045 if i % 3 else .07) * r, .20 * r; s.plate(Polygon([tuple(np.array([u, z]) + e * r * .86 + f * w_), tuple(np.array([u, z]) + e * r * .86 - f * w_), tuple(np.array([u, z]) + e * (r * .86 - l) - f * w_), tuple(np.array([u, z]) + e * (r * .86 - l) + f * w_)]), 0, d + .02, (MP, 'black'), back=False)
    for a, l, w_ in ((np.radians(305), .5, .05), (np.radians(60), .74, .035)): e = np.array([np.sin(a), np.cos(a)]); f = np.array([e[1], -e[0]]); s.plate(Polygon([tuple(np.array([u, z]) - e * r * .1 + f * w_ * r), tuple(np.array([u, z]) - e * r * .1 - f * w_ * r), tuple(np.array([u, z]) + e * r * l - f * w_ * r * .6), tuple(np.array([u, z]) + e * r * l + f * w_ * r * .6)]), 0, d + .03, (MP, 'black'), back=False)
    return s
def _loft(s, S, mat, under=None, cell=8, caps=True):
    """단면 [(u, [(d, z) ...]) ...] 을 차례로 이은 덩어리. 점 수는 같고, 처음과 끝 점은 벽에 붙은 쪽"""
    X = s.X; P = np.array([[(u, d, z) for d, z in q] for u, q in S], float); lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0); fr = X.patch(s.p(lo[0], hi[1]), s.p(hi[0], hi[1]), lo[2], hi[2], cell); tp = X.rooftop(s.rect(lo[0], hi[0], lo[1], hi[1]), hi[2]); t = SZ[mat[0]]; und = under or mat
    W = lambda q: np.array([[*s.p(u, d), z] for u, d, z in q])
    def tr(q, out):
        w = W(q); n = np.cross(w[1] - w[0], w[2] - w[0]); l = np.linalg.norm(n)
        if l < 1e-6: return
        n /= l; o = np.r_[s.e * out[0] + s.n * out[1], out[2]]; I = [(0, 1, 2)]
        if n @ o < 0: n = -n; I = [(0, 2, 1)]
        a = np.r_[s.e, 0]; a = a - n * (a @ n); a = a / (np.linalg.norm(a) + 1e-9) if np.linalg.norm(a) > .2 else np.r_[s.n, 0]; c = np.cross(n, a); mt = und if n[2] < -.35 else mat; k = len(X.st.P); X.st.add(w, n, np.c_[w @ a, w @ c] / SZ[mt[0]], I, m(*mt)); X.uv2(k, tp if n[2] > .55 else fr)
    for A, B in zip(P[:-1], P[1:]):
        g = (A.mean(0) + B.mean(0)) / 2
        for i in range(len(A) - 1):
            if max(A[i][1], A[i + 1][1], B[i][1], B[i + 1][1]) < .05: continue
            q = [A[i], B[i], B[i + 1], A[i + 1]]; o = np.mean(q, 0) - g; tr([q[0], q[1], q[2]], o); tr([q[0], q[2], q[3]], o)
    if caps:
        for q, sg in ((P[0], -1), (P[-1], 1)):
            V, I = tri(Polygon(q[:, 1:]))
            for i in I: tr([(q[0][0], *V[j]) for j in i], (sg, 0, 0))
    return s
def _gpoly(s, P, d, tint=1, su=1.4, sz=1.2, fc='frame', w=.05, dep=.05, u0=0., z0=0., lit=None, own=0):
    """(u, z) 다각형 유리판 + 창살(가로세로 간격 su, sz)"""
    X = s.X; P = shapely.geometry.polygon.orient(P if isinstance(P, Polygon) else Polygon(P)); a, b, c, e = P.bounds; lit = lit or (X.patch(s.p(a, d), s.p(c, d), b, e, own) if own else s.lit); V, I = tri(P); q = np.array([[*s.p(u, d), z] for u, z in V]); n = np.r_[s.n, 0]; cr = np.cross(q[I[0, 1]] - q[I[0, 0]], q[I[0, 2]] - q[I[0, 0]]); k = len(X.st.P); X.st.add(q, n, V / 4, I if cr @ n > 0 else I[:, ::-1], (1., tint / 255., 0., 5 / 255.)); X.uv2(k, lit); L_ = []
    for u in np.arange(np.ceil((a - u0) / su - .02) * su + u0, c + .02, su): L_.append((LineString([(u, b - 1), (u, e + 1)]), 0))
    for z in np.arange(np.ceil((b - z0) / sz - .02) * sz + z0, e + .02, sz): L_.append((LineString([(a - 1, z), (c + 1, z)]), 1))
    for l, h in L_:
        for g in getattr(l.intersection(P), 'geoms', [l.intersection(P)]):
            if g.length < .1: continue
            x0, y0, x1, y1 = g.bounds; s.box(*((x0, x1) if h else (x0 - w / 2, x0 + w / 2)), d, d + dep * (.8 if h else 1), *((y0 - w / 2, y0 + w / 2) if h else (y0, y1)), (MP, fc), skip='YxX' if h else 'YzZ', lit=lit)
    return s
def split(q, st):
    """꺾은선을 st 간격쯤으로 나눈 점들"""
    o = [q[0]]
    for a, b in zip(q[:-1], q[1:]): n = max(1, int(round(np.hypot(b[0] - a[0], b[1] - a[1]) / st))); o += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return o
def _posts(s, L_, r, z1, mat, sq=True):
    """기둥들 [(u, d) ...]. sq: 벽과 나란한 네모 기둥"""
    R = np.eye(4); R[:2, :2] = s.M[:2, :2]
    for u, d in L_: s.X.col(s.p(u, d), r, z1, mat, lit=s.lit, sq=R if sq else False)
    return s
Fr.rect = _rect; Fr.plate = _plate; Fr.portal = _portal; Fr.awning = _awning; Fr.clock = _clock; Fr.loft = _loft; Fr.gpoly = _gpoly; Fr.posts = _posts
def _cap(s, c, r, z, mat=('roof_grey', 'none'), n=24, lit=None):
    P = Polygon([(c[0] + r * np.cos(a), c[1] + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, n + 1)[:-1]]); f = lit or s.rooftop(P, z); V, I = tri(P); k = len(s.st.P); s.st.add(np.c_[V, np.full(len(V), z)], UP, V / SZ[mat[0]], I, m(*mat)); s.uv2(k, f); return f
def _tube(s, c, r, z0, z1, mat, top=None, n=20, hit=True, **k):
    """둥근 탑: 벽 + 윗면"""
    s.drum(c, r, z0, z1, mat, n, **k); s.cap(c, r, z1, top or mat)
    if hit: s.b.cols.append([round(float(c[0]), 3), round(float(c[1]), 3), round(float(r), 3)])
def _gab(s, wi, h, ax='u', ext=(0., 0.), dz=0., **k):
    """날개 하나에 박공지붕. ext: 용마루 방향으로 앞뒤 더 길게"""
    w = s.b.wings[wi]; o, u, v, L, W = (w.o, w.u, w.v, w.L, w.W) if ax == 'u' else (w.p(w.L, 0), w.v, -w.u, w.W, w.L); return s.gable(o - u * ext[0], u, v, L + ext[0] + ext[1], W, w.zt + dz, h, **k)
def _hipw(s, wi, h, dz=0., **k): w = s.b.wings[wi]; return s.hip(w.o, w.u, w.v, w.L, w.W, w.zt + dz, h, **k)
def _solar(s, wi, s0, s1, t0, t1, h=3., rows=1, tilt=0., gap=.8, post=(MP, 'dsteel'), pan=(PD, 'navy')):
    """지붕 위 태양광 틀. rows 줄, 줄마다 t 방향으로 tilt 기울기"""
    w = s.b.wings[wi]; f = s.roof(w.o, w.u, w.v, w.L, w.W, w.zt + h, .5); dt = (t1 - t0 + gap) / rows; q = lambda a, c, z: np.array([*w.p(a, c), w.zt + z])
    for r in range(rows):
        a, b = t0 + r * dt, t0 + r * dt + dt - gap; zb = h + tilt * (b - a); s.roofq([q(s0, a, h), q(s1, a, h), q(s1, b, zb), q(s0, b, zb)], pan, f); s.roofq([q(s0, a, h - .05), q(s1, a, h - .05), q(s1, b, zb - .05), q(s0, b, zb - .05)], (MP, 'grey'), f, flip=True); n = max(1, int(round((s1 - s0) / 6.)))
        for c, z in ((a + .3, h + tilt * .3), (b - .3, zb - tilt * .3)):
            k = len(s.st.P); s.st.box((s0, c - .07, w.zt + z - .28), (s1, c + .07, w.zt + z - .06), m(*post), us=.5, M=np.block([[np.c_[w.u, w.v], np.zeros((2, 1)), w.o[:, None]], [np.array([[0, 0, 1., 0], [0, 0, 0, 1.]])]])); s.uv2(k, f)
            for i in range(n + 1): p = w.p(s0 + .3 + (s1 - s0 - .6) * i / n, c); k = len(s.st.P); s.st.box((p[0] - .07, p[1] - .07, w.zt), (p[0] + .07, p[1] + .07, w.zt + z - .06), m(*post), skip='zZ', us=.5); s.uv2(k, f)
def _skylight(s, o, u, v, L, W, z, h, step=2.4, fr=(MP, 'silver'), tint=1):
    """박공 유리 지붕"""
    P = lambda a, b, c: np.array([*(o + u * a + v * b), c]); f = s.roof(o, u, v, L, W, z + h, .5); g = (1., (tint + 16) / 255., 0, 0)
    for b0, b1 in ((0, W / 2), (W, W / 2)):
        q = np.array([P(0, b0, z), P(L, b0, z), P(L, b1, z + h), P(0, b1, z + h)]); n = np.cross(q[1] - q[0], q[3] - q[0]); q = q if n[2] > 0 else q[[1, 0, 3, 2]]; k = len(s.st.P); s.st.face(q, g, UP, [(0, 0), (L / 4, 0), (L / 4, W / 8), (0, W / 8)]); s.st.face(q - [0, 0, .04], g, -UP, [(0, 0), (L / 4, 0), (L / 4, W / 8), (0, W / 8)]); s.uv2(k, f); m_ = int(round(L / step))
        for i in range(m_ + 1): a = L * i / m_; k = len(s.st.P); s.st.cyl(P(a, b0, z + .05), P(a, b1, z + h + .05), .07, m(*fr), 6, caps=False); s.uv2(k, f)
        for j in range(4): t = j / 3; k = len(s.st.P); s.st.cyl(P(0, b0 + (b1 - b0) * t, z + h * t + .05), P(L, b0 + (b1 - b0) * t, z + h * t + .05), .06, m(*fr), 6, caps=False); s.uv2(k, f)
def _shed(s, P, z, mat=(MP, 'white'), t=.3, lit=None): f = s.rooftop(P, z + t); return s.slab(P, z, z + t, mat, lit=lit or f, top=f)
def _tilt(s, wi, zs, mat, wall, ov=.0, t=.25, fas=(MP, 'white')):
    """네 모서리 높이가 다른 기운 지붕. zs = (o, +u, +u+v, +v) 의 지붕 위 높이. 벽 위 세모 틈은 wall 로 채운다"""
    w = s.b.wings[wi]; C = [(0, 0), (w.L, 0), (w.L, w.W), (0, w.W)]; f = s.roof(w.o - (w.u + w.v) * ov, w.u, w.v, w.L + 2 * ov, w.W + 2 * ov, w.zt + max(zs), 1.); c = np.array([w.L, w.W]) / 2; q = np.array([[*w.p(*(c + (np.array(a) - c) * (1 + 2 * ov / np.array([w.L, w.W])))), w.zt + z] for a, z in zip(C, zs)])
    for i in ((0, 1, 2), (0, 2, 3)): s.roofq(q[list(i)] + [0, 0, t], mat, f); s.roofq(q[list(i)], fas, f, flip=True)
    k = len(s.st.P)
    for i in range(4): a, b = q[i], q[(i + 1) % 4]; e = b - a; s.st.face([a, b, b + [0, 0, t], a + [0, 0, t]], m(*fas), (e[1], -e[0], 0))
    s.uv2(k, f)
    for i in range(4):
        a, b = np.array(w.p(*C[i])), np.array(w.p(*C[(i + 1) % 4])); z0, z1 = zs[i], zs[(i + 1) % 4]
        if max(z0, z1) > .02: s.wall(a, b, w.zt, w.zt + z0, wall, z2=w.zt + z1)
    return f
def _merlon(s, P, z, mat, h=.55, w=.7, t=.45, gap=.55):
    """성벽 모양 난간 이빨"""
    c = np.array(shapely.geometry.polygon.orient(P).exterior.coords)
    for a, b in zip(c[:-1], c[1:]):
        l = np.hypot(*(b - a)); e = (b - a) / l; n = np.array([e[1], -e[0]]); k_ = max(2, int(round((l + gap) / (w + gap)))); st = (l - w) / (k_ - 1); F = Fr(s, a, e, n, l)
        for i in range(k_): F.box(i * st, i * st + w, -t, .06, z, z + h, mat, skip='z', lit=s.near(F.p(l / 2, .1), n))
def _up(s, wi, s0, s1, h, o=.07, mat=(WP, 'white'), par=.4, z0=.35):
    """날개의 s0..s1 토막을 h 만큼 더 높인다(난간벽을 감싼다)"""
    w = s.b.wings[wi]; P = Polygon([w.p(s0 - o, -o), w.p(s1 + o, -o), w.p(s1 + o, w.W + o), w.p(s0 - o, w.W + o)]); return s.vol(P, w.zt - z0, w.zt + h, mat, par=par)
def _top(s, wi, h, inset=0., mat=(WP, 'white'), roof=('roof_grey', 'none'), par=.0, s0=None, s1=None, t0=None, t1=None):
    """지붕 위에 덩어리 하나"""
    w = s.b.wings[wi]; a, b, c, d = s0 if s0 is not None else inset, s1 if s1 is not None else w.L - inset, t0 if t0 is not None else inset, t1 if t1 is not None else w.W - inset; return s.vol(Polygon([w.p(a, c), w.p(b, c), w.p(b, d), w.p(a, d)]), w.zt, w.zt + h, mat, roof, par=par)
for _n, _f in dict(cap=_cap, tube=_tube, gab=_gab, hipw=_hipw, solar=_solar, merlon=_merlon, skylight=_skylight, shed=_shed, tilt=_tilt, top=_top, up=_up).items(): setattr(Pt, _n, _f)
# ==================================================================== 건물마다(공식 건물 코드 -> 함수)
W_, IV, NV, DG, SV = (WP, 'white'), (WP, 'ivory2'), (MP, 'navy'), (MP, 'dgrey'), (MP, 'silver')
def corner(s, wi, az, right, r, inn, out, z1, mat, **k): F = s.side(wi, az); c = F.p(F.L - inn if right else inn, out - r); s.tube(c, r, s.gmin(Point(c).buffer(r + 1.)), z1, mat, **k); return F
def p101(s): s.canopy(7., 3., t=.75, mat=(PA, 'none'), cols=2, cr=.28); s.sign(s.side(0, 105), al='l')
def p102(s): w = s.b.wings[1]; s.solar(1, 1.5, w.L - 1., 1.5, w.W - 1.5, 3.4, rows=4, gap=.5); s.canopy(9., 3.6, 'glass', SV); s.sign(s.side(1, 14), al='r', mat=(MP, 'white'))
def p103(s): s.canopy(5.4, 1.5, t=.22, mat=DG); s.sign(s.side(0, 282), al='l')
def p105(s): s.canopy(8., 3.4, t=.5, cols=2, cr=.2); s.sign(s.side(0, 194), al='r')
def p106(s):
    W = s.b.wings; C = s.side(2, 14); D = s.side(3, 194); wd = float(np.dot(D.a - C.a, C.n)); s.skylight(C.p(0, 0), C.e, C.n, C.L, wd, W[0].zt + s.PAR + .1, 4.2, 3.4)
    F = s.side(2, 194); g = F.gz(F.L / 2, 6); z0, z1 = g + 3.7, g + 9.; a, b, d = 1.5, F.L - 1.5, 9.; q = [(a, 0), (a, d), (b, d), (b, 0)]; F.cw(q, z0, z1, tint=1, zs=((0, .5, 'sp'), (.5, 2.6, 'v'), (2.6, 3.6, 'sp')), sp=(MP, 'yellow'), nv=5, H=z1 - z0, base=z0, smooth=False, fc='steel'); s.shed(F.rect(a - .4, b + .4, 0, d + .5), z1, W_, .45); [s.col(F.p(u, d - .4), .17, z0 + .1, SV) for u in np.linspace(a + .3, b - .3, 6)]; F.box(a, b, d - .5, d - .1, z0 - .2, z0 + .1, (MP, 'steel')); F.text('효원문화회관', F.L / 2, z1 - 1.35, 1.1, (MP, 'red'), d + .1, 'c')
    s.canopy(9., 3.2, 'glass', SV); s.sign(s.side(0, 104), al='l', mat=(MP, 'dgrey'))
def p107(s): s.canopy(5., 1.8, t=.3, mat=(GD, 'none')); s.sign(s.side(0, 198), al='l', mat=(MP, 'steel'))
def p108(s): s.canopy(13., 4.6, t=.65, cols=4, cr=.24); s.sign(s.side(0, 198), al='l', mat=(MP, 'offwhite'))
def p109(s):
    F = s.side(0, 287); L = F.L; g = min(F.gz(2, .5), F.gz(L - 2, .5)) + .3; r = __import__('random').Random(3); O = s.openings(F); u = np.linspace(1., L - 3., 34); h = [1.3 + 1.0 * abs(np.sin(q * .55 + 1.)) + .4 * np.sin(q * 1.7) + r.uniform(-.12, .12) for q in u]; F.paint(Polygon([(u[0], g), *zip(u, g + np.array(h)), (u[-1], g)]), (MP, 'green'), O=O)
    for c, k in ((4.2, .8), (13.2, .9), (17.2, .7)): F.paint(Polygon([(c + 1.3 * k * np.cos(a), g + 3.1 * k + .9 * k * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 14)[:-1]]), (MP, 'dgreen'), .016, O)
    s.canopy(4.6, 1.3, t=.16, mat=W_); s.sign(F, 'PNU LINC', 'r', .9, NV, z=s.zt - 1.2); s.sign(F, '공과대학 공동실험관', 'l', .55, DG, z=s.zt - .9)
def p110(s): s.gab(0, 1.9, ov=.35, og=.25, tile=(CG, 'cream'), wall=(CG, 'cream'), fas=(MP, 'dgreen'), t=.14); s.canopy(5.6, 1.6, t=.25, mat=(CW, 'offwhite'))
def p111(s): s.canopy(4.4, 1.4, t=.2, mat=(CW, 'offwhite')); s.sign(s.side(0, 107), al='l', mat=(MP, 'offwhite'), h=.55)
def p201(s): S_ = (WP, 'sand'); corner(s, 0, 111, 1, 3., 1.6, 2.1, s.zt + 2.4, S_); corner(s, 1, 111, 0, 3., 1.6, 2.1, s.zt + 2.4, S_); s.canopy(8.4, 4., t=1.1, mat=(CW, 'offwhite'), cols=2, cr=.3); s.sign(s.side(0, 111), al='l', h=.75)
def p202(s):
    F = s.side(0, 181); z = s.k(1); L = F.L; F.prism([(0, z + .55), (1.9, z + .02), (1.9, z - .20), (0, z - .20)], -.3, L + .3, (MP, 'navy')); [s.col(F.p(u, 1.7), .055, z - .1, W_, n=8) for u in np.linspace(.4, L - .4, 8)]; [F.box(0, L, 1.75, 1.8, z + q, z + q + .04, (MP, 'white')) for q in (.35, .62, .92)]; s.canopy(4.4, 1.6, t=.2, mat=(MP, 'navy')); s.sign(s.side(0, 1), al='l', h=.6)
def p205(s):
    F = s.side(1, 108); a, b = 10.1, 15.9; c = (a + b) / 2; r = (b - a) / 2; z = s.zt + s.PAR; T_ = [(c + r * np.cos(q), z + 1.0 + r * .75 * np.sin(q)) for q in np.linspace(0, np.pi, 11)]; F.plate([(a, s.zt - .4), (b, s.zt - .4), *T_], -2.4, .55, (GW, 'warm'), own=8); F.box(a, a + .8, 0, .55, s.k(3), s.zt, (GW, 'warm'), skip='YzZ'); F.box(b - .8, b, 0, .55, s.k(3), s.zt, (GW, 'warm'), skip='YzZ')
    s.canopy(15., 6., t=1.3, mat=(GW, 'warm'), cols=4, cr=.42); s.sign(F, al='c', u=F.L / 2, z=s.zt + s.PAR + .2, h=1.) if 0 else s.sign(s.side(2, 108), al='c', h=.8)
def p206(s):
    F = s.side(0, 199); g = F.gz(8, 3); M_ = (GD, 'warm'); d = 5.; Z = (g + 3.9, g + 8.2)
    for u in (2.2, 7.4, 12.6): F.box(u, u + .95, d - .95, d, min(F.gz(u, d), g) - .6, Z[1], M_, skip='zZ'); s.solid(F.rect(u, u + .95, d - .95, d))
    for z in Z: F.box(1.8, 14., d - 1.15, d + .15, z - .9, z, M_); [F.box(u + .1, u + .85, 0, d - 1.1, z - .8, z - .1, M_, skip='yY') for u in (2.2, 7.4, 12.6)]
    s.canopy(10., 4.4, t=.9, mat=M_, cols=2, cr=.4); s.sign(s.side(0, 109), al='l')
def p207(s): s.canopy(7., 3., t=.5, cols=2); s.sign(s.side(0, 19), al='r')
def p208(s): s.canopy(9., 3.4, t=.5, cols=2, mat=(CW, 'offwhite')); s.sign(s.side(0, 196), al='c')
def p209(s):
    for wi, az, u in ((0, 90, .9), (3, 179, 4.)): F = s.side(wi, az); F.text('상남국제회관', u, s.zt - 1.2, 1.35, (MP, 'blue'), .1, vert=True)
    s.canopy(8., 4., t=.6, cols=2, mat=(CW, 'offwhite')); s.sign(s.side(0, 90), al='r')
def p210(s): s.canopy(5., 1.5, 'glass', SV); s.sign(s.side(0, 90), al='l', h=.75); [F.box(-.35 if a else F.L, .0 if a else F.L + .35, 0, .12, s.k(2), s.zt + s.PAR, (GW, 'sand'), skip='Y') for F in (s.side(0, 90),) for a in (0, 1)]
def p211(s):
    F = s.side(0, 270); L = F.L; u = 7.7; g = F.gz(u + 1.2, 1.5) - .3; q = [(u, 0), (u, 2.3), (u + 2.6, 2.3), (u + 2.6, 0)]; F.cw(q, g, s.zt + 2.6, tint=1, zs=((0, .35, 'sp'), (.35, 1.8, 'v'), (1.8, 3.6, 'v')), fc='teal2', cap=.05, w=.10, nv=2, smooth=False); s.shed(F.rect(u - .1, u + 2.7, 0, 2.4), s.zt + 2.6, (MP, 'teal2'), .2); s.solid(F.rect(u, u + 2.6, 0, 2.3))
    D = s.door(); z = D.z + 3.2; c = D.L / 2; Y = (MP, 'yellow')
    for d in (.1, 3.2): [D.box(c + e * 2.2 - .14, c + e * 2.2 + .14, d, d + .28, D.gz(c, 3) - .4, z, Y, skip='zZ') for e in (-1, 1)]; D.plate([(c - 2.5, z - .35), (c + 2.5, z - .35), (c + 2.5, z), (c, z + 1.5), (c - 2.5, z)], d + .02, d + .26, Y)
    for e in (-1, 1): A = [(c + e * 2.75, .0, z - .1), (c + e * 2.75, 3.7, z - .1), (c, 3.7, z + 1.6), (c, .0, z + 1.6)]; D.face(A, Y, (e * .5, 0, 1)); D.face([(p, q_, r - .06) for p, q_, r in A], Y, (-e * .5, 0, -1)); s.solid(D.rect(c + e * 2.2 - .15, c + e * 2.2 + .15, 3.2, 3.48))
    s.b.can = (3.55, round(z + .1, 3), 0.)
    if len(s.b.wings) > 2: w = s.b.wings[2]; s.top(2, 2.2, mat=(WP, 'navy2')); s.gable(w.o, w.u, w.v, w.L, w.W, w.zt + 2.2, 1.5, ov=.25, og=.25, tile=(MP, 'navy2'), wall=(WP, 'navy2'), fas=(MP, 'navy2'), t=.1)
    s.sign(F, al='l', h=.8, mat=DG); w = s.b.wings[1]; s.solar(1, 2., w.L - 2., 1.5, w.W - 1.5, 2.6, rows=3)
def p301(s): D = s.door(); z = D.z; c = D.L / 2; [D.box(c + a, c + b, 0, .07, z + 3.32, z + 5.9, (CG, 'rust')) for a, b in ((-1.9, -.03), (.03, 1.9))]; s.canopy(6.4, 3., t=.55, mat=(MP, 'rust'), z=z + 6.); s.sign(s.side(0, 206), al='r', h=.6)
def p302(s):
    w = s.b.wings[0]; P = w.poly.buffer(1.25, join_style=2); s.shed(P, w.zt + .02, (CW, 'mustard'), .42); s.canopy(5., 1.4, t=.2, mat=(CW, 'mustard')); s.sign(s.side(0, 112), al='l', h=.5, z=w.zt - .75, mat=DG)
def p303(s):
    F = s.side(0, 113); c = F.p(63.5, -1.5); r = 11.5; zb, zt = s.k(1) + .3, s.k(3) + 1.9; M_ = (PA, 'mgrey'); G_ = (1., 5 / 255., 0., 9 / 255.); a0, a1 = 113 - 118, 113 + 118; n = 30; win = lambda lo, hi: (lambda i, a: G_ if lo < a < hi else None)
    Z = (zb, zb + 1.7, zb + 2.7, zt - 2.3, zt - 1.4, zt)
    for q, (za, zc) in enumerate(zip(Z[:-1], Z[1:])): s.drum(c, r, za, zc, M_, n, a0=a0, a1=a1, fn={1: win(62, 116), 2: win(54, 124), 3: win(62, 116)}.get(q))
    P = Point(c).buffer(r, 12); V, I = tri(P); f = s.rooftop(P, zt); k = len(s.st.P); s.st.add(np.c_[V, np.full(len(V), zt)], UP, V / 3, I, m('roof_grey')); s.uv2(k, f); k = len(s.st.P); s.st.add(np.c_[V, np.full(len(V), zb)], -UP, V / 3, I[:, ::-1], m(MP, 'grey')); s.uv2(k, F.lit)
    rr = __import__('random').Random(8)
    for a in np.linspace(a0 + 14, a1 - 10, 20):
        t = np.radians(a); e = np.array([np.sin(t), np.cos(t)]); lo, hi = (zb + .5, zt - .6) if not 48 < a < 130 else (zt - 1.2, zt - .5); h = min(hi - lo, rr.uniform(1.6, 2.6)); z = lo + rr.random() * (hi - lo - h); T_ = Fr(s, c + e * (r - .03), np.array([-e[1], e[0]]), e, 1.); T_.box(-.17, .17, 0, .06, z, z + h, (MP, 'dkbr'), skip='Y')
    for a in np.linspace(54.5, 123.5, 12): t = np.radians(a); e = np.array([np.sin(t), np.cos(t)]); in_ = 62 < a < 116; Fr(s, c + e * (r - .02), np.array([-e[1], e[0]]), e, 1.).box(-.04, .04, 0, .09, Z[1] if in_ else Z[2], Z[4] if in_ else Z[3], DG, skip='Y')
    for a in (28, 78, 140, 190):
        t = np.radians(a); e = np.array([np.sin(t), np.cos(t)]); f_ = np.array([e[1], -e[0]]); p = c + e * (r - 1.6); g = s.gz(p) - .4
        if s.b.poly.buffer(.3).contains(Point(p)): continue
        for q in (-1, 1): k = len(s.st.P); s.st.cyl((*p, g), (*(p + f_ * q * 1.5), zb), .24, m(*W_), 12, caps=False); s.uv2(k, F.lit)
        s.b.cols.append([round(float(p[0]), 3), round(float(p[1]), 3), .4])
    s.canopy(7., 3., t=.4, mat=SV); s.sign(s.side(1, 113), al='r', mat=(MP, 'white'), h=1.)
def p306(s): s.canopy(8., 3.6, t=.5, cols=2); s.sign(s.side(0, 114), al='l')
def p307(s): s.canopy(6., 2.6, t=.4, cols=2); s.sign(s.best(), al='r')
def p308(s): s.canopy(7., 2.8, t=.5, cols=2); s.sign(s.side(0, 111), al='r')
def p309(s): F = s.side(0, 20); F.box(8.3, 12.7, 0, 1.45, s.zt - .32, s.zt + .06, W_); s.canopy(9., 3.4, t=1.05, cols=2, cr=.3); s.sign(F, al='r')
def p310(s):
    F = s.side(1, 191); L = F.L; g = s.gmin(F.rect(-3.6, 0, -5, 3)); zt = F.X.b.wings[1].zt; B_ = (GW, 'umber'); Q = [(-6.5, g), (2.7, g), (1.7, zt + 6.4), (-2.6, zt + 4.6), (-6.5, zt + 1.2)]
    F.prism(Q, -3.5, -2.25, B_); F.prism(Q, -1.5, -.25, B_); F.prism([(-6., g), (2.1, g), (1.15, zt + 5.6), (-2.6, zt + 4.)], -2.27, -1.48, (PD, 'none')); s.solid(F.rect(-3.5, -.25, -6, 2.7))
    for i in range(3): F.box(-3.7, -.05, 1.9 - i * .06, 2.5 - i * .06, zt + 1.6 + i * .8, zt + 1.72 + i * .8, (MP, 'steel'))
    z0, z1 = s.k(2) - .25, zt + 1.75; q = [(-.2, 0), (-.2, 1.7), (L + 1.7, 1.7), (L + 1.7, -7.)]; F.cw(q, z0, z1, tint=4, zs=((0, 1.3, 'sp'), (1.3, 2.55, 'v'), (2.55, 3.6, 'sp')), sp=(CG, 'steel'), nv=7, H=s.H, base=s.k(2), cap=.04, hcap=.03, fc='steel', smooth=False); s.shed(F.rect(-.2, L + 1.7, -7., 1.7), z1 - .2, (CG, 'steel'), .2); s.slab(F.rect(-.2, L + 1.7, -.0, 1.7), z0 - .06, z0, (MP, 'steel'), lit=F.lit)
    z = s.k(-1) + .2; h = 3.3
    for a, b in ((9., 12.4), (15.8, 12.4)): k = len(s.st.P); s.st.cyl((*F.p(a, .5), F.gz(a, .5) - .3), (*F.p(b, .5), s.k(0) - .1), .2, m(*W_), 10, caps=False); s.uv2(k, F.lit); s.b.cols.append([*[round(float(v), 3) for v in F.p(a, .5)], .25])
    F.text('310 문창회관', L - .6, zt + .75, .8, W_, 1.78, 'r'); s.signed = True; s.canopy(6.4, 3., t=.4, mat=DG)
def p311(s):
    F = s.side(0, 183); c = F.L / 2; a, b = c - 4.4, c + 4.4; Zs = ((0, 1.2, 'v'), (1.2, 2.4, 'v'), (2.4, 3.6, 'v'))
    for z0, z1 in ((F.gz(c, 1) + 1.1, s.k(2) + 2.9), (s.k(3) + .5, s.k(5) + 3.1)):
        q = arc(F, a, b, 1.7, 10, .06); F.cw(q, z0, z1, tint=1, zs=Zs, fc='frame', cap=.04, w=.05, hcap=.03, bar=.04); P = Polygon([F.p(*r) for r in arc(F, a - .15, b + .15, 1.85, 10, .02)]).buffer(0); [s.slab(P, z, z + .3, DG, lit=F.lit) for z in (z0 - .3, z1)]
    F.box(a, b, 0, .05, s.k(2) + 3.2, s.k(3) + .2, (PD, 'none')); s.canopy(7., 3., 'glass', SV); s.sign(s.side(0, 93), al='l')
def p312(s):
    F = s.side(0, 1); u = 22.2; c = F.p(u, .1); r = 2.5; z0, z1 = s.k(5) + .3, s.zt + s.PAR + 1.; A = np.linspace(-90, 90, 9); q = [(u + r * np.sin(np.radians(t)), .1 + r * np.cos(np.radians(t))) for t in A]; F.cw(q, z0, z1, tint=1, zs=((0, .8, 'v'), (.8, 2.4, 'v'), (2.4, 3.6, 'v')), fc='frame', cap=.03, hcap=.03); s.shed(Polygon([F.p(*p) for p in [(u - r, -3.), (u + r, -3.), *q[::-1]]]).buffer(0), z1, (GW, 'pinkst'), .5); s.slab(Polygon([F.p(*p) for p in q]).buffer(0), z0 - .25, z0, (GW, 'pinkst'), lit=F.lit)
    s.canopy(8., 3., 'glass', SV); s.sign(F, al='r', mat=DG)
def p313(s):
    A, B_ = s.side(1, 180), s.side(0, 270); p, q = A.p(A.L - 7.4, .02), B_.p(18.7 + 7.4, .02); g = s.gmin(Polygon([p, q, A.p(A.L, 1)])); s.cw([p, q], g, s.zt + s.PAR, tint=4, zs=((0, .95, 'sp'), (.95, 2.75, 'v'), (2.75, 3.6, 'sp')), sp=(WP, 'tan'), nv=9, fc='dgrey', cap=.05, hcap=.05); T_ = Polygon([p, q, A.p(A.L, 0)]).buffer(.02); s.shed(T_, s.zt + s.PAR - .25, (CW, 'offwhite'), .27); s.solid(Polygon([p, q, A.p(A.L, -.5)])); s.canopy(8., 3., t=.45, cols=2, mat=(WP, 'tan')); s.sign(B_, al='r')
def p314(s): F = s.side(0, 0); s.vol(F.rect(-.05, 4.6, -6., .12), s.zt - .02, s.zt + s.PAR + 1.7, (TW, 'sgrey'), par=.3); s.canopy(5., 2.4, t=.45); s.sign(F, al='r', h=.6)
def p315(s): s.canopy(9., 3.4, t=.5, cols=2, mat=(PA, 'white')); F = s.side(0, 91); F.text('PNU', F.L / 2, s.zt - 2.2, 2.3, (MP, 'teal'), .09, 'c'); s.sign(s.side(0, 181), al='l')
def p316(s): s.canopy(9., 3.4, t=.5, cols=2, mat=(PA, 'white')); F = s.side(1, 91); F.text('PNU', F.L / 2, s.zt - 2.2, 2.3, (MP, 'orange'), .09, 'c'); s.sign(s.side(0, 271), al='l')
def p317(s): s.canopy(5.4, 2., t=.35, mat=(WD, 'none')); s.sign(s.side(2, 91), al='c', mat=(MP, 'green'), h=.6)
def p318(s):
    F = s.side(0, 1); O = s.openings(F, .02); r = __import__('random').Random(5); C = ('green', 'dgreen', 'teal2', 'greenf', 'mint', 'green', 'dgreen'); e = 1.04
    for c, zc, rx, ry in ((9.5, s.k(1) + 4.6, 5.2, 4.6), (22.5, s.k(1) + 5., 5.8, 4.2)):
        for i in range(-7, 8):
            for j in range(-6, 7):
                q = (i * e / rx) ** 2 + (j * e / ry) ** 2
                if q > 1 or r.random() < .36 + .2 * q: continue
                x, z = c + i * e, zc + j * e; F.paint(shapely.geometry.box(x, z, x + e * .96, z + e * .96), (MP, 'orange' if r.random() < .06 else 'yellow' if r.random() < .04 else r.choice(C)), O=O)
        F.paint(shapely.geometry.box(c - .25, F.gz(c, .5), c + .35, zc + 1.), (MP, 'bpanel'), .02, O)
    s.canopy(5., 2., t=.3); s.sign(s.side(0, 181), al='l')
# ---- 4xx
def p401(s):
    F = s.side(0, 115); g = F.gz(20, 4); lo, hi = g + 4.6, g + 12.8; S = [(9.6, [(0, lo + 1.), (0, hi - 1.2), (.9, hi - .9), (1.7, hi - 4.), (.8, lo + 1.2)]), (14.6, [(0, lo + .6), (0, hi + .5), (3.2, hi + 1.), (5.4, hi - 4.6), (4., lo + .5)]), (27., [(0, lo + .2), (0, hi - .6), (3.8, hi - .8), (6., hi - 5.6), (4.6, lo)]), (39.5, [(0, lo), (0, hi - 2.6), (1.6, hi - 3.), (2.8, hi - 6.), (1.8, lo + .3)])]
    F.loft(S, (PA, 'mgrey'), (MP, 'dsteel')); F.posts([(15.4, 3.2), (21.5, 3.6), (27.6, 3.6), (33.6, 2.2)], .36, lo + .9, W_, sq=False)
    D = s.door(); c = D.L / 2; D.box(c - 4.4, c + 3.2, 0, 3.4, D.z + 3.3, D.z + 4.7, (PA, 'white'), skip='Y'); s.b.can = (3.4, round(D.z + 4.66, 3), -.6); s.solid(D.rect(c - 4.4, c - 3.9, 2.6, 3.4)); D.box(c - 4.4, c - 3.9, 2.6, 3.4, D.gz(c, 3) - .4, D.z + 3.3, (PA, 'white'), skip='zZ'); s.sign(s.side(0, 205), al='c', h=.95, mat=(MP, 'white'))
def p402(s):
    F = s.side(0, 237); L = F.L; a, b = L * .69, L + .3; z0, z1 = s.k(1) + .75, s.zt + .75; q = [(a, 0), (a, .35), (b, .35), (b, -3.6)]; F.cw(split(q, 1.25), z0, z1, tint=1, zs=((0, .9, 'v'), (.9, 2.4, 'v'), (2.4, 3.6, 'v')), H=2.6, base=z0, fc='mint', cap=.05, w=.05, hcap=.04, smooth=False); s.shed(F.rect(a, b, -3.6, .35), z1, (MP, 'white'), .10)
    D = s.door(); c = D.L / 2; D.box(c - 4.2, c - 1.75, 0, .10, D.z - .2, D.z + 3.0, (WD, 'rbrown'), skip='Y'); s.canopy(4.4, 1.7, t=.22, mat=W_, off=.4); s.sign(F, al='l', h=.45, u=.6)
def p403(s):
    F = s.side(0, 114); L = F.L; g = min(F.gz(0, 1), F.gz(L, 1)) - .2; zt = s.zt + s.PAR; w_ = 3.1; D_ = 7.
    for sg, u0 in ((-1, 0.), (1, L)):
        P = Polygon([(u0, zt), (u0, g), (u0 + sg * w_, g)]); F.gpoly(P, .04, 1, 1.35, 1.8, 'frame', u0=u0, z0=s.b.z0, own=8); f = s.patch(F.p(u0 + sg * w_, -D_) if sg < 0 else F.p(u0 + w_, 0), F.p(u0 - w_, 0) if sg < 0 else F.p(u0 + w_, -D_), g, zt)
        G = lambda t, d: (u0 + sg * w_ * t, d, zt + (g - zt) * t); F.face([G(0, 0), G(1, 0), G(1, -D_), G(0, -D_)], (1., 1 / 255., 0, 9 / 255.), (sg, 0, .3), [(0, 0), (3, 0), (3, D_ / 4), (0, D_ / 4)], f); n = np.r_[F.e * sg, 0]
        for t in np.linspace(0, 1, 7): k = len(s.st.P); a, b = [np.array([*F.p(q[0], q[1]), q[2]]) for q in (G(t, 0), G(t, -D_))]; s.st.cyl(a, b, .035, m(MP, 'frame'), 6, caps=False); s.uv2(k, f)
        for d in np.linspace(0, -D_, 6): k = len(s.st.P); a, b = [np.array([*F.p(q[0], q[1]), q[2]]) for q in (G(0, d), G(1, d))]; s.st.cyl(a, b, .04, m(MP, 'frame'), 6, caps=False); s.uv2(k, f)
        B = Fr(s, F.p(u0, -D_), -F.e, -F.n, 1.); B.plate(Polygon([(0, zt), (0, g), (-sg * w_, g)]), -.02, .02, (PA, 'mgrey')); s.solid(Polygon([F.p(u0, 0), F.p(u0 + sg * w_, 0), F.p(u0 + sg * w_, -D_), F.p(u0, -D_)]))
    a, b = L / 2 - 4.6, L / 2 + 4.6; F.box(a, b, -.6, .5, zt - 1.7, zt + 3.9, (MP, 'silver')); F.plate(shapely.geometry.box(a + .5, zt - 1.2, b - .5, zt + 3.4), .4, .53, (MP, 'sky'), back=False, own=8); F.text('10.16 기념관', L / 2, zt + 1.45, .92, W_, .55, 'c'); F.text('부산대학교', L / 2, zt + .35, .55, W_, .55, 'c')
    D = s.door(); c = D.L / 2; D.portal(c - 2.7, c + 2.7, 2.2, D.z + 3.9, (MP, 'red'), w=.45, t=.6); D.text(s.b.name, c, D.z + 4.05, .5, W_, 2.0, 'c'); s.b.can = (2.2, round(D.z + 3.86, 3), 0.); s.signed = True
def p405(s): s.canopy(9., 3.4, t=.55, cols=3, cr=.30); s.sign(s.side(0, 115), al='l', mat=DG)
def p406(s): s.canopy(6., 2.4, t=.4); s.sign(s.side(2, 24), al='l', h=.9, mat=DG)
def p407(s):
    F = s.side(0, 205); L = F.L; g = min(F.gz(0, .5), F.gz(L, .5)) - .5; zt = s.zt; O = s.openings(F, .03); D = s.door(); c = D.L / 2 + float((D.a - F.a) @ F.e); zd = D.z; T_ = Polygon([(-.55, g), (L + .55, g), (L + .75, zt + 4.4), (L * .64, zt + 1.75), (-.8, zt + 6.2)]).difference(O); d = .42
    F.plate(T_, .0, d, (PA, 'white'), own=8)
    for a, b in ((1.9, 2.5), (5.5, 5.75), (7.7, 7.95), (9.4, 9.65)): F.paint(shapely.geometry.box(-.5, zd + a, L + .5, zd + b).difference(shapely.geometry.box(c - 1.9, zd - 1, c + 1.9, zd + 3.4)), (PA, 'slate'), d + .012, O)
    F.portal(c - 1.75, c + 1.75, d + .25, zd + 3.35, (MP, 'silver'), w=.16, t=.18, d0=0.); s.b.can = (round(d + .25, 3), round(zd + 3.31, 3), 0.); F.text('조선해양공학과', c, zd + 4.35, .3, (MP, 'black'), d + .05, 'c'); F.text(s.b.name, c, zd + 3.7, .5, (MP, 'blue'), d + .05, 'c'); s.signed = True
def p408(s): F = s.door(); c = F.L / 2; z = F.z + 3.2; F.box(c - 3.3, c + 3.3, 0, 4.2, z, z + .75, (WP, 'pbeige'), skip='Y'); F.posts([(c - 2.8, 3.7), (c + 2.8, 3.7)], .32, z + .02, (WP, 'ivory2')); s.b.can = (4.2, round(z + .71, 3), 0.); s.sign(s.side(0, 114), al='r', mat=DG)
def p409(s):
    F = s.side(0, 110); s.gab(0, 1.7, ov=.75, og=.8, tile=('roof_grey', 'none'), wall=(BE, 'bbeige'), fas=(WP, 'cream'), t=.4); D = s.door(); a, b = 3.9, F.L - .4; z = D.z + 2.55; F.awning(a, b, z, 1.7, .75); s.b.can = (1.72, round(z - .02, 3), 0.)
    F.text('교내서점', (3.8 + 15.2) / 2, D.z + 3.75, .95, (MP, 'blue'), .08, 'c', gap=.35); F.text('농협', 1.9, s.zt - 1.5, 1.35, (MP, 'green'), .08, vert=True); s.sign(s.side(0, 200), al='r', h=.6, mat=(MP, 'brown'))
def p410(s): F = s.side(0, 197); c = F.L / 2; F.box(c - 4.6, c + 3.6, 0, 1.7, F.gz(c, 1) + 3.55, F.gz(c, 1) + 3.8, (CG, 'grey'), skip='Y'); s.canopy(5., 1.7, t=.2, mat=(CG, 'grey')); F.text(s.b.name, c + .6, s.zt - 1.75, .62, (MP, 'blue'), .1, 'c'); s.signed = True
def p412(s):
    Rb, St, Ro, Fa = (RB, 'none'), (GW, 'sand'), (RT, 'gtile'), (MP, 'dgreen'); F = s.side(0, 110); W = s.b.wings; zt = s.zt; z0 = s.b.z0; kw = dict(tile=Ro, fas=Fa, t=.16, og=.35, ov=.45); w0 = W[0]
    s.gable(w0.o, w0.u, w0.v, w0.L, w0.W, zt, 2.7, wall=Rb, **kw); s.gab(1, 3.7, ext=(8.15, 0.), wall=Rb, **{**kw, 'og': .12}); s.gab(2, 3.1, ext=(0., 4.2), wall=Rb, **{**kw, 'og': .12})
    F.win(3.4, 7.1, zt - .55, zt + 1.75, tint=2, cols=5, rows=2, fc='white', sur=(*St, .38, .16), arch=.8); F.plate(Polygon([(-.5, zt - .3), (.6, zt - .3), (.6, zt + .8), (-.5, zt + .8)]), -.6, .35, St); F.plate(Polygon([(9.6, zt - .3), (10.6, zt - .3), (10.6, zt + .8), (9.6, zt + .8)]), -.6, .2, St)
    a, b, d = 10.7, 15.5, 1.1; P = F.rect(a, b, -3.7, d); g = s.gmin(P); zT = zt + 6.4; s.vol(P, g, zT, Rb, par=.5, cope=St); s.merlon(P.buffer(.02, join_style=2), zT, St); s.slab(P.buffer(.12, join_style=2), zT - .55, zT - .3, St, lit=F.lit); s.solid(P); c = (a + b) / 2
    F.win(c - .55, c + .55, z0 + 6.2, zT - 1.6, tint=2, cols=2, rows=9, fc='white', sur=(*St, .3, .10), d=d, arch=.3); F.win(c - .95, c + .95, z0 + 1.1, z0 + 3.2, tint=2, cols=4, rows=2, fc='white', sur=(*St, .22, .08), d=d); [F.box(a + .02 if q else b - .5, a + .5 if q else b - .02, d, d + .1, g + .1, zt + 1.8, St, skip='Y') for q in (0, 1)]
    G = Fr(s, F.p(b, d), -F.n, F.e, d + 3.7); G.win(1.6, 2.7, zt + 1.2, zT - 1.6, tint=2, cols=2, rows=5, fc='white', sur=(*St, .3, .10), arch=.3)
    D = s.door(); c = D.L / 2; z = D.z; h = 3.9; w_ = 2.05; D.portal(c - w_, c + w_, .95, z + h, St, w=.42, t=.75); D.plate(Polygon([(c - w_ - .15, z + h), (c + w_ + .15, z + h), (c, z + h + 1.6)]), 0., .85, Rb); q = lambda e, d_, t: (c + e * (w_ + .35) * (1 - t), d_, z + h - .1 + 1.95 * t)
    for e in (-1, 1): D.face([q(e, 0, 0), q(e, 1.15, 0), q(e, 1.15, 1), q(e, 0, 1)], St, (e * .6, 0, 1)); D.face([(u, d_, r - .12) for u, d_, r in (q(e, 0, 0), q(e, 1.15, 0), q(e, 1.15, 1), q(e, 0, 1))], St, (-e * .6, 0, -1)); D.face([(u, d_, r + dz) for (u, d_, r), dz in ((q(e, 1.15, 0), -.12), (q(e, 1.15, 1), -.12), (q(e, 1.15, 1), 0), (q(e, 1.15, 0), 0))], St, (0, 1, 0))
    s.b.can = (.95, round(z + h - .04, 3), 0.); s.sign(F, '박물관', 'l', .6, (MP, 'dgrey'), u=24., z=z0 + 4.0)
def p413(s):
    kw = dict(wall=(RB, 'none'), tile=(RT, 'gtile'), fas=(MP, 'dgreen'), t=.16, og=.25, ov=.45); s.gab(0, 2.6, **kw); s.gab(1, 2.3, ext=(0., 4.05), **kw); s.canopy(4.2, 1.1, t=.25, mat=(GW, 'sand')); s.sign(s.side(0, 107), '박물관', 'c', .5, (MP, 'dgrey'), z=s.k(0) + 3.3)
def p414(s):
    w = s.b.wings[0]; B_ = (WP, 'rbrown'); P = Polygon([w.p(*q) for q in ((32.6, 4.2), (41.4, 4.2), (41.4, 13.), (32.6, 13.))]); z = s.zt; c = np.array(P.centroid.coords[0]); s.vol(P, z, z + 2.7, W_); s.shed(P.buffer(.5, join_style=1), z + 2.6, B_, .5); s.drum(c, 3.3, z + 3.1, z + 4.7, W_, 20); s.shed(Point(c).buffer(3.95, 8), z + 4.6, B_, .5); s.dome(c, z + 5.1, 2.75, (PA, 'white'), 20, 6)
    for i in range(10): t = i * np.pi / 5; e = np.array([np.cos(t), np.sin(t)]); Fr(s, c + e * 3.31, np.array([-e[1], e[0]]), e, 1.).win(-.5, .5, z + 3.4, z + 4.3, 4, 2, 1, 'dgrey', (WP, 'white', .05, .03))
    F = s.side(0, 19); z = s.k(-1); F.box(31.2, 36.2, 0, 2.2, z + 3.05, z + 3.65, B_, skip='Y'); s.canopy(5.4, 2.2, t=.5, mat=B_); s.sign(F, al='l', h=.75, mat=(MP, 'white'))
def p415(s):
    F = s.side(0, 19); L = F.L; z = s.k(1); M_ = (WP, 'redp'); a, b = z + 3.2, z + 3.95; F.box(-.1, L + .1, 0, .75, a, b, M_, skip='Y'); F.box(-.1, .5, 0, .75, z + .35, a, M_, skip='YZ'); F.box(L - .75, L + .1, 0, .75, F.gz(L, .5) - .4, a, M_, skip='YZz'); s.solid(F.rect(L - .75, L + .1, 0, .75)); F.box(-.1, .5, 0, .75, z + .2, z + .35, M_, skip='Y')
    F.plate(shapely.geometry.box(4.2, s.zt - .1, L - 4.2, s.zt + 1.9), -.35, .12, (WD, 'rbrown2'), own=8); F.text('샛벌회관', L / 2, s.zt + .75, .8, (MP, 'dkbr'), .2, 'c', gap=.5)
    D = s.door(); c = D.L / 2; zt = D.z + 3.75; Y = (MP, 'yellow'); D.box(c - 3.1, c - 2.5, 0, 1.6, D.gz(c, 1) - .4, zt - .5, Y, skip='zZ'); D.box(c - 3.1, c + 4., 0, 1.6, zt - .5, zt, Y); s.solid(D.rect(c - 3.1, c - 2.5, 0, 1.6)); s.b.can = (1.6, round(zt - .04, 3), .4); s.signed = True
def p416(s): s.canopy(8., 3.2, t=.5, cols=2); s.sign(s.side(0, 194), al='l', mat=DG)
def p417(s): F = s.side(0, 194); z = s.k(s.b.wings[0].kt); F.box(-.5, F.L + .5, 0, 1.35, z - .3, z - .02, (WP, 'pbeige'), skip='Y'); s.canopy(12., 5., t=.8, mat=(CW, 'umber'), cols=3, cr=.28); s.sign(s.side(0, 194), al='r', mat=(MP, 'brown'))
def p418(s): F = s.door(); c = F.L / 2; z = F.z + 3.1; F.box(c - 2.9, c + 2.9, 0, 3.8, z, z + .8, (WP, 'pbeige'), skip='Y'); F.posts([(c - 2.3, 3.2), (c + 2.3, 3.2)], .42, z + .02, (WP, 'pbeige')); s.b.can = (3.8, round(z + .76, 3), 0.); s.sign(s.side(0, 195), al='r', mat=(MP, 'brown'))
def p419(s):
    Cr, Rd = (WP, 'cream'), (BR, 'redp'); w = s.b.wings[0]; s.hipw(0, 3.6, ov=1.7, t=.45, tile=(RT, 'gtile'), fas=Cr); F = s.side(0, 285); g = F.gz(2, 2); P = F.rect(-4.9, .2, -4.4, 1.6); s.vol(P, s.gmin(P), s.zt + 1.3, Rd); s.solid(P); s.hip(F.p(-4.9, -4.4), F.e, F.n, 5.1, 6., s.zt + 1.3, 1.9, ov=1.3, t=.35, tile=(RT, 'gtile'), fas=Cr)
    [F.win(u, u + .8, s.k(1) + 1., s.k(1) + 2.9, 4, 1, 2, 'brown', (*Cr, .12, .08), d=1.6, arch=.4) for u in (-3.9, -1.9)]
    D = s.door(); c = D.L / 2; z = D.z + 3.25; D.prism([(0, z), (3.6, z + .25), (3.9, z + .45), (3.9, z + .75), (0, z + .75)], c - 4.2, c + 4.2, Cr); s.b.can = (3.9, round(z + .71, 3), 0.)
    A = s.side(0, 195); z = s.k(1) - .1; A.prism([(0, z), (1.8, z + .1), (1.9, z + .5), (0, z + .5)], .8, 7.2, Cr); [A.box(q - .3, q + .3, 0, .35, A.gz(q, .5) - .4, s.zt, Cr, skip='YzZ') for q in (.3, 8.1)]; s.sign(F, al='r', h=.6, u=F.L - 1., z=s.k(1) - 1.0, mat=(MP, 'gold'))
def p420(s):
    F = s.side(1, 130); Be, Wh, Fi = (CW, 'umber'), W_, 'umber'; k2 = s.k(2); zT = s.zt + 1.3; P = F.rect(-1.2, 3.2, -6., 1.6); zc = s.zt + 3.1; s.vol(P, s.gmin(P), zc, Be, par=.3, cope=Be); s.solid(P); F.clock(1.0, zc - 1.7, .95, 1.6 + .22); F.box(2.55, 3.22, 1.6, 1.72, s.k(1), zc, Be, skip='Y')
    q = [(3.2, 0), (3.2, 5.5), (5.6, 8.), (17., 8.), (20.6, 4.4), (20.6, -2.)]; z0 = k2 - .1; F.cw(split(q, 1.75), z0, zT, tint=2, zs=((0, 1.05, 'sp'), (1.05, 2.75, 'v'), (2.75, 3.6, 'sp')), sp=Wh, fc=Fi, cap=.42, w=.28, hcap=.05, hfc='white', smooth=False); T_ = Polygon([F.p(*r) for r in [*q, (3.2, -2.)]]).buffer(0)
    s.slab(T_.buffer(.62, join_style=2), z0 - .55, z0, Wh, lit=F.lit); s.slab(T_.buffer(.62, join_style=2), zT - .05, zT + .85, Wh, lit=F.lit, top=s.rooftop(T_.buffer(.62), zT + .85))
    F.posts([(4.9, 5.4), (8.7, 7.2), (13.6, 7.2), (18.6, 5.)], .42, z0 - .5, Be); D = s.door(); a, b = 3.3, F.L - .2; z = D.z + 3.45; F.box(a, b, 0, .14, z, z + 1.25, (MP, 'yellow'), skip='Y'); F.text('Sae Byuk Beol Library', (a + b) / 2, z + .4, .5, (MP, 'dkbr'), .2, 'c'); s.b.can = (.16, round(z + .1, 3), 0.); F.text('420 새벽벌도서관', 11.3, zT + .08, .62, (MP, 'dkbr'), 8.7, 'c'); s.signed = True
def p421(s): s.up(0, 0, 7.9, 3.6); s.up(5, 0, 8.1, 3.6, .03); s.up(1, 50.5, 58.5, 3.4); s.up(6, 0, 21.9, 2.4); s.canopy(9., 3.4, t=.5, cols=3, cr=.22); s.sign(s.side(0, 136), al='l', mat=DG)
def p422(s): s.canopy(9., 3.2, t=.5, mat=(GD, 'grey'), cols=2, cr=.2); s.sign(s.side(0, 188), al='r', mat=DG)
def nocan(s): F = s.door(); s.b.can = (.12, round(F.top, 3), 0.); return F                                    # 처마 없는 문: 이름판은 문 위 벽에
def rrect(a, b, c, d, r): return shapely.geometry.box(a + r, c + r, b - r, d - r).buffer(r, 5)                 # 모서리 둥근 네모
def tang(s, c, r, az, w=2.): n = np.array([np.sin(np.radians(az)), np.cos(np.radians(az))]); e = np.array([-n[1], n[0]]); return Fr(s, np.asarray(c) + n * r - e * w / 2, e, n, w)      # 둥근 벽에 닿는 면
def p501(s):
    D = s.door(); c = D.L / 2; z = D.top; D.box(c - 7.5, c + 7.5, 0, 2.6, z, z + .55, (PD, 'dgrey'), skip='Y'); D.posts([(c - 6.6, 2.1), (c + 6.6, 2.1)], .22, z + .02, (MP, 'dgrey')); s.b.can = (2.6, round(z + .51, 3), 0.); F = s.side(0, 107); z = s.k(3); L = F.L
    F.box(-.02, L + .02, 0, .10, z - .12, z + .14, (GW, 'none'), skip='Y'); u = 41.8; F.box(u, u + .5, 0, .35, z, s.zt + s.PAR, (PA, 'white'), skip='Yz'); F.box(36.2, 36.7, 0, .35, z, s.zt + s.PAR, (PA, 'white'), skip='Yz'); s.sign(F, al='r', h=.95, mat=(MP, 'dgrey'))
def p503_9504(s):
    D = s.door(); c = D.L / 2; z = D.z; M_ = (PD, 'dsteel'); D.portal(c - 3.4, c + 3.4, 2.2, z + 5.3, M_, w=.5, t=.9); D.box(c - 2.9, c + 2.9, 0, 1.5, z + 3.55, z + 3.75, (MP, 'silver'), skip='Y'); s.b.can = (2.22, round(z + 4.45, 3), 0.); s.sign(s.side(0, 16), '503 약학관', 'c', .75, DG)
def p503_9503(s): s.canopy(5.4, 2.2, t=.35, mat=(PA, 'mgrey')); F = s.side(0, 286); F.box(F.L - 7.6, F.L - 5.9, 0, .55, s.k(8) + 1.5, s.zt + s.PAR + .3, (PA, 'white'), skip='Y'); s.sign(s.side(0, 16), '약학관', 'r', 1.2, (MP, 'navy'))
def p506(s):
    St = (GW, 'white'); F = s.side(1, 106); G = s.side(1, 196); h = s.H / 3.6; a, b = s.k(1) - .72, s.k(2) + .5; z0, z1 = s.k(1) + .7 * h, s.k(1) + 2.95 * h; o = 1.35; t = .32; bk = -11.6; P = rrect(-o, 26.6, a, b, .85); F.plate(P.difference(rrect(2.4, 24.2, z0, z1, .5)), o - t, o, St, own=8)
    f = s.patch(G.p(G.L + bk, o), G.p(G.L + o, o), a, b); c = np.array(P.exterior.coords)
    for (u0, q0), (u1, q1) in zip(c[:-1], c[1:]):                                                              # 앞틀에서 벽까지, 모퉁이를 돌아서는 남쪽 벽을 따라
        if abs(u1 - u0) < .02 and u0 < 0: continue
        l = np.hypot(u1 - u0, q1 - q0); no = (q1 - q0, 0, -(u1 - u0))
        for lo, hi, dd in ((-o, 0., bk), (0., 99., 0.)):
            x0, x1 = max(min(u0, u1), lo), min(max(u0, u1), hi)
            if x1 - x0 < .01 and not (abs(u1 - u0) < .02 and lo <= u0 < hi): continue
            v = lambda x: q0 if abs(u1 - u0) < .02 else q0 + (q1 - q0) * (x - u0) / (u1 - u0)
            e = [(u0, q0), (u1, q1)] if abs(u1 - u0) < .02 else [(x0, v(x0)), (x1, v(x1))]; F.face([(e[0][0], o - t, e[0][1]), (e[1][0], o - t, e[1][1]), (e[1][0], dd, e[1][1]), (e[0][0], dd, e[0][1])], St, no, np.array([(0, 0), (0, l), (o - t - dd, l), (o - t - dd, 0)]) / SZ[GW], f if u0 < .1 else None)
    q = P.intersection(shapely.geometry.box(-9, a - 1, 0, b + 1)); F.plate(q, bk - .01, bk, St, lit=f); H_ = shapely.geometry.box(G.L + bk, a + .85, G.L + o - t, b - .85); G.plate(H_.difference(rrect(G.L - 8.4, G.L - 4.6, z0 + .1, z1 - .1, .25)), o - t, o, St, lit=f)
    s.b.can = (o + .12, round(a + .2, 3), 0.); s.sign(s.side(0, 106), al='r', mat=(MP, 'white'))
def p507(s):
    D = s.door(); F = s.side(0, 106); c = float((D.p(D.L / 2) - F.a) @ F.e); d = 3.7; z = D.z; zc = z + 4.75; ze = zc + 1.25; Wt = (WP, 'white'); B_ = (CW, 'offwhite')
    for e in (-4.05, -2.95, 2.95, 4.05): F.posts([(c + e, d - .5)], .34, zc - .18, Wt, sq=False); F.box(c + e - .46, c + e + .46, d - .96, d - .04, zc - .2, zc, Wt); F.box(c + e - .46, c + e + .46, d - .96, d - .04, F.gz(c + e, d) - .4, z + .18, Wt, skip='z')
    F.box(c - 4.75, c + 4.75, 0, d, zc, ze, Wt, skip='Y'); F.box(c - 4.95, c + 4.95, 0, d + .2, ze - .22, ze, Wt, skip='Y'); s.gable(F.p(c - 4.75, -1.2), F.n, F.e, d + 1.2, 9.5, ze - .02, 2.05, ov=.45, og=.22, tile=(PA, 'white'), wall=B_, fas=Wt, t=.24, ends=(0, 1))
    F.plate(Point(c, ze + .82).buffer(.62, 10), d, d + .09, (MP, 'silver'), lit=F.lit); F.gpoly(Point(c, ze + .82).buffer(.5, 10), d + .10, 5, .52, .52, 'white', u0=c, z0=ze + .82); F.text('인덕관', c, zc + .34, .5, (MP, 'mgrey'), d + .03, 'c', gap=.35); s.b.can = (d + .12, round(zc + .28, 3), 0.)
    a, b, q = -1.6, c - 4.85, 3.1; y = z + 2.75; F.box(a, b, 0, q, y, y + .8, Wt, skip='Y'); n = 5; F.posts([(a + .3 + (b - a - .6) * i / (n - 1), q - .3) for i in range(n)], .085, y + .02, Wt); F.text('507 인덕관', b - .75, y + .16, .5, (MP, 'dgrey'), q + .03, 'r'); F.plate(Point(b - .35, y + .41).buffer(.24, 8), q, q + .04, (MP, 'navy'), back=False); s.signed = True
def p508(s):
    D = s.door(); c = D.L / 2; z = D.top; K_ = (PD, 'black'); D.box(c - 6., c + 6., 0, 6.2, z, z + .85, K_, skip='Y'); D.posts([(c - 5.1, 5.4), (c + 5.1, 5.4)], .32, z + .02, K_); s.b.can = (6.2, round(z + .81, 3), 0.); F = s.side(0, 109); a, b = 12.7, 25.7; St = (GW, 'none')
    z0, z1 = s.k(2) - .35, s.k(3) - .5; F.prism([(0, z0), (1.0, z0), (2.4, z1), (2.4, z1 + 1.05), (0, z1 + 1.05)], a, b, St); F.face([(a + .35, 1.04, z0 + .12), (b - .35, 1.04, z0 + .12), (b - .35, 2.42, z1 - .05), (a + .35, 2.42, z1 - .05)], (1., 20 / 255., 0, 0), (0, 1, -.3), [(0, 0), (3, 0), (3, 1), (0, 1)])
    for u in np.arange(a + .35, b, 1.52): F.face([(u - .04, 1.10, z0 + .12), (u + .04, 1.10, z0 + .12), (u + .04, 2.47, z1 - .05), (u - .04, 2.47, z1 - .05)], (MP, 'dgrey'), (0, 1, -.3))
    F.box(25.05, 25.7, 0, 2.3, s.k(3) + .6, s.k(9) + 1.2, St, skip='Y'); zt = s.zt + s.PAR; M_ = (PD, 'mgrey'); T_ = (MP, 'dsteel')
    for G, u0, u1 in ((s.side(0, 199), -24.8, 13.), (s.side(0, 19), 0., 37.8)):                                # 남북 끝의 기운 지붕 날개
        G.prism([(-4.4, zt + 3.1), (3.1, zt + .3), (3.1, zt + .52), (-4.4, zt + 3.32)], u0 - .2, u1 + .2, M_)
        for u in np.linspace(u0 + .6, u1 - .6, 9): G.box(u - .09, u + .09, -4.2, -4.02, s.zt, zt + 3.0, T_, skip='zZ'); G.box(u - .09, u + .09, -1.2, -1.02, s.zt, zt + 1.9, T_, skip='zZ'); G.prism([(-4.4, zt + 2.86), (3.0, zt + .1), (3.0, zt + .32), (-4.4, zt + 3.08)], u - .06, u + .06, T_)
    s.sign(F, '산학협동관', 'r', 1.5, (MP, 'navy'), u=F.L - 5., z=zt + .1, d=-.1)
def p509(s):
    R_ = (RB, 'ochst'); Cu = (MP, 'rust'); E = s.side(1, 99); r = E.L / 2; c = E.p(r); zt = s.zt + s.PAR; P = Polygon([E.p(0), *[tang(s, c, r, a, 0.).a for a in np.linspace(189, 9, 15)], E.p(E.L)]).buffer(0); g = s.gmin(P); s.drum(c, r, g, zt, R_, 14, a0=9, a1=189); s.slab(P.buffer(.12), zt - .04, zt + .12, Cu, lit=E.lit, top=s.rooftop(P, zt)); s.solid(P)
    for a in (44, 99, 154): T_ = tang(s, c, r * np.cos(np.pi / 28) + .02, a, 2.); T_.win(.45, 1.55, s.k(1) + .95, s.k(1) + 3.2, 2, 2, 4, 'brown', (RB, 'ochst', .10, .05), arch=.5); T_.win(.4, 1.6, s.k(0) + .85, s.k(0) + 3.0, 4, 2, 2, 'brown', (WD, 'walnut', .08, .05))
    for wi, az, a, b in ((1, 9, 0, 99), (1, 189, 0, 99), (0, 189, 0, 99), (0, 279, 0, 99), (0, 9, 0, 99), (0, 99, 0, 12.)): F = s.side(wi, az); b = min(b, F.L); F.box(a - .05, b + .05, 0, .16, zt - .04, zt + .12, Cu, skip='Y'); [F.box(u - .06, u + .06, .02, .14, F.gz(u, .3) - .1, zt, (MP, 'navy' if u < 4 else 'dkbr'), skip='YzZ') for u in (.25, b - .25)]
    nocan(s); s.signed = True
def p510(s):
    St, Gr, Bn = (CW, 'offwhite'), (GW, 'none'), (MP, 'dbrown'); F = s.side(0, 104); L = F.L; zt = s.zt; k3 = s.k(3); D = s.door(); c = float((D.p(D.L / 2) - F.a) @ F.e); h = s.H / 3.6; box = shapely.geometry.box; zp = k3 - .55; o = 1.4; top = zt + s.PAR; g = lambda u: min(F.gz(u, .5), F.gz(u, 3.6)) - .5; w = 3.35
    A_ = box(7.1, zp, L + .25, zt + .6); H_ = [box(8.3, k3 + 1.42 * h, c - 7.6, k3 + 2.55 * h), box(c + 7.6, k3 + 1.42 * h, L - 1.3, k3 + 2.55 * h), box(c - 6.4, k3 + 1.42 * h, c - 5.3, k3 + 2.4 * h), box(c + 5.3, k3 + 1.42 * h, c + 6.4, k3 + 2.4 * h), box(c - w, zp - 1, c + w, zt + 2)]; [F.plate(q, o - .3, o, St, own=8) for q in polys(A_.difference(unary_union(H_)))]
    for a, b in ((7.1, c - w), (c + w, L + .25)): F.box(a, b, 0, o - .3, zp, zp + .25, St, skip='Y'); F.box(a if a < 10 else a + .9, b if a > 10 else b - .9, 0, 2.0, zt + .55, top + .02, W_, skip='Y')
    F.box(L, L + .25, 0, o - .3, zp, zt + .6, St, skip='Y')
    for e in (5.35, 9.75, 14.15, 18.55, 22.3):                                                                 # 기운 돌기둥
        for u in (c - e, c + e):
            if 7.6 < u < L - .3: F.prism([(0, g(u)), (3.7, g(u)), (o, zp + .02), (0, zp + .02)], u - .45, u + .45, Gr); s.solid(F.rect(u - .45, u + .45, 0, 3.1))
    for a, b in ((c - w - .95, c - w), (c + w, c + w + .95)): F.box(a, b, 0, 2.7, g(a), top + .75, Gr, skip='zY'); s.solid(F.rect(a, b, 0, 2.7))
    F.box(c - w, c + w, 0, 2.7, zt - .1, top + .75, Gr, skip='YxX'); F.box(c - w, c + w, .02, 2.66, zt - .22, zt - .1, Bn, skip='YZ'); [F.box(c + q - .16, c + q + .16, .4, .9, g(c), zt - .2, St, skip='zZ') for q in (-w + .35, w - .35)]
    for u, tx, mt in ((c - w - .48, '중앙도서관', (WD, 'tan')), (c + w + .48, '제1도서관', (WD, 'tan'))): F.box(u - .27, u + .27, 2.7, 2.76, D.z + 1.5, D.z + 4.5, mt, skip='Y'); F.text(tx, u, D.z + 4.32, .4, (MP, 'black'), 2.775, vert=True)
    P = F.rect(-.3, 6.7, -.2, 2.5); zT = top + 1.9; s.vol(P, s.gmin(P), zT, Gr, par=.3); s.solid(P); F.clock(3.2, zT - 1.95, 1.25, 2.5 + .2); F.box(2.35, 4.05, 2.5, 2.53, F.gz(3, 3) + .5, zT - 4.2, (MP, 'black'), skip='Y'); [F.box(q - .12, q + .12, 2.5, 2.72, F.gz(3, 3) - .4, zT - 4.0, Gr, skip='Yz') for q in (2.25, 4.15)]; F.box(2.13, 4.27, 2.5, 2.72, zT - 4.2, zT - 3.95, Gr, skip='Y')
    nocan(s); s.sign(F, al='r', h=.75, mat=DG, z=zt + .95, d=2.05)
def p511(s):
    Me = (PA, 'white'); S_ = s.side(0, 195); E = s.side(0, 105); W_e = s.side(0, 285); L, W = S_.L, E.L; zt = s.zt + s.PAR; top = zt + 3.3; low = zt + .6; t = .55; P = S_.rect(-.3, L + 1.4, 0, 3.); g = s.gmin(P); b = 2.7
    S_.prism([(b, g), (.3, top), (-W - .6, low), (-W - .6, low - t), (-.3, top - t - .1), (b - .6, g)], -.3, L + 1.4, Me); s.solid(Polygon([S_.p(-.3, 0), S_.p(L + 1.4, 0), S_.p(L + 1.4, b), S_.p(-.3, b)])); q = lambda z: (top - t - .1 - z) / (top - t - .1 - g) * (b - .3) - .3
    E.gpoly([(-.3, zt - .3), (W + .1, zt - .3), (W + .1, low - t + .02), (-.3, top - t - .1)], .03, 2, 1.4, 9., 'frame', own=8); E.gpoly([(-q(g) - .05, g), (0., g), (0., zt), (-q(zt) - .02, zt)], .02, 4, 9., 1.6, 'dgrey', u0=-9., z0=s.b.z0, own=8)
    W_e.plate(Polygon([(-.1, zt - .3), (W + .3, zt - .3), (W + .3, top - t - .1), (-.1, low - t + .02)]), .0, .05, Me, own=8); W_e.plate(Polygon([(W, g), (W + q(g) + .05, g), (W + q(zt), zt), (W, zt)]), .0, .05, Me, own=8); N = s.side(0, 15); N.box(-.1, N.L + .1, -.1, .05, zt - .3, low - t + .1, Me)
    D = s.door(); c = D.L / 2; z = D.top; a, e, d = c - 4.2, c + 4.2, 3.6; G = Fr(s, D.p(0, 0), -D.n, D.e, 1.); G.prism([(a, z + .02), (e, z + .75), (e, z + 1.1), (a, z + .37)], -d, 0, (MP, 'white')); s.b.can = (d, round(z + .7, 3), 0.)
    for u, h in ((a + .5, .05), (e - .5, .70)):
        g_ = D.gz(u, 2.) - .3; H = Fr(s, D.p(u, d - .4), -D.n, D.e, 1.) if u > c else Fr(s, D.p(u, .05), D.n, -D.e, 1.); H.gpoly([(0, g_), (d - .45, g_), (d - .45, z + h), (0, z + h)], .0, 1, 1.05, 1.5, 'silver', z0=D.z, lit=D.lit); H2 = Fr(s, D.p(u, .05), D.n, -D.e, 1.) if u > c else Fr(s, D.p(u, d - .4), -D.n, D.e, 1.); H2.gpoly([(0, g_), (d - .45, g_), (d - .45, z + h), (0, z + h)], .0, 1, 1.05, 1.5, 'silver', z0=D.z, lit=D.lit); s.b.sol.append([round(float(v), 3) for v in (*D.p(u, .05), *D.p(u, d - .4))])
    s.sign(E, al='l', h=.6, u=1.1, mat=DG, z=s.b.z0 + 3.5)
def p513(s): s.b.can = (.1, round(s.door().top, 3), 0.); s.sign(s.best(), al='c', h=.6, mat=(MP, 'yellow'), z=s.k(1) + .30)
def p514_1996(s): s.canopy(8., 3.4, t=.5, cols=2); s.sign(s.side(0, 139), al='l', mat=(MP, 'blue3')); worldwall(s)
def p514_1995(s): s.canopy(6., 2.6, t=.4, mat=(WP, 'redst')); s.sign(s.side(0, 141), al='l', mat=(MP, 'white'))
def p515(s):
    F = s.side(1, 194); a, b = -.3, 16.2; zt = s.zt; zb = s.k(1) + .5; d = 4.4; F.box(a, b, 0, d, zb, zb + 1.0, W_, skip='Y'); F.box(a, b, d - .25, d, zb + 1.0, zb + 1.5, W_, skip='z'); F.posts([(1.1, 3.6), (5.4, 3.6), (9.7, 3.6), (14., 3.6)], .46, zb + .02, W_, sq=False)
    P = F.rect(1.2, 13.6, -13., -.7); s.vol(P, zt, zt + 3.3, W_, par=0.); G = Fr(s, F.p(0, -.7), F.e, F.n, F.L); G.win(2.2, 12.6, zt + 1.2, zt + 2.8, 2, 7, 1, 'white', (WP, 'white', .10, .06)); X = Fr(s, F.p(0, 0), -F.n, F.e, 1.); X.prism([(-1.6, zt + 3.0), (17.4, zt + 4.9), (17.4, zt + 5.25), (-1.6, zt + 3.35)], -5.6, 14.4, W_)
    [F.box(u - .14, u + .14, 3.5, 3.78, zb + 1.0, z, W_, skip='zZ') for u, z in ((1.4, zt + 3.3), (15.6, zt + 4.7))]; s.canopy(7., 3., t=.5, cols=2); s.sign(s.side(0, 284), al='c', mat=DG); s.sign(F, '515 정보화본부', 'l', .6, DG, u=.8, z=zb + .55, d=d + .03)
def p516(s):
    St = (GW, 'lgrey'); D = s.door(); c = D.L / 2; z = D.top + .1; D.box(c - 7.2, c + 7.2, 0, 5.2, z, z + 1.15, St, skip='Y'); D.posts([(c - 6.4, 4.5), (c - 2.6, 4.5), (c + 6.4, 4.5)], .42, z + .02, St); s.b.can = (5.2, round(z + 1.11, 3), 0.); F = s.side(0, 104); k0 = s.k(1) - .55
    for wi, az in ((0, 104), (0, 194), (0, 14)): A = s.side(wi, az); A.box(-.0, A.L, 0, .30, k0, k0 + .55, St, skip='Y')
    for A, u0, u1, ks in ((F, 6.6, 12.1, (4, 5, 6)), (s.side(0, 194), 8.2, 12.9, (4, 5, 6, 7, 8))):                # 창 사이 발코니
        for k in ks: q = s.k(k); A.box(u0, u1, 0, .95, q - .28, q, St); A.box(u0, u1, .83, .95, q, q + 1.0, St, skip='z')
    s.sign(F, '516 국제관', 'r', .95, DG)
_LAND = []
def land():
    """육지 윤곽(Natural Earth, 퍼블릭 도메인): 경위도 다각형들"""
    if not _LAND: _LAND.extend(shapely.geometry.shape(g) for g in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'land.json')))['geometries'])
    return _LAND
def worldwall(s):
    """경영관 광장의 세계지도 노출콘크리트 벽(광장 쪽으로 오목한 활 모양)"""
    p0, p1 = np.array([-10.2, 323.4]), np.array([6.0, 306.6]); n_ = 12; L = np.hypot(*(p1 - p0)); e = (p1 - p0) / L; nn = np.array([e[1], -e[0]]); sag = 1.7; R = (L * L / 4 + sag * sag) / (2 * sag); x = np.linspace(0, L, n_ + 1); dq = np.sqrt(R * R - (x - L / 2) ** 2) - (R - sag); pts = [p0 + e * a - nn * b for a, b in zip(x, dq)]; us = np.r_[0, np.cumsum([np.hypot(*(b - a)) for a, b in zip(pts[:-1], pts[1:])])]; U = us[-1]
    C_ = (CW, 'warm'); g0, g1 = s.gz(pts[0]), s.gz(pts[-1]); top = lambda u: g0 + 2.95 + (g1 + 2.0 - g0 - 2.95) * u / U; gl = lambda u: g0 + (g1 - g0) * u / U; th = .34; sx = 4.5 / 208; M = []
    for q in land():
        a, b, c, d = q.bounds
        if d < -58: continue
        if q.centroid.x < -30 and a > -170: M.append(shapely.affinity.affine_transform(q, [.0135, 0, 0, .0114, U - .85 + 12 * .0135, .30 + 56 * .0114]))
        elif c > -20: M.append(shapely.affinity.affine_transform(q, [sx, 0, 0, .0182, 1.0 + 18 * sx, .42 + 47 * .0182]))
    M = unary_union([q.buffer(0) for q in M]); tx = 'SCHOOL OF BUSINESS'; h = .62; G = [glyph(ch) for ch in tx]; w = sum(q[2] + .07 for q in G) * h; x0 = U * .40; pos = []
    for ch, q in zip(tx, G): pos.append((ch, x0, q[2] * h)); x0 += (q[2] + .07) * h
    for i in range(n_):
        a, b = pts[i], pts[i + 1]; l = us[i + 1] - us[i]; ei = (b - a) / l; ni = np.array([ei[1], -ei[0]]); F = Fr(s, a, ei, ni, l); za, zb = top(us[i]), top(us[i + 1]); g = min(s.gz(a), s.gz(b)) - .5; f = s.wall(a, b, g, za, C_, 16, us[i], z2=zb); F._l = f; r = s.wall(b - ni * th, a - ni * th, g, zb, C_, 8, 0., z2=za); F.face([(0, 0, za), (l, 0, zb), (l, -th, zb), (0, -th, za)], C_, (0, 0, 1), np.array([(0, 0), (l, 0), (l, th), (0, th)]) / SZ[CW], f)
        if i in (0, n_ - 1): u = 0. if i == 0 else l; z = za if i == 0 else zb; F.face([(u, 0, g), (u, -th, g), (u, -th, z), (u, 0, z)], C_, (-1 if i == 0 else 1, 0, 0), np.array([(0, g), (th, g), (th, z), (0, z)]) / SZ[CW], f)
        cut = shapely.geometry.box(us[i], -1, us[i + 1], 9); gm = gl((us[i] + us[i + 1]) / 2)
        for q in polys(M.intersection(cut)):
            if q.area > .002: F.plate(shapely.affinity.translate(q, -us[i], gm), .0, .045, (WP, 'white'), back=False, lit=f)
        for ch, xx, ww in pos:
            if ch != ' ' and us[i] <= xx + ww / 2 < us[i + 1]: zc = top(xx + ww / 2); F.text(ch, xx - us[i], zc + .02, h, W_, -th / 2 + .04, 'l', lit=f); B = Fr(s, F.p(xx - us[i] + ww, -th / 2 - .04), -ei, -ni, 1.); V, I, _ = glyph(ch); v = V * h; k = len(s.st.P); s.st.add(np.array([[*B.p(ww - p, 0.), zc + .02 + t] for p, t in v]), np.r_[-ni, 0], v / 3, I[:, ::-1], m(*W_)); s.uv2(k, r)
    s.b.sol += [[round(float(v), 3) for v in (*(a - o * nn * th), *(b - o * nn * th))] for a, b in zip(pts[:-1], pts[1:]) for o in (0, 1)]
def clear(s, F, d=1.5):
    """벽면 F 앞 d m 가 다른 날개에 막히지 않은 구간들 [(u0, u1), ...]"""
    U = unary_union([w.poly for i, w in enumerate(s.b.wings) if i != F.wi]); r = LineString([F.p(0, d), F.p(F.L, d)]).difference(U); q = lambda c: float((np.asarray(c)[:2] - F.a) @ F.e); return sorted((q(g.coords[0]), q(g.coords[-1])) for g in getattr(r, 'geoms', [r]) if g.length > .5)
def smooth(P, st, n=3):
    """꺾은선의 모를 깎아(채이킨) st m 간격으로 다시 나눈다"""
    P = [np.asarray(p, float) for p in P]
    for _ in range(n): P = [P[0], *[q for a, b in zip(P[:-1], P[1:]) for q in (a * .75 + b * .25, a * .25 + b * .75)], P[-1]]
    l = LineString(P); k = max(2, int(round(l.length / st))); return [np.array(l.interpolate(i / k, normalized=True).coords[0]) for i in range(k + 1)]
def offs(P, d):
    """꺾은선을 오른쪽(바깥)으로 d m 옮긴 점들"""
    P = np.asarray(P, float); e = np.gradient(P, axis=0); e /= np.hypot(*e.T)[:, None]; return list(P + np.c_[e[:, 1], -e[:, 0]] * d)
def turned(s, F, u): return Fr(s, F.p(u, 0), -F.n, F.e, 1.)                                                    # d 가 벽을 따라가는 틀: 벽 방향으로 기운 지붕에 쓴다
def p601(s): w = s.b.wings[2]; s.up(2, w.L - 6.2, w.L, 2.7, mat=(WP, 'redst')); s.canopy(6., 2.6, t=.4, cols=2); s.sign(s.side(4, 195), al='l', h=.8, mat=W_)
def p602(s):
    s.canopy(9.4, 3.2, 'glass', SV, cols=3, off=2.3); k3 = s.k(3); Dk = (PD, 'navy2')
    for wi, az in ((4, 177), (4, 87), (4, 357), (1, 177)): F = s.side(wi, az); F.box(-.18, F.L + .18, 0, .18, k3 - .16, k3 + .10, Dk, skip='Y')
    s.sign(s.side(1, 177), al='r', h=.66, u=s.side(1, 177).L - .5, mat=W_, z=k3 + 2.55, d=.05)
def p603(s): s.canopy(5.4, 2.2, t=.35); s.sign(s.side(0, 177), al='r', h=.8, mat=DG)
def p605(s): s.canopy(6., 2.4, t=.35); s.sign(s.side(0, 104), al='l', h=1.0, mat=DG)
def p606(s):
    D = s.door(); F = s.side(1, 194); c = float((D.p(D.L / 2) - F.a) @ F.e); h = D.L / 2; z = D.z; z1 = s.k(1) + 1.15; zt = z1 + 1.75; Wl, Br = (WP, 'lgrey'), (WD, 'umber'); a, b = c - 7.4, min(c + 2.7, F.L + .25); d = 1.25
    F.gpoly([(a + .5, z + .1), (c - h + .12, z + .1), (c - h + .12, z1), (a + .5, z1)], .05, 5, 1.15, 1.2, 'dgrey', z0=z, own=8); F.gpoly([(c - h + .12, D.top + .1), (b - .4, D.top + .1), (b - .4, z1), (c - h + .12, z1)], .05, 5, 1.15, 1.2, 'dgrey', z0=z, own=8)
    for u0, u1 in ((a, a + .5), (b - .4, b)): F.box(u0, u1, 0, d, min(F.gz(u0, 0), F.gz(u1, d)) - .5, z1, Wl, skip='YzZ'); s.solid(F.rect(u0, u1, 0, d))
    F.box(a - .15, b + .1, 0, d + .1, z1, zt, Br, skip='Y'); F.box(c - 2.5, min(c + 2.5, b - .4), 0, 1.0, D.top - .04, D.top + .12, DG, skip='Y'); F.text('화학관', (a + b) / 2, z1 + .42, .92, (MP, 'cream'), d + .13, 'c', gap=.55); s.b.can = (d + .1, round(z1 + .1, 3), 0.); s.sign(s.side(2, 104), al='l', h=.85, mat=DG)
def p607(s):
    T_ = s.side(0, 104); zt = s.zt; top = zt + s.PAR; z0 = s.k(2) - .05; sp = (MP, 'bteal'); Wp = (PA, 'white'); zs = ((0, .9, 'sp'), (.9, 2.7, 'v'), (2.7, 3.6, 'sp'))
    for a, b in ((.9, 24.4), (30.6, 55.2)):                                                                    # 배부른 두 유리면
        q = arc(T_, a, b, 1.7, 7, .45); T_.cw(q, z0, top, tint=1, zs=zs, sp=sp, fc='white', cap=.05, hcap=.09, nv=2); P = Polygon([T_.p(*v) for v in q] + [T_.p(b, 0), T_.p(a, 0)]); f = s.rooftop(P, top + .12); s.slab(P, top, top + .12, Wp, lit=T_.lit, top=f); s.slab(P, z0 - .35, z0, Wp, lit=T_.lit, top=f)
        for u in (a, b): T_.box(u - .25, u + .25, 0, .55, z0 - .35, top + .5, Wp, skip='Y')
    s.up(0, 24.6, 30.4, 2.6, mat=(GW, 'white'), par=.3)
    for wi in (3, 4): E = s.side(wi, 104); E.box(-.06, E.L + .06, 0, .16, s.k(0) - .30, s.k(0) + .04, W_, skip='Y')
    s.canopy(5., 2.2, t=.3, mat=(GW, 'white')); s.sign(s.side(3, 104), al='r', h=.8, mat=W_)
def p608(s):
    F = s.side(0, 137); a, b = .5, F.L - 4.6; A_ = arc(F, a, b, 2.5, 12, .4); zt = s.zt; top = zt + s.PAR; k = s.k; P = Polygon([F.p(*q) for q in A_] + [F.p(b, 0), F.p(a, 0)]); dep = lambda u: float(np.interp(u, [q[0] for q in A_], [q[1] for q in A_])); Sl = (PA, 'bsteel'); us = np.linspace(a + .16, b - .16, 10)
    for z, h in ((k(2) - .5, .85), (k(1) - .5, .72), (k(0) - .5, .72)): s.slab(P, z, z + h, W_, lit=F.lit, top=s.rooftop(P, z + h))
    F.cw(A_, zt - 1.25, top + .3, tint=4, zs=((0, 3.6, 'sp'),), sp=Sl, fc='silver', cap=.04, hcap=.04, nv=3); s.slab(P, zt - 1.35, zt - 1.25, W_, lit=F.lit, top=F.lit); s.slab(P, top + .22, top + .34, Sl, lit=F.lit, top=s.rooftop(P, top + .3))
    for u in us: F.box(u - .15, u + .15, 0, dep(u) + .14, k(2) + .35, zt - 1.25, W_, skip='YzZ')
    for q in (1, 0):
        [F.box(u - .12, u + .12, 0, dep(u) - .22, k(q) + .22, k(q + 1) - .5, W_, skip='YzZ') for u in us]; F.cw([(u, d - .08) for u, d in A_], k(q) + .22, k(q) + 1.1, tint=3, zs=((0, 3.6, 'v'),), fc='silver', cap=0, hcap=.05)
    F.posts([(u, dep(u) - .45) for u in (3., 9.5, 15.5, 27., 33.)], .27, k(0) - .48, W_, sq=False); s.solid(Polygon([F.p(*q) for q in A_ if q[0] < 9.] + [F.p(8.8, 0), F.p(a, 0)]))
    g = min(F.gz(b, .5), F.gz(F.L, .5)) - .5; F.gpoly([(b + .1, g), (b + 2.3, g), (b + 2.3, top), (b + .1, top)], .5, 4, 1.1, 1.3, 'silver', z0=s.b.z0, own=8); F.box(b + .02, b + .1, 0, .56, g, top + .1, SV, skip='Yz'); F.box(b + 2.3, F.L + .06, 0, .56, g, top + .1, (PA, 'white'), skip='Yz')
    s.canopy(6.4, 2.6, t=.4, cols=2); s.sign(s.side(1, 137), al='c', h=.66, mat=DG)
def p609(s):
    F = s.side(0, 137); a, b = max(clear(s, F, 1.), key=lambda r: r[1] - r[0]); zt = s.zt; k3 = s.k(s.b.wings[0].kt); d = 1.75; F.box(a, b, 0, d, zt - .42, zt + s.PAR + .04, W_, skip='YxX'); F.box(a, b, 0, d - .16, k3 - .34, k3 - .02, W_, skip='YxX'); F.box(a, b, d - .16, d, k3 - .34, k3 + 1.02, W_, skip='xX')
    n = max(2, int(round((b - a) / 8.))); [F.box(u - .13, u + .13, 0, d - .02, k3 - .02, zt - .42, W_, skip='YzZ') for u in a + (b - a) * np.arange(1, n) / n]; s.canopy(9., 3.4, t=.5, cols=2); s.sign(F, al='r', h=.95, mat=DG, u=b - 1.6, z=zt - .06, d=d + .04)
def p701(s):
    c = np.array(s.b.wings[8].poly.centroid.coords[0]); zt = s.zt + s.PAR; Br = (BR, 'redp'); s.drum(c, 3.3, s.zt, zt + 1.5, Br, 18); s.cap(c, 3.42, zt + 1.5, (CW, 'offwhite')); s.dome(c, zt + 1.5, 3.15, W_, 24, 7, 1.02)
    for i in range(12):                                                                                        # 돔의 살
        a = i * np.pi / 6; q = [np.array([c[0] + 3.19 * np.cos(e) * np.cos(a), c[1] + 3.19 * np.cos(e) * np.sin(a), zt + 1.5 + 3.24 * np.sin(e)]) for e in np.linspace(0, 1.5, 6)]; k = len(s.st.P); [s.st.cyl(u, v, .05, m(MP, 'silver'), 4, caps=False) for u, v in zip(q[:-1], q[1:])]; s.uv2(k, s.rooftop(Point(c).buffer(.5), zt + 4, .5) if i == 0 else s._dl) if i else s.uv2(k, setattr(s, '_dl', s.rooftop(Point(c).buffer(3.), zt + 4., .6)) or s._dl)
    F = s.side(2, 128); r = 3.3; cc = F.p(9.2, 1.0); g = s.gmin(Point(cc).buffer(r)); T1 = zt + 4.2; s.tube(cc, r, g, T1, W_, n=24, cell=8); T_ = tang(s, cc, r * np.cos(np.pi / 24) + .015, 112, 1.9); z0 = s.b.z0; T_.gpoly([(0, z0 + .4), (1.9, z0 + .4), (1.9, zt + 2.9), (0, zt + 2.9)], .03, 1, .95, 1.24, 'white', z0=z0 + .4, own=8)
    s.canopy(5.3, 2.4, t=.85, off=.75); s.sign(s.side(5, 90), al='c', h=.62, mat=W_)
def p702(s):
    for wi, h in ((0, 1.7), (1, 1.4), (2, .9), (3, .75)): s.gab(wi, h, ov=.35, og=.25, tile=(CG, 'white' if wi in (0, 1) else 'grey'), wall=(PA, 'white'), fas=(MP, 'dgrey'), t=.12)
    s.canopy(4.6, 1.6, t=.16, mat=(MP, 'white')); s.sign(s.side(0, 97), al='r', h=.6, mat=DG)
def p703(s): s.canopy(6.4, 2.6, t=.45, mat=(WD, 'none')); s.sign(s.best(), al='l', h=.95, mat=(MP, 'white'))
def p704(s):
    k = s.k; zt = s.zt; top = zt + s.PAR; Wp = (PA, 'white'); U = unary_union([w.poly for w in s.b.wings]).buffer(.02, join_style=2); A, N = np.array([-359.8, -94.7]), np.array([-319.5, -73.])
    q = smooth([(-360.3, -96.2), (-332., -106.35), (-319.5, -111.4), (-313.4, -108.8), (-311.4, -100.5), (-310.9, -95.), (-308.2, -86.), (-305.4, -78.6), (-306.6, -73.6), (-311.5, -71.6), (-320., -71.4)], 3.3)
    kw = dict(H=s.H, base=s.b.z0); one = ((0, 3.6, 'sp'),); z0 = k(0) - .8; n = len(q) - 1; cu = next(i for i, p in enumerate(q) if p[1] > -92 and p[0] > -315)
    s.cw(q, z0, k(0) + .12, zs=one, sp=Wp, fc='white', cap=0, hcap=.03, **kw); L_ = ('lgrey', .62, .15)
    s.cw(q[:cu + 1], k(0) + .12, k(1), tint=5, zs=((0, 1.2, 'sp'), (1.2, 2.4, 'v'), (2.4, 3.6, 'sp')), louv=L_, **kw); s.cw(q[cu:], k(0) + .12, k(1), zs=one, sp=Wp, fc='white', cap=.02, hcap=.03, **kw)
    s.cw(q, k(1), k(2), tint=1, zs=((0, .45, 'sp'), (.45, 1.9, 'v'), (1.9, 3.25, 'v'), (3.25, 3.6, 'sp')), fc='white', nv=2, **kw); s.cw(q, k(2), zt, tint=5, zs=((0, 1.2, 'sp'), (1.2, 2.4, 'v'), (2.4, 3.6, 'sp')), louv=L_, **kw); s.cw(q, zt, top + .4, zs=one, sp=Wp, fc='white', cap=.03, hcap=.04, nv=3, **kw)
    rnd = np.random.default_rng(704)
    for i in range(cu, n):                                                                                     # 흰 판의 작은 창들
        e = q[i + 1] - q[i]; l = np.hypot(*e); e /= l; F = Fr(s, q[i], e, np.array([e[1], -e[0]]), l)
        for j in range(5): u, z = rnd.uniform(.2, l - .7), k(0) + .55 + j * .58 + rnd.uniform(-.1, .1); F.box(u, u + rnd.choice([.22, .3, .5]), 0, .02, z, z + .24, (PD, 'navy'), skip='Y')
    R = Polygon([*q, N, (-325.8, -90.5), A]).buffer(0).difference(U)
    for P in polys(R):
        if P.area > .3: f = s.rooftop(P, top + .4); s.slab(P, z0 - .02, z0 + .1, Wp, lit=s.near(np.array(P.centroid.coords[0]), np.array([.9, -.4])), top=f); s.slab(P, top + .25, top + .4, Wp, lit=f, top=f)
    s.wall(A, q[0], z0, top + .4, Wp); s.wall(q[-1], N, z0, top + .4, Wp); ins = offs(q, -.75); dr = [(e['f']['p0'] + e['f']['p1']) / 2 for e in s.b.doors]; last = -9.; ln = np.r_[0, np.cumsum([np.hypot(*(b - a)) for a, b in zip(q[:-1], q[1:])])]
    for p, l in zip(ins[1:-1], ln[1:-1]):                                                                      # 둥근 기둥
        if l - last > 6. and min(np.hypot(*(p - d)) for d in dr) > 3. and U.distance(Point(p)) > .35: s.col(p, .36, z0 + .02, W_); last = l
    kt = k(-1); o = [i for i, p in enumerate(q) if p[0] > -318.5 and s.gz(p) < kt - .5]; o1 = offs(q, 1.7)[o[0]:o[-1] + 1]; inn = [q[o[-1]], q[o[0]]]; T_ = Polygon([*o1, *offs(q, -2.6)[o[0]:o[-1] + 1][::-1]]).buffer(0).difference(U)
    for P in polys(T_):                                                                                        # 앞 테라스
        if P.area > 2: s.slab(P, kt - .42, kt - .03, W_, lit=s.near(o1[len(o1) // 2], np.array([.94, -.33])), top=s.rooftop(P, kt)); s.solid(P)
    s.cw(o1, kt - .03, kt + 1.05, tint=0, zs=((0, 3.6, 'v'),), fc='silver', cap=0, hcap=.04, H=99., base=kt - .5); s.cw(offs(q, .9)[o[0]:o[-1] + 1], min(s.gz(p) for p in o1) - .5, kt - .42, tint=1, zs=((0, 3.6, 'v'),), fc='white', nv=2, H=99., base=kt - 60.)
    s.canopy(6., 2.6, t=.45, mat=Wp); p = np.array([-335., -105.3]); e = np.array([.9415, -.337]); Fr(s, p + np.array([-.337, -.9415]) * .35, e, np.array([-.337, -.9415]), 9.).text('704 조형관', 0, zt + .35, .95, DG, .25); s.signed = True
def p705(s):
    E = s.side(1, 101); S_ = s.side(0, 101); k = s.k; zt = s.zt; Wp = (PA, 'white'); L = E.L + .5; q = float((S_.a - E.a) @ E.e); dS = float((S_.a - E.a) @ E.n); d = 1.25; zb = k(1) - .32; top = zt + 3.7; P = E.rect(q, 0., dS + .02, d); s.vol(P, zb, top, Wp, roof=(PA, 'white')); s.slab(P, zb - .02, zb + .05, Wp, lit=E.lit, top=E.lit); s.vol(E.rect(q, 0., -9., dS + .04), zt - .02, top, Wp, roof=(PA, 'white'))
    V = Fr(s, E.p(q, d), E.e, E.n, -q)
    for f in range(1, 5): V.win(3.1, 6.5, k(f) + 1.1, k(f) + 2.5, 5, 3, 1, 'white', (PA, 'white', .05, .03))
    E.box(0, L, 0, d, zb, k(1) + .95, Wp, skip='Yx'); E.cw([(u, d) for u in np.linspace(0, L, 6)], k(1) + .95, zt + .1, tint=5, zs=((0, 1., 'sp'), (1., 2.6, 'v'), (2.6, 3.6, 'sp')), fc='silver', nv=3, cap=.04); s.wall(E.p(L, d), E.p(L, 0), k(1) + .95, zt + .1, Wp); [E.box(0, L, d, d + .45, v - .04, v + .04, SV, skip='YxX') for v in np.arange(k(2) - .1, zt + .2, 1.235)]
    E.box(0, L, -8., d, zt + .02, zt + .16, Wp, skip='z'); E.box(-.02, L, -8., d + .5, zt + 2.55, top, Wp); E.box(0, L, -3.3, -3.0, zt + .1, zt + 2.55, (PD, 'dgrey'), skip='zZ'); [E.box(u - .2, u + .2, -.7, -.3, zt + .1, zt + 2.55, Wp, skip='zZ') for u in (4.2, 10., 16.)]
    for u, v in ((q + 1., d - .7), (-1.2, d - .7), (q + 1., dS + .7 + 2.), (6.4, d - .55), (15.9, d - .55)): s.col(E.p(u, v), .36, zb + .02, W_, lit=E.lit)
    s.b.can = (d, round(zb + .1, 3), 0.); s.sign(E, al='r', h=.66, mat=DG, u=L - .6, z=zt + 2.55 + .3, d=d + .53)
def p706(s):
    F = s.side(0, 100); E = s.side(1, 100); L = F.L; k = s.k; zt = s.zt; Wp = (PA, 'white'); a, b, d = -1.6, E.L + 1.6, 1.5; z0, z1 = k(1) - .35, k(3) + .55; v3 = ((0, 1.2, 'v'), (1.2, 2.4, 'v'), (2.4, 3.6, 'v'))
    E.cw([(a, 0), *[(u, d) for u in np.linspace(a, b, 13)], (b, 0)], z0 + .45, z1, tint=5, zs=v3, fc='silver', nv=2, cap=.08, hcap=.06, smooth=False); P = E.rect(a, b, 0, d); f = s.rooftop(P, z1); s.slab(P, z0, z0 + .45, Wp, lit=E.lit, top=f); s.slab(P, z1 - .02, z1 + .16, (MP, 'silver'), lit=E.lit, top=f)
    for u in (.6, 7.4, 14.2, 26.6, 32.6, 38.2): s.col(E.p(u, d - .6), .42, z0 + .02, W_, lit=E.lit)
    ua = 18.; zr = lambda u: zt + .5 + (u - ua) / (L - ua) * 4.3; X = turned(s, F, 0.); bk = 23.; X.prism([(ua - .6, zr(ua - .6)), (L + 1.7, zr(L + 1.7)), (L + 1.7, zr(L + 1.7) + 1.55), (ua - .6, zr(ua - .6) + 1.25)], -1.9, bk + .6, Wp)
    F.gpoly([(ua, zt - .1), (L, zt - .1), (L, zr(L) - .95), (ua + 3.4, zt - .02)], .06, 5, 1.7, 1.53, 'silver', z0=zt, own=8); s.wall(F.p(ua, -.9), F.p(L, -.9), zt, zr(ua), (PD, 'dgrey'), z2=zr(L)); s.wall(F.p(L, .06), F.p(L, -bk), zt - .1, zr(L), Wp); s.wall(F.p(L, -bk), F.p(ua, -bk), zt - .1, zr(L), Wp, z2=zr(ua)); s.wall(F.p(ua, -bk), F.p(ua, .06), zt - .1, zr(ua), Wp)
    [F.box(u - .22, u + .22, -.75, -.3, zt, zr(u) + .2, W_, skip='zZ') for u in np.linspace(ua + 3., L - 1.2, 7)]; s.b.can = (d, round(z0 + .1, 3), 0.); s.sign(F, al='l', h=.85, mat=DG, u=1.6, z=zt - 1.7)
def p707(s):
    F = s.side(1, 103); G = s.side(2, 103); k = s.k; zt = s.zt; top = zt + s.PAR; Wp = (PA, 'white'); u0 = float((G.a - F.a) @ F.e); a, b, d = u0 - .3, F.L + .3, 1.7; z0 = k(1) - .45; q = np.linspace(a, b, 15); g = lambda u, v: F.gz(u, v) - .5
    F.cw([(u, d) for u in q], k(1) - .1, zt + .15, tint=5, zs=((0, .5, 'sp'), (.5, 1.5, 'v'), (1.5, 2.6, 'v'), (2.6, 3.6, 'sp')), fc='silver', nv=2, cap=.05, hcap=.04); F.box(a, b, 0, d + .1, z0, k(1) - .1, Wp, skip='Y'); F.box(a, b, 0, d + .1, zt + .15, top + .02, Wp, skip='Y'); s.wall(F.p(a, 0), F.p(a, d), k(1) - .1, zt + .15, Wp); s.wall(F.p(b, d), F.p(b, 0), k(1) - .1, zt + .15, Wp)
    [F.box(max(a, u - .25), min(b, u + .25), d, d + .4, z0, top + .02, Wp, skip='Y') for u in q]
    for za, zb in ((k(-1) - .4, k(-1) + .12), (k(0) - .15, k(0) + .3)): G.box(-.1, G.L - .6, 0, .85, za, zb, Wp, skip='Y')
    [G.box(u - .06, u + .06, 0, .78, k(-1) + .12, k(0) - .15, Wp, skip='YzZ') for u in np.arange(.2, G.L - .7, 1.12)]; [s.col(F.p(u, d - .35), .3, z0 + .02, W_, lit=F.lit) for u in (a + 1., a + 9.6, a + 18.2, .1, 5.0, 10.35)]
    P = F.rect(10.75, F.L + 1.7, 0, 4.3); zc = z0 - .25; Cn = (CW, 'offwhite'); s.vol(P, s.gmin(P), zc, Cn, par=.45); s.solid(P); H_ = Fr(s, F.p(10.75, 4.3), F.e, F.n, F.L + 1.7 - 10.75); [H_.win(x0, x1, zz, zz + hh, 2, c, 1, 'dgrey', (CW, 'offwhite', .04, .02)) for x0, x1, zz, hh, c in ((1.0, 2.3, k(-1) + 1.6, .8, 2), (5.0, 7.0, k(-2) + 1.0, 1.7, 2), (4.4, 5.3, k(0) + .3, 1.6, 1), (1.2, 2.0, k(-2) + .9, .8, 1))]; H_.text('707 음악관', .8, zc - 1.35, .85, DG); s.signed = True
    S_ = s.side(0, 193); A_ = arc(S_, -.4, 14.6, 3.6, 10, .3); P = Polygon([S_.p(*v) for v in A_] + [S_.p(14.6, 0), S_.p(-.4, 0)]); f = s.rooftop(P, top); S_.cw(A_, k(1) - .1, top, tint=4, zs=((0, 1., 'sp'), (1., 2.6, 'v'), (2.6, 3.6, 'sp')), sp=Wp, fc='dgrey', cap=.04, hcap=.05, nv=2); s.slab(P, z0, k(1) - .1, Wp, lit=S_.lit, top=f); s.slab(P, top - .02, top + .14, Wp, lit=S_.lit, top=f); [s.col(S_.p(u, v), .2, z0 + .02, W_, lit=S_.lit) for u, v in ((2.6, 2.2), (7.1, 3.1), (11.6, 2.2))]
    s.canopy(6., 2.4, t=.4, mat=Wp)
def p708(s):
    F = s.side(4, 105); L = F.L; k = s.k; zt = s.zt; top = zt + s.PAR; Tq = (PA, 'turq'); y = k(3) - .3; O = s.openings(F, .02); F.paint(Polygon([(0, k(1)), (.68 * L, k(1)), (.47 * L, y), (0, y)]), Tq, O=O); Dk = (MP, 'dgrey')
    F.box(.4, 17.2, -.5, .12, top + .02, top + .3, Dk); F.text('708 학생회관', 1.1, top + .3, 1.5, (MP, 'silver'), .06); [F.box(u - .05, u + .05, -.35, -.25, top + .3, top + 1.7, Dk, skip='z') for u in np.linspace(1., 16.6, 8)]; F.box(.6, 17., -.34, -.28, top + 1.1, top + 1.18, Dk); s.signed = True
    A = s.side(0, 105); a, b, d = 25., 39.4, 2.6; z0 = s.b.z0 + s.H - .25; c = s.door().top + .25; z0 = max(z0, c); P = A.rect(a, b, 0, d); f = s.rooftop(P, zt + .4); A.cw([(a, 0), *[(u, d) for u in np.linspace(a, b, 5)], (b, 0)], z0 + .3, zt + .4, tint=6, zs=((0, .3, 'sp'), (.3, 1.9, 'v'), (1.9, 3.3, 'v'), (3.3, 3.6, 'sp')), fc='silver', nv=3, cap=.05, smooth=False); s.slab(P, z0, z0 + .3, (PA, 'white'), lit=A.lit, top=f); s.slab(P, zt + .38, zt + .55, SV, lit=A.lit, top=f)
    for u in (a + .5, b - .5): s.col(A.p(u, d - .5), .3, z0 + .02, W_, lit=A.lit)
    a, b, d = 20.6, 24., 3.3; P = A.rect(a, b, 0, d); g = s.gmin(P); A.cw([(a, 0), (a, d), (b, d), (b, 0)], g, zt + 3.4, tint=4, zs=((0, 1.2, 'v'), (1.2, 2.4, 'v'), (2.4, 3.6, 'v')), fc='silver', nv=2, cap=.07, hcap=.07, smooth=False); f = s.rooftop(P, zt + 3.5); s.slab(P.buffer(.12, join_style=2), zt + 3.4, zt + 3.6, SV, lit=A.lit, top=f); s.solid(P); s.b.can = (2.6, round(z0 + .1, 3), 0.)
def p709(s):
    F = s.side(0, 196); k = s.k; c = F.L / 2; kt = s.b.wings[0].kt; z = lambda q: k(q) - .92; Bl = (MP, 'blue'); s.canopy(5.6, 2.2, t=.32, mat=(GW, 'greige')); s.sign(F, al='r', h=.72, mat=DG, z=z(kt - 1) + .1, u=F.L - 1.6); F.text('부산대학교', c, s.zt + .12, .78, Bl, .06, 'c'); F.text('과학기술연구동', c + 5.4, z(1), .82, Bl, .06)
    for u, zz in ((c + 4.5, z(1) + .4), (c - 3.6, s.zt + .5)): F.plate(Point(u, zz).buffer(.5, 10), 0, .05, (MP, 'pnublue'), back=False); F.plate(Point(u, zz).buffer(.36, 10), 0, .06, W_, back=False)
def p711(s):
    F = s.side(0, 170); Pk = (WP, 'pinkst2'); zt = s.zt; D = s.door(); c = float((D.p(D.L / 2) - F.a) @ F.e)
    for u in (c - 7., c - 23.9, c - 37.4):                                                                     # 분홍 배부른 창 세 줄
        q = arc(F, u - 2.6, u + 2.6, 1.05, 6, .35); g = F.gz(u, 1.) - .3; k0 = next(i for i in range(-1, 9) if s.k(i) > g - .3); z0 = s.k(k0) - .25; F.cw(q, z0, zt + .15, tint=1, zs=((0, 1.05, 'sp'), (1.05, 2.75, 'v'), (2.75, 3.6, 'sp')), sp=Pk, fc='white', cap=.04, hcap=.05, H=s.H, base=s.b.z0); P = Polygon([F.p(*v) for v in q] + [F.p(u + 2.6, 0), F.p(u - 2.6, 0)]); f = s.rooftop(P, zt + .5); s.slab(P.buffer(.08), zt + .15, zt + .5, Pk, lit=F.lit, top=f); s.slab(P, z0 - .06, z0, Pk, lit=F.lit, top=F.lit); s.solid(P) if z0 - g < 2.2 else None
    s.canopy(4.6, 1.9, t=.3, mat=(WP, 'greige')); s.sign(F, al='r', h=.85, mat=DG)
def p712(s):
    E = s.side(1, 85); S_ = s.side(0, 85); N = s.side(1, 355); L = E.L; k = s.k; top = s.zt + s.PAR; u0 = float((S_.a - E.a) @ E.e); o = 1.06; g = E.gz(L - 2., 1.) - .6
    E.gpoly([(L - 3.3, g), (L - .55, g), (L - .55, top), (L - 3.3, top)], o, 2, .92, 1.0, 'dgrey', z0=s.b.z0, own=8); E.box(L - 3.45, L - 3.3, 0, o + .05, g, top + .1, W_, skip='Yz'); E.box(L - .55, L + .05, 0, o + .35, g, top + .5, W_, skip='z'); s.solid(E.rect(L - 3.45, L + .05, 0, o + .35))
    E.box(u0 - .05, L - 3.45, 0, o + .06, k(2) - .42, k(2) - .02, W_, skip='Y'); E.box(u0 - .05, L - .5, 0, o + .06, s.zt - .1, s.zt + .22, W_, skip='Y')
    for u in np.arange(u0 + .6, 17.4, 5.9): F_ = E.p(u, o - .4); s.col(F_, .45, k(2) - .4, (WP, 'offwhite'), lit=E.lit, sq=np.block([[np.c_[E.e, -E.n], np.zeros((2, 2))], [np.zeros((2, 2)), np.eye(2)]]))
    E.box(17.4, 18.2, 0, o + .06, g - 1., k(2) - .4, W_, skip='YzZ'); D = s.door(); c = float((D.p(D.L / 2) - E.a) @ E.e); s.canopy(6.4, 2.2, t=.55, off=-1.2); E.text('웅비관', c - 1.2, D.top + .72, .62, (MP, 'navy'), .05, 'c', gap=.3); N.text('웅비관', 3.2, k(3) + .3, 1.35, (WD, 'umber'), .06, vert=True); f = N.lit
    for q in range(3, s.b.wings[1].kt + 2):                                                                    # 끝벽의 세모 슬래브
        z = k(q); w = 4.6 - .22 * (q - 3); P = Polygon([N.p(N.L - w, 0), N.p(N.L + .05, 2.5 - .12 * (q - 3)), N.p(N.L + .05, 0)]); s.slab(P, z - .26, z - .04, W_, lit=f, top=f)
    s.sign(S_, al='l', h=.8, mat=DG)
def p713(s):
    F = s.side(2, 85); G = s.side(0, 175); E = s.side(0, 85); k = s.k; Wp = (WP, 'white'); q = smooth([F.p(-1.2, 1.7), F.p(12, 1.7), F.p(21., 1.8), G.p(G.L - 12.4, 4.6), G.p(G.L - 7.4, 2.4), G.p(G.L + .3, 1.6)], 3.); z0 = k(1) - .22; z1 = k(3) + .9; U = unary_union([w.poly for w in s.b.wings]).buffer(.02, join_style=2)
    s.cw(q, z0 + .3, z1, tint=6, zs=((0, .7, 'sp'), (.7, 1.8, 'v'), (1.8, 2.9, 'v'), (2.9, 3.6, 'sp')), fc='silver', nv=2, cap=.05, hcap=.07); R = Polygon([*q, G.p(G.L, 0), G.p(G.L - 20., -1.), F.p(20., -1.), F.p(0, 0)]).buffer(0).difference(U)
    for P in polys(R):
        if P.area > .5: f = s.rooftop(P, k(3) + .1); lt = s.near(np.array(P.centroid.coords[0]), F.n); s.slab(P, z0, z0 + .3, Wp, lit=lt, top=f); s.slab(P, k(3) - .15, k(3) + .1, Wp, lit=lt, top=f, under=False)
    s.wall(F.p(0, 0), q[0], z0, z1, Wp); s.wall(q[-1], G.p(G.L, 0), z0, z1, Wp); D = s.door().p(2.); last = -9.; ln = np.r_[0, np.cumsum([np.hypot(*(b - a)) for a, b in zip(q[:-1], q[1:])])]; dr = [(e['f']['p0'] + e['f']['p1']) / 2 for e in s.b.doors]
    for p, l in zip(offs(q, -.6)[1:-1], ln[1:-1]):
        if l - last > 5.4 and min(np.hypot(*(p - v)) for v in dr) > 2.9 and U.distance(Point(p)) > .4: s.col(p, .38, z0 + .02, W_); last = l
    s.b.can = (1.7, round(z0 + .1, 3), 0.); s.sign(E, al='c', h=1.0, mat=DG, z=k(6) + .8, u=6.4)
    for f in range(1, 11): z = k(f); E.box(13.2, 16.0, 0, 1.15, z - .16, z, Wp, skip='Y'); E.box(13.2, 16.0, 1.05, 1.15, z, z + .95, Wp, skip='z'); [E.box(u, u + .1, 0, 1.05, z, z + .95, Wp, skip='zYy') for u in (13.2, 15.9)]
def p714(s):
    F = s.side(0, 290); zt = s.zt; z = s.b.z0; D = s.door(); c = float((D.p(D.L / 2) - F.a) @ F.e); s.solar(0, 7., 38., 3.4, 18.6, 2.0, rows=4, tilt=.45, gap=1.0); Bl = (CG, 'blue2'); a, b = c - 8.6, c + 5.6; F.prism([(0, z + 4.12), (4., z + 3.18), (4., z + 3.32), (0, z + 4.28)], a, b, Bl); F.posts([(a + .3, 3.7), ((a + b) / 2 - 1.6, 3.7), (b - .3, 3.7)], .07, z + 3.28, (MP, 'slate')); s.b.can = (4., round(z + 3.26, 3), 0.)
    s.sign(F, al='l', h=.72, mat=DG, u=max(.8, a - 8.5), z=zt + .16); P = s.side(0, 200); St = (MP, 'slate'); zb = zt + .55
    for u in (1.2, 7.4, 13.6, 19.8): s.col(P.p(u, 6.6), .11, zb, St, lit=P.lit, sq=np.block([[np.c_[P.e, -P.n], np.zeros((2, 2))], [np.zeros((2, 2)), np.eye(2)]])); P.box(u - .1, u + .1, .0, 6.9, zb, zb + .28, St)
    for v in (.3, 3.4, 6.6): P.box(.9, 20.1, v - .1, v + .1, zb - .02, zb + .24, St)
def dorm3(s):
    """진리관 세 동: 남동쪽 모퉁이의 청록 유리 계단실과 바깥 쇠틀"""
    E = s.side(0, 161); S_ = s.side(0, 71); L = E.L; k = s.k; zt = s.zt + s.PAR; a = L - 5.2; d = 2.4; g = min(E.gz(u, v) for u in (a, L) for v in (0., d)) - .6; T1 = zt + .9; Fm = (MP, 'dsteel'); z0 = s.b.z0; bx = lambda F, u0, u1, d0, d1, z0, z1: F.box(u0, u1, d0, d1, z0, z1, Fm)
    E.gpoly([(a, g), (L, g), (L, T1), (a, T1)], d, 1, 1.3, 1.45, 'dsteel', w=.08, dep=.07, z0=z0, own=8); X = Fr(s, E.p(a, 0), E.n, -E.e, d); X.gpoly([(0, g), (d, g), (d, T1), (0, T1)], .0, 1, 1.2, 1.45, 'dsteel', w=.08, dep=.05, z0=z0, own=8); s.slab(E.rect(a, L, 0, d), T1 - .1, T1, Fm, lit=E.lit, top=s.rooftop(E.rect(a, L, 0, d), T1))
    R = Fr(s, E.p(L, d), -E.n, E.e, d); H = s.H
    for u in (0., d - .2): bx(R, u, u + .22, -.18, .1, g, T1 + 2.2 if u < 1 else T1 + .9)                       # 열린 쪽 쇠틀
    X2 = Fr(s, E.p(L, d), E.e, E.n, 1.); bx(E, a - .05, a + .17, d - .2, d + .02, T1, T1 + 1.2); R.prism([(0, 0), (.16, 0), (.16, .001), (0, .001)], 0, .01, Fm)
    F_ = E; k0 = len(s.st.P); q = [np.array([*E.p(a + .06, d - .1), T1 + 1.15]), np.array([*E.p(L + .04, d - .1), T1 + 2.15]), np.array([*E.p(L + .04, .1), T1 + .85])]; [s.st.cyl(u, v, .09, m(*Fm), 6) for u, v in zip(q[:-1], q[1:])]; ks = range(s.b.kmin, s.b.wings[0].kt + 2)
    for q_ in ks:
        z = k(q_)
        if z < g + .4: continue
        bx(R, .2, d - .2, -.12, .08, z - .28, z - .02); E.box(a + .1, L - .14, .02, d - .12, z - .16, z - .02, (CW, 'grey'), skip='Yx')
        if z + H < T1 + .3: s.st.cyl((*R.p(.15, -.02), z), (*R.p(d - .15, -.02), z + H - .28), .055, m(*Fm), 5, caps=False)
    s.uv2(k0, E.lit); s.solid(E.rect(a, L + .1, 0, d + .05)); s.canopy(5.4, 2.1, t=.6, mat=(MP, 'blue3')); S_.box(-.05, S_.L + .05, 0, .5, zt - .06, zt + .16, Fm); c = a / 2; z = k(6) + .4; E.text(s.b.code, c, z + 1.15, .95, DG, .06, 'c'); E.text(s.b.name, c, z, .72, DG, .06, 'c'); s.signed = True
def p715(s): dorm3(s)
def p716(s): dorm3(s)
def p717(s): dorm3(s)
# ==================================================================== 부르는 곳
def make(b, st, at, walls, uvr, PAR):
    import btable; s = Pt(b, st, at, walls, uvr, PAR); code = btable.CODE.get(b.id, ''); b.code = code; s.signed = False; f = globals().get('p' + (f'{code}_{b.id}' if f'p{code}_{b.id}' in globals() else code)) if code else None
    if f: f(s)
    if code and b.main is not None:
        if b.can is None: s.canopy(5.6, 2.2, t=.32)
        if not s.signed: s.sign(s.best())
    return b.xr
def _best(s):
    """이름을 붙일 벽: 정문 쪽을 보는 가장 높고 긴 면"""
    b = s.b; n = np.asarray(b.main['n'], float); c = []
    for wi, w in enumerate(b.wings):
        for q in range(4):
            a, d, m_, L = w.side(q)
            if float(np.dot(m_, n)) > .8: c.append((w.kt, min(L, 30.), -wi, wi, m_))
    _, _, _, wi, m_ = max(c, key=lambda r: r[:3]); return s.side(wi, np.degrees(np.arctan2(m_[0], m_[1])) % 360)
Pt.best = _best
def _openings(s, F, m_=.12):
    """벽면 F 의 창과 문 구멍 (u, z). 벽화가 가리지 않게"""
    import slots; b = s.b; R = []; KJ = {}
    for f in b.fb:
        if f['w'] != F.wi or float(np.dot(f['n'], F.n)) < .95: continue
        a, c = sorted((float((np.asarray(f['p0']) - F.a) @ F.e), float((np.asarray(f['p1']) - F.a) @ F.e)))
        for k, kd in f.get('kd', {}).items():
            nm = slots.modname(b, f, k, kd); K_ = KJ.get(nm) or KJ.setdefault(nm, kit.bay(*nm.rsplit('_', 1))); sx = (c - a) / K_.bw; z = s.k(k)
            for h in K_.holes: R.append(shapely.geometry.box(a + h[0] * sx - m_, z + h[2] * s.H / 3.6 - m_, a + h[1] * sx + m_, z + h[3] * s.H / 3.6 + m_))
    return unary_union(R) if R else Polygon()
def _gmin(s, P, dz=.8): c = np.array(P.exterior.coords); return float(terrain.height(c[:, 0], c[:, 1]).min()) - dz
Pt.openings = _openings; Pt.gmin = _gmin
def _paint(s, P, mat, d=.012, O=None):
    """벽에 칠한 그림. O: 비워 둘 구멍"""
    for q in polys(P.difference(O) if O is not None else P):
        if q.area > .02: s.plate(q, 0, d, mat, back=False)
Fr.paint = _paint
