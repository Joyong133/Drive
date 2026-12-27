"""현관: 문턱 높이의 화강석 단 + 계단 + 난간 + 경사로. ground.pkl 의 met['porch'] 로 넣고 높이 격자를 다시 만든다.
순서: ground.py -> gridz.py -> porch.py -> export_ground.py"""
from common import *
import pickle, ground, gridz, layout, shapely
from ground import rail, col, rectp
from meshlib import *
def frame(x, y, nx, ny): M = np.eye(4); M[:2, 0] = (ny, -nx); M[:2, 1] = (nx, ny); M[:2, 3] = (x, y); return M
def main():
    g = pickle.load(open(f'{CACHE}/ground.pkl', 'rb'))
    if g['met'].pop('porch', None) is not None: pickle.dump(g, open(f'{CACHE}/ground.pkl', 'wb')); gridz.build(); gridz._G.clear()          # 다시 돌릴 때: 지난 현관이 없는 높이 격자에서 시작
    L = layout.get(); ground.wingcut(L); D = ground.doors(); mb = MB(); GR, CO = col('granite'), col('concrete'); W = L['wings']; ban = unary_union([W, *[L['regions'][k] for k in ('road', 'steps', 'pitch', 'track', 'water', 'ramp', 'pz_wall', 'pz_field', 'pz_court') if k in L['regions']]]); shapely.prepare(ban); done = []; st = dict(n=0, step=0, ramp=0, tall=0); info = []
    zz = lambda x, y: gridz.hz(x, y)
    for x, y, nx, ny, w, z, mn, bid, k in D:
        M = frame(x, y, nx, ny); u = np.array([ny, -nx]); n = np.array([nx, ny]); p = np.array([x, y]); W2 = (w + (1.6 if mn else .2)) / 2; Dp = 2.4 if mn else 1.5; top = z - .015; S = np.linspace(-W2, W2, 7); F = np.array([[p + u * a + n * d for a in S] for d in (.4, Dp * .5, Dp, Dp + .5)]).reshape(-1, 2); h = zz(F[:, 0], F[:, 1]); drop = top - float(np.percentile(h[-14:], 25)); lowz = float(h.min())
        q = rectp(x, y, nx, ny, -W2, W2, .0, Dp)
        if any(q.intersects(r) and abs(z - r_z) < 3 for r, r_z in done): W2 = w / 2 - .02; q = rectp(x, y, nx, ny, -W2, W2, .0, Dp)
        if drop < .05: info.append((bid, k, 0, round(drop, 2))); continue
        nst = max(0, int(np.ceil(drop / .17)) - 1); tr = .31; bz = lowz - .7; one = lambda i, side: mb.box((-W2 - (i * tr if side else 0), -.02, bz), (W2 + (i * tr if side else 0), Dp + i * tr, top - i * drop / (nst + 1)), GR, 'zy', 1 / 1.6, M=M); side = nst <= 2 and not any(rectp(x, y, nx, ny, -W2 - nst * tr, W2 + nst * tr, .05, Dp + nst * tr).buffer(-.03).intersects(r) for r, _ in done) and not rectp(x, y, nx, ny, -W2 - nst * tr, W2 + nst * tr, .08, Dp).intersects(W)
        for i in range(nst + 1): one(i, side)
        st['n'] += 1; st['step'] += nst; st['tall'] += drop > 1.
        if nst >= 3:                                          # 높으면 옆 벽과 난간
            e = Dp + nst * tr
            for s in (-1, 1):
                a, b = s * W2, s * (W2 + .22); lo, hi = min(a, b), max(a, b); mb.box((lo, -.02, bz), (hi, Dp, top + .12), CO, 'zy', 1 / 2.4, M=M); Q = lambda yy, zt: xf(M, np.array([[(a + b) / 2, yy, zt]]))[0]
                for i in range(1, nst + 1): mb.box((lo, Dp + (i - 1) * tr, bz), (hi, Dp + i * tr, top + .12 - i * drop / (nst + 1)), CO, 'zy', 1 / 2.4, M=M)
                rail(mb, [Q(.15, top + .1), Q(Dp, top + .1), Q(e, top + .1 - drop * nst / (nst + 1))], .85)
        # 경사로(정문, 옆으로)
        if mn and .12 < drop < .75:
            for s in (1, -1):
                Lr = max(1.2, drop / .095); Lr = min(Lr, 7.5); x0 = W2 + (nst * tr if side else .22 if nst >= 3 else 0); R = rectp(x, y, nx, ny, *sorted((s * (x0 - .02), s * (x0 + Lr + .3))), .12, 1.42)
                if ban.intersects(R) or any(R.intersects(r) for r, _ in done): continue
                aa = np.linspace(x0, x0 + Lr, max(3, int(Lr / .8) + 1)); gz = zz(*(p + u * (s * aa[-1]) + n * .77)); drop2 = top - float(gz[0]) - .01
                if drop2 < .02 or drop2 / Lr > .13: continue
                zr = lambda a: top - drop2 * (a - x0) / Lr
                for a, b in zip(aa[:-1], aa[1:]):
                    q4 = [(s * a, .12, zr(a)), (s * b, .12, zr(b)), (s * b, 1.42, zr(b)), (s * a, 1.42, zr(a))]; mb.face(xf(M, np.array(q4)), CO, (0, 0, 1.), [(a / 2.4, 0), (b / 2.4, 0), (b / 2.4, .54), (a / 2.4, .54)]); [mb.face(xf(M, np.array([(s * a, yy, zr(a)), (s * b, yy, zr(b)), (s * b, yy, bz), (s * a, yy, bz)])), CO, n3, [(a / 2.4, 0), (b / 2.4, 0), (b / 2.4, .4), (a / 2.4, .4)]) for yy, n3 in ((.12, -np.r_[n, 0]), (1.42, np.r_[n, 0]))]
                mb.face(xf(M, np.array([(s * aa[-1], .12, zr(aa[-1])), (s * aa[-1], 1.42, zr(aa[-1])), (s * aa[-1], 1.42, bz), (s * aa[-1], .12, bz)])), CO, np.r_[u * s, 0]); Q = lambda a, yy: xf(M, np.array([[s * a, yy, zr(a) - .03]]))[0]; rail(mb, [Q(x0 + .1, 1.38), Q(x0 + Lr - .05, 1.38)], .85); done.append((R, z)); st['ramp'] += 1; break
        done.append((rectp(x, y, nx, ny, -W2 - (nst * tr if side else 0), W2 + (nst * tr if side else 0), 0, Dp + nst * tr), z)); info.append((bid, k, nst, round(drop, 2)))
    g['met']['porch'] = weld(mb.arrays()); trim(g['met']); g['porch'] = info; pickle.dump(g, open(f'{CACHE}/ground.pkl', 'wb')); print('현관', st, '삼각형', len(g['met']['porch']['idx']))
def trim(met):
    """바깥 계단·다리·현관 단이 건물 안으로 파고든 조각을 잘라낸다"""
    import halls; bs = list(halls.bld().values())
    for nm in ('stairs', 'bridges', 'porch'):
        d = met[nm]; c = d['pos'][d['idx']].mean(1); k = np.zeros(len(c), bool)
        for b in bs: q = b.gpoly.buffer(-.10); shapely.prepare(q); k |= shapely.contains_xy(q, c[:, 0], c[:, 1]) & (c[:, 2] > b.z0 + b.kmin * b.H - .6) & (c[:, 2] < b.z0 + (b.kmax + 1) * b.H + 2)
        if k.any(): d['idx'] = d['idx'][~k]; print('건물 안으로 들어온', nm, '삼각형', int(k.sum()), '제거')
if __name__ == '__main__': main(); z, m, bz = gridz.build(); print('높이 격자 다시', (z > -900).mean().round(3))
