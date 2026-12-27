"""실내 가구/설비 부품. 원점 = 바닥 중심, 앞(-y)이 사람이 보는 쪽. 의자는 +y 를 보고 앉는다."""
from common import *
from meshlib import *
from mats import IDX, SIZE, PNAME
from functools import lru_cache
import random, math
I_ = IDX['interior']; SZ = SIZE['interior']; PI = np.pi
def c(l, p='none', f=1): return ((I_[l] if isinstance(l, str) else l) / 255., f / 255., 0., PNAME[p] / 255.)
I_.update({'gran': 73, 'stonew': 74, 'rubl': 75, 'rock': 76})          # 60+ : 바깥 바닥 재질 배열을 빌려 쓰는 돌(야외 소품만): 잔다듬 화강석, 돌담, 막돌
DEC = 100          # 100+ : 그림(데칼) 층
def d(layer, f=1): return ((DEC + layer) / 255., f / 255., 0., 0.)
class G(MB):
    """UV 는 미터 단위(셰이더가 재질 크기로 나눈다). 데칼은 0..1"""
    def b(s, lo, hi, l, p='none', skip='', M=None, f=1): lo = np.asarray(lo, float); hi = np.asarray(hi, float); return s.box(np.minimum(lo, hi), np.maximum(lo, hi), c(l, p, f), skip=skip, M=M)
    def bc(s, cx, cy, z0, w, dp, h, l, p='none', skip='', M=None, f=1): return s.b((cx - w / 2, cy - dp / 2, z0), (cx + w / 2, cy + dp / 2, z0 + h), l, p, skip, M, f)
    def y(s, a, b, r, l='metal', p='steel', n=8, r1=None, caps=True, f=1): return s.cyl(a, b, r, c(l, p, f), n, r1, caps)
    def pipe(s, P, r, l='metal', p='steel', n=6, f=1):
        """꺾인 관"""
        P = np.asarray(P, float)
        for a, b in zip(P[:-1], P[1:]): e = (b - a) / (np.linalg.norm(b - a) + 1e-9) * r * .6; s.cyl(a - e, b + e, r, c(l, p, f), n, None, False)
        return s
    def rb(s, lo, hi, r, l, p='none', f=1, bottom=True, M=None):
        """모서리를 깎은 상자(부드러운 법선)"""
        lo, hi = np.asarray(lo, float), np.asarray(hi, float); C_ = (lo + hi) / 2; h = (hi - lo) / 2; r = min(r, *(h * .98)); V, N, U, F = [], [], [], []; k = 0
        for ax in range(3):
            for sg in (-1, 1):
                if ax == 2 and sg < 0 and not bottom: continue
                a, b = (ax + 1) % 3, (ax + 2) % 3; q = []
                for u in (-1, -1 + r / h[a], 1 - r / h[a], 1):
                    for v in (-1, -1 + r / h[b], 1 - r / h[b], 1):
                        e = np.zeros(3); eu, ev = abs(u) == 1, abs(v) == 1; e[a] = u * h[a]; e[b] = v * h[b]; e[ax] = sg * (h[ax] - (r if (eu and ev) else r * .30 if (eu or ev) else 0) * (1 if not (eu and ev) else .42)); nn = np.zeros(3); nn[ax] = sg; nn[a] = np.sign(u) * eu; nn[b] = np.sign(v) * ev
                        if eu and ev: e[a] -= np.sign(u) * r * .42; e[b] -= np.sign(v) * r * .42
                        elif eu: e[a] -= np.sign(u) * r * .30
                        elif ev: e[b] -= np.sign(v) * r * .30
                        q.append(e + C_); N.append(nn / np.linalg.norm(nn)); U.append((e[a], e[b]) if ax != 0 else (e[a], e[b]))
                V += q
                for i in range(3):
                    for j in range(3):
                        t = [k + i * 4 + j, k + (i + 1) * 4 + j, k + (i + 1) * 4 + j + 1, k + i * 4 + j + 1]; F += [(t[0], t[1], t[2]), (t[0], t[2], t[3])] if sg > 0 else [(t[2], t[1], t[0]), (t[3], t[2], t[0])]
                k += 16
        V = np.array(V); N = np.array(N)
        if M is not None: V = xf(M, V); N = N @ M[:3, :3].T
        return s.add(V, N, np.array(U), F, c(l, p, f))
    def lathe(s, prof, l, p='none', n=16, o=(0, 0, 0), sx=1., sy=1., f=1):
        """회전체. prof: [(r,z)...] 바깥 윤곽 아래->위"""
        P = np.array(prof, float); t = np.linspace(0, 2 * PI, n + 1); V = np.stack([np.outer(P[:, 0], np.cos(t)) * sx, np.outer(P[:, 0], np.sin(t)) * sy, np.repeat(P[:, 1:2], n + 1, 1)], -1); dP = np.gradient(P, axis=0); nr = np.stack([dP[:, 1], -dP[:, 0]], 1); nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-9
        N = np.stack([np.outer(nr[:, 0], np.cos(t)), np.outer(nr[:, 0], np.sin(t)), np.repeat(nr[:, 1:2], n + 1, 1)], -1); L = np.r_[0, np.hypot(*np.diff(P, axis=0).T).cumsum()]; U = np.stack(np.broadcast_arrays(t[None] * max(P[:, 0].max(), .05), L[:, None]), -1); m = len(P); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); a = (i * (n + 1) + j).ravel(); F = np.concatenate([np.stack([a, a + 1, a + n + 2], 1), np.stack([a, a + n + 2, a + n + 1], 1)])
        return s.add(V.reshape(-1, 3) + np.array(o, float), N.reshape(-1, 3), U.reshape(-1, 2), F, c(l, p, f))
    def surf(s, fn, nu, nv, l, p='none', th=0., f=1, uvm=1.):
        """fn(u,v)->점. 두께가 있으면 뒷면도."""
        u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); P = np.array([[fn(a, b) for b in np.linspace(0, 1, nv + 1)] for a in np.linspace(0, 1, nu + 1)], float); du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; i, j = np.meshgrid(np.arange(nu), np.arange(nv), indexing='ij'); k = (i * (nv + 1) + j).ravel(); F = np.concatenate([np.stack([k, k + nv + 1, k + nv + 2], 1), np.stack([k, k + nv + 2, k + 1], 1)]); U = np.stack([u, v], -1).reshape(-1, 2) * uvm
        s.add(P.reshape(-1, 3), N.reshape(-1, 3), U, F, c(l, p, f))
        if th: s.add((P - N * th).reshape(-1, 3), -N.reshape(-1, 3), U, F[:, ::-1], c(l, p, f))
        return s
    def q(s, a, b, z0, z1, col, n=None, uv=(0, 0, 1, 1)):
        """세로 사각 그림: a->b (보는 사람 왼쪽->오른쪽)"""
        P = np.array([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], float); u0, v0, u1, v1 = uv; return s.quads(P[None], col, np.array([[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]], float))
    def flat(s, x0, y0, x1, y1, z, col, uv=(0, 0, 1, 1)): u0, v0, u1, v1 = uv; return s.quads(np.array([[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]], float), col, np.array([[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]], float))
def cell(i, n=4, m=4, pad=.004): """n x m 격자 그림의 i번째 칸 uv"""; x, y = i % n, i // n % m; return ((x + pad) / n, 1 - (y + 1 - pad) / m, (x + 1 - pad) / n, 1 - (y + pad) / m)
# 데칼 층 번호
DBOOK, DSCR, DPOST, DGOOD, DWB, DVEND, DAPP, DPAINT, DSIGN, DNUM, DDIR, DMISC = range(12)
# ---------------------------------------------------------------- 좌석
@lru_cache(None)
def chair_s(p='v_chair'):
    """강의실 의자: 강관 다리 + 성형 좌판/등판"""
    g = G(); x = .19
    for s in (-1, 1): g.pipe([(s * x, -.20, 0), (s * x, -.17, .43), (s * x, .19, .43), (s * x, .22, 0)], .011, 'metal', 'steel', 5); g.pipe([(s * x, -.17, .43), (s * x * .95, -.21, .60), (s * x * .92, -.25, .80)], .011, 'metal', 'steel', 5)
    g.surf(lambda u, v: (-.205 + .41 * u, -.19 + .40 * v, .452 - .016 * math.sin(PI * u) - .02 * max(0, v - .8) * 5 * .5 + .012 * (1 - v) ** 3), 4, 4, 'plastic', p, .014); g.surf(lambda u, v: (.20 - .40 * u, -.215 - .05 * v - .025 * math.sin(PI * u) + .012, .57 + .25 * v), 5, 2, 'plastic', p, .014); return g
@lru_cache(None)
def desk_s(w=.65, top='oakl'):
    g = G(); g.rb((-w / 2, -.22, .705), (w / 2, .22, .73), .006, 'veneer', top)
    for s in (-1, 1): x = s * (w / 2 - .05); g.pipe([(x, .15, .70), (x, .15, .03)], .013, 'metal', 'frame', 5); g.pipe([(x, -.20, .02), (x, .20, .02)], .014, 'metal', 'frame', 5); g.pipe([(x, -.18, .695), (x, .18, .695)], .011, 'metal', 'frame', 4)
    g.b((-w / 2 + .06, .13, .42), (w / 2 - .06, .14, .69), 'metal', 'putty'); g.b((-w / 2 + .07, -.15, .60), (w / 2 - .07, .12, .612), 'metal', 'frame'); return g
@lru_cache(None)
def desk2(w=1.5, top='oakl', dp=.5):
    """긴 강의 책상(2~3인)"""
    g = G(); g.rb((-w / 2, -dp / 2, .70), (w / 2, dp / 2, .728), .006, 'veneer', top); g.b((-w / 2 + .10, dp / 2 - .06, .34), (w / 2 - .10, dp / 2 - .045, .69), 'metal', 'putty')
    for s in (-1, 1): x = s * (w / 2 - .09); g.bc(x, .06, .05, .05, .07, .65, 'metal', 'frame'); g.b((x - .025, -dp / 2 + .03, .0), (x + .025, dp / 2 + .02, .05), 'metal', 'frame'); g.b((x - .02, -dp / 2 + .05, .66), (x + .02, dp / 2 - .05, .70), 'metal', 'frame')
    g.b((-w / 2 + .12, -dp / 2 + .08, .58), (w / 2 - .12, dp / 2 - .08, .59), 'metal', 'frame'); return g
@lru_cache(None)
def chair_o(p='char', arms=True, high=False):
    """사무용 회전의자"""
    g = G(); h = .47; bh = .62 if high else .45
    for k in range(5): a = k * 2 * PI / 5 + .3; e = np.array([math.cos(a), math.sin(a), 0]) * .30; g.y((0, 0, .11), e + [0, 0, .07], .022, 'plastic', 'char', 5, .014, False); g.y(e + [0, 0, .028] - np.array([-e[1], e[0], 0]) / .3 * .015, e + [0, 0, .028] + np.array([-e[1], e[0], 0]) / .3 * .015, .028, 'plastic', 'rubber', 8)
    g.y((0, 0, .08), (0, 0, h - .05), .026, 'metal', 'frame', 8); g.rb((-.24, -.23, h - .045), (.24, .24, h + .035), .035, 'fabric', p); g.b((-.03, -.29, h - .03), (.03, -.10, h - .012), 'plastic', 'char'); g.b((-.03, -.305, h - .03), (.03, -.285, h + .20), 'plastic', 'char')
    g.surf(lambda u, v: (.225 - .45 * u * 1. + 0 * v, -.255 - .055 * math.sin(PI * min(1, max(0, u))) + .03 - .05 * v * v, h + .10 + bh * v), 6, 5, 'fabric', p, .04)
    if arms:
        for s in (-1, 1): g.pipe([(s * .24, -.05, h - .02), (s * .29, -.05, h + .02), (s * .29, -.05, h + .19)], .014, 'plastic', 'char', 5); g.rb((s * .29 - .035, -.16, h + .19), (s * .29 + .035, .10, h + .22), .012, 'plastic', 'char')
    return g
