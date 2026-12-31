"""유기체 조형: 거리장 합성 -> 등치면 -> 단순화 -> 거리장 법선. 장갑(스키닝), 공구, 외계 동물
pip install scikit-image fast-simplification"""
import sys; sys.path.insert(0,"tools")
from geo import *
from skimage.measure import marching_cubes
import fast_simplification as fs
from concurrent.futures import ThreadPoolExecutor
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def cap(p,a,b,ra,rb=None):
    a,b=A(*a),A(*b); rb=ra if rb is None else rb; d=b-a; t=np.clip((p-a)@d/(d@d),0,1); return np.linalg.norm(p-a-t[:,None]*d,axis=1)-(ra+(rb-ra)*t)
def chain(p,P,R,k=.0):
    o=None
    for i in range(len(P)-1): c=cap(p,P[i],P[i+1],R[i],R[i+1]); o=c if o is None else smin(o,c,k)
    return o
def ell_(p,c,r,M=None): q=p-A(*c); q=q if M is None else q@M; r=A(*r); k0=np.linalg.norm(q/r,axis=1); k1=np.linalg.norm(q/r/r,axis=1); return k0*(k0-1)/np.maximum(k1,1e-9)
def box_(p,c,h,r,M=None): q=p-A(*c); q=q if M is None else q@M; d=np.abs(q)-(A(*h)-r); return np.linalg.norm(np.maximum(d,0),axis=1)+np.minimum(d.max(1),0)-r
def smin(a,b,k):
    if k<=0: return np.minimum(a,b)
    h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def U(k,*d):
    o=d[0]
    for x in d[1:]: o=smin(o,x,k)
    return o
def noise(p,f,seed=0):
    r=np.random.default_rng(seed); o=0
    for i in range(7): d=nz(r.normal(size=3)); o=o+np.sin(p@d*f*(1+.23*i)+r.uniform(0,6.3)+1.3*np.sin(p@nz(r.normal(size=3))*f*.7))
    return o/4
def grad(f,p,e): g=np.stack([f(p+A(*d)*e)-f(p-A(*d)*e) for d in np.eye(3)],1); return nz(g)
def mesh(f,lo,hi,cell,tris):
    lo,hi=A(*lo),A(*hi); n=np.ceil((hi-lo)/cell).astype(int)+1; X=np.stack(np.meshgrid(*[lo[i]+cell*np.arange(n[i]) for i in range(3)],indexing="ij"),-1).reshape(-1,3); D=np.concatenate([f(X[i:i+200000]) for i in range(0,len(X),200000)]).reshape(n); v,F,_,_=marching_cubes(D,0,spacing=(cell,)*3); v=v+lo
    if len(F)>tris: v,F=fs.simplify(v.astype('f4'),F.astype('i4'),target_count=tris,agg=4); v=v.astype(float)
    for _ in range(3): g=grad(f,v,cell*.25); v=v-g*np.clip(f(v),-cell,cell)[:,None]*.9
    N=grad(f,v,cell*.4); g=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]); bad=(g*N[F].sum(1)).sum(1)>0; F=F.copy(); F[bad]=F[bad][:,[0,2,1]]; return v,N,F
def ao(f,v,n,ds): o=0
def occl(f,v,n,ds):
    o=np.zeros(len(v)); w=0
    for i,d in enumerate(ds): k=.75**i; o+=k*np.clip(f(v+n*d)/d,0,1); w+=k
    return np.clip(o/w,0,1)**1.4
out={}; put=lambda k,V,N,F,C,UV,U2,c0:out.__setitem__(k,(dict(V=V,N=N,F=F,C=np.clip(C,0,1),UV=UV,U2=U2),np.hstack([np.clip(c0[:,:3],0,1)**2*4,c0[:,3:]])))
def merge(*q): # (V,N,F,C,UV,U2,c0)
    n=0; o=[[] for _ in range(7)]
    for x in q:
        for i in range(7): o[i].append(x[i]+n if i==2 else x[i])
        n+=len(x[0])
    return [np.vstack(x) for x in o]
