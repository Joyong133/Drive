"""나무: 잎 뭉치 텍스처(그리기) + 가지 골격 + LOD 메시 + 베이크용 그림자 대역 + 임포스터."""
from common import *
from meshlib import *
import cv2, sys, concurrent.futures as cf
from PIL import Image
TEX = f'{WORK}/tex'; EXP = f'{WORK}/export/tree'; os.makedirs(EXP, exist_ok=True)
# ---------- 잎 모양(길이 1 기준 한쪽 윤곽: t, 반폭)
def shape(kind):
    t = np.linspace(0, 1, 15)
    if kind == 'ovate': w = .30 * np.sin(np.pi * t ** .8) ** .9
    elif kind == 'zelkova': w = .20 * np.sin(np.pi * t ** .75) ** .8 * (1 + .10 * (np.arange(15) % 2))
    elif kind == 'ginkgo': w = np.where(t < .35, .012, .62 * ((t - .35) / .65) ** .55); w[-1] = .30; t = t * .95
    elif kind == 'narrow': w = .065 * np.sin(np.pi * t ** .7) ** .6
    elif kind == 'box': w = .27 * np.sin(np.pi * t) ** .6
    elif kind == 'bamboo': w = .085 * np.sin(np.pi * t ** .55) ** .8
    return t, w
C = lambda *c: np.array(c, float)
LEAF = dict(   # 이름: (모양, 잎 길이(텍스처 폭 대비), 색들(선형), 줄기색, 방식, 개수)
 cherry=('ovate', .068, [C(.075,.155,.030), C(.10,.19,.038), C(.055,.125,.026), C(.16,.21,.05)], C(.10,.06,.045), 'twig', 560),
 ginkgo=('ginkgo', .062, [C(.125,.215,.035), C(.16,.25,.045), C(.10,.18,.03)], C(.20,.15,.10), 'spur', 560),
 zelkova=('zelkova', .056, [C(.060,.135,.028), C(.085,.17,.034), C(.045,.105,.024)], C(.13,.09,.065), 'twig', 760),
 pine=('needle', .105, [C(.045,.095,.032), C(.062,.12,.036), C(.034,.074,.028)], C(.060,.050,.030), 'tuft', 30),
 cedar=('needle', .055, [C(.045,.088,.052), C(.06,.11,.062), C(.035,.072,.044)], C(.13,.09,.07), 'spray', 260),
 meta=('narrow', .070, [C(.075,.165,.040), C(.10,.20,.048), C(.06,.135,.034)], C(.16,.09,.06), 'feather', 26),
 maple=('palm', .078, [C(.10,.17,.034), C(.075,.14,.030), C(.15,.19,.04)], C(.13,.08,.06), 'twig', 420),
 shrub=('box', .052, [C(.075,.158,.034), C(.110,.212,.043), C(.055,.122,.028)], C(.12,.08,.05), 'dense', 900),
 bamboo=('bamboo', .15, [C(.085,.165,.034), C(.12,.20,.042), C(.065,.13,.03)], C(.13,.19,.05), 'twig', 260),
 mapler=('palm', .078, [C(.22,.035,.022), C(.30,.05,.026), C(.15,.028,.02)], C(.12,.06,.05), 'twig', 420),
 azal=('box', .050, [C(.56,.022,.040), C(.64,.040,.070), C(.46,.014,.030)], C(.12,.08,.05), 'bloom', 620),
 azalm=('box', .050, [C(.56,.075,.27), C(.66,.13,.36), C(.45,.05,.21)], C(.12,.08,.05), 'bloom', 620),
 rape=('ovate', .085, [C(.74,.52,.012), C(.82,.61,.020), C(.62,.42,.010)], C(.12,.20,.05), 'stalk', 24),
 hydr=('ovate', .118, [C(.78,.44,.60), C(.62,.52,.80), C(.50,.60,.84), C(.84,.82,.76)], C(.12,.08,.05), 'ball', 330))