@lru_cache(None)
def stool(p='char', h=.62):
    g = G(); g.lathe([(0, h - .05), (.165, h - .05), (.175, h - .02), (.165, h), (0, h + .005)], 'leather', p, 14)
    for k in range(4): a = k * PI / 2 + PI / 4; g.y((math.cos(a) * .10, math.sin(a) * .10, h - .05), (math.cos(a) * .19, math.sin(a) * .19, 0), .011, 'metal', 'steel', 5, None, False)
    t = np.linspace(0, 2 * PI, 13); g.pipe([(math.cos(a) * .165, math.sin(a) * .165, .20) for a in t], .007, 'metal', 'steel', 4); return g
@lru_cache(None)
def sofa(n=3, p='char', l='leather'):
    w = .62 * n + .24; g = G(); g.rb((-w / 2, -.38, .10), (w / 2, .38, .30), .02, l, p)
    for i in range(n): x = -w / 2 + .12 + .62 * i; g.rb((x + .005, -.40, .28), (x + .615, .20, .45), .045, l, p); g.rb((x + .005, .14, .40), (x + .615, .38, .80), .055, l, p)
    for s in (-1, 1): g.rb((s * w / 2 - (.13 if s > 0 else 0), -.40, .10), (s * w / 2 + (.13 if s < 0 else 0), .38, .60), .035, l, p)
    for x in (-w / 2 + .08, w / 2 - .08):
        for y in (-.33, .32): g.y((x, y, 0), (x, y, .10), .018, 'metal', 'steel', 6)
    return g
@lru_cache(None)
def table(w, dp, h=.73, l='veneer', p='none', leg='frame', th=.03, r=.008):
    g = G(); g.rb((-w / 2, -dp / 2, h - th), (w / 2, dp / 2, h), r, l, p)
    for x in (-w / 2 + .07, w / 2 - .07):
        for y in (-dp / 2 + .07, dp / 2 - .07): g.bc(x, y, 0, .04, .04, h - th, 'metal', leg, 'Z')
    g.b((-w / 2 + .07, -dp / 2 + .055, h - th - .05), (w / 2 - .07, -dp / 2 + .085, h - th), 'metal', leg, 'Z'); g.b((-w / 2 + .07, dp / 2 - .085, h - th - .05), (w / 2 - .07, dp / 2 - .055, h - th), 'metal', leg, 'Z'); return g
@lru_cache(None)
def tround(r=.4, h=.72, p='white'):
    g = G(); g.lathe([(0, h - .025), (r - .01, h - .025), (r, h - .012), (r - .006, h), (0, h)], 'plastic', p, 20); g.y((0, 0, .02), (0, 0, h - .02), .035, 'metal', 'steel', 10); g.lathe([(.24, 0), (.24, .012), (.05, .03), (0, .03)], 'metal', 'steel', 18); return g
# ---------------------------------------------------------------- 강의실/사무 집기
@lru_cache(None)
def lectern():
    """전자교탁"""
    g = G(); g.rb((-.60, -.32, 0), (.60, .30, .92), .012, 'veneer_dark', 'walnut'); g.rb((-.63, -.36, .92), (.63, .33, .955), .008, 'plastic', 'offwhite'); g.b((-.56, .301, .08), (.56, .306, .86), 'veneer', 'walnut'); g.b((-.20, -.05, .955), (.20, .13, .97), 'plastic', 'char'); g.surf(lambda u, v: (-.24 + .48 * u, -.02 + .10 * v, .98 + .30 * v), 1, 1, 'plastic', 'char', .02); g.quads(np.array([[(-.23, -.024, .99), (.23, -.024, .99), (.23, .071, 1.27), (-.23, .071, 1.27)]]), d(DSCR, 3), np.array([[(cell(1)[0], cell(1)[1]), (cell(1)[2], cell(1)[1]), (cell(1)[2], cell(1)[3]), (cell(1)[0], cell(1)[3])]]))
    g.pipe([(.40, .05, .955), (.40, .03, 1.12), (.37, -.06, 1.24)], .005, 'metal', 'char', 5); g.y((.37, -.06, 1.24), (.36, -.09, 1.27), .013, 'plastic', 'char', 6); g.b((-.55, -.25, .955), (-.33, .05, .962), 'plastic', 'white'); g.b((-.56, -.323, .10), (-.05, -.33, .84), 'veneer', 'walnut'); g.b((.05, -.323, .10), (.56, -.33, .84), 'veneer', 'walnut'); return g
@lru_cache(None)
def board(w=3.6, kind='white'):
    """칠판: 벽(y=0 평면)에 붙고 -y 를 본다"""
    g = G(); z0, z1 = .85, 2.10; g.b((-w / 2, -.03, z0), (w / 2, 0, z1), 'plastic' if kind == 'white' else 'plastic', 'white' if kind == 'white' else 'blackboard', 'Yy')
    if kind == 'white': g.q((-w / 2 + .02, -.031), (w / 2 - .02, -.031), z0 + .02, z1 - .02, d(DWB), uv=(0, .5, 1, 1))
    else: g.q((-w / 2 + .02, -.031), (w / 2 - .02, -.031), z0 + .02, z1 - .02, d(DWB), uv=(0, 0, 1, .5))
    for a, b in (((-w / 2 - .03, -.045, z0 - .03), (w / 2 + .03, 0, z0 + .012)), ((-w / 2 - .03, -.045, z1 - .012), (w / 2 + .03, 0, z1 + .03)), ((-w / 2 - .03, -.045, z0), (-w / 2 + .012, 0, z1)), ((w / 2 - .012, -.045, z0), (w / 2 + .03, 0, z1))): g.b(a, b, 'metal', 'steel', 'Y')
    g.b((-w / 2 * .8, -.12, z0 - .045), (w / 2 * .8, -.03, z0 - .025), 'metal', 'steel')
    for k, p in enumerate(('blue_', 'red', 'black')): g.y((-w * .2 + k * .16, -.09, z0 - .014), (-w * .2 + k * .16 + .12, -.085, z0 - .014), .009, 'plastic', 'pipe_b' if p == 'blue_' else p, 6)
    g.b((w * .18, -.105, z0 - .024), (w * .18 + .14, -.05, z0 + .012), 'plastic', 'navy'); return g
@lru_cache(None)
def pscreen(w=2.3): g = G(); g.b((-w / 2 - .08, -.13, 2.42), (w / 2 + .08, -.03, 2.53), 'plastic', 'white'); g.b((-w / 2, -.085, 1.02), (w / 2, -.08, 2.42), 'plastic', 'white', 'z'); g.q((-w / 2 + .05, -.086), (w / 2 - .05, -.086), 1.07, 2.39, d(DSCR, 3), uv=cell(0)); g.y((-w / 2, -.082, 1.01), (w / 2, -.082, 1.01), .014, 'metal', 'char', 6); return g
@lru_cache(None)
def projector(): g = G(); g.y((0, 0, 0), (0, 0, -.30), .02, 'metal', 'white', 8); g.rb((-.19, -.15, -.43), (.19, .15, -.30), .02, 'plastic', 'white'); g.y((.09, -.15, -.365), (.09, -.175, -.365), .035, 'plastic', 'char', 12); return g
@lru_cache(None)
def cassette():
    """천장형 에어컨. z=0 이 천장면"""
    g = G(); g.rb((-.47, -.47, -.035), (.47, .47, .0), .02, 'plastic', 'white'); g.b((-.26, -.26, -.038), (.26, .26, -.034), 'plastic', 'offwhite', 'Z')
    for k in range(9): y = -.23 + k * .0575; g.b((-.25, y, -.043), (.25, y + .012, -.037), 'plastic', 'grey', 'Z')
    for a in range(4): M = Rz(a * PI / 2); g.b((-.30, -.41, -.040), (.30, -.35, -.034), 'plastic', 'char', 'Z', M=M); g.b((-.30, -.415, -.052), (.30, -.40, -.036), 'plastic', 'white', 'Z', M=M)
    return g
@lru_cache(None)
def monitor(scr=2, w=.54, on=True):
    g = G(); h = w * .58; g.lathe([(.11, 0), (.11, .008), (.02, .014), (0, .014)], 'plastic', 'char', 14, sy=.8); g.b((-.022, .02, .01), (.022, .045, .20), 'plastic', 'char'); g.rb((-w / 2, -.018, .10), (w / 2, .022, .10 + h), .006, 'plastic', 'char'); g.q((-w / 2 + .012, -.0185), (w / 2 - .012, -.0185), .114, .10 + h - .012, d(DSCR, 3) if on else c('plastic', 'screen'), uv=cell(scr) if on else (0, 0, 1, 1)); return g
@lru_cache(None)
def keyset(): g = G(); g.b((-.22, -.065, 0), (.22, .065, .018), 'plastic', 'char', 'zZ'); g.flat(-.22, -.065, .22, .065, .0182, d(DMISC), cell(0)); g.rb((.29, -.05, 0), (.35, .05, .032), .012, 'plastic', 'char'); return g
@lru_cache(None)
def tower(): g = G(); g.rb((-.09, -.21, 0), (.09, .21, .40), .008, 'plastic', 'char'); g.b((-.07, -.213, .30), (.07, -.209, .36), 'plastic', 'dgrey'); g.b((-.012, -.214, .26), (.012, -.209, .275), 'plastic', 'aqua'); return g
@lru_cache(None)
def desk_o(w=1.4, dp=.7, p='deskgrey', part=True):
    """사무 책상 + 서랍 + 칸막이"""
    g = G(); g.rb((-w / 2, -dp / 2, .705), (w / 2, dp / 2, .73), .006, 'plastic', p); g.b((-w / 2, -dp / 2 + .04, 0), (-w / 2 + .025, dp / 2 - .02, .705), 'plastic', p); g.b((w / 2 - .025, -dp / 2 + .04, 0), (w / 2, dp / 2 - .02, .705), 'plastic', p); g.b((-w / 2 + .025, dp / 2 - .06, .22), (w / 2 - .025, dp / 2 - .045, .70), 'plastic', p); x = w / 2 - .25
    g.b((x - .20, -dp / 2 + .08, .05), (x + .20, dp / 2 - .10, .62), 'plastic', 'offwhite')
    for k, (a, b) in enumerate(((.06, .30), (.31, .46), (.47, .61))): g.b((x - .195, -dp / 2 + .065, a), (x + .195, -dp / 2 + .08, b), 'plastic', 'white'); g.b((x - .06, -dp / 2 + .055, b - .05), (x + .06, -dp / 2 + .066, b - .038), 'metal', 'frame')
    if part: g.b((-w / 2, dp / 2, .02), (w / 2, dp / 2 + .035, 1.18), 'fabric', 'v_fab'); g.b((-w / 2, dp / 2 - .003, 1.18), (w / 2, dp / 2 + .038, 1.20), 'metal', 'steel')
    return g
