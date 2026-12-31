"""Bakes the hundred floors (+ hub): volumetric terrain, sun/AO light map, props, collision and navigation grids.
python3 floors.py [n ...]   -> ../game/assets/floors/fNNN.bin"""
import sys, os, json, zlib, io, struct, time
import numpy as np
from numba import njit, prange
from scipy import ndimage
from skimage import measure
from skimage.graph import MCP_Geometric
import fast_simplification
from PIL import Image
from sdf import fbm, vnoise, sst
from floordata import floors, BIOMES, MOODS
OUT = '../game/assets/floors'; RES = .55; LR = .22
sin, cos, pi, TAU = np.sin, np.cos, np.pi, 2*np.pi
# ------------------------------------------------------------------ layouts: nodes (x,z,r,h), edges (i,j,halfwidth,bend)
def lay(kind, r):
    N = []; E = []; j = lambda a: r.uniform(-a, a)
    def n(x, z, R, h=0): N.append([x, z, R, h]); return len(N)-1
    def e(a, b, w=3.0, bend=None): E.append([a, b, w, j(5) if bend is None else bend])
    if kind == 'line': n(0, 0, 5); n(j(5), 25, 10, j(1)); n(j(9), 53, 11, 1+j(1)); n(0, 86, 15, 2); e(0, 1); e(1, 2); e(2, 3, 2.3, 0)
    elif kind == 'zigzag': n(0, 0, 5); n(19, 21, 9.5, .8); n(-13, 41, 10.5, 1.6); n(17, 64, 10, 2.4); n(-6, 97, 15, 3); [e(i, i+1) for i in range(3)]; e(3, 4, 2.3, 0)
    elif kind == 'fork': n(0, 0, 5); n(0, 22, 8.5); n(-23, 45, 10, 1.4); n(23, 45, 10, -1.0); n(0, 66, 8.5, .4); n(0, 97, 15, 1.4); e(0, 1); e(1, 2, 2.8, -4); e(1, 3, 2.8, 4); e(2, 4, 2.8, -4); e(3, 4, 2.8, 4); e(4, 5, 2.3, 0)
    elif kind == 'ring':
        R = 36; n(0, -R-15, 5); n(0, -R, 7); A = [-90+60*i for i in range(1, 6)]
        for k, a in enumerate((-30, 30, 90, 150, 210)): n(R*cos(np.radians(a)), R*sin(np.radians(a)), 8.5 if k % 2 == 0 else 6.5, 1.2*sin(k*1.3))
        n(0, 0, 15, .5); e(0, 1, 3, 0); [e(i, i+1, 3.0, 5.2) for i in range(1, 6)]; e(6, 1, 3.0, 5.2); e(4, 7, 2.3, 0)
    elif kind == 'cross': n(0, -37, 5); n(0, 0, 11, .5); n(-34, 5, 10, 2); n(34, 5, 10, -1); n(0, 42, 15, 2); e(0, 1); e(1, 2, 2.9, 3); e(1, 3, 2.9, 3); e(1, 4, 2.3, 0)
    elif kind == 'spiral':
        T = np.linspace(0, 1, 15); pts = [((50-34*t)*cos(-pi/2+t*TAU*1.28), (50-34*t)*sin(-pi/2+t*TAU*1.28), 9*t) for t in T]
        for i, (x, z, h) in enumerate(pts): n(x, z, {0: 5, 4: 8.0, 8: 7.6, 12: 6.4}.get(i, 3.2), h)
        n(0, 0, 14.5, 10); [e(i, i+1, 3.0, -.6) for i in range(14)]; e(14, 15, 2.3, 0)
    elif kind == 'ladder':
        s = 25; P = [(-s, 0), (0, 0), (s, 0), (s, s), (0, s), (-s, s), (-s, 2*s), (0, 2*s)]
        n(-s, -17, 5); [n(x, z, 8.8 if i % 2 else 6.2, .5*i) for i, (x, z) in enumerate(P)]; n(29, 2*s+5, 15, 5); [e(i, i+1, 2.8, 0) for i in range(8)]; e(8, 9, 2.3, 0)
    elif kind == 'star':
        n(0, -50, 5); n(0, -8, 8.5, 0)
        for k, a in enumerate((168, 118, 62, 12)): n(37*cos(np.radians(a)), -8+37*sin(np.radians(a)), 8.6, 1.5*(k % 2)-.4)
        N.append([0, 62, 15, 2]); e(0, 1, 3, 3); [e(1, 2+k, 2.8, j(3)) for k in range(4)]; e(1, 6, 2.3, 0)
    elif kind == 'canyon':
        z = 0; x = 0; n(0, 0, 5)
        for k in range(8): z += 14.5; x += (13 if k % 4 < 2 else -13)*(1 if N[1:] or k else 1)+j(3); n(x, z, 8.8 if k in (1, 4, 6) else 4.2+j(.6), .55*k)
        n(x+j(4), z+30, 15, 5); [e(i, i+1, 3.6, j(3)) for i in range(8)]; e(8, 9, 2.4, 0)
    elif kind == 'isles':
        n(0, 0, 5.5); n(-17, 22, 9, 1.2); n(10, 39, 7.5, 2.4); n(31, 21, 8.6, .6); n(30, 58, 9.4, 3.2); n(0, 67, 8, 4); n(-4, 101, 15, 5); e(0, 1, 2.1, 0); e(1, 2, 2.1, 2); e(2, 3, 2.1, -2); e(3, 4, 2.1, 3); e(4, 5, 2.1, 0); e(5, 6, 2.3, 0); e(1, 5, 1.9, 4)
    elif kind == 'arena': n(0, -47, 5); n(0, -34, 4, .4); n(0, 0, 21, 1); e(0, 1, 3, 0); e(1, 2, 2.4, 0)
    elif kind == 'hub': n(0, 0, 21); n(0, -27, 8, .4); n(-24, 6, 9, .2); n(24, 6, 9, .2); n(0, 30, 9, 1.0); e(0, 1, 5, 0); e(0, 2, 5, 0); e(0, 3, 5, 0); e(0, 4, 4.5, 0)
    N = np.array(N, float); a = 0 if kind == 'hub' else r.uniform(0, TAU); M = np.array([[cos(a), sin(a)], [-sin(a), cos(a)]]); N[:, :2] = N[:, :2] @ M; return N, E
