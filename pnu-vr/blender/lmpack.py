"""베이크 결과 -> 라이트맵 PNG: RGB = sqrt(간접광/1.5), A = 해 가시도"""
from common import *
import OpenEXR, cv2, pickle, sys
from PIL import Image
from scipy.ndimage import map_coordinates
AW, AH, CELL = LMW, LMH, LMC; SUN_L = np.array([1, .93, .82]) * 2.05; EXP = f'{WORK}/export'
_a, _e = np.radians(138.), np.radians(46.); SUN = np.array([np.sin(_a) * np.cos(_e), np.cos(_a) * np.cos(_e), np.sin(_e)])
rd = lambda n: list(OpenEXR.File(f'{CACHE}/lm_{n}.exr').channels().values())[0].pixels.astype('f4')
def fill(a, m, it=(2, 4, 8, 16)):
    """빈 곳(m=0)을 주변 값으로 채움"""
    w = m.astype('f4'); o = a * w[..., None]
    for s in it:
        g = cv2.GaussianBlur(o, (0, 0), s); g = g if g.ndim == 3 else g[..., None]; q = cv2.GaussianBlur(w, (0, 0), s); k = (w < .5) & (q > 1e-3); g = g / np.maximum(q, 1e-5)[..., None]; o = np.where(k[..., None], g, o); w = np.where(k, 1, w)
    return o
def enc(ind, sun): return np.dstack([np.sqrt(np.clip(ind / 1.5, 0, 1)), np.clip(sun, 0, 1)])
def bounce(n, size):
    c, d = rd(n + '_sund'), rd(n + '_sunt'); b = np.clip(d - c, 0, .6)[..., :3]; m = (c[..., 3] > .9) & (np.abs(d - c).max(2) < 1.); b = fill(b, m); b = cv2.GaussianBlur(cv2.medianBlur(b.astype('f4'), 3), (0, 0), 1.2); return cv2.resize(b, size, interpolation=cv2.INTER_LINEAR)
def topnormal(shape):
    """지형 법선 N·L"""
    import terrain; H, W = shape; x = X0 + (np.arange(W) + .5) / W * (X1 - X0); y = Y1 - (np.arange(H) + .5) / H * (Y1 - Y0); xs = x[::4]; ys = y[::4]; gx, gy = np.meshgrid(xs, ys); h = terrain.height(gx.ravel(), gy.ravel()).reshape(gx.shape); dy, dx = np.gradient(h, ys, xs); nl = (-dx * SUN[0] - dy * SUN[1] + SUN[2]) / np.sqrt(dx * dx + dy * dy + 1); return cv2.resize(nl.astype('f4'), (W, H), interpolation=cv2.INTER_LINEAR)
def ground():
    a, b = rd('ground_sky'), rd('ground_sun'); H, W = a.shape[:2]; m = a[..., 3] > .9; ind = a[..., :3] + bounce('ground', (W, H)); nl = np.clip(topnormal((H, W)), .12, 1); sun = b[..., 0] / (SUN_L[0] * nl)
    ind = fill(ind, m); Image.fromarray((enc(ind, sun) * 255 + .5).astype('u1')).save(f'{EXP}/ground_lm.png'); split('ground'); expo(); print('ground', W, H, 'sun mean', sun[m].mean().round(3), 'ind', ind[m].mean(0).round(3))
def patch(R=2.2, F=1.2):
    """bake_ext.py patch 로 구운 네모를 ground_lm.png 에 붙인다. 덤불·소품이 바뀐 자리(cache/lm_patch_at.json 의 [x, y, 반지름])만, 둘레는 부드럽게"""
    a0, b0, a1, b1 = json.load(open(f'{CACHE}/lm_patch.json')); im = np.asarray(Image.open(f'{EXP}/ground_lm.png')).copy(); H, W = im.shape[:2]; sz = (a1 - a0, b1 - b0); s, d = rd('patch_sky'), rd('patch_sun'); assert s.shape[:2] == sz[::-1], (s.shape, sz); m = s[..., 3] > .9
    ind = fill(s[..., :3] + bounce('patch', sz), m); nl = np.clip(topnormal((H, W))[b0:b1, a0:a1], .12, 1); new = enc(ind, d[..., 0] / (SUN_L[0] * nl)) * 255; k = np.zeros(sz[::-1], 'f4'); gx, gy = np.meshgrid(X0 + (np.arange(a0, a1) + .5) / W * (X1 - X0), Y1 - (np.arange(b0, b1) + .5) / H * (Y1 - Y0))
    for x, y, r in json.load(open(f'{CACHE}/lm_patch_at.json')): k = np.maximum(k, np.clip((r + F - np.hypot(gx - x, gy - y)) / F, 0, 1))
    old = im[b0:b1, a0:a1].astype('f4'); same = (k == 0) & m; print('붙임', int((k > 0).sum()), '화소, 안 바뀐 곳의 차이', np.abs(new - old)[same].mean(0).round(2), '바뀐 곳', (new - old)[k > .5].mean(0).round(1)); im[b0:b1, a0:a1] = np.clip(old + (new - old) * k[..., None], 0, 255).round().astype('u1'); Image.fromarray(im).save(f'{EXP}/ground_lm.png'); split('ground'); expo()
