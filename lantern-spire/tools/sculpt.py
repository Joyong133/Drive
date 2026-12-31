"""Creature / prop builder on top of sdf.py: bones, primitives, materials -> mesh, UVs, baked maps, GLB."""
import numpy as np, os, json, struct, time, math
from PIL import Image
from skimage import measure
import fast_simplification, xatlas
from scipy import ndimage, sparse
import sdf
from sdf import ELL, CONE, BOX, TRI, TORUS, CRYSTAL, SHELL

def srgb2lin(c):
    c = np.asarray(c, np.float64); return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
def lin2srgb(c):
    c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c*12.92, 1.055*c**(1/2.4)-0.055)
def hexc(h):
    h = h.lstrip('#'); h = h if len(h) == 6 else ''.join(c*2 for c in h); return srgb2lin([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
def rot(x=0, y=0, z=0):
    x, y, z = np.radians([x, y, z]); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return (np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]))
def frame_y(d, up=(0, 0, 1)):
    """rotation whose local +y points along d and local +z is near `up`"""
    y = np.asarray(d, float); y = y/np.linalg.norm(y); u = np.asarray(up, float)
    if abs(np.dot(u, y)) > 0.95*np.linalg.norm(u): u = np.array([1.0, 0.1, 0.0])
    x = np.cross(y, u); x /= np.linalg.norm(x); z = np.cross(x, y)
    return np.stack([x, y, z], 1)
def V(*a): return np.array(a, float)
def bez(pts, n):
    pts = [np.asarray(p, float) for p in pts]; out = []
    for t in np.linspace(0, 1, n):
        q = pts
        while len(q) > 1: q = [q[i]*(1-t)+q[i+1]*t for i in range(len(q)-1)]
        out.append(q[0])
    return np.array(out)

