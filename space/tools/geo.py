"""절차 모델링 + Embree 조명 굽기. 층: 0-7 선체질감, 20 민무늬, 100 데칼, 101 화면, 102 발광"""
import numpy as np,json,math,struct
A=lambda *v:np.array(v,float)
def Rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]],float)
def Ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]],float)
def Rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]],float)
I3=np.eye(3); DEC=json.load(open("tools/decals.json"))
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def face(n,up=(0,1,0)): # z축이 n인 기저 (열 = x,y,z)
    z=nz(np.array(n,float)); x=nz(np.cross(np.array(up,float),z)); return np.stack([x,np.cross(z,x),z],1)
def curve(p,n=6):
    p=np.array(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,n,endpoint=False): a,b,c,d=q[i-1:i+3]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-1]])
def ell(g,c,r,col,B=None,nu=20,nv=12,tex=None):
    B=I3 if B is None else B; u=np.linspace(0,2*np.pi,nu+1); v=np.linspace(-np.pi/2,np.pi/2,nv+1); d=np.stack([np.cos(v)[None]*np.cos(u)[:,None],np.broadcast_to(np.sin(v)[None],(nu+1,nv+1)),np.cos(v)[None]*np.sin(u)[:,None]],-1); r=np.array(r,float); return g.add((d*r)@B.T+np.array(c,float),(d/r)@B.T,None,col,g.grid(nu+1,nv+1),tex)
