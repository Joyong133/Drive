"""Every sound in the game is synthesised here. python3 audio.py [sfx|music] [names]"""
import sys, os, zlib, numpy as np, soundfile as sf
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
SR = 44100; OUT = '../game/assets/audio'; pi = np.pi; rng = np.random.default_rng(5)
T = lambda d: np.arange(int(d*SR))/SR
noise = lambda d: rng.standard_normal(int(d*SR))
def filt(x, f, kind='low', o=2): return sosfilt(butter(o, np.clip(np.array(f)/(SR/2), 1e-4, .99), kind, output='sos'), x)
def env(n, a=.005, d=.3, c=4): t = np.arange(n)/SR; return np.minimum(1, t/max(a, 1e-4))*np.exp(-np.maximum(0, t-a)/d*c/4*1.0)
def sweep(f0, f1, d, c=3): t = T(d); f = f1+(f0-f1)*np.exp(-c*t/d*2); return np.sin(2*pi*np.cumsum(f)/SR)
def mix(*xs): n = max(len(x) for x in xs); o = np.zeros(n); [o.__setitem__(slice(0, len(x)), o[:len(x)]+x) for x in xs]; return o
def at(x, t): return np.r_[np.zeros(int(t*SR)), x]
def norm(x, p=.9): return x/(np.abs(x).max()+1e-9)*p
def metal(f, d, parts=((1, 1), (2.76, .6), (5.4, .4), (8.93, .25), (13.3, .15)), dec=.5, det=.003):
    t = T(d); return sum(a*np.sin(2*pi*f*r*(1+rng.uniform(-det, det))*t+rng.uniform(0, 6))*np.exp(-t/dec*(1+r*.25)) for r, a in parts)
def ir(d=1.6, dark=4500, seed=1):
    r = np.random.default_rng(seed); n = int(d*SR); x = r.standard_normal((2, n))*np.exp(-np.arange(n)/SR*6.5/d); x = np.stack([filt(c, dark) for c in x]); x[:, :int(.012*SR)] *= .3; return x/np.sqrt((x**2).sum(1, keepdims=True))
def reverb(x, wet=.25, d=1.6, dark=4500):
    x = np.atleast_2d(x); x = np.repeat(x, 2, 0) if len(x) == 1 else x; r = ir(d, dark); w = np.stack([fftconvolve(x[i], r[i]) for i in (0, 1)]); o = w*wet; o[:, :x.shape[1]] += x*(1-wet*.5); return o
def fade(x, a=.002, b=.02): n = x.shape[-1]; e = np.ones(n); k = int(a*SR); m = int(b*SR); e[:k] = np.linspace(0, 1, k); e[-m:] *= np.linspace(1, 0, m); return x*e
def trim(x, th=.0008): i = np.where(np.abs(np.atleast_2d(x)).max(0) > th)[0]; return x[..., :min(x.shape[-1], i[-1]+800)] if len(i) else x
S = {}
def ogg(p, x):
    x = np.asarray(x, np.float32); f = sf.SoundFile(p, 'w', SR, 1 if x.ndim == 1 else x.shape[1], format='OGG', subtype='VORBIS'); [f.write(x[i:i+4096]) for i in range(0, len(x), 4096)]; f.close()
def sfx(*names):
    def d(f): [S.__setitem__(n, (f, i)) for i, n in enumerate(names)]; return f
    return d
