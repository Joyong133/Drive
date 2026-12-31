#!/usr/bin/env python3
"""선체 질감 배열(hull.webp: nx,ny,거칠기,밝기)과 데칼 아틀라스(decals.webp). 사용: build_hull.py <폴리헤이븐폴더> assets/tex [hull|decals]"""
import sys,json,glob,math,numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
D,O=sys.argv[1:3]; W0=sys.argv[3] if len(sys.argv)>3 else "all"; rng=np.random.default_rng(11); N=512; K=2
def blur(a,r): return np.asarray(Image.fromarray((np.clip(np.pad(a,64,mode='wrap'),0,1)*65535).astype('uint16').astype('int32'),'I').convert('F').filter(ImageFilter.GaussianBlur(r)) if False else Image.fromarray(np.clip(np.pad(a,64,mode='wrap'),0,1).astype('float32')*255).convert('L').filter(ImageFilter.GaussianBlur(r)),float)[64:-64,64:-64]/255
def noise(f,o,s):
    out=np.zeros((N,N)); r=np.random.default_rng(s)
    for i in range(o):
        n=f*2**i
        if n>N: break
        g=r.random((n,n)); im=Image.fromarray((np.tile(g,(3,3))*255).astype('uint8')).resize((N*3,N*3),Image.BICUBIC); out+=np.asarray(im,float)[N:2*N,N:2*N]/255*.5**i
    return (out-out.min())/(out.max()-out.min())
def fin(h,rough,alb,k): # 높이(0..1, 픽셀 단위 k) -> 배열
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; l=np.sqrt(gx*gx+gy*gy+1); return np.dstack([-gx/l*.5+.5,gy/l*.5+.5,np.clip(rough,0,1),np.clip(alb,0,1)])
def canvas(v=0): im=Image.new('L',(N*K,N*K),v); return im,ImageDraw.Draw(im)
def down(im): return np.asarray(im.resize((N,N),Image.LANCZOS),float)/255
def split(x,y,w,h,mn,out,r):
    if (w>mn*2 or h>mn*2) and (r.random()<.86 or w>N*.55 or h>N*.55):
        if w>h: c=int(w*r.choice([.33,.5,.5,.67])); split(x,y,c,h,mn,out,r); split(x+c,y,w-c,h,mn,out,r)
        else: c=int(h*r.choice([.33,.5,.5,.67])); split(x,y,w,c,mn,out,r); split(x,y+c,w,h-c,mn,out,r)
    else: out.append((x,y,w,h))
