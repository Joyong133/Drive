"""Animation authoring: euler key poses, two-bone IK, spring follow-through -> sampled tracks."""
import numpy as np, math
FPS = 30
sin, cos, pi = math.sin, math.cos, math.pi
TAU = 2*pi
def qeul(x, y, z):
    x, y, z = [math.radians(a)/2 for a in (x, y, z)]
    qx = np.array([sin(x), 0, 0, cos(x)]); qy = np.array([0, sin(y), 0, cos(y)]); qz = np.array([0, 0, sin(z), cos(z)])
    return qmul(qmul(qy, qx), qz)
def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return np.array([aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz])
def qrot(q, v):
    u = q[:3]; return v+2*np.cross(u, np.cross(u, v)+q[3]*v)
def qinv(q): return q*np.array([-1, -1, -1, 1])
def qft(a, b):
    """shortest rotation taking direction a to b"""
    a = a/(np.linalg.norm(a)+1e-12); b = b/(np.linalg.norm(b)+1e-12); d = np.dot(a, b)
    if d < -0.99999:
        ax = np.cross(a, [1, 0, 0]); ax = ax if np.linalg.norm(ax) > 1e-3 else np.cross(a, [0, 1, 0]); ax /= np.linalg.norm(ax); return np.array([*ax, 0.0])
    q = np.array([*np.cross(a, b), 1+d]); return q/np.linalg.norm(q)
def ease(k, t):
    if k == 'lin': return t
    if k == 'in': return t*t*t
    if k == 'in2': return t*t
    if k == 'out': return 1-(1-t)**3
    if k == 'back': c = 1.9; return 1+(c+1)*(t-1)**3+c*(t-1)**2
    if k == 'hold': return 0.0 if t < 1 else 1.0
    return t*t*(3-2*t)
def lerp_pose(a, b, t):
    out = {}
    for c in set(a) | set(b):
        A = a.get(c, {}); B = b.get(c, {}); out[c] = {}
        for k in set(A) | set(B):
            z = (1, 1, 1) if c == 'scl' else (0, 0, 0)
            out[c][k] = tuple(p*(1-t)+q*t for p, q in zip(A.get(k, z), B.get(k, z)))
    return out
def add_pose(a, b, w=1.0):
    out = {c: dict(d) for c, d in a.items()}
    for c, d in b.items():
        o = out.setdefault(c, {})
        for k, v in d.items():
            if c == 'scl': o[k] = tuple(p*(1+(q-1)*w) for p, q in zip(o.get(k, (1, 1, 1)), v))
            else: o[k] = tuple(p+q*w for p, q in zip(o.get(k, (0, 0, 0)), v))
    return out
def P(pos=None, ik=None, scl=None, **rot):
    """pose shorthand; '_L' suffix -> '.L'"""
    fx = lambda d: {k.replace('_L', '.L').replace('_R', '.R'): v for k, v in (d or {}).items()}
    return dict(rot=fx(rot), pos=fx(pos), ik=fx(ik), scl=fx(scl))
def flip(p):
    sw = lambda n: n.replace('.L', '.#').replace('.R', '.L').replace('.#', '.R')
    return dict(rot={sw(k): (v[0], -v[1], -v[2]) for k, v in p.get('rot', {}).items()}, pos={sw(k): (-v[0], v[1], v[2]) for k, v in p.get('pos', {}).items()},
                ik={sw(k): (-v[0], v[1], v[2]) for k, v in p.get('ik', {}).items()}, scl={sw(k): v for k, v in p.get('scl', {}).items()})
def keys(*ks):
    """ks: (time 0..1, pose, ease into this key)"""
    def f(t):
        if t <= ks[0][0]: return ks[0][1]
        for a, b in zip(ks, ks[1:]):
            if t <= b[0]: return lerp_pose(a[1], b[1], ease(b[2] if len(b) > 2 else 's', (t-a[0])/(b[0]-a[0])))
        return ks[-1][1]
    return f
def osc(t, f=1, ph=0.0): return sin(TAU*(f*t+ph))