@lru_cache(None)
def phone(): g = G(); g.rb((-.10, -.10, 0), (.10, .10, .045), .012, 'plastic', 'char'); g.rb((-.095, -.09, .045), (-.045, .09, .075), .012, 'plastic', 'char'); g.b((0, .02, .045), (.08, .07, .048), 'plastic', 'mint'); return g
@lru_cache(None)
def papers(k=0):
    g = G(); r = random.Random(k)
    for i in range(3): x, y = r.uniform(-.12, .12), r.uniform(-.08, .08); g.b((-.105 + x, -.148 + y, .004 * i), (.105 + x, .148 + y, .004 * i + .004), 'plastic', 'white', 'z', M=Rz(r.uniform(-.4, .4)))
    g.y((.16, .02, 0), (.16, .02, .095), .038, 'plastic', r.choice(['white', 'navy', 'red', 'mint']), 12); return g
@lru_cache(None)
def shelf_b(w=.8, h=2.1, dp=.30, n=6, seed=0, p='oakl', l='veneer', back=True):
    """책장(책 가득)"""
    g = G(); r = random.Random(seed); t = .022; g.b((-w / 2, -dp / 2, 0), (-w / 2 + t, dp / 2, h), l, p); g.b((w / 2 - t, -dp / 2, 0), (w / 2, dp / 2, h), l, p); g.b((-w / 2 + t, dp / 2 - .01, .06), (w / 2 - t, dp / 2, h), l, p, 'xXzZ') if back else None; hh = (h - .08) / n
    for i in range(n + 1): z = .06 + i * hh; g.b((-w / 2 + t, -dp / 2 + .004, z), (w / 2 - t, dp / 2 - .01, z + t), l, p, 'xXY')
    for i in range(n):
        z = .06 + i * hh + t; x = -w / 2 + t + .004; X1 = w / 2 - t - .004
        while x < X1 - .08:
            q = min(X1 - x, r.choice((.22, .30, .38, .75))); bh = min(hh - .05, r.uniform(.22, .29)); dy = r.uniform(.02, .07); row = r.randrange(4); u0 = r.uniform(0, 1 - q * 1.2 / .8 if q < .5 else .0)
            if r.random() < .86: g.b((x, -dp / 2 + dy, z), (x + q, dp / 2 - .02, z + bh), 'plastic', 'offwhite', 'yzY'); g.q((x, -dp / 2 + dy), (x + q, -dp / 2 + dy), z, z + bh, d(DBOOK), uv=(max(0, u0), 1 - (row + 1) / 4 + .006, min(1, max(0, u0) + q / .8), 1 - row / 4 - .01))
            x += q + r.choice((0, 0, .02, .09))
    return g
@lru_cache(None)
def filecab(w=.9, h=1.85, dp=.42, p='putty', glass=True):
    g = G(); g.b((-w / 2, -dp / 2, 0), (w / 2, dp / 2, h), 'metal', p, 'zY')
    for z0, z1, gl in ((.06, h * .46, False), (h * .47, h - .03, glass)):
        for s in (-1, 1):
            a, b = (s * w / 2 * .985, s * .004); x0, x1 = min(a, b), max(a, b); g.b((x0, -dp / 2 - .018, z0), (x1, -dp / 2, z1), 'metal', p, 'Y'); g.b((s * .035 - .006, -dp / 2 - .032, (z0 + z1) / 2 - .06), (s * .035 + .006, -dp / 2 - .018, (z0 + z1) / 2 + .06), 'metal', 'frame')
            if gl: g.q((x0 + .05, -dp / 2 - .0185), (x1 - .05, -dp / 2 - .0185), z0 + .05, z1 - .05, d(DBOOK), uv=(.0 if s < 0 else .5, 0, .45 if s < 0 else .95, 1.))
    return g
@lru_cache(None)
def lockers(n=3, p='bluegrey', rows=3): 
    g = G(); w = .30 * n; g.b((-w / 2, -.25, 0), (w / 2, .25, 1.82), 'metal', p, 'zY')
    for i in range(n):
        for k in range(rows): x = -w / 2 + .30 * i; h = 1.74 / rows; z = .06 + k * h; g.b((x + .006, -.262, z + .006), (x + .294, -.25, z + h - .006), 'metal', p, 'Y'); g.b((x + .25, -.275, z + h * .5), (x + .265, -.262, z + h * .5 + .06), 'metal', 'steel'); [g.b((x + .08, -.2635, z + h - .06 - .02 * q), (x + .22, -.262, z + h - .054 - .02 * q), 'plastic', 'char') for q in range(3)]
    return g
@lru_cache(None)
def plant(kind=0, s=1.):
    """화분: 0 산세베리아 1 큰잎 2 야자"""
    g = G(); r = random.Random(kind + 5); g.lathe([(0, 0), (.13, 0), (.15, .02), (.185, .32), (.19, .34), (.165, .34), (.16, .30), (0, .30)], 'plastic', ('white', 'dgrey', 'rust')[kind], 16); g.lathe([(.16, .305), (0, .31)], 'plastic', 'soil', 12)
    def blade(o, a, L, w, bend, p, n=5):
        dr = np.array([math.cos(a), math.sin(a), 0]); sd = np.array([-dr[1], dr[0], 0]); g.surf(lambda u, v: np.array(o) + dr * bend * L * u ** 2 + np.array([0, 0, L * (u - .35 * bend * u * u)]) + sd * w * (v - .5) * 2 * (math.sin(PI * min(1, .12 + .88 * u)) ** .7) + np.array([0, 0, abs(v - .5) * .3 * w]), n, 2, 'plastic', p, .002)
    if kind == 0: [blade((r.uniform(-.07, .07), r.uniform(-.07, .07), .30), r.random() * 6.28, r.uniform(.45, .85), .032, r.uniform(.02, .16), r.choice(('leaf', 'leaf2')), 4) for _ in range(15)]
    elif kind == 1:
        for _ in range(16):
            a = r.random() * 6.28; h = r.uniform(.5, 1.25); e = np.array([math.cos(a) * r.uniform(.12, .32), math.sin(a) * r.uniform(.12, .32), .30 + h]); g.y((e[0] * .1, e[1] * .1, .3), e, .006, 'plastic', 'leaf2', 4, None, False); blade(e, a, r.uniform(.24, .34), .085, 1.1, r.choice(('leaf', 'leaf', 'leaf2')), 5)
    else:
        for _ in range(4): g.y((r.uniform(-.05, .05), r.uniform(-.05, .05), .3), (r.uniform(-.1, .1), r.uniform(-.1, .1), r.uniform(.7, 1.2)), .014, 'veneer_dark', 'none', 6)
        for _ in range(34): a = r.random() * 6.28; blade((math.cos(a) * .04, math.sin(a) * .04, r.uniform(.7, 1.25)), a, r.uniform(.35, .60), .022, r.uniform(.7, 1.3), r.choice(('leaf', 'leaf2')), 4)
    return g
@lru_cache(None)
def tv(w=1.22, scr=3): h = w * .565; g = G(); g.rb((-w / 2, -.055, 1.25), (w / 2, -.015, 1.25 + h), .008, 'plastic', 'char'); g.q((-w / 2 + .012, -.0555), (w / 2 - .012, -.0555), 1.262, 1.238 + h, d(DSCR, 3), uv=cell(scr)); return g
@lru_cache(None)
def poster(i, w=.42, h=.59, z=1.35): g = G(); g.q((-w / 2, -.004), (w / 2, -.004), z - h / 2, z + h / 2, d(DPOST), uv=cell(i)); return g
@lru_cache(None)
def noticeb(w=1.8, seed=0, h=1.0):
    """게시판"""
    g = G(); r = random.Random(seed); z0 = 1.0; g.b((-w / 2, -.025, z0), (w / 2, 0, z0 + h), 'cork', 'none', 'Y')
    for a, b in (((-w / 2 - .02, -.035, z0 - .02), (w / 2 + .02, 0, z0 + .01)), ((-w / 2 - .02, -.035, z0 + h - .01), (w / 2 + .02, 0, z0 + h + .02)), ((-w / 2 - .02, -.035, z0), (-w / 2 + .01, 0, z0 + h)), ((w / 2 - .01, -.035, z0), (w / 2 + .02, 0, z0 + h))): g.b(a, b, 'metal', 'steel', 'Y')
    x = -w / 2 + .06
    while x < w / 2 - .3:
        for zz in ((z0 + h * .28), (z0 + h * .74)):
            if r.random() < .88: ww = r.choice((.21, .30)); hh = ww * 1.41; xx = x + r.uniform(0, .04); hh = min(hh, h * .44); g.q((xx, -.027), (xx + ww, -.027), zz - hh / 2, zz + hh / 2, d(DPOST), uv=cell(r.randrange(16)))
        x += .34
    return g
@lru_cache(None)
def clock(): g = G(); g.lathe([(0, 0), (.15, 0), (.155, .02), (.14, .032), (.135, .028), (0, .028)], 'plastic', 'char', 24); g2 = G(); g2.merge(g, Rx(PI / 2)); t = np.linspace(0, 2 * PI, 25); P = np.c_[np.cos(t) * .135, np.full(25, -.0285), np.sin(t) * .135]; u0, v0, u1, v1 = cell(1); g2.add(np.r_[[(0, -.0285, 0)], P], (0, -1, 0), np.r_[[((u0 + u1) / 2, (v0 + v1) / 2)], np.c_[(u0 + u1) / 2 + np.cos(t) * (u1 - u0) / 2 * .96, (v0 + v1) / 2 + np.sin(t) * (v1 - v0) / 2 * .96]], [(0, i, i + 1) for i in range(1, 25)], d(DMISC)); return g2
@lru_cache(None)
def bin2():
    """분리수거함 3칸"""
    g = G()
    for i, p in enumerate(('pipe_b', 'pnugreen', 'orange')): x = -.40 + .40 * i; g.rb((x - .19, -.17, 0), (x + .19, .17, .78), .015, 'metal', 'steel'); g.b((x - .19, -.175, .62), (x + .19, -.17, .76), 'plastic', p); g.b((x - .10, -.177, .665), (x + .10, -.174, .705), 'plastic', 'black')
    return g