# ---------- 장갑 ----------
J=np.zeros((26,3)); J[1]=(0,0,.065)
for i,q in {2:[(-.020,-.012,.045),(-.043,-.024,.013),(-.060,-.032,-.017),(-.071,-.038,-.044)],6:[(-.018,0,.035),(-.026,.002,-.030),(-.029,0,-.068),(-.030,-.002,-.092),(-.031,-.004,-.114)],11:[(-.003,.002,.033),(-.003,.005,-.034),(-.003,.003,-.078),(-.003,.001,-.105),(-.003,-.001,-.128)],16:[(.010,0,.034),(.018,.002,-.028),(.021,0,-.069),(.022,-.002,-.095),(.023,-.004,-.117)],21:[(.022,-.003,.036),(.037,-.003,-.020),(.043,-.005,-.051),(.046,-.007,-.070),(.048,-.009,-.089)]}.items(): J[i:i+len(q)]=q
CH=[[2,3,4,5],[7,8,9,10],[12,13,14,15],[17,18,19,20],[22,23,24,25]]; RR=[[.0185,.0155,.0135,.0118],[.0132,.0118,.0108,.0096],[.0135,.0122,.0111,.0099],[.0130,.0117,.0106,.0095],[.0120,.0106,.0097,.0088]]
def fing(p,i):
    c=CH[i]; d=chain(p,J[c],RR[i],.004); s=1e9
    for j in (1,2): # 관절 주름
        w=np.linalg.norm(p-J[c[j]],axis=1); d=d+.0009*np.exp(-(w/.010)**2)*np.sin(w*1500)
    return d
def palm(p):
    d=U(.022,ell_(p,(-.012,-.001,-.010),(.026,.0165,.040)),ell_(p,(.014,-.002,-.005),(.026,.0160,.040)),ell_(p,(-.020,-.010,.022),(.024,.017,.034)),ell_(p,(.018,-.007,.028),(.021,.016,.036)),cap(p,(0,-.002,.045),(0,-.002,.085),.0275,.031)); return d
def glove(p):
    d=palm(p); fs_=[fing(p,i) for i in range(5)]; d=smin(d,fs_[0],.020); r=None
    for i in range(1,5): r=fs_[i] if r is None else smin(r,fs_[i],.0025); d=smin(d,fs_[i],.011)
    d=smin(d,box_(p,(-.001,.0165,.004),(.0225,.0065,.028),.005,Rx(-.05)),.004) # 손등 보호판
    for i in range(1,5): d=smin(d,ell_(p,J[CH[i][0]]+A(0,.0105,.001),(.0092,.0055,.0095)),.003) # 너클
    d=np.minimum(d,np.maximum(cap(p,(0,-.002,.066),(0,-.002,.120),.0375,.0425),np.maximum(.071-p[:,2],p[:,2]-.121))) # 소매
    d=np.maximum(d,-np.maximum(cap(p,(0,-.002,.10),(0,-.002,.14),.0385,.0395),.105-p[:,2])); return d
def build_glove():
    f=glove; v,n,F=mesh(f,(-.095,-.062,-.148),(.068,.052,.126),.0019,7600); o=occl(f,v,n,[.004,.009,.016]); fd=np.stack([chain(v,J[CH[i]],RR[i]) for i in range(5)],1); k=fd.argmin(1); fm=fd.min(1); pd=palm(v); i0=np.zeros(len(v)); i1=np.zeros(len(v)); w=np.zeros(len(v))
    for i in range(5):
        m=np.where((k==i)&(fm<.010)&(v[:,2]<(.03 if i else .055)))[0]; c=J[CH[i]]; L=np.linalg.norm(np.diff(c,axis=0),axis=1); sj=np.concatenate([[0],np.cumsum(L)]); best=np.full(len(m),1e9); s=np.zeros(len(m))
        for j in range(3):
            d=(c[j+1]-c[j])/L[j]; t=(v[m]-c[j])@d; t=np.maximum(t,0) if j else t; t=np.minimum(t,L[j]) if j<2 else t; q=np.linalg.norm(v[m]-c[j]-t[:,None]*d,axis=1); u=q<best; best[u]=q[u]; s[u]=sj[j]+t[u]
        jn=np.abs(s[:,None]-sj[None,:3]).argmin(1); h=np.array([.013 if i else .018,.0085,.007])[jn]; i0[m]=np.where(jn==0,0,1+i*3+jn-1); i1[m]=1+i*3+jn; w[m]=ss(-h,h,s-sj[jn])
        if i: w[m]*=np.where(jn==0,ss(.012,.004,fm[m]),1)
    t=np.full(len(v),-3.0) # UV.x: 손가락 관절 좌표(0 첫마디 1 둘째 2 셋째 3 끝) UV.y: 손바닥 쪽
    for i in range(5):
        m=np.where((k==i)&(fm<.012))[0]; c=J[CH[i]]; L=np.linalg.norm(np.diff(c,axis=0),axis=1); best=np.full(len(m),1e9); u=np.zeros(len(m))
        for q in range(3): d=(c[q+1]-c[q])/L[q]; x=(v[m]-c[q])@d; x=np.maximum(x,0) if q else x; x=np.minimum(x,L[q]) if q<2 else x; e=np.linalg.norm(v[m]-c[q]-x[:,None]*d,axis=1); b=e<best; best[b]=e[b]; u[b]=q+x[b]/L[q]
        t[m]=np.maximum(u,-3)
    und=np.where(v[:,2]<.060,-n[:,1],-1); C=np.tile(A(.84,.85,.87),(len(v),1)); ac=np.zeros(len(v)); L=np.full(len(v),30.0); sc=np.full(len(v),14.0)
    c0=np.stack([i0/255,i1/255,w,o],1); return v,n,F,np.hstack([C,1-ac[:,None]]),np.stack([t,und],1),np.stack([L,sc],1),c0