def whoosh(d, f0, f1, q=.5): x = noise(d); t = np.linspace(0, 1, len(x)); o = np.zeros(len(x)); n = 14; seg = len(x)//n+1; e = np.sin(pi*t**.7)**2.2; k = [filt(x, [max(60, f*(1-q)), f*(1+q)], 'band', 1) for f in np.linspace(f0, f1, n)]; p = t*(n-1); i = p.astype(int).clip(0, n-2); w = p-i; K = np.stack(k); idx = np.arange(len(x)); return (K[i, idx]*(1-w)+K[i+1, idx]*w)*e
@sfx('swing1', 'swing2', 'swing3')
def _(i): return whoosh((.24, .27, .22)[i], (900, 700, 1200)[i], (3200, 2500, 4200)[i])+.12*whoosh(.24, 4000, 7000)[:int(.22*SR)].sum()*0
@sfx('hit_flesh1', 'hit_flesh2')
def _(i): n = noise(.16); return norm(mix(filt(n, 1400+400*i)*env(len(n), .001, .035), sweep(190-30*i, 55, .2)*env(int(.2*SR), .001, .06)*1.6, filt(noise(.05), [2500, 7000], 'band')*env(int(.05*SR), .001, .012)*.8, at(filt(noise(.12), 900)*env(int(.12*SR), .01, .04)*.5, .02)))
@sfx('hit_hard1', 'hit_hard2')
def _(i): return norm(mix(metal(820+160*i, .5, dec=.10)*.55, sweep(260, 70, .15)*env(int(.15*SR), .001, .04), filt(noise(.06), 2500, 'high')*env(int(.06*SR), .001, .012)*.8))
@sfx('hit_crystal')
def _(i): return norm(mix(*[at(metal(1900*r, .5, ((1, 1), (2.3, .5), (4.1, .25)), .09)*a, dt) for r, a, dt in ((1, 1, 0), (1.31, .6, .018), (1.73, .5, .035), (2.2, .4, .06))], filt(noise(.08), 4000, 'high')*env(int(.08*SR), .001, .02), sweep(300, 90, .1)*env(int(.1*SR), .001, .03)*.7))
@sfx('crit')
def _(i): return reverb(norm(mix(S['hit_flesh1'][0](0)*.8, metal(1240, .9, dec=.22)*.35, sweep(420, 40, .35)*env(int(.35*SR), .001, .10)*1.2)), .18, .8)
@sfx('parry', 'perfect')
def _(i): b = mix(metal(1480, 1.3, dec=.30)*.6, metal(2230, 1.2, dec=.22)*.45, filt(noise(.05), 3000, 'high')*env(int(.05*SR), .001, .010)); b = b if i == 0 else mix(b, at(metal(2960, 1.8, ((1, 1), (2, .5), (3, .25)), .6)*.5, .03), sweep(120, 45, .5)*env(int(.5*SR), .002, .14)*.9); return reverb(norm(b), .25 if i == 0 else .4, 1.0+i*.6, 7000)
@sfx('block')
def _(i): return norm(mix(metal(410, .6, ((1, 1), (1.7, .6), (2.9, .4)), .12)*.6, sweep(170, 60, .25)*env(int(.25*SR), .001, .07), filt(noise(.2), [300, 2500], 'band')*env(int(.2*SR), .002, .05)*.7))
@sfx('hurt')
def _(i): return norm(mix(sweep(130, 38, .4)*env(int(.4*SR), .001, .12)*1.5, filt(noise(.3), 700)*env(int(.3*SR), .002, .08), filt(noise(.06), [1200, 5000], 'band')*env(int(.06*SR), .001, .02)*.6))
@sfx('dash')
def _(i): return whoosh(.38, 500, 2600, .7)
def step(f, d, k, th=.4): return norm(mix(filt(noise(d), f, 'band' if isinstance(f, list) else 'low')*env(int(d*SR), .002, k), sweep(110, 50, .09)*env(int(.09*SR), .001, .025)*th), .7)
@sfx('step_stone1', 'step_stone2', 'step_grass1', 'step_grass2', 'step_snow1', 'step_snow2', 'step_sand1', 'step_sand2', 'step_metal1', 'step_metal2')
def _(i):
    k, j = divmod(i, 2); r = 1+.12*j
    if k == 0: return step([500*r, 3500*r], .12, .022)
    if k == 1: return norm(filt(noise(.22), [1500*r, 7000], 'band')*np.abs(filt(noise(.22), 60))**.6*env(int(.22*SR), .015, .07), .6)
    if k == 2: x = noise(.26); g = (rng.random(len(x)) < .02).astype(float); return norm(mix(filt(fftconvolve(g, np.exp(-np.arange(300)/40))[:len(x)]*x, [900*r, 6000], 'band')*env(len(x), .02, .10), step(500, .1, .03)*.5), .7)
    if k == 3: return norm(filt(noise(.2), [900*r, 5000], 'band')*env(int(.2*SR), .02, .05), .5)
    return norm(mix(metal(330*r, .3, ((1, 1), (2.4, .5), (3.8, .4)), .05)*.5, step([400, 3000], .1, .02)))