LN = list(LEAF); FLOWER = ('azal', 'azalm', 'rape', 'hydr')                       # 꽃: 색을 그대로 쓴다
def nat(c): r, g, b = c; return C(.58 * r + .26 * g, .82 * g, b + .06 * g)     # 실측 잎 반사율에 맞춘 채도
LEAF = {k: (v[0], v[1] * (.84 if v[4] in ('twig', 'spur') else 1), [c if k in FLOWER else nat(c) if k != 'mapler' else c * .85 for c in v[2]], v[3], v[4], int(v[5] * (1.45 if v[4] in ('twig', 'spur') else 1))) for k, v in LEAF.items()}
def paint(nm, N=512, SS=4, seed=0):
    sh, ln, cols, tw, mode, cnt = LEAF[nm]; r = np.random.RandomState(seed + 17 * LN.index(nm)); M = N * SS; A = np.zeros((M, M, 3), 'f4'); al = np.zeros((M, M), 'u1'); items = []
    P = lambda p: (np.array([p[0] * M, (1 - p[1]) * M]) * 16).astype(int)
    def twig(a, b, w, z, c=tw): items.append((z, 'l', a, b, w, c * r.uniform(.8, 1.2)))
    def leaf(p, ang, L, z, sq=None): items.append((z, 'f', p, ang, L, r.uniform(.45, 1.) if sq is None else sq, cols[r.randint(len(cols))] * r.uniform(.78, 1.22), r.randint(2)))
    if mode in ('bloom', 'stalk', 'ball'):                             # 꽃: 초록 잎 위에 꽃잎 송이
        petal, cols = cols, [q * (1.3 if mode == 'ball' else 1.) for q in LEAF['shrub'][2]]
        def bloom(p, L, z, n=5): items.append((z, 'b', p, r.rand() * 6.3, L, r.uniform(.55, 1.), petal[r.randint(len(petal))] * r.uniform(.8, 1.25), n))
    if mode == 'bloom':
        for k in range(26): a = r.uniform(-1.2, 1.2); twig(C(.5, .06), C(.5 + np.sin(a) * .36, .10 + np.cos(a) * r.uniform(.3, .74)), .003, -1.5)
        for k in range(cnt): a = r.rand() * 2 * np.pi; q = np.sqrt(r.rand()) * .45; leaf(C(.5 + np.cos(a) * q, .5 + np.sin(a) * q), r.rand() * 6.3, ln * r.uniform(.7, 1.2), r.normal(-.6, .6))
        for k in range(46):                                    # 꽃은 몇 송이씩 모여 핀다
            a = r.rand() * 2 * np.pi; q = np.sqrt(r.rand()) * .42; c0 = C(.5 + np.cos(a) * q, .5 + np.sin(a) * q); z = r.normal(.9, .4)
            for j in range(r.randint(3, 8)): bloom(c0 + r.normal(0, .034, 2), r.uniform(.030, .044), z + r.normal(0, .2))
    elif mode == 'ball':                                      # 수국: 큰 잎 위의 공 모양 꽃송이
        for k in range(22): a = r.uniform(-1.2, 1.2); twig(C(.5, .05), C(.5 + np.sin(a) * .36, .10 + np.cos(a) * r.uniform(.3, .72)), .0035, -1.5)
        for k in range(cnt): a = r.rand() * 2 * np.pi; q = np.sqrt(r.rand()) * .43; leaf(C(.5 + np.cos(a) * q, .5 + np.sin(a) * q), r.rand() * 6.3, ln * r.uniform(.7, 1.15), r.normal(-.6, .6), r.uniform(.8, 1.))
        T_ = []
        for k in range(900):
            a = r.rand() * 2 * np.pi; q = np.sqrt(r.rand()) * .40; c0 = C(.5 + np.cos(a) * q, .5 + np.sin(a) * q); R_ = r.uniform(.062, .086)
            if all(np.hypot(*(c0 - o)) > (R_ + R2) * .96 for o, R2 in T_): T_.append((c0, R_))
            if len(T_) >= 14: break
        for c0, R_ in T_:
            z = r.normal(1.6, .5); c1, c2 = petal[r.choice(4, p=[.42, .28, .16, .14])], petal[r.randint(4)]; c = c1 * .75 + c2 * .25
            for j in range(120): a = r.rand() * 6.283; q = np.sqrt(r.rand()); d = C(np.cos(a), np.sin(a)) * q; items.append((z + (1 - q) * .3 + r.normal(0, .03), 'b', c0 + d * R_, r.rand() * 6.3, R_ * .23, r.uniform(.8, 1.), c * (.42 + .52 * np.sqrt(1 - q * q * .96) + .22 * d[1]) * r.uniform(.85, 1.2), 4))
    elif mode == 'stalk':
        for k in range(cnt):
            x = .06 + .88 * (k + r.uniform(.1, .9)) / cnt; h = r.uniform(.66, .95); a = r.normal(0, .07); z = r.normal(0, .6); q = C(x, 0.); m = 9
            for i in range(m):
                e = q + C(np.sin(a), np.cos(a)) * h / m; a += r.normal(0, .035); twig(q, e, .0045 * (1 - .45 * i / m), z, LEAF['bamboo'][3]); t = (i + 1) / m
                if t < .72:
                    for s in (-1, 1):
                        if r.rand() < .8: leaf(e, a + s * r.uniform(.7, 1.35), ln * (1.25 - .9 * t) * r.uniform(.8, 1.2), z + r.normal(0, .2), sq=r.uniform(.55, .95))
                elif i < m - 1:                                # 곁가지 끝의 꽃
                    s = r.choice([-1, 1]); a2 = a + s * r.uniform(.45, .8); l2 = r.uniform(.05, .11); f = e + C(np.sin(a2), np.cos(a2)) * l2; twig(e, f, .0025, z, LEAF['bamboo'][3]); [bloom(f + r.normal(0, .013, 2) + C(0, .006), r.uniform(.011, .016), z + .4 + r.normal(0, .2), 4) for _ in range(9)]
                q = e
            for _ in range(20): bloom(q + C(r.normal(0, .017), r.uniform(-.05, .022)), r.uniform(.011, .017), z + .5 + r.normal(0, .2), 4)
    elif mode in ('twig', 'spur', 'dense'):
        segs = []; base = C(.5, .02); 
        def grow(p, ang, L, lv, z):
            q = p; n = 7
            for i in range(n):
                a2 = ang + r.normal(0, .10) + (.03 if lv else 0) * np.sin(i); e = q + C(np.sin(a2), np.cos(a2)) * L / n; twig(q, e, (.007 if lv == 0 else .0035 if lv == 1 else .002) * (1 - .5 * i / n), z - .05); segs.append((q, e, a2, z, lv)); q = e
                if lv < 2 and i > 0: 
                    for s in ((-1, 1) if lv == 0 else (r.choice([-1, 1]),)):
                        if r.rand() < (.95 if lv == 0 else .6): grow(q, a2 + s * r.uniform(.55, 1.05), L * r.uniform(.36, .58) * (1 - .30 * i / n), lv + 1, z + r.normal(0, .25))
        grow(base, 0, .80, 0, 0.)
        W = np.array([1. if s[4] else .35 for s in segs]); W /= W.sum()
        for k in range(cnt):
            a, b, a2, z, lv = segs[r.choice(len(segs), p=W)]; p = a + (b - a) * r.rand(); s = r.choice([-1, 1]); leaf(p, a2 + s * r.uniform(.4, 1.5) + r.normal(0, .3), ln * r.uniform(.7, 1.25), z + r.normal(0, .5))
        if mode == 'dense':
            for k in range(cnt): a = r.rand() * 2 * np.pi; q = np.sqrt(r.rand()) * .44; leaf(C(.5 + np.cos(a) * q, .5 + np.sin(a) * q), r.rand() * 6.3, ln * r.uniform(.7, 1.3), r.normal(0, 1))
    elif mode == 'tuft':                                      # 소나무: 갈라진 가지 끝마다 바늘 다발, 다발 사이는 비움
        T_ = []
        for k in range(400):
            a = r.uniform(-1.15, 1.15); q = r.uniform(.20, .80) ** .8; p = C(.5 + np.sin(a) * q * .60, .05 + np.cos(a) * q * .98)
            if .07 < p[0] < .93 and p[1] < .90 and all(np.hypot(*(p - o)) > .118 for o, _ in T_): T_.append((p, a))
            if len(T_) >= cnt: break
        for p, a in T_:
            z = r.normal(0, .6) + (p[1] - .5) * .8; b = r.uniform(.72, 1.28); m = C(.5, .03) + (p - C(.5, .03)) * .45 + r.normal(0, .02, 2); twig(C(.5, .0), m, .007, z - 1.2); twig(m, p, .0045, z - .5)
            for j in range(74): t = r.uniform(-.25, 1); an = a + r.normal(0, .62) + (r.choice([-1, 1]) * .35); items.append((z + r.normal(0, .25), 'f', p - C(np.sin(a), np.cos(a)) * .055 * t, an, ln * r.uniform(.55, 1.05) * (1 - .25 * abs(an - a)), .022, cols[r.randint(len(cols))] * b * r.uniform(.75, 1.3), 0))
    elif mode == 'spray':                                     # 개잎갈나무: 가지 양옆으로 늘어진 잔가지, 사이는 비움
        for k in range(15):
            y = .06 + .056 * k; s = 1 if k % 2 else -1; L = .46 * (1 - (k / 16.5) ** 1.5) + .06; z = r.normal(0, .5); b = r.uniform(.75, 1.25); a = C(.5, y)
            twig(C(.5, y - .06), C(.5, y + .03), .008, -.5); m = 11; q = a; an = s * r.uniform(1.05, 1.35)
            for i in range(m):
                e = q + C(np.sin(an), np.cos(an)) * L / m; an += s * r.uniform(.03, .10); twig(q, e, .003, z - .1)
                if i > 1 and r.rand() < .75:                      # 곁가지
                    a2 = an + r.choice([-1, 1]) * r.uniform(.5, .9); l2 = L * r.uniform(.10, .20); e2 = e + C(np.sin(a2), np.cos(a2)) * l2; twig(e, e2, .002, z)
                    for j in range(26): t = r.rand(); items.append((z + r.normal(0, .2), 'f', e + (e2 - e) * t, a2 + r.choice([-1, 1]) * r.uniform(.35, 1.2), ln * r.uniform(.55, .95), .05, cols[r.randint(len(cols))] * b * r.uniform(.8, 1.35), 0))
                for j in range(20): items.append((z + r.normal(0, .2), 'f', q + (e - q) * r.rand(), an + r.choice([-1, 1]) * r.uniform(.35, 1.3), ln * r.uniform(.6, 1.), .05, cols[r.randint(len(cols))] * b * r.uniform(.8, 1.25), 0))
                q = e
    elif mode == 'feather':                                   # 메타세쿼이아: 깃꼴
        for k in range(cnt):
            y = .04 + .034 * k; s = 1 if k % 2 else -1; L = .46 * (1 - (k / (cnt + 2)) ** 1.8) + .04; z = r.normal(0, .5); q = C(.5, y); twig(C(.5, y - .04), C(.5, y + .02), .007, -.5); an = s * r.uniform(.95, 1.2); m = 24
            for i in range(m):
                e = q + C(np.sin(an), np.cos(an)) * L / m; an += s * .01; twig(q, e, .002, z)
                for s2 in (-1, 1): leaf(e, an + s2 * 1.1, ln * (.4 + .6 * np.sin(np.pi * (i + 1) / (m + 1))) * 1.05, z + r.normal(0, .1), sq=.8)
                q = e
    items.sort(key=lambda i: i[0]); zz = np.array([i[0] for i in items]); lo, hi = np.percentile(zz, [3, 97])
    for it in items:
        dk = .50 + .55 * np.clip((it[0] - lo) / (hi - lo + 1e-6), 0, 1)
        if it[1] == 'l': _, _, a, b, w, c = it; cv2.line(A, P(a), P(b), (c * dk).tolist(), max(1, int(w * M)), cv2.LINE_8, 4); cv2.line(al, P(a), P(b), 255, max(1, int(w * M)), cv2.LINE_8, 4); continue
        _, _, p, an, L, sq, c, fl = it; d = C(np.sin(an), np.cos(an)); n = C(d[1], -d[0]); c = c * (dk if it[1] == 'f' else .72 + .36 * dk)
        if it[1] == 'b':                                       # 꽃잎 fl 장, 가운데는 짙게
            for j in range(fl):
                q = an + j * 2 * np.pi / fl; w = np.linspace(0, 2 * np.pi, 9)[:-1]; e = C(np.sin(q), np.cos(q)); o = C(e[1], -e[0]); pl = (e * (.54 * L) + np.outer(np.cos(w), e) * L * .48 + np.outer(np.sin(w), o) * L * (.36 if fl == 5 else .42)); pl = p + np.stack([pl @ n, (pl @ d) * sq], 1) @ np.stack([n, d]); m = 1 + .22 * np.sin(q * 1.7 + an)
                cv2.fillPoly(A, [np.array([P(v) for v in pl])], np.minimum(c * m, .95).tolist(), cv2.LINE_8, 4); cv2.fillPoly(al, [np.array([P(v) for v in pl])], 255, cv2.LINE_8, 4)
            cv2.circle(A, tuple(int(v) for v in P(p)), int(L * M * .17 * 16), (c * (.45 if fl == 5 else .8)).tolist(), -1, cv2.LINE_8, 4); continue
        if sh == 'needle':                                     # 밑동은 어둡고 끝은 밝게
            w = max(1, int(M * .0024)); g = [p + d * L * k for k in (0, .4, 1.)]
            for k, f in ((0, .62), (1, 1.12)): cv2.line(A, P(g[k]), P(g[k + 1]), (c * f).tolist(), w, cv2.LINE_8, 4); cv2.line(al, P(g[k]), P(g[k + 1]), 255, w, cv2.LINE_8, 4)
            continue
        if sh == 'palm':
            for q, l2 in ((0, 1.), (.62, .86), (-.62, .86), (1.25, .55), (-1.25, .55)):
                d2 = C(np.sin(an + q), np.cos(an + q)); n2 = C(d2[1], -d2[0]) * sq ** .5; t = np.array([0, .3, .55, .8, 1.]); w = np.array([.03, .10, .11, .05, 0]); b = p + d * L * .15
                pl = np.array([P(b + d2 * L * .85 * l2 * a + n2 * L * b2) for a, b2 in zip(t, w)] + [P(b + d2 * L * .85 * l2 * a - n2 * L * b2) for a, b2 in zip(t[::-1], w[::-1])]); cv2.fillPoly(A, [pl], (c * (1 + .12 * np.sign(q + .01) * (1 if fl else -1))).tolist(), cv2.LINE_8, 4); cv2.fillPoly(al, [pl], 255, cv2.LINE_8, 4)
            continue
        t, w = shape(sh); bend = r.uniform(-.12, .12)
        ctr = [p + d * L * a + n * L * bend * a * a for a in t]
        for s, m in ((1, 1.13 if fl else .84), (-1, .84 if fl else 1.13)):
            pl = np.array([P(q) for q in ctr] + [P(q + n * s * L * b * sq) for q, b in zip(ctr[::-1], w[::-1])]); cv2.fillPoly(A, [pl], (c * m).tolist(), cv2.LINE_8, 4); cv2.fillPoly(al, [pl], 255, cv2.LINE_8, 4)
        cv2.line(A, P(ctr[0]), P(ctr[-2]), (c * 1.35).tolist(), 1, cv2.LINE_8, 4)
    a = al.astype('f4') / 255; ds = lambda x: x.reshape(N, SS, N, SS, -1).mean((1, 3)); aa = ds(a[..., None]); col = ds(A * a[..., None]) / np.maximum(aa, 1e-4)
    # 투명부는 주변 색으로 번지게
    fillc = col.copy(); w = (aa > .02).astype('f4'); acc = fillc * w; ws = w.copy()
    for s in (2, 4, 8, 16, 32, 64): g = cv2.GaussianBlur(acc, (0, 0), s); gw = cv2.GaussianBlur(ws, (0, 0), s)[..., None] if ws.ndim == 2 or ws.shape[2] == 1 else cv2.GaussianBlur(ws, (0, 0), s); f = g / np.maximum(gw, 1e-5); m = (w < .5) & (gw > 1e-3); fillc = np.where(m, f, fillc); w = np.where(m, 1, w)
    return np.clip(np.sqrt(np.clip(fillc, 0, 1)), 0, 1), aa[..., 0]
