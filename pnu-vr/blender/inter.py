"""건물 내부 조립: 층마다 방 모듈, 복도, 안쪽 외벽, 문, 충돌선, 방 번호.
결과: export/int/c_<건물>_<층>.bin(복도), inter.dat(인스턴스 16 float), inter.json"""
from common import *
from meshlib import *
import pickle, sys, random, hashlib, halls, rooms, kit, slots
from halls import ceilh, KJ
from slots import MOD
from plan import ispol
from facade import slotmap
from mats import IDX, PNAME
from PIL import Image
EXP = f'{WORK}/export/int'; IJ = {}; I_ = IDX['interior']; HB = 1.6
DUAL = {'lect3', 'lect2', 'sem2', 'prof1', 'grad2', 'wet2', 'elab2', 'off2', 'wc2', 'store1', 'mech2', 'link1', 'club1', 'comp3', 'dorm1'}
QS = [20, 12, 8, 6, 5, 4, 16, 10]
NEW = {'curtain', 'glass_lib', 'panel_mix', 'hq', 'hall1016', 'stone', 'gym'}; OLD = {'white60', 'white80', 'brick_brown', 'tile_beige', 'tile_white', 'inmun', 'factory'}
def finish(b): return 3 if b.use == 'dorm' else 2 if b.style in NEW else 0 if b.style in OLD else 1
def cc(l, p='none', f=4, row=0): return (I_[l] / 255., f / 255., row / 255., PNAME[p] / 255.)
class Fac:
    """외벽 라이트맵에서 칸별 햇빛/하늘 정도"""
    def __init__(s):
        o = pickle.load(open(f'{CACHE}/faclm.pkl', 'rb')); a = np.asarray(Image.open(f'{WORK}/export/fac_lm.png'), 'f4') / 255.; s.a = a; s.k = a.shape[1] / 4096.; s.w = {}
        for w in o['walls']:
            if len(w) > 7: continue
            for bi, (p0, p1, n) in enumerate(w[3]): s.w[w[0], round(p0[0], 2), round(p0[1], 2), round(n[0], 2)] = (w[1] + bi * 16, w[2], w[4])
    def at(s, b, f, k):
        q = s.w.get((b.id, round(f['p0'][0], 2), round(f['p0'][1], 2), round(f['n'][0], 2)))
        if q is None: return 0., .5
        x, y, z = q; y += round((b.z0 + k * b.H - z) / b.H) * 16; c = s.a[int((y + 4) * s.k):int((y + 13) * s.k) + 1, int((x + 2) * s.k):int((x + 14) * s.k) + 1]; return float(np.median(c[..., 3])), float(np.clip((c[..., 1].mean() ** 2 * 1.5) / .33, 0, 1.4))
def rowmat(O, X, Y, Z): gv = lambda v: np.array([v[0], v[2], -v[1]], float); return np.stack([gv(X), gv(Z), -gv(Y), gv(O)], 1).ravel()
def pack_sun(sun, sky): return round(min(sun, 1) * 15) + 16 * round(min(sky, 1.4) / 1.4 * 63)
def pack_pw(p, hw): return round(np.clip((p - 3.2) / 1.6, 0, 1) * 63) + 64 * round(np.clip((hw - .8) / 1.6, 0, 1) * 30)
def endwin(b, w, x, k):
    """복도 띠 양 끝에 창이 있는가"""
    r = []
    for e in (0, 1): r.append((e, x[1]) not in w.ends(k) and any(f['w'] == b.wings.index(w) and f['side'] == 2 + e and abs(f['a'] - x[1]) < .3 and f.get('kd', {}).get(k, 'blank') != 'blank' for f in b.fb))
    return r