FIGHT = dict(line=[1, 2], zigzag=[1, 2, 3], fork=[1, 2, 3, 4], ring=[2, 4, 6, 3], cross=[1, 2, 3], spiral=[4, 8, 12], ladder=[2, 4, 6, 8], star=[2, 3, 4, 5], canyon=[2, 5, 7], isles=[1, 3, 4, 5], arena=[], hub=[])
def polyline(N, ed, k=7):
    a, b = N[ed[0]], N[ed[1]]; d = b[:2]-a[:2]; nrm = np.array([-d[1], d[0]])/np.hypot(*d); t = np.linspace(0, 1, k)[:, None]; p = a[:2]*(1-t)+b[:2]*t+nrm*4*t*(1-t)*ed[3]; hh = a[3]+(b[3]-a[3])*sst_np((t[:, 0]*np.hypot(*d)-a[2]*.7)/max(1, np.hypot(*d)-(a[2]+b[2])*.7)); return p, hh
def sst_np(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
@njit(parallel=True, cache=True, fastmath=True)
def field2d(P, x0, z0, res, nx, nz):
    W = np.empty((nx, nz)); H = np.empty((nx, nz))
    for i in prange(nx):
        x = x0+i*res
        for j in range(nz):
            z = z0+j*res; d = 99.0; sw = 0.0; sh = 0.0
            for q in range(len(P)):
                ax, az, ar, ah, bx, bz, br, bh = P[q]; vx = bx-ax; vz = bz-az; ll = vx*vx+vz*vz; t = 0.0
                if ll > 0: t = min(1.0, max(0.0, ((x-ax)*vx+(z-az)*vz)/ll))
                dd = np.sqrt((x-ax-vx*t)**2+(z-az-vz*t)**2)-(ar+(br-ar)*t); e = max(0.0, 1.8-abs(d-dd))/1.8; d = min(d, dd)-e*e*1.8*.25; w = 1/(.35+max(dd+1.2, 0.0))**5; sw += w; sh += w*(ah+(bh-ah)*t)
            W[i, j] = d; H[i, j] = sh/sw
    return W, H
STY = dict(cliff=0, mound=1, canyon=2, moat=3, cave=4, built=5, drop=6, isle=7)
@njit(cache=True, fastmath=True)
def top(st, W, h, x, z, s):   # height of the terrain surface for height-field styles
    n = fbm(x*.09, 0.0, z*.09, s+5, 3); n2 = fbm(x*.33, 3.0, z*.33, s+9, 3)
    g = h+n2*.22*sst(0., -2., W)
    if st == 0: return g+(7.5+n*7)*sst(-.2, 2.6, W+n2*.9)+7*sst(4., 13., W)
    if st == 1: return g+(4.2+n*3.5)*sst(-.4, 5.0, W+n2*1.1)+5*sst(6., 13., W)
    if st == 2:
        q = max(0.0, W+n2*1.3+n*1.5); k = q/3.2; f = np.floor(k); return g+(f+sst(.0, .42, k-f))*4.0*(1 if q > 0 else 0)
    if st == 3: return h+n2*.12*sst(0., -2., W)-2.6*sst(-.1, 1.0, W+n2*.5)+(17+n*8)*sst(6.2, 9.5, W+n2*2)
    if st == 5: return h+9.5*sst(-.02, .32, W)
    return h
@njit(parallel=True, cache=True, fastmath=True)
def volume(st, W, Hh, x0, y0, z0, res, ny, s, out, am=.8):
    nx, nz = W.shape
    for i in prange(nx):
        x = x0+i*res
        for k in range(nz):
            z = z0+k*res; w = W[i, k]; h = Hh[i, k]
            if st in (6, 7): n2 = fbm(x*.33, 3.0, z*.33, s+9, 3); g = h+(n2*.20 if st == 6 else 0.0)
            elif st == 4: n2 = fbm(x*.25, 5.0, z*.25, s+3, 3); g = h+n2*.25; ce = 3.2+6.0*np.sqrt(min(1.0, max(0.0, -w/8)))+n2*2.4
            else: g = top(st, w, h, x, z, s); wf = sst(-.3, 1.5, w)*sst(0., 1., g-h)
            for j in range(ny):
                y = y0+j*res
                if st in (6, 7):
                    d = g-y; u = w+(.42 if st == 6 else .55)*max(0.0, d-(.9 if st == 6 else 1.3))+fbm(x*.3, y*.3, z*.3, s+2, 3)*2.4*sst(.4, 3., d); out[i, j, k] = max(-d, u)
                elif st == 4:
                    n3 = fbm(x*.42, y*.42, z*.42, s+2, 3); u = w+n3*2.0*sst(.0, 1.2, y-g)+.4; out[i, j, k] = -max(max(g-y, y-g-ce+n3*1.2), u)
                else:
                    if wf > 0.0 and st != 5:
                        fr = .30 if st != 2 else .22; n3 = fbm(x*fr, y*fr*(1.0 if st != 2 else 3.2), z*fr, s+2, 4); out[i, j, k] = y-g+n3*wf*(3.4 if st != 1 else 1.8)
                    elif st == 5: out[i, j, k] = max(y-h-9.5-vnoise(x*.5, 0.0, z*.5, s)*am, min(y-h, -w))
                    else: out[i, j, k] = y-g
@njit(cache=True, fastmath=True)
def rast(tri, m, val, x0, z0, r):
    nx, nz = m.shape
    for q in range(len(tri)):
        a = tri[q]; ax = (a[0]-x0)/r; az = (a[1]-z0)/r; bx = (a[2]-x0)/r; bz = (a[3]-z0)/r; cx = (a[4]-x0)/r; cz = (a[5]-z0)/r; ar = (bx-ax)*(cz-az)-(bz-az)*(cx-ax)
        if abs(ar) < 1e-6: continue
        for i in range(max(0, int(np.floor(min(ax, bx, cx)))), min(nx-1, int(np.ceil(max(ax, bx, cx))))+1):
            for j in range(max(0, int(np.floor(min(az, bz, cz)))), min(nz-1, int(np.ceil(max(az, bz, cz))))+1):
                u = ((bx-i)*(cz-j)-(bz-j)*(cx-i))/ar; v = ((cx-i)*(az-j)-(cz-j)*(ax-i))/ar
                if u >= -.02 and v >= -.02 and u+v <= 1.02: m[i, j] = val
@njit(parallel=True, cache=True, fastmath=True)
def hshadow(H, h, sx, sy, sz, r):
    nx, nz = h.shape; o = np.ones((nx, nz)); hl = np.sqrt(sx*sx+sz*sz)+1e-6; tn = sy/hl; ux = sx/hl; uz = sz/hl
    for i in prange(nx):
        for j in range(nz):
            b = 1.0; t = .5
            for q in range(70):
                a = int(i+ux*t/r+.5); c = int(j+uz*t/r+.5)
                if a < 0 or c < 0 or a >= nx or c >= nz: break
                k = (h[i, j]+tn*t-H[a, c])/(.10*t+.25)
                if k < b: b = k
                if b <= 0: b = 0.0; break
                t += .30+t*.02
            o[i, j] = max(0.0, b)
    return o
# ------------------------------------------------------------------ props
_G = {}
def glb(n):
    if n not in _G:
        b = open(f'../game/assets/props/{n}.glb', 'rb').read(); jl = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20+jl]); B = b[28+jl:]; T = []
        ty = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}
        def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; c = {'SCALAR': 1, 'VEC3': 3}[a['type']]; return np.frombuffer(B, ty[a['componentType']], a['count']*c, v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, c)
        for p in J['meshes'][0]['primitives']: T.append(acc(p['attributes']['POSITION'])[acc(p['indices'])[:, 0].astype(int)].reshape(-1, 3, 3))
        _G[n] = np.concatenate(T).astype(float)
    return _G[n]
