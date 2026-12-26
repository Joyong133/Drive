"""완성된 바닥 메시 -> 0.25 m 격자 높이·재질 표(위에서 본 가장 높은 면). 다리는 따로.
cache/gridz.npz: z(f4), m(u1 재질 층), bz(다리 높이, 없으면 -999). 행 0 = 남쪽(Y0)"""
from common import *
import pickle, cv2
RES = .25; W = int((X1 - X0) / RES); H = int((Y1 - Y0) / RES)
def raster(P, I, val=None, sort=True, minnz=.25):
    """삼각형 번호 그림을 그린 뒤 평면식으로 높이 계산"""
    T = P[I]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1) + 1e-12; k = np.abs(n[:, 2]) / L > minnz; T, n, idx = T[k], n[k], np.where(k)[0]
    if sort: o = np.argsort(T[:, :, 2].mean(1), kind='stable'); T, n, idx = T[o], n[o], idx[o]
    im = np.full((H, W), -1, np.int32); sh = 4; q = np.round((T[:, :, :2] - [X0, Y0]) / RES * (1 << sh) - (1 << sh) / 2).astype(np.int32)
    for i in range(len(q)): cv2.fillConvexPoly(im, q[i], i, lineType=8, shift=sh)
    yy, xx = np.mgrid[0:H, 0:W]; x = X0 + (xx + .5) * RES; y = Y0 + (yy + .5) * RES; m = im >= 0; j = im[m]; a = T[j, 0]; z = np.full((H, W), -999., 'f4'); zz = a[:, 2] - (n[j, 0] * (x[m] - a[:, 0]) + n[j, 1] * (y[m] - a[:, 1])) / n[j, 2]; lo, hi = T[j, :, 2].min(1), T[j, :, 2].max(1); z[m] = np.clip(zz, lo, hi); tid = np.full((H, W), -1, np.int32); tid[m] = idx[j]; return z, tid
def build():
    g = pickle.load(open(f'{CACHE}/ground.pkl', 'rb')); P, I, C = [], [], []; n = 0
    for d in [*g['ch'].values(), *[g['met'][k] for k in ('stairs', 'ramps', 'porch') if k in g['met']]]: P.append(d['pos']); I.append(d['idx'] + n); C.append(d['col']); n += len(d['pos'])
    P, I, C = map(np.concatenate, (P, I, C)); z, t = raster(P, I); m = np.full(z.shape, 255, 'u1'); k = t >= 0; m[k] = np.round(C[I[t[k], 0], 0] * 255).astype('u1'); b = g['met']['bridges']          # bz: 두 번째 층(다리 위와 지하차도 안)
    u = g.get('under') or dict(pos=np.zeros((0, 3)), idx=np.zeros((0, 3), int)); bz, _ = raster(np.concatenate([b['pos'], u['pos']]), np.concatenate([b['idx'], u['idx'] + len(b['pos'])]), minnz=.8)
    np.savez(f'{CACHE}/gridz.npz', z=z, m=m, bz=bz); return z, m, bz
_G = {}
def grid():
    if not _G: q = np.load(f'{CACHE}/gridz.npz'); _G.update({k: q[k] for k in q.files})
    return _G
def hz(x, y, fill=True):
    """메시 표면 높이(가장 가까운 칸). 빈 곳은 지형식"""
    import terrain
    g = grid()['z']; x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); z = g[np.clip(((y - Y0) / RES).astype(int), 0, H - 1), np.clip(((x - X0) / RES).astype(int), 0, W - 1)]; b = z < -900; r = z.astype(float).copy()
    if b.any() and fill: r[b] = terrain.height(x[b], y[b])
    return r
if __name__ == '__main__':
    import time; t = time.time(); z, m, bz = build(); print('높이 격자', z.shape, '채움', (z > -900).mean().round(3), '다리', (bz > -900).sum(), round(time.time() - t, 1), 's')
    import terrain; r = np.random.RandomState(0); x, y = r.uniform(-500, 500, 4000), r.uniform(-400, 500, 4000); d = hz(x, y, False) - terrain.height(x, y); d = d[d > -900]; print('지형식과 차이 중앙/5%/95%', np.percentile(d, [50, 5, 95]).round(3))
