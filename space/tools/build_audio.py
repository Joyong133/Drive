"""절차적 사운드 합성 (외부 음원 없음). 사용: python3 build_audio.py <출력폴더>"""
import numpy as np, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
SR=32000; OUT=sys.argv[1]; rng=np.random.default_rng(7)
def t(d): return np.arange(int(SR*d))/SR
def noise(n,lo=20,hi=8000,p=0.0):
    f=np.fft.rfftfreq(n,1/SR); s=np.fft.rfft(rng.standard_normal(n))
    s*=((f>lo)&(f<hi))*np.where(f>1,np.maximum(f,1)**(-p),0); x=np.fft.irfft(s,n); return x/np.abs(x).max()
def norm(x,g=.8): return x/np.abs(x).max()*g
def env(d,a,r):
    n=int(SR*d); e=np.ones(n); A=int(a*SR); R=int(r*SR)
    if A: e[:A]=np.linspace(0,1,A)
    if R: e[-R:]*=np.linspace(1,0,R)**2
    return e
def reverb(x,dec=2.5,wet=.35,loop=False):
    n=int(SR*dec); ir=rng.standard_normal((n,2))*np.exp(-np.arange(n)/SR*5/dec)[:,None]
    x=np.stack([x,x],1) if x.ndim==1 else x; N=len(x) if loop else len(x)+n
    if loop:
        k=np.zeros((N,2)); 
        for i in range(0,n,N): k[:min(N,n-i)]+=ir[i:i+N]
        ir=k
    y=np.stack([np.fft.irfft(np.fft.rfft(x[:,c],N)*np.fft.rfft(ir[:,c],N),N) for c in (0,1)],1)
    y=y/np.abs(y).max()*np.abs(x).max(); z=np.zeros((N,2)); z[:len(x)]=x; return z*(1-wet)+y*wet
W={}
# --- 루프: 주파수를 길이에 맞춰 정수배로 맞추면 이음새가 없다
def q(f,d): return round(f*d)/d
d=8; T=t(d)
W['engine_loop']=norm(sum(np.sin(2*np.pi*q(f,d)*T+3*np.sin(2*np.pi*q(.25,d)*T+i))*a for i,(f,a) in enumerate([(42,1),(63,.6),(84,.5),(126,.25),(211,.08)]))+noise(len(T),30,400,.8)*.9)
W['cabin_loop']=norm(noise(len(T),40,900,1)+.15*np.sin(2*np.pi*q(60,d)*T)+.05*np.sin(2*np.pi*q(120,d)*T),.5)
W['cruise_loop']=norm(sum(np.sin(2*np.pi*q(f,d)*T)*(1+.5*np.sin(2*np.pi*q(r,d)*T)) for f,r in [(55,.5),(82.5,.75),(110,.25),(220.5,1),(331,.625)])+noise(len(T),200,3000,.7)*1.4)
W['wind_loop']=norm(noise(len(T),80,1500,.6)*(1+.6*np.sin(2*np.pi*q(.25,d)*T)+.3*np.sin(2*np.pi*q(.625,d)*T)),.6)
W['laser_loop']=norm(np.sign(np.sin(2*np.pi*q(110,d)*T))*.3+np.sin(2*np.pi*q(880,d)*T+4*np.sin(2*np.pi*q(37,d)*T))*.6+noise(len(T),2000,6000)*.3,.4)
W['entry_loop']=norm(noise(len(T),30,2500,.55)*(1+.3*noise(len(T),1,8)))
W['rover_loop']=norm(sum(np.sin(2*np.pi*q(f,d)*T+2*np.sin(2*np.pi*q(8,d)*T))/i for i,f in enumerate([70,140,212,283],1))+.4*noise(len(T),60,600,.5),.6)
# --- 효과음
def sweep(d,f0,f1): x=t(d); return np.sin(2*np.pi*np.cumsum(np.geomspace(f0,f1,len(x)))/SR)
def bell(f,d=1.2): x=t(d); return sum(np.sin(2*np.pi*f*m*x)*np.exp(-x*k)*a for m,k,a in [(1,3,1),(2.01,5,.5),(3.02,8,.25),(5.4,12,.1)])*env(d,.004,.05)
def seq(notes,gap,d=1.0):
    y=np.zeros(int(SR*(gap*len(notes)+d)))
    for i,f in enumerate(notes): b=bell(f,d); s=int(SR*gap*i); y[s:s+len(b)]+=b
    return y