def mips(rgb, a, path, thr=.35):
    """알파 덮는 넓이를 유지하는 밉맵 체인(RGBA8 연속)"""
    N = a.shape[0]; cov = (a > thr).mean(); out = []; 
    while N >= 1:
        lo, hi = .2, 6.
        for _ in range(18): m = (lo + hi) / 2; lo, hi = (m, hi) if (np.clip(a * m, 0, 1) > thr).mean() < cov else (lo, m)
        s = 1. if N >= 512 else (lo + hi) / 2; out.append((np.dstack([rgb, np.clip(a * s, 0, 1)]) * 255 + .5).astype('u1'))
        if N == 1: break
        N //= 2; ds = lambda x: x.reshape(N, 2, N, 2, -1).mean((1, 3)); a2 = ds(a[..., None]); rgb = ds(rgb * (a[..., None] + .02)) / (a2 + .02); a = a2[..., 0]
    open(path, 'wb').write(b''.join(x.tobytes() for x in out)); return cov
def do_leaf(nm): i = LN.index(nm); rgb, a = paint(nm); Image.fromarray((np.dstack([rgb, a]) * 255 + .5).astype('u1')).save(f'{TEX}/leaf_{i:02d}.png'); return nm, round(float(mips(rgb, a, f'{EXP}/leaf_{i:02d}.raw')), 2)
# ---------- 나무 형태
BARK = [('sakura_bark', 1.0, (.115, .080, .066)), ('pine_bark', 1.2, (.20, .115, .07)), ('japanese_zelkova_bark', 1.2, (.20, .175, .145)), ('chinese_cedar_bark', 1.0, (.145, .110, .085)), ('bamboo_veneer', .6, (.16, .24, .07)), ('metasequoia_bark', 1.0, (.21, .125, .08)), ('trident_maple_bark', 1.0, (.20, .165, .13)), ('jolcham_oak_bark_01', 1.2, (.19, .165, .135))]
SP = dict(   # leaf, bark, H, 수관시작, 반경, 모양, 뭉치수, 카드크기, 줄기반경, seed
 cherry1=('cherry', 0, 7.6, 1.9, 4.1, 'dome', 210, 1.55, .20, 1), cherry2=('cherry', 0, 8.6, 2.2, 4.6, 'dome', 230, 1.65, .24, 2), zelkova1=('zelkova', 2, 12.5, 3.2, 5.2, 'vase', 270, 1.75, .27, 3), zelkova2=('zelkova', 2, 10.5, 2.8, 4.5, 'vase', 230, 1.65, .22, 4),
 ginkgo1=('ginkgo', 7, 13.0, 2.7, 2.9, 'cone', 230, 1.40, .20, 5), pine1=('pine', 1, 10.0, 4.6, 3.3, 'cloud', 170, 1.30, .19, 6), pine2=('pine', 1, 12.0, 5.8, 3.4, 'cloud', 170, 1.35, .21, 7), cedar1=('cedar', 3, 17.0, 1.7, 5.2, 'layer', 250, 2.5, .36, 8),
 meta1=('meta', 5, 18.5, 2.4, 2.9, 'spire', 250, 2.0, .28, 9), maple1=('maple', 6, 5.2, 1.5, 2.7, 'dome', 140, 1.25, .11, 10), mapler1=('mapler', 6, 4.8, 1.4, 2.5, 'dome', 130, 1.2, .10, 11), bamboo1=('bamboo', 4, 7.0, 1.8, 1.1, 'culm', 70, 1.35, .035, 12),
 shrub1=('shrub', 0, 1.0, .02, .62, 'bush', 26, .85, .02, 13), hedge1=('shrub', 0, .85, .02, .5, 'hedge', 30, .72, .015, 14),
 azal1=('azal', 0, .75, .02, .62, 'bush', 26, .72, .02, 15), azalm1=('azalm', 0, .75, .02, .62, 'bush', 26, .72, .02, 16), azalh1=('azal', 0, .70, .02, .5, 'hedge', 30, .62, .015, 17), rape1=('rape', 0, 1.0, .02, .9, 'field', 28, .85, .01, 18), hydr1=('hydr', 0, .95, .02, .70, 'bush', 26, .86, .02, 19),
 wist1=('cherry', 0, 1.6, .02, 1.72, 'vine', 64, 1.12, .02, 20))                      # 시렁 위 등나무 한 토막(x 2.4 m, y 3.4 m)