@lru_cache(None)
def purifier(): g = G(); g.rb((-.16, -.20, 0), (.16, .20, 1.12), .015, 'plastic', 'white'); g.b((-.12, -.203, .70), (.12, -.199, .98), 'plastic', 'char'); g.b((-.10, -.24, .66), (.10, -.20, .68), 'metal', 'steel'); g.y((-.05, -.215, .80), (-.05, -.215, .85), .012, 'plastic', 'red', 6); g.y((.05, -.215, .80), (.05, -.215, .85), .012, 'plastic', 'pipe_b', 6); g.y((.20, -.1, .85), (.20, -.1, 1.15), .042, 'plastic', 'offwhite', 10); return g
@lru_cache(None)
def vending(i=0): g = G(); g.rb((-.55, -.38, .05), (.55, .38, 1.85), .012, 'metal', 'white' if i else 'hydrant'); g.b((-.5, -.33, 0), (.5, .33, .05), 'plastic', 'black', 'zZ'); g.q((-.54, -.3805), (.54, -.3805), .07, 1.83, d(DVEND, 3), uv=(0 if i == 0 else .5, 0, .5 if i == 0 else 1., 1)); return g
@lru_cache(None)
def bench(w=1.6, back=False, p='none', l='veneer'):
    g = G(); [g.rb((-w / 2, -.21 + k * .145, .40), (w / 2, -.21 + k * .145 + .13, .435), .008, l, p) for k in range(3)]
    if back: [g.rb((-w / 2, .23 + k * .02, .56 + k * .15), (w / 2, .255 + k * .02, .68 + k * .15), .008, l, p) for k in range(2)]
    for x in (-w / 2 + .2, w / 2 - .2): g.pipe([(x, -.18, 0), (x, -.18, .39), (x, .20, .39), (x, .20, 0)], .018, 'metal', 'frame', 5); g.pipe([(x, .20, .39), (x, .27, .82)], .015, 'metal', 'frame', 5) if back else None
    return g
@lru_cache(None)
def exting():
    g = G(); g.lathe([(0, 0), (.072, 0), (.078, .012), (.078, .36), (.06, .42), (.028, .445), (.026, .47), (0, .47)], 'plastic', 'hydrant', 14); g.b((-.02, -.05, .47), (.02, .06, .50), 'metal', 'char'); g.b((-.015, -.09, .505), (.015, .05, .52), 'metal', 'char'); g.pipe([(0, .03, .47), (.07, .02, .42), (.088, 0, .28), (.088, 0, .12)], .010, 'plastic', 'rubber', 6); g.q((-.05, -.079), (.05, -.079), .13, .32, d(DMISC), uv=cell(2)); g.lathe([(.10, 0), (.10, .01), (.082, .03), (0, .03)], 'plastic', 'hydrant', 14); return g
@lru_cache(None)
def hydrant():
    """소화전함 (벽 y=0 에 매입, -y 를 봄)"""
    g = G(); g.b((-.35, -.05, .35), (.35, 0, 1.65), 'metal', 'offwhite', 'Y'); g.b((-.33, -.058, .37), (.33, -.05, 1.35), 'metal', 'offwhite', 'Y'); g.q((-.30, -.0585), (.30, -.0585), .95, 1.25, d(DMISC), uv=cell(3)); g.b((.26, -.07, .85), (.29, -.058, .97), 'metal', 'steel'); g.lathe([(0, 0), (.05, 0), (.045, .03), (0, .04)], 'plastic', 'hydrant', 12, f=2) if False else None
    M = T(-.15, -.05, 1.50) @ Rx(PI / 2); h = G(); h.lathe([(.055, 0), (.055, .015), (.04, .045), (0, .055)], 'plastic', 'hydrant', 12); g.merge(h, M); h = G(); h.lathe([(.035, 0), (.035, .01), (0, .012)], 'plastic', 'white', 12); g.merge(h, T(.02, -.05, 1.50) @ Rx(PI / 2)); h = G(); h.lathe([(.05, 0), (.05, .02), (0, .022)], 'metal', 'steel', 12); g.merge(h, T(.18, -.05, 1.50) @ Rx(PI / 2)); return g
# ---------------------------------------------------------------- 실험실
def bottle(g, x, y, z, s=1., p='white', cap='char'): g.lathe([(0, 0), (.032 * s, 0), (.034 * s, .01), (.034 * s, .10 * s), (.014 * s, .135 * s), (.014 * s, .155 * s)], 'plastic', p, 8, (x, y, z)); g.y((x, y, z + .155 * s), (x, y, z + .178 * s), .017 * s, 'plastic', cap, 6)
def flask(g, x, y, z, s=1., p='aqua'): g.lathe([(0, 0), (.045 * s, 0), (.047 * s, .006), (.016 * s, .085 * s), (.016 * s, .13 * s), (.019 * s, .133 * s)], 'marble', p, 10, (x, y, z))
@lru_cache(None)
def labbench(L=3.0, sink=True, seed=0):
    """중앙 실험대: 길이 x"""
    g = G(); r = random.Random(seed); g.rb((-L / 2, -.75, .83), (L / 2, .75, .87), .006, 'plastic', 'char')
    for s in (-1, 1):
        n = max(1, int(L / .75))
        for i in range(n):
            x0 = -L / 2 + .06 + i * (L - .12) / n; x1 = x0 + (L - .12) / n
            if i % 3 == 1: continue
            g.b((x0, s * .70, .08), (x1, s * .12, .83), 'plastic', 'offwhite', 'zZ'); y = s * .70
            for a, b in ((.10, .60), (.62, .80)): g.b((x0 + .008, y, a), (x1 - .008, y + s * .016, b), 'plastic', 'white', 'Y' if s < 0 else 'y'); g.b(((x0 + x1) / 2 - .06, y + s * .016, b - .06), ((x0 + x1) / 2 + .06, y + s * .028, b - .045), 'metal', 'steel')
    g.b((-L / 2 + .06, -.68, 0), (L / 2 - .06, .68, .08), 'plastic', 'char', 'zZ')
    for x in np.arange(-L / 2 + .2, L / 2 - .1, (L - .4) / max(1, round((L - .4) / 1.2))): g.bc(x, 0, .87, .04, .04, .85, 'metal', 'white')
    for z in (1.25, 1.62): g.b((-L / 2 + .15, -.15, z), (L / 2 - .15, .15, z + .02), 'plastic', 'white'); g.pipe([(-L / 2 + .15, -.14, z + .07), (L / 2 - .15, -.14, z + .07)], .005, 'metal', 'steel', 4); g.pipe([(-L / 2 + .15, .14, z + .07), (L / 2 - .15, .14, z + .07)], .005, 'metal', 'steel', 4)
    for z in (.87, 1.27, 1.64):
        for _ in range(int(L * (4 if z > 1 else 3))):
            x = r.uniform(-L / 2 + .25, L / 2 - .5); y = r.uniform(-.09, .09) if z > 1 else r.choice((-1, 1)) * r.uniform(.22, .6)
            if r.random() < .7: bottle(g, x, y, z, r.uniform(.8, 1.25), r.choice(('white', 'white', 'brown', 'brown', 'sky', 'mint')), r.choice(('char', 'red', 'pipe_b', 'white')))
            else: flask(g, x, y, z, r.uniform(.8, 1.4), r.choice(('aqua', 'lime', 'orange', 'white')))
    if sink: x = L / 2 - .30; g.b((x - .22, -.24, .872), (x + .22, .24, .874), 'metal', 'steel'); g.b((x - .19, -.21, .875), (x + .19, .21, .876), 'plastic', 'dgrey'); g.pipe([(x + .24, 0, .87), (x + .24, 0, 1.18), (x + .14, 0, 1.24), (x + .06, 0, 1.18)], .011, 'metal', 'steel', 6)
    for s in (-1, 1): g.b((-L / 2 + .5, s * .16, .88), (-L / 2 + .9, s * .18, .98), 'plastic', 'offwhite')
    return g
@lru_cache(None)
def hood(w=1.5):
    """흄후드"""
    g = G(); g.b((-w / 2, -.36, 0), (w / 2, .40, .82), 'plastic', 'offwhite', 'z')
    for s in (-1, 1): g.b((s * .01, -.378, .06), (s * (w / 2 - .02), -.36, .76), 'plastic', 'white', 'Y'); g.b((s * .06 - .008, -.395, .36), (s * .06 + .008, -.378, .52), 'metal', 'steel')
    g.b((-w / 2, -.40, .82), (w / 2, .40, .87), 'plastic', 'char'); g.b((-w / 2, -.36, .87), (-w / 2 + .10, .40, 2.3), 'metal', 'white'); g.b((w / 2 - .10, -.36, .87), (w / 2, .40, 2.3), 'metal', 'white'); g.b((-w / 2 + .1, .36, .87), (w / 2 - .1, .40, 1.9), 'plastic', 'offwhite'); g.b((-w / 2 + .1, -.36, 1.85), (w / 2 - .1, .40, 2.3), 'metal', 'white'); g.b((-w / 2 + .1, -.30, 1.30), (w / 2 - .1, -.29, 1.85), 'plastic', 'bluegrey'); g.b((-w / 2 + .1, -.32, 1.28), (w / 2 - .1, -.28, 1.31), 'metal', 'steel'); g.q((-w / 2 + .15, -.361), (-w / 2 + .55, -.361), 1.95, 2.15, d(DAPP), uv=cell(3)); g.y((0, .05, 2.3), (0, .05, 2.75), .15, 'metal', 'steel', 12, None, False)
    for x, p in ((-.4, 'brown'), (-.28, 'white'), (.1, 'sky'), (.3, 'brown')): bottle(g, x, .12, .87, 1.4, p)
    return g
@lru_cache(None)
def gascyl(p='pipe_g'): g = G(); g.lathe([(0, 0), (.115, 0), (.115, 1.25), (.09, 1.36), (.035, 1.42), (.035, 1.46)], 'metal', p, 14); g.y((0, 0, 1.46), (0, 0, 1.56), .028, 'metal', 'brass', 8); g.y((-.05, 0, 1.53), (.05, 0, 1.53), .018, 'metal', 'brass', 6); g.lathe([(0, 0), (.035, 0), (.035, .02), (0, .02)], 'plastic', 'white', 10, (.08, -.02, 1.54)); return g
@lru_cache(None)
def ebench(L=1.8, seed=0):
    """전자 작업대: 오실로스코프, 전원, 인두"""
    g = G(); r = random.Random(seed); g.merge(table(L, .75, .74, 'plastic', 'mint', 'frame'), None); g.b((-L / 2, .22, 1.16), (L / 2, .42, 1.18), 'plastic', 'white')
    for x in (-L / 2 + .03, L / 2 - .03): g.b((x - .02, .30, .74), (x + .02, .34, 1.62), 'metal', 'frame')
    def inst(x, w, h, z, i, y=.18): g.rb((x - w / 2, y - .02, z), (x + w / 2, y + .22, z + h), .008, 'plastic', r.choice(('offwhite', 'char', 'grey', 'bluegrey'))); g.q((x - w / 2 + .005, y - .021), (x + w / 2 - .005, y - .021), z + .004, z + h - .004, d(DAPP, 3 if i < 2 else 1), uv=cell(i))
    inst(-L * .30, .36, .19, .74, 0); inst(L * .02, .28, .16, .74, 1); inst(L * .28, .30, .16, 1.18, 2, .20); inst(-L * .1, .32, .13, 1.18, 1, .20); inst(-L * .35, .25, .13, 1.18, 2, .20); g.merge(monitor(4, .50), T(L * .32, .10, .74)); g.merge(keyset(), T(L * .30, -.18, .74)); g.b((-.10, -.20, .74), (.12, -.05, .75), 'plastic', 'pnugreen')
    for _ in range(10): x, y = r.uniform(-.09, .1), r.uniform(-.19, -.06); g.b((x, y, .75), (x + .015, y + .012, .76), 'plastic', r.choice(('black', 'silver', 'red')))
    g.pipe([(-L * .3, -.02, .80), (-L * .22, -.12, .755), (-.05, -.16, .76)], .003, 'plastic', 'red', 3); g.pipe([(-L * .28, -.02, .80), (-L * .18, -.18, .755), (0, -.14, .76)], .003, 'plastic', 'black', 3); return g