@sfx('charge')
def _(i): d = 1.2; t = T(d); f = 180*2**(t/d*1.6); p = np.cumsum(f)/SR; return norm(fade((np.sin(2*pi*p)+.5*np.sin(4*pi*p*1.003)+.3*np.sin(6*pi*p))*(t/d)**1.4*(.8+.2*np.sin(2*pi*22*t))+whoosh(d, 400, 5000)*.35, .01, .08), .6)
@sfx('ready')
def _(i): return reverb(norm(mix(metal(1320, .9, ((1, 1), (2, .5), (3, .3)), .25), at(metal(1980, .9, ((1, 1), (2, .4)), .25)*.8, .05))), .3, 1.0, 8000)
@sfx('art1', 'art2', 'art3', 'art4')
def _(i): return reverb(norm(mix(whoosh(.55, (700, 500, 1200, 350)[i], (6000, 3500, 8000, 2500)[i], .6)*1.3, sweep((600, 380, 1100, 260)[i], 60, .5)*env(int(.5*SR), .004, .14), metal((1500, 990, 2200, 660)[i], .8, dec=.2)*.35)), .25, 1.2)
@sfx('shot', 'shot_ink', 'shot_fire', 'shot_ice', 'shot_star')
def _(i):
    if i == 0: return norm(mix(sweep(900, 260, .3)*env(int(.3*SR), .003, .08), whoosh(.3, 900, 2500)*.7))
    if i == 1: return norm(mix(*[at(sweep(240*r, 90, .16)*env(int(.16*SR), .004, .04), d) for r, d in ((1, 0), (1.4, .05), (.8, .09))], filt(noise(.3), 900)*env(int(.3*SR), .01, .07)))
    if i == 2: x = noise(.6); return norm(filt(x, 1100)*env(len(x), .02, .16)*(1+.5*filt(noise(.6), 30)*8)+whoosh(.6, 300, 1400)*.6)
    if i == 3: return norm(mix(metal(2400, .5, dec=.12)*.5, whoosh(.35, 3000, 7000)*.8))
    return reverb(norm(mix(*[at(metal(1500*r, .5, ((1, 1), (2, .4)), .14), d) for r, d in ((1, 0), (1.25, .05), (1.5, .10))])), .35, 1.0, 9000)
@sfx('impact')
def _(i): return norm(mix(filt(noise(.3), 1600)*env(int(.3*SR), .001, .06), sweep(220, 50, .3)*env(int(.3*SR), .001, .08)*1.2))
@sfx('explode', 'quake')
def _(i): d = 1.4+.5*i; return reverb(norm(mix(filt(noise(d), 900-450*i)*env(int(d*SR), .003, .26+.1*i), sweep(120-20*i, 28, d)*env(int(d*SR), .003, .3)*1.6, filt(noise(.09), [900, 6000], 'band')*env(int(.09*SR), .001, .02)*.6*(1-i*.6))), .22, 1.8, 2500)
@sfx('thunder')
def _(i): d = 2.2; t = T(d); return reverb(norm(mix(filt(noise(.12), 1800, 'high')*env(int(.12*SR), .001, .03)*1.3, filt(noise(d), 420)*np.exp(-t*1.9)*(1+.8*np.abs(filt(noise(d), 9))*9))), .3, 2.5, 2500)
@sfx('spawn')
def _(i): d = 1.1; t = T(d); return reverb(norm(mix((np.sin(2*pi*np.cumsum(70+130*(t/d)**2)/SR)+.6*np.sin(2*pi*np.cumsum(105+190*(t/d)**2)/SR))*np.sin(pi*t/d)**1.5, whoosh(d, 200, 1500)*.6)), .35, 1.6, 2600)
@sfx('die')
def _(i): d = 1.5; t = T(d); x = noise(d); g = (rng.random(len(x)) < .004*np.exp(-t)).astype(float); cr = fftconvolve(g, np.exp(-np.arange(500)/70)*rng.standard_normal(500))[:len(x)]; return reverb(norm(mix(whoosh(d, 1600, 300)*.8, cr*1.2, (np.sin(2*pi*np.cumsum(330*np.exp(-t*1.3))/SR))*np.exp(-t*3)*.4)), .35, 1.8, 5000)
def voice(f0, f1, d, form, rough=.3, br=.2, wob=6, seed=1, sub=.0):
    r = np.random.default_rng(seed); t = T(d); u = t/d; f = np.interp(u, np.linspace(0, 1, len(f0)), f0)*(1+.02*np.sin(2*pi*wob*t))*(1+rough*.10*filt(r.standard_normal(len(t)), 40)*8); p = np.cumsum(f)/SR; src = (2*(p % 1)-1)*(1+rough*np.sign(np.sin(2*pi*p*.5))*.6)+sub*np.sin(pi*p)+br*r.standard_normal(len(t)); o = sum(filt(src, [a*.82, a*1.2], 'band', 1)*g for a, g in form); e = np.interp(u, np.linspace(0, 1, len(f1)), f1); return norm(np.tanh(o*e*2.2/np.abs(o).max()))