def panels(seed,mn,gap,detail):
    r=np.random.default_rng(seed); P=[]; split(0,0,N,N,mn,P,r); im,d=canvas(0); al,da=canvas(255); ro,dr=canvas(110)
    for x,y,w,h in P:
        k=K; b=[x*k+gap*k,y*k+gap*k,(x+w)*k-gap*k,(y+h)*k-gap*k]; lv=int(200+r.integers(-22,22)); d.rounded_rectangle(b,6*k,fill=lv); da.rounded_rectangle(b,6*k,fill=int(228+r.integers(-16,16))); dr.rounded_rectangle(b,6*k,fill=int(105+r.integers(-14,30)))
        for cx,cy in((x+11,y+11),(x+w-11,y+11),(x+11,y+h-11),(x+w-11,y+h-11)):
            if min(w,h)>44: d.ellipse([(cx-4)*k,(cy-4)*k,(cx+4)*k,(cy+4)*k],fill=lv-70); d.ellipse([(cx-3)*k,(cy-3)*k,(cx+3)*k,(cy+3)*k],fill=lv+22); d.line([(cx-2)*k,cy*k,(cx+2)*k,cy*k],fill=lv-60,width=k); da.ellipse([(cx-4)*k,(cy-4)*k,(cx+4)*k,(cy+4)*k],fill=190)
        q=r.random()
        if detail and min(w,h)>70 and q<.55:
            if q<.2: # 환기 슬롯
                n=int(min(h*.5,70)//11)
                for i in range(n): yy=y+h*.3+i*11; d.rounded_rectangle([(x+w*.25)*k,yy*k,(x+w*.75)*k,(yy+5)*k],2*k,fill=lv-150); da.rounded_rectangle([(x+w*.25)*k,yy*k,(x+w*.75)*k,(yy+5)*k],2*k,fill=70)
            elif q<.4: # 점검구
                bb=[(x+w*.2)*k,(y+h*.22)*k,(x+w*.8)*k,(y+h*.78)*k]; d.rounded_rectangle(bb,12*k,fill=lv-90); bb=[bb[0]+4*k,bb[1]+4*k,bb[2]-4*k,bb[3]-4*k]; d.rounded_rectangle(bb,9*k,fill=lv+18); da.rounded_rectangle(bb,9*k,fill=236); d.rounded_rectangle([(x+w*.44)*k,(y+h*.68)*k,(x+w*.56)*k,(y+h*.72)*k],2*k,fill=lv-80)
            else: # 덧판
                bb=[(x+w*.12)*k,(y+h*.4)*k,(x+w*.88)*k,(y+h*.6)*k]; d.rounded_rectangle(bb,4*k,fill=lv+40)
    h=down(im); a=down(al); rf=down(ro); return h,a,rf
def L_panel(seed,mn,gap,detail,k=9):
    h,a,rf=panels(seed,mn,gap,detail); h2=blur(h,1.1); ao=np.clip(1-(blur(h,7)-h2)*1.8,.3,1.05); n=noise(4,6,seed); sc=noise(64,3,seed+1); rough=rf+.18*(n-.5)+.10*(sc-.5); a=(.55+.45*a)*ao*(1-.10*np.clip(1-blur(h,10)*1.25,0,1))*(1-.07*n); return fin(h2+.004*sc,rough,a*.95,k)
def L_floor():
    im,d=canvas(150); al,da=canvas(215); s=N//2
    for j in range(2):
        for i in range(2):
            x,y=i*s,j*s; d.rounded_rectangle([(x+3)*K,(y+3)*K,(x+s-3)*K,(y+s-3)*K],10*K,fill=175); 
            for v in range(8):
                for u in range(8):
                    cx=x+22+u*30; cy=y+22+v*30; an=math.pi/4*(1 if (u+v)%2 else -1); p=[]
                    for t in range(14): q=2*math.pi*t/14; ex,ey=math.cos(q)*11,math.sin(q)*3.6; p.append(((cx+ex*math.cos(an)-ey*math.sin(an))*K,(cy+ex*math.sin(an)+ey*math.cos(an))*K))
                    d.polygon(p,fill=235); da.polygon(p,fill=250)
            da.rounded_rectangle([(x+1)*K,(y+1)*K,(x+s-1)*K,(y+s-1)*K],10*K,outline=90,width=3*K)
    h=blur(down(im),1.4); n=noise(5,6,5); w=noise(3,3,8); return fin(h,.42+.25*(n-.5)+.18*(1-down(im)),(down(al)*.95)*np.clip(1-(blur(h,6)-h)*1.6,.4,1.05)*(1-.14*w),7)
def L_pad():
    y,x=np.mgrid[0:N,0:N]/N; u=np.abs(np.sin(np.pi*x*4)); v=np.abs(np.sin(np.pi*y*4)); h=(u*v)**.42; st=noise(90,2,3); h=h*.9+.02*noise(20,4,7); ed=np.minimum(u,v); return fin(h,.72+.1*(st-.5),np.clip(.74+.26*np.clip(ed*5,0,1),0,1)*(1-.05*noise(5,4,2)),26)
def L_dark(): h=noise(110,2,21)*.6+noise(40,3,22)*.4; n=noise(4,5,23); return fin(h,.55+.18*(n-.5),.90-.12*n,.9)
def L_brush():
    r=np.random.default_rng(5); a=r.random((N,N)); a=np.asarray(Image.fromarray((np.tile(a,(1,3))*255).astype('uint8')).filter(ImageFilter.BoxBlur(0)),float)/255; c=np.cumsum(np.pad(a,((0,0),(30,30)),mode='wrap'),1); s=(c[:,60:]-c[:,:-60])/60; s=s[:,N:2*N]; s=(s-s.min())/(s.max()-s.min()); n=noise(4,6,31); return fin(s*.25,.30+.22*(s-.5)+.16*(n-.5),.88+.14*(s-.5)-.08*n,1.6)
def L_scan(n,rb,k):
    nr=np.asarray(Image.open(glob.glob(f"{D}/{n}/nor_gl.*")[0]).convert('RGB').resize((N,N),Image.LANCZOS),float)/255; df=np.asarray(Image.open(glob.glob(f"{D}/{n}/Diffuse.*")[0]).convert('L').resize((N,N),Image.LANCZOS),float)/255; df=np.clip(.86*df/df.mean(),0,1); xy=np.clip((nr[...,:2]-.5)*k+.5,0,1); return np.dstack([xy,np.full((N,N),rb)+.15*(df.mean()-df),df])
if W0 in("all","hull"):
    Ls=[L_panel(4,130,2.2,True),L_dark(),L_floor(),L_scan("poly_wool_herringbone",.92,1.5),L_scan("fabric_leather_02",.50,1.8),L_brush(),L_panel(9,56,1.5,True,7),L_pad()]
    A=np.zeros((N*2,N*4,4))
    for i,l in enumerate(Ls): A[(i//4)*N:(i//4+1)*N,(i%4)*N:(i%4+1)*N]=l
    Image.fromarray((np.clip(A,0,1)*255+.5).astype('uint8'),'RGBA').save(O+"/hull.webp",quality=93,alpha_quality=95,exact=True,method=3); print("hull")
if W0 not in("all","decals"): sys.exit()
# ================= 데칼 =================
Z=2048; AT=Image.new('RGBA',(Z,Z),(0,0,0,0)); R={}; F=lambda s:ImageFont.truetype("assets/font/Pretendard-SemiBold.otf",s)
C=(90,220,255); G=(110,255,170); Y=(255,200,90); RD=(255,95,80); WH=(225,240,250); DM=(40,95,120); BG=(4,12,20,255)
Q=[]
def place(n,im): Q.append((n,im))
def pack():
    y=0; items=sorted(Q,key=lambda q:-q[1].size[1]); sh=[]  # [y,h,x]
    for n,im in items:
        w,h=im.size
        for q in sh:
            if q[2]+w<=Z and h<=q[1]: break
        else: q=[y,h,0]; sh.append(q); y+=h+4
        assert q[0]+h<=Z,(n,q); AT.paste(im,(q[2],q[0])); R[n]=[q[2]+1,q[0]+1,w-2,h-2]; q[2]+=w+4
    return y
def scr(t,w=508,h=316):
    im=Image.new('RGBA',(w,h),BG); d=ImageDraw.Draw(im); 
    for y in range(0,h,4): d.line([0,y,w,y],fill=(6,17,27,255))
    d.rectangle([6,6,w-7,h-7],outline=DM,width=2); d.rectangle([6,6,w-7,36],fill=(10,45,62,255)); d.text((16,9),t,font=F(20),fill=WH); return im,d
def bar(d,x,y,w,h,v,c): d.rectangle([x,y,x+w,y+h],outline=DM); d.rectangle([x+2,y+2,x+2+(w-4)*v,y+h-2],fill=c)
def planet(name,s,ph=.6,rot=0.0):
    t=np.asarray(Image.open(f"assets/tex/{name}_a.png").convert('RGB').resize((1024,512)),float); y,x=np.mgrid[0:s,0:s]; X=(x+.5)/s*2-1; Yy=1-(y+.5)/s*2; r2=X*X+Yy*Yy; z=np.sqrt(np.clip(1-r2,0,1)); u=((np.arctan2(X,z)/(2*np.pi)+.5+rot)%1*1023).astype(int); v=((np.arccos(np.clip(Yy,-1,1))/np.pi)*511).astype(int); l=np.clip(X*-.55+Yy*.35+z*ph,0,1)[...,None]; c=t[v,u]*(.05+1.15*l); a=np.clip((1-np.sqrt(r2))*s/2,0,1); return Image.fromarray(np.dstack([np.clip(c,0,255),a*255]).astype('uint8'),'RGBA')
im,d=scr("추진계통 / 주엔진")
for i,(n,v,c) in enumerate([("좌현 추력",.82,G),("우현 추력",.80,G),("노심 온도",.61,Y),("냉각 압력",.74,C),("도약 코일",.93,C)]): d.text((18,52+i*50),n,font=F(20),fill=WH); bar(d,130,54+i*50,270,22,v,c); d.text((412,52+i*50),f"{int(v*100)}%",font=F(20),fill=c)
place("engine",im); im,d=scr("생명유지")
for i,(n,v) in enumerate([("산소","20.9%"),("기압","101.3kPa"),("이산화탄소","0.04%"),("온도","22.4℃"),("습도","46%")]): d.text((18,48+i*30),n,font=F(20),fill=C); d.text((150,48+i*30),v,font=F(20),fill=WH)
for k,c in enumerate([G,C,Y]): d.line([(270+i*4,120+k*62+math.sin(i*.35+k)*14+math.sin(i*.9)*6) for i in range(56)],fill=c,width=2)
d.text((18,214),"정상",font=F(56),fill=G); place("life",im); im,d=scr("근접 레이더")
for r in(40,80,120): d.ellipse([150-r,172-r,150+r,172+r],outline=DM,width=2)
d.line([30,172,270,172],fill=DM); d.line([150,52,150,292],fill=DM); d.pieslice([30,52,270,292],-60,-20,fill=(20,90,70,255))
for i in range(14): a=rng.random()*6.28; r=rng.random()*110; x,y=150+math.cos(a)*r,172+math.sin(a)*r; d.ellipse([x-4,y-4,x+4,y+4],fill=G if i%4 else RD)
for i in range(7): d.text((296,54+i*34),f"T{i+1:02d}  {rng.integers(100,9900)}m",font=F(19),fill=WH if i else RD)
place("radar",im); im,d=scr("나래호 구조도"); P=[(254,56),(276,110),(296,190),(400,250),(400,272),(296,256),(290,290),(218,290),(212,256),(108,272),(108,250),(212,190),(232,110)]; d.polygon(P,outline=C,fill=(8,40,58,255)); d.line(P+[P[0]],fill=C,width=3)
for x,y,c in((254,120,G),(254,200,G),(330,240,Y),(178,240,G),(254,268,G)): d.ellipse([x-7,y-7,x+7,y+7],fill=c)
d.text((20,50),"선체 100%",font=F(20),fill=G); d.text((20,78),"방열판 전개",font=F(18),fill=WH); d.text((380,60),"우현 점검",font=F(18),fill=Y); place("schem",im); im,d=scr("전력 분배")
for i in range(18): h=40+150*abs(math.sin(i*.55))*rng.uniform(.6,1); d.rectangle([24+i*26,290-h,42+i*26,290],fill=[C,G,Y][(i//6)%3])
d.text((20,46),"반응로 1.21GW",font=F(24),fill=WH); place("power",im); im,d=scr("통신 / 1420MHz")
for k in range(3): d.line([(16+i*2,95+k*70+math.sin(i*.12*(k+1))*22*math.sin(i*.021+k)+rng.normal(0,3)) for i in range(238)],fill=[C,G,(200,140,255)][k],width=2)
place("comms",im); im,d=scr("행성 스캔"); p=planet("mars",220,.7); im.paste(p,(24,66),p); 
for i in range(5): d.text((270,56+i*42),["지름 6,779km","중력 0.38g","대기 CO2 95%","물 얼음 감지","착륙지 양호"][i],font=F(21),fill=G if i>2 else WH)
d.rectangle([60,110,130,170],outline=Y,width=2); place("scan",im); im,d=scr("항해일지")
for i,l in enumerate(["0412  소행성대 통과. 고양이 기분 좋음.","0413  커피 재고 38잔. 위기 상황.","0415  토성 고리에서 1시간 정지. 이유 없음.","0419  이름 없는 별 셋 발견.","0420  이름 붙임. 하나는 \"떡볶이\".","0421  엔진 점검 완료. 다시 출발."]): d.text((18,50+i*41),l,font=F(20),fill=WH if i%2 else C)
place("log",im); im,d=scr("궤도 계획")
for a,b,c in((210,96,DM),(150,66,DM),(80,36,DM)): d.ellipse([254-a,172-b,254+a,172+b],outline=c,width=2)
d.arc([254-210,172-96,254+210,172+96],200,330,fill=Y,width=4); d.ellipse([244,162,264,182],fill=Y); d.ellipse([330,196,344,210],fill=C); d.ellipse([60,130,78,148],fill=RD); d.text((20,276),"Δv 3.61km/s   도착 02:14:09",font=F(20),fill=WH); place("orbit",im)
im,d=scr("화물 현황")
for i in range(6):
    for j in range(4): f=rng.random(); d.rounded_rectangle([20+i*80,50+j*62,90+i*80,102+j*62],6,fill=(18,70,90,255) if f<.55 else (12,28,38,255),outline=C if f<.55 else DM,width=2)
place("cargo",im); im,d=scr("음료 자판기"); 
for i,(n,p) in enumerate([("에스프레소","3 cr"),("우주 라테","5 cr"),("혜성 에이드","6 cr"),("보리차","무료"),("합성 떡볶이","9 cr")]): d.text((24,54+i*48),n,font=F(27),fill=Y if i==4 else WH); d.text((400,54+i*48),p,font=F(25),fill=G)
place("menu",im); im,d=scr("별지도")
for i in range(90): x,y=rng.integers(16,490),rng.integers(44,300); s=rng.random()**4*5+1; d.ellipse([x-s,y-s,x+s,y+s],fill=[WH,C,Y,RD][int(rng.integers(4))])
pts=[(60,240),(140,180),(230,205),(310,120),(430,90)]; d.line(pts,fill=G,width=3); [d.ellipse([x-8,y-8,x+8,y+8],outline=G,width=3) for x,y in pts]; place("stars",im)
# 출발 안내판
im=Image.new('RGBA',(1020,380),(6,8,14,255)); d=ImageDraw.Draw(im); d.rectangle([0,0,1020,62],fill=(200,120,20,255)); d.text((24,10),"출발 안내  DEPARTURES",font=F(36),fill=(20,14,6,255))
for i,(a,b,c,e) in enumerate([("14:20","토성 고리 순환","3","탑승 중"),("14:55","유로파 심해선","7","정시"),("15:10","프록시마 b 급행","1","지연 4년"),("16:00","화성 올림푸스","5","정시"),("??:??","사건의 지평선","0","편도")]): y=78+i*59; d.rectangle([0,y-6,1020,y+48],fill=(14,18,28,255) if i%2 else (8,11,18,255)); d.text((24,y),a,font=F(32),fill=Y); d.text((170,y),b,font=F(32),fill=WH); d.text((610,y),c,font=F(32),fill=C); d.text((730,y),e,font=F(32),fill=G if "정시" in e or "탑승" in e else RD)
place("board",im)
def poster(n,pl,t,sub,bg,sz=300,pos=(100,150),ring=False,tc=WH):
    w,h=300,430; y=np.linspace(0,1,h)[:,None,None]; a=np.array(bg[0])*(1-y)+np.array(bg[1])*y; im=Image.fromarray(np.dstack([np.broadcast_to(a,(h,w,3)),np.full((h,w),255)]).astype('uint8'),'RGBA'); d=ImageDraw.Draw(im)
    for i in range(60): x,yy=rng.integers(0,w),rng.integers(0,h*.7); s=rng.random()*1.6; d.ellipse([x-s,yy-s,x+s,yy+s],fill=(255,255,255,255))
    p=planet(pl,sz,.55,.1); im.paste(p,pos,p)
    if ring:
        rg=Image.new('RGBA',(w*2,h),(0,0,0,0)); q=ImageDraw.Draw(rg)
        for r in range(0,46): c=int(150+70*math.sin(r*.7)); q.ellipse([w-250+r*2,215-62+r*.5,w+250-r*2,215+62-r*.5],outline=(c,int(c*.86),int(c*.65),215),width=2)
        rg=rg.rotate(18,Image.BICUBIC,center=(w,215)); rg=rg.crop([w//2,0,w//2+w,h]); up=rg.copy(); m=np.asarray(up).copy(); cy0=pos[1]+sz//2; cx0=pos[0]+sz//2; yy,xx=np.mgrid[0:h,0:w]; hid=((xx-cx0)**2+(yy-cy0)**2<(sz/2)**2)&(yy<cy0-(xx-cx0)*.32); m[hid,3]=0; im.alpha_composite(Image.fromarray(m,'RGBA'))
    d.rectangle([0,h-112,w,h],fill=tuple(int(v*.35) for v in bg[1])+(255,)); d.text((w/2,h-104),t,font=F(38),fill=tc,anchor="ma"); d.text((w/2,h-48),sub,font=F(19),fill=(210,215,225,255),anchor="ma"); d.rectangle([5,5,w-6,h-6],outline=(235,235,235,255),width=3); place(n,im.resize((248,356),Image.LANCZOS))
poster("p_mars","mars","화성","올림푸스 등반대 모집",((60,18,14),(190,90,50)),360,(-30,90)); poster("p_sat","saturn","토성 고리 투어","한 바퀴에 14시간",((10,12,34),(60,50,90)),190,(55,120),True); poster("p_earth","earth","집","가끔은 돌아가도 좋다",((4,8,24),(20,50,110)),250,(25,60)); poster("p_jup","jupiter","대적점","폭풍 속 1박 2일",((30,14,10),(150,90,60)),420,(-60,60)); poster("p_moon","moon","달 산책","발자국은 100만 년 남는다",((8,8,12),(60,62,72)),260,(20,60)); poster("p_nep","neptune","바람의 행성","시속 2,100km",((4,10,30),(20,60,140)),330,(-90,70))
def lab(n,t,s=34,fg=(235,238,242,255),bg=None,pad=10,al=None):
    b=F(s).getbbox(t); im=Image.new('RGBA',(b[2]+pad*2,s+pad*2),bg or fg[:3]+(0,)); ImageDraw.Draw(im).text((pad,pad-4),t,font=F(s),fill=fg); place(n,im)
K1=(30,33,40,255)
lab("t_narae","나래호  NR-07",92,K1,None,14); lab("t_exit","비상구 EXIT",44,(235,255,240,255),(10,130,70,255)); lab("t_o2","산소 O₂",34,K1); lab("t_hv","주의 고전압",34,K1,(250,190,40,255)); lab("t_air","에어록",44,K1); lab("t_med","구급함 +",36,(255,255,255,255),(200,40,45,255)); lab("t_fire","소화기",34,(255,255,255,255),(200,40,45,255)); lab("t_c1","전력 배선 A-3",28,K1); lab("t_c2","냉각수 순환 B-1",28,K1); lab("t_c3","개인 보관함",28,(220,225,232,255)); lab("t_c4","무중력 주의",30,K1,(250,190,40,255)); lab("t_c5","02",90,(250,140,40,255)); lab("t_cat","고양이 탑승 중",30,K1,(250,230,190,255)); lab("t_cafe","별다방",96,(255,214,150,255)); lab("t_gate","출항 GATE 07",70,(230,255,240,255),(8,110,60,255)); lab("t_lounge","라운지",80,(210,235,255,255)); lab("t_push","누르세요",24,(230,235,240,255))
im=Image.new('RGBA',(508,60)); d=ImageDraw.Draw(im); d.rectangle([0,0,508,60],fill=(26,27,30,255)); [d.polygon([(i*56-30,60),(i*56,0),(i*56+28,0),(i*56-2,60)],fill=(245,185,30,255)) for i in range(11)]; place("hazard",im)
im=Image.new('RGBA',(252,252),(0,0,0,0)); d=ImageDraw.Draw(im); d.ellipse([6,6,246,246],fill=(245,245,245,255)); a=0.59; 
q=np.asarray(im).copy(); yy,xx=np.mgrid[0:252,0:252]; X=(xx-126)/92; Yv=(yy-126)/92; c,s=math.cos(a),math.sin(a); u=X*c+Yv*s; v=-X*s+Yv*c; r=u*u+v*v; red=((v<0)|((u+.5)**2+v*v<.25))&~((u-.5)**2+v*v<.25); m=r<1; q[m]=np.where(red[m][:,None],(205,46,58,255),(0,71,160,255)); im=Image.fromarray(q.astype('uint8'),'RGBA'); place("flag",im)
# 스위치판 / 키패드 / 환기구 / 단자함
def sw(n,w,h,nx,ny,tt):
    im=Image.new('RGBA',(w,h),(34,37,44,255)); d=ImageDraw.Draw(im); d.rounded_rectangle([3,3,w-4,h-4],10,outline=(80,86,98,255),width=2)
    for j in range(ny):
        for i in range(nx):
            x=(i+.5)*w/nx; y=(j+.5)*h/ny+4; k=int(rng.integers(4)); d.text((x,y-h/ny*.42),tt[int(rng.integers(len(tt)))],font=F(12),fill=(190,200,212,255),anchor="mm")
            if k==0: d.ellipse([x-11,y-9,x+11,y+13],fill=(14,15,18,255),outline=(120,126,138,255),width=2); d.line([x,y+2,x+7,y-5],fill=(230,235,240,255),width=3)
            elif k==1: d.rounded_rectangle([x-9,y-10,x+9,y+14],4,fill=(14,15,18,255),outline=(110,116,128,255),width=2); d.rounded_rectangle([x-5,y-7,x+5,y+2],2,fill=(210,214,220,255))
            elif k==2: c=[G,Y,RD,C][int(rng.integers(4))]; d.rounded_rectangle([x-13,y-7,x+13,y+9],3,fill=c); d.rounded_rectangle([x-10,y-4,x+10,y+2],2,fill=tuple(min(255,v+60) for v in c))
            else: c=[G,Y,C][int(rng.integers(3))]; [d.ellipse([x-14+q*10,y-3,x-7+q*10,y+4],fill=c if rng.random()<.7 else (40,46,54,255)) for q in range(3)]
    place(n,im)
T=["PMP","O2","HTR","BUS A","BUS B","RCS","ANT","NAV","LGT","FAN","CO2","AUX","GEN","LOX","H2","DOCK"]; sw("sw_a",508,196,12,4,T); sw("sw_b",380,196,8,4,T); sw("sw_c",252,316,6,7,T)
im=Image.new('RGBA',(124,164),(28,30,36,255)); d=ImageDraw.Draw(im); d.rectangle([10,8,113,38],fill=(10,50,40,255)); d.text((61,23),"0 7 0 7",font=F(20),fill=G,anchor="mm"); [d.rounded_rectangle([12+i*35,46+j*28,40+i*35,70+j*28],4,fill=(70,76,88,255)) or d.text((26+i*35,58+j*28),"123456789*0#"[j*3+i],font=F(16),fill=WH,anchor="mm") for i in range(3) for j in range(4)]; place("keypad",im)
im=Image.new('RGBA',(252,124),(60,64,72,255)); d=ImageDraw.Draw(im); [d.rounded_rectangle([12,12+i*13,239,19+i*13],3,fill=(8,9,11,255)) for i in range(8)]; place("vent",im)
im=Image.new('RGBA',(188,140),(250,250,248,255)); p=planet("earth",120,.7,.35); im.paste(Image.new('RGBA',(172,112),(4,6,14,255)),(8,8)); im.paste(p,(34,4),p); im.paste((250,250,248,255),[0,120,188,140]); ImageDraw.Draw(im).text((94,121),"집에서 4.2광년",font=F(14),fill=K1,anchor="ma"); place("photo",im)
im=Image.new('RGBA',(188,140),(250,250,248,255)); d=ImageDraw.Draw(im); d.rectangle([8,8,179,119],fill=(120,170,200,255)); d.ellipse([54,46,134,130],fill=(236,154,76,255)); d.polygon([(60,66),(62,28),(88,48)],fill=(226,140,70,255)); d.polygon([(128,66),(126,28),(100,48)],fill=(226,140,70,255)); [d.ellipse([x-8,72,x+8,90],fill=(40,70,40,255)) or d.ellipse([x-3,75,x+1,80],fill=(255,255,255,255)) for x in(78,110)]; d.polygon([(90,96),(98,96),(94,101)],fill=(220,110,110,255)); d.rectangle([0,120,188,140],fill=(250,250,248,255)); d.text((94,121),"부선장 나비",font=F(14),fill=K1,anchor="ma"); place("catpic",im)
used=pack(); AT.save(O+"/decals.webp",quality=92,alpha_quality=95,exact=True,method=3); json.dump({"size":Z,"r":R},open("tools/decals.json","w")); print("decals",used)