def gear(g,z=.0,small=False): # 딱딱한 부품 -> 같은 형식 (손바닥 뼈)
    a=G.arr(g); c0=np.zeros((len(a["V"]),4)); c0[:,3]=1; return a["V"],a["N"],a["F"],a["C"],a["UV"],a["U2"],c0
def job_glove():
    q=build_glove(); g=G(); D=(.10,.105,.12); ME=(.55,.56,.60); g.tex=5; g.sc=6; g.lathe([(.0385,.0665),(.0425,.0675),(.0435,.0695),(.0425,.0725),(.0385,.0735)],ME,(0,-.002,0),Rx(math.pi/2),30)
    g.tex=20; g.rbox((-.001,.0245,.006),(.030,.006,.034),D,.0025,seg=2); g.tex=102; g.rbox((-.001,.0278,.002),(.022,.0008,.018),(.10,.42,.55),.0003,seg=1); [g.rbox((-.009+i*.005,.0284,.006-.002*h),(.0030,.0006,.004*h),(.45,.95,1),.0002,seg=1) for i,h in enumerate([1,2.4,1.6,3])]; g.rbox((.0125,.0278,.018),(.004,.001,.004),(.3,1,.5),.0004,seg=1)
    r=merge(q,gear(g)); put("glove_r",*r); m=A(-1,1,1); put("glove_l",r[0]*m,r[1]*m,r[2][:,[0,2,1]],r[3],r[4],r[5],r[6]); np.save(sys.argv[1]+".j.npy",J)
def job_tool():
    g=G(); W=(.88,.89,.91); D=(.10,.105,.12); ME=(.60,.61,.65); O=(.95,.5,.15); g.tex=0; g.sc=5
    g.rbox((0,.020,-.055),(.050,.050,.165),W,.012,seg=4); g.tex=4; g.sc=12; g.rbox((0,-.018,-.005),(.040,.050,.052),D,.012,Rx(.28),seg=3); g.rbox((0,-.062,.016),(.034,.060,.040),D,.011,Rx(.28),seg=3); g.tex=0; g.sc=5
    g.acc=True; [g.rbox((s*.0262,.026,-.060),(.0022,.016,.110),O,.001) for s in(-1,1)]; g.rbox((0,.0465,-.090),(.022,.004,.070),O,.002); g.acc=False; g.tex=5; g.sc=8
    g.lathe([(.0,-.262),(.0125,-.262),(.0150,-.258),(.0165,-.246),(.0165,-.236),(.0125,-.230),(.0125,-.205),(.0165,-.200),(.0165,-.190),(.0125,-.185),(.0125,-.165),(.0225,-.158),(.0235,-.140),(.0225,-.130)],[D,ME,ME,ME,D,D,D,ME,ME,D,D,ME,ME],(0,.022,0),Rx(math.pi/2),26,flip=None)
    for i in range(3): a=i*2*np.pi/3+np.pi/2; B=Rz(a); g.tube([A(0,.022,-.150)+B@A(.021,0,0),A(0,.022,-.200)+B@A(.024,0,0),A(0,.022,-.236)+B@A(.018,0,0)],[.0032,.0032,.0024],ME,8)
    g.tex=20; g.rbox((0,.058,.006),(.046,.006,.040),D,.0028,Rx(.55),seg=2); g.rbox((0,.050,.000),(.020,.016,.020),D,.004); [g.rbox((s*.027,.012,-.012-.010*i),(.003,.016,.004),D,.0014,seg=1) for s in(-1,1) for i in range(4)]; g.tube(curve([(.020,.045,-.120),(.030,.050,-.140),(.026,.040,-.165),(.014,.030,-.178)],5),.0028,(.75,.16,.12),8); g.rbox((0,-.012,-.040),(.008,.022,.006),ME,.002,Rx(.2))
    g.tex=102; g.at((0,.058,.006),Rx(.55)); g.rbox((0,.0034,0),(.038,.0008,.031),(.03,.14,.20),.0003,seg=1); [g.rbox((-.013+i*.0045,.0042,.008-.0018*h),(.0028,.0005,.0036*h),(.35,.9,1),.0002,seg=1) for i,h in enumerate([1,2,3.2,2.4,4,1.6,2.8])]; g.rbox((0,.0042,-.0125),(.030,.0005,.0022),(1,.75,.3),.0002,seg=1); g.at()
    g.lathe([(0,-.2635),(.0095,-.2635)],(.5,.95,1),(0,.022,0),Rx(math.pi/2),18,flip=-1); [g.lathe([(.0129,z),(.0140,z+.0012),(.0140,z+.0048),(.0129,z+.006)],(.35,.85,1),(0,.022,0),Rx(math.pi/2),20) for z in(-.224,-.213,-.180)]; [g.rbox((s*.0272,.040,-.020-.014*i),(.001,.004,.008),(.4,1,.6),.0004,seg=1) for s in(-1,1) for i in range(3)]
    a=gear(g); V,N=a[0],a[1]; from_=V+N*.004; o=np.clip(.55+.45*N[:,1]*.5+.25,.45,1); a[6][:,3]=o; put("tool",*a)
