"""SDF sculpting core: smooth-blended primitives, procedural surface detail, meshing and baking.
Everything is evaluated analytically, so normal/AO/emission maps are baked straight from the sculpt."""
import numpy as np
from numba import njit, prange

ELL, CONE, BOX, TRI, TORUS, CRYSTAL, SHELL = range(7)
NP = 40   # floats per primitive
NM = 40   # floats per material
# ---------------------------------------------------------------- noise
@njit(cache=True, inline='always', fastmath=True)
def _h(i, j, k, s):
    n = (i * 374761393 + j * 668265263 + k * 1274126177 + s * 974711) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffffff) / 16777215.0

@njit(cache=True, fastmath=True)
def vnoise(x, y, z, s):
    i = int(np.floor(x)); j = int(np.floor(y)); k = int(np.floor(z))
    fx = x - i; fy = y - j; fz = z - k
    ux = fx*fx*fx*(fx*(fx*6-15)+10); uy = fy*fy*fy*(fy*(fy*6-15)+10); uz = fz*fz*fz*(fz*(fz*6-15)+10)
    a = _h(i,j,k,s)*(1-ux)+_h(i+1,j,k,s)*ux; b = _h(i,j+1,k,s)*(1-ux)+_h(i+1,j+1,k,s)*ux
    c = _h(i,j,k+1,s)*(1-ux)+_h(i+1,j,k+1,s)*ux; d = _h(i,j+1,k+1,s)*(1-ux)+_h(i+1,j+1,k+1,s)*ux
    return ((a*(1-uy)+b*uy)*(1-uz)+(c*(1-uy)+d*uy)*uz)*2-1

@njit(cache=True, fastmath=True)
def fbm(x, y, z, s, o):
    a = 0.5; r = 0.0
    for q in range(o):
        r += a*vnoise(x, y, z, s+q); x = x*2.03+17.1; y = y*2.03+3.7; z = z*2.03+9.2; a *= 0.5
    return r

@njit(cache=True, fastmath=True)
def worley(x, y, z, s):
    i = int(np.floor(x)); j = int(np.floor(y)); k = int(np.floor(z))
    f1 = 9.0; f2 = 9.0; ci = 0; cj = 0; ck = 0
    for a in range(-1, 2):
        for b in range(-1, 2):
            for c in range(-1, 2):
                q = i+a; r = j+b; t = k+c
                dx = q+0.15+0.7*_h(q,r,t,s)-x; dy = r+0.15+0.7*_h(q,r,t,s+1)-y; dz = t+0.15+0.7*_h(q,r,t,s+2)-z
                d = dx*dx+dy*dy+dz*dz
                if d < f1: f2 = f1; f1 = d; ci = q; cj = r; ck = t
                elif d < f2: f2 = d
    return np.sqrt(f1), np.sqrt(f2), _h(ci, cj, ck, s+7)

@njit(cache=True, inline='always', fastmath=True)
def sst(a, b, x):
    t = (x-a)/(b-a)
    t = 0.0 if t < 0 else (1.0 if t > 1 else t)
    return t*t*(3-2*t)

