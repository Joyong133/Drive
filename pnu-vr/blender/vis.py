"""점의 해/하늘 가시도: 건물+지형 높이 격자(1 m) 위 광선 행진."""
from common import *
import pickle, terrain
_a, _e = np.radians(138.), np.radians(46.); SUN = np.array([np.sin(_a) * np.cos(_e), np.cos(_a) * np.cos(_e), np.sin(_e)]); _H = None
def grid():
    global _H
    if _H is None:
        from rasterio.features import rasterize; from affine import Affine
        W, H = int(X1 - X0), int(Y1 - Y0); T = Affine(1, 0, X0, 0, 1, Y0); gx, gy = np.meshgrid(X0 + np.arange(W) + .5, Y0 + np.arange(H) + .5); g = terrain.height(gx.ravel(), gy.ravel()).reshape(H, W); L = []; bs = pickle.load(open(f'{CACHE}/bld.pkl', 'rb'))
        L = sorted(((w.poly, w.zt + 1.1) for b in bs.values() for w in b.wings), key=lambda q: q[1])          # 낮은 것부터: 높은 날개가 덮어쓴다
        for r in pickle.load(open(f'{CACHE}/faclm.pkl', 'rb'))['roofs']:
            if len(r) > 9: L.append((box(r[3][0], r[3][1], r[3][0] + r[6], r[3][1] + r[7]).buffer(-.8), r[8] + 1))
        _H = np.maximum(g, rasterize(L, (H, W), fill=-99, transform=T, dtype='float32'))
    return _H
def march(P, d, far=160., st=2.):
    h = grid(); P = np.asarray(P, float); ok = np.ones(len(P), bool)
    for t in np.arange(st, far, st): q = P + d * t; i = np.clip((q[:, 0] - X0).astype(int), 0, h.shape[1] - 1); j = np.clip((q[:, 1] - Y0).astype(int), 0, h.shape[0] - 1); ok &= h[j, i] < q[:, 2]
    return ok
def sun(P, jitter=5, r=1.2): R = np.random.RandomState(0); return np.mean([march(P + R.normal(0, r, (1, 3)) * [1, 1, .5], SUN) for _ in range(jitter)], 0)
def sky(P, n=10):
    s = 0
    for e in (22, 50): 
        for k in range(n): a = 2 * np.pi * (k + e) / n; e_ = np.radians(e); s = s + march(P, np.array([np.sin(a) * np.cos(e_), np.cos(a) * np.cos(e_), np.sin(e_)]), 90.) * (.45 if e == 22 else .55)
    return s / n