# ---------- 동물 ----------  C: r=등 비율 g=무늬 b=재질(0 피부 .33 뿔/발굽 .66 눈 1 발광) / UV=(목,꼬리) U2=(다리번호+1, 관절2 가중) c0=(관절1 가중,-,-,차폐)
def animal(nm,f,lo,hi,cell,tris,mask,extra=None,aos=(.03,.08,.16)):
    v,n,F=mesh(f,lo,hi,cell,tris); o=occl(f,v,n,aos); C,UV,U2,w=mask(v,n); q=(v,n,F,np.hstack([C,np.ones((len(v),1))]),UV,U2,np.stack([w,0*w,0*w,o],1))
    if extra: q=merge(q,*extra)
    put("fa_"+nm,*q); print(nm,len(F),flush=True)
def bits(items,neck=0,tail=0): # (G 함수, 재질) 목록 -> 부품
    o=[]
    for fn,mt,nk in items:
        g=G(); fn(g); a=G.arr(g); n=len(a["V"]); C=np.zeros((n,4)); C[:,2]=mt; C[:,0]=a["C"][:,0]; C[:,3]=1; c0=np.zeros((n,4)); c0[:,3]=1; o.append((a["V"],a["N"],a["F"],C,np.tile([nk,0.],(n,1)),np.zeros((n,2)),c0))
    return o
def quad(nm,L,cell=.026,tris=3000,spots=3.0,extra=None,seed=1):
    """L: 몸 부위 치수 사전 (단위: 다리 길이 1)"""
    fl,hl=L["front"],L["hind"]; R=L["r"]; mir=lambda p:p*A(-1,1,1)
    def body(p): return U(L.get("k",.16),*[ell_(p,c,r) for c,r in L["torso"]])
    def neck(p): return chain(p,[A(*q) for q in L["neck"]],L["nr"],.05)
    def head(p):
        d=U(.06,*[cap(p,a,b,ra,rb) for a,b,ra,rb in L["head"]])
        q=np.stack([np.abs(p[:,0]),p[:,1],p[:,2]],1)
        for c,r,M in L.get("ears",[]): d=smin(d,ell_(q,c,r,M),.02)
        return d
    def legs(p): q=np.stack([np.abs(p[:,0]),p[:,1],p[:,2]],1); return smin(chain(q,[A(*x) for x in fl],R[0],.03),chain(q,[A(*x) for x in hl],R[1],.03),.0)
    def tail(p): return chain(p,[A(*q) for q in L["tail"]],L["tr"],.03)
    def f(p): return U(.09,smin(body(p),legs(p),.10),smin(neck(p),head(p),.05),tail(p))+.004*noise(p,16,seed)
    hy=L.get("hip",-.05); ky=L["knee"]
    def mask(v,n):
        lg=legs(v); b=body(v); isl=(lg<b)|(v[:,1]<hy-.28); fr=v[:,2]<(fl[1][2]+hl[1][2])/2; idx=np.where(isl|(v[:,1]<hy-.12),1+(~fr)*2+(v[:,0]>0),0).astype(float); w1=ss(hy+.02,hy-.26,v[:,1])*(idx>0); w2=ss(ky+.05,ky-.05,v[:,1])*(idx>0); nk=A(*L["neck"][0]); ne=A(*L["neck"][-1]); d=nz(ne-nk); t=(v-nk)@d; wn=ss(-.02,.22*np.linalg.norm(ne-nk)+.08,t)*(np.minimum(neck(v),head(v))<np.minimum(b,lg)+.03)*(v[:,2]<L["neck"][0][2]+.12); wt=ss(.0,.15,-(tail(v)-np.minimum(b,.05)))*(v[:,2]>.3)
        back=ss(-.55,.45,n[:,1]*.8+(v[:,1]-hy)*.9); sp=ss(.15,.55,noise(v,spots*2.4,seed+5))*ss(.2,.7,back); C=np.zeros((len(v),3)); C[:,0]=back; C[:,1]=sp; hoof=(v[:,1]<L["hoof"])&(idx>0); C[hoof,2]=.33; return C,np.stack([wn,wt],1),np.stack([idx,w2],1),w1
    pts=np.array(fl+hl+L["neck"]+[h[0] for h in L["head"]]+[h[1] for h in L["head"]]+L["tail"]); lo=pts.min(0)-.24; hi=pts.max(0)+.24; lo[0]=-.45; hi[0]=.45; hi[1]+=.35; eyes=[(lambda g,s=s:ell(g,(s*L["eye"][0],L["eye"][1],L["eye"][2]),(L["eye"][3],)*3,(1,1,1),nu=14,nv=9),.66,1.) for s in(-1,1)]
    animal(nm,f,lo,hi,cell,tris,mask,bits(eyes+(extra or [])))