class G:
    def __init__(s): s.p=[]; s.n=0; s.tex=20; s.sc=1.0; s.M=I3; s.T=A(0,0,0); s.sub=.25; s.acc=False
    def at(s,T=(0,0,0),M=I3): s.T=A(*T); s.M=M; return s
    def add(s,V,N,UV,col,F,tex=None):
        V=np.asarray(V,float).reshape(-1,3)@s.M.T+s.T; N=nz(np.asarray(N,float).reshape(-1,3)@s.M.T); F=np.asarray(F,int).reshape(-1,3); g=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,1]]-V[F[:,0]]); k=np.linalg.norm(g,axis=1)>1e-10; F=F[k]; g=g[k]; bad=(g*(N[F].sum(1))).sum(1)<0; F[bad]=F[bad][:,[0,2,1]]
        c=np.broadcast_to(np.asarray(col,float),(len(V),len(np.atleast_2d(col)[0]))); c=np.hstack([c[:,:3],np.full((len(V),1),0.0 if s.acc else 1.0)]); t=s.tex if tex is None else tex
        s.p.append((V,N,c,np.zeros((len(V),2)) if UV is None else np.asarray(UV,float).reshape(-1,2),np.tile([t,s.sc],(len(V),1)),F+s.n)); s.n+=len(V); return s
    def grid(s,nu,nv,mask=None,cu=False):
        f=[]
        for i in range(nu if cu else nu-1):
            for j in range(nv-1):
                if mask is not None and mask[i,j]: continue
                a,b=i*nv+j,((i+1)%nu)*nv+j; f+=[[a,b,b+1],[a,b+1,a+1]]
        return np.array(f,int).reshape(-1,3)
    def quad(s,a,b,c,d,col,n,sub=None,tex=None):
        a,b,c,d=map(lambda q:np.array(q,float),(a,b,c,d)); sub=sub or s.sub; nu=max(2,int(np.ceil(max(np.linalg.norm(b-a),np.linalg.norm(c-d))/sub))+1); nv=max(2,int(np.ceil(max(np.linalg.norm(d-a),np.linalg.norm(c-b))/sub))+1); u=np.linspace(0,1,nu)[:,None,None]; v=np.linspace(0,1,nv)[None,:,None]
        P=(a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v; g=nz(np.cross(b-a,d-a)); g=g if g@np.array(n,float)>0 else -g; return s.add(P,np.broadcast_to(g,P.shape),None,col,s.grid(nu,nv),tex)
    def sheet(s,P,col,to=None,away=None,n=None,mask=None,cu=False,uv=None,tex=None):
        P=np.asarray(P,float); nu,nv=P.shape[:2]; du=(np.roll(P,-1,0)-np.roll(P,1,0)) if cu else np.gradient(P,axis=0); dv=np.gradient(P,axis=1); N=nz(np.cross(du,dv)); m=P.reshape(-1,3).mean(0)
        if n is not None: sg=np.sign((N*np.array(n,float)).sum(-1,keepdims=True))
        else: q=np.array(to if to is not None else away,float); sg=np.sign((N*(q-P)).sum(-1,keepdims=True))*(1 if to is not None else -1)
        k=1 if np.median(sg)>=0 else -1; return s.add(P,N*k,uv,np.asarray(col).reshape(-1,np.asarray(col).shape[-1]) if np.asarray(col).ndim==3 else col,s.grid(nu,nv,mask,cu),tex)
    def rbox(s,c,sz,col,r=.02,B=I3,seg=2,sub=None,tex=None):
        sz=np.array(sz,float)/2; r=min(r,sz.min()*.98); c=np.array(c,float); sub=sub or s.sub; inn=sz-r
        def ax(k): m=max(1,int(np.ceil(2*inn[k]/sub))); e=r*np.tan(np.linspace(0,np.pi/4,seg+1)); return np.concatenate([-inn[k]-e[::-1],np.linspace(-inn[k],inn[k],m+1)[1:-1],inn[k]+e])
        for a in range(3):
            u,v=[(1,2),(2,0),(0,1)][a]; U,Vv=ax(u),ax(v)
            for sg in(-1,1):
                P=np.zeros((len(U),len(Vv),3)); P[...,u]=U[:,None]; P[...,v]=Vv[None]; P[...,a]=sg*sz[a]; q=np.clip(P,-inn,inn); d=nz(P-q); s.add((q+d*r)@B.T+c,d@B.T,None,col,s.grid(len(U),len(Vv)),tex)
        return s
    def tube(s,p,r,col,seg=8,cap=True,tex=None,loop=False):
        p=np.array(p,float); n=len(p); r=np.broadcast_to(np.asarray(r,float),(n,)); t=nz(np.gradient(p,axis=0)) if not loop else nz(np.roll(p,-1,0)-np.roll(p,1,0)); x=nz(np.cross(t[0],A(0,1,0) if abs(t[0][1])<.9 else A(1,0,0))); P=[];Nn=[]; a=np.linspace(0,2*np.pi,seg+1)[:,None]
        for i in range(n): x=nz(x-t[i]*(x@t[i])); y=np.cross(t[i],x); d=np.cos(a)*x+np.sin(a)*y; P.append(p[i]+d*r[i]); Nn.append(d)
        if loop: P.append(P[0]); Nn.append(Nn[0])
        s.add(P,Nn,None,col,s.grid(len(P),seg+1),tex)
        if cap and not loop:
            for e,sg in((0,-1),(-1,1)): V=np.vstack([p[e][None],P[e]]); s.add(V,np.tile(t[e]*sg,(len(V),1)),None,col,[[0,i,i+1] for i in range(1,seg+1)],tex)
        return s
    def lathe(s,pr,col,c=(0,0,0),B=I3,seg=24,crease=38,tex=None,a0=0,a1=2*np.pi,flip=None):
        """pr: [(반지름,y)...], col: 하나 또는 구간별 목록"""
        pr=np.array(pr,float); a=np.linspace(a0,a1,seg+1); d=np.stack([np.cos(a),0*a,np.sin(a)],1); e=np.diff(pr,axis=0); en=nz(np.stack([e[:,1],-e[:,0]],1)); c=np.array(c,float); ar=((pr[1:,0]+pr[:-1,0])/2*e[:,1]).sum(); flat=np.abs(e[:,1]).sum()<.15*np.abs(e[:,0]).sum(); en*=flip if flip else (1 if (en[:,1].sum()>0 if flat else ar>0) else -1); cs=col if isinstance(col,list) else [col]*len(e)
        for i in range(len(e)):
            q=[]
            for k,o in((i,i-1),(i+1,i+1)): m=en[i]+en[o] if 0<=o<len(e) and en[i]@en[o]>math.cos(math.radians(crease)) else en[i]; q.append((pr[k],m/np.linalg.norm(m)))
            P=np.stack([d*w[0][0]+A(0,w[0][1],0) for w in q]); Nn=np.stack([d*w[1][0]+A(0,w[1][1],0) for w in q]); s.add(P@B.T+c,Nn@B.T,None,cs[i],s.grid(2,seg+1),tex)
        return s
    @staticmethod
    def rr(w,h,r,k=5):
        o=[];n=[]
        for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
            for t in np.linspace(0,90,k+1): a=math.radians(a0+t); o.append((cx+r*math.cos(a),cy+r*math.sin(a))); n.append((math.cos(a),math.sin(a)))
        return np.array(o),np.array(n)
    def rring(s,c,B,w,h,r,prof,col,k=5,tex=None,sub=None):
        """둥근 사각 틀. prof: [(바깥쪽 거리, z)...] 안쪽에서 바깥쪽 순서로 시계방향 면이 바깥을 봄"""
        o,n=s.rr(w,h,r,k); 
        if sub: # 직선부 세분
            q=[];m=[]
            for i in range(len(o)):
                j=(i+1)%len(o); L=np.linalg.norm(o[j]-o[i]); z=max(1,int(L/sub)) if np.allclose(n[i],n[j]) else 1
                for t in range(z): q.append(o[i]+(o[j]-o[i])*t/z); m.append(n[i])
            o,n=np.array(q),np.array(m)
        pr=np.array(prof,float); cs=col if isinstance(col,list) else [col]*(len(pr)-1)
        for i in range(len(pr)-1):
            e=pr[i+1]-pr[i]; L=np.hypot(*e); en=A(-e[1],e[0])/max(L,1e-9); P=np.stack([np.column_stack([o+n*pr[j][0],np.full(len(o),pr[j][1])]) for j in(i,i+1)],1); Nn=np.stack([np.column_stack([n*en[0],np.full(len(o),en[1])])]*2,1); s.add(P@B.T+np.array(c,float),Nn@B.T,None,cs[i],s.grid(len(o),2,cu=True),tex)
        return s
    def plate(s,c,B,w,h,col,r=.02,t=.012,bev=.004,k=4,tex=None,sub=None):
        """벽에 붙는 둥근 판 (z=0 뒷면, z=t 앞면)"""
        s.rring(c,B,w,h,r,[(-bev,t),(0,t-bev),(0,0)],col,k,tex)
        if max(w,h)>.35: # 큰 판: 격자 (모서리는 원호로 사상)
            r=max(r-bev,.002); w2,h2=w/2-bev,h/2-bev; ax=lambda q:np.concatenate([np.linspace(-q,-q+r,4)[:-1],np.linspace(-q+r,q-r,max(1,int(np.ceil(2*(q-r)/.13)))+1),np.linspace(q-r,q,4)[1:]]); X,Y=np.meshgrid(ax(w2),ax(h2),indexing='ij'); cx,cy=np.clip(X,-w2+r,w2-r),np.clip(Y,-h2+r,h2-r); u,v=X-cx,Y-cy; m=np.maximum(np.hypot(u,v),1e-9); f=np.maximum(abs(u),abs(v))/m; P=np.stack([cx+u*f,cy+v*f,np.full(X.shape,float(t))],-1); return s.add(P@B.T+np.array(c,float),np.broadcast_to(B[:,2],P.shape),None,col,s.grid(*X.shape),tex)
        o,n=s.rr(w,h,r,k); o=o-n*bev; m=len(o); P=np.vstack([np.column_stack([o,np.full(m,t)]),A(0,0,t)[None]]); f=[[i,(i+1)%m,m] for i in range(m)]; return s.add(P@B.T+np.array(c,float),np.tile(B[:,2],(len(P),1)),None,col,f,tex)
    def decal(s,name,c,B,w,h=None,em=False,off=.0025,col=(1,1,1),nu=1):
        x,y,W,H=DEC["r"][name]; Z=DEC["size"]; h=h or w*H/W; u=np.linspace(0,1,nu+1); P=np.stack([np.stack([np.column_stack([(u-.5)*w,np.full(nu+1,(v-.5)*h),np.full(nu+1,off)]) for v in(0,1)],1)])[0]; U=np.stack([np.stack([np.column_stack([(x+W*u)/Z,np.full(nu+1,(y+H*(1-v))/Z)]) for v in(0,1)],1)])[0]
        return s.add(P@B.T+np.array(c,float),np.broadcast_to(B[:,2],P.shape),U,col,s.grid(nu+1,2),101 if em else 100)
    def arr(s):
        q=[np.vstack([p[i] for p in s.p]) for i in range(6)]; return dict(V=q[0],N=q[1],C=np.clip(q[2],0,1),UV=q[3],U2=q[4],F=q[5])
def bake(R,occ,E0=6.0,nd=96,ng=160,bounces=4,seed=1,log=""):
    """R: 받는 메시(arr), occ: 가림 메시 목록(R 포함). 결과 (n,4): rgb=조도/π, a=하늘 노출"""
    from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
    rng=np.random.default_rng(seed); off=0; V=[];F=[];C=[];T=[];Z=[]
    for i,o in enumerate(occ): V.append(o["V"]);F.append(o["F"]+off);C.append(o["C"]);T.append(o["U2"][:,0]);Z.append(np.full(len(o["V"]),off if o is R else -1)); off+=len(o["V"])
    V=np.vstack(V);F=np.vstack(F);C=np.vstack(C);T=np.concatenate(T); base=[sum(len(q["V"]) for q in occ[:i]) for i,o in enumerate(occ) if o is R][0]
    sc=rs.EmbreeScene(); TriangleMesh(sc,V.astype('float32'),F.astype('int32'))
    def cast(o,d,tm=None):
        out=np.empty(len(o),int); dist=np.empty(len(o))
        for i in range(0,len(o),400000): r=sc.run(o[i:i+400000].astype('float32'),d[i:i+400000].astype('float32'),query='INTERSECT',output=1); out[i:i+400000]=r['primID']; dist[i:i+400000]=r['tfar']; 
        return out,dist
    al=np.where((T==102)[:,None],0,np.where((T==101)[:,None],.05,(C[:,:3]**2.2)**.8*.80+.05)); ft=T[F[:,0]]; em=(ft==102)|(ft==101); C=C.copy(); C[T==101,:3]=(.10,.20,.27); K=np.concatenate([np.where(o['U2'][:,0]==102,o['U2'][:,1],1.0) for o in occ]); eF=F[em]; P=R["V"]+R["N"]*.006; N=R["N"]; n=len(P); E=np.zeros((n,3))
    if len(eF):
        ar=np.linalg.norm(np.cross(V[eF[:,1]]-V[eF[:,0]],V[eF[:,2]]-V[eF[:,0]]),axis=1)/2; L=C[eF[:,0],:3]**2.2*E0*K[eF[:,0]][:,None]; w=ar*L.max(1); cdf=np.cumsum(w)/w.sum(); fn=nz(np.cross(V[eF[:,2]]-V[eF[:,0]],V[eF[:,1]]-V[eF[:,0]]))
        for k in range(nd):
            u=(k+rng.random(n))/nd; q=np.searchsorted(cdf,u).clip(0,len(eF)-1); a,b=rng.random((2,n)); m=a+b>1; a[m]=1-a[m]; b[m]=1-b[m]; X=V[eF[q,0]]+a[:,None]*(V[eF[q,1]]-V[eF[q,0]])+b[:,None]*(V[eF[q,2]]-V[eF[q,0]]); d=X-P; r=np.linalg.norm(d,axis=1); d/=r[:,None]; c1=(d*N).sum(1); c2=np.maximum(-(d*fn[q]).sum(1),0); g=np.maximum(c1,0)*c2/np.maximum(r*r,.0016)*(w.sum()/np.maximum(L.max(1)[q],1e-9)/1)/nd; h=np.nonzero(g>1e-6)[0]
            if len(h)==0: continue
            _,t=cast(P[h],d[h]); ok=t>r[h]-.012; E[h[ok]]+=(L[q[h[ok]]]*g[h[ok],None])/np.pi
    _,wl=np.unique(np.round(np.hstack([R["V"]*2000,N*3])).astype(np.int64),axis=0,return_inverse=True); wl=wl.ravel(); wc=np.bincount(wl).astype(float); f3=R["F"]; ed=np.unique(np.sort(np.vstack([wl[f3[:,[0,1]]],wl[f3[:,[1,2]]],wl[f3[:,[2,0]]]]),1),axis=0); ed=ed[ed[:,0]!=ed[:,1]]; rep=np.zeros(len(wc),int); rep[wl]=np.arange(n); vp,vn=R["V"][rep],N[rep]; ln=np.linalg.norm(vp[ed[:,0]]-vp[ed[:,1]],axis=1); ew=np.maximum((vn[ed[:,0]]*vn[ed[:,1]]).sum(1),0)**8*np.exp(-ln/.25)
    def smooth(X,it=2): # 같은 점 평균 + 이웃 평활 (표본 잡음 제거)
        q=np.stack([np.bincount(wl,X[:,c],len(wc))/wc for c in range(X.shape[1])],1)
        for _ in range(it): a,z=q.copy(),np.ones(len(wc)); m=.7*ew; [np.add.at(a,ed[:,i],q[ed[:,1-i]]*m[:,None]) or np.add.at(z,ed[:,i],m) for i in(0,1)]; q=a/z[:,None]
        return q[wl]
    if len(eF): E=smooth(E,1)
    # 간접광: 코사인 표본
    t1=nz(np.cross(N,np.where(np.abs(N[:,1:2])<.9,A(0,1,0),A(1,0,0)))); t2=np.cross(N,t1); hit=np.empty((ng,n),int); bc=np.empty((ng,n,2),'float32')
    for k in range(ng):
        u,v=(k+rng.random(n))/ng,rng.random(n); r=np.sqrt(u); f=2*np.pi*v; d=t1*(r*np.cos(f))[:,None]+t2*(r*np.sin(f))[:,None]+N*np.sqrt(1-u)[:,None]; h,t=cast(P,d); hit[k]=h; ok=h>=0; X=P[ok]+d[ok]*t[ok,None]; f3=F[h[ok]]; a=V[f3[:,0]]; e1=V[f3[:,1]]-a; e2=V[f3[:,2]]-a; q=X-a; d00=(e1*e1).sum(1);d01=(e1*e2).sum(1);d11=(e2*e2).sum(1);d20=(q*e1).sum(1);d21=(q*e2).sum(1); de=np.maximum(d00*d11-d01*d01,1e-14); bc[k,ok,0]=(d11*d20-d01*d21)/de; bc[k,ok,1]=(d00*d21-d01*d20)/de
    sky=(hit<0).mean(0); B=E.copy(); full=np.zeros((len(V),3)); fb=E.mean(0)*.5
    for _ in range(bounces):
        full[:]=fb; full[base:base+n]=B; S=np.zeros((n,3)); rad=full*al
        for k in range(ng): h=hit[k]; ok=h>=0; f3=F[h[ok]]; b=bc[k,ok].clip(0,1); S[ok]+=rad[f3[:,0]]*(1-b[:,:1]-b[:,1:]).clip(0,1)+rad[f3[:,1]]*b[:,:1]+rad[f3[:,2]]*b[:,1:]
        B=E+S/ng
    if ng>1: B=E+smooth(B-E,3); sky=smooth(sky[:,None],2)[:,0]
    if log: print(log,"verts",n,"tris",len(R["F"]),"lit",np.percentile(B.mean(1),[5,50,95]).round(3),"sky",sky.mean().round(3))
    return np.hstack([B,sky[:,None]])
def split(a,b,zcut=None):
    """(arr,baked) -> {접미사:(arr,baked)}: 데칼(_d)과 z 경계(_c 앞칸)로 나눔"""
    F=a["F"]; L=a["U2"][F[:,0],0]; dec=(L==100)|(L==101); fr=(a["V"][F].mean(1)[:,2]<zcut) if zcut is not None else np.zeros(len(F),bool); o={}
    for nm,m in(("",~dec&~fr),("_c",~dec&fr),("_d",dec)):
        if not m.any(): continue
        ix,inv=np.unique(F[m],return_inverse=True); o[nm]=({**{k:a[k][ix] for k in("V","N","C","UV","U2")},"F":inv.reshape(-1,3)},None if b is None else b[ix])
    return o
def save(path,parts):
    """parts: {이름:(arr,baked|None)} -> 단순 바이너리"""
    with open(path,"wb") as f:
        f.write(struct.pack("<I",len(parts)))
        for k,(a,b) in parts.items():
            nm=k.encode(); n=len(a["V"]); c0=np.zeros((n,4)) if b is None else np.hstack([np.sqrt(np.clip(b[:,:3]/4,0,1)),np.clip(b[:,3:],0,1)]); f.write(struct.pack("<I",len(nm))+nm+struct.pack("<II",n,len(a["F"])*3))
            for q in(a["V"],a["N"],a["C"],a["UV"],a["U2"]): f.write(q.astype('<f4').tobytes())
            f.write((c0*255+.5).astype('u1').tobytes()); f.write(a["F"].astype('<i4').tobytes())