# name: (collision radius at scale 1; 0 = walk through)
RAD = dict(g_fern=0, g_rock=1.15, g_tree=.75, g_planter=.85, g_arch=0, s_crystal=.9, s_stalag=.95, s_frame=0, s_cart=.95, a_shelf=1.0, a_column=.75, a_books=.45, a_coral=.65, w_mill=1.95, w_gear=1.0, w_fence=0, w_rock=1.15, m_giant=.85, m_cluster=.35, m_stall=1.3, m_root=0, f_ice=.95, f_pine=.7, f_bell=0, f_pillar=.75, e_furnace=1.7, e_basalt=1.25, e_crucible=.9, e_pipes=1.0, d_obelisk=1.0, d_glass=1.0, d_arch=0, d_ribs=1.1, t_curtain=0, t_candle=.35, t_mask=1.4, t_seats=1.1, t_column=.65, c_float=0, c_column=.75, c_sphere=.8, c_star=.7, lamppost=.2, brazier=.45, urn=.25)
SMALL = {'g_fern', 'a_books', 'm_cluster', 'w_fence'}
# wall: (prop, spacing, inset, scale, prob) | scat: (prop, per 100 m2, wmin, wmax, smin, smax) | arch: over paths | out: landmarks beyond the edge (prop, count, wmin, wmax, smin, smax, dy)
PLACE = [
 dict(wall=[('g_planter', 9, .7, 1.0, .5)], scat=[('g_fern', 2.6, -3.5, .5, .7, 1.3), ('g_rock', .40, -1.6, 1.5, .6, 1.3), ('g_tree', .50, -2.0, 1.0, .8, 1.25)], arch=['g_arch'], out=[('g_tree', 26, 3, 8, .9, 1.5, 0)]),
 dict(wall=[('s_stalag', 6, .9, .8, .55)], scat=[('s_crystal', .75, -1.8, .3, .5, 1.25), ('s_cart', .16, -3.5, -1.6, .95, 1.1), ('s_stalag', .30, -2.0, .2, .45, .9)], arch=['s_frame'], out=[]),
 dict(wall=[('a_shelf', 3.15, .42, 1.12, .80), ('a_column', 9.5, .9, 1.25, .95)], scat=[('a_books', .7, -4.5, -1.2, .9, 1.4), ('a_coral', .55, -2.6, -.6, .8, 1.5)], arch=[], out=[]),
 dict(wall=[('w_fence', 3.6, .5, 1.0, .5)], scat=[('w_rock', .35, -2.2, -.9, .5, 1.0), ('w_gear', .20, -3.0, -1.5, .7, 1.3)], arch=[], out=[]),
 dict(wall=[('m_stall', 9, 1.5, 1.0, .5)], scat=[('m_giant', .55, -1.8, .8, .7, 1.5), ('m_cluster', 1.6, -3.5, .6, .7, 1.6)], arch=['m_root'], out=[('m_giant', 30, 2, 8, 1.3, 2.6, 0)]),
 dict(wall=[('f_pillar', 11, 1.0, 1.1, .6)], scat=[('f_ice', .55, -1.8, .5, .6, 1.25), ('f_pine', .55, -1.6, 1.0, .7, 1.2)], arch=['f_bell'], out=[('f_pine', 34, 2.5, 8, .9, 1.7, 0)]),
 dict(wall=[('e_pipes', 9, .9, 1.0, .55)], scat=[('e_basalt', .40, -1.2, .8, .6, 1.2), ('e_crucible', .22, -3.6, -1.6, .8, 1.2)], arch=[], out=[('e_furnace', 9, 8.2, 11, 1.2, 1.9, -1), ('e_basalt', 18, 2.0, 6, .9, 1.9, -1.2)]),
 dict(wall=[('d_obelisk', 13, 1.4, 1.0, .5)], scat=[('d_glass', .55, -2.0, .4, .6, 1.4), ('d_ribs', .10, -4.0, -2.4, .7, 1.0)], arch=['d_arch'], out=[('d_obelisk', 8, 4, 8, 1.2, 1.9, 0), ('d_glass', 10, 3.6, 8, 1.4, 2.6, 0)]),
 dict(wall=[('t_curtain', 5.6, .25, 1.32, .72), ('t_column', 5.6, .75, 1.3, .8)], scat=[('t_candle', .60, -2.4, -.8, .9, 1.3), ('t_seats', .30, -4.2, -2.0, .95, 1.1), ('t_mask', .10, -3.6, -2.0, .7, 1.0)], arch=[], out=[]),
 dict(wall=[('c_column', 9, .95, 1.1, .7)], scat=[('c_star', .40, -2.4, -.9, .6, 1.2), ('c_sphere', .20, -3.4, -1.6, .9, 1.2)], arch=[], out=[('c_float', 34, 5, 13, .6, 2.6, 'air')])]
