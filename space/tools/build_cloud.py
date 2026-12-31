"""구름 노이즈 텍스처. 사용: build_cloud.py assets/tex/cloud.png"""
import sys,numpy as np
from PIL import Image
# 타일되는 구름 노이즈: R=뭉게(반전 월리+펄린 fbm) G=넓은 분포 B=새털 결 A=고주파
N=512; rng=np.random.default_rng(3)
def perlin(f,s,ax=1):
    r=np.random.default_rng(s); fx,fy=f,max(1,f//ax); a=r.random((fy,fx))*2*np.pi; gx,gy=np.cos(a),np.sin(a); y,x=np.mgrid[0:N,0:N]/N; X=x*fx; Y=y*fy; ix,iy=X.astype(int),Y.astype(int); u,v=X-ix,Y-iy; w=lambda t:t*t*t*(t*(t*6-15)+10); g=lambda a,b,du,dv:gx[(iy+b)%fy,(ix+a)%fx]*du+gy[(iy+b)%fy,(ix+a)%fx]*dv
    p=lambda a,b,t:a+(b-a)*t; return p(p(g(0,0,u,v),g(1,0,u-1,v),w(u)),p(g(0,1,u,v-1),g(1,1,u-1,v-1),w(u)),w(v))
def fb(f,o,s,ax=1): return sum(perlin(f*2**i,s+i,ax)*.5**i for i in range(o))
def wor(f,s):
    r=np.random.default_rng(s); P=r.random((f,f,2)); y,x=np.mgrid[0:N,0:N]/N*f; ix,iy=x.astype(int),y.astype(int); d=np.full((N,N),9.)
    for j in(-1,0,1):
        for i in(-1,0,1): c=P[(iy+j)%f,(ix+i)%f]; d=np.minimum(d,np.hypot(ix+i+c[...,0]-x,iy+j+c[...,1]-y))
    return d
n=lambda a:(a-np.percentile(a,.5))/(np.percentile(a,99.5)-np.percentile(a,.5))
w=sum((1-np.clip(wor(f,10+i),0,1))*.5**i for i,f in enumerate((8,16,32,64))); R=n(n(fb(4,6,1))*.55+n(w)*.6); G=n(fb(3,5,20)); B=n(np.abs(fb(3,6,40,1)+.25*fb(24,4,50,8))); A=n(sum((1-np.clip(wor(f,60+i),0,1))*.55**i for i,f in enumerate((24,48,96))))
Image.fromarray((np.clip(np.dstack([R,G,1-B,A]),0,1)*255).astype('uint8'),'RGBA').save(sys.argv[1])
