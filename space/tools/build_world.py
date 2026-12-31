#!/usr/bin/env python3
"""정거장, 기지 시설, 탐사선, NPC 함선, 소행성. 사용: PYTHONPATH=<embreex> build_world.py <출력.bin>
층 103: 깜빡이는 등, 104: 태양전지"""
import sys; sys.path.insert(0,"tools")
from geo import *
W=(.80,.81,.83); GR=(.45,.47,.51); D=(.20,.21,.25); DD=(.08,.085,.10); ME=(.62,.64,.68); AC=(.95,.5,.15); GO=(.80,.58,.20); WIN=(1,.90,.74); CO=(.55,.80,1.0); RED=(1,.12,.06); GRN=(.15,1,.35); CELL=(.10,.16,.42); out={}
ONLY=set(sys.argv[2:])
def T(g,t,sc=.1,acc=False,sub=1e9): g.tex=t; g.sc=sc; g.sub=sub; g.acc=acc; return g
def gb(g,c,s,col,B=I3,bottom=False):
    x,y,z=np.array(s,float)/2; c=np.array(c,float); f=lambda a,b,d:c+B@A(a,b,d)
    for n,q in(((0,1,0),[(-x,y,-z),(x,y,-z),(x,y,z),(-x,y,z)]),((1,0,0),[(x,-y,-z),(x,y,-z),(x,y,z),(x,-y,z)]),((-1,0,0),[(-x,-y,-z),(-x,y,-z),(-x,y,z),(-x,-y,z)]),((0,0,1),[(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]),((0,0,-1),[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z)]))+((((0,-1,0),[(-x,-y,-z),(x,-y,-z),(x,-y,z),(-x,-y,z)]),) if bottom else ()): g.quad(*[f(*p) for p in q],col,B@A(*n))
def truss(g,a,b,w,r,col,n=None,seg=5):
    a,b=A(*a),A(*b); L=np.linalg.norm(b-a); n=n or max(1,int(L/w)); B=face(b-a,(0,1,0) if abs(nz(b-a)[1])<.9 else (1,0,0)); k=[B[:,0]*sx*w/2+B[:,1]*sy*w/2 for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]; [g.tube([a+q,b+q],r,col,seg,False) for q in k]
    for i in range(n):
        p0=a+(b-a)*i/n; p1=a+(b-a)*(i+1)/n
        for j in range(4): u,v=k[j],k[(j+1)%4]; g.tube([p0+(u if i%2 else v),p1+(v if i%2 else u)],r*.6,col,4,False); g.tube([p1+u,p1+v],r*.6,col,4,False)
def solar(g,c,B,w,h,col=CELL,n=1):
    T(g,104,1.0); gb(g,c,(w,.10,h),col,B,True); T(g,5,.2); t=.18
    for s in(-1,1): gb(g,A(*c)+B@A(s*w/2,0,0),(t,.22,h+t),ME,B,True); gb(g,A(*c)+B@A(0,0,s*h/2),(w+t,.22,t),ME,B,True)
def done(nm,g,ground=False,E0=0.0,ng=64,extra=None):
    if ONLY and nm not in ONLY: return
    a=g.arr(); occ=[a]+(extra or [])
    if ground: q=G(); q.quad((-60,-.02,-60),(60,-.02,-60),(60,-.02,60),(-60,-.02,60),(.4,.4,.4),(0,1,0),1e9); occ.append(q.arr())
    b=bake(a,occ,E0=E0,nd=48 if E0 else 1,ng=ng,bounces=2 if E0 else 0)
    if ground: b[a["V"][:,1]<.03,3]=np.maximum(b[a["V"][:,1]<.03,3],.62) # 경사지에서 드러나는 기초
    out.update({nm+k:v for k,v in split(a,b).items()}); print(nm,len(a["F"]))
def greeble(g,rng,n,pos,smin,smax,hmax,cols=(W,W,GR,GR,D)):
    for _ in range(n): c,B=pos(); s=rng.uniform(smin,smax,2); h=rng.uniform(.15,1)*hmax; T(g,6,.12); gb(g,c+B[:,1]*h*.4,(s[0],h,s[1]),cols[rng.integers(len(cols))],B)
Bz=Rx(math.pi/2); radial=lambda a:np.array([[-math.sin(a),math.cos(a),0],[math.cos(a),math.sin(a),0],[0,0,-1]]).T # 열: 접선, 바깥, 축
# ================= 정거장 본체 =================
def core():
    g=G(); r=np.random.default_rng(2); T(g,6,.075); pr=[(0,-124),(3,-123),(4.5,-118),(8,-104),(13,-95),(14,-92),(14,-84),(15.6,-83),(15.6,-78),(14,-77),(14,-44),(16.5,-41),(16.5,-30),(14,-27),(14,-14),(17,-12),(17,12),(14,14),(14,38),(17.5,43),(17.5,60),(21,68),(24.5,84),(25.5,100),(25,102),(22.5,102),(21,97),(19.5,84),(0,83)]
    col=[D,D,GR,W,W,W,GR,D,GR,W,GR,W,GR,W,GR,D,GR,W,GR,W,W,W,W,AC,ME,D,DD,DD]; g.lathe(pr,col,B=Bz,seg=56,crease=30)
    pos=lambda:(lambda a,z:(A(math.cos(a)*14,math.sin(a)*14,z),radial(a)))(r.uniform(0,2*np.pi),r.choice([r.uniform(-76,-46),r.uniform(-25,-16),r.uniform(16,36),r.uniform(-90,-85)])); greeble(g,r,150,pos,.8,5.5,1.5)
    for z,rad in((-60,14.05),(-52,14.05),(-20,14.05),(22,14.05),(29,14.05),(47,17.55),(51.5,17.55),(56,17.55),(-37,16.55),(-34,16.55)):
        for i in range(64):
            if r.random()<.6: a=2*np.pi*(i+.5)/64; T(g,102,3); B=radial(a); c=A(math.cos(a)*rad,math.sin(a)*rad,z); g.quad(*[c+B@A(x,.03,y) for x,y in((-.42,-.7),(.42,-.7),(.42,.7),(-.42,.7))],WIN if r.random()<.8 else CO,B[:,1])
    for z,rad in((-41.5,16.6),(12.4,17.1),(-12.4,17.1)): T(g,20,1,True); g.lathe([(rad,z-.5),(rad+.25,z-.4),(rad+.25,z+.4),(rad,z+.5)],AC,B=Bz,seg=56)
    g.acc=False
    for i in range(24): a=2*np.pi*i/24; T(g,102,4); B=radial(a); [g.quad(*[A(math.cos(a)*rr_,math.sin(a)*rr_,zz)+B@A(x,-.06-.0*zz,y) for x,y in((-.25,-1.6),(.25,-1.6),(.25,1.6),(-.25,1.6))],CO if i%4 else (1,.95,.85),-B[:,1]) for rr_,zz in((21.6,99),(20.3,91))]
    T(g,102,2); g.lathe([(25.9,100.2),(25.9,100.9)],CO,B=Bz,seg=56); T(g,102,1.5); g.lathe([(13,83.2),(12,83.2)],(.95,.6,.2),B=Bz,seg=48,flip=1); T(g,6,.1); [gb(g,A(math.cos(a)*7,math.sin(a)*7,84),(3,3,2),GR,radial(a)) for a in np.linspace(0,6.28,7)[:-1]]
    for i in range(4): # 태양전지 팔
        a=2*np.pi*i/4+.4; u=A(math.cos(a),math.sin(a),0); v=A(-math.sin(a),math.cos(a),0); T(g,5,.2); truss(g,u*13.5+A(0,0,-60),u*106+A(0,0,-60),2.6,.24,ME,22); B=np.stack([u,v,A(0,0,1)],1)
        for k in range(5): [solar(g,u*(27+k*17.5)+A(0,0,-60+s*9.4),B,16.2,14.5) for s in(-1,1)]
        T(g,103); gb(g,u*107+A(0,0,-60),(.9,.9,.9),RED,B,True); T(g,6,.15); g.lathe([(2.6,0),(3.4,1.2),(3.4,3.6),(2.4,4.6)],GR,u*12.5+A(0,0,-60),np.stack([v,u,A(0,0,1)],1),16)
        a+=np.pi/4; u=A(math.cos(a),math.sin(a),0); v=A(-math.sin(a),math.cos(a),0); B=np.stack([u,v,A(0,0,1)],1); T(g,0,.09); gb(g,u*32+A(0,0,-104),(38,.5,13),(.86,.87,.88),B,True); T(g,5,.2); [gb(g,u*(16+j*8)+A(0,0,-104),(.5,1.0,13.4),GR,B,True) for j in range(5)]
    for a,z,s in((.9,34,1),(2.6,30,.8),(4.4,33,.9)): u=A(math.cos(a),math.sin(a),0); B=radial(a); T(g,5,.2); g.tube([u*13.5+A(0,0,z),u*(13.5+9*s)+A(0,0,z)],.5*s,ME,10); q=u*(13.5+9*s)+A(0,0,z); Bq=B@Rx(.7); T(g,20); pr=[(0,.0),(1.5,.15),(3,.62),(4.6,1.45),(6,2.5),(6.1,2.45),(4.6,1.25),(3,.42),(1.5,-.08),(0,-.2)]; g.lathe([(x*s,y*s) for x,y in pr],W,q,Bq,28,flip=-1); [g.tube([q+Bq@A(math.cos(t)*5.4*s,2.1*s,math.sin(t)*5.4*s),q+Bq@A(0,4.6*s,0)],.07,ME,4,False) for t in(0,2.1,4.2)]; T(g,103); gb(g,q+Bq@A(0,4.7*s,0),(.5,.5,.5),RED,Bq,True)
    T(g,6,.12)
    for a in(0.0,np.pi/2,np.pi,3*np.pi/2): u=A(math.cos(a),math.sin(a),0); B=np.stack([A(-math.sin(a),math.cos(a),0),u,A(0,0,-1)],1); g.lathe([(0,0),(3.6,0),(3.6,6),(4.4,7),(4.4,9.5),(3.8,10),(3.2,10),(3.0,8.8),(0,8.8)],[D,W,GR,W,ME,ME,D,DD],u*13+A(0,0,2),B,20); T(g,102,4); g.lathe([(3.35,10.04),(3.65,10.04)],GRN if a<1 or 3<a<4 else CO,u*13+A(0,0,2),B,20); T(g,6,.12)
    done("st_core",g,E0=5,ng=80)