# ---------------------------------------------------------------- primitives
@njit(cache=True, fastmath=True)
def dprim(q, x, y, z):
    t = int(q[0])
    if t == 1:  # round cone a->b, optional flattening
        ax = q[6]; ay = q[7]; az = q[8]; bx = q[9]-ax; by = q[10]-ay; bz = q[11]-az
        px = x-ax; py = y-ay; pz = z-az; r1 = q[12]; r2 = q[13]; fl = q[23]
        if fl > 1.0:
            c = (px*q[24]+py*q[25]+pz*q[26])*(fl-1)
            px += c*q[24]; py += c*q[25]; pz += c*q[26]
        l2 = bx*bx+by*by+bz*bz+1e-12; rr = r1-r2; a2 = l2-rr*rr
        if a2 < 1e-9:
            if r1 > r2: d = np.sqrt(px*px+py*py+pz*pz)-r1
            else: d = np.sqrt((px-bx)**2+(py-by)**2+(pz-bz)**2)-r2
        else:
            il = 1.0/l2; yy = px*bx+py*by+pz*bz; zz = yy-l2
            u = px*l2-bx*yy; v = py*l2-by*yy; w = pz*l2-bz*yy
            x2 = u*u+v*v+w*w; y2 = yy*yy*l2; z2 = zz*zz*l2
            k = np.sign(rr)*rr*rr*x2
            if np.sign(zz)*a2*z2 > k: d = np.sqrt(x2+z2)*il-r2
            elif np.sign(yy)*a2*y2 < k: d = np.sqrt(x2+y2)*il-r1
            else: d = (np.sqrt(x2*a2*il)+yy*rr)*il-r1
        return d/fl if fl > 1.0 else d
    if t == 3:  # triangle slab a,b,c thickness r
        ax=q[6];ay=q[7];az=q[8]; bx=q[9];by=q[10];bz=q[11]; cx=q[14];cy=q[15];cz=q[16]
        e0x=bx-ax;e0y=by-ay;e0z=bz-az; e1x=cx-bx;e1y=cy-by;e1z=cz-bz; e2x=ax-cx;e2y=ay-cy;e2z=az-cz
        p0x=x-ax;p0y=y-ay;p0z=z-az; p1x=x-bx;p1y=y-by;p1z=z-bz; p2x=x-cx;p2y=y-cy;p2z=z-cz
        nx=e0y*e2z-e0z*e2y; ny=e0z*e2x-e0x*e2z; nz=e0x*e2y-e0y*e2x
        s0=(e0y*nz-e0z*ny)*p0x+(e0z*nx-e0x*nz)*p0y+(e0x*ny-e0y*nx)*p0z
        s1=(e1y*nz-e1z*ny)*p1x+(e1z*nx-e1x*nz)*p1y+(e1x*ny-e1y*nx)*p1z
        s2=(e2y*nz-e2z*ny)*p2x+(e2z*nx-e2x*nz)*p2y+(e2x*ny-e2y*nx)*p2z
        if np.sign(s0)+np.sign(s1)+np.sign(s2) < 2.0:
            m = 1e18
            for (ex,ey,ez,px,py,pz) in ((e0x,e0y,e0z,p0x,p0y,p0z),(e1x,e1y,e1z,p1x,p1y,p1z),(e2x,e2y,e2z,p2x,p2y,p2z)):
                h=(ex*px+ey*py+ez*pz)/(ex*ex+ey*ey+ez*ez+1e-12); h=min(1.0,max(0.0,h))
                m=min(m,(ex*h-px)**2+(ey*h-py)**2+(ez*h-pz)**2)
            return np.sqrt(m)-q[12]
        g=nx*p0x+ny*p0y+nz*p0z
        return abs(g)/np.sqrt(nx*nx+ny*ny+nz*nz+1e-18)-q[12]
    # local frame types
    px = x-q[6]; py = y-q[7]; pz = z-q[8]
    lx = q[14]*px+q[15]*py+q[16]*pz; ly = q[17]*px+q[18]*py+q[19]*pz; lz = q[20]*px+q[21]*py+q[22]*pz
    if t == 0:
        a = lx/q[9]; b = ly/q[10]; c = lz/q[11]
        k0 = np.sqrt(a*a+b*b+c*c); a /= q[9]; b /= q[10]; c /= q[11]
        k1 = np.sqrt(a*a+b*b+c*c)
        if k1 < 1e-6: return -min(q[9], q[10], q[11])
        return k0*(k0-1)/k1
    if t == 2:
        r = q[12]
        a = abs(lx)-q[9]+r; b = abs(ly)-q[10]+r; c = abs(lz)-q[11]+r
        m = max(a, b, c); a = max(a, 0.0); b = max(b, 0.0); c = max(c, 0.0)
        return np.sqrt(a*a+b*b+c*c)+min(m, 0.0)-r
    if t == 4:
        a = np.sqrt(lx*lx+lz*lz)-q[9]
        return np.sqrt(a*a+ly*ly)-q[12]
    if t == 5:  # crystal: base at centre, grows along +y, length q10, radius q9, tip fraction q12
        L = q[10]; R = q[9]; tf = q[12]; ang0 = q[13]
        d = -ly - R*0.3
        th = np.arctan2(R, L*tf); ct = np.cos(th); st = np.sin(th)
        for i in range(6):
            an = ang0+i*1.0471975512; e = R*(1.0+0.22*np.sin(i*2.4+ang0*5))
            c = lx*np.cos(an)+lz*np.sin(an)
            d = max(d, c*0.996-ly*0.087*(-1.0)*0 - e*0.996)
            d = max(d, (c)*ct+(ly-L)*st)
        return d
    if t == 6:  # open shell along -y : ra top, rb bottom, len, thickness, pow, folds, foldamp, ragged, arc
        L = q[10]; s = -ly/L; sc = min(1.0, max(0.0, s)); th = q[12]
        ang = np.arctan2(lx, lz); rr = np.sqrt(lx*lx+lz*lz)
        R = q[9]+(q[11]-q[9])*sc**q[27]
        R += q[29]*sc*np.sin(ang*q[28]+1.3*np.sin(ang*2.0+q[13]))
        slope = abs(q[11]-q[9])/L; d = abs(rr-R)/np.sqrt(1+slope*slope)-th
        hem = L*(1-q[30]*(0.5+0.5*np.sin(ang*7+q[13]))*(0.6+0.4*np.sin(ang*17+2)))
        d = max(d, ly-th, -ly-hem)
        if q[31] < 3.1: d = max(d, (abs(ang)-q[31])*max(rr, 0.02))
        return d*0.8
    return 1e9

