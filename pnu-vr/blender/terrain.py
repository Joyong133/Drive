"""실측 30 m DEM + 도로/계단/운동장 제약 -> 2 m 격자 캠퍼스 지형."""
from common import *
import rasterio, scipy.sparse as sp, scipy.sparse.linalg as spl
from rasterio.windows import from_bounds
from scipy.ndimage import map_coordinates, gaussian_filter, distance_transform_edt
from rasterio.features import rasterize
from rasterio.transform import from_origin
STEP = 2.0
NX = int((X1 - X0) / STEP) + 1; NY = int((Y1 - Y0) / STEP) + 1
xs = X0 + np.arange(NX) * STEP; ys = Y0 + np.arange(NY) * STEP     # z[j,i] ~ (ys[j], xs[i])

def dem_sampler():
    r = rasterio.open(f'{DATA}/dem.tif')
    w = from_bounds(128.98, 35.14, 129.18, 35.33, r.transform).round_offsets().round_lengths()
    a = r.read(1, window=w).astype(float); t = r.window_transform(w)
    def f(x, y, order=1, arr=None):
        lon, lat = xy2ll(np.asarray(x, float), np.asarray(y, float))
        c = (np.asarray(lon) - t.c) / t.a - .5; q = (np.asarray(lat) - t.f) / t.e - .5
        return map_coordinates(a if arr is None else arr, [q, c], order=order, mode='nearest')
    return f, a, t

def raster(geoms, step=STEP, touched=False):
    g = [x for x in geoms if x is not None and not x.is_empty]
    if not g: return np.zeros((NY, NX), bool)
    tr = from_origin(X0 - step / 2, Y1 + step / 2, step, step)
    m = rasterize([(x, 1) for x in g], out_shape=(NY, NX), transform=tr, all_touched=touched)
    return m[::-1].astype(bool)

def smooth_envelope():
    """건물·나무로 부푼 DSM 에서 아래쪽 포락면을 뽑는다 (10 m 격자)."""
    f, a, t = dem_sampler(); s = 10.0
    gx = np.arange(X0 - 400, X1 + 401, s); gy = np.arange(Y0 - 400, Y1 + 401, s); X, Y = np.meshgrid(gx, gy)
    d = f(X, Y, 1); ny, nx = d.shape
    bl = [g for g, p in load('building') if g.intersects(box(gx[0], gy[0], gx[-1], gy[-1]))]
    tr = from_origin(gx[0] - 1, gy[-1] + 1, 2, 2); H, W = int((gy[-1] - gy[0]) / 2) + 1, int((gx[-1] - gx[0]) / 2) + 1
    cov = rasterize([(g, 1) for g in bl], out_shape=(H, W), transform=tr)[::-1].astype(float)
    cov = gaussian_filter(cov, 8)[::5, ::5][:ny, :nx]
    n = nx * ny; idx = np.arange(n).reshape(ny, nx)
    def d2(axis):
        if axis == 1: a_, b, c = idx[:, :-2].ravel(), idx[:, 1:-1].ravel(), idx[:, 2:].ravel()
        else: a_, b, c = idx[:-2].ravel(), idx[1:-1].ravel(), idx[2:].ravel()
        m = len(a_); r = np.arange(m)
        return sp.csr_matrix((np.r_[np.ones(m), -2 * np.ones(m), np.ones(m)], (np.r_[r, r, r], np.r_[a_, b, c])), shape=(m, n))
    L = d2(1).T @ d2(1) + d2(0).T @ d2(0)
    z = d.copy()
    for it in range(12):
        w = np.where(d > z, 0.12, 1.0) * np.where(cov > .15, .35, 1.0)
        z = spl.spsolve((sp.diags(w.ravel()) + 18.0 * L).tocsc(), (w * d).ravel()).reshape(ny, nx)
    return gx, gy, z

def road_width(p):
    c, s = p.get('class'), p.get('subclass')
    if c == 'service': return {'parking_aisle': 5.0, 'driveway': 4.5, 'alley': 4.5}.get(s, 6.4)
    if c in ('footway',): return {'sidewalk': 2.4, 'crosswalk': 3.6}.get(s, 2.8)
    return {'pedestrian': 5.0, 'path': 1.8, 'track': 2.8, 'steps': 4.0, 'residential': 6.5, 'living_street': 6.0, 'unclassified': 7.0,
            'tertiary': 9.5, 'secondary': 13.0, 'primary': 20.0, 'trunk': 26.0, 'cycleway': 2.0}.get(c, 5.0)

def usable(p):
    f = flags(p)
    if p.get('subtype') != 'road' or 'is_under_construction' in f: return False
    if name(p) == '금샘로': return False
    return True

def under(g, p):
    """땅 밑으로 지나가는 구간인가(건물 1층을 뚫고 지나가는 필로티 통로는 땅 위로 친다)"""
    global _B
    if 'is_tunnel' not in flags(p): return False
    if _B is None: _B = unary_union([b for b, _ in load('building')])
    return _B.intersection(g).length < .4 * g.length