class Sculpt:
    def __init__(s, name, seed=1):
        s.name = name; s.seed = seed; s.bones = []; s.bidx = {}; s.prims = []; s.mats = []; s.midx = {}; s.g = 0; s.gk = 0.004
        s.flip = None; s.anims = {}; s.meta = {}; s.soft = []; s.rng = np.random.default_rng(seed)
    # -- skeleton
    def bone(s, name, pos, parent=None):
        s.bidx[name] = len(s.bones); s.bones.append((name, s.bidx[parent] if parent else -1, np.asarray(pos, float))); return name
    def chain(s, prefix, pts, parent):
        n = []
        for i, p in enumerate(pts): parent = s.bone(f'{prefix}{i+1}', p, parent); n.append(parent)
        return n
    def pos(s, b): return s.bones[s.bidx[b]][2]
    # -- materials
    def mat(s, name, col, col2=None, nf=3.0, rough=0.8, metal=0.0, cav=0.7, edge=None, edgea=0.35, emis=None, em_mode=0, em_f=3.0,
            det=(), mixb=0.0, dirt=None):
        m = np.zeros(sdf.NM); m[0:3] = hexc(col); m[3:6] = hexc(col2 or col); m[6] = nf; m[7] = rough; m[8] = metal; m[10] = cav
        m[11:14] = hexc(edge) if edge else np.clip(m[0:3]*1.7+0.03, 0, 1); m[14] = edgea
        if emis is not None: m[15:18] = hexc(emis); m[18] = em_mode; m[19] = em_f
        for i, (t, f, a) in enumerate(det): m[20+3*i:23+3*i] = (t, f, a)
        if dirt: m[29], m[30], m[31] = dirt   # height range, amount, base y
        m[33] = mixb
        s.midx[name] = len(s.mats); s.mats.append(m); return name
    # -- groups
    def grp(s, k=0.004): s.g += 1; s.gk = k; return s
    def _add(s, p, bones, mat, k, op=0, rigid=False):
        if isinstance(bones, str): bones = [bones]
        q = np.zeros(sdf.NP); q[:len(p)] = p
        q[1] = s.bidx[bones[0]] if bones else 0; q[2] = s.g; q[3] = max(k, 1e-4); q[4] = op; q[5] = s.midx[mat] if mat else -1; q[32] = s.gk
        s.prims.append((q, [s.bidx[b] for b in bones], rigid)); return q
    @staticmethod
    def _q(t, c, R):
        q = np.zeros(sdf.NP); q[0] = t; q[6:9] = c; q[14:23] = np.asarray(R).T.reshape(-1); return q
    # -- primitives
    def ell(s, bone, c, r, mat, k=0.05, R=None, op=0, rigid=False):
        q = s._q(ELL, c, np.eye(3) if R is None else R); q[9:12] = r; s._add(q, bone, mat, k, op, rigid)
    def ball(s, bone, c, r, mat, k=0.05, op=0, rigid=False): s.ell(bone, c, (r, r, r), mat, k, None, op, rigid)
    def box(s, bone, c, h, mat, r=0.02, k=0.01, R=None, op=0, rigid=True):
        q = s._q(BOX, c, np.eye(3) if R is None else R); q[9:12] = h; q[12] = r; s._add(q, bone, mat, k, op, rigid)
    def cone(s, bone, a, b, ra, rb, mat, k=0.05, flat=1.0, fax=(1, 0, 0), op=0, rigid=False):
        q = np.zeros(sdf.NP); q[0] = CONE; q[6:9] = a; q[9:12] = b; q[12] = ra; q[13] = rb; q[23] = flat; f = np.asarray(fax, float); q[24:27] = f/np.linalg.norm(f)
        s._add(q, bone, mat, k, op, rigid)
    def tri(s, bone, a, b, c, th, mat, k=0.02, rigid=False):
        q = np.zeros(sdf.NP); q[0] = TRI; q[6:9] = a; q[9:12] = b; q[14:17] = c; q[12] = th; s._add(q, bone, mat, k, 0, rigid)
    def torus(s, bone, c, R0, r, mat, k=0.01, R=None, op=0, rigid=True):
        q = s._q(TORUS, c, np.eye(3) if R is None else R); q[9] = R0; q[10] = r; q[12] = r; s._add(q, bone, mat, k, op, rigid)
    def crystal(s, bone, a, b, r, mat, tip=0.35, k=0.004, ang=None, rigid=True):
        a = np.asarray(a, float); b = np.asarray(b, float); q = s._q(CRYSTAL, a, frame_y(b-a)); q[9] = r; q[10] = np.linalg.norm(b-a); q[12] = tip
        q[13] = s.rng.uniform(0, 6) if ang is None else ang; s._add(q, bone, mat, k, 0, rigid)
    def shell(s, bones, a, b, ra, rb, th, mat, pw=1.0, folds=0, famp=0.0, rag=0.0, arc=4.0, front=(0, 0, 1), k=0.01, op=0, ph=1.0, rigid=False):
        a = np.asarray(a, float); b = np.asarray(b, float); q = s._q(SHELL, a, frame_y(a-b, front)); q[9] = ra; q[10] = np.linalg.norm(b-a); q[11] = rb; q[12] = th; q[13] = ph
        q[27] = pw; q[28] = folds; q[29] = famp; q[30] = rag; q[31] = arc; s._add(q, bones, mat, k, op, rigid)
    # -- composites
    def limb(s, bones, pts, rad, mat, k=0.05, flat=1.0, fax=(1, 0, 0), rigid=False):
        """tapered tube through points; bones: one per segment or a single bone"""
        for i in range(len(pts)-1):
            b = bones if isinstance(bones, str) else bones[min(i, len(bones)-1)]
            s.cone(b, pts[i], pts[i+1], rad[i], rad[i+1], mat, k, flat, fax, 0, rigid)
    def horn(s, bone, pts, r0, r1, mat, n=6, k=0.01, flat=1.0, fax=(1, 0, 0), pw=1.0, rigid=True):
        q = bez(pts, n+1); r = r1+(r0-r1)*(1-np.linspace(0, 1, n+1))**pw
        for i in range(n): s.cone(bone, q[i], q[i+1], r[i], r[i+1], mat, k if i else k, flat, fax, 0, rigid)
    def claw(s, bone, a, d, L, r, mat, curve=0.35, down=(0, -1, 0), flat=1.0, fax=(1, 0, 0)):
        a = np.asarray(a, float); d = np.asarray(d, float); d = d/np.linalg.norm(d)
        s.horn(bone, [a, a+d*L*0.6, a+d*L+np.asarray(down, float)*L*curve], r, r*0.12, mat, 4, 0.006, flat, fax)
    def mirror(s, i0, b0=None):
        """duplicate prims added since index i0 with x -> -x and bone names .L -> .R"""
        for q, bn, rg in list(s.prims[i0:]):
            q2 = q.copy(); q2[6] *= -1; t = int(q[0])
            if t == CONE: q2[9] *= -1; q2[24] *= -1
            elif t == TRI: q2[9] *= -1; q2[14] *= -1
            else:
                R = q[14:23].reshape(3, 3).T.copy(); R[0] *= -1; R[:, 0] *= -1; q2[14:23] = R.T.reshape(-1)
            nb = []
            for b in bn:
                n = s.bones[b][0]; nb.append(s.bidx[n.replace('.L', '.R')])
            q2[1] = nb[0]; q2[2] += 1000; s.prims.append((q2, nb, rg))
    def mirror_bones(s):
        for n, p, c in list(s.bones):
            if '.L' in n and n.replace('.L', '.R') not in s.bidx:
                s.bone(n.replace('.L', '.R'), c*V(-1, 1, 1), s.bones[p][0].replace('.L', '.R') if p >= 0 else None)
    def mark(s): return len(s.prims)

    # -- build -------------------------------------------------------
    def _field(s, vox):
        s.prims.sort(key=lambda e: e[0][2])
        P = np.array([e[0] for e in s.prims]); M = np.array(s.mats)
        # one group's blend parameter must be consistent
        lo = np.full(3, 1e9); hi = -lo
        for q in P:
            if q[4] == 1: continue
            t = int(q[0])
            if t == CONE: a = np.minimum(q[6:9]-q[12], q[9:12]-q[13]); b = np.maximum(q[6:9]+q[12], q[9:12]+q[13])
            elif t == TRI: pp = np.array([q[6:9], q[9:12], q[14:17]]); a = pp.min(0)-q[12]; b = pp.max(0)+q[12]
            else:
                e = {ELL: q[9:12], BOX: q[9:12], TORUS: V(q[9]+q[12], q[12], q[9]+q[12]), CRYSTAL: V(q[9]*1.3, q[10], q[9]*1.3)}.get(t)
                R = q[14:23].reshape(3, 3).T
                if t == SHELL:
                    m = max(q[9], q[11])+q[29]+q[12]; c = q[6:9]-R[:, 1]*q[10]/2; e = V(m, q[10]/2+q[12]*2, m)
                else: c = q[6:9]
                w = np.abs(R) @ e; a = c-w; b = c+w
            lo = np.minimum(lo, a); hi = np.maximum(hi, b)
        lo -= 0.03+vox*4; hi += 0.03+vox*4
        bsz = max(vox*9, (hi-lo).max()/90)
        dims = np.ceil((hi-lo)/bsz).astype(int)
        B = np.array([*lo, bsz, *dims], float)
        keep = sdf.build_blocks(P, B, 0.06).astype(bool)
        cnt = keep.sum(1); bs = np.zeros(len(cnt)+1, np.int64); bs[1:] = np.cumsum(cnt); bl = np.nonzero(keep)[1].astype(np.int64)
        return P, M, B, bs, bl, lo, hi
    def mesh(s, tris, vox, minwl=None):
        minwl = vox*5 if minwl is None else minwl
        P, M, B, bs, bl, lo, hi = s.F = s._field(vox)
        n = np.ceil((hi-lo)/vox).astype(int)+1
        g = sdf.grid_eval(P, M, B, bs, bl, lo, vox, *n, minwl)
        v, f, _, _ = measure.marching_cubes(g, 0.0, spacing=(vox,)*3); v = v+lo; f = f[:, ::-1]
        # drop crumbs
        E = sparse.coo_matrix((np.ones(len(f)*2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(v),)*2)
        nc, lab = sparse.csgraph.connected_components(E, False)
        c = np.bincount(lab[f[:, 0]], minlength=nc); ok = c[lab[f[:, 0]]] >= max(40, len(f)*0.0002); f = f[ok]
        full = len(f)
        if len(f) > tris:
            v = v.astype(np.float32); v2, f2 = fast_simplification.simplify(v, f, target_reduction=1-tris/len(f), agg=4.0)
            for _ in range(5):   # noisy foliage stalls above the target: go again
                if len(f2) <= tris*1.15: break
                v2, f2 = fast_simplification.simplify(v2.astype(np.float32), f2, target_reduction=1-tris/len(f2), agg=7.0)
            v, f = v2.astype(float), f2
        used = np.unique(f); re = -np.ones(len(v), int); re[used] = np.arange(len(used)); v = v[used]; f = re[f]
        # orientation + degenerate removal
        fn = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); a = np.linalg.norm(fn, axis=1); f = f[a > 1e-10]
        if s._vol(v, f) < 0: f = f[:, ::-1]
        N = s._normals(v, f)
        v = sdf.snap(P, M, B, bs, bl, v, N, minwl, vox*1.5)
        N = s._normals(v, f)
        s.vox = vox; s.minwl = minwl; return v, f, N, full
    @staticmethod
    def _vol(v, f): return np.einsum('ij,ij->i', v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum()
    @staticmethod
    def _normals(v, f):
        a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; fn = np.cross(b-a, c-a); fnn = fn/(np.linalg.norm(fn, axis=1, keepdims=True)+1e-12)
        N = np.zeros_like(v)
        for i, (p, q, r) in enumerate(((a, b, c), (b, c, a), (c, a, b))):
            u = q-p; w = r-p; an = np.arccos(np.clip((u*w).sum(1)/(np.linalg.norm(u, axis=1)*np.linalg.norm(w, axis=1)+1e-12), -1, 1))
            np.add.at(N, f[:, i], fnn*an[:, None])
        return N/(np.linalg.norm(N, axis=1, keepdims=True)+1e-12)
    def weights(s, v, f, sigma):
        P = s.F[0]; ents = s.prims; D, U = sdf.prim_dists(P, v.astype(np.float64)); nb = len(s.bones)
        add = np.array([q[4] == 0 for q in P]); D[:, ~add] = 9
        dm = D.min(1, keepdims=True); W = np.zeros((len(v), nb), np.float32); dom = D.argmin(1)
        par = [b[1] for b in s.bones]
        rel = np.zeros((nb, nb), bool)
        for i in range(nb):
            rel[i, i] = True; p = par[i]
            if p >= 0:
                rel[i, p] = rel[p, i] = True
                if par[p] >= 0: rel[i, par[p]] = rel[par[p], i] = True
        for j, (q, bn, rg) in enumerate(ents):
            if q[4] == 1: continue
            w = np.exp(-(D[:, j]-dm[:, 0])/sigma)
            w[~rel[P[dom, 1].astype(int), bn[0]]] = 0
            if len(bn) == 1: W[:, bn[0]] = np.maximum(W[:, bn[0]], w)
            else:
                t = np.clip(U[:, j], 0, 1)*len(bn)-0.5; i0 = np.clip(np.floor(t).astype(int), 0, len(bn)-1); i1 = np.clip(i0+1, 0, len(bn)-1); fr = np.clip(t-i0, 0, 1); fr = fr*fr*(3-2*fr)
                r = np.arange(len(v)); ba = np.array(bn)
                np.maximum.at(W, (r, ba[i0]), w*(1-fr)); np.maximum.at(W, (r, ba[i1]), w*fr)
        W /= W.sum(1, keepdims=True)
        rig = np.array([e[2] for e in ents])[dom]
        E = sparse.coo_matrix((np.ones(len(f)*3), (f[:, [0, 1, 2]].ravel(), f[:, [1, 2, 0]].ravel())), (len(v),)*2).tocsr(); E = ((E+E.T) > 0).astype(np.float32)
        dg = sparse.diags(1/np.maximum(1, np.asarray(E.sum(1)).ravel()))
        for _ in range(3): W2 = 0.5*W+0.5*(dg @ E @ W); W = np.where(rig[:, None], W, W2)
        hard = np.zeros_like(W); hard[np.arange(len(v)), P[dom, 1].astype(int)] = 1; multi = np.array([len(e[1]) > 1 for e in ents])[dom]
        W = np.where((rig & ~multi)[:, None], hard, W)
        idx = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, idx, 1); w /= w.sum(1, keepdims=True)
        return idx.astype(np.uint16), w.astype(np.float32)
    def unwrap(s, v, f, N, size, pad=3):
        at = xatlas.Atlas(); at.add_mesh(v.astype(np.float32), f.astype(np.uint32), N.astype(np.float32))
        co = xatlas.ChartOptions(); co.max_iterations = 2; co.normal_deviation_weight = 1.2; co.max_cost = 3.0
        po = xatlas.PackOptions(); po.resolution = size; po.padding = pad; po.bilinear = True; po.bruteForce = False
        at.generate(co, po); vm, fi, uv = at[0]
        return vm.astype(int), fi.astype(np.int64), uv.astype(np.float64)
    @staticmethod
    def tangents(v, f, N, uv):
        a, b, c = f.T; e1 = v[b]-v[a]; e2 = v[c]-v[a]; d1 = uv[b]-uv[a]; d2 = uv[c]-uv[a]; r = d1[:, 0]*d2[:, 1]-d1[:, 1]*d2[:, 0]; r = np.where(np.abs(r) < 1e-14, 1e-14, r)
        t = (e1*d2[:, 1:2]-e2*d1[:, 1:2])/r[:, None]; bt = (e2*d1[:, 0:1]-e1*d2[:, 0:1])/r[:, None]
        T = np.zeros_like(v); BT = np.zeros_like(v)
        for i in range(3): np.add.at(T, f[:, i], t*np.abs(r)[:, None]); np.add.at(BT, f[:, i], bt*np.abs(r)[:, None])
        T -= N*(T*N).sum(1, keepdims=True); l = np.linalg.norm(T, axis=1, keepdims=True); alt = np.cross(N, V(0.3, 0.9, 0.2)); T = np.where(l > 1e-12, T/np.maximum(l, 1e-12), alt/np.linalg.norm(alt, axis=1, keepdims=True))
        w = np.where((np.cross(N, T)*BT).sum(1) < 0, -1.0, 1.0); return np.c_[T, w]
    def build(s, out, tris=9000, vox=0.012, size=1024, nsize=None, sigma=0.05, ao=1.0, quiet=False):
        t0 = time.time(); v, f, N, full = s.mesh(tris, vox); t1 = time.time()
        J, W = s.weights(v, f, sigma); vm, fi, uv = s.unwrap(v, f, N, size); v = v[vm]; N = N[vm]; J = J[vm]; W = W[vm]
        T = s.tangents(v, fi, N, uv); t2 = time.time()
        P, M, B, bs, bl, _, _ = s.F
        # engine binormal follows glTF: v grows downward
        tri, bc = sdf.raster(uv, fi, size, size)
        T2 = T.copy()
        nm, al, orm, em = sdf.bake(P, M, B, bs, bl, v, N, T2, fi, tri, bc, vox, ao, s.seed)
        mask = tri < 0
        _, ix = ndimage.distance_transform_edt(mask, return_indices=True)
        nm, al, orm, em = (a[ix[0], ix[1]] for a in (nm, al, orm, em))
        os.makedirs(out, exist_ok=True); p = f'{out}/{s.name}'
        nm[..., 1] *= -1  # -> OpenGL (Y+) convention with glTF UVs
        img = lambda a, sz=None: (lambda i: i if sz in (None, size) else i.resize((sz, sz), Image.LANCZOS))(Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8)))
        img(lin2srgb(al)).save(p+'_a.webp', quality=93, method=4); img(nm*.5+.5, nsize).save(p+'_n.webp', quality=95, method=4); img(orm, size//2).save(p+'_r.webp', quality=90, method=4)
        s.has_em = em.max() > 0.004
        if s.has_em: img(lin2srgb(em), size//2).save(p+'_e.webp', quality=92, method=4)
        T[:, 3] *= -1
        s.out = dict(v=v, f=fi, n=N, t=T, uv=uv, j=J, w=W)
        if not quiet: print(f'{s.name}: {full}->{len(fi)} tris, {len(v)} verts, {len(P)} prims, {len(s.bones)} bones | mesh {t1-t0:.1f}s uv {t2-t1:.1f}s bake {time.time()-t2:.1f}s', flush=True)
        return s
    # -- hit capsules from skin weights
    def capsules(s, maxn=14):
        o = s.out; v = o['v']; dom = o['j'][:, 0]; res = []
        for b, (n, p, c) in enumerate(s.bones):
            q = v[dom == b]
            if len(q) < 24: continue
            m = q.mean(0); u, sv, vt = np.linalg.svd(q-m, full_matrices=False); ax = vt[0]; t = (q-m) @ ax; r = np.linalg.norm((q-m)-np.outer(t, ax), axis=1); r = np.percentile(r, 80); a, e = np.percentile(t, [3, 97])
            h = max(0, (e-a)/2-r); mid = m+ax*(a+e)/2
            res.append((r*r*(h+r), n, (mid-ax*h-c), (mid+ax*h-c), r))
        res.sort(key=lambda e: -e[0])
        return [dict(bone=n, a=np.round(a, 3).tolist(), b=np.round(b, 3).tolist(), r=round(float(r), 3)) for _, n, a, b, r in res[:maxn]]
    def save(s, out, fps=30):
        o = s.out; glb = GLB()
        glb.skinned(s.name, o, s.bones, {k: a for k, a in s.anims.items()}, fps); glb.write(f'{out}/{s.name}.glb')
        v = o['v']; md = dict(s.meta); md.update(name=s.name, height=round(float(v[:, 1].max()), 3), lo=np.round(v.min(0), 3).tolist(), hi=np.round(v.max(0), 3).tolist(), emissive=bool(s.has_em), caps=s.capsules())
        json.dump(md, open(f'{out}/{s.name}.json', 'w'), ensure_ascii=False, indent=1)

class GLB:
    def __init__(s): s.b = bytearray(); s.g = dict(asset=dict(version='2.0', generator='lantern-spire'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[])
    def acc(s, a, ty, ct, tgt=None, mm=False):
        while len(s.b) % 4: s.b.append(0)
        a = np.ascontiguousarray(a); bv = dict(buffer=0, byteOffset=len(s.b), byteLength=a.nbytes)
        if tgt: bv['target'] = tgt
        s.b += a.tobytes(); s.g['bufferViews'].append(bv)
        r = dict(bufferView=len(s.g['bufferViews'])-1, componentType=ct, count=len(a), type=ty)
        if mm: r['min'] = np.atleast_1d(a.min(0)).astype(float).tolist(); r['max'] = np.atleast_1d(a.max(0)).astype(float).tolist()
        s.g['accessors'].append(r); return len(s.g['accessors'])-1
    def prim(s, o, matname='m'):
        at = dict(POSITION=s.acc(o['v'].astype(np.float32), 'VEC3', 5126, 34962, True), NORMAL=s.acc(o['n'].astype(np.float32), 'VEC3', 5126, 34962))
        if 't' in o: at['TANGENT'] = s.acc(o['t'].astype(np.float32), 'VEC4', 5126, 34962)
        if 'uv' in o: at['TEXCOORD_0'] = s.acc(o['uv'].astype(np.float32), 'VEC2', 5126, 34962)
        if 'c' in o: at['COLOR_0'] = s.acc(o['c'].astype(np.float32), 'VEC4', 5126, 34962)
        if 'j' in o: at['JOINTS_0'] = s.acc(o['j'].astype(np.uint16), 'VEC4', 5123, 34962); at['WEIGHTS_0'] = s.acc(o['w'].astype(np.float32), 'VEC4', 5126, 34962)
        s.g['materials'].append(dict(name=matname, pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=1)))
        return dict(attributes=at, indices=s.acc(o['f'].astype(np.uint32).ravel(), 'SCALAR', 5125, 34963), material=len(s.g['materials'])-1)
    def static(s, name, parts):
        s.g['meshes'].append(dict(name=name, primitives=[s.prim(o, m) for m, o in parts])); s.g['nodes'].append(dict(name=name, mesh=len(s.g['meshes'])-1)); s.g['scenes'][0]['nodes'].append(len(s.g['nodes'])-1)
    def skinned(s, name, o, bones, anims, fps):
        s.g['meshes'].append(dict(name=name, primitives=[s.prim(o)])); base = len(s.g['nodes'])
        for i, (n, p, c) in enumerate(bones):
            q = c-(bones[p][2] if p >= 0 else 0); nd = dict(name=n.replace('.', '_'), translation=np.round(q, 6).tolist()); ch = [base+j for j, b in enumerate(bones) if b[1] == i]
            if ch: nd['children'] = ch
            s.g['nodes'].append(nd)
        ibm = np.tile(np.eye(4, dtype=np.float32), (len(bones), 1, 1))
        for i, b in enumerate(bones): ibm[i, 3, :3] = -b[2]
        s.g['skins'] = [dict(joints=[base+i for i in range(len(bones))], inverseBindMatrices=s.acc(ibm, 'MAT4', 5126), skeleton=base)]
        s.g['nodes'].append(dict(name=name+'_mesh', mesh=0, skin=0)); s.g['scenes'][0]['nodes'] += [base+i for i, b in enumerate(bones) if b[1] < 0]+[len(s.g['nodes'])-1]
        s.g['animations'] = []
        for an, (Q, X, S, dur) in anims.items():
            n = len(Q); ti = s.acc((np.linspace(0, dur, n)).astype(np.float32), 'SCALAR', 5126, None, True); ch = []; sm = []
            for i, b in enumerate(bones):
                q = Q[:, i]
                if np.abs(q-V(0, 0, 0, 1)).max() > 1e-4 or i == 0: sm.append(dict(input=ti, output=s.acc(q.astype(np.float32), 'VEC4', 5126), interpolation='LINEAR')); ch.append(dict(sampler=len(sm)-1, target=dict(node=base+i, path='rotation')))
                rest = b[2]-(bones[b[1]][2] if b[1] >= 0 else 0)
                if np.abs(X[:, i]).max() > 1e-4: sm.append(dict(input=ti, output=s.acc((X[:, i]+rest).astype(np.float32), 'VEC3', 5126), interpolation='LINEAR')); ch.append(dict(sampler=len(sm)-1, target=dict(node=base+i, path='translation')))
                if S is not None and np.abs(S[:, i]-1).max() > 1e-4: sm.append(dict(input=ti, output=s.acc(S[:, i].astype(np.float32), 'VEC3', 5126), interpolation='LINEAR')); ch.append(dict(sampler=len(sm)-1, target=dict(node=base+i, path='scale')))
            s.g['animations'].append(dict(name=an, channels=ch, samplers=sm))
    def write(s, path):
        while len(s.b) % 4: s.b.append(0)
        s.g['buffers'] = [dict(byteLength=len(s.b))]; j = json.dumps(s.g).encode(); j += b' '*((4-len(j) % 4) % 4)
        open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 12+8+len(j)+8+len(s.b))+struct.pack('<II', len(j), 0x4E4F534A)+j+struct.pack('<II', len(s.b), 0x004E4942)+bytes(s.b))