SP['pine3'] = ('pine', 1, 4.5, .9, 2.75, 'dome', 170, 1.25, .13, 21)                      # 반송: 밑동에서 갈라져 낮게 퍼지는 소나무
SN = list(SP); LOW = [k for k in SN if SP[k][5] in ('bush', 'hedge', 'field', 'vine')]                     # 낮은 풀숲: 부딪히지 않고, 가까이서만 그린다
def crown(H, cb, R, kind, n, r):
    """잎 뭉치 위치들"""
    h = H - cb; P = []
    if kind in ('dome', 'vase'):
        m = 15 if kind == 'dome' else 18; L = []
        for i in range(m):
            z = (i + .5) / m; a = i * 2.39996 + r.uniform(-.3, .3); rr = R * (np.sin(np.pi * (.18 + .74 * z)) ** .7 if kind == 'dome' else (.45 + .62 * z) * np.sqrt(max(0, 1 - max(0, (z - .55) / .5) ** 2.2))) * r.uniform(.62, .82); L.append((np.cos(a) * rr, np.sin(a) * rr, cb + h * (.10 + .84 * z)))
        L = np.array(L); q = R * .40
        for i in range(n): c = L[i % m]; d = r.normal(0, 1, 3); d /= np.linalg.norm(d); p = c + d * q * r.uniform(.45, 1.) * [1, 1, .72]; P.append(p)
    elif kind in ('cone', 'spire', 'layer'):
        m = int(h / (1.35 if kind == 'layer' else .8))
        for i in range(n):
            z = (r.rand() ** (1.25 if kind != 'cone' else 1.)); lv = (np.floor(z * m) + .5) / m if kind == 'layer' else z; rr = R * (1 - lv) ** (.80 if kind != 'cone' else .55) * (1 if kind != 'cone' else min(1, .55 + lv * 3)) + .25; a = r.rand() * 2 * np.pi; f = r.uniform(.32, 1) ** .6; P.append((np.cos(a) * rr * f, np.sin(a) * rr * f, cb + h * lv * .97 + (r.normal(0, .22) + .35 * np.sin(a * 2 + lv * 40) - f * rr * .16 if kind == 'layer' else 0)))
    elif kind == 'cloud':
        m = 9; L = [(np.cos(i * 2.4) * R * .62 * (1 - .55 * i / m), np.sin(i * 2.4) * R * .62 * (1 - .55 * i / m), cb + h * (i + .6) / m) for i in range(m)]
        for i in range(n): c = np.array(L[i % m]); a = r.rand() * 6.283; f = np.sqrt(r.rand()) * R * .52; P.append(c + [np.cos(a) * f, np.sin(a) * f, r.normal(0, .16) - f * f * .06])
    elif kind == 'culm':
        for i in range(n): k = i % 7; a = k * .9; b = C(np.cos(a), np.sin(a), 0) * (.28 + .1 * (k % 3)); z = r.uniform(.28, 1); lean = b * 1.4 * z ** 2; P.append(b + lean + [r.normal(0, .3), r.normal(0, .3), H * z * (.85 + .15 * (k % 3) / 2)])
    elif kind == 'bush':
        for i in range(n): d = r.normal(0, 1, 3); d[2] = abs(d[2]); d /= np.linalg.norm(d); P.append(d * [R * .55, R * .55, H * .42] * r.uniform(.5, 1) + [0, 0, .05])
    elif kind == 'vine':
        for i in range(n): e = i % 4 == 3; P.append((((i * .618) % 1 - .5) * 2.5, (1 if i % 8 == 3 else -1) * r.uniform(1.42, 1.68) if e else r.uniform(-1.4, 1.4), r.uniform(-.12, .14) if e else r.uniform(.04, .52)))
    elif kind == 'field':
        for i in range(n): P.append((r.uniform(-.8, .8), r.uniform(-.8, .8), .36))
    else:
        for i in range(n): P.append((r.uniform(-.46, .46), r.uniform(-.2, .2), r.uniform(.02, H * .45)))
    return np.array(P, float)