VO = dict(beast=dict(f=(140, 190, 95), form=((450, 1), (1100, .6), (2600, .25)), rough=.7), insect=dict(f=(420, 760, 380), form=((1800, 1), (3600, .8), (6200, .5)), rough=1.0, wob=38), ghost=dict(f=(300, 380, 250), form=((520, 1), (900, .5), (2400, .2)), rough=.05, br=.9, wob=5), golem=dict(f=(62, 80, 46), form=((180, 1), (420, .7), (900, .3)), rough=.9, sub=1), knight=dict(f=(105, 130, 88), form=((380, 1), (850, .6), (2300, .3)), rough=.35, br=.5), human=dict(f=(150, 200, 120), form=((620, 1), (1150, .7), (2500, .3)), rough=.5, br=.4), bird=dict(f=(900, 1700, 700), form=((1500, 1), (3000, .9), (5200, .4)), rough=.5, wob=24), small=dict(f=(520, 760, 460), form=((900, 1), (2100, .7), (4000, .3)), rough=.2, wob=11), dragon=dict(f=(72, 120, 48), form=((260, 1), (700, .8), (1800, .4)), rough=1.0, sub=.8, br=.5), boss=dict(f=(58, 92, 40), form=((220, 1), (560, .8), (1300, .35)), rough=.8, sub=1, br=.4), machine=dict(f=(95, 95, 80), form=((700, 1), (1900, .8), (3300, .6)), rough=1.0, wob=30), star=dict(f=(440, 660, 440), form=((880, 1), (1760, .7), (3520, .4)), rough=.0, br=.25, wob=6))
for v in VO: S['v_'+v+'_roar'] = (None, v, 'roar'); S['v_'+v+'_hurt'] = (None, v, 'hurt')
def mkvoice(v, k):
    c = dict(VO[v]); f = c.pop('f'); form = c.pop('form'); sd = zlib.crc32(v.encode()) % 999; big = v in ('dragon', 'boss', 'golem')
    if k == 'roar': return reverb(voice(f, (0, 1, .9, .7, 0), 1.9 if big else 1.0, form, seed=sd, **c), .3 if big else .15, 2.2 if big else 1.0, 3500)
    return voice((f[1]*1.15, f[2]), (0, 1, .4, 0), .5 if big else .3, form, seed=sd+1, **c)