def wheel():
    g=G(); r=np.random.default_rng(5); T(g,6,.07); pr=[(114.5,-6.5),(116.5,-10.5),(121,-11.5),(121.6,-10.6),(126,-10.6),(126.6,-11.5),(132,-10.5),(135.5,-7),(135.5,-4.8),(134.6,-4.4),(134.6,4.4),(135.5,4.8),(135.5,7),(132,10.5),(126.6,11.5),(126,10.6),(121.6,10.6),(121,11.5),(116.5,10.5),(114.5,6.5),(114.5,-6.5)]; col=[W,W,D,GR,D,W,W,W,D,GR,D,W,W,W,D,GR,D,W,W,(.36,.42,.50)]; g.lathe(pr,col,B=Bz,seg=144,crease=30)
    for i in range(288):
        a=2*np.pi*(i+.5)/288; B=radial(a); u=B[:,1]
        for z in(-2.9,-.95,.95,2.9):
            if r.random()<.58: T(g,102,3); c=u*134.66+A(0,0,z); g.quad(*[c+B@A(x,0,y) for x,y in((-.95,-.62),(.95,-.62),(.95,.62),(-.95,.62))],WIN if r.random()<.82 else CO,u)
        for s in(-1,1):
            if i%2==0 and r.random()<.7: T(g,102,3); c=u*123.8+A(0,0,s*10.66); g.quad(*[c+B@A(x,y,0) for x,y in((-1.3,-1.1),(1.3,-1.1),(1.3,1.1),(-1.3,1.1))],WIN,(0,0,s))
    pos=lambda:(lambda a,k:((A(math.cos(a)*114.6,math.sin(a)*114.6,r.uniform(-5,5)),radial(a)@Rz(math.pi)) if k<.45 else (A(math.cos(a)*r.uniform(127.5,131),math.sin(a)*128.5,0)*0+A(math.cos(a),math.sin(a),0)*129.3+A(0,0,11.0 if k<.72 else -11.0),radial(a)@Rx(-math.pi/2 if k<.72 else math.pi/2))))(r.uniform(0,2*np.pi),r.random()); greeble(g,r,320,pos,.8,4.6,1.3)
    for i in range(12): a=2*np.pi*i/12; T(g,20,1,True); B=radial(a); gb(g,B[:,1]*135.2,(3.2,1.4,15.5),AC,B,True); g.acc=False; T(g,103); [gb(g,B[:,1]*136.4+A(0,0,s*6.5),(.7,.7,.7),RED if s<0 else GRN,B,True) for s in(-1,1)]
    for i in range(6):
        a=2*np.pi*i/6; u=A(math.cos(a),math.sin(a),0); B=np.stack([A(-u[1],u[0],0),u,A(0,0,-1)],1); T(g,6,.1); g.lathe([(4.6,15),(4.6,21),(3.1,24),(3.1,62),(3.7,63),(3.7,67),(3.1,68),(3.1,104),(5.2,111),(5.2,115)],[GR,W,W,D,GR,D,W,GR,D],B=B,seg=20); T(g,5,.15); [g.tube([u*22+A(0,0,s*6),u*112+A(0,0,s*8)],.28,ME,5,False) for s in(-1,1)]
        for k in range(9): T(g,102,3); c=u*(28+k*9)+B@A(0,0,-3.13); g.quad(*[c+B@A(x,y,0) for x,y in((-.4,-1.5),(.4,-1.5),(.4,1.5),(-.4,1.5))],WIN if (i*7+k*3)%5 else CO,-B[:,2]) if (i+k*2)%3 else None
        b=a+np.pi/6; v=A(math.cos(b),math.sin(b),0); T(g,5,.15); [g.tube([v*17,A(math.cos(b+q),math.sin(b+q),0)*115],.18,GR,4,False) for q in(-.16,.16)]
    T(g,6,.1); g.lathe([(17.2,-9),(19,-7.5),(19,7.5),(17.2,9)],[GR,W,GR],B=Bz,seg=48); T(g,102,2); g.lathe([(114.3,-.35),(114.3,.35)],CO,B=Bz,seg=144,flip=-1); done("st_wheel",g,E0=5,ng=64)