@njit(cache=True, inline='always', fastmath=True)
def axial(q, x, y, z):
    """(u in metres along primitive axis, arc length around it, u normalised)"""
    t = int(q[0])
    if t == 1:
        bx=q[9]-q[6];by=q[10]-q[7];bz=q[11]-q[8]; L=np.sqrt(bx*bx+by*by+bz*bz)+1e-9; bx/=L;by/=L;bz/=L
    elif t == 3:
        return 0.0, 0.0, 0.0
    else:
        L = q[10]*(1.0 if t >= 5 else 2.0) if t != 0 else 2*q[10]
        s = -1.0 if t == 6 else 1.0
        bx=q[17]*s;by=q[18]*s;bz=q[19]*s
    px=x-q[6];py=y-q[7];pz=z-q[8]
    u=px*bx+py*by+pz*bz; px-=bx*u;py-=by*u;pz-=bz*u
    # perpendicular reference
    if abs(by) < 0.9: rx=bz;ry=0.0;rz=-bx
    else: rx=1.0;ry=0.0;rz=0.0
    k=rx*bx+ry*by+rz*bz; rx-=bx*k;ry-=by*k;rz-=bz*k; n=np.sqrt(rx*rx+ry*ry+rz*rz)+1e-9; rx/=n;ry/=n;rz/=n
    sx=by*rz-bz*ry; sy=bz*rx-bx*rz; sz=bx*ry-by*rx
    a=px*rx+py*ry+pz*rz; b=px*sx+py*sy+pz*sz
    r=np.sqrt(a*a+b*b)
    if t == 0 or t == 2: un = u/L+0.5
    else: un = u/L
    return u, np.arctan2(b, a)*max(r, 1e-4), un

