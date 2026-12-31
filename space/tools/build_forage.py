"""채취물 조형: 뜯는 부분(h_*), 땅에 남는 부분(h_*_b), 먼 거리용 합본(h_*_l)
정점: COLOR rgb=색 a=1-물들임 / UV=(광택,투과) / UV2=(발광,재질) / CUSTOM0=(u,v,-,차폐)
재질: 0 기본 1 나이테 2 수정 3 돌 4 잎 5 조개 6 나무껍질 7 젤리 8 유리병 9 꽃잎"""
import sys; sys.path.insert(0,"tools"); sys.argv=[sys.argv[0]]+sys.argv[1:]
from build_organic import *
from scipy.spatial import cKDTree
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
rnd=np.random.default_rng
class P:
    def __init__(s): s.q=[]
    def add(s,V,N,F,col,gl=.1,tr=0.,em=0.,ty=0,tint=0.,uv=None):
        n=len(V); b=lambda x:np.broadcast_to(np.asarray(x,float).reshape(-1,1) if np.ndim(x) else x,(n,1)); c=np.broadcast_to(np.asarray(col,float),(n,3)); uv=np.zeros((n,2)) if uv is None else np.asarray(uv,float).reshape(-1,2)
        s.q.append((np.asarray(V,float),nz(np.asarray(N,float)),np.asarray(F,int),np.hstack([c,1-b(tint)]),np.hstack([b(gl),b(tr)]),np.hstack([b(em),b(ty)]),np.hstack([uv,np.zeros((n,2))]))); return s
    def g(s,fn,**k): # geo.G 로 만든 부품
        g=G(); fn(g); a=G.arr(g); return s.add(a["V"],a["N"],a["F"],a["C"][:,:3],**k)
    def tube(s,p,r,col,seg=7,**k): return s.g(lambda g:g.tube(p,r,(1,1,1),seg),**k).col(col)
    def col(s,c): q=s.q[-1]; q[3][:,:3]=c; return s
    def ball(s,c,r,col,nu=10,nv=7,B=None,**k): return s.g(lambda g:ell(g,c,r if np.ndim(r) else (r,)*3,(1,1,1),B,nu,nv),**k).col(col)
    def grid(s,X,col,flip=False,cu=False,**k): # X (nu,nv,3)
        nu,nv=X.shape[:2]; du=(np.roll(X,-1,0)-np.roll(X,1,0)) if cu else np.gradient(X,axis=0); N=np.cross(du,np.gradient(X,axis=1)); N=nz(N)*(-1 if flip else 1); F=G().grid(nu,nv,None,cu); c=np.broadcast_to(np.asarray(col,float),X.shape).reshape(-1,3)
        F=np.vstack([F]); fn=np.cross(X.reshape(-1,3)[F[:,2]]-X.reshape(-1,3)[F[:,0]],X.reshape(-1,3)[F[:,1]]-X.reshape(-1,3)[F[:,0]]); bad=(fn*N.reshape(-1,3)[F].sum(1)).sum(1)<0; F[bad]=F[bad][:,[0,2,1]]; return s.add(X.reshape(-1,3),N.reshape(-1,3),F,c,**k)
    def leaf(s,b,d,L,W,col,up=(0,1,0),curl=.6,fold=.25,prof=None,nu=9,nv=5,ty=4,wave=0.,seed=0,tip=None,**k):
        """b 에서 d 방향으로 뻗는 잎/꽃잎. curl: 끝이 처지는 정도, fold: 가운데 골"""
        d=nz(A(*d)); sd=nz(np.cross(d,A(*up))) if np.linalg.norm(np.cross(d,A(*up)))>.05 else nz(np.cross(d,A(1,.1,0))); n=np.cross(sd,d); u=np.linspace(0,1,nu); v=np.linspace(-1,1,nv); prof=prof or (lambda t:np.sin(np.pi*np.clip(t,0,1)**.75)**.8+.02); w=prof(u)*W*.5
        a=curl*u; cx=np.concatenate([[0],np.cumsum(np.cos((a[1:]+a[:-1])/2))])/(nu-1)*L; cy=-np.concatenate([[0],np.cumsum(np.sin((a[1:]+a[:-1])/2))])/(nu-1)*L
        X=A(*b)+cx[:,None,None]*d+cy[:,None,None]*n+(v[None,:]*w[:,None])[...,None]*sd+((np.abs(v)[None,:]**1.3*fold*w[:,None]+wave*w[:,None]*np.sin(u[:,None]*9+v[None]*3+seed)*np.abs(v)[None]))[...,None]*n
        uv=np.stack(np.broadcast_arrays(u[:,None],(v[None]+1)/2),-1); c=np.asarray(col,float); c=np.broadcast_to(c,(nu,nv,3)).copy() if c.ndim==1 else c
        if tip is not None: t=np.clip(u*1.2-.2,0,1)[:,None,None]**1.5; c=c*(1-t)+A(*tip)*t
        return s.grid(X,c,ty=ty,uv=uv,**k)
    def crystal(s,b,d,L,R,col,n=6,tw=0.,tip=.32,**k): # 면마다 각진 수정 기둥
        d=nz(A(*d)); x=nz(np.cross(d,A(.3,.1,1))); y=np.cross(d,x); a=np.linspace(0,2*np.pi,n+1)+tw; e=np.cos(a)[:,None]*x+np.sin(a)*[1] if 0 else np.cos(a)[:,None]*x+np.sin(a)[:,None]*y; V=[];N=[];F=[];UV=[]; o=A(*b); r=rnd(int(abs(L*1e5)))
        ring=lambda t,m:o+d*t*L+e*R*m; r0,r1=ring(0,.72),ring(1-tip,1.0); apex=o+d*L+x*R*r.uniform(-.25,.25)
        for i in range(n):
            for pts,vv in(([r0[i],r0[i+1],r1[i+1],r1[i]],[0,0,1-tip,1-tip]),([r1[i],r1[i+1],apex],[1-tip,1-tip,1])):
                k0=len(V); nn=nz(np.cross(pts[1]-pts[0],pts[2]-pts[0])); nn=nn if nn@(pts[0]-o-d*((pts[0]-o)@d))>0 else -nn; V+=pts; N+=[nn]*len(pts); UV+=[(q,i/n) for q in vv]; F+=[[k0,k0+j,k0+j+1] for j in range(1,len(pts)-1)]
        V,N,F=np.array(V),np.array(N),np.array(F); fn=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,1]]-V[F[:,0]]); bad=(fn*N[F[:,0]]).sum(1)<0; F[bad]=F[bad][:,[0,2,1]]; t=np.array(UV)[:,0:1]; return s.add(V,N,F,A(*col)*(.55+.45*t),ty=2,uv=UV,**k)
    def sdf(s,f,lo,hi,cell,tris,col,**k): v,n,F=mesh(f,lo,hi,cell,tris); s.add(v,n,F,col(v,n) if callable(col) else col,**k); s.q[-1][6][:,3]=1; return s