# ================= 국제우주정거장 =================
def iss():
    g=G(); T(g,5,.3); truss(g,(-54,0,0),(54,0,0),2.2,.13,ME,48); F_=(.62,.42,.14)
    for i in range(22): x=-46+i*4.4; T(g,6,.4); gb(g,(x,.2 if i%2 else -.3,.1),(1.8,1.3,1.4),[W,GR,(.75,.72,.62)][i%3],I3,True)
    for s in(-1,1):
        for x in(36,51):
            T(g,5,.3); g.lathe([(.9,-1.2),(.9,1.2)],GR,(s*x,0,0),Rz(math.pi/2),14)
            for q in(-1,1):
                T(g,5,.3); g.tube([(s*x,0,q*1.2),(s*x,0,q*36.5)],.16,ME,6); [solar(g,(s*x+k*2.9,.05,q*19.6),Rx(0),4.7,33.5,F_) for k in(-1,1)]; T(g,20); gb(g,(s*x,0,q*2.5),(10.6,.35,.45),W,I3,True); gb(g,(s*x,0,q*36.6),(10.6,.25,.35),W,I3,True)
        T(g,0,.3); [gb(g,(s*(9+k*3.4),-.6,9.5),(3.0,.10,14),(.90,.90,.90),Rx(.0),True) for k in range(3)]; T(g,5,.3); [gb(g,(s*12.4,-.6,3.0+k*3.2),(10.3,.18,.10),ME,I3,True) for k in range(5)]
    def mod(c,L,r=2.15,B=Bz,col=W,win=0): T(g,6,.32); g.lathe([(0,-L/2),(r*.55,-L/2),(r*.62,-L/2+.25),(r*.95,-L/2+.8),(r,-L/2+1.0),(r,-L*.18),(r*1.03,-L*.17),(r*1.03,-L*.12),(r,-L*.11),(r,L/2-1),(r*.95,L/2-.8),(r*.62,L/2-.25),(r*.55,L/2),(0,L/2)],[D,ME,GR,col,col,GR,GR,GR,col,col,GR,ME,D],c,B,28)
    zc=[-27,-18.5,-9.5,-.5,8.5,17.5]; [mod((0,-3.2,z),8.4,2.15 if i!=0 else 1.6,col=[W,(.78,.76,.70),W,W,(.74,.72,.66),W][i]) for i,z in enumerate(zc)]; X=Rz(math.pi/2); [mod((s*6.4,-3.2,-18.5),8.2,2.15,X) for s in(-1,1)]; [mod((s*5.6,-3.2,-.5),6.4,1.9,X,GR) for s in(-1,1)]; mod((0,-7.4,8.5),5.5,1.7,I3,(.74,.72,.66)); mod((0,.4,-9.5),4.0,1.6,I3)
    T(g,5,.4); g.lathe([(1.5,-5.3),(1.55,-5.9),(1.1,-6.5),(0,-6.6)],[ME,GR,DD],(0,0,-9.5),seg=12); T(g,102,2); [g.quad(*[A(0,-6.02,-9.5)+radial(0)*0@A(0,0,0)+Ry(t)@A(1.36,y,x) for x,y in((-.28,-.28),(.28,-.28),(.33,.22),(-.33,.22))],(.65,.85,1),Ry(t)@A(1,-.5,0)) for t in np.linspace(0,2*np.pi,7)[:-1]]
    for c,B in(((0,-3.2,24.5),Bz),((0,-12.0,8.5),I3@Rx(math.pi))): # 도킹한 우주선
        T(g,20); g.lathe([(.7,-2.2),(1.1,-1.6),(1.1,-.6),(.8,-.1),(1.05,.5),(1.35,1.3),(1.35,1.5),(1.3,3.6),(1.0,3.9),(0,3.9)],[GR,(.35,.38,.30),(.35,.38,.30),D,(.35,.38,.30),D,W,D,DD],c,B,24); [solar(g,A(*c)+B@A(s*3.4,2.6,0),B@Rx(math.pi/2),3.6,1.3) for s in(-1,1)]
    T(g,20); g.tube(curve([(8,1.2,-1),(9,5,-3),(6,8,-7),(1,8.5,-11)],6),.22,W,8); T(g,103); gb(g,(-55,0,0),(.4,.4,.4),RED,I3,True); gb(g,(55,0,0),(.4,.4,.4),GRN,I3,True); T(g,102,2); [gb(g,(q,-1.0,z),(.18,.12,.18),(1,.95,.8),I3,True) for q,z in((1.2,-14),(-1.2,-4),(1.2,4),(-1.2,13))]; g.decal("flag",(0,-1.03,-18.5),face((0,1,0),(0,0,-1)),1.6,off=.02); done("iss",g,E0=2)