class Rig:
    def __init__(s, sc):
        s.sc = sc; s.names = [b[0] for b in sc.bones]; s.ix = sc.bidx; s.par = [b[1] for b in sc.bones]; s.rest = np.array([b[2] for b in sc.bones]); s.legs = {}; s.soft = []
        s.off = np.array([s.rest[i]-(s.rest[p] if p >= 0 else 0) for i, p in enumerate(s.par)])
    def leg(s, name, hip, knee, ankle, pole=(0, 0, 1), keep=True):
        """two-bone IK chain; ik offsets are relative to the ankle rest position in model space"""
        s.legs[name] = (s.ix[hip], s.ix[knee], s.ix[ankle], np.array(pole, float), keep)
    def spring(s, chain, stiff=60, damp=9, amt=1.0, grav=0.0): s.soft.append(([s.ix[c] for c in chain], stiff, damp, amt, grav))
    def solve(s, pose):
        n = len(s.names); lq = np.tile([0., 0, 0, 1], (n, 1)); lx = np.zeros((n, 3)); sc = np.ones((n, 3))
        for k, v in pose.get('rot', {}).items():
            if k in s.ix: lq[s.ix[k]] = qeul(*v)
        for k, v in pose.get('pos', {}).items():
            if k in s.ix: lx[s.ix[k]] = v
        for k, v in pose.get('scl', {}).items():
            if k in s.ix: sc[s.ix[k]] = v
        gq = np.zeros((n, 4)); gx = np.zeros((n, 3))
        def fk(i):
            p = s.par[i]
            if p < 0: gq[i] = lq[i]; gx[i] = s.off[i]+lx[i]
            else: gq[i] = qmul(gq[p], lq[i]); gx[i] = gx[p]+qrot(gq[p], (s.off[i]+lx[i])*sc[p])
        for i in range(n): fk(i)
        for nm, (h, k, a, pole, keep) in s.legs.items():
            if nm not in pose.get('ik', {}) and not pose.get('plant', True): continue
            tgt = s.rest[a]+np.array(pose.get('ik', {}).get(nm, (0, 0, 0))); 
            l1 = np.linalg.norm(s.off[k]); l2 = np.linalg.norm(s.off[a]); H = gx[h]; d = tgt-H; L = np.linalg.norm(d); Lc = min(max(L, abs(l1-l2)*1.02+1e-4), (l1+l2)*0.9995); dn = d/(L+1e-9)
            ca = (l1*l1+Lc*Lc-l2*l2)/(2*l1*Lc); sa = math.sqrt(max(0, 1-ca*ca)); pd = pole-dn*np.dot(pole, dn); pd /= np.linalg.norm(pd)+1e-9
            K = H+dn*l1*ca+pd*l1*sa; A = H+dn*Lc; ph = s.par[h]
            pgq = gq[ph] if ph >= 0 else np.array([0, 0, 0, 1.])
            # swing + consistent twist via full basis
            def basis(y, z):
                y = y/np.linalg.norm(y); x = np.cross(y, z); x /= np.linalg.norm(x)+1e-12; return np.stack([x, y, np.cross(x, y)], 1)
            def m2q(m):
                t = np.trace(m)
                if t > 0: r = math.sqrt(1+t)*2; q = [(m[2, 1]-m[1, 2])/r, (m[0, 2]-m[2, 0])/r, (m[1, 0]-m[0, 1])/r, r/4]
                else:
                    i = int(np.argmax(np.diag(m))); j = (i+1) % 3; kk = (i+2) % 3; r = math.sqrt(max(1e-12, 1+m[i, i]-m[j, j]-m[kk, kk]))*2; q = [0]*4; q[i] = r/4; q[j] = (m[j, i]+m[i, j])/r; q[kk] = (m[kk, i]+m[i, kk])/r; q[3] = (m[kk, j]-m[j, kk])/r
                q = np.array(q); return q/np.linalg.norm(q)
            rK = s.rest[k]-s.rest[h]; rA = s.rest[a]-s.rest[k]; rn = np.cross(rA, rK) if np.linalg.norm(np.cross(rA, rK)) > 1e-3*l1*l2 else np.cross(rK, pole)
            rn = rn if np.dot(rn, np.cross(rK, pole)) >= 0 else -rn
            wn = np.cross(K-H, pd) if sa > 1e-3 else np.cross(dn, pole)
            gq[h] = m2q(basis(K-H, wn) @ basis(rK, rn).T); gq[k] = m2q(basis(A-K, wn) @ basis(rA, rn).T)
            lq[h] = qmul(qinv(pgq), gq[h]); lq[k] = qmul(qinv(gq[h]), gq[k])
            if keep: lq[a] = qmul(qinv(gq[k]), lq[a])
            for i in range(n):
                p = i; hit = False
                while p >= 0:
                    if p == h: hit = True; break
                    p = s.par[p]
                if hit: fk(i)
        return lq, lx, sc, gq, gx
    def clip(s, name, dur, fn, loop=False, root=0.0):
        n = max(2, int(round(dur*FPS))+1); lp = 3 if loop else 1; Q = []; X = []; S = []; G = []; GX = []
        for i in range(n):
            t = i/(n-1); a = s.solve(fn(t if not loop else t % 1.0 if i < n-1 else 0.0)); Q.append(a[0]); X.append(a[1]); S.append(a[2]); G.append(a[3]); GX.append(a[4])
        Q = np.array(Q); X = np.array(X); S = np.array(S)
        for ch, st, dm, am, gr in s.soft:
            # angular spring lag: each bone follows its parent's world rotation late
            par = s.par[ch[0]]; m = n-1 if loop else n; dt = 1/FPS
            state = np.zeros((len(ch), 3)); vel = np.zeros((len(ch), 3)); prev = None; prevx = None; out = np.zeros((n, len(ch), 3))
            for cyc in range(lp):
                for i in range(m):
                    g = G[i][par]; gx = GX[i][ch[0]]
                    if prev is None: prev = g; prevx = gx
                    dq = qmul(g, qinv(prev)); dq = dq if dq[3] > 0 else -dq; w = 2*dq[:3]; lin = gx-prevx; prev = g; prevx = gx
                    drive = -w*1.0+np.cross([0, 1.0, 0], -lin)*0.0
                    bd = s.rest[ch[-1]]-s.rest[ch[0]]; bd = bd/(np.linalg.norm(bd)+1e-9); drive = drive+np.cross(bd, -lin)*1.2
                    src = drive
                    for c in range(len(ch)):
                        state[c] += src*0.55; ns = 2
                        for _ in range(ns): vel[c] += (-st*state[c]-dm*vel[c])*dt/ns; state[c] += vel[c]*dt/ns
                        state[c] = np.clip(state[c], -0.5, 0.5); src = src*0.75
                    out[i] = state
            if loop: out[n-1] = out[0]
            for i in range(n):
                for c, b in enumerate(ch):
                    g = G[i][s.par[b]]; v = qrot(qinv(g), out[i, c])*am; a = np.linalg.norm(v)
                    if a > 1e-6: Q[i, b] = qmul(np.array([*(v/a*sin(a/2)), cos(a/2)]), Q[i, b])
        for i in range(1, n):
            fl = (Q[i]*Q[i-1]).sum(1) < 0; Q[i, fl] *= -1
        s.sc.anims[name] = (Q, X, S, dur)
    # -- gait helper: foot path. phase in cycles, returns (dx,dy,dz)
    @staticmethod
    def step(t, ph, stride, lift, duty=0.6, side=0.0):
        u = (t+ph) % 1.0
        if u < duty: return (side, 0.0, stride*(0.5-u/duty))
        v = (u-duty)/(1-duty); e = v*v*(3-2*v); return (side, lift*sin(pi*v)**0.9, stride*(-0.5+e))

def overlay(s, bones_fn):
    """bones_fn(clip, t) -> {bone: (rx,ry,rz)} multiplied onto every finished clip"""
    for k, (Q, X, S, d) in s.anims.items():
        n = len(Q)
        for f in range(n):
            for b, e in bones_fn(k, f/(n-1)).items():
                i = s.bidx[b]; q = qmul(Q[f, i], qeul(*e)); Q[f, i] = q if f == 0 or (q*Q[f-1, i]).sum() >= 0 else -q