def ao(V,N,occV,occF,D,nr=72):
    sc=rs.EmbreeScene(); TriangleMesh(sc,occV.astype('f4'),occF.astype('i4')); r=rnd(3); o=np.zeros(len(V)); t1=nz(np.cross(N,np.where(np.abs(N[:,1:2])<.9,A(0,1,0),A(1,0,0)))); t2=np.cross(N,t1)
    for k in range(nr):
        u,w=(k+r.random(len(V)))/nr,r.random(len(V)); q=np.sqrt(u); d=t1*(q*np.cos(6.283*w))[:,None]+t2*(q*np.sin(6.283*w))[:,None]+N*np.sqrt(1-u)[:,None]; h=sc.run((V+N*D*.012).astype('f4'),d.astype('f4'),query='INTERSECT',output=1); t=h['tfar']; o+=np.where((h['primID']>=0)&(t<D),1-(t/D)**.6,0)
    return 1-o/nr
def fin(nm,pick,base=None,D=.05,lod=420,two=True):
    """two: 얇은 면이 많으면 뒷면 차폐도 고려"""
    a=merge(*pick.q); b=merge(*base.q) if base else None; full=merge(a,b) if b else a; ground=(A([-1,-.004,-1],[1,-.004,-1],[1,-.004,1],[-1,-.004,1]),A([0,1,2],[0,2,3]).astype(int)) if base else (np.zeros((0,3)),np.zeros((0,3),int))
    V=np.vstack([full[0],ground[0]]); F=np.vstack([full[2],ground[1]+len(full[0])])
    for m in [a]+([b] if b else []):
        o=ao(m[0],m[1],V,F,D)
        if two: o=np.maximum(o,.8*ao(m[0],-m[1],V,F,D))
        m[6][:,3]=np.clip(o,0,1)**1.25
    wr=lambda k,m:out.__setitem__(k,(dict(V=m[0],N=m[1],F=m[2],C=np.clip(m[3],0,1),UV=np.clip(m[4],0,2),U2=m[5]),np.hstack([np.clip(m[6][:,:3],0,1)**2*4,m[6][:,3:]])))
    wr("h_"+nm,a)
    if b: wr("h_"+nm+"_b",b)
    full=merge(a,b) if b else a
    if len(full[2])>lod*1.3:
        # 작은 삼각형 덩어리가 사라지지 않도록 용접 뒤 단순화
        _,ix,inv=np.unique(np.round(full[0]*4000).astype(int),axis=0,return_index=True,return_inverse=True); w=full[0][ix]; f=inv.ravel()[full[2]]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]; v,f=fs.simplify(w.astype('f4'),f.astype('i4'),target_count=lod,agg=7); v=v.astype(float); _,k=cKDTree(full[0]).query(v); N=full[1][k]; f=f.astype(int); g=np.cross(v[f[:,2]]-v[f[:,0]],v[f[:,1]]-v[f[:,0]]); bad=(g*N[f].sum(1)).sum(1)<0; f[bad]=f[bad][:,[0,2,1]]; full=[v,N,f]+[full[i][k] for i in range(3,7)]
    wr("h_"+nm+"_l",full); print(nm,len(a[2]),len(b[2]) if b else 0,len(full[2]),flush=True)
fib=lambda n:[(math.acos(1-2*(i+.5)/n),i*2.39996) for i in range(n)]
sph=lambda t,p:A(math.sin(t)*math.cos(p),math.cos(t),math.sin(t)*math.sin(p))
GR=(.36,.56,.20); GD=(.26,.44,.17); ST=(.42,.58,.26)
def trefoil(p,b,d,L,col,seed=0): # 세 갈래 톱니 잎
    pr=lambda t:(np.sin(np.pi*np.clip(t,0,1)**.8)**.75+.03)*(1+.10*np.sin(t*40)); d=nz(A(*d)); sd=nz(np.cross(d,A(0,1,0)))
    for a,k in((0,1.),(1.05,.82),(-1.05,.82)): p.leaf(b,d*math.cos(a)+sd*math.sin(a),L*k,L*k*.74,col,curl=.7,fold=.32,prof=pr,nu=12,nv=5,gl=.18,tr=.45,wave=.06,seed=seed)