# ================= NPC 함선 =================
def ships():
    g=G(); r=np.random.default_rng(9); T(g,6,.12); P=[]; S=[(-46,1.5,1.0),(-44,4.5,3.2),(-36,7.5,5.0),(-30,8,5.6),(-28,8,5.6)]; f=lambda t:np.sign(t)*abs(t)**.55
    a=np.linspace(0,2*np.pi,33); g.sheet(np.array([np.column_stack([f(np.cos(a))*w,f(np.sin(a))*h,np.full(33,z)]) for z,w,h in S]),W,away=(0,0,-34)); truss(g,(0,0,-28),(0,0,34),5,.45,GR,12); T(g,6,.14)
    for i in range(5):
        for s in(-1,1):
            for t in(-1,1): c=A(s*6.4,t*4.0,-21+i*11.2); g.rbox(c,(6.8,6.2,10.2),[(.72,.32,.14),(.24,.38,.55),(.66,.67,.68),(.62,.52,.22),(.30,.42,.34)][(i*3+s+t*2)%5],.35,seg=1,sub=1e9); [gb(g,c+A(s*3.42,0,k),(.25,6.0,.5),D,I3,True) for k in(-3.4,0,3.4)]
    g.rbox((0,0,38),(15,11,9),GR,1.2,seg=2,sub=1e9); [g.lathe([(3.0,42),(3.4,42.5),(3.6,46),(3.0,49),(2.7,49),(2.5,45),(0,44.5)],[D,GR,ME,ME,DD,DD],(x,y,0),Bz,22) for x,y in((-4,-2.6),(4,-2.6),(0,3.2))]; pos=lambda:(A(r.uniform(-6,6),r.choice([5.5,-5.5]),r.uniform(34.5,41.5)),I3 if 1 else I3); greeble(g,r,30,pos,.6,2.4,.8)
    T(g,102,3); [g.quad((s*(3.4+k*.0),2.6+j*1.0,-42.6+k*1.6),(s*(3.4+k*.0),2.6+j*1.0,-41.6+k*1.6),(s*3.4,3.3+j*1.0,-41.6+k*1.6),(s*3.4,3.3+j*1.0,-42.6+k*1.6),WIN,(s,.2,-.2)) for s in(-1,1) for j in range(1) for k in range(0)]; [gb(g,(s*7.9,.6+j*1.6,-34+k*1.5),(.4,.6,.8),WIN,I3,True) for s in(-1,1) for j in(-1,0,1) for k in range(4) if (k+j*2+s)%3]; T(g,102,5); [g.lathe([(2.4,46.2),(0,46.0)],(.45,.75,1),(x,y,0),Bz,20) for x,y in((-4,-2.6),(4,-2.6),(0,3.2))]; T(g,103); gb(g,(8.5,0,-29),(.6,.6,.6),GRN,I3,True); gb(g,(-8.5,0,-29),(.6,.6,.6),RED,I3,True); T(g,5,.3); g.tube([(0,5,-32),(0,11,-30)],.14,ME,5); done("freighter",g,E0=4)
    g=G(); T(g,6,.4); S=[(-8.2,.15,.12,.1),(-7.6,.9,.6,.05),(-6,1.7,1.1,.1),(-3.5,2.2,1.55,.2),(0,2.4,1.8,.25),(5,2.4,1.8,.25),(7,2.1,1.6,.25)]; g.sheet(np.array([np.column_stack([f(np.cos(a))*w,f(np.sin(a))*h+y,np.full(33,z)]) for z,w,h,y in S]),np.array([[W if i not in(4,) else W for _ in a] for i in range(len(S))]),away=(0,.2,0)); gb(g,(0,.25,7.0),(3.8,2.8,.3),D,I3,True); T(g,20,1,True); g.sheet(np.array([np.column_stack([f(np.cos(a))*2.42,f(np.sin(a))*1.82+.25,np.full(33,z)]) for z in(3.8,4.5)]),AC,away=(0,.2,4)); g.acc=False
    for s in(-1,1): T(g,6,.4); g.sheet(np.array([[(s*x,y,z0+(z1-z0)*t) for t in np.linspace(0,1,4)] for x,y,z0,z1 in((2.2,-.3,-1,6.5),(6.5,-.7,3.6,6.8))]),W,n=(0,1,0)); g.sheet(np.array([[(s*x,y-.18,z0+(z1-z0)*t) for t in np.linspace(0,1,4)] for x,y,z0,z1 in((2.2,-.3,-1,6.5),(6.5,-.7,3.6,6.8))]),GR,n=(0,-1,0)); g.lathe([(.5,2.5),(.75,3),(.8,6.4),(.65,7.6),(.55,7.6),(.5,7),(0,6.9)],[D,W,GR,ME,DD,DD],(s*2.7,.7,0),Bz,20); T(g,102,5); g.lathe([(.5,7.2),(0,7.15)],(.45,.75,1),(s*2.7,.7,0),Bz,18); T(g,103); gb(g,(s*6.55,-.75,5.4),(.25,.2,.7),GRN if s>0 else RED,I3,True); T(g,20); [gb(g,(s*2.38,.7,-1+k*1.2),(.12,.5,.7),DD,I3,True) for k in range(4)]; T(g,102,3); [gb(g,(s*2.42,.7,-1+k*1.2),(.08,.38,.56),WIN,I3,True) for k in range(4) if k!=2]
    T(g,20); g.sheet(np.array([[A(math.sin(t)*w,.55+h*math.cos(t),z) for t in np.linspace(-1.0,1.0,11)] for z,w,h in((-6.6,1.35,.62),(-5.6,1.80,.98),(-4.4,2.02,1.28))]),(.05,.07,.10),away=(0,0,-5)); done("shuttle",g,E0=4)
    g=G(); T(g,6,.8); g.lathe([(0,-1.0),(.9,-.75),(1.35,-.3),(1.5,.15),(1.3,.6),(.7,.95),(0,1.05)],[D,D,GR,(.5,.2,.15),D,GR],B=I3,seg=24,crease=20); T(g,20); g.lathe([(0,.35),(.35,.30),(.52,.12),(.55,-.1),(.7,-.2)],[DD,DD,ME,ME],(0,0,-1.25),Rx(-math.pi/2),20); T(g,102,6); g.lathe([(0,.37),(.22,.34)],(1,.12,.06),(0,0,-1.25),Rx(-math.pi/2),16)
    for i in range(4): a_=2*np.pi*i/4+np.pi/4; p=A(math.cos(a_),math.sin(a_)*.75,0)*2.9; T(g,5,.8); g.tube(curve([p*.35,p*.7+A(0,.25,.1),p],5),[.24]*5+[.17]*6,ME,10); g.lathe([(0,-1),(.3,-.95),(.46,-.6),(.48,.4),(.4,.9),(.32,.9),(.28,.6),(0,.55)],[D,GR,(.5,.2,.15),D,ME,DD,DD],p,Bz,18); T(g,102,5); g.lathe([(.28,.72),(0,.70)],(1,.45,.15),p,Bz,14); T(g,5,.8); g.tube([p*.6+A(0,-.3,-.3),p*.62+A(0,-.4,-1.6)],.07,DD,6)
    done("drone",g,E0=2)
    g=G(); O=(.93,.55,.24); T(g,20); P=[(-1.62,.03,.03,.46),(-1.5,.16,.12,.47),(-1.1,.27,.19,.52),(-.6,.30,.22,.58),(0,.26,.20,.58),(.5,.23,.17,.58),(.85,.19,.12,.62),(1.0,.05,.04,.64)]; g.sheet(np.array([np.column_stack([f(np.cos(a))*w,f(np.sin(a))*h+y,np.full(33,z)]) for z,w,h,y in P]),O,away=(0,.55,-.2)); g.tex=4; g.sc=2; g.rbox((0,.80,.38),(.34,.13,.86),(.12,.12,.14),.055,Rx(-.06),3,sub=.2); g.tex=20; g.tube([(0,.70,-.62),(0,1.04,-.44)],.035,D,10); g.tube(curve([(-.44,1.03,-.36),(-.22,1.08,-.46),(.22,1.08,-.46),(.44,1.03,-.36)],5),.018,ME,8); [g.tube([(s*.44,1.03,-.36),(s*.33,1.055,-.41)],.027,DD,10) for s in(-1,1)]; g.rbox((0,1.09,-.50),(.24,.13,.03),DD,.015,Rx(.5)); g.decal("orbit",A(0,1.09,-.50)+Rx(.5)@A(0,0,.017),Rx(.5),.20,em=True); g.sheet(np.array([[(x,1.10+.20*t-x*x*.5,-.62-.16*t*0+.10*t) for t in np.linspace(0,1,5)] for x in np.linspace(-.22,.22,9)]),(.25,.32,.38),n=(0,0,-1))
    for s in(-1,1):
        T(g,5,1.5); g.lathe([(.33,.02),(.37,.05),(.37,.12),(.33,.15),(.28,.13),(.27,.06),(.33,.02)],[D,ME,O,O,D,D],(s*.63,.33,.1),seg=32,crease=60); g.lathe([(0,.12),(.07,.11),(.075,.05),(0,.04)],ME,(s*.63,.33,.1),seg=16); [g.quad(*[A(s*.63,.42,.1)+Ry(t)@A(x,y,z) for x,y,z in((.06,.0,-.03),(.28,-.015,-.045),(.28,.015,.045),(.06,.0,.03))],DD,(0,1,0)) for t in np.linspace(0,2*np.pi,10)[:-1]]; T(g,102,3); g.lathe([(.26,.028),(.32,.012)],(.3,.8,1),(s*.63,.33,.1),seg=28,flip=1); g.lathe([(.34,.155),(.355,.150)],(.3,.8,1),(s*.63,.33,.1),seg=32); T(g,5,1.5); g.tube([(s*.20,.50,.1),(s*.33,.42,.1)],.045,ME,10); g.rbox((s*.29,.36,.55),(.13,.03,.24),D,.01)
    T(g,102,4); [g.rbox((s*.09,.60,-1.33),(.10,.035,.03),(1,.95,.85),.012,Rx(-.4)) for s in(-1,1)]; g.rbox((0,.66,1.0),(.22,.025,.02),(1,.12,.08),.008); T(g,20); g.rbox((0,.86,.92),(.36,.20,.26),D,.05); done("bike",g,True,E0=.5)