_B = None
def main():
    gx, gy, zl = smooth_envelope()
    X, Y = np.meshgrid(xs, ys)
    zlow = map_coordinates(zl, [(Y - gy[0]) / 10, (X - gx[0]) / 10], order=3, mode='nearest')
    Gy, Gx = np.gradient(gaussian_filter(zlow, 4), STEP)
    tx = Gx.copy(); ty = Gy.copy(); wg = np.full((NY, NX), .25); wd = np.full((NY, NX), 2e-4)
    segs = [(g, p) for g, p in load('segment') if usable(p) and g.intersects(box(X0, Y0, X1, Y1))]
    bl = [g for g, p in load('building')]
    inb = raster(bl); wg[inb] = .12
    green = raster([g for g, p in load('land') if p.get('class') in ('forest', 'scrub') and g.area < 1e6] + [g for g, p in load('land_use') if p.get('class') in ('garden', 'grass', 'meadow')])
    wg[green & ~inb] = .06
    # 운동장·주차장·광장: 수평에 가깝게
    pads = []
    for g, p in load('land_use'):
        if p.get('class') in ('pitch', 'stadium', 'pedestrian', 'playground') and g.intersects(box(X0, Y0, X1, Y1)): pads.append((g.buffer(3), .0, 12.))
    nk = [g for g, p in load('land_use') if name(p) == '넉넉한터']
    for g, p in load('infrastructure'):
        if p.get('class') == 'parking' and g.intersects(box(X0, Y0, X1, Y1)): pads.append((g.buffer(1), .35, 5.))
    def along(geom, width, slope_scale, w, fixed=None):
        """선형 요소: 진행방향 경사만 남기고 가로 경사는 0"""
        for ln in lines(geom):
            L = ln.length
            if L < .5: continue
            m = raster([ln.buffer(width / 2 + 1.0, cap_style=2)], touched=True)
            jj, ii = np.nonzero(m)
            if len(jj) == 0: continue
            pt = shapely.points(xs[ii], ys[jj]); s = shapely.line_locate_point(ln, pt)
            a = shapely.line_interpolate_point(ln, np.clip(s - 3, 0, L)); b = shapely.line_interpolate_point(ln, np.clip(s + 3, 0, L))
            ax, ay, bx, by = shapely.get_x(a), shapely.get_y(a), shapely.get_x(b), shapely.get_y(b)
            dx, dy = bx - ax, by - ay; n = np.hypot(dx, dy) + 1e-9; dx /= n; dy /= n
            cx = shapely.get_x(shapely.line_interpolate_point(ln, s)); cy = shapely.get_y(shapely.line_interpolate_point(ln, s))
            gi = np.clip(((cx - X0) / STEP).round().astype(int), 0, NX - 1); gj = np.clip(((cy - Y0) / STEP).round().astype(int), 0, NY - 1)
            sl = Gx[gj, gi] * dx + Gy[gj, gi] * dy
            sl = np.clip(sl * slope_scale, -.17, .17) if fixed is None else fixed * np.ones_like(dx)
            tx[jj, ii] = sl * dx; ty[jj, ii] = sl * dy; wg[jj, ii] = w
    order = {'path': 0, 'footway': 1, 'pedestrian': 2}
    segs.sort(key=lambda q: order.get(q[1]['class'], 3))
    for g, p in segs:
        f = flags(p)
        if p['class'] == 'steps' or 'is_bridge' in f or under(g, p): continue
        along(g, road_width(p), 1.0, {'path': .6, 'footway': 3., 'pedestrian': 5.}.get(p['class'], 10.))
    for g, s, w in pads:
        m = raster([g]); tx[m] = Gx[m] * s; ty[m] = Gy[m] * s; wg[m] = w
    steps = []
    for g, p in segs:
        if p['class'] != 'steps' or not g.within(box(X0, Y0, X1, Y1)): continue
        for ln in lines(g):
            c = np.array(ln.coords); i0, i1 = c[0], c[-1]
            def zz(q, k): return map_coordinates(gaussian_filter(zlow, 3), [[(q[1] - Y0) / STEP], [(q[0] - X0) / STEP]], order=1)[0]
            up = np.sign(zz(i1, 0) - zz(i0, 0)) or 1.0
            along(ln, 4.0, 1.0, 8., fixed=up * .46); steps.append(ln)
    # 하천 골짜기
    val = np.zeros((NY, NX))
    st = [g for g, p in load('water') if p.get('class') == 'stream']
    if st:
        m = raster(st); d = distance_transform_edt(m) * STEP; val = np.clip(d / 6., 0, 1) * 3.6
    zt = zlow - val
    vy, vx = np.gradient(val, STEP); free = wg < 1.0; tx[free] -= vx[free]; ty[free] -= vy[free]
    # 풀이: min sum wg |grad z - t|^2 + wd (z - zt)^2
    n = NX * NY; idx = np.arange(n).reshape(NY, NX)
    def edge(a, b, w, g):
        m = len(a); r = np.arange(m); sw = np.sqrt(w)
        return sp.csr_matrix((np.r_[-sw, sw], (np.r_[r, r], np.r_[a, b])), shape=(m, n)), sw * g * STEP
    A1, b1 = edge(idx[:, :-1].ravel(), idx[:, 1:].ravel(), np.maximum(wg[:, :-1], wg[:, 1:]).ravel() * .5 + np.minimum(wg[:, :-1], wg[:, 1:]).ravel() * .5, (np.where(wg[:, :-1] > wg[:, 1:], tx[:, :-1], tx[:, 1:])).ravel())
    A2, b2 = edge(idx[:-1].ravel(), idx[1:].ravel(), np.maximum(wg[:-1], wg[1:]).ravel() * .5 + np.minimum(wg[:-1], wg[1:]).ravel() * .5, (np.where(wg[:-1] > wg[1:], ty[:-1], ty[1:])).ravel())
    bd = np.zeros((NY, NX), bool); bd[:2] = bd[-2:] = True; bd[:, :2] = bd[:, -2:] = True; wd[bd] = 5.
    M = A1.T @ A1 + A2.T @ A2 + sp.diags(wd.ravel()); r = A1.T @ b1 + A2.T @ b2 + (wd * zt).ravel()
    z = spl.spsolve(M.tocsc(), r).reshape(NY, NX)
    np.savez_compressed(f'{CACHE}/terrain.npz', z=z.astype('f4'), zlow=zlow.astype('f4'), xs=xs, ys=ys, step=STEP, gx=gx, gy=gy, zl=zl.astype('f4'))
    return z, zlow