def job_berry():
    p,b=P(),P(); r=rnd(2)
    def rasp(c,s,red):
        for t,a in fib(25):
            if t<.35: continue
            q=sph(t,a)*A(1,1.18,1); p.ball(A(*c)+q*s*.80,s*.36*(1.05-.25*(t/3.14)),A(*red)*r.uniform(.8,1.12),6,4,gl=.75,tr=.55)
        p.ball(c,(s*.78,s*.95,s*.78),A(*red)*.5,8,6,gl=.2)
        for i in range(5): a=i*1.257; p.leaf(A(*c)+A(0,s*1.02,0),(math.cos(a),-.05,math.sin(a)),s*.95,s*.5,GR,curl=-.5,fold=.2,nu=5,nv=3,gl=.1,tr=.3)
    P0=A(.02,.20,.01); p.tube(curve([(0,.02,0),(.012,.11,.004),P0],5),np.linspace(.0028,.0018,11),(.48,.40,.24),6)
    for i,(o,s,c) in enumerate([((.050,-.035,.012),.0165,(.86,.10,.13)),((-.026,-.045,.034),.0155,(.80,.07,.12)),((.010,-.050,-.040),.0160,(.88,.14,.12)),((-.028,-.006,-.018),.0125,(.86,.18,.14))]):
        e=P0+A(*o); p.tube(curve([P0,P0+A(o[0]*.6,.012,o[2]*.6),e+A(0,s*1.0,0)],4),.0011,ST,5); rasp(e,s,c)
    for i in range(7): a=i*.898+r.uniform(-.2,.2); h=r.uniform(.08,.17); R=r.uniform(.07,.13); e=A(math.cos(a)*R,h,math.sin(a)*R); b.tube(curve([(0,0,0),e*A(.5,.75,.5),e],5),np.linspace(.0026,.0014,11),(.50,.38,.24),5); trefoil(b,e,(math.cos(a),.25,math.sin(a)),r.uniform(.070,.095),A(*GR)*r.uniform(.8,1.1),i)
    fin("berry",p,b,.06,520)
def cap_(p,c,R,H,col,dots=None,gill=(.90,.84,.72),n=44,tint=0.,em=0.,rim=.0,tr=.15,gem=0.,seed=0):
    m_=28 if R>.03 else 20; a=np.linspace(0,2*np.pi,m_+1); t=np.linspace(.01,1,9); r=rnd(seed); wob=1+.025*np.sin(a*3+seed)+.015*np.sin(a*7); X=np.stack([np.stack([np.cos(a)*np.sin(q*1.62)*R*wob,np.full(m_+1,np.cos(q*1.62)*H)-rim*q**6*R,np.sin(a)*np.sin(q*1.62)*R*wob],1) for q in t]); c=A(*c); k=(t[:,None,None]**2); C=A(*col)*(1.08-.22*k)+A(.10,.08,.05)*k; C=np.broadcast_to(C,X.shape)
    p.grid(X+c,C,gl=.35,tr=tr,em=em,tint=tint); N=p.q[-1][1]; m=(N*(p.q[-1][0]-c)).sum(1).mean(); 
    if m<0: p.q[-1]=(p.q[-1][0],-N,p.q[-1][2][:,[0,2,1]])+p.q[-1][3:]
    e=X[-1]+c; ri=.16*R; ye=e[:,1].mean()
    U_=np.stack([e,e*.02+(c+A(0,H*.30,0))*.98]); Y=np.linspace(0,1,5)[:,None,None]; under=U_[0]*(1-Y)+(c+A(0,H*.16,0)+(U_[0]-c)*A(1,0,1)*.15)*Y; p.grid(under,A(*gill)*.62,flip=True,em=gem*.6,tr=.3,tint=tint*.5); N=p.q[-1][1]
    if N[:,1].mean()>0: p.q[-1]=(p.q[-1][0],-N,p.q[-1][2][:,[0,2,1]])+p.q[-1][3:]
    for i in range(n): # 주름
        q=i*2*np.pi/n; d=A(math.cos(q),0,math.sin(q)); w=np.interp(q%(2*np.pi),a,wob); L=np.linspace(.985,.20 if i%2 else .55,4); top=np.stack([c+d*R*l*w*math.sin(1.62)+A(0,(ye-c[1])*(1)+(H*.16)*(1-l)/.85,0) for l in L]); dep=R*.13*np.sin(np.clip((1-L)*3.2,.05,1.5)); S=np.stack([top,top-A(0,1,0)*dep[:,None]]); p.grid(S,np.stack([np.tile(A(*gill)*.8,(4,1)),np.tile(A(*gill),(4,1))]),gl=.05,tr=.5,em=gem,tint=tint*.5)
    if dots:
        for i in range(dots[0]): t_=1.25*math.sqrt((i+.5)/dots[0]); q=i*2.4+r.uniform(-.2,.2); x=A(math.cos(q)*math.sin(t_)*R,math.cos(t_)*H,math.sin(q)*math.sin(t_)*R); n_=nz(x/A(R*R,H*H,R*R)); s=R*r.uniform(.05,.10); B=np.stack([nz(np.cross(n_,A(.3,.2,1))),n_,nz(np.cross(np.cross(n_,A(.3,.2,1)),n_))],1); p.ball(c+x,(s,s*.42,s),dots[1],7,4,B=B,gl=dots[2],em=dots[3])
def stem(p,P_,R,col,seg=12,**k): p.tube(P_,R,col,seg,**k)
def moss(b,n,R,h,col,seed):
    r=rnd(seed)
    for i in range(n): a=r.uniform(0,6.28); q=R*math.sqrt(r.uniform(.02,1)); b.leaf((math.cos(a)*q,-.004,math.sin(a)*q),(math.cos(a)*r.uniform(.1,.7),1,math.sin(a)*r.uniform(.1,.7)),h*r.uniform(.5,1.2),h*.16,A(*col)*r.uniform(.7,1.2),up=(math.cos(a),0,math.sin(a)),curl=r.uniform(-.2,1.1),nu=5,nv=3,tr=.5)
def job_mush():
    p,b=P(),P()
    for x,z,h,R,l,s in((0,0,.115,.060,.012,1),(.058,.022,.070,.034,.02,2),(-.040,.045,.045,.022,-.015,3)):
        pts=curve([(x,-.012,z),(x+l*.2,h*.3,z),(x+l,h*.92,z+l*.3)],6); t=np.linspace(0,1,len(pts)); stem(p,pts,R*(.30-.13*np.sin(t*2.2)+.12*np.exp(-t*7)),(.93,.88,.78),14,gl=.12,tr=.25); top=pts[-1]; cap_(p,top-A(0,R*.10,0),R,R*.62,(.62,.33,.16),(15 if s==1 else 9,(.93,.87,.74),.08,0.),n=34 if s==1 else 20,rim=.10,seed=s)
        a=np.linspace(0,2*np.pi,25); rr=np.interp(.68,t,R*(.30-.13*np.sin(t*2.2)+.12*np.exp(-t*7))); c=pts[int(.70*(len(pts)-1))]; X=np.stack([np.stack([c[0]+np.cos(a)*rr*k*(1+.10*np.sin(a*9)*(k>1.5)),np.full(25,c[1])-dy*R,c[2]+np.sin(a)*rr*k*(1+.10*np.sin(a*9)*(k>1.5))],1) for k,dy in((1.0,0),(1.6,.05),(2.1,.22))]); p.grid(X,(.95,.90,.80),tr=.4)
    moss(b,70,.085,.030,(.34,.52,.16),4); fin("mush",p,b,.05,460)