# ================= 기지 =================
def bases():
    g=G(); T(g,5,2); g.tube([(0,-.4,0),(0,3.05,0)],.03,ME,12); g.lathe([(0,.10),(.05,.07),(.06,0),(.05,-.05)],(.9,.7,.25),(0,3.08,0),seg=16); g.lathe([(.35,-.1),(.35,.06),(.30,.10),(.05,.12)],GR,seg=24); u=np.linspace(0,1,17); Pf=np.array([[(.04+1.62*q,2.96-1.08*v-.05*math.sin(q*3)*v,.13*math.sin(q*6.5+v*1.4)*q**.7) for v in np.linspace(0,1,9)] for q in u]); T(g,20); g.sheet(Pf,(.94,.94,.95),n=(0,0,1)); g.sheet(Pf-[0,0,.012],(.94,.94,.95),n=(0,0,-1)); x,y,WW,HH=DEC["r"]["flag"]; Zd=DEC["size"]
    for s in(1,-1): q0=np.array([[(.04+1.62*q,2.96-1.08*v-.05*math.sin(q*3)*v,.13*math.sin(q*6.5+v*1.4)*q**.7+(.012 if s>0 else -.024)) for v in np.linspace(.12,.88,9)] for q in np.linspace(.28,.78,11)]); uv=np.array([[((x+WW*(a if s>0 else 1-a))/Zd,(y+HH*b)/Zd) for b in np.linspace(0,1,9)] for a in np.linspace(0,1,11)]); g.sheet(q0,(1,1,1),n=(0,0,s),uv=uv,tex=100)
    done("b_flag",g,True)
    g=G(); T(g,5,.8); g.lathe([(.55,-2.5),(.55,.12),(.45,.2),(.16,.26),(.13,.6),(.09,5.4),(.16,5.5)],[D,D,GR,GR,ME,GR],seg=20); g.lathe([(0,7.0),(.35,6.92),(.62,6.72),(.64,6.62),(.5,6.6)],[W,W,AC,D],seg=28); [g.tube([(math.cos(a)*.55,5.55,math.sin(a)*.55),(math.cos(a)*.55,6.62,math.sin(a)*.55)],.022,ME,6,False) for a in np.linspace(0,6.283,7)[:-1]]; g.lathe([(.10,5.45),(.6,5.5),(.6,5.58),(.1,5.6)],GR,seg=28); T(g,102,14); g.lathe([(.05,5.65),(.34,5.75),(.38,6.1),(.30,6.45),(.05,6.55)],(1,.93,.78),seg=20); done("b_light",g,True,E0=6)
    g=G(); T(g,1,.35); g.lathe([(5.9,-5),(5.9,.25),(5.6,.5),(5.1,.6)],[(.33,.33,.33),GR,GR],seg=48); T(g,0,.28); pr=[(5.0*math.cos(t),.6+4.0*math.sin(t)) for t in np.linspace(0,np.pi/2,12)]; g.lathe(pr,[W]*7+[(.70,.72,.75)]*4,seg=48,crease=80); T(g,5,.8); [g.tube([(5.04*math.cos(t)*math.cos(a),.6+4.05*math.sin(t),5.04*math.cos(t)*math.sin(a)) for t in np.linspace(0,1.35,9)],.09,GR,8,False) for a in np.linspace(0,2*np.pi,13)[:-1]]; g.lathe([(1.1,4.42),(1.15,4.7),(.9,4.95),(0,5.05)],[D,GR,ME],seg=24); T(g,20,1,True); g.lathe([(5.12,.62),(5.16,.70),(5.12,.95),(5.0,1.0)],AC,seg=48); g.acc=False
    for i in range(12):
        a=2*np.pi*(i+.5)/12
        if abs((a+np.pi)%(2*np.pi)-np.pi)<.3: continue
        th=.42; n=nz(A(math.cos(th)*math.cos(a)/5,math.sin(th)/4,math.cos(th)*math.sin(a)/5)); c=A(5*math.cos(th)*math.cos(a),.6+4*math.sin(th),5*math.cos(th)*math.sin(a)); B=face(n); T(g,5,1); g.rring(c,B,1.15,.85,.25,[(0,-.05),(0,.08),(.04,.12),(.12,.10),(.15,-.1)],GR,5); T(g,102,2.5); g.plate(c-n*.02,B,1.15,.85,WIN if i%4 else (.75,.88,1),.25,.05,.01)
    T(g,6,.35); g.rbox((5.7,1.15,0),(2.6,2.3,2.1),W,.25,seg=3,sub=.8); B=face((1,0,0)); T(g,5,1); g.rring((7.02,1.05,0),B,1.15,1.85,.2,[(0,-.05),(0,.05),(.03,.08),(.13,.08),(.16,-.02)],GR,5); T(g,0,.6); g.plate((6.98,1.05,0),B,1.15,1.85,(.5,.52,.56),.2,.05,.01); T(g,102,5); g.rbox((7.06,2.22,0),(.06,.06,.9),(1,.95,.85),.02); g.decal("t_c4",(7.035,1.6,.0),B,.45); g.decal("flag",(5.7,1.35,1.055),face((0,0,1)),.7); g.decal("hazard",(7.036,.22,0),B,1.0,.12); T(g,1,.5); g.rbox((7.9,.0,0),(1.6,.25,1.7),D,.05); T(g,6,.5); g.rbox((-4.9,1.0,3.4),(1.6,1.4,1.2),GR,.12,Ry(.6),2,.8); g.lathe([(0,2.4),(.5,2.35),(.55,2.2),(.55,.4)],W,(-3.2,0,5.0),seg=20); g.lathe([(0,2.4),(.5,2.35),(.55,2.2),(.55,.4)],W,(-2.0,0,5.4),seg=20); T(g,5,1); g.tube(curve([(-3.2,2.4,5.0),(-3.0,2.9,4.6),(-2.6,2.8,3.9)],5),.07,ME,8); g.tube([(0,5,0),(0,7.4,0)],.035,ME,6); T(g,103); g.rbox((0,7.45,0),(.16,.16,.16),RED,.05); done("b_habitat",g,True,E0=5)
    g=G(); T(g,1,.35); g.rbox((0,-2,0),(5.4,5,9.4),(.33,.33,.33),.12,sub=1); T(g,5,.8)
    for i in range(8): g.tube([(2.45*math.cos(t),.5+2.45*math.sin(t),-4.4+i*1.257) for t in np.linspace(0,np.pi,17)],.065,W,8,False)
    [g.tube([(2.45*math.cos(t),.5+2.45*math.sin(t),-4.4),(2.45*math.cos(t),.5+2.45*math.sin(t),4.4)],.035,W,6,False) for t in np.linspace(0,np.pi,9)]; T(g,20)
    for s in(-1,1): g.rbox((s*1.35,.72,0),(1.25,.45,8.4),(.80,.81,.82),.05,sub=1); g.rbox((s*1.35,.93,0),(1.12,.08,8.2),(.14,.10,.07),.01,sub=1)
    r=np.random.default_rng(3)
    for i in range(110):
        s=-1 if i%2 else 1; c=A(s*1.35+r.uniform(-.42,.42),.96,r.uniform(-3.9,3.9)); k=i%5
        if k<3: # 잎채소
            for q in range(6): a=q*1.05+r.uniform(0,.5); l=r.uniform(.14,.24); d=A(math.cos(a),0,math.sin(a)); sd=A(-d[2],0,d[0]); g.sheet([[c+d*l*t+A(0,l*(1.1*t-.5*t*t),0)+sd*w*l*.38*math.sin(min(t*2.6,3)) for w in(-1,0,1)] for t in(0,.35,.7,1)],[(.16,.42,.12),(.30,.56,.16),(.42,.22,.30)][k],n=(0,1,0)) if q<5 else None
        else:
            g.tube([c,c+A(0,.62,0)],.012,(.25,.40,.15),4,False)
            for q in range(5): a=q*2.4; h=.2+.09*q; d=A(math.cos(a),.25,math.sin(a)); sd=A(-d[2],0,d[0]); g.sheet([[c+A(0,h,0)+d*.24*t+sd*w*.07*math.sin(t*2.8+.2) for w in(-1,1)] for t in(0,.5,1)],(.18,.44,.14),n=(0,1,0)); (ell(g,c+A(0,h,0)+d*.13-A(0,.05,0),(.045,.045,.045),(.86,.12,.06) if q%2 else (.95,.55,.1),nu=8,nv=6) if q%2==i%2 else None)
    T(g,102,6); [g.rbox((s*1.35,2.15,0),(.10,.05,8.0),(1,.55,.88),.02,sub=1) for s in(-1,1)]; T(g,5,.8); [g.tube([(s*1.35,2.17,z),(s*1.35,2.6,z)],.012,ME,4,False) for s in(-1,1) for z in(-3,0,3)]; T(g,6,.5); g.rbox((0,1.3,4.95),(1.6,2.2,1.0),W,.12,seg=2,sub=1); T(g,0,.6); g.plate((0,1.2,5.44),face((0,0,1)),1.0,1.8,(.5,.53,.56),.12,.04,.01); g.lathe([(0,3.2),(.7,3.1),(.8,2.9),(.8,.2)],(.35,.55,.75),(3.6,0,-2.5),seg=24); g.tube(curve([(3.6,.4,-1.8),(3.2,.3,-1.0),(2.6,.5,-.6)],4),.07,ME,8); done("b_green",g,True,E0=4)
    g=G(); T(g,5,.8)
    for i in range(3): x=i*3-3; g.lathe([(.32,-2.8),(.32,.06),(.10,.12),(.08,1.45),(.14,1.55)],[D,GR,ME,GR],(x,0,0),seg=16); B=Rx(.5); solar(g,(x,1.72,0),B,2.75,1.9); T(g,5,.8); gb(g,A(x,1.72,0)+B@A(0,-.14,0),(2.4,.10,.10),ME,B,True); gb(g,A(x,1.72,0)+B@A(0,-.12,0),(.10,.12,1.7),ME,B,True)
    T(g,6,.6); g.rbox((0,.35,-1.7),(1.2,.8,.6),W,.06); g.tube(curve([(-3,.1,0),(-1.5,.05,-.9),(-.4,.2,-1.5)],5),.03,DD,6); g.tube(curve([(3,.1,0),(1.5,.05,-.9),(.4,.2,-1.5)],5),.03,DD,6); T(g,102,2); g.rbox((.35,.55,-1.39),(.12,.05,.02),GRN,.01); g.decal("t_hv",(-.1,.42,-1.395),face((0,0,1)),.5); done("b_solar",g,True,E0=1)
    g=G(); T(g,5,.8); [truss(g,(1.9*math.cos(a),-.3,1.9*math.sin(a)),(.45*math.cos(a),4.1,.45*math.sin(a)),.26,.035,AC,12) for a in(0,2*np.pi/3,4*np.pi/3)]; [g.lathe([(.5,-.3),(.5,.08),(.25,.16)],GR,(1.9*math.cos(a),0,1.9*math.sin(a)),seg=16) for a in(0,2*np.pi/3,4*np.pi/3)]; T(g,6,.6); g.rbox((0,4.2,0),(1.3,1.0,1.3),W,.15,seg=2); g.lathe([(.35,3.7),(.35,3.4),(.22,3.3),(.22,1.0),(.42,.9),(.42,.5),(.05,-.5)],[GR,ME,ME,D,GR,ME],seg=20); 
    for i in range(44): t=i/43; a=t*16; q=A(math.cos(a)*.38,3.0-2.2*t,math.sin(a)*.38); b=A(math.cos(a+.37)*.38,3.0-2.2*(t+1/43),math.sin(a+.37)*.38); g.quad(q*[.55,1,.55],q,b,b*[.55,1,.55],ME,(0,1,0)); g.quad(q*[.55,1,.55],q,b,b*[.55,1,.55],GR,(0,-1,0))
    T(g,6,.6); g.rbox((2.6,.55,.2),(1.4,1.2,1.9),(.72,.32,.14),.1,seg=2); g.rbox((2.6,1.25,.2),(1.0,.2,1.4),D,.05); T(g,5,.8); g.tube(curve([(.3,.9,.0),(1.0,1.6,.1),(2.0,1.7,.2),(2.5,1.3,.2)],6),.16,D,12); T(g,20); r=np.random.default_rng(4); [ell(g,(2.6+r.uniform(-.4,.4),1.36+r.uniform(0,.1),.2+r.uniform(-.6,.6)),r.uniform(.08,.17,3),(.38,.33,.28),Ry(r.uniform(0,3)),7,5) for _ in range(22)]; T(g,103); g.rbox((0,4.78,0),(.18,.18,.18),(1,.7,.1),.05); T(g,102,3); g.rbox((0,4.25,.66),(.5,.06,.02),GRN,.01); g.decal("hazard",(0,3.9,.655),face((0,0,1)),1.1,.12); done("b_drill",g,True,E0=2)
    g=G(); T(g,0,.22); g.lathe([(9.3,-5),(9.3,.02),(9.1,.12),(7.9,.14)],[D,GR,GR],seg=64); g.lathe([(0,.14),(2.6,.14),(5.2,.14),(7.9,.14)],(.40,.41,.44),seg=64); T(g,20); g.lathe([(7.15,.143),(7.45,.143)],(.95,.78,.15),seg=64); g.lathe([(3.9,.143),(4.1,.143)],(.9,.9,.9),seg=64); up=face((0,1,0),(0,0,-1)); [gb(g,(s*1.25,.13,0),(.5,.03,4.2),(.95,.95,.95)) for s in(-1,1)]; gb(g,(0,.13,0),(2.4,.03,.5),(.95,.95,.95)); T(g,102,6); [g.lathe([(0,.26),(.12,.24),(.16,.15)],CO if i%2 else (1,.9,.7),(8.45*math.cos(a),0,8.45*math.sin(a)),seg=12) for i,a in enumerate(np.linspace(0,2*np.pi,25)[:-1])]; T(g,5,.8); [g.tube([(9.0*math.cos(a),0,9.0*math.sin(a)),(9.0*math.cos(a),2.4,9.0*math.sin(a))],.05,ME,8) for a in(.785,2.356,3.927,5.498)]; T(g,103); [g.rbox((9.0*math.cos(a),2.45,9.0*math.sin(a)),(.2,.2,.2),RED,.06) for a in(.785,2.356,3.927,5.498)]; [g.decal("hazard",(6.0*math.cos(a),.146,6.0*math.sin(a)),up@Rz(-a),2.0,.22) for a in(0,1.571,3.1416,4.712)]; done("b_pad",g,True,E0=1.5)
    g=G(); T(g,5,.8); truss(g,(0,-.3,0),(0,14,0),.8,.05,W,16); g.rbox((0,.05,0),(2.0,.3,2.0),D,.05); 
    for y in(4,8,12): T(g,20,1,True); gb(g,(0,y,0),(.95,.35,.95),AC,I3,True); g.acc=False
    for a,y,s in((0,9.6,1.5),(2.3,7.2,1.0),(4.2,11.2,.8)): B=Ry(-a)@Rz(-math.pi/2+.25); c=A(math.cos(a)*.9,y,math.sin(a)*.9); T(g,20); g.lathe([(x*s,yy*s) for x,yy in((0,0),(.35,.04),(.7,.16),(1,.34),(1.02,.33),(.7,.11),(.35,-.02),(0,-.06))],W,c,B,28,flip=-1); g.tube([c,c+B@A(0,.75*s,0)],.02,ME,5); T(g,5,.8); g.tube([(math.cos(a)*.3,y,math.sin(a)*.3),c],.05,GR,6)
    g.tube([(0,14,0),(0,16.5,0)],.03,ME,6); T(g,103); g.rbox((0,16.55,0),(.22,.22,.22),RED,.07); T(g,6,.6); g.rbox((1.7,.6,0),(1.1,1.3,.8),W,.06); g.decal("t_hv",(2.26,.8,0),face((1,0,0)),.5); T(g,102,3); g.rbox((2.255,.5,0),(.02,.05,.3),GRN,.008); done("b_antenna",g,True,E0=1.5)
    g=G(); go=(.90,.66,.25); T(g,1,.5); g.rbox((0,-1.7,0),(4.4,3.8,4.4),(.33,.33,.33),.08,sub=1); g.rbox((0,.55,0),(3.1,1.1,3.1),(.28,.29,.33),.1,sub=1); T(g,5,.5)
    g.lathe([(0,2.55),(.42,2.55),(.62,2.8),(.66,3.4),(.78,4.1),(.70,4.5),(.30,4.68),(0,4.7)],go,(0,0,0),seg=28,crease=70); [g.tube(curve([(s*.30,2.75,0),(s*.38,2.1,.06),(s*.36,1.5,0),(s*.40,1.15,-.02)],5),np.interp(np.linspace(0,1,16),[0,.5,1],[.34,.27,.25]),go,16) or g.rbox((s*.40,1.22,-.14),(.42,.28,.72),go,.10,seg=3) for s in(-1,1)]; g.tube(curve([(-.72,4.25,0),(-1.1,3.7,.05),(-1.12,3.0,-.25)],6),[.25]*8+[.2]*5,go,14); ell(g,(-1.12,2.85,-.3),(.2,.22,.2),go); g.tube(curve([(.72,4.25,0),(1.15,4.7,0),(1.2,5.6,-.05),(1.25,6.4,-.1)],6),[.25]*10+[.19]*9,go,14); ell(g,(1.26,6.55,-.1),(.2,.22,.2),go); g.lathe([(.36,4.62),(.40,4.70),(.36,4.80)],go,seg=24); ell(g,(0,5.25,0),(.66,.66,.66),go,nu=32,nv=20); T(g,20); g.sheet(np.array([[A(math.sin(a)*math.cos(b),math.sin(b),-math.cos(a)*math.cos(b))*.70+A(0,5.25,0) for b in np.linspace(-.6,.7,9)] for a in np.linspace(-1.05,1.05,15)]),(.10,.09,.07),away=(0,5.25,0)); T(g,5,.5); g.rbox((0,3.6,.80),(1.05,1.4,.5),go,.14,seg=3); T(g,102,8); ell(g,(1.27,7.05,-.1),(.30,.30,.30),(1,.90,.55)); g.decal("t_narae",(0,.62,-1.556),face((0,0,-1)),2.4); done("b_statue",g,True,E0=4)