@lru_cache(None)
def rack(h=2.0, p='char', leds=True): 
    g = G(); g.b((-.30, -.45, 0), (.30, .45, h), 'metal', p, 'z'); n = int((h - .1) / .175)
    for i in range(n): z = .06 + i * .175; g.q((-.26, -.4505), (.26, -.4505), z, z + .165, d(DAPP, 3), uv=cell(4 + (i * 3) % 4))
    return g
@lru_cache(None)
def rackshelf(w=1.8, h=2.0, dp=.55, seed=0, n=4):
    """철제 선반 + 상자"""
    g = G(); r = random.Random(seed)
    for x in (-w / 2 + .02, w / 2 - .02):
        for y in (-dp / 2 + .02, dp / 2 - .02): g.bc(x, y, 0, .035, .035, h, 'metal', 'bluegrey', 'zZ')
    for i in range(n):
        z = .12 + i * (h - .2) / (n - 1); g.b((-w / 2, -dp / 2, z), (w / 2, dp / 2, z + .03), 'metal', 'bluegrey'); x = -w / 2 + .05
        while i < n and x < w / 2 - .25:
            bw = r.uniform(.24, .46); bh = r.uniform(.16, .38); bd = r.uniform(.3, dp - .08); p = r.choice(('cardboard', 'cardboard', 'cardboard', 'white', 'sky', 'grey'))
            if x + bw > w / 2 - .04: break
            if r.random() < .82:
                if p == 'cardboard': g.b((x, -bd / 2, z + .03), (x + bw, bd / 2, z + .03 + bh), 'plywood', 'oakl', 'z'); g.b((x + bw / 2 - .025, -bd / 2 - .001, z + .03), (x + bw / 2 + .025, bd / 2 + .001, z + .031 + bh), 'plastic', 'beige', 'zxX')
                else: g.rb((x, -bd / 2, z + .03), (x + bw, bd / 2, z + .03 + bh * .8), .012, 'plastic', p)
            x += bw + r.uniform(.02, .10)
    return g
# ---------------------------------------------------------------- 욕실
@lru_cache(None)
def toilet():
    g = G(); g.lathe([(0, 0), (.11, 0), (.115, .05), (.10, .20), (.17, .34), (.19, .39), (.185, .405), (.15, .405), (.13, .36), (.07, .28), (0, .27)], 'marble', 'sheet', 20, (0, -.10, 0), .95, 1.25); g.rb((-.20, .16, .36), (.20, .34, .76), .02, 'marble', 'sheet'); g.lathe([(.12, .41), (.185, .41), (.19, .42), (.185, .432), (.12, .432)], 'plastic', 'sheet', 20, (0, -.10, 0), .95, 1.25); g.rb((-.185, .10, .41), (.185, .17, .80), .02, 'plastic', 'sheet'); g.y((-.13, .15, .70), (-.13, .13, .70), .015, 'metal', 'steel', 8); return g
@lru_cache(None)
def urinal():
    """벽 y=0"""
    g = G(); g.surf(lambda u, v: (.19 * math.cos(PI * (1 - u)) * (1 - .12 * v), -.30 * math.sin(PI * u) * (1 - .62 * v ** 1.6) - .001, .36 + .62 * v), 12, 6, 'marble', 'sheet'); g.surf(lambda u, v: (.155 * math.cos(PI * (1 - u)), -.24 * math.sin(PI * u) * (1 - .5 * v), .40 + .56 * v), 10, 4, 'marble', 'sheet') if False else None; g.b((-.165, -.09, .96), (.165, 0, 1.03), 'marble', 'sheet'); g.b((-.14, -.17, .52), (.14, -.165, .93), 'marble', 'dark'); g.b((-.055, -.06, 1.16), (.055, 0, 1.28), 'metal', 'steel'); g.y((0, -.03, 1.03), (0, -.03, 1.16), .012, 'metal', 'steel', 8); return g
@lru_cache(None)
def basin(n=2):
    """세면대 + 거울 (벽 y=0, -y 쪽)"""
    w = .85 * n; g = G(); g.rb((-w / 2, -.52, .76), (w / 2, 0, .82), .01, 'marble', 'none'); g.b((-w / 2, -.50, .58), (w / 2, -.48, .76), 'marble', 'none'); g.b((-w / 2 + .03, -.012, 1.05), (w / 2 - .03, 0, 1.95), 'metal', 'silver', 'Y', f=6)
    for i in range(n):
        x = -w / 2 + .425 + .85 * i; g.lathe([(0, .70), (.10, .705), (.18, .75), (.205, .823), (.22, .826), (.225, .82)], 'marble', 'sheet', 20, (x, -.27, 0), 1.05, .78); g.pipe([(x, -.05, .82), (x, -.05, .95), (x, -.10, .99), (x, -.17, .955)], .012, 'metal', 'steel', 7); g.b((x - .012, -.06, .99), (x + .012, -.02, 1.01), 'metal', 'steel'); g.rb((x + .28, -.10, .82), (x + .35, -.03, .98), .01, 'plastic', 'white')
    return g
@lru_cache(None)
def stall(n=3, dp=1.35, p='bluegrey'):
    """칸막이 n칸 (뒤벽 y=0, 문은 -dp)"""
    g = G(); w = .92; W = w * n
    for i in range(n + 1): x = -W / 2 + w * i; g.b((x - .012, -dp, .12), (x + .012, 0, 1.98), 'plastic', p, 'z')
    for i in range(n):
        x = -W / 2 + w * i; g.b((x + .012, -dp - .01, .12), (x + .16, -dp + .012, 1.98), 'plastic', p, 'z'); op = i % 3 == 1; M = T(x + .16, -dp, 0) @ Rz(1.35 if op else .0); g.b((0, -.01, .14), (w - .19, .012, 1.96), 'plastic', p, 'z', M=M); g.b((w - .27, -.03, 1.0), (w - .235, .03, 1.03), 'metal', 'steel', M=M); g.merge(toilet(), T(x + w / 2, -.38, 0)); g.y((x + .06, -.62, .70), (x + .06, -.72, .70), .055, 'plastic', 'white', 10)
    g.b((-W / 2, -dp - .012, 1.96), (W / 2, -dp + .014, 2.0), 'metal', 'steel'); return g
@lru_cache(None)
def dryer(): g = G(); g.rb((-.13, -.20, 1.05), (.13, 0, 1.42), .03, 'plastic', 'white'); g.b((-.08, -.202, 1.08), (.08, -.198, 1.12), 'plastic', 'char'); return g
# ---------------------------------------------------------------- 기숙사
@lru_cache(None)
def bed(seed=0):
    """길이 y(머리 +y)"""
    g = G(); r = random.Random(seed); w, L = .95, 2.02
    for y in (-L / 2, L / 2 - .03): g.b((-w / 2, y, 0), (w / 2, y + .03, .82 if y > 0 else .48), 'veneer', 'oakl', 'z')
    for x in (-w / 2, w / 2 - .025): g.b((x, -L / 2, .22), (x + .025, L / 2, .38), 'veneer', 'oakl')
    g.b((-w / 2 + .02, -L / 2 + .03, .24), (w / 2 - .02, L / 2 - .03, .26), 'plywood'); g.rb((-w / 2 + .03, -L / 2 + .04, .26), (w / 2 - .03, L / 2 - .04, .46), .035, 'fabric', 'sheet'); q = [r.uniform(0, 6) for _ in range(4)]
    g.surf(lambda u, v: (-w / 2 - .02 + (w + .04) * u, -L / 2 + .02 + 1.42 * v, .485 + .028 * math.sin(u * 9 + v * 4 + q[0]) * math.sin(v * 11 + q[1]) + .018 * math.sin(u * 17 + q[2]) * math.sin(v * 7) - .22 * max(0, abs(u - .5) * 2 - .90) * 5 * .5 + .035 * max(0, v - .9) * 10), 14, 16, 'fabric', 'v_blanket', .02); g.surf(lambda u, v: (-.31 + .62 * u, L / 2 - .46 + .38 * v, .465 + .125 * (math.sin(PI * u) * math.sin(PI * v)) ** .42), 9, 7, 'fabric', 'sheet'); return g
@lru_cache(None)
def wardrobe(w=.8, h=2.05): g = G(); g.b((-w / 2, -.28, 0), (w / 2, .28, h), 'veneer', 'oakl', 'z'); [g.b((x0, -.298, .08), (x1, -.28, h - .02), 'veneer', 'oakl', 'Y') for x0, x1 in ((-w / 2 + .004, -.003), (.003, w / 2 - .004))]; [g.b((s * .035 - .006, -.318, .95), (s * .035 + .006, -.298, 1.2), 'metal', 'steel') for s in (-1, 1)]; return g
@lru_cache(None)
def desk_d(seed=0):
    """기숙사 책상 + 책꽂이"""
    g = G(); r = random.Random(seed); w = 1.1; g.rb((-w / 2, -.30, .70), (w / 2, .30, .73), .006, 'veneer', 'oakl'); g.b((-w / 2, -.28, 0), (-w / 2 + .022, .30, .70), 'veneer', 'oakl'); g.b((w / 2 - .022, -.28, 0), (w / 2, .30, .70), 'veneer', 'oakl'); g.b((-w / 2, .28, .3), (w / 2, .30, 1.55), 'veneer', 'oakl'); g.b((w / 2 - .42, -.26, .08), (w / 2 - .022, .28, .66), 'veneer', 'oakl')
    for z in (.10, .30, .49): g.b((w / 2 - .415, -.275, z), (w / 2 - .027, -.26, z + .17), 'veneer', 'oakl'); g.b((w / 2 - .27, -.285, z + .12), (w / 2 - .17, -.275, z + .13), 'metal', 'steel')
    for z in (1.10, 1.53): g.b((-w / 2, .06, z), (w / 2, .28, z + .02), 'veneer', 'oakl')
    for x in (-w / 2, w / 2 - .02, .05): g.b((x, .06, .73), (x + .02, .28, 1.55), 'veneer', 'oakl')
    for x0, x1, z, row in ((-.50, -.05, 1.12, 0), (.10, .45, 1.12, 1), (.10, .40, .73, 2)): g.b((x0, .10, z), (x1, .26, z + .25), 'plastic', 'offwhite', 'yz'); g.q((x0, .10), (x1, .10), z, z + .25, d(DBOOK), uv=(.1 * row, 1 - (row + 1) / 4 + .006, .1 * row + (x1 - x0) / .8, 1 - row / 4 - .01))
    g.merge(monitor(5 + seed % 3, .48), T(-.22, .02, .73)); g.merge(keyset(), T(-.22, -.18, .73)); g.y((.40, -.05, .73), (.40, -.05, .745), .06, 'plastic', 'white', 12); g.pipe([(.40, -.05, .74), (.42, .05, 1.0), (.33, -.06, 1.08)], .008, 'plastic', 'white', 5); g.rb((.22, -.11, 1.06), (.36, -.03, 1.085), .008, 'plastic', 'white'); return g