@sfx('pickup', 'coin', 'ember')
def _(i): b = (880, 1568, 587)[i]; return reverb(norm(mix(metal(b, .5, ((1, 1), (2, .5), (3, .2)), .12), at(metal(b*1.5, .6, ((1, 1), (2, .4)), .16), .06))), .2, .8, 9000)
@sfx('levelup')
def _(i): return reverb(norm(mix(*[at(metal(f, 1.6, ((1, 1), (2, .5), (3, .3), (4.2, .1)), .5), .09*k) for k, f in enumerate((523, 659, 784, 1047, 1319))])), .4, 2.4, 7000)
@sfx('ui_hover', 'ui_click', 'ui_back')
def _(i): return norm(mix(metal((1400, 1050, 700)[i], .18, ((1, 1), (2, .3)), (.02, .05, .05)[i]), filt(noise(.02), 3000)*env(int(.02*SR), .001, .004)*.5), (.35, .7, .6)[i])
@sfx('chest')
def _(i): t = T(.7); cr = filt(np.sign(np.sin(2*pi*np.cumsum(28+50*t)/SR))*noise(.7)*.4+np.sin(2*pi*np.cumsum(28+50*t)/SR), [300, 2200], 'band')*np.sin(pi*t/.7); return reverb(norm(mix(cr*.9, at(sum(at(metal(f, 1.4, ((1, 1), (2, .4)), .4), .07*k)[:int(1.8*SR)] if False else mix(at(metal(f, 1.4, ((1, 1), (2, .4)), .4), .07*k), np.zeros(int(1.9*SR))) for k, f in enumerate((784, 988, 1175, 1568)))*.5, .5))), .35, 2, 7000)
@sfx('urn')
def _(i): return norm(mix(*[at(metal(rng.uniform(900, 3200), .2, ((1, 1), (1.7, .7), (2.9, .4)), .03)*rng.uniform(.3, 1), rng.uniform(0, .16)) for _ in range(16)], filt(noise(.18), [800, 6000], 'band')*env(int(.18*SR), .001, .04)*1.2))
@sfx('ignite', 'grand_ignite')
def _(i): d = 1.0+2.2*i; t = T(d); fl = whoosh(d, 200, 1500 if i == 0 else 2600, .8)*1.2; ch = sum(np.sin(2*pi*f*t+rng.uniform(0, 6))*a for f, a in ((262, .5), (392, .5), (523, .4), (659, .4), (784, .3), (1047, .25)))*np.minimum(1, t/(.1+.7*i))*np.exp(-t/(d*.35)); return reverb(norm(mix(fl, ch*(.25+.45*i), sweep(90, 35, .8)*env(int(.8*SR), .003, .2)*(.6+.8*i))), .3+.15*i, 1.5+2*i, 6000)
@sfx('crystal_break')
def _(i): return reverb(norm(mix(S['explode'][0](0)[0][:int(.8*SR)]*.6, *[at(metal(rng.uniform(1200, 4800), .6, ((1, 1), (2.3, .5)), .10)*rng.uniform(.3, 1), rng.uniform(0, .35)) for _ in range(22)])), .35, 1.8, 8000)
@sfx('gate_open', 'gate_close')
def _(i): d = 1.6; t = T(d); r = filt(noise(d), 240)*(1+np.sin(2*pi*13*t))*np.sin(pi*t/d)**.6; return reverb(norm(mix(r, at(sweep(100, 32, .5)*env(int(.5*SR), .001, .14)*1.4, 1.2 if i == 0 else .9), whoosh(d, *((300, 2000) if i == 0 else (2000, 300)))*.4)), .35, 2.2, 2500)
@sfx('heal')
def _(i): return reverb(norm(mix(*[at(metal(f, 1.1, ((1, 1), (2, .35)), .35)*.8, .07*k) for k, f in enumerate((587, 740, 880, 1175))], whoosh(.9, 600, 3000)*.3)), .4, 1.8, 7000)
@sfx('heart')
def _(i): return norm(mix(sweep(75, 40, .2)*env(int(.2*SR), .005, .06), at(sweep(65, 36, .22)*env(int(.22*SR), .005, .07)*.8, .24)), .8)
@sfx('bell')
def _(i): return reverb(norm(metal(196, 5, ((.5, .6), (1, 1), (1.19, .7), (1.5, .5), (2, .6), (2.74, .35), (4.1, .2)), 1.8, .001)), .4, 3.5, 4500)
@sfx('lift')
def _(i): d = 3.2; t = T(d); return reverb(norm(mix(filt(noise(d), 160)*np.sin(pi*t/d)*1.0, np.sin(2*pi*np.cumsum(55+40*t/d)/SR)*np.sin(pi*t/d)*.7, whoosh(d, 200, 1300)*.35)), .3, 2.5, 2500)
@sfx('anvil', 'buy', 'deny')
def _(i):
    if i == 0: return reverb(norm(mix(metal(1180, 1.4, dec=.35), filt(noise(.04), 2500, 'high')*env(int(.04*SR), .001, .008), sweep(200, 80, .1)*env(int(.1*SR), .001, .03))), .25, 1.4, 8000)
    if i == 1: return norm(mix(*[at(metal(f, .35, ((1, 1), (2.4, .5)), .07), d) for f, d in ((2100, 0), (2600, .05), (2350, .11), (3000, .16))]))
    return norm(mix(metal(220, .25, ((1, 1), (2, .5)), .07), at(metal(185, .3, ((1, 1), (2, .5)), .08), .11)), .6)
@sfx('warn')
def _(i): return norm(fade(mix(metal(740, .28, ((1, 1), (2, .3)), .10), at(metal(988, .25, ((1, 1), (2, .3)), .09), .07))), .55)
@sfx('stagger')
def _(i): return reverb(norm(mix(sweep(700, 90, .5)*env(int(.5*SR), .002, .16), metal(523, .8, ((1, 1), (1.5, .8), (2.02, .5)), .25)*.7, filt(noise(.2), 2000)*env(int(.2*SR), .001, .05)*.6)), .3, 1.4, 6000)
# ================================================================== music
def kstr(f, d, br=.5, dec=.996):   # plucked string
    n = int(SR/f); x = np.zeros(int(d*SR)); b = rng.uniform(-1, 1, n); b = lfilter([br], [1, -(1-br)], b); x[:n] = b-b.mean(); a = np.zeros(n+2); a[0] = 1; a[n] = -dec*.5; a[n+1] = -dec*.5; return lfilter([1], a, x)*np.minimum(1, (len(x)-np.arange(len(x)))/(.05*SR))
