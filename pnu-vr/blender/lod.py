"""먼 거리용 단순 메시(LOD). export/**.bin 의 삼각형 목록만 줄여서 같은 파일에 덧붙인다(정점은 그대로 함께 쓴다).
엔진은 key / (거리 x 화각) 이 1픽셀보다 작아지면 그 단계를 고른다. key 는 눈에 띄는 오차(m)로 보면 된다.
사용: lod.py [무리...]   무리 = ground porch prop room oprop fac town"""
from common import *
import sys, glob, struct, ctypes
from multiprocessing import Pool
LIB = os.environ.get('MESHOPT', '/home/user/work/lib/libmeshopt.so')          # tools/build_meshopt.sh 가 고도 소스에 든 것을 빌드한다
F_ = ctypes.CDLL(LIB).meshopt_simplifyWithAttributes; _z, _p = ctypes.c_size_t, ctypes.c_void_p; F_.argtypes = [_p, _p, _z, _p, _z, _z, _p, _z, _p, _z, _p, _z, ctypes.c_float, ctypes.c_uint, _p]; F_.restype = _z
LOCK, ABS, PRUNE, PERM = 1, 4, 8, 32
def simplify(I, P, at, prot, target, err, opt):
    D = np.zeros(len(I), np.uint32); W = np.ones(at.shape[1], 'f4'); q = lambda a: a.ctypes.data; n = F_(q(D), q(I), len(I), q(P), len(P), 12, q(at), at.shape[1] * 4, q(W), at.shape[1], q(prot), target, err, opt, None); return D[:n].reshape(-1, 3).astype('<i4')
E = f'{WORK}/export'
# 무리: (파일, [(허용 오차 m, 단계 열쇠 m, 목표 비율)], 법선 가중치, 색 섞임 가중치, 빛 가중치)
SET = dict(ground=('ground/g_*', [(.05, .10, .12), (.16, .30, .05)], .04, .25, 0.), porch=('ground/[pb]_*', [(.03, .06, .15), (.12, .22, .05)], .03, 0., 0.), prop=('int/p_*', [(.012, .016, .15), (.035, .05, .05)], .010, 0., .02), room=('int/m_*', [(.015, .022, .15), (.045, .07, .05)], .012, 0., .02),
           oprop=('oprop/*', [(.02, .035, .15), (.06, .11, .05)], .015, 0., 0.), fac=('fac/s_*', [(.05, .09, .15), (.15, .28, .05)], .04, 0., .03), town=('fac/t*', [(.08, .15, .15), (.25, .45, .05)], .05, 0., .03))
def read(f):
    b = open(f, 'rb').read(); n = int.from_bytes(b[:4], 'little'); h = json.loads(b[4:4 + n].decode()); o = 4 + n; w = dict(pos=3, nrm=3, uv=2, uv2=2, col=4, cus=4); A = {}
    for k, (p, l) in h['arrays'].items(): A[k] = np.frombuffer(b, '<i4' if k in ('idx', 'lod0', 'lod1') else '<f4', count=l // 4, offset=o + p).reshape(-1, w.get(k, 3))
    return A, h['meta']
def write(f, A, meta):
    h = {}; o = 0; B = []
    for k, a in A.items(): b = a.tobytes(); h[k] = [o, len(b)]; o += len(b); B.append(b)
    j = json.dumps(dict(arrays=h, meta=meta)).encode(); j += b' ' * (-len(j) % 4); open(f + '.t', 'wb').write(struct.pack('<I', len(j)) + j + b''.join(B)); os.replace(f + '.t', f)
def one(a):
    f, sp = a; A, meta = read(f); A = {k: v for k, v in A.items() if k[:3] != 'lod'}; meta.pop('lods', None); n0 = len(A['idx']); r = [n0]
    if meta.get('surfaces') or n0 < 40: write(f, A, meta) if meta.get('surfaces') is None else None; return f, r
    _, lv, wn, wb, wl = sp; I = A['idx'].astype(np.uint32).ravel(); P = np.ascontiguousarray(A['pos'], 'f4'); at = [A['nrm'] * wn]
    if wb: at.append(A['col'][:, 2:3] * wb)
    if wl and 'uv2' in A: at.append(A['uv2'] * wl)
    if 'uv' in A: at.append(A['uv'] * .05)
    at = np.ascontiguousarray(np.concatenate(at, 1), 'f4'); keys = []; last = n0
    _, g = np.unique(np.round(P * 2000).astype(np.int64), axis=0, return_inverse=True); g = g.ravel(); c = np.round(A['col'] * 255).astype(int); c = c[:, 0] + 256 * c[:, 1] * 1 + 65536 * c[:, 3]; o = np.lexsort((c, g)); d = (g[o][1:] == g[o][:-1]) & (c[o][1:] != c[o][:-1]); bad = np.zeros(g.max() + 1, bool); bad[g[o][1:][d]] = True; prot = (bad[g] * 2).astype(np.uint8)          # 재질이 갈리는 자리는 지킨다
    for i, (er, key, ratio) in enumerate(lv):
        D = simplify(I, P, at, prot, int(n0 * ratio) * 3, er, LOCK * int(sp[0].startswith('ground/g_')) | ABS | PRUNE | PERM); n = len(D)
        if n < last * .8: A[f'lod{len(keys)}'] = D; keys.append(key); last = n; r.append(last)
        else: r.append(last)
    if keys: meta['lods'] = keys
    write(f, A, meta); return f, r
def run(names):
    J = [(f, SET[n]) for n in names for f in sorted(glob.glob(f'{E}/{SET[n][0]}.bin'))]
    with Pool(4) as p: R = p.map(one, J, chunksize=4)
    for n in names: q = [r for (f, s), (_, r) in zip(J, R) if s is SET[n]]; print(n, len(q), [sum(x[min(i, len(x) - 1)] for x in q) for i in range(3)])
if __name__ == '__main__': run(sys.argv[1:] or list(SET))