def job_flower():
    p,b=P(),P(); r=rnd(5); top=A(.018,.300,.010); pts=curve([(0,0,0),(-.010,.12,.004),(.010,.22,.004),top],6); p.tube(pts,np.linspace(.0032,.0022,len(pts)),ST,8,tr=.2); ax=nz(pts[-1]-pts[-3]+A(.25,0,.35)*.01); B=face(ax,(0,0,1)); w=lambda x,y,z:B@A(x,y,z)
    pr=lambda t:np.clip(t*3.2,.22,1)**.7*np.sqrt(np.clip(1-((t-.62)/.40).clip(0,1)**2.6,0,1)*.98+.02)
    for k,(n,L,W,e) in enumerate(((13,.050,.0185,.10),(13,.043,.0165,.42))):
        for i in range(n): a=(i+.5*k)*2*np.pi/n+r.uniform(-.06,.06); d=w(math.cos(a),math.sin(a),e+r.uniform(-.06,.06)); p.leaf(top+w(math.cos(a)*.008,math.sin(a)*.008,.002*k),d,L*r.uniform(.92,1.06),W,(.98,.95,.93),up=ax,curl=.55,fold=-.22,prof=pr,nu=10,nv=5,ty=9,gl=.10,tr=.75,tint=1.,tip=(1,.98,.97))
    for i in range(62): t=math.sqrt((i+.5)/62); a=i*2.39996; q=top+w(math.cos(a)*t*.0135,math.sin(a)*t*.0135,.0085*(1-t*t)+.002); p.ball(q,.00175,A(.98,.72,.10)*(1.05-.35*(t<.45)),5,4,gl=.15,tr=.3)
    for i in range(10): a=i*.628; p.leaf(top-ax*.007,w(math.cos(a),math.sin(a),.25),.020,.008,GR,up=ax,curl=-.4,nu=4,nv=3,tr=.3)
    for y,a in((.10,.6),(.17,3.4),(.225,5.2)): c=np.array([np.interp(y,pts[:,1],pts[:,i]) for i in range(3)]); p.leaf(c,(math.cos(a),.7,math.sin(a)),.065,.017,GR,curl=1.1,nu=8,tr=.5,gl=.15)
    for i in range(9): a=i*.7+r.uniform(-.2,.2); b.leaf((0,.002,0),(math.cos(a),r.uniform(.25,.7),math.sin(a)),r.uniform(.09,.13),.030,A(*GD)*r.uniform(.85,1.15),curl=1.0,fold=.35,nu=10,wave=.08,seed=i,tr=.45,gl=.15,prof=lambda t:(np.sin(np.pi*np.clip(t,0,1)**1.4)**.8+.10)*(1+.08*np.sin(t*34)))
    fin("flower",p,b,.05,440)
def job_herb():
    p,b=P(),P(); r=rnd(8)
    def sprig(q,h,lx,lz,n,fl):
        pts=curve([(lx*.2,0,lz*.2),(lx*.5,h*.5,lz*.5),(lx,h,lz)],8); q.tube(pts,np.linspace(.0034,.0016,len(pts)),(.44,.42,.34) if q is b else (.50,.44,.42),6); at=lambda t:np.array([np.interp(t*h,pts[:,1],pts[:,i]) for i in range(3)])
        for i in range(n):
            t=.14+.62*i/n; L=.062*(1.15-.55*t)
            for s in(0,math.pi): a=i*1.571+s+.3; q.leaf(at(t),(math.cos(a),.42,math.sin(a)),L,L*.52,A(.34,.55,.27)*r.uniform(.85,1.12),curl=.85,fold=.30,nu=8,nv=4 if 0 else 5,tr=.5,gl=.12,wave=.05,seed=i,prof=lambda t:(np.sin(np.pi*np.clip(t,0,1)**.85)**.8+.04)*(1+.09*np.sin(t*36)))
        if fl:
            for i in range(34): t=.74+.27*i/34; a=i*2.39996; R=.0085*(1.25-.9*(i/34)); c=at(min(t,1))+A(0,max(t-1,0)*h,0); q.ball(c+A(math.cos(a)*R,0,math.sin(a)*R),(.0034,.0045,.0034),A(.60,.40,.86)*r.uniform(.8,1.15),5,4,gl=.1,tr=.5,tint=.6)
    sprig(p,.30,.02,.01,7,True); sprig(p,.24,-.055,.030,5,True); sprig(p,.21,.040,-.050,5,True)
    for i in range(4): a=i*1.6+.5; sprig(b,.10+.02*i,math.cos(a)*.07,math.sin(a)*.07,4,False)
    fin("herb",p,b,.055,520)