@lru_cache(None)
def fridge(w=.48, h=.86, p='white'): g = G(); g.rb((-w / 2, -.24, .02), (w / 2, .24, h), .012, 'plastic', p); g.b((-w / 2 + .03, -.247, h * .70), (w / 2 - .03, -.24, h * .705), 'plastic', 'grey'); g.b((w / 2 - .06, -.262, h * .45), (w / 2 - .04, -.24, h * .66), 'metal', 'steel'); return g
@lru_cache(None)
def washer(i=0): g = G(); g.rb((-.30, -.31, 0), (.30, .31, .87), .012, 'plastic', 'white'); g.q((-.295, -.3105), (.295, -.3105), .01, .86, d(DAPP), uv=(.0, 0, .25, .25) if i == 0 else (.25, 0, .5, .25)); return g
# ---------------------------------------------------------------- 예술/음악/체력
@lru_cache(None)
def easel(i=0):
    g = G()
    for s in (-1, 1): g.b((s * .28 - .015, -.02, 0), (s * .28 + .015, .02, 1.72), 'plywood', 'none', M=T(0, 0, 0) @ Rx(-.16))
    g.b((-.015, .45, 0), (.015, .48, 1.55), 'plywood', M=T(0, .06, 0) @ Rx(.20)); g.b((-.33, -.06, .62), (.33, .02, .65), 'plywood', M=Rx(-.16)); g.b((-.28, -.02, 1.35), (.28, .0, 1.39), 'plywood', M=Rx(-.16)); M = Rx(-.16); w, h = (.60, .75) if i % 2 else (.52, .65); g.b((-w / 2, -.045, .66), (w / 2, -.022, .66 + h), 'plastic', 'offwhite', M=M); P = xf(M, np.array([(-w / 2, -.0455, .66), (w / 2, -.0455, .66), (w / 2, -.0455, .66 + h), (-w / 2, -.0455, .66 + h)])); u0, v0, u1, v1 = cell(i % 16); g.quads(P[None], d(DPAINT), np.array([[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]])); return g
@lru_cache(None)
def piano():
    g = G(); g.rb((-.74, -.05, .0), (.74, .28, 1.22), .012, 'plastic', 'black'); g.rb((-.74, -.33, .60), (.74, -.03, .74), .012, 'plastic', 'black'); g.flat(-.62, -.31, .62, -.17, .7405, d(DMISC), cell(4)); g.b((-.74, -.33, 0), (-.68, -.24, .62), 'plastic', 'black'); g.b((.68, -.33, 0), (.74, -.24, .62), 'plastic', 'black'); g.b((-.45, -.09, .80), (.45, -.05, 1.05), 'plastic', 'black', M=Rx(0)); g.b((-.14, -.093, .83), (.16, -.091, 1.04), 'plastic', 'white'); g.rb((-.38, -.78, .44), (.38, -.45, .50), .02, 'leather', 'black')
    for x in (-.33, .33):
        for y in (-.74, -.49): g.bc(x, y, 0, .04, .04, .44, 'plastic', 'black')
    [g.b((x - .025, -.14, .04), (x + .025, -.04, .055), 'metal', 'brass') for x in (-.1, 0, .1)]; return g
@lru_cache(None)
def mstand(): g = G(); [g.y((0, 0, .18), (math.cos(a) * .24, math.sin(a) * .24, .01), .008, 'metal', 'char', 5, None, False) for a in (.5, 2.6, 4.7)]; g.y((0, 0, .1), (0, 0, 1.05), .010, 'metal', 'char', 6); g.surf(lambda u, v: (-.25 + .5 * u, -.10 + .16 * v, 1.0 + .30 * v), 1, 1, 'plastic', 'char', .006); g.surf(lambda u, v: (-.20 + .40 * u, -.10 + .15 * v, 1.01 + .28 * v), 1, 1, 'plastic', 'white'); return g
@lru_cache(None)
def drums():
    g = G(); dr = lambda x, y, z, r, h, p, M=None: (g.y((x, y, z), (x, y, z + h), r, 'plastic', p, 16, None, False), g.lathe([(r, 0), (0, .001)], 'plastic', 'sheet', 16, (x, y, z + h)), g.lathe([(r + .008, -.02), (r + .008, .004), (r - .01, .008)], 'metal', 'steel', 16, (x, y, z + h)))
    g.y((0, .05, .28), (0, .48, .28), .28, 'plastic', 'maroon', 20); dr(-.42, -.25, .52, .18, .15, 'steel'); dr(-.18, .12, .72, .15, .20, 'maroon'); dr(.18, .12, .72, .15, .20, 'maroon'); dr(.48, -.20, .20, .20, .42, 'maroon')
    for x, y, z, r in ((-.70, .0, .92, .19), (-.52, .45, 1.30, .23), (.58, .40, 1.25, .26)): g.y((x, y, 0), (x, y, z), .010, 'metal', 'steel', 5); g.lathe([(r, 0), (r * .3, .018), (.03, .04), (0, .042)], 'metal', 'brass', 18, (x, y, z)); g.lathe([(0, -.002), (r, -.002)][::-1], 'metal', 'brass', 18, (x, y, z))
    g.merge(stool('char', .5), T(0, -.62, 0)); return g
@lru_cache(None)
def treadmill(): g = G(); g.rb((-.40, -.95, .06), (.40, .85, .18), .03, 'plastic', 'char'); g.b((-.26, -.92, .18), (.26, .62, .185), 'plastic', 'rubber'); [g.pipe([(s * .36, .55, .15), (s * .36, .75, 1.15), (s * .36, .20, 1.05)], .025, 'metal', 'frame', 6) for s in (-1, 1)]; g.rb((-.38, .66, 1.10), (.38, .78, 1.45), .03, 'plastic', 'char'); g.q((-.18, .658), (.18, .658), 1.18, 1.40, d(DSCR, 3), uv=cell(6)); return g
@lru_cache(None)
def dumbrack():
    g = G(); [g.b((s * .85 - .03, -.25, 0), (s * .85 + .03, .25, .95), 'metal', 'char') for s in (-1, 1)]
    for z, y in ((.35, -.08), (.75, .06)):
        g.b((-.85, y - .16, z), (.85, y + .16, z + .03), 'metal', 'char')
        for k in range(8): x = -.72 + k * .205; r = .045 + .006 * k; [g.y((x, y + q * .13, z + .08), (x, y + q * .06, z + .08), r, 'plastic', 'rubber', 10) for q in (-1, 1)]; g.y((x, y - .07, z + .08), (x, y + .07, z + .08), .014, 'metal', 'steel', 6)
    return g
@lru_cache(None)
def benchpress():
    g = G(); g.rb((-.14, -.75, .40), (.14, .55, .47), .03, 'leather', 'char'); g.b((-.04, -.65, .05), (.04, .45, .11), 'metal', 'red'); [g.b((-.25, y - .03, 0), (.25, y + .03, .05), 'metal', 'red') for y in (-.65, .45)]; [g.b((-.03, y - .03, .05), (.03, y + .03, .40), 'metal', 'red') for y in (-.6, .4)]; [g.b((s * .48 - .03, .42, 0), (s * .48 + .03, .48, 1.05), 'metal', 'red') for s in (-1, 1)]; g.b((-.48, .43, .02), (.48, .47, .07), 'metal', 'red'); g.y((-1.0, .40, 1.02), (1.0, .40, 1.02), .014, 'metal', 'steel', 8); [g.y((s * .72, .40, 1.02), (s * .80, .40, 1.02), .21, 'plastic', 'rubber', 20) for s in (-1, 1)]; [g.y((s * .81, .40, 1.02), (s * .86, .40, 1.02), .15, 'plastic', 'rubber', 18) for s in (-1, 1)]; return g
@lru_cache(None)
def pedestal(h=1.0, k=0):
    """좌대 + 도자기/조형물"""
    g = G(); g.b((-.22, -.22, 0), (.22, .22, h), 'plastic', 'white', 'z')
    V = [[(0, 0), (.06, 0), (.07, .01), (.13, .12), (.145, .20), (.12, .28), (.06, .33), (.045, .37), (.06, .40)], [(0, 0), (.05, 0), (.11, .10), (.10, .22), (.05, .32), (.035, .44), (.05, .50)], [(0, 0), (.05, 0), (.055, .02), (.15, .10), (.17, .14), (.165, .145), (0, .06)], [(0, 0), (.10, 0), (.11, .18), (.09, .30), (.10, .34), (.075, .345)]]
    if k < 4: g.lathe(V[k], 'marble', ('mint', 'offwhite', 'aqua', 'rust')[k], 24, (0, 0, h))
    elif k == 4: t = np.linspace(0, 2 * PI, 40); g.pipe([(.16 * math.sin(a) * (1 + .3 * math.cos(3 * a)), .10 * math.cos(2 * a), h + .22 + .17 * math.cos(a) * (1 + .2 * math.sin(3 * a))) for a in t], .030, 'metal', 'brass', 7)
    else: g.rb((-.12, -.10, h), (.12, .10, h + .10), .02, 'marble'); g.lathe([(0, 0), (.09, 0), (.07, .10), (.05, .16), (.05, .20), (.085, .27), (.095, .34), (.07, .42), (0, .445)], 'marble', 'sheet', 18, (0, 0, h + .10), .92, 1.)
    return g
@lru_cache(None)
def guitar(): g = G(); g.lathe([(0, 0), (.19, 0), (.19, .09), (0, .09)], 'veneer', 'orange', 18, sy=1.15); g.lathe([(0, 0), (.14, 0), (.14, .09), (0, .09)], 'veneer', 'orange', 16, (0, .24, 0)); g.b((-.028, .30, .07), (.028, .80, .095), 'veneer_dark', 'walnut'); g.b((-.04, .80, .06), (.04, .95, .085), 'veneer_dark', 'walnut'); g.lathe([(.05, .0905), (0, .0905)], 'plastic', 'black', 14, (0, .12, 0)); r = G(); r.merge(g, T(0, .12, .10) @ Rx(PI / 2 - .22)); return r
# ---------------------------------------------------------------- 도서관/식당/매장
@lru_cache(None)
def libstack(L=3.6, seed=0):
    """양면 서가, 길이 y"""
    g = G(); n = int(round(L / .9)); w = L / n
    for i in range(n):
        for s in (0, 1): g.merge(shelf_b(w, 2.15, .26, 6, seed * 7 + i * 2 + s, 'offwhite', 'metal', False), T((.13 if s else -.13), -L / 2 + w * (i + .5), 0) @ Rz(PI / 2 if s else -PI / 2))
    for s in (-1, 1): g.b((-.28, s * L / 2 - (.0 if s > 0 else .03), 0), (.28, s * L / 2 + (.03 if s > 0 else 0), 2.22), 'veneer', 'oakl')
    g.b((-.28, -L / 2, 2.17), (.28, L / 2, 2.22), 'veneer', 'oakl', 'yY'); g.b((-.10, -L / 2 - .036, 1.55), (.10, -L / 2 - .03, 1.85), 'plastic', 'pnublue', 'Y'); return g