def antler(s,sc=1.0,y=1.19,z=-1.02):
    def fn(g):
        P=curve([(s*.055,y,z),(s*.13,y+.16*sc,z+.06),(s*.25,y+.36*sc,z+.04),(s*.24,y+.60*sc,z-.08)],6); g.tube(P,np.linspace(.022,.008,len(P)),(.8,)*3,8)
        for t,o in((4,(.02*s,.13,-.16)),(9,(.11*s,.14,-.10)),(13,(.10*s,.15,.05))): q=curve([P[t],P[t]+A(*o)*.6,P[t]+A(*o)*A(.9,1.3,1)],4); g.tube(q,np.linspace(.014,.005,len(q)),(.8,)*3,7)
    return fn
def job_deer(): quad("deer",dict(front=[(.09,.02,-.40),(.125,-.34,-.36),(.115,-.62,-.43),(.115,-.95,-.42),(.115,-.99,-.46)],hind=[(.09,.05,.42),(.135,-.28,.33),(.115,-.56,.55),(.115,-.94,.48),(.115,-.99,.44)],r=[(.13,.068,.040,.030,.036),(.17,.095,.044,.031,.037)],torso=[((0,.02,-.36),(.19,.25,.27)),((0,-.01,.02),(.20,.23,.36)),((0,.05,.38),(.185,.23,.24))],neck=[(0,.12,-.52),(0,.40,-.76),(0,.72,-.93)],nr=(.150,.112,.085),head=[((0,.80,-.97),(0,.74,-1.13),.092,.072),((0,.74,-1.13),(0,.68,-1.29),.066,.044)],ears=[((.155,.89,-.92),(.105,.045,.026),Rz(.45)@Ry(.4))],tail=[(0,.18,.60),(0,.12,.70),(0,.02,.74)],tr=(.05,.055,.02),knee=-.60,hoof=-.93,eye=(.078,.815,-1.05,.021)),extra=[(antler(s,1.0,.93,-1.01),.33,1.) for s in(-1,1)]+[(lambda g:ell(g,(0,.685,-1.325),(.030,.024,.018),(0,0,0)),.66,1.)],spots=4.5)
def job_strider(): 
    def crest(g): [g.tube(curve([(0,1.62-.12*i,-.86+.075*i),(0,1.74-.13*i,-.80+.10*i),(0,1.80-.15*i,-.68+.12*i)],5),np.linspace(.020,.003,11),(1,)*3,8) for i in range(6)]
    def glowdots(g): [ell(g,(s*(.165+.02*math.sin(i)),.10+.03*math.cos(i*1.3),-.35+.15*i),(.020,.026,.026),(1,)*3,nu=10,nv=7) for s in(-1,1) for i in range(6)]
    quad("strider",dict(front=[(.08,.05,-.34),(.17,-.26,-.44),(.13,-.60,-.30),(.15,-.96,-.42),(.15,-.99,-.50)],hind=[(.08,.05,.36),(.18,-.24,.24),(.13,-.56,.52),(.15,-.96,.36),(.15,-.99,.28)],r=[(.12,.060,.034,.028,.042),(.15,.075,.038,.029,.043)],torso=[((0,.06,-.30),(.18,.24,.26)),((0,.02,.05),(.16,.19,.34)),((0,.06,.36),(.16,.20,.24))],neck=[(0,.16,-.42),(0,.70,-.60),(0,1.20,-.62),(0,1.52,-.86)],nr=(.13,.075,.062,.068),head=[((0,1.55,-.88),(0,1.50,-1.10),.095,.062),((0,1.50,-1.10),(0,1.40,-1.30),.055,.030)],ears=[],tail=[(0,.14,.55),(0,.22,.85),(0,.10,1.15),(0,.16,1.42)],tr=(.07,.045,.028,.012),knee=-.58,hoof=-.955,eye=(.080,1.565,-.98,.030)),extra=[(crest,1.,1.),(glowdots,1.,0.)],spots=2.6,seed=4)