# ---------------------------------------------------------------- surface detail
@njit(cache=True, fastmath=True)
def layer(ty, f, x, y, z, q, sd):
    """returns (height, mask)"""
    if ty == 1:
        return fbm(x*f, y*f, z*f, sd, 4), 0.0
    if ty == 2:
        w = 0.25*vnoise(x*f*.7, y*f*.7, z*f*.7, sd+3)
        a, b, c = worley(x*f+w, y*f+w, z*f-w, sd)
        g = sst(0.0, 0.32, b-a)
        return g*0.75+0.25*(1-min(1.0, a*a))-0.6+0.12*(c-.5), 1-g
    if ty == 4:
        w = 0.45*vnoise(x*f*1.6, y*f*1.6, z*f*1.6, sd+3); w2 = 0.45*vnoise(x*f*1.6+9, y*f*1.6, z*f*1.6, sd+4)
        a, b, c = worley(x*f+w, y*f+w2, z*f-w, sd)
        m = 1-sst(0.0, 0.11, b-a); m2 = 1-sst(0.0, 0.32, b-a)
        return -m*0.75-m2*0.25+0.10*(c-.5), m
    if ty == 5:
        a, b, c = worley(x*f, y*f, z*f, sd)
        n1 = c*6.283; n2 = (c*17.0 % 1.0)*2-1
        return 0.8*(np.sin(n1)*(x*f-np.floor(x*f)-.5)+np.cos(n1)*(z*f-np.floor(z*f)-.5)+n2*(y*f-np.floor(y*f)-.5))*min(1.0,(b-a)*3), 0.0
    if ty == 7:
        a, b, c = worley(x*f, y*f, z*f, sd)
        return -max(0.0, 1-(a/0.62)**2)*c, 0.0
    if ty == 10:
        v = y*f+0.9*fbm(x*f*.35, y*f*.35, z*f*.35, sd, 3); k = np.floor(v); g = v-k
        return sst(0.0, 0.28, g)*(1-sst(0.72, 1.0, g))*(0.6+0.4*_h(int(k), 3, 5, sd))-0.4, 1-sst(0.0, 0.2, g)
    u, v, un = axial(q, x, y, z)
    if ty == 3:   # fibres / bark along the limb
        px = x*f; py = y*f; pz = z*f
        c = np.cos(v*f+0.8*vnoise(px*.4, py*.4, pz*.4, sd+5)); 
        n = vnoise(v*f+1.2*vnoise(px*.3, py*.3, pz*.3, sd+9), u*f*0.13, 0.0+sd*3.1, sd)
        n2 = vnoise(v*f*2.3, u*f*0.3, 7.0, sd+1)
        return 0.75*(1-abs(n)*2)+0.25*n2-0.2, sst(0.55, 0.8, abs(n))
    if ty == 6:   # fur: clumped strands
        w = 1.4*vnoise(x*f*.13, y*f*.13, z*f*.13, sd+2)
        n = vnoise(v*f+w*2, u*f*0.16+w, 1.0, sd); n2 = vnoise(v*f*2.7+w*3, u*f*0.3, 5.0, sd+4)
        cl = vnoise(v*f*.33+w, u*f*0.10, 3.0, sd+8)
        return 0.45*(1-2*abs(n))+0.3*n2+0.5*cl-0.1, sst(0.4, 0.8, abs(n))
    if ty == 8:   # overlapping shingles: feathers, scales, plates
        uu = u*f; row = np.floor(uu); fu = uu-row
        best = 0.0
        vv = v*f*0.9+0.5*(row % 2); fv = vv-np.floor(vv)
        e = 1-0.75*(2*fv-1)**2
        if fu > e:
            row += 1; vv = v*f*0.9+0.5*(row % 2); fv = vv-np.floor(vv); fu -= 1
        hh = 0.30+0.7*max(0.0, fu)
        rib = 1-sst(0.0, 0.10, abs(fv-0.5)); ed = 1-sst(0.0, 0.10, abs(0-(fu-e)) ) if fu >= 0 else 0.0
        return hh-0.5+0.10*rib-0.25*sst(0.36, 0.5, abs(fv-0.5)), max(0.0, 1-sst(0.0, 0.25, fu+0.0)) if fu >= 0 else 1.0
    if ty == 9:   # rings around the limb
        s = np.sin(u*f*6.2832+0.5*vnoise(x*f, y*f, z*f, sd))
        return 0.5*(1-(1-abs(s))**2)-0.3, 1-sst(0.0, 0.35, abs(s))
    return 0.0, 0.0

@njit(cache=True, fastmath=True)
def detail(M, m, q, x, y, z, minwl):
    d = 0.0; cr = 0.0; hsum = 0.0
    for l in range(3):
        o = 20+l*3; ty = int(M[m, o])
        if ty == 0: break
        f = M[m, o+1]; a = M[m, o+2]
        if 1.0/f < minwl: continue
        h, k = layer(ty, f, x, y, z, q, 11+l*13+m)
        d += h*a
        if l == 0: hsum = h
        if ty in (4, 10, 2) and k > cr: cr = k
    return d, cr, hsum