def job_fruit():
    p=P(); R=.042
    def f(v): r=np.linalg.norm(v[:,[0,2]],axis=1); a=np.arctan2(v[:,2],v[:,0]); y=v[:,1]; k=1+.030*np.cos(a*5)*ss(.2,-1,y/R); d=np.linalg.norm(np.stack([r/k,y*1.06+.0],1),axis=1)-R; d=d+.030*np.exp(-(r/.0125)**2)*ss(.0,1,y/R)+.012*np.exp(-(r/.010)**2)*ss(0,-1,y/R); return d*.85
    def col(v,n): a=np.arctan2(v[:,2],v[:,0]); y=v[:,1]/R; k=ss(-.7,.8,np.cos(a-.6)*.8+y*.15+.25*noise(v,90,4)); s=ss(.45,.95,noise(np.stack([a*12,y*1.2,0*a],1),1.0,3))*.35; c=A(.78,.74,.26)*(1-k[:,None])+A(.80,.13,.10)*k[:,None]; c=c*(1-s[:,None]*.35)+A(.93,.70,.30)*s[:,None]*.35; r=np.linalg.norm(v[:,[0,2]],axis=1); m=(ss(.015,.004,r)*(np.abs(y)>.5))[:,None]; return c*(1-m)+A(.52,.46,.18)*m
    p.sdf(f,(-.05,-.05,-.05),(.05,.05,.05),.0021,1500,col,gl=.65,tr=.12); p.tube(curve([(0,.024,0),(.002,.040,0),(.008,.056,.002)],5),np.linspace(.0016,.0024,11),(.36,.26,.15),6); p.leaf((.004,.046,0),(.8,.35,.5),.050,.026,GR,curl=.9,fold=.3,nu=10,tr=.5,gl=.2); [p.ball((math.cos(i*1.257)*.0035,-.0365,math.sin(i*1.257)*.0035),(.0015,.003,.0015),(.30,.22,.12),5,4) for i in range(5)]; fin("fruit",p,None,.03,260)
def job_shell():
    p=P(); nr=15; th=np.linspace(-1.22,1.22,nr*4+1); R=.043
    def surf(o,t):
        r=np.linspace(.02,1,11)[:,None]; q=th[None]; rib=np.cos(q*nr*2*np.pi/2.44)*.5+.5; e=1+.035*rib*r**2-.10*(np.abs(q)/1.22)**4; rad=R*r*e; dome=.021*(np.sin(np.clip(r,0,1)*np.pi*.80+.34)-.33)*(1-.45*(q/1.22)**2)+.0016*rib*r; return np.stack([np.sin(q)*rad,dome*o+t,np.cos(q)*rad-.02],-1),r,rib
    X,r,rib=surf(1,0); band=.5+.5*np.sin(r*26+.6*np.sin(th*3)); c=(A(.93,.62,.48)[None,None]*(1-band[...,None]*.45)+A(.98,.92,.84)*band[...,None]*.45)*(.80+.24*rib[...,None]); p.grid(X,c,gl=.45,tr=.15,ty=5,uv=np.stack(np.broadcast_arrays(r,(th[None]+1.22)/2.44),-1))
    if p.q[-1][1][:,1].mean()<0: q=p.q[-1]; p.q[-1]=(q[0],-q[1],q[2][:,[0,2,1]])+q[3:]
    Y,_,_=surf(1,-.0016); p.grid(Y,A(.96,.86,.88)*(.92+.08*rib[...,None]),gl=.8,tr=.15,ty=5,uv=np.stack(np.broadcast_arrays(r,(th[None]+1.22)/2.44),-1))
    if p.q[-1][1][:,1].mean()>0: q=p.q[-1]; p.q[-1]=(q[0],-q[1],q[2][:,[0,2,1]])+q[3:]
    for s in(-1,1): u=np.linspace(0,1,5)[:,None]; v=np.linspace(0,1,4)[None]; E_=np.stack([s*(.003+.0165*u*(1-.25*v)),.0035+.001*np.sin(v*9)*u-.002*u+0*v,-.0235+.012*v*(1-.1*u)],-1); p.grid(E_,(.93,.74,.60),gl=.4,ty=0); q=p.q[-1]; p.q[-1]=(q[0],np.where(q[1][:,1:2]<0,-q[1],q[1]),q[2])+q[3:]
    fin("shell",p,None,.02,300)
def job_glow():
    p,b=P(),P(); r=rnd(11)
    for x,z,h,R,l,s in((0,0,.200,.046,.02,1),(.052,.020,.135,.032,.045,2),(-.045,.030,.110,.027,-.04,3),(.010,-.050,.085,.022,.01,4),(-.025,-.035,.055,.015,-.02,5)):
        pts=curve([(x*.5,-.01,z*.5),(x*.8+l*.2,h*.45,z*.8),(x+l,h*.95,z*1.2)],8); t=np.linspace(0,1,len(pts)); p.tube(pts,R*(.15-.05*t+.10*np.exp(-t*9)),A(.62,.72,.80),10,gl=.4,tr=.8,em=.10+.25*t[:,None].repeat(11,1).reshape(-1) if 0 else .12,tint=.5); cap_(p,pts[-1]-A(0,R*.25,0),R,R*1.05,(.80,.86,.92),(9 if s<3 else 6,(.95,1,1),.6,1.3),gill=(.75,.95,1),n=20 if s<3 else 12,tint=1.,em=.18,rim=-.12,tr=.8,gem=.85,seed=s)
    for i in range(16): a=r.uniform(0,6.28); q=r.uniform(.02,.09); pts=curve([(math.cos(a)*q*.4,-.004,math.sin(a)*q*.4),(math.cos(a)*q,.012,math.sin(a)*q),(math.cos(a)*q*1.35,r.uniform(.02,.05),math.sin(a)*q*1.35)],4); b.tube(pts,np.linspace(.0030,.0012,len(pts)),(.45,.50,.55),5,tint=.6,tr=.4); b.ball(pts[-1],.0036,(.9,1,1),7,5,em=1.2,tint=1.)
    fin("glow",p,b,.055,520)