W['click']=norm(bell(1400,.09)*env(.09,.001,.07),.5); W['hover']=norm(bell(2200,.05)*env(.05,.002,.04),.18)
W['confirm']=norm(reverb(seq([659,988],.08,.5),.6,.2),.6); W['error']=norm(np.sign(sweep(.25,200,140))*env(.25,.005,.1),.3)
W['pickup']=norm(reverb(seq([784,1175,1568],.06,.5),.7,.25),.6); W['discover']=norm(reverb(seq([392,523,659,784,1047],.13,1.8),2.5,.35),.8)
W['levelup']=norm(reverb(seq([523,659,784,1047,784,1047,1319],.11,1.8),2,.3),.8)
W['scan']=norm(reverb(sweep(1.1,500,1900)*(.6+.4*np.sin(2*np.pi*14*t(1.1)))*env(1.1,.1,.4),1,.3),.5)
W['alarm']=norm(np.concatenate([np.sin(2*np.pi*f*t(.18))*env(.18,.01,.04) for f in (880,660,880,660)]),.4)
W['footstep']=norm(noise(int(SR*.16),60,2200,.5)*np.exp(-t(.16)*28),.5)
W['jet']=norm(noise(int(SR*.6),200,5000,.3)*env(.6,.03,.4),.4); W['thud']=norm((np.sin(2*np.pi*45*t(.9))+noise(int(SR*.9),30,500,.6))*np.exp(-t(.9)*6),.9)
W['bounce']=norm(bell(300,.2)*env(.2,.001,.15),.4); W['meow']=norm(np.sin(2*np.pi*np.cumsum(600+350*np.sin(np.pi*t(.5)/.5))/SR)*env(.5,.08,.2)*(1+.3*np.sin(2*np.pi*30*t(.5))),.4)
x=t(3.2); W['jump_charge']=norm(sweep(3.2,45,900)*np.linspace(.1,1,len(x))**2+noise(len(x),100,3000,.4)*np.linspace(0,1,len(x))**3,.8)
x=t(3); W['jump_boom']=norm(reverb((np.sin(2*np.pi*np.cumsum(120*np.exp(-x*2)+28)/SR)+noise(len(x),30,4000,.7))*np.exp(-x*2.2),3,.4),.95)
W['explode']=norm(reverb(noise(int(SR*1.2),30,3000,.7)*np.exp(-t(1.2)*4),2,.35),.9)
W['creature']=norm(reverb(np.sin(2*np.pi*np.cumsum(300+120*np.sin(2*np.pi*2.2*t(1.6))+80*np.sin(2*np.pi*7*t(1.6)))/SR)*env(1.6,.3,.7),2.5,.5),.5)
# --- 앰비언트 음악 4곡 (64초 루프)
def hz(m): return 440*2**((m-69)/12)
def music(chords,arp,seed,bright):
    r=np.random.default_rng(seed); D=64; T=t(D); L=np.zeros((len(T),2)); seg=D/len(chords)
    for i,c in enumerate(chords):
        dd=seg*1.6; x=t(dd); e=np.sin(np.pi*x/dd)**1.3
        for j,m in enumerate(c):
            for det in (-.12,0,.11):
                f=hz(m+det); ph=r.random()*6.28
                s=(np.sin(2*np.pi*f*x+ph)+bright*np.sin(4*np.pi*f*x+ph)*.4+bright*.15*np.sin(6*np.pi*f*x))*e*(1+.25*np.sin(2*np.pi*.13*(j+1)*x))
                pan=.5+.35*np.sin(j*2.1+det*20); idx=(np.arange(len(x))+int(SR*(i*seg-.3*seg)))%len(T)
                L[idx,0]+=s*(1-pan)*.3; L[idx,1]+=s*pan*.3
    for k in range(int(D/arp)):
        if r.random()<.55:
            c=chords[int(k*arp//seg)%len(chords)]; f=hz(r.choice(c[1:])+r.choice([12,24])); b=bell(f,2.5)*r.uniform(.15,.4)
            p=r.random(); idx=(np.arange(len(b))+int(SR*k*arp))%len(T); L[idx,0]+=b*(1-p); L[idx,1]+=b*p
    return norm(reverb(L,6,.5,True),.75)
M={'music_0':([[33,45,52,59,64],[29,41,48,57,64],[36,48,55,59,64],[31,43,50,57,62]],1.0,1,.5),'music_1':([[38,50,57,60,65],[34,46,53,57,62],[41,48,55,60,67],[36,43,52,58,64]],2.0,2,.3),
 'music_2':([[28,40,47,54,59],[33,40,49,56,61],[31,43,50,54,59],[35,42,47,54,62]],.5,3,.7),'music_3':([[30,42,49,52,57],[26,38,45,54,61],[33,45,52,56,61],[28,40,47,56,59]],4.0,4,.2)}
def save(n,x):
    x=np.stack([x,x],1) if x.ndim==1 and n.startswith('music') else x; ch=1 if x.ndim==1 else 2
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac',str(ch),'-i','-','-c:a','libvorbis','-q:a','3',f'{OUT}/{n}.ogg'],input=(np.clip(x,-1,1)*32767).astype('<i2').tobytes(),check=True)
sel=sys.argv[2:]
for n,a in M.items():
    if not sel or n in sel: W[n]=music(*a)
# --- 채취 (앞 소리들의 난수 순서를 바꾸지 않도록 맨 뒤에 둔다)
rng=np.random.default_rng(21)
def grains(d,n,lo,hi,tau,amp=lambda u:1.): # 부스럭거림: 짧은 알갱이 소리의 무리
    x=np.zeros(int(SR*d)+4000)
    for i in range(n): u=rng.random(); k=int(u*d*SR); m=int(SR*tau*rng.uniform(.5,1.6)*4); g=noise(m,lo*rng.uniform(.8,1.2),hi*rng.uniform(.8,1.1))*np.exp(-np.arange(m)/(m/5)); e=min(len(x),k+m); x[k:e]+=g[:e-k]*amp(u)*rng.uniform(.3,1)
    return x[:int(SR*d)]
def at(x,y,s): k=int(s*SR); e=min(len(x),k+len(y)); x[k:e]+=y[:e-k]; return x
def snap(f,d=.05): T=t(d); return (np.sin(2*np.pi*f*T*(1-.8*T/d*.3))*.6+noise(len(T),f,f*5)*.9)*np.exp(-T*110)
W['pluck']=norm(at(at(grains(.32,26,1800,9000,.006,lambda u:(1-u)**2)*.45,snap(900),.015),snap(1500,.03)*.5,.045)*env(.32,.001,.12),.7)
W['scoop']=norm(grains(.55,130,900,7000,.005,lambda u:np.sin(np.pi*u)**.7)+noise(int(SR*.55),200,1200,.6)*.25*env(.55,.12,.3),.6)
T=t(.6); w=np.zeros(len(T)); [at(w,np.sin(2*np.pi*np.cumsum(f*(1+2.2*np.linspace(0,1,int(SR*.07))**2))/SR)*np.exp(-np.linspace(0,5,int(SR*.07)))*a,k) for f,k,a in [(420,.06,.8),(560,.14,.6),(380,.22,.9),(720,.31,.5),(500,.37,.5)]]; W['splash']=norm(w+noise(len(T),700,5000,.4)*.5*env(.6,.02,.5)**2,.65)
c=np.zeros(int(SR*.75)); [at(c,grains(.12,30,700,6500,.004,lambda u:1-u)*a+np.pad(snap(520,.04)*a,(0,int(SR*.12)-int(SR*.04))),k) for k,a in [(.0,1),(.22,.75),(.43,.6)]]; W['eat']=norm(c*env(.75,.001,.1),.7)
W['bag']=norm(noise(int(SR*.32),500,5000,.5)*np.sin(np.pi*np.linspace(0,1,int(SR*.32))**.6)**2+at(np.zeros(int(SR*.32)),snap(260,.08)*.8,.2),.5)
T=t(1.5); cr=np.sin(2*np.pi*np.cumsum(95+60*T+30*np.sin(T*19))/SR); cr=np.sign(cr)*np.abs(cr)**.3*noise(len(T),150,2600,.3)*(.3+.7*(np.sin(T*47)>.2))*env(1.5,.3,.3); [at(cr,snap(f,.09)*a,k) for f,k,a in [(320,.10,.7),(260,.48,.9),(400,.80,.8),(210,1.08,1.6),(330,1.18,1.0)]]; W['creak']=norm(reverb(cr,.8,.2),.75)
T=t(1.6); W['treefall']=norm(reverb((np.sin(2*np.pi*np.cumsum(70*np.exp(-T*3)+34)/SR)*np.exp(-T*5)*1.2+noise(len(T),40,500,.8)*np.exp(-T*7)+grains(1.6,220,900,8000,.007,lambda u:np.exp(-u*3.2))*.5)*env(1.6,.003,.3),1.2,.25),.85)
T=t(.9); W['munch']=norm(sum(np.pad(grains(.10,18,300,2600,.006),(int(k*SR),len(T)-int(k*SR)-int(SR*.10))) for k in(.02,.24,.45,.68))+np.sin(2*np.pi*(150+25*np.sin(T*13))*T)*.12*env(.9,.2,.3),.55)
if sel: W={k:W[k] for k in sel}
with ThreadPoolExecutor(4) as ex: list(ex.map(lambda k:save(k,W[k]),W))