# ---------------------------------------------------------------- field
@njit(cache=True, inline='always', fastmath=True)
def _blk(B, x, y, z):
    i = int((x-B[0])/B[3]); j = int((y-B[1])/B[3]); k = int((z-B[2])/B[3])
    nx = int(B[4]); ny = int(B[5]); nz = int(B[6])
    i = min(nx-1, max(0, i)); j = min(ny-1, max(0, j)); k = min(nz-1, max(0, k))
    return (i*ny+j)*nz+k

@njit(cache=True, fastmath=True)
def field(P, M, B, bs, bl, x, y, z, minwl, want):
    """returns d, primA, primB, mix, crack, layerheight"""
    b = _blk(B, x, y, z)
    tot = 1e9; ta = 0; tb = 0; tm = 0.0
    cur = 1e9; ca = 0; cb = 0; cm = 0.0; cg = -1; gk = 0.004
    for n in range(bs[b], bs[b+1]):
        i = bl[n]; q = P[i]; g = int(q[2])
        if g != cg:
            if cg >= 0:
                k = gk; h = max(k-abs(tot-cur), 0.0)/k; dd = min(tot, cur)-h*h*k*0.25
                if cur < tot: tot = dd; ta = ca; tb = cb; tm = cm
                else: tot = dd
            cg = g; cur = 1e9; cm = 0.0; gk = max(q[32], 1e-4)
        d = dprim(q, x, y, z); k = q[3]; op = int(q[4])
        if op == 1:
            h = max(k-abs(-d-cur), 0.0)/k; cur = max(cur, -d)+h*h*k*0.25
            if -d > cur-k*0.3 and q[5] >= 0: ca = i
        else:
            h = max(k-abs(d-cur), 0.0)/k; dd = min(d, cur)-h*h*k*0.25
            if d < cur: cb = ca if cur < 1e8 else i; ca = i; cm = 0.5*h
            elif 0.5*h > cm: cb = i; cm = 0.5*h
            cur = dd
    if cg >= 0:
        k = gk; h = max(k-abs(tot-cur), 0.0)/k; dd = min(tot, cur)-h*h*k*0.25
        if cur < tot: ta = ca; tb = cb; tm = cm
        tot = dd
    cr = 0.0; lh = 0.0
    if want > 0 and tot < 0.25 and tot > -0.25:
        ma = int(P[ta, 5]); d1, c1, h1 = detail(M, ma, P[ta], x, y, z, minwl)
        if tm > 0.02:
            mb = int(P[tb, 5]); d2, c2, h2 = detail(M, mb, P[tb], x, y, z, minwl)
            d1 = d1*(1-tm)+d2*tm; c1 = c1*(1-tm)+c2*tm; h1 = h1*(1-tm)+h2*tm
        tot -= d1; cr = c1; lh = h1
    return tot, ta, tb, tm, cr, lh

@njit(cache=True, parallel=True, fastmath=True)
def build_blocks(P, B, margin):
    nx = int(B[4]); ny = int(B[5]); nz = int(B[6]); n = nx*ny*nz; N = P.shape[0]
    R = B[3]*0.8661
    keep = np.zeros((n, N), np.uint8)
    for b in prange(n):
        i = b//(ny*nz); j = (b//nz) % ny; k = b % nz
        x = B[0]+(i+.5)*B[3]; y = B[1]+(j+.5)*B[3]; z = B[2]+(k+.5)*B[3]
        ds = np.empty(N); mn = 1e9
        for q in range(N):
            ds[q] = dprim(P[q], x, y, z)
            if int(P[q, 4]) == 0: mn = min(mn, ds[q])
        for q in range(N):
            if ds[q]-1.35*R < max(mn, 0.0)*1.0+1.35*R+margin+P[q, 3]: keep[b, q] = 1
    return keep