def job_strider2():
    def plates(g): [ell(g,(0,.36-.10*abs(i-2.2)**1.4*.35,-.42+.19*i),(.030,.13-.018*abs(i-2),.085),(.5,)*3,Rx(.35),nu=12,nv=8) for i in range(6)]
    def tusk(g): [g.tube(curve([(s*.10,.20,-1.02),(s*.17,.08,-1.18),(s*.15,.12,-1.36)],6),np.linspace(.030,.006,13),(.9,)*3,9) for s in(-1,1)]
    quad("strider2",dict(front=[(.15,.0,-.40),(.22,-.38,-.40),(.20,-.68,-.40),(.20,-.94,-.41),(.20,-.97,-.44)],hind=[(.15,.0,.42),(.22,-.36,.36),(.20,-.66,.44),(.20,-.94,.42),(.20,-.97,.39)],r=[(.20,.125,.095,.095,.10),(.22,.14,.10,.095,.10)],torso=[((0,.06,-.34),(.31,.36,.36)),((0,.02,.06),(.35,.34,.46)),((0,.06,.40),(.29,.33,.32))],neck=[(0,.14,-.58),(0,.24,-.80),(0,.28,-.92)],nr=(.24,.20,.18),head=[((0,.30,-.92),(0,.22,-1.14),.185,.115),((0,.20,-1.16),(0,-.10,-1.30),.085,.055),((0,-.10,-1.30),(0,-.42,-1.24),.055,.040)],ears=[((.24,.40,-.84),(.13,.15,.030),Ry(.5)@Rz(.3))],tail=[(0,.10,.70),(0,-.05,.86),(0,-.28,.92)],tr=(.09,.05,.030),knee=-.60,hoof=-.93,k=.2,eye=(.150,.34,-1.04,.026)),extra=[(plates,.33,0.),(tusk,.33,1.)],spots=2.0,seed=9)
def small(nm,ear,glow,seed):
    ex=[]
    if glow: ex=[(lambda g:[g.tube(curve([(s*.07,.60,-.42),(s*.13,.80,-.46),(s*.20,.92,-.56)],6),np.linspace(.014,.004,13),(1,)*3,7) for s in(-1,1)],1.,1.),(lambda g:[ell(g,(s*.20,.92,-.56),(.030,)*3,(1,)*3,nu=12,nv=8) for s in(-1,1)],1.,1.)]
    ex+=[(lambda g:ell(g,(0,.335,-.725),(.022,.016,.014),(0,)*3,nu=10,nv=7),.66,1.)]
    quad(nm,dict(front=[(.08,.02,-.26),(.12,-.12,-.28),(.11,-.30,-.32),(.11,-.335,-.38)],hind=[(.10,.02,.20),(.18,-.13,.10),(.16,-.28,.30),(.16,-.335,.06)],r=[(.10,.062,.040,.042),(.18,.125,.055,.050)],torso=[((0,.04,-.16),(.20,.21,.24)),((0,.05,.14),(.25,.26,.30))],neck=[(0,.14,-.30),(0,.26,-.42),(0,.36,-.48)],nr=(.15,.13,.12),head=[((0,.42,-.48),(0,.36,-.62),.150,.095)],ears=ear,tail=[(0,.10,.42),(0,.16,.50),(0,.17,.52)],tr=(.05,.085,.08),knee=-.17,hip=-.02,hoof=-9.0,eye=(.112,.455,-.575,.034)),cell=.022,tris=2600,extra=ex,spots=5,seed=seed)