def pad(f, d, bright=900, a=.8, det=.004, wave='saw'):
    t = T(d+1.2); o = 0
    for k in (-1, 0, 1): p = (f*(1+det*k)*t+rng.random()) % 1; o = o+(2*p-1 if wave == 'saw' else np.sin(2*pi*p)+.3*np.sin(4*pi*p))
    e = np.minimum(1, t/a)*np.clip((d+1.2-t)/1.2, 0, 1); return filt(o, bright+f)*e*.33
def bell(f, d=2.2, b=1.6): t = T(d); return np.sin(2*pi*f*t+b*np.exp(-t*4)*np.sin(2*pi*f*3.01*t))*np.exp(-t*2.2)+.25*np.sin(2*pi*f*2*t)*np.exp(-t*4)
def flute(f, d): t = T(d+.15); v = 1+.006*np.sin(2*pi*5.2*t)*np.clip(t*2-.3, 0, 1); p = np.cumsum(f*v)/SR; e = np.minimum(1, t/.07)*np.clip((d+.15-t)/.15, 0, 1); return (np.sin(2*pi*p)+.35*np.sin(4*pi*p)+.12*np.sin(6*pi*p)+.06*filt(rng.standard_normal(len(t)), [f, f*3], 'band'))*e
def choir(f, d): t = T(d+.8); o = sum(2*((f*(1+.005*k+.003*np.sin(2*pi*(4.6+.3*k)*t+k))*t+rng.random()) % 1)-1 for k in (-1, 0, 1)); e = np.minimum(1, t/.6)*np.clip((d+.8-t)/.8, 0, 1); return (filt(o, [500, 800], 'band', 1)+.6*filt(o, [950, 1250], 'band', 1)+.2*filt(o, [2500, 2900], 'band', 1))*e*.7
def strs(f, d): t = T(d); o = sum(2*((f*(1+.004*k)*t+rng.random()) % 1)-1 for k in (-1, 0, 1)); return filt(o, 1800+f)*np.minimum(1, t/.012)*np.exp(-t/d*3.2)*.35
def taiko(v=1): return (sweep(130, 48, .6, 5)*env(int(.6*SR), .001, .16)*1.4+np.r_[filt(noise(.08), 1400)*env(int(.08*SR), .001, .02), np.zeros(int(.6*SR)-int(.08*SR))]*.7)*v
def tick(f=6000, d=.05): return filt(noise(d), f, 'high')*env(int(d*SR), .001, d*.25)*.5
def brass(f, d): t = T(d+.1); p = f*t; o = sum(np.sin(2*pi*k*p)*np.exp(-k*.35)*(1-np.exp(-t*(14/k))) for k in range(1, 9)); return o*np.minimum(1, t/.05)*np.clip((d+.1-t)/.12, 0, 1)*.6
SC = dict(maj=(0, 2, 4, 5, 7, 9, 11), min=(0, 2, 3, 5, 7, 8, 10), dor=(0, 2, 3, 5, 7, 9, 10), phr=(0, 1, 3, 5, 7, 8, 10), lyd=(0, 2, 4, 6, 7, 9, 11), hmin=(0, 2, 3, 5, 7, 8, 11), hij=(0, 1, 4, 5, 7, 8, 10))
M = {  # root midi, mode, bpm, chords (scale degrees), lead, arp, bass, pad brightness, combat flavour
 'hub': (57, 'maj', 72, (0, 5, 3, 4, 0, 2, 3, 4), 'flute', 'harp', 700, None), 'title': (50, 'dor', 60, (0, 3, 6, 3, 0, 5, 3, 4), 'choir', 'bell', 600, None),
 'b1': (55, 'lyd', 84, (0, 1, 5, 1, 0, 4, 1, 4), 'flute', 'harp', 800, 'strings'), 'b2': (50, 'min', 70, (0, 5, 0, 3, 0, 6, 5, 4), 'bell', 'bell', 450, 'drums'), 'b3': (52, 'dor', 66, (0, 3, 1, 4, 0, 6, 3, 4), 'choir', 'harp', 420, 'strings'), 'b4': (57, 'dor', 92, (0, 6, 3, 4, 0, 2, 6, 0), 'flute', 'harp', 900, 'strings'), 'b5': (54, 'min', 96, (0, 2, 5, 6, 0, 3, 5, 4), 'pluck', 'bell', 650, 'synco'),
 'b6': (59, 'min', 68, (0, 5, 2, 6, 3, 0, 5, 4), 'bell', 'harp', 600, 'choir'), 'b7': (48, 'phr', 88, (0, 1, 0, 6, 0, 1, 5, 4), 'brass', 'str', 520, 'drums'), 'b8': (53, 'hij', 90, (0, 1, 0, 5, 3, 0, 1, 0), 'pluck', 'harp', 650, 'synco'), 'b9': (50, 'hmin', 108, (0, 3, 4, 0, 5, 3, 4, 4), 'waltz', 'str', 550, 'waltz'), 'b10': (49, 'lyd', 62, (0, 4, 1, 5, 0, 2, 1, 4), 'choir', 'bell', 700, 'choir'),
 'boss1': (48, 'min', 132, (0, 5, 3, 4, 0, 6, 5, 4), 'brass', 'str', 700, 'full'), 'boss2': (50, 'phr', 140, (0, 1, 5, 4, 0, 6, 1, 4), 'choir', 'str', 700, 'full'), 'boss3': (45, 'hmin', 126, (0, 5, 3, 4, 2, 5, 3, 4), 'choir', 'str', 800, 'full'), 'credits': (57, 'maj', 66, (0, 4, 5, 3, 0, 4, 3, 4), 'flute', 'harp', 800, None)}