@lru_cache(None)
def readtable(L=2.4, part=False, lamp=False):
    """열람 책상(양쪽 앉음), 길이 x"""
    g = G(); g.rb((-L / 2, -.60, .705), (L / 2, .60, .735), .008, 'veneer', 'oakl')
    for x in (-L / 2 + .15, L / 2 - .15): g.b((x - .025, -.52, 0), (x + .025, .52, .70), 'veneer', 'oakl')
    g.b((-L / 2 + .17, -.02, .45), (L / 2 - .17, .02, .70), 'veneer', 'oakl')
    if part:
        g.b((-L / 2, -.012, .735), (L / 2, .012, 1.18), 'plastic', 'offwhite'); n = int(round(L / .8)); [g.b((-L / 2 + L * k / n - .01, -.58, .735), (-L / 2 + L * k / n + .01, .58, 1.18), 'plastic', 'offwhite') for k in range(n + 1)]; [g.b((-L / 2 + L * (k + .5) / n - .25, s * .02, 1.10), (-L / 2 + L * (k + .5) / n + .25, s * .06, 1.13), 'plastic', 'lampw', f=2) for k in range(n) for s in (-1, 1)]
    if lamp: g.b((-L / 2 + .3, -.05, 1.10), (L / 2 - .3, .05, 1.13), 'metal', 'char'); [g.b((x - .015, -.015, .735), (x + .015, .015, 1.10), 'metal', 'char') for x in (-L / 2 + .4, L / 2 - .4)]; g.b((-L / 2 + .32, -.045, 1.096), (L / 2 - .32, .045, 1.10), 'plastic', 'lampw', 'Z', f=2)
    return g
@lru_cache(None)
def chair_w(p='oakl'):
    """나무 의자"""
    g = G()
    for s in (-1, 1): g.b((s * .19 - .015, -.20, 0), (s * .19 + .015, -.17, .82), 'veneer', p, M=Rx(0)); g.b((s * .19 - .015, .17, 0), (s * .19 + .015, .20, .43), 'veneer', p); g.b((s * .19 - .01, -.17, .20), (s * .19 + .01, .17, .23), 'veneer', p)
    g.rb((-.215, -.205, .43), (.215, .215, .46), .01, 'fabric', 'v_fab'); g.b((-.19, -.20, .66), (.19, -.18, .80), 'veneer', p); return g
@lru_cache(None)
def cafeset():
    """학생식당 4인 붙박이 식탁, 길이 x"""
    g = G(); g.rb((-.60, -.38, .70), (.60, .38, .73), .008, 'plastic', 'offwhite'); g.b((-.045, -.30, .04), (.045, .30, .10), 'metal', 'steel'); g.pipe([(0, -.3, .07), (0, -.3, .70)], .03, 'metal', 'steel', 6); g.pipe([(0, .3, .07), (0, .3, .70)], .03, 'metal', 'steel', 6)
    for sx in (-1, 1):
        for sy in (-1, 1): g.pipe([(0, sy * .3, .12), (sx * .30, sy * .62, .12), (sx * .30, sy * .62, .42)], .02, 'metal', 'steel', 6); g.lathe([(0, .42), (.165, .42), (.175, .435), (.165, .45), (0, .452)], 'plastic', 'v_chair', 14, (sx * .30, sy * .62, 0))
    for sx in (-1, 1): g.bc(sx * .30, 0, 0, .06, .5, .04, 'metal', 'steel') if False else None
    return g
@lru_cache(None)
def counter(L=2.0, p='white', top='marble', h=1.05, scr=False):
    g = G(); g.b((-L / 2, -.30, 0), (L / 2, .30, h - .04), 'veneer', 'oakl') if p == 'wood' else g.b((-L / 2, -.30, 0), (L / 2, .30, h - .04), 'plastic', p); g.rb((-L / 2 - .02, -.35, h - .04), (L / 2 + .02, .33, h), .008, top); 
    if scr: g.b((-.18, -.02, h), (.18, .02, h + .28), 'plastic', 'char'); g.q((-.16, -.021), (.16, -.021), h + .03, h + .26, d(DSCR, 3), uv=cell(7)); g.rb((.25, -.12, h), (.40, .10, h + .12), .01, 'plastic', 'char')
    return g
@lru_cache(None)
def coffeem(): g = G(); g.rb((-.38, -.28, 0), (.38, .28, .48), .02, 'metal', 'steel'); g.b((-.34, -.30, .02), (.34, -.12, .06), 'metal', 'frame'); g.b((-.34, -.285, .32), (.34, -.28, .44), 'plastic', 'char'); [g.y((x, -.20, .28), (x, -.20, .33), .035, 'metal', 'frame', 10) for x in (-.18, .18)]; [g.pipe([(x, -.20, .29), (x, -.34, .27)], .012, 'plastic', 'black', 6) for x in (-.18, .18)]; [g.lathe([(.02, .48), (.035, .56), (.033, .56)], 'marble', 'sheet', 10, (-.28 + k * .09, 0, 0)) for k in range(7)]; return g
@lru_cache(None)
def gondola(L=1.8, seed=0, two=True):
    """매장 진열대, 길이 x"""
    g = G(); r = random.Random(seed); g.b((-L / 2, -.03, 0), (L / 2, .03, 1.45), 'metal', 'white')
    for s in ((-1, 1) if two else (-1,)):
        for k, z in enumerate((.12, .45, .78, 1.11)):
            dp = .42 if k == 0 else .34; g.b((-L / 2, min(s * .03, s * dp), z), (L / 2, max(s * .03, s * dp), z + .025), 'metal', 'white'); row = r.randrange(4); a, b = ((-L / 2 + .02, s * (dp - .03)), (L / 2 - .02, s * (dp - .03))); a, b = (a, b) if s < 0 else (b, a); g.q(a, b, z + .025, z + .27, d(DGOOD), uv=(0, 1 - (row + 1) / 4 + .004, 1, 1 - row / 4 - .004)); g.b((-L / 2 + .02, min(s * .03, s * (dp - .031)), z + .265), (L / 2 - .02, max(s * .03, s * (dp - .031)), z + .27), 'plastic', 'grey', 'z')
    return g
@lru_cache(None)
def showcase(L=2.4, i=0):
    """벽 냉장 진열장"""
    g = G(); g.b((-L / 2, -.35, 0), (L / 2, .35, .35), 'plastic', 'white'); g.b((-L / 2, .28, .35), (L / 2, .35, 2.0), 'plastic', 'white'); g.b((-L / 2, -.35, 1.92), (L / 2, .35, 2.1), 'plastic', 'white'); g.b((-L / 2, -.355, 1.93), (L / 2, -.35, 2.08), 'plastic', 'pnublue'); g.b((-L / 2 + .02, -.30, 1.905), (L / 2 - .02, -.22, 1.92), 'plastic', 'lampw', f=2)
    for x in (-L / 2, L / 2 - .03): g.b((x, -.35, .35), (x + .03, .30, 1.92), 'plastic', 'white')
    for k, z in enumerate((.36, .74, 1.12, 1.50)): g.b((-L / 2 + .03, -.26 + .05 * k, z), (L / 2 - .03, .28, z + .02), 'metal', 'white'); g.q((-L / 2 + .04, -.24 + .05 * k), (L / 2 - .04, -.24 + .05 * k), z + .02, z + .30, d(DGOOD, 3), uv=(0, 1 - ((k + i) % 4 + 1) / 4 + .004, 1, 1 - ((k + i) % 4) / 4 - .004))
    return g
@lru_cache(None)
def ktable(L=1.8): g = G(); g.rb((-L / 2, -.38, .82), (L / 2, .38, .86), .008, 'metal', 'steel'); [g.y((x, y, 0), (x, y, .82), .02, 'metal', 'steel', 7, None, False) for x in (-L / 2 + .06, L / 2 - .06) for y in (-.32, .32)]; g.b((-L / 2 + .04, -.34, .22), (L / 2 - .04, .34, .24), 'metal', 'steel'); [g.lathe([(0, 0), (r_, 0), (r_ + .005, h_), (r_ - .005, h_)], 'metal', 'steel', 14, (x, y, z)) for x, y, z, r_, h_ in ((-.5, .1, .86, .17, .20), (.1, -.1, .86, .13, .12), (.5, 0, .24, .20, .26), (-.3, 0, .24, .18, .18))]; return g
@lru_cache(None)
def range_k(n=3):
    """조리대 + 후드"""
    L = .8 * n; g = G(); g.rb((-L / 2, -.40, 0), (L / 2, .38, .84), .01, 'metal', 'steel'); g.b((-L / 2, .34, .84), (L / 2, .38, 1.0), 'metal', 'steel')
    for i in range(n): x = -L / 2 + .4 + .8 * i; g.lathe([(.20, 0), (.20, .03), (.10, .05), (0, .05)], 'metal', 'char', 14, (x, 0, .84)); g.y((x - .1, -.405, .72), (x - .1, -.43, .72), .022, 'plastic', 'char', 8); g.lathe([(0, .06), (.18, .06), (.24, .26), (.23, .26)], 'metal', 'steel', 18, (x, 0, .84)) if i % 2 == 0 else None
    P = lambda z, a, b: [(-L / 2 - a, -.5 - b, z), (L / 2 + a, -.5 - b, z), (L / 2 + a, .38, z), (-L / 2 - a, .38, z)]; lo, hi = P(1.95, .1, .15), P(2.35, -.3, -.4)
    for i in range(4): j = (i + 1) % 4; g.quads(np.array([[lo[i], lo[j], hi[j], hi[i]]]), c('metal', 'steel'))
    g.b((-L / 2 - .1, -.65, 1.88), (L / 2 + .1, .38, 1.95), 'metal', 'steel', 'zZ'); g.b((-L / 2 + .3, -.10, 2.35), (L / 2 - .3, .38, 2.72), 'metal', 'steel', 'zZ'); return g
@lru_cache(None)
def pump(p='pipe_b'):
    g = G(); g.b((-.55, -.28, 0), (.55, .28, .14), 'concrete_in'); g.y((-.45, 0, .42), (.05, 0, .42), .19, 'metal', p, 16); [g.y((-.42 + k * .06, 0, .42), (-.41 + k * .06, 0, .42), .205, 'metal', p, 16) for k in range(8)]; g.y((.05, 0, .42), (.18, 0, .42), .05, 'metal', 'steel', 8); g.y((.18, 0, .42), (.42, 0, .42), .22, 'metal', p, 16); g.y((.30, 0, .42), (.30, 0, 1.6), .055, 'metal', p, 10, None, False); g.y((.42, 0, .42), (.9, 0, .42), .055, 'metal', p, 10, None, False); g.y((.30, 0, .85), (.30, 0, .90), .10, 'metal', p, 12); g.y((.30, -.12, 1.15), (.30, -.24, 1.15), .012, 'metal', 'steel', 5); t = np.linspace(0, 2 * PI, 13); g.pipe([(.30 + .10 * math.cos(a), -.24, 1.15 + .10 * math.sin(a)) for a in t], .012, 'metal', 'red', 5); return g