def job_rabbit(): small("rabbit",[((.085,.74,-.40),(.050,.23,.026),Rz(-.16)@Rx(-.15))],False,2)
def job_hopper(): small("hopper",[((.24,.50,-.40),(.20,.055,.030),Rz(-.35)@Ry(.5))],True,7)
def wing(nm,gull):
    if gull:
        def f(p):
            q=np.stack([np.abs(p[:,0]),p[:,1],p[:,2]],1); b=U(.10,ell_(p,(0,0,-.02),(.135,.125,.36)),ell_(p,(0,.055,-.37),(.082,.084,.105)),ell_(p,(0,.0,.38),(.10,.025,.16))); s=np.clip(q[:,0]/1.35,0,1); cz=-.10-.16*np.sin(s*3.0)+.34*s**2.4; ch=.17*(1-s**2.2)+.018; th=.024*(1-s*.6); w=np.maximum(np.sqrt(((q[:,2]-cz)/ch)**2+((q[:,1]-.05-.10*np.sin(s*2.9))/th)**2)-1,0); w=(np.sqrt(((q[:,2]-cz)/ch)**2+((q[:,1]-.05-.10*np.sin(s*2.9))/th)**2)-1)*th*.9; w=np.maximum(w,q[:,0]-1.36); return smin(b,w,.035)
        def mask(v,n): x=np.abs(v[:,0]); C=np.zeros((len(v),3)); C[:,0]=ss(.1,.4,n[:,1])*ss(.10,.2,x); C[:,1]=ss(1.05,1.12,x); return C,np.zeros((len(v),2)),np.stack([np.full(len(v),9.),0*x],1),np.clip(x/1.4,0,1)
        ex=bits([(lambda g:g.tube(curve([(0,.045,-.45),(0,.035,-.53),(0,.005,-.565)],5),np.linspace(.024,.007,11),(1.,)*3,9),.33,0.)]+[(lambda g,s=s:ell(g,(s*.070,.075,-.405),(.013,)*3,(1,)*3,nu=10,nv=7),.66,0.) for s in(-1,1)]); animal(nm,f,(-1.42,-.2,-.62),(1.42,.26,.62),.0135,2600,mask,ex,(.02,.05,.1))
    else:
        def f(p):
            q=np.stack([np.abs(p[:,0]),p[:,1],p[:,2]],1); s=np.clip(q[:,0]/1.5,0,1); cz=.05+.42*s**1.8-.10*np.sin(s*3); ch=.52*(1-s**1.7)**.8+.02; th=.095*(1-s)**1.1+.012; w=(np.sqrt(((q[:,2]-cz)/ch)**2+((q[:,1]-.02*np.cos(q[:,2]*9))/th)**2)-1)*th*.8; w=np.maximum(w,q[:,0]-1.5); d=U(.12,w,ell_(p,(0,.03,-.05),(.20,.13,.58))); d=smin(d,cap(q,(.12,-.01,-.52),(.16,-.02,-.78),.045,.018),.05); d=smin(d,chain(p,[A(0,.02,.45),A(0,.03,1.0),A(0,.05,1.7),A(0,.03,2.3)],(.06,.030,.016,.006),.02),.08); return np.minimum(d,1e9)
        def mask(v,n): x=np.abs(v[:,0]); C=np.zeros((len(v),3)); C[:,0]=ss(-.1,.4,n[:,1]); C[:,1]=ss(.2,.6,noise(v,8,3))*C[:,0]; ed=(n[:,1]<-.1)&(np.abs(np.sin(v[:,2]*26))>.93)&(x<.34)&(x>.10)&(v[:,2]<.05)&(v[:,2]>-.35); C[ed,2]=1; return C,np.stack([0*x,ss(.45,2.3,v[:,2])*(x<.12)],1),np.stack([np.full(len(v),9.),0*x],1),np.clip(x/1.5,0,1)
        ex=bits([(lambda g,s=s:ell(g,(s*.185,.055,-.44),(.030,)*3,(1,)*3,nu=12,nv=8),.66,0.) for s in(-1,1)]+[(lambda g,s=s:[ell(g,(s*(.35+.17*i),.075-.012*i,.02+.045*i*i*.5),(.026,.010,.040),(1,)*3,nu=10,nv=7) for i in range(5)],1.,0.) for s in(-1,1)]); 
        for i,s in enumerate([-1]*1+[1]*1): e=ex[2+i]; e[6][:,0]=np.clip(np.abs(e[0][:,0])/1.5,0,1); e[5][:,0]=9
        animal(nm,f,(-1.6,-.25,-.92),(1.6,.30,2.36),.022,3400,mask,ex,(.03,.07,.14))