# ================= 탐사 유산 =================
def relics():
    g=G(); go=(.84,.68,.40); gr=(.62,.63,.65); r=np.random.default_rng(6); T(g,7,1.6); o8,_=G.rr(4.3,4.3,1.0,1); m=len(o8)
    for y0,y1,c_,k0,k1 in((1.0,1.15,go,.93,1),(1.15,2.35,go,1,1),(2.35,2.5,D,1,.96)): g.sheet(np.array([[(q[0]*k,y+(r.uniform(-.02,.02)),q[1]*k) for y,k in((y0,k0),(y1,k1))] for q in np.vstack([o8,o8[:1]])]),c_,away=(0,1.7,0))
    for y,n in((2.5,1),(1.0,-1)): V=np.vstack([np.column_stack([o8[:,0]*.96,np.full(m,y),o8[:,1]*.96]),[[0,y,0]]]); g.add(V,np.tile((0,n,0),(m+1,1)),None,gr if n>0 else D,[[i,(i+1)%m,m] for i in range(m)])
    T(g,5,.5); g.lathe([(.35,1.0),(.45,.75),(.72,.32),(.75,.22),(.70,.24),(.42,.72),(0,.95)],[D,D,D,ME,DD,DD],seg=28)
    for i in range(4):
        a=2*np.pi*i/4; d=A(math.cos(a),0,math.sin(a)); s=A(-d[2],0,d[0]); T(g,3,2); g.tube([d*2.1+A(0,2.3,0),d*4.4+A(0,.25,0)],.085,go,10); T(g,5,1); [g.tube([d*2.05+s*q+A(0,1.15,0),d*3.7+A(0,.85,0)],.045,gr,8) for q in(-.9,.9)]; g.lathe([(0,.18),(.12,.16),(.45,.06),(.48,.0),(.44,-.03)],go,d*4.4,seg=22)
    d=A(1,0,0); [g.tube([(2.25,2.3,z),(4.1,.35,z)],.022,gr,6) for z in(-.24,.24)]; [g.tube([(2.25+i*.206,2.3-i*.2166,-.24),(2.25+i*.206,2.3-i*.2166,.24)],.016,gr,5) for i in range(10)]; T(g,20); g.rbox((2.18,1.7,.75),(.02,.32,.42),(.80,.80,.82),.008); g.rbox((0,2.6,0),(1.5,.2,1.5),gr,.05); [g.rbox((r.uniform(-1.6,1.6),2.55,r.uniform(-1.6,1.6)),(r.uniform(.2,.5),.18,r.uniform(.2,.5)),[gr,D,go][i%3],.03) for i in range(12)]
    T(g,20); g.rbox((.6,.28,-7.5),(.62,.36,.52),(.80,.80,.82),.03); solar(g,(.1,.62,-7.5),Rz(.5),.9,.9); solar(g,(1.15,.62,-7.5),Rz(-.5),.9,.9); g.rbox((6,.24,4),(1.1,.10,.6),gr,.02); T(g,20); g.rbox((6,.42,4),(.5,.24,.36),(.75,.7,.55),.02); T(g,5,2); g.tube([(5,-.1,-3),(5,2.2,-3)],.022,ME,8); g.tube([(5,2.16,-3),(6.28,2.16,-3)],.012,ME,6)
    for i in range(13): T(g,20); y0=2.14-i*.0655; fz=lambda x,y:-3+.035*math.sin(x*9+y*2)+.02*math.sin(x*17); x0=5.5 if i<7 else 5.02; [g.sheet([[(x,y,fz(x,y)+k*.004) for y in(y0,y0-.0655)] for x in np.linspace(x0,6.26,12)],(.70,.11,.14) if i%2==0 else (.92,.92,.92),n=(0,0,k)) for k in(-1,1)]
    [g.sheet([[(x,y,-3+.035*math.sin(x*9+y*2)+.02*math.sin(x*17)+k*.004) for y in np.linspace(2.14,2.14-.4585,4)] for x in np.linspace(5.02,5.5,6)],(.12,.16,.42),n=(0,0,k)) for k in(-1,1)]; T(g,20)
    for i in range(90): # 발자국
        t=i/90; a=.8+t*7+.3*math.sin(t*20); d=3.2+t*8; p=A(math.cos(a)*d+(.13 if i%2 else -.13)*math.sin(a),.008,math.sin(a)*d); B=Ry(-a+r.uniform(-.2,.2)); g.plate(p-A(0,.01,0),face((0,1,0),B@A(0,0,1)),.13,.33,(.24,.235,.23),.06,.014,.004,3); [gb(g,p+B@A(0,.006,-.11+k*.04),(.11,.006,.014),(.17,.165,.16),B) for k in range(6)]
    done("p_apollo",g,True)
    g=G(); w=(.84,.83,.80); T(g,6,.7); g.rbox((0,1.12,0),(1.55,.42,2.5),w,.07,seg=2,sub=.7); g.rbox((0,1.36,0),(1.35,.10,2.3),(.72,.72,.70),.03,sub=.7); g.rbox((0,1.42,1.2),(.62,.55,.75),D,.10,Rx(.5),2); [g.rbox((s*.38,1.45,1.35),(.03,.62,.85),GR,.01,Rx(.5)) for s in(-1,1)]
    for s in(-1,1):
        T(g,20); g.tube(curve([(s*1.18,.42,-1.15),(s*1.0,.95,-.95),(s*.92,1.05,-.2),(s*.95,.90,.35)],6),.055,(.70,.70,.68),10); g.tube(curve([(s*.95,.9,.35),(s*1.0,.72,.15),(s*1.18,.42,.05)],5),.05,(.70,.70,.68),10); g.tube(curve([(s*.95,.9,.35),(s*1.02,.80,.8),(s*1.18,.42,1.2)],5),.05,(.70,.70,.68),10)
        for z in(-1.15,.05,1.2): B=Rz(math.pi/2); c=(s*1.2,.28,z); T(g,5,1.5); g.lathe([(.24,-.18),(.28,-.17),(.285,0),(.28,.17),(.24,.18),(.235,0),(.24,-.18)],(.45,.45,.47),c,B,30,crease=50); [g.tube([A(*c)+B@A(math.cos(a)*.06,0,math.sin(a)*.06),A(*c)+B@A(math.cos(a+.35)*.15,.05,math.sin(a+.35)*.15),A(*c)+B@A(math.cos(a+.2)*.235,0,math.sin(a+.2)*.235)],.012,ME,4,False) for a in np.linspace(0,2*np.pi,7)[:-1]]; g.lathe([(0,.09),(.07,.08),(.07,-.08),(0,-.09)],D,c,B,14); [gb(g,A(*c)+B@(Ry(a)@A(.288,0,0)),(.012,.33,.02),D,B@Ry(a),True) for a in np.linspace(0,2*np.pi,25)[:-1]]
    T(g,20); g.lathe([(.09,1.35),(.09,1.5),(.055,1.55),(.055,2.35),(.09,2.4)],w,(.5,0,-.95),seg=16); g.rbox((.5,2.52,-1.0),(.62,.26,.28),w,.05,seg=2); g.lathe([(0,.05),(.075,.04),(.10,.02),(.105,-.02)],[DD,ME,ME],(.60,2.53,-1.15),Rx(-math.pi/2),18); [g.lathe([(0,.04),(.03,.035),(.04,0)],[DD,ME],(x,2.50,-1.145),Rx(-math.pi/2),12) for x in(.38,.30)]; g.tube(curve([(-.5,1.15,-1.3),(-.62,1.55,-1.9),(-.55,1.35,-2.5)],6),.06,w,12); g.tube(curve([(-.55,1.35,-2.5),(-.45,.95,-2.75),(-.42,.72,-2.82)],5),.05,w,12); g.lathe([(0,.2),(.18,.18),(.2,.0),(.17,-.16),(0,-.18)],D,(-.42,.62,-2.84),Rx(.4),18); g.tube([(-.42,.5,-2.9),(-.42,.3,-2.98)],.04,ME,8); g.tube([(-.35,1.4,.5),(-.35,2.0,.6)],.012,ME,5); T(g,5,1); g.lathe([(0,.03),(.28,.03),(.30,0),(0,-.02)],w,(-.45,1.62,.45),Rx(-.5),6)
    h=A(-5,.62,-4); T(g,20); g.rbox(h,(.20,.16,.20),(.70,.58,.32),.025); g.tube([h+A(0,.05,0),h+A(0,.62,0)],.012,ME,6); [g.tube(curve([h+A(0,.06,0),h+A(math.cos(a)*.22,.02,math.sin(a)*.22),h+A(math.cos(a)*.40,-.60,math.sin(a)*.40)],4),.011,DD,5) or g.lathe([(0,.02),(.03,.0)],D,h+A(math.cos(a)*.40,-.61,math.sin(a)*.40),seg=8) for a in(.785,2.356,3.927,5.498)]; [g.sheet([[h+A(0,.26+i*.11,0)+Ry(i*1.4)@A(x,.004*z*60*np.sign(x),z*(.06-.03*abs(x)/.6)) for z in(-1,0,1)] for x in np.linspace(-.6,.6,13)],(.12,.12,.13),n=(0,k,0)) for i in range(2) for k in(-1,1)]; solar(g,h+A(0,.66,0),I3,.42,.17); g.decal("p_earth",(0,1.418,.2),face((0,1,0),(0,0,-1)),.3); done("p_rover",g,True)
