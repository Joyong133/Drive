"""원본 CC0 텍스처 -> 보정된 알베도(감마2) / 노멀XY+거칠기 PNG 레이어."""
from common import *
import mats, phtex, sys, cv2, concurrent.futures as cf
from PIL import Image
from scipy.ndimage import gaussian_filter
TEX = os.path.join(WORK, 'tex'); os.makedirs(TEX, exist_ok=True)
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def rd(p, n, mode='RGB'): return np.asarray(Image.open(p).convert(mode).resize((n, n), Image.LANCZOS), 'f4') / 255
def tnoise(n, f, seed):                       # 타일링 노이즈
    r = np.random.RandomState(seed).rand(n, n).astype('f4'); g = gaussian_filter(r, n / f, mode='wrap'); return (g - g.min()) / (np.ptp(g) + 1e-9)
def nrm_from_h(h, s):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s
    n = np.stack([-dx, dy, np.ones_like(h)], 2); return n / np.linalg.norm(n, axis=2, keepdims=True)
def proc(name, n):
    if name == '@office_ceiling':
        y, x = np.mgrid[0:n, 0:n] / n; u = (x * 2) % 1; v = (y * 2) % 1; d = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) * .6   # 60 cm 타일
        bar = d < .012; edge = (d >= .012) & (d < .02); rs = np.random.RandomState(4); pit = np.ones((n, n), 'f4')
        k = rs.rand(n, n) > .9955; p = gaussian_filter(k.astype('f4'), n / 1500, mode='wrap'); p = p / p.max()
        fis = tnoise(n, 260, 7); fi = np.clip((fis - .72) * 8, 0, 1) * (tnoise(n, 70, 8) > .5); h = 1 - .8 * np.clip(p * 1.6, 0, 1) - .6 * fi; h[bar] = 1.2; h[edge] = .3
        a = (.93 - .42 * np.clip(p * 1.5, 0, 1) - .3 * fi + (fis - .5) * .03); a[bar] = 1.0; a[edge] = .72
        return np.repeat(a[..., None], 3, 2), nrm_from_h(gaussian_filter(h, .6, mode='wrap'), .8), np.where(bar, .4, .95).astype('f4')
    if name == '@alupanel':                                        # 금속 복합 패널: 두 칸 x 두 줄, 짙은 줄눈, 판마다 살짝 다른 기울기와 밝기
        y, x = np.mgrid[0:n, 0:n] / n; u = (x * 2) % 1; v = (y * 2) % 1; d = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)); i = (y * 2).astype(int) * 2 + (x * 2).astype(int); rs = np.random.RandomState(11); g = rs.uniform(-1, 1, (4, 3)); j = d < .0065; e = np.clip((d - .0065) / .008, 0, 1)
        a = .94 + .035 * g[i, 0] + (tnoise(n, 5, 2) - .5) * .05 - .05 * (1 - e); a[j] = .13; N = nrm_from_h(gaussian_filter(np.where(j, 0., 1.), 1.2, mode='wrap'), .8); N[..., 0] += .012 * g[i, 1] + (tnoise(n, 3, 5) - .5) * .02; N[..., 1] += .012 * g[i, 2] + (tnoise(n, 3, 6) - .5) * .02; N /= np.linalg.norm(N, axis=2, keepdims=True)
        return np.repeat(a[..., None], 3, 2), N, np.where(j, .9, .3 + .1 * tnoise(n, 6, 8)).astype('f4')
    if name == '@grassblock':                                      # 잔디블록: 40 cm 콘크리트 격자, 둥근 네모 구멍마다 풀
        y, x = np.mgrid[0:n, 0:n] / n; k = 6; u, v = (x * k) % 1 - .5, (y * k) % 1 - .5; i = (y * k).astype(int) * k + (x * k).astype(int); r = np.random.RandomState(21).uniform(-1, 1, k * k)[i]; q = (np.abs(u) ** 4 + np.abs(v) ** 4) ** .25; g = np.clip((.335 + .03 * (tnoise(n, 90, 3) - .5) * 2 - q) / .035, 0, 1); j = np.maximum(np.abs(u), np.abs(v)) > .487; f = tnoise(n, 240, 1); f2 = tnoise(n, 14, 2)
        con = np.stack([.52 + 0 * f, .51 + 0 * f, .48 + 0 * f], 2) * (1 + .10 * r + .22 * (tnoise(n, 60, 4) - .5) + .12 * (f - .5))[..., None]; con[j] *= .45; gr = np.stack([.070 + .05 * f2, .125 + .03 * f2, .035 + .01 * f2], 2) * (.35 + 1.3 * f)[..., None]
        A = con * (1 - g[..., None]) + gr * g[..., None]; h = np.where(j, .35, 1.) * (1 - g) + g * (.25 + .6 * f); return A, nrm_from_h(gaussian_filter(h, .8, mode='wrap'), 1.1), np.where(g > .5, .95, .8).astype('f4')
    if name == '@cork':
        a = tnoise(n, 160, 1) * .5 + tnoise(n, 420, 2) * .5; b = np.clip((tnoise(n, 300, 3) - .55) * 5, 0, 1); c = np.stack([.95 - .3 * b, .8 - .35 * b, .6 - .32 * b], 2) * (.65 + .6 * a[..., None])
        return c, nrm_from_h(a, 2.), np.full((n, n), .95, 'f4')