@njit(cache=True, parallel=True, fastmath=True)
def grid_eval(P, M, B, bs, bl, o, h, nx, ny, nz, minwl):
    out = np.full((nx, ny, nz), 1.0, np.float32); S = 4
    cx = (nx+S-1)//S; cy = (ny+S-1)//S; cz = (nz+S-1)//S
    for i in prange(cx):
        for j in range(cy):
            for k in range(cz):
                x = o[0]+(i*S+1.5)*h; y = o[1]+(j*S+1.5)*h; z = o[2]+(k*S+1.5)*h
                d = field(P, M, B, bs, bl, x, y, z, minwl, 0)[0]
                full = abs(d) < h*S*1.9+0.03
                for a in range(i*S, min(nx, i*S+S)):
                    for b in range(j*S, min(ny, j*S+S)):
                        for c in range(k*S, min(nz, k*S+S)):
                            if full: out[a,b,c] = field(P, M, B, bs, bl, o[0]+a*h, o[1]+b*h, o[2]+c*h, minwl, 1)[0]
                            else: out[a,b,c] = d
    return out

@njit(cache=True, parallel=True, fastmath=True)
def snap(P, M, B, bs, bl, V, N, minwl, rng):
    out = V.copy()
    for i in prange(V.shape[0]):
        x, y, z = V[i]; t = 0.0
        for it in range(6):
            d = field(P, M, B, bs, bl, x+N[i,0]*t, y+N[i,1]*t, z+N[i,2]*t, minwl, 1)[0]
            t -= d*0.7
            t = max(-rng, min(rng, t))
        out[i,0] = x+N[i,0]*t; out[i,1] = y+N[i,1]*t; out[i,2] = z+N[i,2]*t
    return out

@njit(cache=True, parallel=True, fastmath=True)
def raster(uv, F, W, H):
    tri = np.full((H, W), -1, np.int32); bc = np.zeros((H, W, 3), np.float32)
    for f in range(F.shape[0]):
        a = uv[F[f,0]]; b = uv[F[f,1]]; c = uv[F[f,2]]
        ax=a[0]*W-.5; ay=a[1]*H-.5; bx=b[0]*W-.5; by=b[1]*H-.5; cx=c[0]*W-.5; cy=c[1]*H-.5
        den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(den) < 1e-12: continue
        for y in range(max(0,int(min(ay,by,cy))-1), min(H-1,int(max(ay,by,cy))+2)+1):
            for x in range(max(0,int(min(ax,bx,cx))-1), min(W-1,int(max(ax,bx,cx))+2)+1):
                u=((by-cy)*(x-cx)+(cx-bx)*(y-cy))/den; v=((cy-ay)*(x-cx)+(ax-cx)*(y-cy))/den; w=1-u-v
                e = min(u, v, w)
                if e >= -0.0001 or (e > -0.6 and tri[y,x] < 0 and e*np.sqrt(abs(den)) > -1.1):
                    if e < 0:
                        u=max(u,0.);v=max(v,0.);w=max(w,0.);s=u+v+w;u/=s;v/=s;w/=s
                    tri[y,x]=f; bc[y,x,0]=u; bc[y,x,1]=v; bc[y,x,2]=w
    return tri, bc

