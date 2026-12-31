"""Solar System Scope(CC BY 4.0) 지도를 셰이더용 A(색+바다)/B(구름,높이,야간광) 텍스처로 묶는다."""
import sys,os,numpy as np
from PIL import Image
D,A=sys.argv[1:3]; W=2048
def L(n,m='RGB',s=(W,W//2)):
    for p in (f'{D}/tex2/8k_{n}.jpg',f'{D}/tex2/2k_{n}.jpg',f'{D}/tex/{n}.jpg'):
        if os.path.exists(p): return np.asarray(Image.open(p).convert(m).resize(s,Image.LANCZOS)).astype(float)/255
    raise SystemExit('missing '+n)
def S(n,a,b,macro=True):
    Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).save(f'{A}/tex/{n}_a.png'); Image.fromarray((np.clip(b,0,1)*255).astype('uint8')).resize((W//2,W//4),Image.LANCZOS).save(f'{A}/tex/{n}_b.png')
    h=np.dstack([a[...,:3],b[...,1]]); Image.fromarray((np.clip(h,0,1)*255).astype('uint8')).resize((512,256),Image.BOX).save(f'{A}/tex/{n}_m.png')
Z=np.zeros((W//2,W)); 
for n in ['mercury','venus_surface','moon','mars','jupiter','saturn','uranus','neptune']:
    c=L(n)
    if n=='mars': c=(c*.72+c.mean(2,keepdims=True)*.28)*[.98,1.02,1.08]
    h=c.mean(2); h=(h-h.mean())/max(h.std()*5,1e-3)+.5; S(n,np.dstack([c,Z]),np.dstack([Z,np.clip(h,0,1),Z]))
c=L('venus_atmosphere'); S('venus',np.dstack([c,Z]),np.dstack([Z,Z+.5,Z]))
c=L('earth_daymap'); n=L('earth_nightmap').max(2); cl=L('earth_clouds','L'); r,g,b=c[...,0],c[...,1],c[...,2]
water=np.clip((b-np.maximum(r,g)*1.02)*9,0,1)*(c.mean(2)<.42); h=np.where(water>.5,.25,.45+.5*c.mean(2))
S('earth',np.dstack([c,water]),np.dstack([np.clip(cl*1.1-.05,0,1),h,np.clip(n-.13,0,1)**.8*1.4]))
Image.fromarray((L('sun')*255).astype('uint8')).resize((1024,512)).save(A+'/tex/sun.png')
Image.fromarray((L('stars_milky_way')*255).astype('uint8')).save(A+'/tex/milkyway.png')
for p in (D+'/tex2/2k_saturn_ring_alpha.png',): Image.open(p).convert('RGBA').resize((2048,8),Image.LANCZOS).save(A+'/tex/saturn_ring.png')