def tube(mb, P, R, n, col, sway, us):
    """이어진 고리로 만든 휘는 관 + 둥근 끝"""
    P = np.asarray(P, float); R = np.asarray(R, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-12; P = np.concatenate([P, [P[-1] + d[-1] * R[-1] * .55, P[-1] + d[-1] * R[-1] * .9]]); R = np.r_[R, R[-1] * .72, R[-1] * .1]; d = np.concatenate([d, d[-1:], d[-1:]])
    a = np.cross(d[0], (0, 0, 1.) if abs(d[0][2]) < .9 else (1., 0, 0)); a /= np.linalg.norm(a); t = np.linspace(0, 2 * np.pi, n + 1); V, N, U = [], [], []; L = np.r_[0, np.linalg.norm(np.diff(P, axis=0), axis=1).cumsum()]; c = max(1, round(2 * np.pi * R.max() * us * 2)) / 2.
    for i in range(len(P)): a = a - d[i] * (a @ d[i]); a /= np.linalg.norm(a); q = np.cos(t)[:, None] * a + np.sin(t)[:, None] * np.cross(d[i], a); V.append(P[i] + q * R[i]); N.append(q); U.append(np.stack([t / (2 * np.pi) * c, np.full(n + 1, L[i] * us)], 1))
    k = np.arange(n); I = np.concatenate([np.concatenate([np.stack([k, k + 1, k + n + 2], 1), np.stack([k, k + n + 2, k + n + 1], 1)]) + i * (n + 1) for i in range(len(P) - 1)]); V = np.concatenate(V); N = np.concatenate(N)
    if np.dot(np.cross(V[I[0, 1]] - V[I[0, 0]], V[I[0, 2]] - V[I[0, 0]]), N[0]) < 0: I = I[:, ::-1]
    s = np.repeat(np.asarray([sway(p[2]) for p in P]), n + 1); mb.add(V, N, np.concatenate(U), I, np.c_[np.full(len(V), col[0]), np.full(len(V), col[1]), s, np.zeros(len(V))])
def skeleton(P, H, cb, kind, tr, r):
    """줄기에서 뭉치로 재귀 분기. [(점들, 반지름들)]"""
    S = []; n = len(P); ln = lambda a, b, r0, r1, k=2: S.append((np.linspace(a, b, k), np.linspace(r0, r1, k)))
    if kind in ('field', 'vine'): return S
    if kind in ('bush', 'hedge'): [ln(C(0, 0, 0), p * .8, .012, .005) for p in P[::4]]; return S
    if kind == 'culm':
        for k in range(7): b = C(np.cos(k * .9), np.sin(k * .9), 0) * (.28 + .1 * (k % 3)); t = np.linspace(0, 1, 5)[:, None]; S.append((b + (b * 1.4) * t ** 2 + C(0, 0, H * (.85 + .15 * (k % 3) / 2)) * t, np.linspace(tr, tr * .35, 5)))
        return S
    rad = lambda m: max(.010, tr * (m / n) ** .50); UP = C(0, 0, 1)
    def seg(a, b, r0, r1, pd, k=5, bend=.05):
        L = np.linalg.norm(b - a); c = a + pd * L * .42; o = r.normal(0, bend, 3) * L * [1, 1, .5]; t = np.linspace(0, 1, k)[:, None]; q = (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b + o * np.sin(np.pi * t); S.append((q, r1 + (r0 - r1) * (1 - t[:, 0]) ** 1.3)); d = q[-1] - q[-2]; return d / np.linalg.norm(d)
    def rec(o, Q, r0, lv, pd, sp=None):
        if len(Q) <= 3 or lv > 4:
            for p in Q: seg(o, p, min(r0 * .8, rad(1)), .006, pd, 3)
            return
        k = 2 if lv else (5 if kind == 'dome' else 4); c = Q[r.choice(len(Q), k, replace=False)]
        for _ in range(8): lab = np.argmin(((Q[:, None] - c[None]) ** 2).sum(2), 1); c = np.array([Q[lab == j].mean(0) if (lab == j).any() else c[j] for j in range(k)])
        for j in range(k):
            G = Q[lab == j]
            if not len(G): continue
            st = o if sp is None else o - pd * sp * j / k; e = st + (c[j] - st) * (.52 if lv else .45) + [0, 0, .02 * H]; r1 = rad(len(G)); d = seg(st, e, min(r0 * .92, r1 * 1.35), r1, pd, 6 if lv < 2 else 4); rec(e, G, r1, lv + 1, d)
    if kind in ('cone', 'spire', 'layer', 'cloud'):
        cur = r.normal(0, .035 if kind != 'cloud' else .13, (6, 2)).cumsum(0) * H / 6; zz = np.linspace(-.1, H * .985, 7); T = np.c_[np.r_[[[0, 0]], cur], zz]; zf = np.linspace(-.1, H * .985, 15); from_ = lambda k: np.interp(zf, zz, T[:, k]); X_ = np.stack([cv2.GaussianBlur(from_(k).astype('f4')[None], (1, 1), 0)[0] if False else from_(k) for k in (0, 1)], 1); X_[1:-1] = (X_[:-2] + 2 * X_[1:-1] + X_[2:]) / 4; T = np.c_[X_, zf]; f = lambda z: np.array([np.interp(z, zf, T[:, 0]), np.interp(z, zf, T[:, 1]), z]); S.append((T, tr * (1.06 - .98 * np.clip(zf / H, 0, 1))))
        if kind == 'cloud':
            for i in range(9): G = P[i::9]; c = G.mean(0); o = f(max(cb * .8, c[2] - 1.0)); e = o + (c - o) * .6; dr = (c - o) / np.linalg.norm(c - o); d = seg(o, e, .058, .036, dr, 5, .09); rec(e, G, .035, 2, d)
        else:
            for p in P[:: 2]: z = max(cb * .9, p[2] - (.05 if kind == 'layer' else .3) * np.hypot(p[0], p[1]) + (.25 if kind == 'layer' else 0)); o = f(min(z, H * .97)); seg(o, p, .035 * (1.2 - z / H), .010, (p - o) / (np.linalg.norm(p - o) + 1e-9), 3, .02)
    else:
        o = C(r.normal(0, .1), r.normal(0, .1), cb * .92); d = seg(C(0, 0, -.1), o, tr * 1.14, tr * .92, UP, 6, .03); rec(o, P, tr * .85, 0, d, cb * .30)
    return S
def tree(sn, lod=0):
    lf, bk, H, cb, R, kind, n, sz, tr, sd = SP[sn]; r = np.random.RandomState(sd); P = crown(H, cb, R, kind, n, r); S = skeleton(P, H, cb, kind, tr, r); bark = MB(); leaf = MB(); ctr = np.array([0, 0, cb + (H - cb) * .42]); ext = np.array([R, R, (H - cb) * .55]) + .3
    cb_ = (bk / 255., 1., 0., 0.); tl = BARK[bk][1]; mn = .020 if lod == 0 else sorted([q.max() for _, q in S], reverse=True)[:34][-1] if S and kind not in ('bush', 'hedge', 'field', 'vine') else 9.       # 멀리: 굵은 가지 34개만
    sw = lambda z: min(1., max(0, (z - cb) / (H - cb + .1))) * .4
    for p, q in S:
        if q.max() < mn: continue
        if lod: p, q = (p[::len(p) - 1], q[::len(q) - 1]) if len(p) < 7 or q.max() < .1 else (p[::3], q[::3])
        tube(bark, p, q, (10 if q.max() > .1 else 6 if q.max() > .05 else 4) if lod == 0 else (6 if q.max() > .1 else 3), cb_, sw, 1 / tl)
    if kind not in ('bush', 'hedge', 'field', 'culm', 'vine') and lod == 0:       # 뿌리 퍼짐
        for i in range(5): a = i * 1.257 + r.rand(); d = C(np.cos(a), np.sin(a), 0); bark.cyl(d * tr * .55 + [0, 0, .32], d * tr * 2.1 + [0, 0, -.12], tr * .50, (*cb_[:2], 0., 0.), 6, tr * .22, caps=False, us=1 / tl)
    I = np.arange(n) if lod == 0 else np.arange(n)[r.permutation(n)[:max(8, int(n * .36))]]; sz = sz * (1 if lod == 0 else 1.62); ll = LN.index(lf) / 255.; prox = []
    for i in I:
        p = P[i]; o = (p - ctr) / ext; ol = np.linalg.norm(o) + 1e-6; out = (p - ctr); out = out / (np.linalg.norm(out) + 1e-6); up = C(0, 0, 1)
        if kind in ('layer', 'spire', 'cone'):
            rd = C(p[0], p[1], 0); rd = rd / (np.linalg.norm(rd) + 1e-6); v = rd + up * dict(layer=-.12, spire=.22, cone=.55)[kind] + r.normal(0, .22, 3); tilt = r.uniform(-1, 1) * dict(layer=.45, spire=.8, cone=1.5)[kind]; v /= np.linalg.norm(v); s = np.cross(v, up); s /= np.linalg.norm(s); nn = np.cross(s, v); s = s * np.cos(tilt) + nn * np.sin(tilt)
        elif kind == 'vine':
            e = abs(p[1]) > 1.41; a = r.rand() * 6.283; v = C(r.normal(0, .25), np.sign(p[1]) * r.uniform(.2, .75), -.8) if e else C(np.cos(a), np.sin(a), r.normal(-.05, .24)); v /= np.linalg.norm(v); s = np.cross(v, C(0, np.sign(p[1]), .4) + r.normal(0, .3, 3) if e else up + r.normal(0, .34, 3)); s /= np.linalg.norm(s); out = C(0, np.sign(p[1]) * .7, .7) if e else up + r.normal(0, .25, 3)
        elif kind == 'field': v = up + r.normal(0, .11, 3) * [1, 1, 0]; v /= np.linalg.norm(v); a = r.rand() * 6.283; s = np.cross(v, C(np.cos(a), np.sin(a), 0)); s /= np.linalg.norm(s)
        else: v = out * .75 + up * (.55 if kind != 'cloud' else .75) + r.normal(0, .38, 3); v /= np.linalg.norm(v); s = np.cross(v, r.normal(0, 1, 3)); s /= np.linalg.norm(s)
        w = sz * r.uniform(.8, 1.18); v = v * (1 if kind != 'field' else min(1., H * r.uniform(.85, 1.08) / w)); p = p if kind != 'field' else np.array([p[0], p[1], w * np.linalg.norm(v) * .42 - .02]); nn = np.cross(s, v); nn = nn if np.dot(nn, out) > 0 else -nn; b = p - v * w * .42; f = -nn * w * .13
        V = [b - s * w / 2 + f, b, b + s * w / 2 + f, b - s * w / 2 + v * w + f * 1.6, b + v * w - f * .2, b + s * w / 2 + v * w + f * 1.6]; N = out * .95 + nn * .35 + up * .25; N /= np.linalg.norm(N); nv = np.array([N * 1. + (q - p) / w * .55 for q in V]); nv /= np.linalg.norm(nv, axis=1, keepdims=True)
        ao = np.array([np.clip(.62 + .9 * q[2], .30, 1.) for q in V]) if kind == 'vine' else np.array([np.clip(.30 + .72 * min(1.05, np.linalg.norm((q - ctr) / ext)) ** 1.7 + .10 * (q[2] - ctr[2]) / ext[2], .22, 1.) for q in V]); u = r.rand() < .5; U = [(0, 0), (.5, 0), (1, 0), (0, 1), (.5, 1), (1, 1)]; U = [(1 - a, c) for a, c in U] if u else U
        leaf.add(V, nv, U, [(0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4)], np.c_[np.full(6, ll), ao, np.full(6, min(1, .35 + .65 * max(0, (p[2] - cb) / (H - cb)))), np.full(6, 1.)]); prox.append((p, w))
    return bark, leaf, prox, H, R
def raster(tris, N, S=2):
    """앞(-y)에서 직교 투영. tris: [(P3x3 px, py(위로), 깊이), uv, col, sampler]"""
    M = N * S; A = np.zeros((M, M, 3)); al = np.zeros((M, M)); Z = np.full((M, M), 1e9)
    for X, Y, D, U, c, sm in tris:
        x0, x1 = max(0, int(X.min())), min(M, int(X.max()) + 2); y0, y1 = max(0, int(Y.min())), min(M, int(Y.max()) + 2); d = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2])
        if x1 <= x0 or y1 <= y0 or abs(d) < 1e-6: continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); a = ((Y[1] - Y[2]) * (gx - X[2]) + (X[2] - X[1]) * (gy - Y[2])) / d; b = ((Y[2] - Y[0]) * (gx - X[2]) + (X[0] - X[2]) * (gy - Y[2])) / d; k = 1 - a - b; ok = (a >= 0) & (b >= 0) & (k >= 0)
        if not ok.any(): continue
        z = a * D[0] + b * D[1] + k * D[2]; ok &= z < Z[y0:y1, x0:x1]; u = a * U[0, 0] + b * U[1, 0] + k * U[2, 0]; v = a * U[0, 1] + b * U[1, 1] + k * U[2, 1]; tx = sm[(-v * sm.shape[0]).astype(int) % sm.shape[0], (u * sm.shape[1]).astype(int) % sm.shape[1]]; ok &= tx[..., 3] > .5
        ao = a * c[0] + b * c[1] + k * c[2]; A[y0:y1, x0:x1][ok] = tx[ok][:, :3] * ao[ok][:, None]; al[y0:y1, x0:x1][ok] = 1; Z[y0:y1, x0:x1][ok] = z[ok]
    ds = lambda x: x.reshape(N, S, N, S, -1).mean((1, 3)); aa = ds(al[..., None]); return ds(A) / np.maximum(aa, 1e-4), aa[..., 0]
