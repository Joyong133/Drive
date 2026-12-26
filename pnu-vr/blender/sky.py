"""HDRI -> 하늘 텍스처(sqrt, 0..4), 반사용 팔면체 환경맵, 베이크용 해 제거 HDRI."""
from common import *
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
import cv2, phtex
from PIL import Image
SUN_AZ, SUN_EL = 138.0, 46.0                      # 남동쪽 오전 해
_a, _e = np.radians(SUN_AZ), np.radians(SUN_EL)
SUN = np.array([np.sin(_a) * np.cos(_e), np.cos(_a) * np.cos(_e), np.sin(_e)])   # Blender 좌표(동,북,위)
SKY_L, SUN_L = .46, 2.05                          # 수평면 하늘빛 E/pi, 해 E/pi
SUN_COL = np.array([1.0, .93, .82]); RANGE = 4.0
EXP = os.path.join(WORK, 'export'); os.makedirs(EXP, exist_ok=True)
def load_hdr(res='4k', i='kloofendal_48d_partly_cloudy_puresky'):
    f = phtex.files(i); u = f['hdri'][res]['hdr']['url']; p = phtex.dl(u, f'{WORK}/assets/hdri/{i}_{res}.hdr'); return cv2.imread(p, -1)[:, :, ::-1].astype('f4')
def main():
    A = load_hdr(); H, W, _ = A.shape; L = cv2.GaussianBlur(A.mean(2), (0, 0), W / 700); y, x = np.unravel_index(np.argmax(L), L.shape)
    el0 = 90 - (y + .5) / H * 180; A = np.roll(A, int(round(SUN_AZ / 360 * W)) - x, 1)      # 열 = 방위각(북=0, 시계방향)
    az = (np.arange(W) + .5) / W * 2 * np.pi; el = np.pi / 2 - (np.arange(H) + .5) / H * np.pi; AZ, EL = np.meshgrid(az, el)
    D = np.stack([np.sin(AZ) * np.cos(EL), np.cos(AZ) * np.cos(EL), np.sin(EL)], 2)
    e0 = np.radians(el0); s0 = np.array([np.sin(_a) * np.cos(e0), np.cos(_a) * np.cos(e0), np.sin(e0)]); ca = D @ s0
    up = EL > 0; w = np.cos(EL) * np.sin(EL).clip(0) * (np.pi / H) * (2 * np.pi / W)
    med = np.median(A[up].mean(1)); cap = med * 14
    B = A * np.minimum(1, cap / (A.max(2, keepdims=True) + 1e-6))                             # 해 원반 제거
    B = B * np.array([.97, 1.0, 1.0]); g = B.mean(2, keepdims=True); B = (g + (B - g) * .82).clip(0)
    E = (B * w[..., None]).sum((0, 1)) / np.pi; k = SKY_L / E.mean(); B *= k; print('sun el', round(el0, 1), 'sky rgb', (E * k).round(3), 'cap', round(float(cap * k), 2))
    hz = B[int(H * .47):int(H * .495)].mean((0, 1)); print('horizon', hz.round(3))
    gnd = np.array([.17, .165, .13]) * (SKY_L + SUN_L * np.sin(_e) * .8) * .75                # 아래쪽은 캠퍼스 평균 바닥 반사로 대체
    t = np.clip((-EL) / .10, 0, 1)[..., None]; B = np.where(EL[..., None] < 0, hz * (1 - t) + gnd * t, B)
    cv2.imwrite(f'{CACHE}/sky_bake.hdr', np.roll(cv2.resize(B, (1024, 512), interpolation=cv2.INTER_AREA), 256, 1)[:, :, ::-1].astype('f4'))
    V = B.copy(); glow = np.exp(-(np.arccos(np.clip(ca, -1, 1)) / np.radians(1.1)) ** 2)[..., None] * 6 * SUN_COL; V = V + glow
    Image.fromarray((np.sqrt(np.clip(cv2.resize(V, (4096, 2048), interpolation=cv2.INTER_AREA) / RANGE, 0, 1)) * 255 + .5).astype('u1')[:1160]).save(f'{EXP}/sky.png')
    # 반사 환경맵: 팔면체, 밉 = 거칠기
    S = cv2.resize(B, (192, 96), interpolation=cv2.INTER_AREA).reshape(-1, 3); hs = 96; a = (np.arange(192) + .5) / 192 * 2 * np.pi; e = np.pi / 2 - (np.arange(hs) + .5) / hs * np.pi; a, e = np.meshgrid(a, e)
    ds = np.stack([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)], 2).reshape(-1, 3); ws = np.cos(e).reshape(-1); n = 128
    for m in range(6):
        q = n >> m; u, v = np.meshgrid((np.arange(q) + .5) / q * 2 - 1, (np.arange(q) + .5) / q * 2 - 1); z = 1 - np.abs(u) - np.abs(v); f = z < 0
        uu = np.where(f, (1 - np.abs(v)) * np.sign(u), u); vv = np.where(f, (1 - np.abs(u)) * np.sign(v), v); d = np.stack([uu, vv, z], 2).reshape(-1, 3); d /= np.linalg.norm(d, axis=1, keepdims=True)
        r = [0.03, .18, .34, .52, .72, 1.0][m]; p = 2 / r ** 3.4 - 1
        R = np.concatenate([(lambda W_: (W_ @ S) / W_.sum(1, keepdims=True))(np.clip(c @ ds.T, 0, 1) ** p * ws) for c in np.array_split(d, max(1, len(d) // 4096))])
        im = np.sqrt(np.clip(R / RANGE, 0, 1)).reshape(q, q, 3); Image.fromarray((im * 255 + .5).astype('u1')).save(f'{EXP}/env_{m}.png')
    json.dump(dict(sun=[SUN[0], SUN[2], -SUN[1]], sun_l=(SUN_COL * SUN_L).tolist(), horizon=hz.tolist(), range=RANGE, sky=(E * k).tolist()), open(f'{EXP}/light.json', 'w'))
if __name__ == '__main__': main()