hz = lambda m: 440*2**((m-69)/12)
def song(name):
    global rng; rng = np.random.default_rng(zlib.crc32(name.encode())); root, mode, bpm, ch, lead, arp, br, comb = M[name]; sc = SC[mode]; bt = 60/bpm; B = 3 if lead == 'waltz' else 4; bars = 24 if bpm > 80 else 16
    if name.startswith('boss'): bars = 32
    if name == 'title': bars = 12
    L_ = int(bars*B*bt*SR); tail = int(4*SR); bus = np.zeros((2, L_+tail)); dry = np.zeros((2, L_+tail)); cb = np.zeros((2, L_+tail)); nt = lambda d, o=0: root+12*o+12*(d//7)+sc[d % 7]
    def put(b, x, t, g=1, pan=0): i = int(t*SR); x = x[:max(0, b.shape[1]-i)]; b[0, i:i+len(x)] += x*g*np.cos((pan+1)*pi/4)*1.2; b[1, i:i+len(x)] += x*g*np.sin((pan+1)*pi/4)*1.2
    motif = [(rng.integers(0, 5), d) for d in ((1, 1, 2) if B == 4 else (1, 1, 1))]+[(rng.integers(0, 7), d) for d in ((1.5, .5, 2) if B == 4 else (2, 1))]; motif2 = [(d+rng.integers(-2, 3), l) for d, l in motif]; boss = comb == 'full'
    for b in range(bars):
        c = ch[(b//(1 if boss or bpm > 100 else 1)) % len(ch)]; t0 = b*B*bt; sec = b/bars; full = sec > .24
        for k, d in enumerate((0, 2, 4, 7 if b % 2 else 6 if mode in ('lyd', 'maj', 'dor') else 7)): put(bus, pad(hz(nt(c+d, -1 if k == 0 else 0)), B*bt, br*(1+.5*np.sin(2*pi*sec)**2), .9 if not boss else .3), t0, .11 if not boss else .08, (-.5, .3, -.2, .5)[k])
        put(dry, pad(hz(nt(c, -2)), B*bt, 200, .2, wave='sin'), t0, .20)
        steps = B*2
        for s in range(steps):
            if arp in ('harp', 'bell') and (full or s % 2 == 0) and rng.random() < (.85 if arp == 'harp' else .5): n = nt(c+(0, 2, 4, 7, 9, 7, 4, 2)[(s+b) % 8], 0 if arp == 'harp' else 1); put(bus, kstr(hz(n), 2.0, .45) if arp == 'harp' else bell(hz(n), 2.0), t0+s*bt/2+rng.uniform(0, .012), .20 if arp == 'harp' else .055, rng.uniform(-.6, .6))
        if lead == 'waltz':
            put(dry, kstr(hz(nt(c, -1)), 1.2, .35), t0, .34); [put(bus, strs(hz(nt(c+d, 0)), .28), t0+q*bt, .16, .2*d/4) for q in (1, 2) for d in (2, 4)]
        if boss:
            for s in range(16): n = nt(c+(0, 0, 7, 0, 4, 0, 7, 2, 0, 0, 7, 0, 5, 4, 2, 4)[s], -1); put(bus, strs(hz(n), bt*.42), t0+s*bt/4, .22 if s % 4 else .32, -.35)
            for s, v in ((0, 1), (1.5, .6), (2, .8), (3, .7), (3.5, .6)): put(dry, taiko(v), t0+s*bt, .55, rng.uniform(-.2, .2))
            [put(dry, tick(), t0+s*bt/2, .10 if s % 2 else .16, .4) for s in range(8)]
            if b % 8 == 7: [put(dry, taiko(.5+.1*q), t0+(2+q*.25)*bt, .5, -.4+.1*q) for q in range(8)]
        if (sec >= .25 and (b//4) % 3 != 2) or (boss and b >= 4) or name == 'title':
            mo = motif if (b//2) % 4 != 3 else motif2; half = mo[:3] if b % 2 == 0 else mo[3:]; q = 0
            for d, l in half:
                n = nt(c+int(d), 1); f = hz(n); ln = l*bt*.95
                if rng.random() < .9: put(bus, *{'flute': lambda: (flute(f, ln), t0+q*bt, .10), 'bell': lambda: (bell(f, 2.5), t0+q*bt, .10), 'choir': lambda: (choir(f/2 if boss else f, ln), t0+q*bt, .17), 'pluck': lambda: (kstr(f, 1.6, .7, .994), t0+q*bt, .26), 'brass': lambda: (brass(f/2, ln), t0+q*bt, .12), 'waltz': lambda: (mix(strs(f, ln*2)*1.2, bell(f, 1.2)*.3), t0+q*bt, .13)}[lead](), .1)
                q += l
        if comb and not boss:   # synchronous battle layer
            pat = dict(drums=((0, 1), (1.5, .6), (2, .85), (3, .5), (3.5, .7)), strings=((0, 1), (1, .5), (2, .8), (2.75, .5), (3.5, .6)), synco=((0, 1), (.75, .6), (1.5, .7), (2.5, .8), (3.25, .6)), choir=((0, 1), (2, .8), (3, .5)), waltz=((0, 1), (1, .5), (2, .6), (2.5, .5)))[comb]
            for s, v in pat: put(cb, taiko(v), t0+s*bt, .55, rng.uniform(-.25, .25))
            [put(cb, tick(5000, .06), t0+s*bt/2, .12 if s % 2 else .06, .35) for s in range(steps)]
            for s in range(B*4 if bpm < 100 else B*2): dv = 4 if bpm < 100 else 2; n = nt(c+(0, 0, 4, 0, 7, 0, 4, 2)[s % 8], -1); put(cb, strs(hz(n), bt/dv*1.6), t0+s*bt/dv, .22 if s % 4 else .32, -.3)
            if comb == 'choir': [put(cb, choir(hz(nt(c+d, 0)), B*bt*.9), t0, .10, .3) for d in (0, 4)]
            put(cb, brass(hz(nt(c, -2)), bt*1.6), t0, .16)
    def master(x, wet, d): y = reverb(x, wet, d, 5000)[:, :L_+tail]; o = y[:, :L_].copy(); o[:, :tail] += y[:, L_:L_+tail]; return o   # wrap the tail so the loop is seamless
    m = master(bus, .42, 2.8)+master(dry, .12, 1.4); m = np.tanh(m/np.abs(m).max()*1.5)*.72; ogg(f'{OUT}/m_{name}.ogg', m.T)
    if comb and not boss: c = master(cb, .22, 1.6); c = np.tanh(c/np.abs(c).max()*1.5)*.70; ogg(f'{OUT}/c_{name}.ogg', c.T)
    print(name, round(L_/SR, 1), 's', flush=True)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); a = sys.argv[1:]
    if not a or a[0] == 'sfx':
        for n, e in S.items():
            if len(a) > 1 and n not in a[1:]: continue
            x = mkvoice(e[1], e[2]) if e[0] is None else e[0](e[1]); x = np.atleast_2d(x); x = x.mean(0) if len(x) == 2 else x[0]; x = fade(trim(norm(x, min(.9, np.abs(x).max()) if np.abs(x).max() < .8 and np.abs(x).max() > .2 else .9)), .001, .03); ogg(f'{OUT}/{n}.ogg', x)
        print(len(S), 'sfx')
    if a and a[0] == 'music':
        for n in a[1:] or M: song(n)
