"""나무 배치 -> 인스턴스 버퍼(변환 12 + 흰색 4 + 사용자 4)."""
from common import *
import vis, trees, cv2
from PIL import Image
Z = np.load(f'{CACHE}/plants.npz'); t, P, s, a = Z['t'], Z['p'], Z['s'], Z['a']
if os.path.exists(f'{CACHE}/farplants.npz'): Y = np.load(f'{CACHE}/farplants.npz'); t, P, s, a = [np.concatenate([u, Y[k]]) for u, k in ((t, 't'), (P, 'p'), (s, 's'), (a, 'a'))]      # 경계 바로 밖 나무
n = len(t); J = json.load(open(f'{WORK}/export/tree/tree.json')); H = np.array([J['info'][k]['H'] for k in trees.SN]); W = np.array([J['info'][k]['W'] for k in trees.SN])
Q = P + np.c_[np.zeros((n, 2)), H[t] * s * .72]; S = vis.sun(Q); K = vis.sky(Q); low = np.isin(t, [trees.SN.index('hedge1'), trees.SN.index('shrub1')]); G = np.ones(n)
f = f'{WORK}/export/ground_lm.png'
if os.path.exists(f):
    A = np.asarray(Image.open(f))[..., 3].astype('f4') / 255; A = cv2.GaussianBlur(A, (0, 0), 1.6); h, w = A.shape; G = A[np.clip(((Y1 - P[:, 1]) / (Y1 - Y0) * h).astype(int), 0, h - 1), np.clip(((P[:, 0] - X0) / (X1 - X0) * w).astype(int), 0, w - 1)]
S = np.where(low, G * .9 + .05, S); K = np.where(low, .55 + .4 * G, K * .55 + .45); r = np.random.RandomState(1).rand(n) * .98 + .01; c, d = np.cos(a) * s, np.sin(a) * s; z = 0 * s
# 고도: 열 = (x축, y축, z축, 원점). 블렌더 z 회전 a -> 고도 y 회전 a
R = np.stack([c, z, d, P[:, 0], z, s, z, P[:, 2], -d, z, c, -P[:, 1]], 1); B = np.concatenate([R, np.ones((n, 4)), np.stack([S, K, G, r], 1)], 1).astype('<f4'); B.tofile(f'{WORK}/export/tree/plants.bin'); t.astype('u1').tofile(f'{WORK}/export/tree/plants.typ'); print(n, 'sun', S.mean().round(2), 'sky', K.mean().round(2))