@njit(cache=True, parallel=True, fastmath=True)
def bake(P, M, B, bs, bl, V, N, T, F, tri, bc, vox, aoscale, seed):
    """per texel: normal (tangent space), albedo, orm, emission"""
    H, W = tri.shape
    nm = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W, 3), np.float32)
    orm = np.zeros((H, W, 3), np.float32); em = np.zeros((H, W, 3), np.float32)
    for yy in prange(H):
        for xx in range(W):
            f = tri[yy, xx]
            if f < 0: continue
            i0=F[f,0]; i1=F[f,1]; i2=F[f,2]; u=bc[yy,xx,0]; v=bc[yy,xx,1]; w=bc[yy,xx,2]
            p = V[i0]*u+V[i1]*v+V[i2]*w
            n = N[i0]*u+N[i1]*v+N[i2]*w
            t = T[i0,:3]*u+T[i1,:3]*v+T[i2,:3]*w
            s = T[i0,3]
            nl = np.sqrt((n*n).sum())+1e-9; un = n/nl
            q = 0.0
            for it in range(7):
                d = field(P,M,B,bs,bl,p[0]+un[0]*q,p[1]+un[1]*q,p[2]+un[2]*q,0.0,1)[0]
                q -= d*0.75; q = max(-5*vox, min(5*vox, q))
            x=p[0]+un[0]*q; y=p[1]+un[1]*q; z=p[2]+un[2]*q
            _, ta, tb, tm, cr, lh = field(P,M,B,bs,bl,x,y,z,0.0,1)
            e = vox*0.22
            a1=field(P,M,B,bs,bl,x+e,y-e,z-e,0.0,1)[0]; a2=field(P,M,B,bs,bl,x-e,y-e,z+e,0.0,1)[0]
            a3=field(P,M,B,bs,bl,x-e,y+e,z-e,0.0,1)[0]; a4=field(P,M,B,bs,bl,x+e,y+e,z+e,0.0,1)[0]
            gx=a1-a2-a3+a4; gy=-a1-a2+a3+a4; gz=-a1+a2-a3+a4
            g=np.sqrt(gx*gx+gy*gy+gz*gz)+1e-12; gx/=g;gy/=g;gz/=g
            if gx*un[0]+gy*un[1]+gz*un[2] < -0.2: gx=un[0];gy=un[1];gz=un[2]
            # curvature on the macro form
            E = vox*1.6; c0=field(P,M,B,bs,bl,x,y,z,0.0,0)[0]; lap = -6*c0
            for o in range(3):
                for sg in (-1.0, 1.0):
                    lap += field(P,M,B,bs,bl,x+(E*sg if o==0 else 0),y+(E*sg if o==1 else 0),z+(E*sg if o==2 else 0),0.0,0)[0]
            curv = lap/E
            # ambient occlusion
            occ = 0.0; sc = 1.0
            for o in range(6):
                hh = aoscale*(0.02+0.075*o+0.02*o*o)
                dd = field(P,M,B,bs,bl,x+un[0]*hh,y+un[1]*hh,z+un[2]*hh,0.0,0)[0]-c0
                occ += max(0.0, hh-dd)*sc/hh*0.42; sc *= 0.72
            ao = max(0.06, min(1.0, 1-occ)); ao = ao**1.15
            # tangent space (mirrors the engine's vertex-interpolated basis)
            b0=(np.cross(N[i0],T[i0,:3])*T[i0,3])*u+(np.cross(N[i1],T[i1,:3])*T[i1,3])*v+(np.cross(N[i2],T[i2,:3])*T[i2,3])*w
            m00=t[0];m10=t[1];m20=t[2];m01=b0[0];m11=b0[1];m21=b0[2];m02=n[0];m12=n[1];m22=n[2]
            det=m00*(m11*m22-m12*m21)-m01*(m10*m22-m12*m20)+m02*(m10*m21-m11*m20)
            if abs(det) < 1e-9: det = 1e-9
            nx=((m11*m22-m12*m21)*gx+(m02*m21-m01*m22)*gy+(m01*m12-m02*m11)*gz)/det
            ny=((m12*m20-m10*m22)*gx+(m00*m22-m02*m20)*gy+(m02*m10-m00*m12)*gz)/det
            nz=((m10*m21-m11*m20)*gx+(m01*m20-m00*m21)*gy+(m00*m11-m01*m10)*gz)/det
            g=np.sqrt(nx*nx+ny*ny+nz*nz)+1e-12
            nm[yy,xx,0]=nx/g; nm[yy,xx,1]=ny/g; nm[yy,xx,2]=max(nz/g,0.05)
            # material
            r0=0.;r1=0.;r2=0.;ro=0.;me=0.;e0=0.;e1=0.;e2=0.
            for side in range(2):
                wt = (1-tm) if side == 0 else tm
                if wt < 0.01: continue
                m = int(P[ta if side == 0 else tb, 5]); K = M[m]
                nz1 = fbm(x*K[6],y*K[6],z*K[6],m*7+seed,4); mixv = sst(-0.25+K[33], 0.3+K[33], nz1)
                big = fbm(x*2.1,y*2.1,z*2.1,m*5+seed+90,3)
                fine = fbm(x*K[6]*9,y*K[6]*9,z*K[6]*9,m*3+seed+40,2)
                cavv = min(1.0, max(0.0, 0.5+lh*1.1)); cav = 1-K[10]*(1-cavv)
                if K[10] > 0: cav *= 1-0.65*K[10]*cr
                edge = min(1.0, max(0.0, curv*0.55-0.10))*K[14]; pit = min(1.0, max(0.0, -curv*0.8))
                gr = 1.0 if K[29] <= 0 else 1-K[30]*(1-sst(K[31], K[31]+K[29], y))
                c0_=K[0]*(1-mixv)+K[3]*mixv; c1_=K[1]*(1-mixv)+K[4]*mixv; c2_=K[2]*(1-mixv)+K[5]*mixv
                br = (1+0.22*big+0.18*fine)*cav*gr*(1-0.45*pit)*(0.42+0.58*ao)
                c0_=c0_*br*(1-edge)+K[11]*edge; c1_=c1_*br*(1-edge)+K[12]*edge; c2_=c2_*br*(1-edge)+K[13]*edge
                r0+=wt*c0_; r1+=wt*c1_; r2+=wt*c2_
                ro+=wt*min(1.0,max(0.06,K[7]+0.16*fine+0.18*(1-cavv)-0.22*edge*K[8])); me+=wt*K[8]*(1-0.5*pit)
                md=int(K[18]); em_ = 1.0
                if md == 1: em_ = cr*cr*0.8
                elif md == 2: em_ = sst(0.12, 0.34, fbm(x*K[19],y*K[19],z*K[19],m+77,3))
                elif md == 3: em_ = max(0.0, 0.10+0.7*pit+0.25*fine)
                elif md == 4: em_ = max(0.0, 0.5+lh)*0.9
                e0+=wt*K[15]*em_; e1+=wt*K[16]*em_; e2+=wt*K[17]*em_
            al[yy,xx,0]=r0;al[yy,xx,1]=r1;al[yy,xx,2]=r2
            orm[yy,xx,0]=ao;orm[yy,xx,1]=ro;orm[yy,xx,2]=me
            em[yy,xx,0]=e0;em[yy,xx,1]=e1;em[yy,xx,2]=e2
    return nm, al, orm, em

