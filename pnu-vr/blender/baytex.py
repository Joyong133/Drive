"""LOD1 용 칸 텍스처: 모듈 정면을 직교 투영으로 래스터화 (알베도 / 노멀XY+거칠기, 거칠기 0 = 유리)."""
from common import *
import kit, mats, concurrent.futures as cf
from PIL import Image
N = 128; TEX = f'{WORK}/tex'
TINT = np.array([(.80, .86, .84), (.52, .74, .66), (.42, .58, .74), (.50, .41, .33), (.30, .33, .37), (.20, .42, .80), (.22, .62, .50), (.30, .12, .12)])
_L = {}
def lay(i):
    if i not in _L:
        r = lambda k, q=128: np.asarray(Image.open(f'{TEX}/facade_{i:02d}_{k}.png').convert('RGB').resize((q, q), Image.BOX), float) / 255
        _L[i] = (r('a') ** 2, r('n'))
    return _L[i]
def one(a):
    q, sn, kd = a; k = kit.bay(sn, kd); d = k.o.arrays(); P, NR, U, C, I, KU = d['pos'], d['nrm'], d['uv'], d['col'], d['idx'], d['cus']; S = 2; M = N * S
    A = np.zeros((M, M, 3)); NN = np.zeros((M, M, 2)) + .5; R = np.ones((M, M)); Z = np.full((M, M), 9.); pal = np.array(mats.PALETTE)
    X = P[:, 0] / k.bw * M; Y = (1 - P[:, 2] / 3.6) * M
    for t in I:
        n = NR[t].mean(0)
        if n[1] > -.02: continue
        x, y = X[t], Y[t]; x0, x1 = max(0, int(np.floor(x.min()))), min(M, int(np.ceil(x.max())) + 1); y0, y1 = max(0, int(np.floor(y.min()))), min(M, int(np.ceil(y.max())) + 1)
        if x1 <= x0 or y1 <= y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); D = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(D) < 1e-6: continue
        a = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / D; b = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / D; c = 1 - a - b; ok = (a >= -1e-4) & (b >= -1e-4) & (c >= -1e-4)
        dp = a * P[t[0], 1] + b * P[t[1], 1] + c * P[t[2], 1]; z = Z[y0:y1, x0:x1]; ok &= dp < z - 1e-6
        if not ok.any(): continue
        z[ok] = dp[ok]; cl = C[t[0]]; ao = np.clip(1 - np.clip(dp[ok], 0, .4) * 1.1, .5, 1)[:, None]
        if cl[0] > .999:
            ti = int(round(cl[1] * 255)); sp = ti >= 16; A[y0:y1, x0:x1][ok] = TINT[ti % 16] * (.22 if sp else 1.); R[y0:y1, x0:x1][ok] = 0 if not sp else .0; NN[y0:y1, x0:x1][ok] = .5
        else:
            u = a[ok] * U[t[0], 0] + b[ok] * U[t[1], 0] + c[ok] * U[t[2], 0]; v = a[ok] * U[t[0], 1] + b[ok] * U[t[1], 1] + c[ok] * U[t[2], 1]; al, nl = lay(int(round(cl[0] * 255))); h = al.shape[0]; ui = (u * h).astype(int) % h; vi = (-v * h).astype(int) % h
            A[y0:y1, x0:x1][ok] = al[vi, ui] * pal[int(round(cl[3] * 255))] * ao; tn = nl[vi, ui]; NN[y0:y1, x0:x1][ok] = np.clip(np.stack([.5 + n[0] * .5 + (tn[:, 0] - .5), .5 + n[2] * .5 + (tn[:, 1] - .5)], 1), 0, 1); R[y0:y1, x0:x1][ok] = np.clip(tn[:, 2], .25, 1)
    e = Z > 8; A[e] = TINT[4]; R[e] = 0
    ds = lambda a: a.reshape(N, S, N, S, -1).mean((1, 3)); A = ds(A); NN = ds(NN); R = ds(R[..., None])
    Image.fromarray((np.sqrt(np.clip(A, 0, 1)) * 255 + .5).astype('u1')).save(f'{TEX}/bay1_{q:03d}_a.png'); Image.fromarray((np.dstack([NN, R]) * 255 + .5).clip(0, 255).astype('u1')).save(f'{TEX}/bay1_{q:03d}_n.png')
def sheet(i):
    """앱에서 쓰는 묶음: 모듈 넷을 한 장(2x2)에"""
    for k in 'an':
        im = Image.new('RGB', (2 * N, 2 * N), (128, 128, 255) if k == 'n' else (90, 90, 90))
        for j in range(4):
            f = f'{TEX}/bay1_{4 * i + j:03d}_{k}.png'
            if os.path.exists(f): im.paste(Image.open(f), (j % 2 * N, j // 2 * N))
        im.save(f'{TEX}/bay_{i:03d}_{k}.png')
def rooms_tmp():
    """창 너머 방 그림(임시: 단순 방 상자). 방 모듈이 완성되면 실제 렌더로 바뀐다."""
    for i in range(10):
        if os.path.exists(f'{TEX}/room_{i:02d}_a.png'): continue
        y, x = np.mgrid[0:256, 0:256] / 255.; X, Y = x * 2 - 1, 1 - y * 2; s = .42; m = np.maximum(abs(X), abs(Y)); im = np.zeros((256, 256, 3)); r = np.random.RandomState(i); im[:] = (.5, .49, .46); fl = (Y < 0) & (abs(Y) >= abs(X)); im[fl] = (.3, .25, .2); ce = (Y > 0) & (abs(Y) >= abs(X)); im[ce] = (.62, .62, .6)
        ba = m < s; im[ba] = (.42, .41, .38); im *= (.25 + .75 * np.clip((m - .2) / .8, 0, 1))[..., None]; Image.fromarray((np.sqrt(im) * 255).astype('u1')).save(f'{TEX}/room_{i:02d}_a.png')
if __name__ == '__main__':
    J = sorted((v['id'], *k.rsplit('_', 1)) for k, v in json.load(open(f'{WORK}/export/kit.json')).items() if v['id'] >= 0); [os.remove(f'{TEX}/{f}') for f in os.listdir(TEX) if f.startswith(('bay_', 'bay1_'))]          # 쓰인 모듈만
    with cf.ProcessPoolExecutor(4) as ex: list(ex.map(one, J, chunksize=4)); list(ex.map(sheet, range((len(J) + 3) // 4)))
    rooms_tmp(); print(len(J), 'bay textures', (len(J) + 3) // 4, 'sheets')