def job_spore():
    p,b=P(),P(); c=A(0,.105,0)
    def f(v): q=v-c; a=np.arctan2(q[:,2],q[:,0]); k=1+.075*np.cos(a*8); r=np.linalg.norm(q[:,[0,2]],axis=1)/k; y=q[:,1]; d=np.linalg.norm(np.stack([r,y*np.where(y>0,.78,1.0)],1),axis=1)-.056; return smin(d,cap(v,(0,-.01,0),(0,.07,0),.017,.011),.030)*.9
    def col(v,n): q=v-c; a=np.arctan2(q[:,2],q[:,0]); k=ss(-.3,.9,np.cos(a*8))[:,None]; y=ss(-.05,.07,q[:,1])[:,None]; s=ss(.35,.6,noise(v,150,6))[:,None]*.3; return (A(.55,.42,.52)*(1-k)+A(.86,.74,.62)*k)*(1-.25*y)*(1-s)+A(.95,.85,.55)*s
    p.sdf(f,(-.075,-.02,-.075),(.075,.19,.075),.0030,2100,col,gl=.30,tr=.55,tint=.7)
    v=p.q[-1]; a=np.arctan2(v[0][:,2],v[0][:,0]); v[5][:,0]=ss(-.86,-1,np.cos(a*8))*ss(.02,.05,v[0][:,1]-.05)*ss(.175,.15,v[0][:,1])*.9
    for i in range(8): a=i*math.pi/4; d=A(math.cos(a),0,math.sin(a)); p.tube(curve([A(0,.172,0)+d*.004,A(0,.190,0)+d*.014,A(0,.194,0)+d*.030,A(0,.184,0)+d*.040],5),np.linspace(.0040,.0010,16),(.86,.62,.44),6,tint=.5,tr=.4); p.ball(A(0,.184,0)+d*.041,.0034,(1,.95,.7),7,5,em=1.0,tint=.4)
    for i in range(11): a=i*.571+.2; b.leaf((0,.0,0),(math.cos(a),.45+.25*math.sin(i*3),math.sin(a)),.115,.040,(.46,.44,.50),curl=1.3,fold=.4,nu=10,tint=.7,tr=.5,gl=.35,wave=.10,seed=i)
    fin("spore",p,b,.06,480)
def job_star():
    p,b=P(),P(); r=rnd(14); top=A(.02,.32,.01); pts=curve([(0,0,0),(-.018,.13,.006),(.006,.25,0),top],7); p.tube(pts,np.linspace(.0052,.0034,len(pts)),(.50,.56,.62),9,tint=.5,tr=.5,gl=.4); ax=nz(A(.12,1,.22)); B=face(ax,(0,0,1)); w=lambda x,y,z:B@A(x,y,z); pr=lambda t:np.clip(t*4,.25,1)*np.clip(1-t,0,1)**.62*1.45+.004
    for k,(n,L,W,e,c) in enumerate(((7,.115,.042,.05,(.70,.76,.92)),(7,.092,.036,.42,(.84,.88,.98)),(5,.060,.026,.95,(.97,.98,1)))):
        for i in range(n): a=(i+.5*k)*2*np.pi/n; p.leaf(top+w(math.cos(a)*.007,math.sin(a)*.007,.003*k),w(math.cos(a),math.sin(a),e),L*r.uniform(.94,1.05),W,c,up=ax,curl=.75-.3*k,fold=.45,prof=pr,nu=13,nv=7,ty=9,gl=.45,tr=1.0,tint=1.-.15*k,em=.10+.05*k,wave=.05,seed=i)
    for i in range(15): a=i*2.4; q=.004+.010*math.sqrt(i/15); e=top+w(math.cos(a)*q*2.3,math.sin(a)*q*2.3,.052-.6*q); p.tube(curve([top,top+w(math.cos(a)*q,math.sin(a)*q,.025),e],4),.0009,(.9,.95,1),5,tr=.6,em=.3); p.ball(e,.0030,(1,.93,.62),7,5,em=1.6)
    p.ball(top+ax*.004,(.011,.009,.011),(.9,.85,.6),12,8,em=.35,gl=.4)
    for y,a in((.10,.4),(.17,2.6),(.23,4.6)): c=np.array([np.interp(y,pts[:,1],pts[:,i]) for i in range(3)]); p.leaf(c,(math.cos(a),.8,math.sin(a)),.085,.022,(.42,.52,.56),curl=1.5,fold=.4,nu=11,tint=.6,tr=.6,gl=.4)
    for i in range(8): a=i*.785; b.leaf((0,0,0),(math.cos(a),.55,math.sin(a)),.13,.036,(.36,.46,.50),curl=1.5,fold=.45,nu=11,tint=.6,tr=.5,gl=.4,seed=i)
    fin("star",p,b,.06,560)
def job_jelly():
    p,b=P(),P(); r=rnd(17); P0=A(0,.15,0); p.tube(curve([(0,0,0),(.012,.08,0),P0,(-.02,.19,.01)],6),np.linspace(.0048,.0020,19),(.55,.50,.62),8,tint=.5,tr=.5,gl=.4)
    for i in range(8): a=i*2.4; R=r.uniform(.020,.031); h=.055+.0165*i; d=A(math.cos(a),0,math.sin(a))*(.052-.0032*i); c=d+A(0,h,0); s0=A(.008*math.sin(h*20),h+.030,0); p.tube(curve([s0,(s0+c)/2+A(0,.016,0),c+A(0,R*.9,0)],4),.0014,(.55,.50,.62),5,tint=.5); p.ball(c,(R,R*1.06,R),(.95,.78,.86),18,12,ty=7,gl=1.0,tr=1.0,tint=1.,em=.08); p.ball(c+A(0,R*1.02,0),(R*.30,R*.14,R*.30),(.45,.42,.40),8,4,tint=.3)
    for i in range(9): a=i*.698; b.leaf((0,0,0),(math.cos(a),.35+.3*(i%2),math.sin(a)),.10,.045,(.44,.42,.54),curl=1.2,fold=.35,nu=9,tint=.7,tr=.6,gl=.5,seed=i)
    fin("jelly",p,b,.055,520)
