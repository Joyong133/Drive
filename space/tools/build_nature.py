#!/usr/bin/env python3
"""Poly Haven(CC0) 소재 -> 지면/바위 텍스처 배열, 잎 아틀라스. 사용: build_nature.py <받은폴더> assets/tex"""
import sys,os,glob,numpy as np
from PIL import Image,ImageFilter,ImageDraw
D,O=sys.argv[1:3]; W0=sys.argv[3] if len(sys.argv)>3 else "all"; on=lambda k: W0 in("all",k); Image.MAX_IMAGE_PIXELS=None; rng=np.random.default_rng(7)
def ld(p,s,m='RGB'):
    q=glob.glob(f"{D}/{p}.*"); return Image.open(q[0]).convert(m).resize((s,s),Image.LANCZOS)
def norm(im,sat=1.0):
    """평균색으로 나눈 상대 반사율 (선형 -> sqrt 저장, 0.5=평균의 1배)"""
    a=(np.asarray(im)/255.0)**2.2; lum=a.mean(2,keepdims=True); a=lum+(a-lum)*sat; r=a/np.maximum(a.reshape(-1,3).mean(0),1e-3); return np.sqrt(np.clip(r*0.25,0,1))
def nrm8(a): return Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8'))
L=["forrest_ground_01","coast_sand_01","dry_ground_rocks","moon_dusted_02","snow_02","rock_boulder_cracked","cliff_side","rock_boulder_dry","mud_cracked_dry_03","mossy_rock","forest_leaves_02","leafy_grass"]
if not on("ground"): L=[]
S=1024; A=Image.new('RGBA',(S*4,S*3)); N=Image.new('RGB',(S*4,S*3))
for i,n in enumerate(L):
    d=norm(ld(n+"/Diffuse",S)); h=np.asarray(ld(n+"/Displacement",S,'L'),float); lo,hi=np.percentile(h,[1,99]); h=np.clip((h-lo)/max(hi-lo,1),0,1); hb=np.asarray(nrm8(h).filter(ImageFilter.GaussianBlur(60)),float)/255
    if n in('moon_dusted_02','snow_02','coast_sand_01'): h=np.clip((h-hb)*3+.5,0,1)
    if n=='snow_02': d=0.5+(d-0.5)*.3
    if n in('forrest_ground_01','leafy_grass','forest_leaves_02','cliff_side'): lu=d.mean(2,keepdims=True); d=lu+(d-lu)*.62
    if n=='mossy_rock': lu=d.mean(2,keepdims=True); d=lu+(d-lu)*.45
    lb=np.asarray(nrm8(d.mean(2)).filter(ImageFilter.GaussianBlur(110)),float)/255; d=np.clip(d*(lb.mean()/np.maximum(lb,.05))[...,None]**.7,0,1) # 큰 얼룩 제거(반복 무늬 감소)
    if n=="moon_dusted_02": # 색 변화가 거의 없어 높이로 음영을 더한다
        d=np.clip(d*(0.82+0.36*h[...,None]),0,1)
    g=np.asarray(ld(n+"/nor_gl",S),float)/255.0
    if n in("moon_dusted_02","red_sand","coast_sand_01","snow_02"): g[...,:2]=np.clip((g[...,:2]-.5)*1.8+.5,0,1)
    lum=h; box=np.asarray(nrm8(h).filter(ImageFilter.GaussianBlur(9)),float)/255; ao=np.clip(1-(box-h)*1.6,0.35,1); g[...,2]=ao
    a=np.dstack([d,np.clip(h,.03,1)]); p=((i%4)*S,(i//4)*S); A.paste(nrm8(a),p); N.paste(nrm8(g),p)
if L: A.save(O+"/ground_a.webp",quality=88,alpha_quality=88,method=3,exact=True); N.save(O+"/ground_n.webp",quality=88,method=3); print("ground",flush=True)
R=["boulder_01","namaqualand_boulder_02","namaqualand_boulder_03","namaqualand_boulder_04","namaqualand_boulder_05","rock_07","rock_09","moon_rock_01","moon_rock_02","moon_rock_03","moon_rock_06","moon_rock_04"]
if not on("rocks"): R=[]
S=512; A=Image.new('RGB',(S*4,S*3)); N=Image.new('RGB',(S*4,S*3))
for i,n in enumerate(R):
    p=((i%4)*S,(i//4)*S); A.paste(nrm8(norm(ld(n+"/textures/*diff*",S),.35)),p); g=np.asarray(ld(n+"/textures/*nor_gl*",S),float)/255
    arm=np.asarray(ld(n+"/textures/*arm*",S),float)/255; g[...,2]=arm[...,0]; N.paste(nrm8(g),p)
if R: A.save(O+"/rocks_a.webp",quality=90,method=3); N.save(O+"/rocks_n.webp",quality=90,method=3); print("rocks")
for n in [] if not on("rocks") else ["potted_plant_04","calathea_orbifolia_01","anthurium_botany_01"]: ld(n+"/textures/*diff*",512).save(f"{O}/pl_{n}.webp",quality=88)
# ---------- 잎 아틀라스 ----------
if not on("leaves"): sys.exit()
def rgba(d,a,s=None):
    im=Image.open(glob.glob(f"{D}/{d}.*")[0]).convert('RGB'); m=Image.open(glob.glob(f"{D}/{a}.*")[0]).convert('L').resize(im.size); im.putalpha(m); return im
def big(c):
    from collections import deque
    k=max(1,max(c.size)//160); m=np.asarray(c.getchannel('A').resize((max(1,c.size[0]//k),max(1,c.size[1]//k)),Image.BOX))>60; lab=np.zeros(m.shape,int); best=(0,0); n=0
    for y,x in zip(*np.nonzero(m)):
        if lab[y,x]: continue
        n+=1; q=deque([(y,x)]); lab[y,x]=n; t=0
        while q:
            a,b=q.popleft(); t+=1
            for dy,dx in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                u,v=a+dy,b+dx
                if 0<=u<m.shape[0] and 0<=v<m.shape[1] and m[u,v] and not lab[u,v]: lab[u,v]=n; q.append((u,v))
        best=max(best,(t,n))
    keep=Image.fromarray(((lab==best[1])*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).resize(c.size); a=np.asarray(c).copy(); a[...,3]=np.minimum(a[...,3],np.asarray(keep)); c=Image.fromarray(a,'RGBA'); return c.crop(c.getchannel('A').point(lambda v:255 if v>90 else 0).getbbox())
def cut(im,box,one=True): # 비율 상자 -> 여백 제거
    w,h=im.size; c=im.crop([int(box[0]*w),int(box[1]*h),int(box[2]*w),int(box[3]*h)]); return big(c) if one else c.crop(c.getchannel('A').point(lambda v:255 if v>90 else 0).getbbox())
def put(dst,src,xy,ang,ln,sh=1.0,anchor=(.5,1.0),tint=None,flip=False):
    """src의 밑동(anchor)을 xy에 두고 ang(도, 0=위) 방향으로 길이 ln만큼"""
    if flip: src=src.transpose(Image.FLIP_LEFT_RIGHT)
    k=ln/src.size[1]; s=src.resize((max(2,int(src.size[0]*k)),max(2,int(ln))),Image.LANCZOS); w,h=s.size; r=int(np.hypot(w,h))+2; c=Image.new('RGBA',(2*r,2*r)); c.paste(s,(int(r-w*anchor[0]),int(r-h*anchor[1]))); c=c.rotate(-ang,Image.BICUBIC)
    if sh!=1.0 or tint is not None:
        a=np.asarray(c).astype(float); a[...,:3]*=sh
        if tint is not None: a[...,:3]*=np.array(tint)
        c=Image.fromarray(np.clip(a,0,255).astype('uint8'),'RGBA')
    dst.alpha_composite(c,(0,0)) if False else dst.paste(Image.alpha_composite(dst.crop([int(xy[0]-r),int(xy[1]-r),int(xy[0]+r),int(xy[1]+r)]),c),(int(xy[0]-r),int(xy[1]-r)))
def cell(): return Image.new('RGBA',(1536,1536))   # 512 여백 포함 작업판
def done(c,s=512): return c.crop([512,512,1024,1024]) if s==512 else c
fir=rgba("fir_tree_01/twig_diff","fir_tree_01/twig_alpha"); F=[cut(fir,b) for b in [(.32,.40,.62,.79),(.64,.38,.96,.84),(.66,.04,.96,.38),(.19,.05,.43,.32)]]
isl=rgba("island_tree_01/leaves_diff","island_tree_01/leaves_alpha"); B=[cut(isl,b) for b in [(.02,.02,.14,.42),(.155,.02,.33,.4),(.34,.02,.48,.37),(.50,.02,.65,.37),(.68,.02,.83,.42),(.0,.6,.18,.97),(.2,.57,.36,1),(.4,.6,.57,.99)]]
sh3=rgba("shrub_03/Diffuse","shrub_03/Alpha"); H=[cut(sh3,b) for b in [(.02,.04,.26,.30),(.28,.1,.5,.36),(.02,.3,.31,.66),(.43,.36,.6,.58),(.04,.66,.25,.92),(.47,.6,.74,.95)]]; Sp=cut(sh3,(.72,.25,.9,.92))
jac=rgba("jacaranda_tree/leaves_diff","jacaranda_tree/leaves_alpha"); J=[cut(jac,(.15,.02,1,.48)).rotate(90,expand=True),cut(jac,(.23,.58,1,1)).rotate(90,expand=True)]
fern=rgba("fern_02/Diffuse","fern_02/Alpha"); E=[cut(fern,b) for b in [(.08,.1,.24,.93),(.32,.03,.47,.78),(.53,.02,.66,.5),(.71,.1,.84,.88)]]
gr=rgba("grass_medium_02/Diffuse","grass_medium_02/Alpha"); G=[cut(gr,b) for b in [(.0,.06,.1,.97),(.35,.2,.42,.73),(.65,.18,.75,.9),(.88,.1,1,.97),(.12,.1,.24,.97)]]
em=rgba("flower_empodium/Diffuse","flower_empodium/Alpha"); Fl=[cut(em,(.55,.5,.77,.72)),cut(em,(.55,.74,.77,.96))]; so=rgba("shrub_sorrel_01/Diffuse","shrub_sorrel_01/Alpha"); Cl=[cut(so,(.0,.01,.4,.38)),cut(so,(.44,.0,.87,.4)),cut(so,(.0,.42,.44,.82))]; Pk=cut(so,(.45,.42,.85,.76),False)
we=rgba("weed_plant_02/Diffuse","weed_plant_02/Alpha"); W=[cut(we,(.0,.1,.27,.6)),cut(we,(.24,.04,.72,.3)).rotate(-90,expand=True),cut(we,(.13,.48,.72,.78)).rotate(-90,expand=True)]
U=lambda a,b: float(rng.uniform(a,b)); P=lambda l: l[int(rng.integers(len(l)))]
def stem(c,a,b,w,col): ImageDraw.Draw(c).line([a,b],fill=col,width=w)
AT=Image.new('RGBA',(2560,2048)); i=0
def add(c):
    global i
    AT.paste(c,((i%5)*512,(i//5)*512)); i+=1
# 0,1 전나무 가지
for v in range(2):
    c=cell(); stem(c,(768,1022),(768,560),9,(70,55,42,255))
    for k in range(26):
        t=k/25; y=990-t*430; s=1 if k%2 else -1; put(c,P(F),(768,y),s*U(48,68)*(1-.55*t),(250-150*t)*U(.85,1.1),.62+.45*t,flip=rng.random()<.5)
    put(c,F[0],(768,600),U(-6,6),120,1.05); add(done(c))
# 2,3,4 넓은잎 뭉치 (안쪽 어둡게)
for v in range(3):
    c=cell(); 
    for k in range(7): a=np.radians(U(-70,70)); stem(c,(768,1022),(768+np.sin(a)*190,1022-np.cos(a)*330),6,(78,62,46,255))
    src=[B,B,H][v]; n=[210,150,95][v]
    for k in range(n):
        t=k/n; r=235*np.sqrt(U(0,1)); a=U(0,2*np.pi); x=768+np.cos(a)*r*.95; y=770+np.sin(a)*r*.9; q=(y-560)/440; ln=[U(62,92),U(78,112),U(80,130)][v]
        put(c,P(src),(x,y),np.degrees(np.arctan2(x-768,(860-y)))+U(-45,45),ln,(.42+.62*t)*(1.12-.35*q),flip=rng.random()<.5)
    add(done(c))
# 5 자카란다 겹잎
c=cell()
for k in range(15): t=k/14; put(c,P(J),(768+U(-20,20),1015-U(0,60)),U(-78,78),U(330,470),.5+.55*t)
add(done(c))
# 6 야자잎 (세로 긴 잎)
c=cell(); stem(c,(768,1022),(768,530),8,(120,118,60,255))
for k in range(64): t=k/63; y=1000-t*470; s=1 if k%2 else -1; put(c,G[2] if k%3 else G[0],(768,y),s*(62-38*t),(215*np.sin(np.pi*(t*.8+.16))+30),.75+.35*t,tint=(.85,1.12,.72))
add(done(c))
# 7 고사리
c=cell()
for k in range(11): t=k/10; put(c,P(E),(768+U(-10,10),1016),(k-5)*15.5+U(-5,5),U(330,470)*(1-.25*abs(k-5)/5),.6+.5*U(0,1))
add(done(c))
# 8,9 풀 다발, 10 마른 풀 + 이삭
for v in range(3):
    c=cell()
    for k in range([95,70,75][v]): t=k/90; x=768+U(-225,225)*[1,.7,.9][v]; put(c,P(G),(x,1020),(x-768)*.09+U(-20,20),U(150,470)*(1-.35*abs(x-768)/230),.5+.6*t,tint=[(.90,1.06,.70),(1.0,1.04,.74),(1.2,1.06,.74)][v])
    if v==2:
        for k in range(9): put(c,Sp,(768+U(-190,190),1010),U(-16,16),U(330,470),.95,tint=(1.2,1.0,.75))
    add(done(c))
# 11 들꽃 12 분홍꽃+토끼풀 13 넓은 잡초
c=cell()
for k in range(60): x=768+U(-200,200); put(c,P(G),(x,1020),U(-25,25),U(140,330),.5+U(0,.4),tint=(.8,1.15,.62))
for k in range(17): x=768+U(-205,205); y=U(580,830); stem(c,(768+(x-768)*.8,1020),(x,y),4,(70,98,45,255)); put(c,P(Fl),(x,y+38),U(-25,25),U(62,92),U(.95,1.15))
add(done(c)); c=cell()
for k in range(70): x=768+U(-215,215); y=U(790,1000); stem(c,(x,1022),(x,y),3,(80,110,55,255)); put(c,P(Cl),(x,y+40),U(-40,40),U(70,110),.55+.5*k/70)
for k in range(16): x=768+U(-200,200); y=U(640,800); stem(c,(x,1022),(x,y),3,(110,130,70,255)); put(c,Pk,(x,y+32),U(-30,30),U(56,84),1.05)
add(done(c)); c=cell()
for k in range(24): put(c,P(W),(768+U(-30,30),1016),(k%12-5.5)*14+U(-8,8),U(230,440),.5+.5*k/24)
add(done(c))
# 14 외계 잎(회색조로 물들일 큰 잎) 15 산호/촉수 잎
c=cell()
for k in range(13): put(c,W[2] if k%2 else B[1],(768,1016),(k-6)*13,U(380,480),.6+.45*U(0,1))
add(done(c)); c=cell()
for k in range(40): put(c,P([G[0],G[3]]),(768+U(-60,60),1018),U(-60,60),U(220,480),.6+.5*k/40,tint=(1,1.05,.9))
add(done(c))
# 16 활엽수 껍질 17 야자 껍질 18 소나무 껍질 19 자작나무풍
for k,(n,t,sat) in enumerate([("bark_brown_02",(.40,.33,.27),.5),("palm_tree_bark",(.46,.42,.36),.7),("pine_bark",(.36,.27,.22),.8),("rock_boulder_dry",(.78,.76,.72),.5)]):
    d=np.asarray(norm(ld(n+"/Diffuse",512),sat))**2*4*np.array(t)**2.2; add(Image.merge('RGBA',nrm8(np.clip(d,0,1)**(1/2.2)).split()+(Image.new('L',(512,512),255),)))
# 투명 영역으로 색 번짐 (밉맵 테두리 방지)
a=np.asarray(AT).astype(float); rgb=a[...,:3]*(a[...,3:]/255); al=a[...,3]/255; out=a[...,:3].copy(); 
acc=np.zeros_like(rgb); ww=np.zeros_like(al)
def bb(x,r): # 상자 흐림 (누적합)
    for ax in(0,1):
        q=np.pad(x,[(r+1,r) if k==ax else (0,0) for k in range(x.ndim)],mode='edge').cumsum(ax); n=x.shape[ax]; x=(np.take(q,np.arange(2*r+1,2*r+1+n),ax)-np.take(q,np.arange(0,n),ax))/(2*r+1)
    return x
for s in (2,6,16,48,120):
    b=bb(rgb,s); m=bb(al,s); f=(ww<1e-3)&(m>1e-3); acc[f]=b[f]/m[f][:,None]; ww[f]=1
s=al>.5; out[~s]=acc[~s]; o=np.dstack([out,a[...,3]]); Image.fromarray(np.clip(o,0,255).astype('uint8'),'RGBA').save(O+"/leaves.webp",quality=90,alpha_quality=95,method=3,exact=True); print("leaves")
