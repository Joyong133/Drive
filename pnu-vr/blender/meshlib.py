"""numpy 기반 메시 누적기 + 바이너리 저장(고도 임포터가 읽음)."""
import numpy as np, json, struct, os
class MB:
    """정점: pos3 nrm3 uv2 uv2_2 col4(0..1) cus4 / 삼각형 인덱스. 앞면 = 반시계(블렌더/오른손)."""
    def __init__(s): s.P=[]; s.N=[]; s.U=[]; s.L=[]; s.C=[]; s.K=[]; s.I=[]; s.n=0
    def add(s, P, N, U, I, C=(0,0,0,0), L=None, K=None):
        P=np.asarray(P,float).reshape(-1,3); m=len(P)
        if m==0: return s
        bc=lambda a,k: np.broadcast_to(np.asarray(a,float),(m,k)).copy()
        s.P.append(P); s.N.append(bc(N,3)); s.U.append(bc(U,2)); s.C.append(bc(C,4)); s.L.append(bc((0,0) if L is None else L,2)); s.K.append(bc((0,0,0,0) if K is None else K,4))
        s.I.append(np.asarray(I,int).reshape(-1,3)+s.n); s.n+=m; return s
    def quad(s,a,b,c,d,C=(0,0,0,0),uv=None,N=None,L=None,K=None):
        """a,b,c,d 반시계"""
        P=np.array([a,b,c,d],float)
        if N is None: N=np.cross(P[1]-P[0],P[3]-P[0]); N=N/(np.linalg.norm(N)+1e-12)
        if uv is None: uv=(0,0,np.linalg.norm(P[1]-P[0]),np.linalg.norm(P[3]-P[0]))
        if len(np.shape(uv))==1: u0,v0,u1,v1=uv; uv=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
        return s.add(P,N,uv,[(0,1,2),(0,2,3)],C,L,K)
    def quads(s,P,C=(0,0,0,0),UV=None,N=None,L=None,K=None):
        """P: (m,4,3)"""
        P=np.asarray(P,float); m=len(P)
        if m==0: return s
        if N is None: N=np.cross(P[:,1]-P[:,0],P[:,3]-P[:,0]); N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
        N=np.asarray(N,float); N=np.repeat(N[:,None],4,1) if N.ndim==2 else N
        if UV is None:
            w=np.linalg.norm(P[:,1]-P[:,0],axis=1); h=np.linalg.norm(P[:,3]-P[:,0],axis=1); z=np.zeros(m)
            UV=np.stack([np.stack([z,z],1),np.stack([w,z],1),np.stack([w,h],1),np.stack([z,h],1)],1)
        f=lambda a,k: None if a is None else (np.repeat(np.asarray(a,float)[:,None],4,1) if np.ndim(a)==2 and len(a)==m else np.broadcast_to(np.asarray(a,float),(m,4,k))).reshape(-1,k)
        b=np.arange(m)[:,None]*4; I=np.concatenate([b+[[0,1,2]],b+[[0,2,3]]],1).reshape(-1,3)
        return s.add(P.reshape(-1,3),N.reshape(-1,3),np.asarray(UV,float).reshape(-1,2),I,f(C,4),f(L,2),f(K,4))
    def box(s,lo,hi,C=(0,0,0,0),skip='',us=1.0,K=None,M=None):
        """축정렬 상자. skip: 생략할 면 문자 (x X y Y z Z: 소문자=음의 방향). us=UV 배율(1/타일크기)"""
        x0,y0,z0=lo; x1,y1,z1=hi; F=dict(
          x=[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)], X=[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],
          y=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)], Y=[(x1,y1,z0),(x0,y1,z0),(x0,y1,z1),(x1,y1,z1)],
          z=[(x0,y1,z0),(x1,y1,z0),(x1,y0,z0),(x0,y0,z0)], Z=[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)])
        Q=np.array([v for k,v in F.items() if k not in skip],float)
        if len(Q)==0: return s
        w=np.linalg.norm(Q[:,1]-Q[:,0],axis=1)*us; h=np.linalg.norm(Q[:,3]-Q[:,0],axis=1)*us; z=0*w
        o=(Q[:,0].sum(1)*us*.37)%1.0
        UV=np.stack([np.stack([o,z],1),np.stack([o+w,z],1),np.stack([o+w,h],1),np.stack([o,h],1)],1)
        if M is not None: Q=xf(M,Q)
        return s.quads(Q,C,UV,K=K)
    def face(s,q,C,out,uv=None,K=None):
        """법선이 out 방향을 보도록 감기를 맞춘 사각형"""
        q=np.asarray(q,float); n=np.cross(q[1]-q[0],q[3]-q[0])
        if np.dot(n,out)<0: q=q[::-1]; uv=None if uv is None else list(uv)[::-1]
        return s.quads(q[None],C,None if uv is None else np.asarray(uv,float)[None],K=K)
    def cyl(s,p0,p1,r,C=(0,0,0,0),n=8,r1=None,caps=True,us=1.0,smooth=True,K=None):
        p0=np.asarray(p0,float); p1=np.asarray(p1,float); r1=r if r1 is None else r1; d=p1-p0; L=np.linalg.norm(d); d=d/(L+1e-12)
        a=np.cross(d,(0,0,1.) if abs(d[2])<.9 else (1.,0,0)); a/=np.linalg.norm(a); b=np.cross(d,a)
        t=np.linspace(0,2*np.pi,n+1); R=np.cos(t)[:,None]*a+np.sin(t)[:,None]*b
        P=np.concatenate([p0+R*r,p1+R*r1]); N=np.concatenate([R,R]); c=2*np.pi*max(r,r1)*us
        U=np.concatenate([np.stack([t/(2*np.pi)*c,0*t],1),np.stack([t/(2*np.pi)*c,0*t+L*us],1)])
        i=np.arange(n); I=np.concatenate([np.stack([i,i+1,i+n+2],1),np.stack([i,i+n+2,i+n+1],1)])
        # 바깥을 향하도록 감기 방향 확인
        if np.dot(np.cross(P[I[0,1]]-P[I[0,0]],P[I[0,2]]-P[I[0,0]]),R[0]+R[1])<0: I=I[:,::-1]
        s.add(P,N,U,I,C,K=K)
        if caps:
            for q,rr,sg in((p0,r,-1),(p1,r1,1)):
                if rr<1e-4: continue
                P=np.concatenate([[q],q+R[:-1]*rr]); j=np.arange(n); I=np.stack([0*j,1+j,1+(j+1)%n],1)
                if np.dot(np.cross(P[I[0,1]]-P[I[0,0]],P[I[0,2]]-P[I[0,0]]),d*sg)<0: I=I[:,::-1]
                s.add(P,d*sg,np.concatenate([[(0,0)],np.stack([np.cos(t[:-1]),np.sin(t[:-1])],1)*rr])*us,I,C,K=K)
        return s
    def merge(s,o,M=None):
        """다른 MB(또는 frozen dict)를 변환해 합치기"""
        d=o.arrays() if isinstance(o,MB) else o
        P,N=d['pos'],d['nrm']
        I=d['idx']
        if M is not None:
            P=xf(M,P); A=np.linalg.inv(M[:3,:3]).T; N=N@A.T; N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
            if np.linalg.det(M[:3,:3])<0: I=I[:,::-1]
        return s.add(P,N,d['uv'],I,d['col'],d['uv2'],d['cus'])
    def arrays(s):
        if not s.P: return dict(pos=np.zeros((0,3)),nrm=np.zeros((0,3)),uv=np.zeros((0,2)),uv2=np.zeros((0,2)),col=np.zeros((0,4)),cus=np.zeros((0,4)),idx=np.zeros((0,3),int))
        c=np.concatenate; return dict(pos=c(s.P),nrm=c(s.N),uv=c(s.U),uv2=c(s.L),col=c(s.C),cus=c(s.K),idx=c(s.I))
    @property
    def tris(s): return sum(len(i) for i in s.I)