def stone(f,cell,tris,col,lo,hi,p,**k): p.sdf(f,lo,hi,cell,tris,col,ty=3,**k)
def rocky(b,R,seed,col): r=rnd(seed); ds=[(nz(r.normal(size=3)*A(1,.6,1)),r.uniform(.70,1.0)) for _ in range(13)]; f=lambda v:np.maximum.reduce([(v*A(1,3.0,1)+A(0,.004,0))@d-R*q for d,q in ds])*.4+.0012*noise(v,140,seed); stone(f,R/13,620,lambda v,n:A(*col)*(1+.16*noise(v,90,seed+1))[:,None],(-R*1.5,-R*.9,-R*1.5),(R*1.5,R*.9,R*1.5),b,gl=.08)
def job_crystal():
    p,b=P(),P(); r=rnd(21); rocky(b,.082,4,(.60,.56,.62))
    for i in range(23): t=math.sqrt((i+.3)/23)*1.15; a=i*2.39996; d=A(math.sin(t)*math.cos(a),math.cos(t),math.sin(t)*math.sin(a)); L=(.205-.085*t)*r.uniform(.72,1.1); p.crystal(d*A(.018,.018,.018)+A(0,.018,0),d,L,.0095*r.uniform(.7,1.25)*(1.2-.35*t),A(.80,.86,.97)*r.uniform(.85,1.1),tw=r.uniform(0,1),gl=1.,tr=.9,em=.14,tint=.8)
    for i in range(12): a=i*.55; b.crystal((math.cos(a)*.055,.012,math.sin(a)*.055),(math.cos(a)*.7,1,math.sin(a)*.7),r.uniform(.02,.045),.0050,(.7,.75,.9),gl=1.,tr=.9,em=.06,tint=.8)
    fin("crystal",p,b,.07,430,two=False)
def job_frost():
    p,b=P(),P(); r=rnd(23)
    for i in range(13):
        a=i*2.39996; e=.18+1.05*(i/13)**1.2; L=(.150-.055*(i/13))*r.uniform(.85,1.1); d=nz(A(math.cos(a),e,math.sin(a))); n=11; S=[]; q=A(0,.004,0); h=d.copy()
        for j in range(n): S.append(q); q=q+h*L/n; h=nz(h+A(0,-.045+.02*e,0)+nz(np.cross(d,A(0,1,0)))*.03*math.sin(i))
        S=np.array(S); p.tube(S,np.linspace(.0022,.0006,n),(.88,.95,1),5,gl=1.,tr=1.,em=.12,ty=2)
        for j in range(1,n-1):
            t=nz(S[j+1]-S[j]); sd=nz(np.cross(t,A(0,1,0))); m=L*.26*math.sin(math.pi*(j/n)**.8)
            for s in(-1,1): p.leaf(S[j],t*.75+sd*s+A(0,.12,0),m*r.uniform(.8,1.15),.0085,(.86,.94,1),curl=.35,fold=.5,nu=4,nv=3,ty=2,gl=1.,tr=1.,em=.10,prof=lambda t:np.clip(1-t,0,1)**.7*np.clip(t*6+.4,0,1)+.02)
    for i in range(14): a=i*.449; b.crystal((math.cos(a)*r.uniform(.01,.05),-.004,math.sin(a)*r.uniform(.01,.05)),(math.cos(a),.9,math.sin(a)),r.uniform(.02,.05),.0055,(.80,.90,1),gl=1.,tr=.9,em=.05)
    fin("frost",p,b,.05,620)
def job_rose():
    p=P(); r=rnd(29); Q=[]
    for i in range(24): t,a=fib(24)[i]; d=sph(t,a)*A(1,.75,1); n=nz(np.cross(d,r.normal(size=3))); Q.append((d*.030*r.uniform(.4,1.15),np.stack([nz(np.cross(n,d)),n,nz(np.cross(np.cross(n,d),n))],1),r.uniform(.024,.036)))
    def f(v): o=None; 
    def f(v):
        o=1e9
        for c,M,R in Q: q=(v-c)@M; k=np.sqrt(q[:,0]**2+q[:,2]**2*1.25)/R; o=np.minimum(o,np.maximum(np.abs(q[:,1])-.0030*(1.2-k**2*.95),(k-1)*R)*.8)
        return o+.0004*noise(v,420,2)
    stone(f,.0022,3000,lambda v,n:(A(.90,.74,.58)*(.66+.5*np.clip(np.linalg.norm(v,axis=1)/.06,0,1))[:,None])*(1+.10*noise(v,200,3))[:,None],(-.072,-.062,-.072),(.072,.062,.072),p,gl=.35,tr=.35); fin("rose",p,None,.035,420,two=False)
def job_obsid():
    p=P(); r=rnd(31); ds=[(nz(r.normal(size=3)),r.uniform(.026,.043)) for _ in range(15)]; hol=[(nz(r.normal(size=3)),r.uniform(.045,.085)) for _ in range(13)]
    def f(v):
        o=np.maximum.reduce([v@d-q for d,q in ds])
        for d,R in hol: w=np.linalg.norm(v-d*(.030+R),axis=1); o=np.maximum(o,-(w-R)+.0005*np.sin((np.linalg.norm(v-d*.040-A(d[1],d[2],d[0])*.02,axis=1))*820)*ss(.05,.0,w-R))
        return o*.8
    stone(f,.0022,2200,lambda v,n:A(.13,.12,.15)*(1+.25*noise(v,80,3))[:,None]+A(.10,.03,.02)*ss(.4,.9,noise(v*A(1,6,1),50,5))[:,None],(-.055,-.055,-.055),(.055,.055,.055),p,gl=1.); p.q[-1][5][:,1]=2; p.q[-1][6][:,:2]=.5; fin("obsid",p,None,.03,360,two=False)
def job_meteor():
    p=P(); r=rnd(37); hol=[(nz(r.normal(size=3)),r.uniform(.010,.017)) for _ in range(46)]
    def f(v):
        o=ell_(v,(0,0,0),(.050,.036,.042))+.004*noise(v,34,2)
        for d,R in hol: c=d*A(.050,.036,.042)/np.sqrt(((d*A(1,1,1))**2).sum())+d*R*.55; o=-smin(-o,np.linalg.norm(v-c,axis=1)-R,.0025)
        return o*.85
    def col(v,n): k=ss(-.1,.7,noise(v,55,4)+.35*noise(v,170,5))[:,None]; return A(.44,.40,.39)*(1-k)+A(.60,.44,.32)*k
    stone(f,.0024,2400,col,(-.062,-.050,-.056),(.062,.050,.056),p,gl=.55); fin("meteor",p,None,.03,340,two=False)