@njit(cache=True, parallel=True, fastmath=True)
def vertex_shade(P, M, B, bs, bl, V, N, aoscale, seed):
    """AO + tint per vertex, for tiling-texture props"""
    out = np.zeros((V.shape[0], 5), np.float32)
    for i in prange(V.shape[0]):
        x,y,z=V[i]; c0,ta,tb,tm,cr,lh=field(P,M,B,bs,bl,x,y,z,0.0,1); occ=0.0; sc=1.0
        for o in range(6):
            hh=aoscale*(0.03+0.09*o+0.03*o*o)
            dd=field(P,M,B,bs,bl,x+N[i,0]*hh,y+N[i,1]*hh,z+N[i,2]*hh,0.0,0)[0]
            occ+=max(0.0,hh-dd)*sc/hh*0.40; sc*=0.75
        m=int(P[ta,5]); K=M[m]; nz=fbm(x*K[6],y*K[6],z*K[6],m*7+seed,4); mv=sst(-0.25+K[33],0.3+K[33],nz)
        ao=max(0.1,min(1.0,1-occ))
        for c in range(3): out[i,c]=(K[c]*(1-mv)+K[3+c]*mv)*(1+0.25*nz)
        out[i,3]=ao; out[i,4]=m
    return out

@njit(cache=True, parallel=True, fastmath=True)
def prim_dists(P, V):
    n=V.shape[0]; m=P.shape[0]; D=np.empty((n,m),np.float32); U=np.empty((n,m),np.float32)
    for i in prange(n):
        for j in range(m):
            D[i,j]=dprim(P[j],V[i,0],V[i,1],V[i,2]); U[i,j]=axial(P[j],V[i,0],V[i,1],V[i,2])[2]
    return D,U