def xf(M,P): P=np.asarray(P,float); return P@M[:3,:3].T+M[:3,3]
def T(x=0,y=0,z=0): M=np.eye(4); M[:3,3]=(x,y,z); return M
def Rz(a): c,s=np.cos(a),np.sin(a); M=np.eye(4); M[:2,:2]=[[c,-s],[s,c]]; return M
def Rx(a): c,s=np.cos(a),np.sin(a); M=np.eye(4); M[1:3,1:3]=[[c,-s],[s,c]]; return M
def Ry(a): c,s=np.cos(a),np.sin(a); M=np.eye(4); M[0,0]=c;M[0,2]=s;M[2,0]=-s;M[2,2]=c; return M
def S(x,y=None,z=None): return np.diag([x,x if y is None else y,x if z is None else z,1.])
def weld(d,tol=1e-4):
    """같은 정점 합치기"""
    K=np.concatenate([np.round(d['pos']/tol/10),np.round(d['nrm']*50),np.round(d['uv']*2000),np.round(d['uv2']*8000),np.round(d['col']*255),np.round(d['cus']*1000)],1).astype(np.int64)
    _,f,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1)
    r={k:v[f] for k,v in d.items() if k!='idx'}; I=inv[d['idx']]; ok=(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2]); r['idx']=I[ok]; return r
def save(path,d,meta=None,flip=True):
    """Godot 좌표(x, z, -y), 감기 방향은 고도(시계방향 앞면)로 변환해 저장"""
    os.makedirs(os.path.dirname(path),exist_ok=True); g=lambda a: np.stack([a[:,0],a[:,2],-a[:,1]],1).astype('<f4')
    arr=dict(pos=g(d['pos']),nrm=g(d['nrm']),uv=d['uv'].astype('<f4'),uv2=d['uv2'].astype('<f4'),col=d['col'].astype('<f4'),cus=d['cus'].astype('<f4'),idx=d['idx'][:,::-1].astype('<i4'))
    h={}; o=0; body=[]
    for k,a in arr.items():
        if k in('uv2','cus') and not np.any(a): continue
        b=a.tobytes(); h[k]=[o,len(b)]; o+=len(b); body.append(b)
    j=json.dumps(dict(arrays=h,meta=meta or {})).encode(); j+=b' '*(-len(j)%4)
    with open(path,'wb') as f: f.write(struct.pack('<I',len(j))); f.write(j); [f.write(b) for b in body]