_T = None
def height(x, y, lay=None):
    """지형 높이. 넉넉한터와 정문 진입로는 plaza.py, 정원과 상징물 둘레는 landmark.py 가 다듬은 높이(lay = 옹벽 아래 진입로 쪽 값을 쓸 점)"""
    import plaza, landmark; return landmark.fix(x, y, plaza.fix(x, y, base(x, y), lay))
def channel(f, deep=.75):
    """비탈을 따라 길게 난 물길: (높은 쪽에서 낮은 쪽으로 가는 가운데 선, 반폭, 바닥 높이 함수). 평평하거나 둥근 못이면 None"""
    from scipy.ndimage import gaussian_filter1d
    r = np.array(f.minimum_rotated_rectangle.exterior.coords)[:4]; e = np.array([r[1] - r[0], r[2] - r[1]]); n = np.hypot(*e.T); i = int(n.argmax()); h = height(*np.array(f.exterior.coords).T)
    if n[i] < 4 * n[1 - i] or np.ptp(h) < 1.5: return None
    d = e[i] / n[i]; p = np.array([-d[1], d[0]]); o = r.mean(0); w = n[1 - i] / 2 + 1; s = np.arange(-n[i] / 2, n[i] / 2 + .25, .5); m = np.zeros(len(s)); z = np.full(len(s), np.nan); hw = 0.
    for j, v in enumerate(s):
        g = f.intersection(LineString([o + d * v - p * w, o + d * v + p * w]))
        if g.is_empty or g.length < .4: continue
        q = [np.array(c) for u in (getattr(g, 'geoms', None) or [g]) if u.geom_type == 'LineString' for c in u.coords]; t = [(c - o) @ p for c in q]; m[j] = (min(t) + max(t)) / 2; hw = max(hw, (max(t) - min(t)) / 2); z[j] = min(height(*c) for c in (o + d * v + p * min(t), o + d * v + p * max(t)))
    k = ~np.isnan(z); m, z = np.interp(s, s[k], m[k]), np.interp(s, s[k], z[k]); z = np.minimum(gaussian_filter1d(z, 6, mode='nearest') - deep, z - .35); m = gaussian_filter1d(m, 3, mode='nearest'); C = o + d * s[:, None] + p * m[:, None]
    return LineString(C if z[0] > z[-1] else C[::-1]), hw, lambda x, y: np.interp((np.asarray(x) - o[0]) * d[0] + (np.asarray(y) - o[1]) * d[1], s, z)
def base(x, y):
    """실측 지형 (쌍선형)"""
    global _T
    if _T is None: d = np.load(f'{CACHE}/terrain.npz'); _T = (d['z'].astype(float),)
    x = np.asarray(x, float); y = np.asarray(y, float)
    return map_coordinates(_T[0], [np.atleast_1d((y - Y0) / STEP), np.atleast_1d((x - X0) / STEP)], order=1, mode='nearest').reshape(np.shape(x))
if __name__ == '__main__':
    import time; t = time.time(); z, zl = main(); print('solve', round(time.time() - t, 1), 's', z.min().round(1), z.max().round(1), 'diff', np.abs(z - zl).max().round(1), np.abs(z - zl).mean().round(2))
    for nm, x, y in [('정문', 440, -215), ('넉넉한터', 240, -170), ('인문관', 150, -140), ('본관앞', 300, -60), ('새벽벌', 170, 235), ('대운동장', -410, 150), ('학생회관', -280, 190), ('웅비관', -230, 400), ('경암체육관', -430, -20), ('건설관', 40, -250), ('통합기계관', 120, -330)]:
        print(nm, round(float(height(x, y)), 1), end=' | ')