def job_vial():
    p=P(); pr=lambda q,c,**k:p.g(lambda g:g.lathe(q,(1,1,1),seg=24),**k).col(c); pr([(0,-.050),(.012,-.050),(.0165,-.046),(.0175,-.040),(.0175,.026),(.0160,.032),(.0125,.037)],(1,1,1),gl=1.,tr=1.,ty=8); v=p.q[-1]; v[6][:,0]=np.clip((v[0][:,1]+.05)/.1,0,1); pr([(.0128,.036),(.0150,.037),(.0150,.040),(.0150,.054),(.0138,.057),(0,.057)],(.80,.82,.85),gl=.8); [pr([(.0151,y),(.0157,y+.0008),(.0151,y+.0016)],(.55,.57,.60),gl=.8) for y in(.0405,.0435,.0465,.0495)]; pr([(.0177,-.012),(.0179,-.0115),(.0179,.0085),(.0177,.009)],(.95,.95,.92),gl=.1); pr([(.0180,-.0105),(.0180,-.0070)],(.95,.50,.12),gl=.2); fin("vial",p,None,.02,200,two=False)
def job_log():
    def make(L,R,seed,cut2=True):
        p=P(); ns=34; a=np.linspace(0,2*np.pi,ns+1); x=np.linspace(-L/2,L/2,15); r0=rnd(seed); ph=r0.uniform(0,6,8); rr=lambda x_,a_:R*(1+.05*np.sin(a_*2+ph[0])+.035*np.sin(a_*3+x_*4/R*.1+ph[1])+.028*np.sign(np.sin(a_*11+1.6*np.sin(x_/R*1.4+ph[2])))*np.abs(np.sin(a_*11+1.6*np.sin(x_/R*1.4+ph[2])))**.6); X=np.stack([np.stack([np.full(ns+1,q),np.cos(a)*rr(q,a),np.sin(a)*rr(q,a)],1) for q in x]); X[:,-1]=X[:,0]; crack=np.sin(a[None]*11+1.6*np.sin(x[:,None]/R*1.4+ph[2])); c=A(.58,.47,.37)*(.80+.28*crack[...,None]); p.grid(X,c,ty=6,uv=np.stack(np.broadcast_arrays((x[:,None]+L/2)/L,a[None]/6.2832),-1),gl=.05,tint=1.)
        q=p.q[-1]; m=(q[1][:,1]*q[0][:,1]).mean()
        if m<0: p.q[-1]=(q[0],-q[1],q[2][:,[0,2,1]])+q[3:]
        for e in((-1,1) if cut2 else (1,)):
            t=np.linspace(0,1,9)[:,None]; E_=np.stack([np.broadcast_to(e*(L/2+.012*R*np.cos(t*9)),(9,ns+1)),np.cos(a)[None]*t*rr(e*L/2,a),np.sin(a)[None]*t*rr(e*L/2,a)],-1); p.grid(E_,(.96,.80,.58),tint=1.,ty=1,uv=np.stack(np.broadcast_arrays(t,a[None]/6.2832),-1),gl=.12,tr=.1); q=p.q[-1]; n=np.tile(A(e,0,0),(len(q[0]),1)); F=q[2]; g=np.cross(q[0][F[:,2]]-q[0][F[:,0]],q[0][F[:,1]]-q[0][F[:,0]]); F=np.where((g[:,0:1]*e)<0,F[:,[0,2,1]],F); p.q[-1]=(q[0],n,F)+q[3:]
        return p
    fin("log",make(.50,.068,3),None,.05,260,two=False)
    p=make(.42,.17,5,False); q=[(x[0]@Rz(math.pi/2).T,x[1]@Rz(math.pi/2).T)+x[2:] for x in p.q]; p.q=q; V=p.q[0][0]; k=ss(.02,-.2,V[:,1]); an=np.arctan2(V[:,2],V[:,0]); s=1+k*(.35+.45*np.clip(np.cos(an*5),0,1)); V[:,0]*=s; V[:,2]*=s; fin("stump",p,None,.12,330,two=False)
def job_cat(): # 목각 고양이
    p=P(); wood=lambda v,n:A(.80,.56,.34)*(1+.16*np.sin((np.linalg.norm(v[:,[0,2]]*A(1,.7),axis=1)+.004*noise(v,60,2))*900))[:,None]
    def f(v): q=np.stack([np.abs(v[:,0]),v[:,1],v[:,2]],1); d=U(.016,ell_(v,(0,-.018,.008),(.024,.034,.028)),ell_(v,(0,.032,-.010),(.0225,.0195,.0200)),ell_(q,(.013,-.040,-.018),(.0085,.010,.014))); d=smin(d,np.maximum(cap(q,(.0115,.042,-.008),(.0165,.064,-.006),.0085,.0015),-(q[:,2]+.016)),.004); d=smin(d,chain(v,[A(.010,-.046,.034),A(.036,-.044,.020),A(.034,-.040,-.008)],(.0065,.0058,.0045),.006),.006); d=smin(d,ell_(v,(0,.026,-.028),(.009,.006,.006)),.006); return np.maximum(d,-(v[:,1]+.049))+.00035*noise(v,260,3)
    p.sdf(f,(-.045,-.056,-.045),(.050,.070,.050),.0019,2400,wood,gl=.30); [p.ball((s*.0088,.0345,-.0278),(.0037,.0044,.0022),(.05,.05,.06),9,6,gl=1.) for s in(-1,1)]; p.ball((0,.0285,-.0342),(.0022,.0015,.0012),(.25,.12,.08),6,4); [p.tube([(s*.006,.0262,-.0325),(s*.024,.0262+.003*k,-.031)],.00035,(.12,.10,.09),4) for s in(-1,1) for k in(-1,0,1)]; fin("cat",p,None,.03,300,two=False)
jobs={k[4:]:v for k,v in list(globals().items()) if k.startswith("job_") and v.__code__.co_filename.endswith("build_forage.py")}; sel=sys.argv[2:] or list(jobs)
if __name__=="__main__":
    out.clear()
    with ThreadPoolExecutor(4) as ex: [q.result() for q in [ex.submit(jobs[k]) for k in sel]]
    save(sys.argv[1],out); print("forage",len(out),sum(len(a["F"]) for a,_ in out.values()))
