"""작은 보조 텍스처: 이어붙는 노이즈, 팔레트."""
from common import *
from mats import paltable
from PIL import Image
EXP = os.path.join(WORK, 'export')
def fbm(n=256, seed=0, beta=1.7, lo=2):
    r = np.random.RandomState(seed); f = np.fft.fftfreq(n) * n; k = np.hypot(*np.meshgrid(f, f)); k[0, 0] = 1
    a = np.real(np.fft.ifft2(np.fft.fft2(r.randn(n, n)) / np.maximum(k, lo) ** beta)); q = np.argsort(np.argsort(a.ravel())).reshape(n, n) / (n * n - 1.); s = (a - a.mean()) / a.std()
    return np.clip(.5 + s * .19, 0, 1) * .6 + q * .4
Image.fromarray((np.stack([fbm(seed=1), fbm(seed=2, beta=1.4), 0 * fbm()], 2) * 255).astype('u1')).save(f'{EXP}/noise.png')
json.dump([[list(map(float, c)) for c in r] for r in paltable()], open(f'{EXP}/pal.json', 'w'))
# 창 모양 표(햇빛 자국용): 양식별 'win' 칸의 구멍 최대 2개
K = json.load(open(f'{EXP}/kit.json')); S = sorted({x.rsplit('_', 1)[0] for x in K}); W = [(K[f'{s}_win']['holes'] + [[0, 0, 0, 0]] * 2)[:2] for s in S]
f = lambda h: 'vec4(' + ', '.join(f'{v:.2f}' for v in h) + ')'
open(f'{PROJ}/godot/shaders/winhole.gdshaderinc', 'w').write(f'// 자동 생성(misc_tex.py): 양식별 창 구멍 x0,x1,z0,z1\nconst vec4 WHOLE[{len(S) * 2}] = {{ ' + ', '.join(f(h) for w in W for h in w) + ' };\n')