def make(sn):
    i = SN.index(sn); info = {}
    for lod in (0, 1):
        bark, leaf, prox, H, R = tree(sn, lod); B, L = weld(bark.arrays()), weld(leaf.arrays()); save(f'{EXP}/{sn}_{lod}b.bin', B, {}); save(f'{EXP}/{sn}_{lod}l.bin', L, {}); info[f'tris{lod}'] = (len(B['idx']), len(L['idx']))
        if lod == 0:
            r = np.random.RandomState(i); Q = []; 
            for p, w in prox:                              # 그림자용: 카드 하나당 작은 사각형들
                m = 6; c = p + r.normal(0, .24, (m, 3)) * w; a = r.normal(0, 1, (m, 3)); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(a, r.normal(0, 1, (m, 3))); b /= np.linalg.norm(b, axis=1, keepdims=True); s = w * r.uniform(.075, .125, (m, 1)); Q.append(np.stack([c - a * s - b * s, c + a * s - b * s, c + a * s + b * s, c - a * s + b * s], 1))
            np.savez_compressed(f'{CACHE}/prox_{sn}.npz', q=np.concatenate(Q).astype('f4'), bv=B['pos'].astype('f4'), bi=B['idx'], col=LEAF[SP[sn][0]][2][0])
            W = max(H, L['pos'][:, 2].max(), 2 * (max(R, abs(L['pos'][:, :2]).max()))) * 1.02; tr = []; lt = np.asarray(Image.open(f'{TEX}/leaf_{LN.index(SP[sn][0]):02d}.png').resize((128, 128), Image.BOX), float) / 255; lt[..., :3] **= 2; bt = np.ones((4, 4, 4)); bt[..., :3] = BARK[SP[sn][1]][2]; N = 256
            for d, s in ((B, bt), (L, lt)):
                p = d['pos']; X = (p[:, 0] / W + .5) * N * 2; Y = (1 - p[:, 2] / W) * N * 2
                for t in d['idx']: tr.append((X[t], Y[t], p[t, 1], d['uv'][t], d['col'][t, 1], s))
            rgb, a = raster(tr, N); rgb = np.sqrt(np.clip(rgb, 0, 1)); w = (a > .05).astype('f4')[..., None]; acc = (rgb * w).astype('f4'); ws = w.copy(); fc = acc.copy()
            for s in (2, 5, 12, 30, 80): g = cv2.GaussianBlur(acc, (0, 0), s); gw = cv2.GaussianBlur(ws[..., 0], (0, 0), s)[..., None]; m = (w < .5) & (gw > 1e-3); fc = np.where(m, g / np.maximum(gw, 1e-5), fc); w = np.where(m, 1, w)
            mips(fc, a, f'{EXP}/imp_{i:02d}.raw', .45); Image.fromarray((np.dstack([fc, a]) * 255).clip(0, 255).astype('u1')).save(f'{TEX}/imp_{i:02d}.png'); info.update(H=H, R=R, W=float(W))
    return sn, info