@lru_cache(None)
def tankv(r=.6, h=1.9, p='steel'): g = G(); g.lathe([(0, .25), (r * .6, .27), (r, .42), (r, h - .15), (r * .6, h), (0, h + .03)], 'metal', p, 22); [g.y((math.cos(a) * r * .8, math.sin(a) * r * .8, 0), (math.cos(a) * r * .8, math.sin(a) * r * .8, .42), .04, 'metal', 'frame', 6) for a in (.8, 2.4, 3.9, 5.5)]; [g.y((0, 0, z), (0, 0, z + .03), r + .008, 'metal', 'frame', 22, None, False) for z in (.8, 1.4)]; g.y((0, -r - .02, 1.1), (0, -r - .08, 1.1), .05, 'metal', 'brass', 10); return g
@lru_cache(None)
def panelb(w=.8, h=2.0, n=2): 
    g = G(); W = w * n; g.b((-W / 2, -.18, 0), (W / 2, .18, h), 'metal', 'putty', 'z')
    for i in range(n): x = -W / 2 + w * i; g.b((x + .01, -.195, .08), (x + w - .01, -.18, h - .03), 'metal', 'putty', 'Y'); g.q((x + .12, -.1955), (x + w - .12, -.1955), h - .62, h - .22, d(DAPP, 3), uv=cell(8 + i % 2)); g.b((x + w - .08, -.215, 1.0), (x + w - .06, -.195, 1.14), 'metal', 'frame')
    return g
@lru_cache(None)
def cages(w=1.2): 
    g = G(); [g.y((x, y, 0), (x, y, 1.9), .016, 'metal', 'steel', 6, None, False) for x in (-w / 2, w / 2) for y in (-.28, .28)]
    for k in range(5):
        z = .22 + k * .34; g.b((-w / 2, -.28, z), (w / 2, .28, z + .012), 'metal', 'steel')
        for i in range(4): x = -w / 2 + .15 + i * (w - .3) / 3; g.rb((x - .125, -.24, z + .012), (x + .125, .22, z + .19), .015, 'plastic', 'cream'); g.b((x - .13, -.245, z + .19), (x + .13, .225, z + .215), 'metal', 'steel'); g.b((x - .04, -.246, z + .09), (x + .04, -.241, z + .14), 'plastic', 'white')
    return g
@lru_cache(None)
def lathe_m(p='mint'):
    """선반(공작기계)"""
    g = G(); g.b((-.95, -.30, 0), (-.40, .30, .72), 'metal', p, 'z'); g.b((.45, -.30, 0), (.95, .30, .72), 'metal', p, 'z'); g.b((-.95, -.38, .72), (.95, .38, .76), 'metal', 'frame'); g.b((-.95, -.15, .76), (.95, .15, .92), 'metal', p); g.rb((-.95, -.24, .92), (-.42, .26, 1.32), .02, 'metal', p); g.y((-.42, 0, 1.12), (-.32, 0, 1.12), .13, 'metal', 'steel', 18); g.y((-.32, 0, 1.12), (.25, 0, 1.12), .03, 'metal', 'steel', 10); g.rb((.45, -.12, .92), (.80, .12, 1.22), .02, 'metal', p); g.y((.45, 0, 1.12), (.25, 0, 1.12), .035, 'metal', 'steel', 10, .008); g.b((-.12, -.36, .90), (.14, .22, 1.0), 'metal', p); g.b((-.04, -.14, 1.0), (.06, .02, 1.12), 'metal', 'steel'); g.y((.0, -.36, .84), (.0, -.42, .84), .08, 'metal', 'steel', 14); g.q((-.90, -.241), (-.50, -.241), 1.0, 1.28, d(DAPP), uv=cell(3)); return g
@lru_cache(None)
def cnc():
    g = G(); g.rb((-1.1, -.80, 0), (1.1, .80, 1.95), .02, 'metal', 'offwhite'); g.b((-.75, -.815, .70), (.35, -.80, 1.75), 'plastic', 'bluegrey'); g.b((-.72, -.82, .73), (.32, -.815, 1.72), 'plastic', 'screen'); g.b((.25, -.85, 1.0), (.28, -.815, 1.35), 'metal', 'steel'); g.rb((.48, -.95, .95), (1.02, -.80, 1.60), .02, 'plastic', 'char'); g.q((.52, -.951), (.98, -.951), 1.25, 1.55, d(DSCR, 3), uv=cell(4)); g.q((.52, -.951), (.98, -.951), .98, 1.22, d(DAPP), uv=cell(3)); g.y((.9, .5, 1.95), (.9, .5, 2.25), .03, 'plastic', 'lime', 8, f=2); g.b((-1.1, -.805, .10), (1.1, -.80, .16), 'plastic', 'pnublue'); return g
@lru_cache(None)
def workbench(L=1.8, seed=0):
    g = G(); r = random.Random(seed); g.rb((-L / 2, -.38, .78), (L / 2, .38, .84), .008, 'plywood', 'oakl'); [g.b((x - .035, y - .035, 0), (x + .035, y + .035, .78), 'metal', 'pipe_b') for x in (-L / 2 + .08, L / 2 - .08) for y in (-.31, .31)]; g.b((-L / 2 + .06, -.34, .20), (L / 2 - .06, .34, .23), 'metal', 'pipe_b'); g.b((-.30, -.36, .55), (.30, .30, .77), 'metal', 'pipe_b'); g.rb((-L / 2 + .12, -.42, .84), (-L / 2 + .34, -.10, 1.0), .015, 'metal', 'pipe_b'); g.b((-L / 2 + .14, -.46, .93), (-L / 2 + .32, -.42, 1.02), 'metal', 'steel')
    for _ in range(7): x = r.uniform(-L / 2 + .5, L / 2 - .15); y = r.uniform(-.2, .28); g.b((x, y, .84), (x + r.uniform(.05, .22), y + r.uniform(.03, .10), .84 + r.uniform(.02, .12)), 'metal', r.choice(('steel', 'red', 'char', 'pipe_y')))
    return g
@lru_cache(None)
def drillp(): g = G(); g.b((-.25, -.25, 0), (.25, .30, .06), 'metal', 'frame'); g.y((0, .18, .05), (0, .18, 1.75), .05, 'metal', 'steel', 10); g.rb((-.15, -.28, 1.30), (.15, .35, 1.68), .03, 'metal', 'mint'); g.y((0, -.14, 1.02), (0, -.14, 1.30), .03, 'metal', 'steel', 8, None, False); g.y((0, -.14, .92), (0, -.14, 1.02), .008, 'metal', 'steel', 5); g.b((-.18, -.30, .80), (.18, .14, .84), 'metal', 'frame'); [g.pipe([(.15, -.05, 1.42), (.22, -.05 + .2 * math.cos(a), 1.42 + .2 * math.sin(a))], .009, 'metal', 'steel', 5) for a in (.5, 2.6, 4.7)]; return g
@lru_cache(None)
def airduct(L=4.0, r=.25): g = G(); g.y((-L / 2, 0, 0), (L / 2, 0, 0), r, 'metal', 'steel', 14, None, False); [g.y((x, 0, 0), (x + .03, 0, 0), r + .02, 'metal', 'steel', 14, None, False) for x in np.arange(-L / 2, L / 2, 1.)]; return g
# ---------------------------------------------------------------- 큰 공간
@lru_cache(None)
def audseat(p='maroon'): g = G(); g.rb((-.22, -.22, .38), (.22, .20, .48), .04, 'fabric', p); g.rb((-.23, -.30, .42), (.23, -.19, 1.0), .04, 'fabric', p); [g.b((s * .27 - .025, -.26, .0), (s * .27 + .025, .14, .62), 'veneer_dark', 'walnut') for s in (-1, 1)]; return g
@lru_cache(None)
def hoop():
    """농구대(벽 고정). 원점 = 백보드 아래 바닥, 코트는 -y"""
    g = G(); [g.pipe([(s * .5, .02, 3.3), (s * .5, 1.6, 3.5)], .04, 'metal', 'white', 6) for s in (-1, 1)]; g.b((-.90, -.02, 2.90), (.90, .02, 3.95), 'plastic', 'white'); 
    for a, b in (((-.9, -.025, 2.90), (.9, -.02, 2.95)), ((-.9, -.025, 3.90), (.9, -.02, 3.95)), ((-.9, -.025, 2.9), (-.85, -.02, 3.95)), ((.85, -.025, 2.9), (.9, -.02, 3.95)), ((-.30, -.025, 3.05), (.30, -.02, 3.10)), ((-.30, -.025, 3.45), (.30, -.02, 3.50)), ((-.30, -.025, 3.05), (-.25, -.02, 3.5)), ((.25, -.025, 3.05), (.30, -.02, 3.5))): g.b(a, b, 'plastic', 'orange')
    t = np.linspace(0, 2 * PI, 19); g.pipe([(.225 * math.cos(a), -.375 + .225 * math.sin(a), 3.05) for a in t], .010, 'metal', 'orange', 5); g.b((-.08, -.16, 3.0), (.08, -.02, 3.06), 'metal', 'orange')
    for k in range(12): a = k * PI / 6; b = a + PI / 12; g.pipe([(.22 * math.cos(a), -.375 + .22 * math.sin(a), 3.04), (.17 * math.cos(b), -.375 + .17 * math.sin(b), 2.85), (.13 * math.cos(a), -.375 + .13 * math.sin(a), 2.65)], .004, 'plastic', 'white', 3)
    return g
def ball(p='orange', r=.12): g = G(); t = np.linspace(-PI / 2, PI / 2, 9); return g.lathe([(max(.0001, math.cos(a) * r), r + math.sin(a) * r) for a in t], 'leather', p, 16)
@lru_cache(None)
def judge(L=4.2): g = G(); g.b((-L / 2, -.35, 0), (L / 2, .35, 1.05), 'veneer_dark', 'none'); g.rb((-L / 2 - .05, -.42, 1.05), (L / 2 + .05, .38, 1.10), .01, 'veneer_dark'); [g.b((-L / 2 + .1 + k * (L - .2) / 5, -.365, .15), (-L / 2 + .1 + (k + 1) * (L - .2) / 5 - .1, -.35, .92), 'veneer_dark', 'walnut') for k in range(5)]; return g
@lru_cache(None)
def vitrine(L=1.6, h=2.1, k=0):
    """유물 진열장(유리는 가장자리만 표현)"""
    g = G(); g.b((-L / 2, -.35, 0), (L / 2, .35, .75), 'plastic', 'char', 'z'); g.b((-L / 2, -.35, h - .12), (L / 2, .35, h), 'plastic', 'char'); g.b((-L / 2 + .03, -.32, h - .125), (L / 2 - .03, .32, h - .12), 'plastic', 'lampw', 'Z', f=2); [g.b((x - .012, y - .012, .75), (x + .012, y + .012, h - .12), 'metal', 'char', 'zZ') for x in (-L / 2 + .012, L / 2 - .012) for y in (-.338, .338)]; g.b((-L / 2 + .02, -.33, .75), (L / 2 - .02, .33, .77), 'fabric', 'cream')
    for i, x in enumerate(np.linspace(-L / 2 + .3, L / 2 - .3, 3)): h2 = G(); h2.merge(pedestal(0., (k + i) % 4)); d0 = h2.arrays(); g.merge(d0, T(x, 0, .77) @ S(.62))
    g.q((-.15, -.351), (.15, -.351), .45, .62, d(DMISC), uv=cell(5)); return g