class Asm:
    def __init__(s, b, U, fac, out): s.b, s.U, s.fac, s.out = b, U, fac, out; s.SM = slotmap(b); s.row = finish(b) + 4 * (b.id * 7 % 4); s.CM = {}; s.rnd = random.Random(b.id * 31 + 5)
    def add(s, nm, M, cu): (s.inst if s.own is None else s.own).setdefault(nm, []).append(np.r_[M, cu])
    own = None
    def nm(s, f, k, kd): return kit.inner(slots.modname(s.b, f, k, kd)) if f is not None and kd else kit.BLANK
    def wsh(s, L, k): return next((KJ[s.nm(f, k, kd)]['ws'] for f, kd in L if f is not None and kd not in (None, 'blank')), 0)
    def icu(s, rv, ws, sun, sky, z, hh=0): return [rv + 16 * (ws & 31) + 512 * hh, pack_sun(sun, sky) + 1024 * (ws >> 5), z, 1]          # 방 껍데기: 창 모양 번호는 두 값에 나눠 담는다
    def share(s, J):
        """층마다 똑같은 복도는 메시 하나로(창빛만 평균)"""
        S = {}
        for k, A in s.CM.items(): h = hashlib.md5(b''.join(np.round(v).astype(np.int64).tobytes() for v in (A['pos'] * 500, A['nrm'] * 50, A['uv'] * 500, A['uv2'] * 2000, A['col'] * 255, A['cus'][:, 1:] * 200, A['idx']))).hexdigest(); S.setdefault(h, []).append(k)
        for L in S.values():
            A = dict(s.CM[L[0]]); c = A['cus'].copy(); c[:, 0] = np.mean([s.CM[k]['cus'][:, 0] for k in L], 0); A['cus'] = c; save(f'{EXP}/c_{s.b.id}_{L[0]}.bin', weld(A), {}); s.out['ct'] += len(A['idx']); s.out['cm'] = s.out.get('cm', 0) + 1
            for k in L: J['floors'][k]['mesh'] = L[0]
    def run(s):
        b = s.b; J = dict(row=s.row, floors={}, wings=[[[round(float(v), 2) for v in q] for q in (w.E if ispol(w) else [w.p(*q) for q in ((0, 0), (w.L, 0), (w.L, w.W), (0, w.W))])] for w in b.wings]); J['pas'] = [i for i, w in enumerate(b.wings) if w.pas]; J['vf'] = sorted(b.wings[0].vf); J['cols'] = getattr(b, 'cols', []); J['sol'] = getattr(b, 'sol', []); J['wt'] = [w.kt for w in b.wings]          # pas: 1층이 뚫린 날개 번호, wt: 날개마다 맨 위층
        for k in b.floors: J['floors'][k] = s.floor(k)
        s.share(J); J['stairs'] = [s.stairinfo(*q) for q in b.stairs]; J['evs'] = [s.evinfo(*q) for q in b.evs]; return J
    def cbands(s, w, wi, k):
        """이 층의 통로 띠: (t0, t1, 종류, 띠번호)"""
        r = []; b = s.b
        for i, x in enumerate(w.bands):
            if x[0] == 'corr': r.append((x[1], x[2], 'corr', i))
            if x[0] == 'hall' and (b.id, wi, k) not in s.U:
                n = len(w.bands); g = 1.9
                if i + 1 < n and w.bands[i + 1][0] == 'room': r.append((x[2] - g, x[2], 'gal', i))
                elif i > 0 and w.bands[i - 1][0] == 'room': r.append((x[1], x[1] + g, 'gal', i))
        return r
    def mtx(s, w, x, s0, s1, m, H, back=None):
        """모듈 배치 행렬. 반환 (원점, X, Y, Z, 폭비율, 깊이비율)"""
        d = x[2] - x[1]; J = IJ[m]; sx = (s1 - s0) / J['W']; sd = 1. if m == 'ev1' else d / J['D']; u, v = np.r_[w.u, 0], np.r_[w.v, 0]
        if x[3] < 0: O = np.r_[w.p(s0, x[1]), 0.]; X, Y = u * sx, v * sd
        else: O = np.r_[w.p(s1, x[2]), 0.]; X, Y = -u * sx, -v * sd
        return O, X, Y, np.array([0, 0, H / 3.6 if J['zs'] == 1 else ceilh(H) / 2.7]), sx, sd
    def pick(s, md, n, d, k, h, w):
        b = s.b; q = 'S' if d < 6.6 else 'L'
        if md == 'stair1': return 'stair1' + ('bot' if k == b.kmin else 'top' if k == w.kt else 'mid') + q
        if md == 'lobby3': return ('lobby2' if n == 2 else 'lobby3') + q
        if md == 'prof1': return ('prof1' if h % 2 else 'prof1b') + q
        return md + q if md in DUAL else md
    def floor(s, k):
        b = s.b; H = b.H; z = b.z0 + k * H; Hc = ceilh(H); s.inst = {}; s.cm = MB(); s.k = k; s.z = z; R = dict(rooms=[], doors=[], halls=[]); free = []; pas = []; seg = []; s.doors = R['doors']; Z = np.array([0, 0, H / 3.6])
        M = s.SM; cnt = [0]; fk = k + 1 if k >= 0 else k
        # --- 외벽 칸 색인
        FB = {}
        for f in b.fb:
            kd = f.get('kd', {}).get(k)
            if kd is not None: FB.setdefault((f['w'], f['side'], f['band']), []).append((f, kd))
        s.op = s.openings(k, FB); used = set()
        def pan(kd, O, X, Yn, cu, zz=None, kk=1.):              # 안쪽 외벽 판. O: 밖에서 봤을 때 왼쪽 끝, X: 폭 벡터, Yn: 안쪽 단위벡터, kk: 늘인 방의 민벽 조각이 제 폭만큼만 빛을 읽게 하는 배율(깊이 축 배율로 넘긴다)
            O = O + Yn * (.30 * (1 - kk)); Yn = Yn * kk; bw = KJ[kd]['bw']; s.add('i:' + kd, rowmat(np.r_[O, z if zz is None else zz], np.r_[X, 0] / bw, np.r_[Yn, 0], Z), cu); return bw
        def lmcu(ch, a0, neg, v0, sun, sky, row, nominal, page, lin=0):          # lin: 계단(높이 전체를 고르게 늘임)
            q = min(range(8), key=lambda i: abs(QS[i] - ch[2])); return [round(ch[0] + a0 * ch[2]) + 1024 * neg, round(ch[1] + v0 * ch[3]) + 1024 * nominal, page + 16 * row + 256 * q, pack_sun(sun, sky) + lin]
        # --- 방
        for wi, i, j, n, md in b.slots.get(k, []):
            w = b.wings[wi]; x = w.bands[i]; G = w.grid[i]; s0, s1 = G[j][0], G[j + n - 1][1]; d = x[2] - x[1]
            if md == 'dead': continue
            if md == 'link1' and s1 - s0 < .5: continue
            cnt[0] += 1; h = hash((b.id, k, wi, i, j)) & 0xffff; h = (b.id * 131 + (k + 8) * 17 + wi * 7 + i * 5 + j * 3) * 2654435761 % 65536; m = s.pick(md, n, d, k, h, w); J = IJ[m]; O, X, Y, Zs, sx, sd = s.mtx(w, x, s0, s1, m, H); O[2] = z; num = abs(fk) * 100 + cnt[0] % 100; rv = s.row % 4 + 4 * ((s.row // 4 + h % 3) % 4); ox = np.r_[X, 0][:2] / sx; oy = Y[:2] / sd
            fs = 1 if x[3] < 0 else 0; bays = {round(f['a'], 1): (f, kd) for f, kd in FB.get((wi, fs, i), [])}; ls = [s.fac.at(b, f, k) for q in range(n) for f, kd in [bays.get(round(G[j + q][0], 1), (None, None))] if f is not None and kd != 'blank']; sun = float(np.mean([a for a, _ in ls])) if ls else 0.; sky = float(np.mean([a for _, a in ls])) * len(ls) / n if ls else 0.
            # 복도 격자
            nb = i - 1 if x[3] < 0 else i + 1; cb = w.bands[nb] if 0 <= nb < len(w.bands) else None; hall = cb is not None and cb[0] in ('open', 'hall') and (b.id, wi, k) in s.U
            if cb is None: p, hw, ph = 4., 1.2, 0.
            else: p = w.L / max(1, round(w.L / 4)); hw = (cb[2] - cb[1]) / 2 if not hall and cb[0] == 'corr' else .95; ph = (s0 if x[3] < 0 else -s1) / p % 1.
            if hall: hj = IJ[s.U[b.id, wi, k]]; pw = 1984 + round(min(.62, hj['lav']) / .62 * 63); wl = round(np.clip(hj['wav'] * s.hsky(wi, k) / .8, 0, 1) * 62)
            else: pw = pack_pw(p, hw); wl = round(np.clip(s.cwin(w, wi, nb, (s0 + s1) / 2, k, 'front') / .8, 0, 1) * 62) if cb is not None else 0
            if J.get('front') and md != 'link1' and cb is not None: s.add('f:' + m, rowmat(O, X, Y, Zs), [s.row + 16 * wl, num, ph, pw])
            s.own = {}; own = s.own
            if m != 'ev1': s.add('m:' + m, rowmat(O, X, Y, Zs), s.icu(rv, s.wsh([bays.get(round(G[j + q][0], 1), (None, None)) for q in range(n)], k), sun, sky, round(J['D'] * 8) + 128 * round(J['W'] / 4), h // 7 % 4))
            # 뒷벽
            if 'bw' in J:
                for q in range(n):
                    g = G[j + q]; f, kd = bays.get(round(g[0], 1), (None, 'blank')); a, c = w.p(g[0], x[2 if fs else 1]), w.p(g[1], x[2 if fs else 1]); qq = q if x[3] < 0 else n - 1 - q; used.add(id(f)) if f is not None else None
                    P0, P1 = (c, a) if fs else (a, c); xm = J['W'] * (qq + 1) / n; ch = J['bw']; ch = [ch[0], ch[1], ch[2] * J['W'] / n / 4., ch[3]] if abs(J['W'] / n - 4.) > .01 else ch
                    cu = lmcu(J['bw'], xm - .06 if J['zs'] != 1 else xm - .10, 1, 0, sun, sky, rv, 1, J['page'], 1024 * (J['zs'] == 1))
                    if J['zs'] == 1 and kd == 'stair':          # 층을 관통하는 창: 아래(위)층도 같은 창이면 창턱(윗면)을 뺀다(음수로 표시)
                        if k > b.kmin and f['kd'].get(k - 1) == 'stair': cu[3] = -cu[3]
                        if k == w.kt or f['kd'].get(k + 1) == 'stair': cu[1] = -cu[1]
                    pan(s.nm(f, k, kd), P0, P1 - P0, -w.v if fs else w.v, cu)
            s.own = None
            # 빈 공간, 문
            A = lambda xx, yy: w.p(s0 + xx * sx, x[1] + yy * sd) if x[3] < 0 else w.p(s1 - xx * sx, x[2] - yy * sd); q4 = lambda xa, ya, xb, yb: Polygon([A(xa, ya), A(xb, ya), A(xb, yb), A(xa, yb)])
            if md == 'link1':                                      # 통로: 복도 쪽 이음, 반대쪽은 바깥벽·다른 날개·막힌 벽
                s.portal(A(.06, 0), A(3.94, 0), oy, -.02, .19); f, kd = bays.get(round(G[j][0], 1), (None, None)); D_ = J['D']; far = x[2] if fs else x[1]; edge = far < .01 or far > w.W - .01; nb2 = i + 1 if x[3] < 0 else i - 1; op = next((q for q in s.op.get((wi, fs), []) if q[3] == 'link' and q[0] > s0 - .1 and q[1] < s1 + .1), None) if edge else None; ends = []
                if not edge and 0 <= nb2 < len(w.bands) and w.bands[nb2][0] in ('corr', 'hall', 'open'): s.portal(A(3.94, D_), A(.06, D_), -oy, -.02, .32); ends = [q4(.06, -.05, 3.94, D_ + .05)]
                elif op and f is None:
                    a, c, dl = op[:3]; nn = w.v if fs else -w.v; P = lambda v: w.p(v, far); s.portal(P(a), P(c), -nn, -max(dl, 0.) * op[4] - .02, .02); ends = [q4(.06, -.05, 3.94, D_), Polygon([P(a) - nn * .4, P(c) - nn * .4, P(c) + nn * .4, P(a) + nn * .4])]; lo, hi = s0 + .06 * sx, s1 - .06 * sx
                    for v0, v1 in ((lo, a), (c, hi)):               # 짝보다 넓은 만큼은 벽
                        if v1 - v0 > .015: Q0, Q1 = P(v0) - nn * .02, P(v1) - nn * .02; Hz = ceilh(H); s.cm.face([(*Q0, 0), (*Q1, 0), (*Q1, Hz), (*Q0, Hz)], cc('wall', 'f_wall', 4, s.row), (*-nn, 0), K=(.05, 4., Hz, 2)); s.cm.L[-1][:] = (0, 1.)
                    s.portal(P(lo), P(hi), -nn, .0, .32)
                else:
                    a, c = w.p(s0, far), w.p(s1, far); P0, P1 = (c, a) if fs else (a, c); su, sk = s.fac.at(b, f, k) if f is not None else (0., 0.); used.add(id(f)) if f is not None else None; pan(s.nm(f, k, kd), P0, P1 - P0, -w.v if fs else w.v, [8 + 16 * int(np.dot(P1 - P0, w.u) < 0), pack_pw(4., 1.9), 15 + 16 * s.row, pack_sun(su, sk)]); ends = [q4(.06, -.05, 3.94, D_ - .30)]
                free += ends
            elif m == 'ev1': pass
            else:
                free.append(q4(.08 / sx, .16, J['W'] - .08 / sx, J['D'] - (.30 if 'bw' in J else 0.) / sd)); 
                for cx, wd, hh, *_ in J['doors'] + J['opens']: c0 = A(cx, 0.); e = ox * wd / 2; free.append(Polygon([c0 - e - oy * .05, c0 + e - oy * .05, c0 + e + oy * .22 * 1.2, c0 - e + oy * .22 * 1.2]))
                for cx, wd, hh, ty, hg in J['doors']: c0 = A(cx, 0.) + oy * .08; R['doors'].append([round(float(v), 3) for v in (*c0, *ox, *oy, wd, hh)] + ['abg'.index(ty), hg, num])
            for a in J.get('rail', []): P_ = [A(a[0], a[1]), A(a[2], a[1]), A(a[2], a[3]), A(a[0], a[3])]; seg += [(*P_[e], *P_[(e + 1) % 4]) for e in range(4)]
            R['rooms'].append(dict(m=m, g=own, num=num, nm=J['nm'], q=[[round(float(v), 2) for v in P] for P in (A(0, 0), A(J['W'], 0), A(J['W'], J['D']), A(0, J['D']))], O=[round(float(v), 3) for v in O], X=[round(float(v), 5) for v in X[:2]], Y=[round(float(v), 5) for v in Y[:2]]))
        # --- 큰 공간 / 작은 날개
        for wi, w in enumerate(b.wings):
            if not w.here(k): continue
            x0 = w.bands[0]
            if x0[0] == 'one':
                nL, nW = halls.nookkey(w); v = 'stor' if k < 0 or b.use in ('factory', 'plant') else ('loun', 'offi', 'loun', 'stor')[(b.id + wi + k) % 4]; m = f'n{nL}_{nW}_{v}'; J = IJ[m]; fx, fy = (w.L - .57) / (J['W'] - .6), (w.W - .57) / (J['D'] - .6); X = np.r_[w.u, 0] * fx; Y = np.r_[w.v, 0] * fy; O = np.r_[w.p(.285 - .3 * fx, .285 - .3 * fy), z]; rv = s.row; s.own = {}; own = s.own; sun, sky = s.sunavg(wi, 0, k); sky *= min(1., sum(f['w'] == wi and f.get('kd', {}).get(k, 'blank') != 'blank' for f in b.fb) / (2. * (nL + nW))); s.walls4(wi, w, 0., w.W, k, J, FB, used, pan, lmcu, rv, True, 0, free, seg, sky=sky); s.add('m:' + m, rowmat(O, X, Y, np.array([0, 0, Hc / 2.7])), s.icu(rv, 0, 0, sky, 0)); s.own = None; cnt[0] += 1
                R['rooms'].append(dict(m=m, g=own, num=0, nm=J['nm'], q=[[round(float(t), 2) for t in P] for P in (w.p(0, 0), w.p(w.L, 0), w.p(w.L, w.W), w.p(0, w.W))], O=[round(float(t), 3) for t in O], X=[round(float(t), 5) for t in X[:2]], Y=[round(float(t), 5) for t in Y[:2]])); free.append(Polygon([w.p(.3, .3), w.p(w.L - .3, .3), w.p(w.L - .3, w.W - .3), w.p(.3, w.W - .3)]))
            for i, x in enumerate(w.bands):
                if x[0] == 'poly' and (b.id, wi, k) in s.U:                # 꺾인 모퉁이 로비
                    m = s.U[b.id, wi, k]; J = IJ[m]; s.own = {}; own = s.own; sun, sky = s.sunavg(wi, i, k); s.wallsp(wi, w, k, J, FB, used, pan, lmcu, s.row, free, sky); X, Y = np.r_[w.u, 0], np.r_[w.v, 0]; O = np.r_[w.p(0, 0), z]; s.add('m:' + m, rowmat(O, X, Y, np.array([0, 0, 1.])), s.icu(s.row, 0, 0, sky, 0)); s.own = None; free.append(Polygon(w.I))
                    R['halls'].append(dict(m=m, g=own, sky=round(sky, 3), nm=J['nm'], name=J.get('name', ''), O=[round(float(t), 3) for t in O], X=[round(float(t), 5) for t in X[:2]], Y=[round(float(t), 5) for t in Y[:2]], q=[[round(float(t), 2) for t in P] for P in w.E]))
                if x[0] in ('open', 'hall') and (b.id, wi, k) in s.U:
                    m = s.U[b.id, wi, k]; J = IJ[m]; nf = w.kt + 1 if x[0] == 'hall' else 1; s.own = {}; own = s.own
                    for q in range(nf): s.walls4(wi, w, x[1], x[2], k + q, J, FB if q == 0 else {key: L for key, L in s.fbk(k + q).items()}, used, pan, lmcu, s.row, False, q, free if q == 0 else [], seg if q == 0 else [], band=i)
                    X, Y = np.r_[w.u, 0], np.r_[w.v, 0]; O = np.r_[w.p(0, x[1]), z]; sun, sky = s.sunavg(wi, i, k); s.add('m:' + m, rowmat(O, X, Y, np.array([0, 0, 1.])), s.icu(s.row, 0, 0, sky, 0)); s.own = None; e = J['ext']; free.append(Polygon([w.p(e[0], x[1] + e[2]), w.p(e[1], x[1] + e[2]), w.p(e[1], x[1] + e[3]), w.p(e[0], x[1] + e[3])]))
                    R['halls'].append(dict(m=m, g=own, sky=round(sky, 3), nm=J['nm'], name=J.get('name', ''), O=[round(float(t), 3) for t in O], X=[round(float(t), 5) for t in X[:2]], Y=[round(float(t), 5) for t in Y[:2]], q=[[round(float(t), 2) for t in P] for P in (w.p(0, x[1]), w.p(w.L, x[1]), w.p(w.L, x[2]), w.p(0, x[2]))]))
        # --- 복도
        for wi, w in enumerate(b.wings):
            for t0, t1, kd, i in s.cbands(w, wi, k) if w.here(k) else (): s.corridor(wi, w, i, t0, t1, kd, k, H, Hc, FB, used, pan, free, seg)
        # --- 출입문
        for e in b.doors:
            if e['k'] != k: continue
            f = e['f']; kd = f.get('kd', {}).get(k)
            if kd is None: continue
            J = KJ[s.nm(f, k, kd)]; ux = (f['p1'] - f['p0']) / f['w_']
            if not J['doors']: continue
            x0, x1, hh, dp = J['doors'][0]; sx = f['w_'] / J['bw']; a, c = f['p0'] + ux * x0 * sx, f['p0'] + ux * x1 * sx; nn = f['n']; free.append(Polygon([a + nn * .6, c + nn * .6, c - nn * .7, a - nn * .7])); m0 = (a + c) / 2 - nn * dp; R['doors'].append([round(float(v), 3) for v in (*m0, *ux, *-nn, np.hypot(*(c - a)), hh * H / 3.6)] + [3, 0, 0]); R.setdefault('ext', []).append([round(float(v), 3) for v in (*((a + c) / 2), *nn, np.hypot(*(c - a)), f['g2'], f['w_'])] + [int(e['main'])])
        # --- 충돌선
        F = unary_union([g.buffer(.012, join_style=2) for g in free if g.is_valid and g.area > .01]); S = []
        for P in polys(F):
            for r in [P.exterior, *P.interiors]: c = np.array(r.simplify(.03).coords); S += [(*c[q], *c[q + 1]) for q in range(len(c) - 1)]
        S += seg; R['seg'] = np.round(np.array(S), 3).ravel().tolist(); R['area'] = round(F.area, 1); R['comp'] = len(polys(F)); s.__dict__.setdefault('FF', {})[k] = polys(F); s.__dict__.setdefault('DR', {})[k] = [q[:2] for q in R.get('ext', [])]
        if s.cm.tris: s.CM[k] = s.cm.arrays()
        R['g'] = []
        def put(I):
            r = []
            for q, L in sorted(I.items()): a = np.array(L, '<f4'); r.append([q, len(s.out['blob']) // 64, len(a)]); s.out['blob'] += a.tobytes()
            return r
        R['g'] = put(s.inst)
        for q in R['rooms'] + R['halls']: q['g'] = put(q['g'])
        return R
    def fbk(s, k):
        FB = {}
        for f in s.b.fb:
            kd = f.get('kd', {}).get(k)
            if kd is not None: FB.setdefault((f['w'], f['side'], f['band']), []).append((f, kd))
        return FB
    def sunavg(s, wi, i, k):
        r = [s.fac.at(s.b, f, k) for f in s.b.fb if f['w'] == wi and f['band'] == i and f.get('kd', {}).get(k, 'blank') != 'blank']; return (float(np.mean([a for a, _ in r])), float(np.mean([a for _, a in r]))) if r else (0., 0.)
    def hsky(s, wi, k): return s.sunavg(wi, next(i for i, x in enumerate(s.b.wings[wi].bands) if x[0] in ('open', 'hall')), k)[1]
    def walls4(s, wi, w, t0, t1, k, J, FB, used, pan, lmcu, row, nominal, lev, free, seg, band=0, sky=None):
        """네 벽: 외벽 칸은 안쪽 판, 나머지는 민벽(출입구 제외). lev: 바닥에서 몇 층 위인가"""
        k1 = lambda v: (1.004 if abs(v - 1) < .004 else v) if nominal else 1.; b = s.b; H = b.H; L, W = w.L, t1 - t0; zz = b.z0 + k * H; ex = J['ext']; kx, ky = (J['W'] / L, J['D'] / W) if nominal else (1., 1.); nn = [-w.v, w.v, -w.u, w.u]; sky = s.hsky(wi, k - lev) if sky is None else sky          # 창빛은 방 전체 평균으로(벽마다 다르면 얼룩져 보인다)
        for sd in range(4):
            room = None
            if sd == 0 and t0 > .01 or sd == 1 and t1 < w.W - .01: 
                nb = band - 1 if sd == 0 else band + 1; o = w.bands[nb]
                if o[0] in ('room', 'core') and (o[3] > 0) == (sd == 0): room = nb          # 방 앞벽이 대신한다(통로·빈 칸만 메움)
                else: room = None
                if o[0] == 'corr': s.holewall(wi, w, sd, t0 if sd == 0 else t1, k, J, lev, lmcu, row, free, seg); continue
            A = L if sd < 2 else W; ch = J['wch'][sd]; org = ex[0] if sd < 2 else ex[2]; kk = kx if sd < 2 else ky; iv = []; bd = 0 if sd == 0 else len(w.bands) - 1 if sd == 1 else band; P = lambda a: w.p(a, t0) if sd == 0 else w.p(a, t1) if sd == 1 else w.p(0, t0 + a) if sd == 2 else w.p(L, t0 + a); neg = sd in (1, 2)
            for f, kd in FB.get((wi, sd, bd), []) if room is None else []:          # 방 너머의 바깥벽은 그 방이 그린다
                off = t0 if sd > 1 else 0.; a, c = f['a'] - off, f['c'] - off; su, sk = s.fac.at(b, f, k); used.add(id(f)); iv.append((a, c)); a0 = c if neg else a; pan(s.nm(f, k, kd), f['p0'], f['p1'] - f['p0'], -f['n'], lmcu(ch, a0 * kk - org, neg, lev * H if not nominal else 0, su if kd != 'blank' else 0., sky, row, int(nominal), J['page']), zz, k1(kk) if kd == 'blank' else 1.)
            if room is not None: iv += [(w.grid[room][q[2]][0] + m_, w.grid[room][q[2] + q[3] - 1][1] - m_) for q in b.slots.get(k, []) if q[0] == wi and q[1] == room and q[4] != 'dead' for m_ in [.015 * (w.grid[room][q[2] + q[3] - 1][1] - w.grid[room][q[2]][0]) if q[4] == 'link1' else 0.]]
            if lev == 0 and room is None:
                for g0, g1, dl, kd_, me in s.op.get((wi, sd), []):
                    if kd_ == 'gate': off = t0 if sd > 1 else 0.; a, c = max(0., g0 - off), min(A, g1 - off); iv.append((a, c)) if c - a > .3 else None; q = [P(a) + nn[sd] * .35, P(c) + nn[sd] * .35, P(c) - nn[sd] * .5, P(a) - nn[sd] * .5]; free.append(Polygon(q)) if c - a > .3 else None; s.jamb(P(a), P(c), nn[sd], sd); s.portal(P(a), P(c), nn[sd], 0., dl + .02) if me and dl > .012 else None
            if room is not None and w.bands[band][0] == 'hall':
                zf, Hz = zz - s.z, ceilh(H); d = -nn[sd]; hs = s.hsky(wi, k - lev); u_ = lambda x, y: ((ch[0] + (x - org) * ch[2]) / 1024., (ch[1] + min(y + lev * H, J['H']) * ch[3]) / 1024.); g = np.linspace(0, A, max(1, round(A / 8.)) + 1)
                for x0, x1 in zip(g[:-1], g[1:]):
                    q0, q1 = P(x0) + d * .012, P(x1) + d * .012; s.cm.face([(*q0, zf + Hz - .03), (*q1, zf + Hz - .03), (*q1, zf + H + .02), (*q0, zf + H + .02)], cc('wall', 'f_wall', 0, row), (*d, 0), [(x0, Hz), (x1, Hz), (x1, H), (x0, H)]); Q = s.cm.P[-1]; s.cm.L[-1][:] = [u_(float(np.dot(v[:2] - P(0.), P(1.) - P(0.))), v[2] - zf) for v in Q]; s.cm.K[-1][:] = (J['page'], hs, 0, 3)
            cur = 0.
            for a, c in sorted(iv) + [(A, A)]:
                if a - cur > .12:
                    if room is not None:
                        for xa, sg in ((cur, -1), (a, 1)):
                            if .01 < xa < A - .01: p_ = P(xa); e = (P(1.) - P(0.)) * sg; zf = zz - s.z; s.cm.face([(*p_, zf), (*(p_ - nn[sd] * .298), zf), (*(p_ - nn[sd] * .298), zf + ceilh(H)), (*p_, zf + ceilh(H))], cc('wall', 'f_wall', 4, s.row), (*e, 0), K=(.05, 4., ceilh(H), 2)); s.cm.L[-1][:] = (0, 1.)
                    n = max(1, round((a - cur) / 4.)); g = np.linspace(cur, a, n + 1)
                    for q in range(n): p0, p1 = (P(g[q + 1]), P(g[q])) if neg else (P(g[q]), P(g[q + 1])); a0 = g[q + 1] if neg else g[q]; pan(kit.BLANK, p0, p1 - p0, -nn[sd], lmcu(ch, a0 * kk - org, neg, lev * H if not nominal else 0, 0., sky, row, int(nominal), J['page']), zz, k1(kk))
                cur = max(cur, c)
    def wallsp(s, wi, w, k, J, FB, used, pan, lmcu, row, free, sky):
        """다각형 로비의 벽: 변마다 외벽 칸, 개구부, 나머지는 민벽(안쪽 꼭짓점 사이를 빈틈없이)"""
        for e in range(len(w.E)):
            o, d, n, _ = w.side(4 + e); P = lambda a: o + d * a; ch = J['wch'][e]; lo = J['eo'][e]; hi = lo + J['il'][e]; iv = []; M = lambda a, su, sk: lmcu(ch, a - lo, 0, 0, su, sk, row, 0, J['page'])
            for f, kd in FB.get((wi, 4 + e, 0), []): used.add(id(f)); iv.append((f['a'], f['c'])); pan(s.nm(f, k, kd), f['p0'], f['p1'] - f['p0'], -f['n'], M(f['a'], s.fac.at(s.b, f, k)[0] if kd != 'blank' else 0., sky))
            for a, c, dl, kd_, me in s.op.get((wi, 4 + e), []): iv.append((a, c)); free.append(Polygon([P(a) + n * .35, P(c) + n * .35, P(c) - n * .5, P(a) - n * .5])); s.jamb(P(a), P(c), n, 4 + e); s.portal(P(a), P(c), n, 0., dl + .02) if me and dl > .012 else None
            cur = lo
            for a, c in sorted(iv) + [(hi, hi)]:
                if a - cur > .015: g = np.linspace(cur, a, max(1, round((a - cur) / 4.)) + 1); [pan(kit.BLANK, P(x0), P(x1) - P(x0), -n, M(x0, 0., sky)) for x0, x1 in zip(g[:-1], g[1:])]
                cur = max(cur, c)
    def jamb(s, a, c, n, sd):
        """개구부 옆면(벽 두께)과 문턱"""
        Hc = ceilh(s.b.H); e = (c - a) / (np.hypot(*(c - a)) + 1e-6); 
        for p, q in ((a, e), (c, -e)): s.cm.face([(*(p + n * .06), 0), (*(p - n * .31), 0), (*(p - n * .31), Hc), (*(p + n * .06), Hc)], cc('wall', 'f_wall', 4, s.row), (*q, 0), K=(.05, 4., Hc, 2)); s.cm.L[-1][:] = (0, 1.)
        m = [(*(a + n * .06), .002), (*(c + n * .06), .002), (*(c - n * .31), .002), (*(a - n * .31), .002)]; s.cm.face(m, cc('metal', 'frame', 4, s.row), (0, 0, 1), K=(.05, 4., Hc, 2)); s.cm.L[-1][:] = (0, 0.); s.cm.face([(x, y, Hc - .002) for x, y, _ in m], cc('wall', 'f_wall', 4, s.row), (0, 0, -1), K=(.05, 4., Hc, 2)); s.cm.L[-1][:] = (0, 0.)
    def openings(s, k, FB):
        """날개끼리 맞닿은 개구부를 양쪽이 같은 폭으로 맞춘다. 짝이 없으면 막는다. {(날개, 변): [(a, c, 벽 사이 틈, 종류, 틈을 메우는 쪽)]}"""
        b = s.b; C = []; out = {}
        for wi, w in enumerate(b.wings):
            if not w.here(k): continue
            C += [(wi, g, g0, g1, 'gate') for g, g0, g1 in w.gate]; C += [(wi, 2 + e, x[1] + (.30 if x[1] < .01 else 0.), x[2] - (.30 if x[2] > w.W - .01 else 0.), 'end') for e, t0 in w.ends(k) for x in w.bands if x[0] == 'corr' and abs(x[1] - t0) < 1e-6]
            for q, i, j, n, md in b.slots.get(k, []):
                if q != wi or md != 'link1': continue
                x = w.bands[i]; far = x[2] if x[3] < 0 else x[1]; G = w.grid[i]; sd = 0 if far < .01 else 1
                if .01 < far < w.W - .01 or any(abs(f['a'] - G[j][0]) < .06 for f, _ in FB.get((wi, sd, i), [])): continue
                m_ = .015 * (G[j + n - 1][1] - G[j][0]); C.append((wi, sd, G[j][0] + m_, G[j + n - 1][1] - m_, 'link'))
        def geo(c): w = b.wings[c[0]]; o, d, n, _ = w.side(c[1]); return o, d, n, lambda a: w.at(c[1], a)
        G_ = [geo(c) for c in C]; drop = set()
        for x, c in enumerate(C):                            # 홀 바닥이 없는 층: 허공으로 뚫리지 않게 문턱을 난간 통로 끝으로 옮긴다(통로가 없으면 막는다)
            w = b.wings[c[0]]
            if c[4] != 'gate' or (b.id, c[0], k) in s.U or not any(q[0] == 'hall' for q in w.bands): continue
            o, e, n, P = G_[x]; g = next(((t0 + .15, t1 - .10) for t0, t1, kd, _ in s.cbands(w, c[0], k) if kd == 'gal'), None) if c[1] > 1 else None; drop.add(x)
            for y, d in enumerate(C):
                if d[0] == c[0] or d[4] != 'gate' or np.dot(n, G_[y][2]) > -.8: continue
                m = (G_[y][3](d[2]) + G_[y][3](d[3])) / 2; dl = float(np.dot(m - o, n)); a = float(np.dot(m - o, e))
                if not (-3.3 < dl < 1.0 and c[2] < a < c[3]): continue
                drop.add(y); w2 = b.wings[d[0]]; ln = w2.L if d[1] < 2 else w2.W
                if g is None: continue
                a0, a1 = sorted(float(np.dot(P(t) - G_[y][0], G_[y][1])) for t in g); a0, a1 = max(a0, .36), min(a1, ln - .36)
                if a1 - a0 > .85: drop -= {x, y}; C[y] = (*d[:2], a0, a1, 'gate'); C[x] = (*c[:2], *g, 'gate')
        for x, c in enumerate(C):
            if x in drop: continue
            o, e, n, P = G_[x]; best = None
            for y, d in enumerate(C):
                if y in drop or d[0] == c[0] or np.dot(n, G_[y][2]) > -.8: continue
                qa, qb = G_[y][3](d[2]), G_[y][3](d[3]); dl = float(np.dot((qa + qb) / 2 - o, n)); a0, a1 = sorted((float(np.dot(qa - o, e)), float(np.dot(qb - o, e)))); lo, hi = max(a0, c[2]), min(a1, c[3])
                if -3.3 < dl < 1.0 and hi - lo > .75 and (best is None or hi - lo > best[1] - best[0]): best = (lo, hi, dl, c[4], x < y)
            if best: out.setdefault((c[0], c[1]), []).append(best)
        return out
    def endwall(s, w, i, sx, n, ta, tb, tc, p):
        """복도 끝 막힌 벽(칠 두 색)"""
        if tb - ta < .03: return
        Hc = ceilh(s.b.H); P0, P1 = w.p(sx, ta) + n * .02, w.p(sx, tb) + n * .02
        for z0, z1, pl in ((0, 1.15, 'f_dado'), (1.15, Hc, 'f_wall')): s.cm.face([(*P0, z0), (*P1, z0), (*P1, z1), (*P0, z1)], cc('wall', pl, 4, s.row), (*n, 0), [(ta, z0), (tb, z0), (tb, z1), (ta, z1)], K=(.02, p, Hc, 1)); s.cm.L[-1][:] = [(sx / p, w.st(v[:2])[1] - tc) for v in s.cm.P[-1]]
    def portal(s, a, c, n, d0, d1):
        """벽 두께만큼의 이음: 바닥, 천장, 양 옆. a->c 는 여는 폭, n 은 안쪽"""
        Hc = ceilh(s.b.H); e = (c - a) / (np.hypot(*(c - a)) + 1e-6); K_ = (.05, 4., Hc, 2)
        for p, q in ((a, e), (c, -e)): s.cm.face([(*(p + n * d0), 0), (*(p + n * d1), 0), (*(p + n * d1), Hc), (*(p + n * d0), Hc)], cc('wall', 'f_wall', 4, s.row), (*q, 0), K=K_); s.cm.L[-1][:] = (0, 1.)
        m = [a + n * d0, c + n * d0, c + n * d1, a + n * d1]; s.cm.face([(*v, .003) for v in m], cc('vinyl', 'f_corr', 4, s.row), (0, 0, 1), K=K_); s.cm.L[-1][:] = (0, 0.); s.cm.face([(*v, Hc - .003) for v in m], cc('wall', 'f_wall', 4, s.row), (0, 0, -1), K=K_); s.cm.L[-1][:] = (0, 0.)
    def holewall(s, wi, w, sd, t, k, J, lev, lmcu, row, free, seg):
        """체육관 복도와 경기장 사이 벽: 1층은 통로, 위층은 관람 창"""
        b = s.b; H = b.H; Hc = ceilh(H); L = w.L; n = max(2, round(L / 5.)); g = np.linspace(0, L, n + 1); d = w.v * (1 if sd == 0 else -1); zb = b.z0 + k * H - s.z; ch = J['wch'][sd]; ex = J['ext']; top = H if lev < w.kt else Hc; hs = s.hsky(wi, k - lev)
        for q in range(n):
            a, c = g[q], g[q + 1]; m = (a + c) / 2; op = lev == 0 and q % 2 == 1; h0, h1, z0, z1 = (m - 1.2, m + 1.2, 0., 2.3) if op else (a + .35, c - .35, 1.05, 2.45); hole = lev > 0 or op
            R = [(a, h0, 0, top), (h1, c, 0, top), (h0, h1, 0, z0), (h0, h1, z1, top)] if hole else [(a, c, 0, top)]
            for x0, x1, y0, y1 in R:
                if y1 - y0 < .01 or x1 - x0 < .01: continue
                p0, p1 = w.p(x0, t), w.p(x1, t); uv = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; e = d * .10; s.cm.face([(*(p0 + e), zb + y0), (*(p1 + e), zb + y0), (*(p1 + e), zb + y1), (*(p0 + e), zb + y1)], cc('wall', 'f_wall', 0, row), (*d, 0), uv); u = lambda xx, yy: ((ch[0] + (xx - ex[0]) * ch[2]) / 1024., (ch[1] + (min(yy + lev * H, J['H']) * ch[3])) / 1024.)
                Q = s.cm.P[-1]; ss = [w.st(v[:2])[0] for v in Q]; s.cm.L[-1][:] = [u(a_, v[2] - zb) for a_, v in zip(ss, Q)]; s.cm.K[-1][:] = (J['page'], hs, 0, 3)
                if y1 <= Hc + .7: y1 = min(y1, Hc)
                if lev == 0 or 1: s.sidewall(w, x0, x1, t, -d, y0, min(y1, Hc), zb) if y0 < Hc else None
            if hole:
                for xa, sg in ((h0, 1), (h1, -1)): P_ = w.p(xa, t); e = w.u * sg; s.cm.face([(*(P_ + d * .1), zb + z0), (*(P_ - d * .02), zb + z0), (*(P_ - d * .02), zb + z1), (*(P_ + d * .1), zb + z1)], cc('plastic', 'f_frame', 4, row), (*e, 0), K=(.05, 4., Hc, 2)); s.cm.L[-1][:] = (0, 1.)
                for zq, sg in ((z0, 1), (z1, -1)): A_, B_ = w.p(h0, t), w.p(h1, t); s.cm.face([(*(A_ + d * .1), zb + zq), (*(B_ + d * .1), zb + zq), (*(B_ - d * .02), zb + zq), (*(A_ - d * .02), zb + zq)], cc('plastic', 'f_frame', 4, row), (0, 0, sg), K=(.05, 4., Hc, 2)); s.cm.L[-1][:] = (0, 1.)
            if op and lev == 0: A_, B_ = w.p(h0, t), w.p(h1, t); free.append(Polygon([A_ - d * .3, B_ - d * .3, B_ + d * .4, A_ + d * .4]))
    def cwin(s, w, wi, i, sx, k, what='front', tt=.5):
        """복도 한 지점의 창빛(E/pi). 긴 면이 외벽이면 띠창, 끝에 창이 있으면 거리로 감쇠"""
        b = s.b; x = w.bands[i] if 0 <= i < len(w.bands) else None
        if x is None or x[0] != 'corr': return .03
        key = (wi, i, k); c = s.__dict__.setdefault('cw', {})
        if key not in c:
            side = 0 if x[1] < .01 else 1 if x[2] > w.W - .01 else None; L = []
            if side is not None: L = [(f['a'], f['c'], s.fac.at(b, f, k)[1]) for f in b.fb if f['w'] == wi and f['side'] == side and f['band'] == i and f.get('kd', {}).get(k, 'blank') != 'blank']
            c[key] = (L, endwin(b, w, x, k), [np.mean([s.fac.at(b, f, k)[1] for f in b.fb if f['w'] == wi and f['side'] == 2 + e and abs(f['a'] - x[1]) < .3] or [0.]) for e in (0, 1)])
        L, E, Q = c[key]; v = .012
        for a, e, sk in L: dd = max(a - sx, sx - e, 0.); v += (.26 if what == 'front' else .20 if what == 'floor' else .10) * sk / (1 + (dd / 1.3) ** 2) * (1. if dd == 0 else .45)
        for e, sk, d in ((E[0], Q[0], sx), (E[1], Q[1], w.L - sx)):
            if e: v += sk * {'front': .16, 'floor': .30, 'ceil': .13, 'end': .05}.get(what, .1) / (1 + (d / 1.7) ** 2)
        return float(min(v, .8))
    def sidewall(s, w, s0, s1, t, n, z0, z1, zb=0., f=4):
        """복도 옆 민벽(칠 두 색)"""
        b = s.b; Hc = ceilh(b.H); p = w.L / max(1, round(w.L / 4)); m = max(1, int((s1 - s0) / 2.)); zs = [z0, *([1.15] if z0 < 1.15 < z1 else []), z1]
        for a, c in zip(zs[:-1], zs[1:]):
            for q in range(m): x0, x1 = s0 + (s1 - s0) * q / m, s0 + (s1 - s0) * (q + 1) / m; P0, P1 = w.p(x0, t), w.p(x1, t); s.cm.face([(*P0, zb + a), (*P1, zb + a), (*P1, zb + c), (*P0, zb + c)], cc('wall', 'f_dado' if c <= 1.16 and z0 < 1 else 'f_wall', f, s.row), (*n, 0), [(x0, a), (x1, a), (x1, c), (x0, c)]); ss = np.array([w.st(v[:2])[0] for v in s.cm.P[-1]]); s.cm.L[-1][:] = np.c_[ss / p, np.full(4, s.chw)]; s.cm.K[-1][:] = [[s.cwin(w, b.wings.index(w), s.cbi, u, s.k, 'front'), p, Hc, 0] for u in ss]
        if z0 < .01: P0, P1 = w.p(s0, t), w.p(s1, t); e = n * .012; s.cm.face([(*(P0 + e), zb), (*(P1 + e), zb), (*(P1 + e), zb + .1), (*(P0 + e), zb + .1)], cc('plastic', 'f_base', f, s.row), (*n, 0), K=(.05, p, Hc, 0)); s.cm.L[-1][:] = [(w.st(v[:2])[0] / p, s.chw) for v in s.cm.P[-1]]
    chw = 1.2; cbi = 0
    def corridor(s, wi, w, i, t0, t1, kd, k, H, Hc, FB, used, pan, free, seg):
        b = s.b; L = w.L; p = L / max(1, round(L / 4)); hw = (t1 - t0) / 2; tc = (t0 + t1) / 2; s.chw = hw; s.cbi = i; cm = s.cm; row = s.row; gal = kd == 'gal'; hx = w.bands[i]; ns = max(1, int(round(L / 1.35))); ew = sum((1 + e) for e, q in enumerate(endwin(b, w, hx, k)) if q); e0, e1 = (0. if (0, hx[1]) in w.endopen else .0), L
        # 바닥/천장
        for q in range(ns):
            a, c = L * q / ns, L * (q + 1) / ns
            for zz, l, pl, wh, up in ((0., 'vinyl', 'f_corr', 'floor', 1), (Hc, 'ceiling', 'none', 'ceil', -1)):
                if gal and up < 0 and k > 0 and False: continue
                P = [(*w.p(a, t0), zz), (*w.p(c, t0), zz), (*w.p(c, t1), zz), (*w.p(a, t1), zz)]; cm.face(P, cc(l, pl, 4, row), (0, 0, up), [(a, t0), (c, t0), (c, t1), (a, t1)]); st = np.array([w.st(v[:2]) for v in cm.P[-1]]); cm.L[-1][:] = np.c_[st[:, 0] / p, st[:, 1] - tc]; cm.K[-1][:] = [[s.cwin(w, wi, i, u, k, wh), p, Hc, 4 + round(L) + 256 * ew if up > 0 else 0] for u in st[:, 0]]
        for q in range(int(round(L / p))):                     # 천장등
            c = (q + .5) * p; Q = [(*w.p(c + sx * .6, tc + sy * .15), Hc - .012) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; cm.face(Q, cc('plastic', 'lampw', 2, row), (0, 0, -1), K=(0, p, Hc, 0)); Q = [(*w.p(c + sx * .625, tc + sy * .175), Hc - .010) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; cm.face(Q, cc('plastic', 'white', 4, row), (0, 0, -1), K=(.05, p, Hc, 0)); cm.L[-1][:] = (0, .2)
        s.out['lamps'] += int(round(L / p)); en = [0. if gal or next((q for q in s.op.get((wi, 2 + e), []) if q[3] == 'end' and q[0] > t0 - .05 and q[1] < t1 + .05), None) or not any(f['a'] < t1 - .2 and f['c'] > t0 + .2 for f, _ in FB.get((wi, 2 + e, i), [])) else .30 for e in (0, 1)]; ed = [.30 if not gal and t0 < .01 else 0., .30 if not gal and t1 > w.W - .01 else 0.]          # 외벽은 안쪽 면이 .30 m 들어와 있다
        free.append(Polygon([w.p(en[0], t0 + ed[0]), w.p(L - en[1], t0 + ed[0]), w.p(L - en[1], t1 - ed[1]), w.p(en[0], t1 - ed[1])]))
        # 긴 두 면
        for sd, t, n in ((0, t0, w.v), (1, t1, -w.v)):
            nb = i - 1 if sd == 0 else i + 1; edge = (sd == 0 and t0 < .01) or (sd == 1 and t1 > w.W - .01); iv = []; o = w.bands[nb] if 0 <= nb < len(w.bands) else None
            if gal and not ((sd == 1 and o is not None and o[0] == 'room' and abs(t - hx[2]) < .01) or (sd == 0 and o is not None and o[0] == 'room' and abs(t - hx[1]) < .01)):
                if edge: pass
                elif k > 0:                                      # 난간 + 바닥 옆면
                    g = MB(); A_, B_ = w.p(0, t), w.p(L, t); [g.cyl((*(A_ + n * .06), z_), (*(B_ + n * .06), z_), r_, cc('metal', 'steel', 4, row), 6, None, False, K=(.05, p, Hc, 0)) for z_, r_ in ((1.0, .028), (.55, .014), (.18, .014))]; [g.cyl((*(w.p(x_, t) + n * .06), 0), (*(w.p(x_, t) + n * .06), 1.0), .018, cc('metal', 'steel', 4, row), 5, None, False, K=(.05, p, Hc, 0)) for x_ in np.arange(.4, L, 1.2)]; g.face([(*A_, -.35), (*B_, -.35), (*B_, 0), (*A_, 0)], cc('metal', 'yellow', 4, row), (*-n, 0), K=(.05, p, Hc, 0)); C_ = w.p(0, t1 if sd == 0 else t0), w.p(L, t1 if sd == 0 else t0); g.face([(*A_, -.35), (*B_, -.35), (*C_[1], -.35), (*C_[0], -.35)], cc('metal', 'grey', 4, row), (0, 0, -1), K=(.05, p, Hc, 0)); cm.merge(g); continue
                else: s.sidewall(w, 0, L, t, n, 0, Hc); continue
            if edge:
                for f, kq in FB.get((wi, sd, i), []): iv.append((f['a'], f['c'])); used.add(id(f)); s.canpan(pan, f, kq, w, wi, i, k, p, hw, 0, sd)
                for g0, g1, dl, kd_, me in s.op.get((wi, sd), []):
                    if kd_ == 'gate': iv.append((g0, g1)); s.portal(w.p(g0, t), w.p(g1, t), -n, -.32, dl + .02 if me and dl > .012 else .01); free.append(Polygon([w.p(g0, t) - n * .35, w.p(g1, t) - n * .35, w.p(g1, t) + n * .45, w.p(g0, t) + n * .45]))
            elif o is not None and o[0] in ('room', 'core'):
                for q in b.slots.get(k, []):
                    if q[0] == wi and q[1] == nb and q[4] != 'dead' and ((o[3] > 0) == (sd == 0) or o[0] == 'core' and q[4] == 'link1'): G = w.grid[nb]; m_ = .015 * (G[q[2] + q[3] - 1][1] - G[q[2]][0]) if q[4] == 'link1' else 0.; iv.append((G[q[2]][0] + m_, G[q[2] + q[3] - 1][1] - m_))
            elif o is not None and o[0] in ('hall', 'open'): 
                if (b.id, wi, 0) in s.U and k >= 0: continue      # holewall 이 양쪽을 만든다
            cur = 0.
            for a, c in sorted(iv) + [(L, L)]:
                if a - cur > .015: s.sidewall(w, cur, a, t + (0. if not edge else .30 if sd == 0 else -.30), n, 0, Hc)          # 외벽 쪽 민벽은 창판 안쪽 면과 나란히
                cur = max(cur, c)
        # 양 끝
        for e, sx, n in ((0, 0., w.u), (1, L, -w.u)):
            op = next((q for q in s.op.get((wi, 2 + e), []) if q[3] == ('gate' if gal else 'end') and q[0] > t0 - .05 and q[1] < t1 + .05), None)
            if op: a, c, dl = op[:3]; free.append(Polygon([w.p(sx, a) - n * .45, w.p(sx, c) - n * .45, w.p(sx, c) + n * .3, w.p(sx, a) + n * .3])); s.endwall(w, i, sx, n, t0, a, tc, p); s.endwall(w, i, sx, n, c, t1, tc, p); s.portal(w.p(sx, a), w.p(sx, c), -n, 0., dl + .02) if op[4] and dl > .012 else None; continue
            q = [(f, kq) for f, kq in FB.get((wi, 2 + e, i), []) if f['a'] < t1 - .2 and f['c'] > t0 + .2]
            if q and not gal: [(used.add(id(f)), s.canpan(pan, f, kq, w, wi, i, k, p, hw, 1, 2 + e)) for f, kq in q]; continue
            s.endwall(w, i, sx, n, t0, t1, tc, p)
    def canpan(s, pan, f, kq, w, wi, i, k, p, hw, ty, sd):
        """해석적 조명을 쓰는 복도 쪽 외벽 판"""
        su, sk = s.fac.at(s.b, f, k); q = w.st(f['p0'])[0] / p; neg = np.dot(f['p1'] - f['p0'], w.u) < 0; ph = q % 1. if ty == 0 else 0.; pan(s.nm(f, k, kq), f['p0'], f['p1'] - f['p0'], -f['n'], [ph + 8 * ty + 16 * int(neg), pack_pw(p, hw), 15 + 16 * s.row, pack_sun(su, sk)])
    def reach(s):
        """바깥문에서 걸어서 닿지 못하는 층/구역 찾기"""
        b = s.b; N = [(k, i) for k in b.floors for i in range(len(s.FF[k]))]; at = lambda k, p: next((i for i, P in enumerate(s.FF[k]) if P.buffer(.3).contains(Point(p))), None); E = {}
        for q in b.stairs + b.evs:
            w = b.wings[q[0]]; x = w.bands[q[1]]; g = w.grid[q[1]][q[2]]; m = w.p((g[0] + g[1]) / 2, x[1] + .9 if x[3] < 0 else x[2] - .9) if q in b.stairs else w.p((g[0] + g[1]) / 2, x[1] - .8 if x[3] < 0 else x[2] + .8); L = [(k, at(k, m)) for k in b.floors]; L = [n for n in L if n[1] is not None]
            for u, v in zip(L[:-1], L[1:]): E.setdefault(u, []).append(v); E.setdefault(v, []).append(u)
        S_ = [(k, at(k, p)) for k, D in s.DR.items() for p in D]; S_ = [n for n in S_ if n[1] is not None]; seen = set(S_); st = list(S_)
        while st:
            for v in E.get(st.pop(), []):
                if v not in seen: seen.add(v); st.append(v)
        return [(k, i, round(s.FF[k][i].area), tuple(np.round(s.FF[k][i].representative_point().coords[0]))) for k, i in N if (k, i) not in seen and s.FF[k][i].area > 6], len(S_)
    def stairinfo(s, wi, i, j):
        w = s.b.wings[wi]; x = w.bands[i]; g = w.grid[i][j]; d = x[2] - x[1]; J = IJ['stair1mid' + ('S' if d < 6.6 else 'L')]; O, X, Y, Z, sx, sd = s.mtx(w, x, g[0], g[1], 'stair1mid' + ('S' if d < 6.6 else 'L'), s.b.H); return dict(O=[round(float(v), 3) for v in O[:2]], X=[round(float(v), 5) for v in X[:2]], Y=[round(float(v), 5) for v in Y[:2]], W=4., D=J['D'], ya=J['st'][0], yb=J['st'][1], t=w.kt)
    def evinfo(s, wi, i, j): w = s.b.wings[wi]; x = w.bands[i]; g = w.grid[i][j]; O, X, Y, Z, sx, sd = s.mtx(w, x, g[0], g[1], 'ev1', s.b.H); return dict(O=[round(float(v), 3) for v in O[:2]], X=[round(float(v), 5) for v in X[:2]], Y=[round(float(v), 5) for v in Y[:2]], t=w.kt)
def main(only=None):
    global IJ
    IJ.update(json.load(open(f'{EXP}/int.json'))); PGS = {}
    for m, J in IJ.items():                                    # 큰 공간 벽의 평균 밝기
        if 'wch' in J:
            if J['page'] not in PGS: a = (np.asarray(Image.open(f"{EXP}/lm_{J['page']:02d}.png"), 'f4') / 255) ** 2 * 1.2; PGS[J['page']] = a
            a = PGS[J['page']]; v = [(a[int(c[1]):int(c[1] + 2.2 * c[3]), int(c[0]):int(c[0] + 20)].mean(), a[1024 + int(c[1]):1024 + int(c[1] + 2.2 * c[3]), int(c[0]):int(c[0] + 20)].mean()) for c in J['wch'][:2]]; J['lav'], J['wav'] = [float(q) for q in np.mean(v, 0)]
    bs = halls.bld(); R, U = halls.spec(bs); fac = Fac(); out = dict(blob=bytearray(), ct=0, lamps=0); JJ = {}; bad = []
    [os.remove(f'{EXP}/{f}') for f in os.listdir(EXP) if f.startswith('c_')]; import leaf; leaf.export()
    for k, b in bs.items():
        if only and k not in only: continue
        a = Asm(b, U, fac, out); JJ[k] = a.run(); c, nd = a.reach(); bad += [(k, b.name, 'doors', nd, 'stairs', len(b.stairs), c)] if c else []
    open(f'{EXP}/inter.dat', 'wb').write(bytes(out['blob'])); json.dump(JJ, open(f'{EXP}/inter.json', 'w'), ensure_ascii=False); print('inst', len(out['blob']) // 64, '복도 메시', out.get('cm'), '층', sum(len(J['floors']) for J in JJ.values()), 'corr tris', out['ct'], 'lamps', out['lamps'], 'json MB', round(os.path.getsize(f'{EXP}/inter.json') / 1e6, 1)); print('못 가는 곳', len(bad)); [print(*q) for q in bad]
if __name__ == '__main__': main([int(v) for v in sys.argv[1:]] or None)