if __name__ == '__main__' and 'leaf' in sys.argv:
    with cf.ProcessPoolExecutor(4) as ex: print(list(ex.map(do_leaf, LN)))
if __name__ == '__main__' and 'tree' in sys.argv:
    with cf.ProcessPoolExecutor(4) as ex: R = dict(ex.map(make, SN))
    json.dump(dict(names=SN, info=R, leaf={s: LN.index(SP[s][0]) for s in SN}), open(f'{EXP}/tree.json', 'w')); print(R)
if __name__ == '__main__' and 'bark' in sys.argv:
    import phtex; from texarray import rd, lin
    for i, (src, sz, t) in enumerate(BARK):
        f = phtex.tex(src, '1k', ('Diffuse', 'nor_gl', 'Rough')); A = lin(rd(f['Diffuse'], 512)); q = A.reshape(-1, 3).mean(0); A = np.clip(A / q * np.array(t), 0, 1); N = rd(f['nor_gl'], 512); Rr = rd(f['Rough'], 512, 'L') if 'Rough' in f else np.full((512, 512), .9); Image.fromarray((np.sqrt(A) * 255).astype('u1')).save(f'{TEX}/bark_{i:02d}_a.png'); Image.fromarray((np.dstack([N[..., 0], N[..., 1], Rr]) * 255).astype('u1')).save(f'{TEX}/bark_{i:02d}_n.png')