# ------------------------------------------------------------------ encounters
def waves(f, k, r):
    n = f['n']; b = BIOMES[f['biome']]; pool = b['mons']*3+f['extra']; tot = 2+min(3, n//14)+(1 if k else 0); fl = (n-1) % 10; two = n > 6 and r.random() < .35+n/250
    lead = b['mons'][(k+fl) % 2]; w = [lead]+[pool[r.integers(len(pool))] for _ in range(tot-1)]
    if n == 1: w = [b['mons'][0]]*(1+k)
    if n == 2: w = [b['mons'][k % 2]]*(1+(k > 0))+([b['mons'][0]] if k else [])
    return [w[:max(2, tot//2+1)], w[max(2, tot//2+1):]+[pool[r.integers(len(pool))]]] if two else [w[:5]]
# ------------------------------------------------------------------ bake
def bake(f):
    t0 = time.time(); n = f['n']; r = np.random.default_rng(1000+n*7); B = BIOMES[f['biome']]; st = STY[f.get('style', B['style'])]; hub = n == 0; N, E = lay(f['layout'], r); G = len(N)-1; L = [polyline(N, e) for e in E]; P = []
    for x, z, R, h in N: P.append([x, z, R, h, x, z, R, h])
    for (p, hh), e in zip(L, E): P += [[*p[i], e[2], hh[i], *p[i+1], e[2], hh[i+1]] for i in range(len(p)-1)]
    # secret nooks for chests
    nook = []; nroot = []; last = E[-1]
    for _ in range(60):
        if len(nook) >= (0 if hub else 1 if f['obj'] == 'boss' else 2+(n % 3 == 0)): break
        q = L[r.integers(max(1, len(L)-1))]; i = r.integers(2, 5); d = q[0][i+1]-q[0][i]; d = np.array([-d[1], d[0]])/np.hypot(*d)*r.choice([-1, 1]); c = q[0][i]+d*r.uniform(11, 13.5); PP = np.array(P)
        gap = min([np.hypot(*(c-(a[:2]+np.clip(((c-a[:2])@(a[4:6]-a[:2]))/max(1e-6, ((a[4:6]-a[:2])**2).sum()), 0, 1)*(a[4:6]-a[:2]))))-a[2] for a in PP])
        if gap < 6.6: continue
        h = q[1][i]+r.uniform(-.3, .8); nook.append((c, h, -d)); nroot.append(q[0][i]); P.append([*q[0][i], 1.9, q[1][i], *c, 1.9, h]); P.append([*c, 3.1, h, *c, 3.1, h])
    sat = []
    if st in (6, 7):
        for _ in range(200):
            if len(sat) >= 7: break
            k = r.integers(len(N)); a = r.uniform(0, TAU); R = r.uniform(3.6, 7.2); c = N[k][:2]+np.array([sin(a), cos(a)])*(N[k][2]+R+r.uniform(8, 20)); PP = np.array(P)
            if min([np.hypot(*(c-(a_[:2]+np.clip(((c-a_[:2])@(a_[4:6]-a_[:2]))/max(1e-6, ((a_[4:6]-a_[:2])**2).sum()), 0, 1)*(a_[4:6]-a_[:2]))))-a_[2] for a_ in PP])-R < 6.5: continue
            h = N[k][3]+r.uniform(-5, 4); P.append([*c, R, h, *c, R, h]); sat.append((*c, R, h))
    P = np.array(P, float); mg = 15 if st not in (6, 7) else 14; lo = P[:, [0, 1]].min(0)-P[:, 2].max()*.55-mg; hi = P[:, [4, 5]].max(0)+P[:, 2].max()*.55+mg; lo = np.minimum(lo, (N[:, :2]-N[:, 2:3]).min(0)-mg); hi = np.maximum(hi, (N[:, :2]+N[:, 2:3]).max(0)+mg)
    x0, z0 = np.floor(lo); nx, nz = [int(np.ceil(v)) for v in (hi-[x0, z0])/RES]; W, Hh = field2d(P, x0, z0, RES, nx, nz); X, Z = np.meshgrid(x0+np.arange(nx)*RES, z0+np.arange(nz)*RES, indexing='ij')
    if st not in (5, 7): W = W+ndimage.gaussian_filter(r.normal(0, 1, W.shape), 3.2)*{0: 5, 1: 7, 2: 7, 3: 4, 4: 6, 6: 6}[st]*np.clip(1-np.exp(-np.abs(W)*.8), .35, 1)
    for p in [p for p, _ in L]+[np.array([a_, c_[0]]) for a_, c_ in zip(nroot, nook)]:
        for a_, b_ in zip(p, p[1:]): d_ = b_-a_; t_ = np.clip(((X-a_[0])*d_[0]+(Z-a_[1])*d_[1])/(d_@d_), 0, 1); W = np.minimum(W, np.hypot(X-a_[0]-d_[0]*t_, Z-a_[1]-d_[1]*t_)-1.75)
    if st in (3, 7): Hh = ndimage.gaussian_filter(Hh, 1.2)
    y0 = Hh[W < 1].min()-({6: 13, 7: 10}.get(st, 3.6)); yt = Hh[W < 1].max()+{0: 19, 1: 12, 2: 15, 3: 21, 4: 15.5, 5: 11.8, 6: 1.6, 7: 1.6}[st]; ny = int((yt-y0)/RES)+2; vol = np.empty((nx, ny, nz), np.float32); volume(st, W, Hh, x0, y0, z0, RES, ny, n*13+1, vol, .06 if f['biome'] == 8 else .9)
    v, fc, _, _ = measure.marching_cubes(vol, 0.0); fc = fc[:, ::-1] if ((np.cross(v[fc[:, 1]]-v[fc[:, 0]], v[fc[:, 2]]-v[fc[:, 0]])[:, 1]*(np.abs(v[fc[:, 0], 1]*RES+y0-Hh[v[fc[:, 0], 0].astype(int), v[fc[:, 0], 2].astype(int)]) < .4)).sum() < 0) else fc
    cw = ndimage.map_coordinates(W, [v[fc].mean(1)[:, 0], v[fc].mean(1)[:, 2]], order=1); keep = cw < {0: 11, 1: 11, 2: 12, 3: 13.5, 5: .6}.get(st, 99); 
    if st == 5: keep &= True
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    fc = fc[keep]; g_ = coo_matrix((np.ones(len(fc)*2), (np.r_[fc[:, 0], fc[:, 1]], np.r_[fc[:, 1], fc[:, 2]])), (len(v), len(v))); _, lb = connected_components(g_, False); cnt = np.bincount(lb[fc[:, 0]], minlength=lb.max()+1); fc = fc[cnt[lb[fc[:, 0]]] > (900 if st < 6 else 160)]
    u, inv = np.unique(fc, return_inverse=True); v = v[u]; fc = inv.reshape(-1, 3); area = np.linalg.norm(np.cross(v[fc[:, 1]]-v[fc[:, 0]], v[fc[:, 2]]-v[fc[:, 0]]), axis=1).sum()*.5*RES*RES; tgt = int(np.clip(area*{4: 1.6, 5: 1.1, 6: 1.5, 7: 1.5}.get(st, 1.9), 7000, 17000))
    v, fc = fast_simplification.simplify(v.astype(np.float32), fc.astype(np.int32), target_count=min(tgt, len(fc)-10), agg=7); v = v.astype(float); gr = [ndimage.gaussian_filter(vol, .7, order=[1 if a == b else 0 for b in range(3)]) for a in range(3)]
    sm = lambda a, p, o=1: ndimage.map_coordinates(a, p.T, order=o, mode='nearest'); nr = np.stack([sm(g, v) for g in gr], 1); nr /= np.linalg.norm(nr, axis=1, keepdims=True)+1e-9
    fnr = np.cross(v[fc[:, 1]]-v[fc[:, 0]], v[fc[:, 2]]-v[fc[:, 0]]); fnr /= np.linalg.norm(fnr, axis=1, keepdims=True)+1e-9; cn = nr[fc]; hard = (cn*fnr[:, None]).sum(2) < (.80 if st in (5, 7) else .12); cn = np.where(hard[..., None], fnr[:, None], cn); key = np.c_[fc.reshape(-1), np.where(hard.reshape(-1, 1), np.round(cn.reshape(-1, 3)*3), 9)].astype(int); _, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); vi = fc.reshape(-1)[ix]; nr = cn.reshape(-1, 3)[ix]; gv = v[vi]; fc = inv.reshape(-1, 3)
    wv = np.c_[gv[:, 0]*RES+x0, gv[:, 1]*RES+y0, gv[:, 2]*RES+z0]
    # -------- light map grid
    lx, lz = int((nx-1)*RES/LR), int((nz-1)*RES/LR); up = lambda a, o=1: ndimage.map_coordinates(a, np.meshgrid(np.arange(lx)*LR/RES, np.arange(lz)*LR/RES, indexing='ij'), order=o); WL = up(W); HL = up(Hh); xl, zl = np.meshgrid(x0+np.arange(lx)*LR, z0+np.arange(lz)*LR, indexing='ij')
    dp = np.full((lx, lz), 99.)
    for (p, hh), e in zip(L, E):
        for a, b in zip(p, p[1:]): d = b-a; t = np.clip(((xl-a[0])*d[0]+(zl-a[1])*d[1])/(d@d), 0, 1); dp = np.minimum(dp, np.hypot(xl-a[0]-d[0]*t, zl-a[1]-d[1]*t)-e[2]*.55)
    for k, (x, z, R, h) in enumerate(N): dp = np.minimum(dp, np.abs(np.hypot(xl-x, zl-z)-R*.62)-R*(.10 if k not in (0, G) or hub else .30)) if k not in (0, G) or hub else np.minimum(dp, np.hypot(xl-x, zl-z)-R*.72)
    nz1 = ndimage.gaussian_filter(r.normal(0, 1, (lx, lz)), 3)*3+ndimage.gaussian_filter(r.normal(0, 1, (lx, lz)), 9)*8; path = sst_np(.5-(dp+nz1*(.55 if st not in (5, 7) else .12))/(1.1 if st not in (5, 7) else .35))
    # -------- props
    BL = PLACE[f['biome']]; pr = {}; occ = []; avoid = [(N[0][0], N[0][1], 4.6), (N[G][0], N[G][1], N[G][2]*.68)]+[(c[0], c[1], 2.4) for c, _, _ in nook]; gW = np.gradient(W, RES); hat = lambda x, z: float(ndimage.map_coordinates(Hh, [[(x-x0)/RES], [(z-z0)/RES]], order=1)[0]); wat = lambda x, z: float(ndimage.map_coordinates(W, [[(x-x0)/RES], [(z-z0)/RES]], order=1, mode='nearest')[0])
    if not hub: avoid += [(N[k][0], N[k][1], N[k][2]*.55) for k in FIGHT[f['layout']]]
    surf = lambda x, z: top(st, wat(x, z), hat(x, z), x, z, n*13+1) if st < 4 or st == 5 else hat(x, z)
    def ok(x, z, rad, path_ok=False):
        if any((x-a)**2+(z-b)**2 < (c+rad)**2 for a, b, c in avoid) or any((x-a)**2+(z-b)**2 < (c+rad+.25)**2 for a, b, c, _t in occ): return False
        if not path_ok and rad > 0:
            for (p, hh), e in zip(L, E):
                for a, b in zip(p, p[1:]):
                    d = b-a; t = np.clip(((x-a[0])*d[0]+(z-a[1])*d[1])/(d@d), 0, 1)
                    if np.hypot(x-a[0]-d[0]*t, z-a[1]-d[1]*t) < rad+1.35: return False
        return True
    def put(nm, x, y, z, yaw, s, solid=True):
        pr.setdefault(nm, []).append([round(float(q), 3) for q in (x, y, z, yaw, s)]); R = RAD.get(nm, 0)*s
        
        if solid: occ.append((x, z, max(R, .5 if nm in SMALL else R), (nm, pr[nm][-1])))
    e = E[-1]; pl, ph = L[-1]; gd = (pl[-1]-pl[0])/np.hypot(*(pl[-1]-pl[0])); gp = N[G][:2]-gd*(N[G][2]+1.0); gate = dict(p=[*gp.tolist()], yaw=float(np.arctan2(gd[0], gd[1])), w=2.45); back = N[G][:2]+gd*(N[G][2]-4.6)
    if hub: hub_props(put, hat, avoid)
    else:
        put('gate', gp[0], hat(*gp), gp[1], gate['yaw'], 1.30, False); sd = np.array([gd[1], -gd[0]]); [occ.append((*(gp+sd*2.45*k), .75, None)) for k in (-1, 1)]; put('great_lantern', back[0], hat(*back), back[1], gate['yaw'], 1.0, False); occ.append((back[0], back[1], 2.3, None))
        s0 = N[0][:2]; d0 = L[0][0][1]-L[0][0][0]; d0 = d0/np.hypot(*d0); sg = s0-d0*(N[0][2]-.4); put('gate', sg[0], hat(*sg), sg[1], float(np.arctan2(d0[0], d0[1])), 1.0, False); [occ.append((*(sg+np.array([d0[1], -d0[0]])*1.85*k), .6, None)) for k in (-1, 1)]
        lamps = []
        for (p, hh), ed in zip(L, E):   # lamp posts along the paths
            for i in range(1, len(p)-1, 3): d = p[i+1]-p[i]; d /= np.hypot(*d); s = 1 if (i//3) % 2 else -1; q = p[i]+np.array([d[1], -d[0]])*s*(ed[2]-.55); wat(*q) < -.3 and ok(*q, .1, True) and (put('lamppost', q[0], hat(*q), q[1], float(np.arctan2(-d[0]*s, -d[1]*s)), 1.0), lamps.append(q))
        for k in ([] if f['obj'] == 'boss' else FIGHT[f['layout']]): pass
        for (p, hh), ed in list(zip(L, E))[:-1]:
            for nm in BL['arch']:
                if r.random() < (.62 if nm != 'd_arch' else .4): i = r.integers(2, 5); d = p[i+1]-p[i]; sp = {'g_arch': 3.2, 's_frame': 1.75, 'm_root': 2.35, 'f_bell': 1.5, 'd_arch': 2.7}[nm]; s = (ed[2]+.75)/sp; s = max(s, 1.0); put(nm, p[i][0], hat(*p[i])-(.15 if nm != 'f_bell' else 0), p[i][1], float(np.arctan2(d[0], d[1])), s, False); a = np.array([d[1], -d[0]])/np.hypot(*d)*sp*s; [occ.append((*(p[i]+a*q), .42*s if nm != 'd_arch' else .95*s, (nm, pr[nm][-1]))) for q in (-1, 1)]
        for nm, sp, ins, s, pb in BL['wall'][::-1]:
            for c in measure.find_contours(W, -ins):
                c = c*RES+[x0, z0]; sl = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
                for q in np.arange(sp*.5, sl[-1]-.4*sp, sp):
                    x, z = np.interp(q, sl, c[:, 0]), np.interp(q, sl, c[:, 1])
                    if r.random() > pb: continue
                    g0 = np.array([ndimage.map_coordinates(g, [[(x-x0)/RES], [(z-z0)/RES]], order=1)[0] for g in gW]); gm = np.hypot(*g0); g0 /= gm+1e-6
                    if gm < .55: continue
                    R = RAD[nm]*s if nm not in ('a_shelf', 't_curtain', 'w_fence') else .30
                    if nm in ('a_shelf', 't_curtain'):   # needs a straight stretch of wall
                        tq = np.array([-g0[1], g0[0]])*sp*.45; ww = [wat(*(np.array([x, z])+tq*k)) for k in (-1, 1)]
                        if max(ww) > .15 or min(ww) < -ins-.75 or not all(ok(*(np.array([x, z])+tq*k), .3, True) for k in (-1, 0, 1)): continue
                        put(nm, x, hat(x, z), z, float(np.arctan2(-g0[0], -g0[1])), s, False); [occ.append((*(np.array([x, z])+tq*k), .5, (nm, pr[nm][-1]))) for k in (-1, -.35, .35, 1)]
                    elif ok(x, z, R): put(nm, x, hat(x, z)-.05, z, float(np.arctan2(-g0[0], -g0[1])), s)
        inside = np.argwhere(W < .8); A = (W < 0).sum()*RES*RES
        for nm, den, a, b, s0_, s1 in BL['scat']:
            c = inside[(W[tuple(inside.T)] > a) & (W[tuple(inside.T)] < b)]; want = int(den*A/100); got = 0
            for q in c[r.permutation(len(c))[:want*14]]:
                if got >= want: break
                x, z = np.array(q)*RES+[x0, z0]+r.uniform(-.25, .25, 2); s = r.uniform(s0_, s1)
                if ok(x, z, RAD[nm]*s, nm in SMALL): put(nm, x, min(surf(x, z), hat(x, z)+1.2)-.06, z, r.uniform(0, TAU), s); got += 1
        for k, (x, z, R, h) in enumerate(sat):
            if st == 6 and k < 5 and R > 3.8: put('w_mill', x, hat(x, z)-.1, z, r.uniform(0, TAU), r.uniform(.95, 1.35))
            elif st == 7: put(('c_sphere', 'c_column', 'c_star')[k % 3], x, hat(x, z)-.05, z, r.uniform(0, TAU), r.uniform(1.1, 1.8))
        for nm, cnt, a, b, s0_, s1, dy in BL['out']:
            c = np.argwhere((W > a) & (W < b)); got = 0
            for q in c[r.permutation(len(c))[:cnt*10]]:
                if got >= cnt: break
                x, z = np.array(q)*RES+[x0, z0]; s = r.uniform(s0_, s1); far = not any((x-o[0])**2+(z-o[1])**2 < (2.4*s+o[2]*.5)**2 for o in occ)
                if a < 0 and not ok(x, z, RAD[nm]*s): continue
                if far: y = surf(x, z)-.25 if not isinstance(dy, str) else hat(x, z)+r.uniform(-7, 9); put(nm, x, y+(dy if not isinstance(dy, str) else 0), z, r.uniform(0, TAU), s); got += 1
    # chests & urns
    ch = [dict(p=[float(c[0]), hat(*c), float(c[1])], yaw=float(np.arctan2(d[0], d[1]))) for c, h, d in nook]; urns = []
    if not hub:
        c = np.argwhere((W > -2.2) & (W < -.6))
        for q in c[r.permutation(len(c))[:60]]:
            x, z = np.array(q)*RES+[x0, z0]
            if len(urns) < 9+n % 4 and ok(x, z, .6): [urns.append([round(float(v), 2) for v in (x+a, hat(x+a, z+b), z+b)]) for a, b in ((0, 0), (.52, .2), (.1, .55))[:r.integers(1, 4)]]; occ.append((x, z, .7, ('urn', None)))
    if not hub:   # nothing may pinch the route to any objective or chest
        lines = [p for p, _ in L]+[np.array([c-0*d, near_]) for (c, _, d), near_ in zip(nook, nroot)]; pd = lambda x, z: min(np.hypot(*(np.array([x, z])-(a+np.clip(((np.array([x, z])-a)@(b-a))/((b-a)@(b-a)), 0, 1)*(b-a)))) for p in lines for a, b in zip(p, p[1:]))
        for o in [o for o in occ if o[3] and pd(o[0], o[1]) < o[2]+(1.0 if o[3][0] != 'lamppost' else .75)]:
            nm, it = o[3]
            if it is None: urns[:] = [u for u in urns if np.hypot(u[0]-o[0], u[2]-o[1]) > 1.0]
            elif it in pr[nm]: pr[nm].remove(it)
            occ[:] = [q for q in occ if q is not o and (it is None or q[3] is None or q[3][1] is not it)]
        pr = {k: v for k, v in pr.items() if v}
    # -------- sun & shadows
    mood = MOODS[f['mood']]; ya, pi_ = np.radians(mood[5]), np.radians(mood[6]); S = np.array([cos(pi_)*sin(ya), sin(pi_), cos(pi_)*cos(ya)]); ml = np.zeros((lx, lz), np.float32); mh = ml.copy(); foot = ml.copy()
    for nm, li in pr.items():
        T = glb(nm)
        for x, y, z, yaw, s in li:
            c, sn = cos(yaw), sin(yaw); q = T*s; q = np.stack([q[..., 0]*c+q[..., 2]*sn, q[..., 1], -q[..., 0]*sn+q[..., 2]*c], -1); g = q[..., 1]+(y-hat(x, z)); g = np.clip(g, 0, 22); pxz = np.stack([q[..., 0]+x-S[0]/S[1]*g, q[..., 2]+z-S[2]/S[1]*g], -1).reshape(-1, 6); hm = g.max(1); rast(pxz[hm < 2.2], ml, 1., x0, z0, LR); rast(pxz[hm >= 2.2], mh, 1., x0, z0, LR); lw = q[..., 1].max(1) < 1.1*max(1, s); rast((q[..., [0, 2]]+[x, z]).reshape(-1, 6)[lw], foot, 1., x0, z0, LR)
    gf = ndimage.gaussian_filter; sh = 1-np.maximum(gf(ml, .9), gf(mh, 2.0)); shafts = []
    if st < 4 or (st == 5 and hub): HT = np.array([[0.]]); Hs = _topgrid(st, WL, HL, x0, z0, LR, n*13+1); sh *= hshadow(Hs, HL, *S, LR)
    if st in (4, 5) and not hub:   # shafts of light / stage lights
        base = .30; m = np.full((lx, lz), base)
        for k, (x, z, R, h) in enumerate(N):
            if R < 6: continue
            for _ in range(1 if R < 12 else 2): a = r.uniform(0, TAU); d = r.uniform(0, R*.4); q = (x+sin(a)*d, z+cos(a)*d); rr = R*r.uniform(.32, .5); m = np.maximum(m, base+(1-base)*sst_np(1.15-np.hypot(xl-q[0], zl-q[1])/rr*.85+nz1*.05)); shafts.append([float(q[0]), hat(*q), float(q[1]), float(rr)])
        sh *= m
    so = (vol < 0).astype(np.float32); o1 = gf(so, 2.2); o2 = gf(so, 6.0); p1 = gv+nr*2.0; p2 = gv+nr*5.0; ao = np.clip(1.28-sm(o1, p1)*1.35, .15, 1)*np.clip(1.25-sm(o2, p2)*1.05, .3, 1)
    aog = np.clip(1.0-gf(foot, 3.0)*1.15, .15, 1)*np.clip(1.0-.55*sst_np(1+WL/1.5)*(st < 6), .35, 1); sv = np.ones(len(gv)); pt = gv+nr*1.2
    if st < 4 or hub:
        for _ in range(26): pt = pt+S*1.3; inb = (pt[:, 1] < ny-1); sv = np.minimum(sv, np.where(inb, np.clip(sm(vol, pt)*1.2+.6, 0, 1), 1))
    elif st in (4, 5): sv *= .45
    img = np.clip(np.stack([sh, aog, path], -1)*255+.5, 0, 255).astype(np.uint8).transpose(1, 0, 2); bio = io.BytesIO(); Image.fromarray(img).save(bio, 'webp', quality=88, method=5)
    # -------- baked lamp light: R = lamps lit with the floor, G = always warm, B = always biome-coloured
    gx, gz = lx//4, lz//4; xg, zg = np.meshgrid(x0+np.arange(gx)*LR*4, z0+np.arange(gz)*LR*4, indexing='ij'); GL = np.zeros((gx, gz, 3))
    for nm, (ch_, off, rad, amp) in dict(lamppost=(0, (.48, 0), 6.5, .85), brazier=(0, (0, 0), 5.5, .8), great_lantern=(0, (0, 0), 17, 1.0), t_candle=(1, (0, 0), 4.6, .75), m_stall=(1, (0, .9), 5.0, .85), s_frame=(1, (.5, .1), 5.5, .8), e_crucible=(1, (0, 0), 4.4, .85), e_furnace=(1, (0, 1.6), 8, .9), e_basalt=(1, (0, 0), 3.6, .6), h_house=(1, (0, 2.6), 6.5, .7), h_forge=(1, (0, .3), 6, .9), h_fountain=(1, (0, 0), 7.5, .75), s_crystal=(2, (0, 0), 4.2, .7), s_stalag=(2, (0, 0), 3.0, .3), s_cart=(2, (0, 0), 3.0, .5), a_coral=(2, (0, 0), 3.6, .7), m_giant=(2, (0, 0), 5.0, .85), m_cluster=(2, (0, 0), 2.6, .7), f_ice=(2, (0, 0), 3.4, .5), c_star=(2, (0, 0), 4.0, .8), c_sphere=(2, (0, 0), 5.0, .8), c_column=(2, (0, 0), 3.4, .5), d_obelisk=(1, (0, .8), 3.2, .4)).items():
        for x, y, z, yaw, s in pr.get(nm, []):
            c, sn = cos(yaw), sin(yaw); q = np.hypot(xg-x-(off[0]*c+off[1]*sn)*s, zg-z-(-off[0]*sn+off[1]*c)*s)/(rad*max(.6, s) if nm != 'great_lantern' else rad); GL[..., ch_] = 1-(1-GL[..., ch_])*(1-amp*np.clip(1-q, 0, 1)**2.0)
    if st == 3: GL[..., 1] = np.maximum(GL[..., 1], .85*np.exp(-np.abs(ndimage.zoom(WL, (gx/lx, gz/lz), order=1)-1.2)*.55))
    b2 = io.BytesIO(); Image.fromarray((np.clip(GL, 0, 1)*255+.5).astype(np.uint8).transpose(1, 0, 2)).save(b2, 'webp', quality=90, method=5)
    # -------- collision & navigation
    D = -W.copy()
    for x, z, R, _t in occ:
        if R > .28: D = np.minimum(D, np.hypot(X-x, Z-z)-R)
    st2 = 2; cost = np.where(D > .55, 1+np.clip(2.2-D, 0, 2)*2.0, -1)[::st2, ::st2]; cost = np.where(cost < 0, 1e5, cost); tg = {}
    def nav(p): m = MCP_Geometric(cost, sampling=(RES*st2,)*2); q = (int((p[0]-x0)/RES/st2+.5), int((p[1]-z0)/RES/st2+.5)); fr = np.argwhere(cost < 50); q = tuple(fr[np.argmin(((fr-q)**2).sum(1))]) if cost[q] > 50 else q; c, _ = m.find_costs([q]); return np.clip(c*4, 0, 65000).astype(np.uint16)
    fights = FIGHT[f['layout']]; order = fights; nodes = []; roles = {'hunt': 'fight', 'embers': 'ember', 'seal': 'seal', 'defend': 'fight', 'boss': 'fight', 'hub': ''}[f['obj']]
    if f['layout'] == 'star' and f['obj'] == 'defend': order = [2, 3, 4, 5]
    navs = []
    for k, i in enumerate(order): role = 'defend' if f['obj'] == 'defend' and k == len(order)-1 else roles; nodes.append(dict(p=[float(N[i][0]), hat(*N[i][:2]), float(N[i][1])], r=float(N[i][2]), role=role, waves=waves(f, k, r))); navs.append(nav(N[i][:2]))
    if not hub: navs.append(nav(gp-gd*2.6)); navs.append(nav(N[G][:2]))
    # reachability: every objective must be reachable from the entrance
    if not hub: ci = (int((N[0][0]-x0)/RES/st2+.5), int((N[0][1]-z0)/RES/st2+.5)); bad = [i for i, q in enumerate(navs) if q[ci] > 4*900]; assert not bad, f'floor {n}: unreachable {bad} {[int(q[ci]) for q in navs]}'
    gt = np.zeros((0, 4))
    if B['grass'] and not hub or f.get('grass'):
        want = f.get('grass', B['grass']); c = np.argwhere(W < .4); q = c[r.integers(len(c), size=want*6)]*RES+[x0, z0]+r.uniform(-.3, .3, (want*6, 2)); ii = np.clip(((q-[x0, z0])/LR).astype(int), 0, [lx-1, lz-1]); dens = (1-path[ii[:, 0], ii[:, 1]])**2*np.clip(1-foot[ii[:, 0], ii[:, 1]], 0, 1)*np.clip(.45+nz1[ii[:, 0], ii[:, 1]]*.9, .06, 1); q = q[r.random(len(q)) < dens][:want]; hy = ndimage.map_coordinates(Hh, ((q-[x0, z0])/RES).T, order=1); gt = np.c_[q[:, 0], hy, q[:, 1], r.uniform(.7, 1.35, len(q))]
        sv_g = sh[np.clip(((q[:, 0]-x0)/LR).astype(int), 0, lx-1), np.clip(((q[:, 1]-z0)/LR).astype(int), 0, lz-1)]; gt[:, 3] = np.round(gt[:, 3], 2)+np.round(sv_g*9)*10   # packs shadow
    q8 = lambda a, k: np.round(a*k)/k; col = np.c_[ao, sv, sst_np((ndimage.map_coordinates(W, gv[:, [0, 2]].T, order=1)+.6)/1.4), np.ones(len(gv))]
    arr = dict(v=q8(wv, 128).astype(np.float32), n=q8(nr, 64).astype(np.float32), c=q8(np.clip(col, 0, 1), 64).astype(np.float32), i=fc[:, ::-1].astype(np.int32).reshape(-1), h=q8(Hh, 64).astype(np.float32), d=q8(D, 32).astype(np.float32), g=q8(gt, 32).astype(np.float32), nav=np.concatenate([a.reshape(-1) for a in navs]).astype(np.uint16) if navs else np.zeros(0, np.uint16), light=np.frombuffer(bio.getvalue(), np.uint8), glow=np.frombuffer(b2.getvalue(), np.uint8))
    dl = L[0][0][1]-L[0][0][0]; hd = dict(n=n, x0=float(x0), z0=float(z0), res=RES, nx=nx, nz=nz, nvx=cost.shape[0], nvz=cost.shape[1], nres=RES*st2, lsize=[lx*LR, lz*LR], sun=S.tolist(), start=dict(p=[float(N[0][0]), hat(*N[0][:2]), float(N[0][1])], yaw=float(np.arctan2(dl[0], dl[1]))), nodes=nodes, gate=gate if not hub else None, guard=dict(p=[float(N[G][0]), hat(*N[G][:2]), float(N[G][1])], r=float(N[G][2])), lantern=[float(back[0]), hat(*back), float(back[1])], chests=ch, urns=urns, shafts=shafts, props=pr, low=float(Hh[W < 1].min()), high=float(Hh[W < 1].max()), arrays={})
    if hub: hd.update(HUBINFO); hd['start'] = dict(p=[0, hat(0, 25), 25.0], yaw=float(np.pi))
    blob = b''
    for k, a in arr.items(): b = a.tobytes(); hd['arrays'][k] = [len(blob), len(b)]; blob += b
    hj = json.dumps(hd, ensure_ascii=False).encode(); raw = struct.pack('<I', len(hj))+hj+blob; z = zlib.compress(raw, 9); os.makedirs(OUT, exist_ok=True); open(f'{OUT}/f{n:03d}.bin', 'wb').write(struct.pack('<I', len(raw))+z)
    tris = sum(len(glb(k))*len(v) for k, v in pr.items()); print(f"{n:3d} {f['name']} [{f['layout']}/{f['obj']}] {nx*RES:.0f}x{nz*RES:.0f}m verts {len(gv)} tris {len(fc)} props {sum(map(len, pr.values()))} ({tris//1000}k) chests {len(ch)} grass {len(gt)} {len(z)//1024}KB {time.time()-t0:.1f}s", flush=True)
@njit(parallel=True, cache=True)
def _topgrid(st, W, H, x0, z0, r, s):
    o = np.empty(W.shape)
    for i in prange(W.shape[0]):
        for j in range(W.shape[1]): o[i, j] = top(st, W[i, j], H[i, j], x0+i*r, z0+j*r, s)
    return o
HUBINFO = {}
def hub_props(put, hat, avoid):
    P = lambda nm, x, z, yaw=0, s=1.0, solid=True, dy=0: put(nm, x, hat(x, z)+dy, z, np.radians(yaw), s, solid)
    P('h_fountain', 0, 0, 0, 1.0)
    for x, z, y, s in ((-14.5, -13.5, 45, 1.05), (14.5, -13.5, -45, 1.0), (-29.5, 0, 90, 1.0), (29.5, 1, -90, 1.05), (-15, 16.5, 135, .95), (15.5, 16.5, -135, 1.0)): P('h_house', x, z, y, s)
    P('h_forge', -24, 9.5, 120, 1.0); P('m_stall', 23.5, 10, -120, 1.0); P('m_stall', 20.5, 13.2, -145, .95); P('gate', 0, 33.2, 180, 1.35, False); P('great_lantern', 0, -29.5, 0, 1.0); P('gate', 0, -16.4, 0, 1.3, False)
    for a in range(0, 360, 45): P('lamppost', 11.8*np.sin(np.radians(a+22)), 11.8*np.cos(np.radians(a+22)), a+22+90, 1.0)
    for x, z in ((-3.2, 27), (3.2, 27), (-3.0, -20), (3.0, -20)): P('brazier', x, z)
    for x, z, y in ((-8.5, -8.5, 45), (8.5, -8.5, -45), (-8.7, 8.7, 45), (8.7, 8.7, -45)): P('g_planter', x, z, y+90)
    for x, z, s in ((-20.5, -8.5, 1.1), (20.5, -8.5, 1.0), (-8, 19.5, .9), (8.5, 19.5, 1.0), (-29, 9.5, 1.0), (30.5, 9, .9)): P('g_tree', x, z, x*37, s)
    for x, z in ((-21.5, 11.5), (-20.8, 11), (22, 7.5), (26, 11.5), (-27, 5.6)): P('urn', x, z, 0, 1.1)
    HUBINFO.update(spots=dict(smith=[-21.6, hat(-21.6, 7.6), 7.6], shop=[21.3, hat(21.3, 8.6), 8.6], elder=[-4.6, hat(-4.6, 6.0), 6.0], lift=[0, hat(0, 31), 31.0], dummy=[-9.5, hat(-9.5, -1.5), -1.5]))
HUB = dict(n=0, name='첫불', sub='', layout='hub', obj='hub', mood='night', guard='', gname='', affix=[], extra=[], biome=3, style='drop', grass=5000)
if __name__ == '__main__':
    A = [HUB]+floors(); w = [int(a) for a in sys.argv[1:]] or range(101)
    for i in w: bake(A[i])