def wet():
    """물길 자리의 빛: 굽는 동안에는 물길이 깊은 구덩이여서 까맣다. 얕은 개울로 바꿨으므로 둑의 빛을 이어 붙인다(다음에 다시 구우면 필요 없다)"""
    import layout, terrain; a = np.asarray(Image.open(f'{EXP}/ground_lm.png')).copy(); H, W = a.shape[:2]; m = np.zeros((H, W), 'u1')
    for g in polys(layout.get()['regions']['water']):
        if terrain.channel(g) or g.area < 120: cv2.fillPoly(m, [np.round((np.array(g.buffer(.35).exterior.coords) - [X0, Y1]) * [W / (X1 - X0), -H / (Y1 - Y0)]).astype(np.int32)], 1)
    c = fill(a.astype('f4'), m == 0, (1.5, 3, 6, 12, 24)); c = cv2.GaussianBlur(c, (0, 0), 1.5); a[m > 0] = np.clip(c[m > 0] * [.88, .88, .88, .92], 0, 255).round().astype('u1'); Image.fromarray(a).save(f'{EXP}/ground_lm.png'); split('ground'); expo(); print('물길 빛', int(m.sum()), a[m > 0].mean(0).round(1))
def split(n, k=4):
    """밝기+햇빛(크게, 8x8 블록)과 색(작게, 4x4 블록)을 따로: 한 장에 담으면 압축 때문에 그늘에 초록·분홍 얼룩이 생긴다"""
    a = np.asarray(Image.open(f'{EXP}/{n}_lm.png')); c = (a[..., :3].astype('f4') / 255) ** 2; Y = c @ np.array([.2126, .7152, .0722], 'f4'); L = np.round(np.sqrt(Y) * 255).astype('u1'); Image.fromarray(np.dstack([L, L, L, a[..., 3]])).save(f'{EXP}/{n}_l.png')
    w = (Y > .002).astype('f4'); sz = ((a.shape[1] // k + 3) // 4 * 4, (a.shape[0] // k + 3) // 4 * 4); G = lambda q: cv2.GaussianBlur(q, (0, 0), k * .8); q = (G(c * w[..., None]) + np.array([.0862, .1, .1383], 'f4') * 1e-4) / (G(Y * w) + 1e-5)[..., None]; q = cv2.resize(q, sz, interpolation=cv2.INTER_AREA); Image.fromarray(np.round(np.clip(q / 2, 0, 1) * 255).astype('u1')).save(f'{EXP}/{n}_c.png'); print('나눔', n, sz, q.reshape(-1, 3).min(0).round(2), q.reshape(-1, 3).max(0).round(2))
def expo():
    """눈 적응용 밝기 지도(4 m 격자 280 x 250, 1바이트 = 밝기 제곱근 / 1.5). 건물 밑처럼 값이 없는 곳은 빼고 평균한다"""
    a = cv2.resize(np.asarray(Image.open(f'{EXP}/ground_lm.png')), (1120, 1000), interpolation=cv2.INTER_AREA).astype('f4') / 255      # PIL 의 RGBA 축소는 알파(햇빛)가 0 인 곳의 색을 지워 버린다
    E = (a[..., :3] ** 2 * 1.5 + SUN_L * SUN[2] * a[..., 3:]) @ np.array([.2126, .7152, .0722]); w = (E > .05).astype('f4'); G = lambda s: (cv2.GaussianBlur((np.sqrt(E) * w).astype('f4'), (0, 0), s) + .01) / (cv2.GaussianBlur(w, (0, 0), s) + .01)
    q = cv2.resize(.85 * G(3.5) + .15 * G(20), (280, 250), interpolation=cv2.INTER_AREA); np.round(np.clip(q / 1.5, 0, 1) * 255).astype('u1').tofile(f'{EXP}/nav/ex.raw'); print('밝기 지도', *np.round(q[[0, 125, 200], [0, 140, 200]] ** 2, 2))
def unhide(B, S, alt):
    """벽 앞에 붙은 띠, 테두리, 간판이 가려서 까맣게 구워진 조각을 둘레의 빛으로 메운다. 앞에 붙은 것들이 그 자리의 빛을 빌려 쓰기 때문이다"""
    q = B @ np.array([.2126, .7152, .0722], 'f4'); k = np.clip((q - .018) / .035, 0, 1); k = k * k * (3 - 2 * k)
    if k.min() > .99: return B, S
    a = np.dstack([B, S]); w = np.clip((q - .02) / .09, 0, 1); o = np.zeros_like(a); d = np.zeros(q.shape, bool)
    for s in (5, 10, 20, 40):
        g, h = cv2.GaussianBlur(a * w[..., None], (0, 0), s), cv2.GaussianBlur(w, (0, 0), s); t = ~d & (h > .04); o[t] = (g[t] / h[t][:, None]); d |= t
    o[~d] = alt; a = a * k[..., None] + o * (1 - k[..., None]); return a[..., :3], a[..., 3]
def fac():
    s, b, d = [np.load(f'{CACHE}/lm_wall_{n}.npy').astype('f4') for n in ('sky', 'bounce', 'sun')]; H, W = s.shape[:2]; out = pickle.load(open(f'{CACHE}/faclm.pkl', 'rb')); K = W / AW; ind = np.zeros((H, W, 3), 'f4'); sun = np.zeros((H, W), 'f4'); m = np.zeros((H, W), bool); q = s + np.clip(b, 0, .5); nh = 0
    for w in out['walls']:
        x, y, R, z0, FH, nf = w[1:7]; c = w[7] if len(w) > 7 else CELL; n = np.array([*R[0][2], 0]); nl = float(n @ SUN); x0, y0, x1, y1 = [int(round(v * K)) for v in (x, y, x + len(R) * c, y + nf * c)]; B = q[y0:y1, x0:x1]; C_ = np.clip(d[y0:y1, x0:x1, 0] / (SUN_L[0] * nl), 0, 1) if nl > .02 else np.zeros(B.shape[:2], 'f4'); B = cv2.medianBlur(B, 3) if min(B.shape[:2]) > 3 else B; B0 = B; B, C_ = unhide(B, C_, (.17, .19, .23, 0)); nh += int((np.abs(B - B0).max(2) > .02).sum()); ind[y0:y1, x0:x1] = cv2.GaussianBlur(B, (0, 0), .9 * max(1, K)) if min(B.shape[:2]) > 3 else B; m[y0:y1, x0:x1] = True; sun[y0:y1, x0:x1] = C_
    ra, rb = rd('roof_sky'), rd('roof_sun'); rh, rw = ra.shape[:2]; ri = fill(ra[..., :3] + bounce('roof', (rw, rh)), ra[..., 3] > .9); rs = rb[..., 0] / (SUN_L[0] * SUN[2])
    for r in out['roofs']:
        bid, wi, (x, y), o, u, v, L, Wd, z = r[:9]; dn = r[9] if len(r) > 9 else 2.; w, h = int(np.ceil(L * dn)) + 2, int(np.ceil(Wd * dn)) + 2; x0, y0, x1, y1 = [int(round(t * K)) for t in (x, y, x + w, y + h)]; gx, gy = np.meshgrid(((np.arange(x0, x1) + .5) / K - x - 1) / dn, ((np.arange(y0, y1) + .5) / K - y - 1) / dn); P = np.asarray(o) + gx[..., None] * u + gy[..., None] * v; cx = (P[..., 0] - X0) / (X1 - X0) * rw - .5; cy = (Y1 - P[..., 1]) / (Y1 - Y0) * rh - .5
        for k in range(3): ind[y0:y1, x0:x1, k] = map_coordinates(ri[..., k], [cy, cx], order=1, mode='nearest')
        sun[y0:y1, x0:x1] = map_coordinates(rs, [cy, cx], order=1, mode='nearest'); m[y0:y1, x0:x1] = True
    ind = fill(ind, m, (1.5, 3)); sun = fill(sun[..., None], m, (1.5, 3))[..., 0]; Image.fromarray((enc(ind, sun)[:, :] * 255 + .5).astype('u1')).save(f'{EXP}/fac_lm.png'); split('fac'); print('가려진 벽 조각 메움', nh); print('fac', W, H, 'sun', sun[m].mean().round(3), 'ind', ind[m].mean(0).round(3))
if __name__ == '__main__': [globals()[a]() for a in sys.argv[1:]]