def job_gull(): wing("gull",True)
def job_flyer(): wing("flyer",False)
def job_crawler():
    hp=[(.20,-.02,z) for z in(-.30,0.,.30)]; LG=[[hp[i],(.46,.16,-.42+.42*i),(.60,-.06,-.50+.50*i),(.66,-.245,-.54+.54*i)] for i in range(3)]
    def shell(p): d=U(.05,ell_(p,(0,.06,.20),(.37,.27,.48)),ell_(p,(0,.05,-.28),(.29,.20,.20))); d=d+.012*np.exp(-(p[:,0]/.012)**2)*(p[:,1]>.0)*ss(-.12,-.06,p[:,2])-.006*np.cos(p[:,0]*52)*(p[:,1]>.02)*ss(-.10,0,p[:,2]); return d+.02*np.exp(-((p[:,2]+.115)/.018)**2)
    def head(p): q=np.stack([np.abs(p[:,0]),p[:,1],p[:,2]],1); return U(.04,ell_(p,(0,.03,-.52),(.18,.13,.14)),chain(q,[A(.09,-.01,-.60),A(.15,-.01,-.74),A(.05,-.015,-.84)],(.035,.030,.010),.01))
    def legs(p): q=np.stack([np.abs(p[:,0]),p[:,1],p[:,2]],1); return np.minimum.reduce([chain(q,[A(*x) for x in L],(.055,.045,.028,.014),.02) for L in LG])
    f=lambda p:U(.03,smin(shell(p),head(p),.04),legs(p))
    def mask(v,n):
        q=np.stack([np.abs(v[:,0]),v[:,1],v[:,2]],1); D=np.stack([chain(q,[A(*x) for x in L],(.055,.045,.028,.014)) for L in LG],1); k=D.argmin(1); isl=D.min(1)<np.minimum(shell(v),head(v)); C=np.zeros((len(v),3)); C[:,0]=ss(-.2,.3,n[:,1]); C[isl,0]=.15; C[:,1]=ss(.45,.7,np.sin(v[:,2]*17+noise(v,6,2)*1.5))*(shell(v)<.02)*ss(.0,.1,v[:,1]); C[head(v)<shell(v),2]=.33; C[isl&(v[:,1]<-.15),2]=.33; w=ss(.20,.34,q[:,0])*isl; return C,np.zeros((len(v),2)),np.stack([np.where(isl,10+k*2+(v[:,0]>0),0),0*w],1),w
    ex=[(lambda g,s=s:ell(g,(s*.125,.085,-.585),(.042,.042,.042),(1,)*3,nu=12,nv=8),.66,0.) for s in(-1,1)]+[(lambda g,s=s:g.tube(curve([(s*.06,.13,-.58),(s*.18,.32,-.72),(s*.34,.36,-.92)],6),np.linspace(.013,.005,13),(.3,)*3,7),.33,0.) for s in(-1,1)]+[(lambda g:[ell(g,(s*.15,.255-.02*abs(i-1.5)**2*.6,.0+.15*i),(.045,.020,.045),(1,)*3,nu=12,nv=7) for s in(-1,1) for i in range(4)],1.,0.)]
    animal("crawler",f,(-.75,-.30,-.95),(.75,.42,.75),.021,3600,mask,bits(ex),(.03,.07,.14))
def job_floater(): # 해파리: 종 + 촉수 (UV.x = 아래로 갈수록 흔들림)
    g=G(); a=np.linspace(0,2*np.pi,49); P=[]
    for t in np.linspace(.02,1,15): r=.72*np.sin(t*1.75)**.85; y=.50*np.cos(t*1.75); sc=1+.05*np.cos(a*12)*ss(.6,1,t); P.append(np.stack([np.cos(a)*r*sc,np.full(49,y)-.03*np.cos(a*12)*ss(.75,1,t),np.sin(a)*r*sc],1))
    P=np.array(P); g.sheet(P,(1,.2,0),away=(0,-.3,0)); Q=P*A(.90,.86,.90)-A(0,.015,0); g.sheet(Q[::-1],(.2,.1,0),to=(0,-.4,0)); core=[]
    for i in range(4): t=i*np.pi/2+.4; g.tube(np.array([(.17*math.cos(t)+.085*math.cos(u),.16+.05*math.sin(u*2),.17*math.sin(t)+.085*math.sin(u)) for u in np.linspace(0,2*np.pi,17)[:-1]]),.032,(0,0,1),8,False,loop=True)
    for i in range(4): # 구완 (주름 띠)
        t=i*np.pi/2; L=np.linspace(0,1,26); S=[]
        for e in(-1,1): S.append(np.stack([(.10+.05*np.sin(L*9+i))*np.cos(t)+e*(.085*(1-L)+.012)*np.sin(t)+.03*np.sin(L*34+e),.05-1.5*L,(.10+.05*np.sin(L*9+i))*np.sin(t)-e*(.085*(1-L)+.012)*np.cos(t)+.03*np.cos(L*31+e)],1))
        q=np.array(S); g.sheet(q,(.7,.5,0),away=(0,-.5,0)); g.sheet(q,(.7,.5,0),to=(0,-.5,0))
    for i in range(16): t=i*np.pi/8; L=np.linspace(0,1,15); r=.64+.05*np.sin(L*5+i); g.tube(np.stack([np.cos(t)*r,-.08-(1.5+.7*((i*7)%5)/5)*L,np.sin(t)*r],1),np.linspace(.013,.004,15),(.4,.1,.35),5,False)
    a=G.arr(g); n=len(a["V"]); C=np.hstack([a["C"][:,:3],np.ones((n,1))]); w=np.clip(-(a["V"][:,1])/1.6,0,1.4); c0=np.zeros((n,4)); c0[:,3]=1; put("fa_floater",a["V"],a["N"],a["F"],C,np.stack([w,0*w],1),a["U2"],c0); print("floater",len(a["F"]))
jobs={k[4:]:v for k,v in list(globals().items()) if k.startswith("job_")}; sel=sys.argv[2:] or list(jobs)
if __name__=="__main__":
    with ThreadPoolExecutor(4) as ex: [q.result() for q in [ex.submit(jobs[k]) for k in sel]]
    save(sys.argv[1],out); print("organic",len(out),{k:len(a["F"]) for k,(a,_) in out.items()})