def layer(st, i, n, src_res='2k'):
    nm, src, size, o = mats.SETS[st][i]; fa, fn = f'{TEX}/{st}_{i:02d}_a.png', f'{TEX}/{st}_{i:02d}_n.png'
    if src.startswith('@'): A, N, R = proc(src, n)
    else:
        f = phtex.tex(src, src_res, ('Diffuse', 'nor_gl', 'Rough', 'AO'))
        A = lin(rd(f['Diffuse'], n)); N = rd(f['nor_gl'], n) * 2 - 1; N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-6
        R = rd(f['Rough'], n, 'L') if 'Rough' in f else np.full((n, n), .8, 'f4'); ao = rd(f['AO'], n, 'L') if 'AO' in f else None
        # 큰 얼룩을 눌러 반복 무늬를 줄임
        L = A.mean(2); lo = gaussian_filter(L, n / 7, mode='wrap'); A = A * ((L.mean() / (lo + 1e-4)) ** .7)[..., None]
        if ao is not None: A = A * (.45 + .55 * ao[..., None])
        if 'floor' in o: L = A.mean(2); lo = gaussian_filter(L, n / 24, mode='wrap'); k = np.maximum(1, o['floor'] * lo / (L + 1e-4)); A = A * k[..., None]; w = np.clip((gaussian_filter(k, 2, mode='wrap') - 1) * 4, 0, 1)[..., None]; N = N * (1 - w) + np.array([0, 0, 1.]) * w     # 반복되는 금 지우기
    m = A.reshape(-1, 3).mean(0); g = A.mean(2, keepdims=True)
    A = g + (A - g) * o.get('sat', 1.); q = A.reshape(-1, 3).mean(0) + 1e-5; t = np.array(o.get('tint', m)); A = t * (A / q * o.get('con', 1.) + 1 - o.get('con', 1.)); A = A * (t / (np.clip(A, 0, 1).reshape(-1, 3).mean(0) + 1e-5))
    A = np.clip(A, .0015, .98); lo, hi = o.get('rough', (.5, .9)); a, b = np.percentile(R, [3, 97]); R = lo + (hi - lo) * np.clip((R - a) / (b - a + 1e-4), 0, 1) if b - a > .01 else np.full((n, n), (lo + hi) / 2, 'f4')
    if o.get('slim') == 'flat': A[:] = A.reshape(-1, 3).mean(0); N[:] = (0, 0, 1); R[:] = R.mean()                       # 아무 데도 안 쓰는 층: 번호만 남기고 용량을 없앤다
    if o.get('slim') == 'tile': A, N, R = [np.tile(cv2.resize(v, (n // 2, n // 2), interpolation=cv2.INTER_AREA), (2, 2) + (1,) * (v.ndim - 2)) for v in (A, N.astype('f4'), R)]          # 거의 민무늬인 층: 반 크기를 네 번 이어 붙여 잘 눌리게
    Image.fromarray((np.sqrt(A) * 255 + .5).astype('u1')).save(fa); Image.fromarray((np.dstack([N[..., 0] * .5 + .5, N[..., 1] * .5 + .5, R]) * 255 + .5).clip(0, 255).astype('u1')).save(fn)
    return nm, A.reshape(-1, 3).mean(0).round(3).tolist()
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1024; J = [(s, i) for s in mats.SETS for i in range(len(mats.SETS[s]))]
    if len(sys.argv) > 2: J = [j for j in J if mats.SETS[j[0]][j[1]][0] in sys.argv[2:]]
    with cf.ProcessPoolExecutor(3) as ex:
        for j, r in zip(J, ex.map(layer, *zip(*J), [n] * len(J))): pass
    print(len(J), 'layers')