# ================= 소행성 =================
def rocks_():
    from trimesh.creation import icosphere
    for k in range(3):
        r=np.random.default_rng(20+k); m=icosphere(3); V=np.array(m.vertices); F=np.array(m.faces); f=np.ones(len(V))
        for o_ in range(5):
            fr=1.1*1.9**o_
            for _ in range(5): d=nz(r.normal(size=3)); f+=.115*.62**o_*np.sin(V@d*fr*2+r.uniform(0,6.28))/1.6
        for _ in range(26): c=nz(r.normal(size=3)); R=r.uniform(.12,.55)*r.random()**.6; q=np.arccos(np.clip(V@c,-1,1))/R; f-=np.where(q<1,(1-q*q)*R*.42,0)-np.where((q>=1)&(q<1.5),np.sin((q-1)*2*np.pi)*R*.07*(1.5-q)*2,0)
        P=V*f[:,None]*[1,.78,.88]; P/=np.abs(P).max(); N=np.zeros_like(P); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); [np.add.at(N,F[:,i],fn) for i in range(3)]; g=G(); g.tex=20; c=np.array([(.46,.42,.38),(.38,.36,.35),(.52,.44,.36)][k]); g.add(P,nz(N),None,c,F); done(f"ast_{k}",g,ng=96)
[f() for f in(core,wheel,iss,ships,bases,relics,rocks_)]; save(sys.argv[1],out); print("world",len(out),sum(len(a["F"]) for a,_ in out.values()))
