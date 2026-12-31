"""Environment props: sculpted form + baked vertex AO/tint, tiled PBR textures by box projection."""
import numpy as np, sdf
from sculpt import *
class Prop(Sculpt):
    def __init__(s, name, seed=1): super().__init__(name, seed); s.bone('root', V(0, 0, 0)); s.tex = {}; s.tile = {}
    def tm(s, name, tex, tint='#808080', tint2=None, tile=2.0, det=(), nf=1.2, mixb=0.0): s.mat(name, tint, tint2 or tint, nf, det=det, mixb=mixb); s.tex[s.midx[name]] = tex; s.tile[s.midx[name]] = tile; return name
    def em(s, name, col, e=3.0): return s.tm(name, f'!{col}:{e}', '#808080')
    def r(s): return 'root'
    def finish(s, out, tris, vox, ao=1.5, minwl=None):
        v, f, N, full = s.mesh(tris, vox, minwl); P, M, B, bs, bl, _, _ = s.F; sh = sdf.vertex_shade(P, M, B, bs, bl, v, N, ao, s.seed); mid = sh[:, 4].astype(int); D = None
        fm = np.array([np.bincount(t).argmax() for t in mid[f]]); fn = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); ax = np.abs(fn).argmax(1); sg = np.sign(np.take_along_axis(fn, ax[:, None], 1)[:, 0]); parts = []; tn = 0
        for tx in dict.fromkeys(s.tex[m] for m in np.unique(fm)):
            sel = np.isin(fm, [m for m in s.tex if s.tex[m] == tx]); F = f[sel]; key = F.reshape(-1)*8+np.repeat(ax[sel]*2+(sg[sel] > 0), 3); u, inv = np.unique(key, return_inverse=True); vi = u//8; a = (u % 8)//2; g = np.where(u % 2, 1.0, -1.0); q = v[vi]; ti = np.array([s.tile[m] for m in mid[vi]])
            U = np.where(a == 0, -q[:, 2]*g, np.where(a == 1, q[:, 0], q[:, 0]*g)); W = np.where(a == 1, q[:, 2]*g, -q[:, 1]); uv = np.c_[U, W]/ti[:, None]; T = np.zeros((len(u), 4)); T[:, 0] = np.where(a == 0, 0, np.where(a == 1, 1, g)); T[:, 2] = np.where(a == 0, -g, 0); n = N[vi]; T[:, :3] -= n*(T[:, :3]*n).sum(1, keepdims=True); T[:, :3] /= np.linalg.norm(T[:, :3], axis=1, keepdims=True)+1e-9; T[:, 3] = 1
            bt = np.zeros((len(u), 3)); bt[:, 1] = np.where(a == 1, 0, -1); bt[:, 2] = np.where(a == 1, g, 0); T[:, 3] = np.where((np.cross(n, T[:, :3])*bt).sum(1) < 0, -1, 1)*-1.0
            c = np.c_[np.clip(sh[vi, :3]*(.30+.70*sh[vi, 3:4])*2.33, 0, 1), sh[vi, 3]]; parts.append((tx, dict(v=q, n=n, uv=uv, t=T, c=c, f=inv.reshape(-1, 3)))); tn += len(F)
        g = GLB(); g.static(s.name, parts); g.write(f'{out}/{s.name}.glb'); print(f'{s.name}: {full}->{tn} tris {len(parts)} mats size {np.round(np.ptp(v, axis=0), 1).tolist()}', flush=True)
