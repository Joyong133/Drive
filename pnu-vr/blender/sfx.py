"""소리 합성(녹음 자료 없이 numpy 로): 새·바람·도시 소음, 실내 공기음, 발소리, 문, 승강기. -> export/sfx/*.ogg"""
from common import WORK
import numpy as np, os, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 32000; O = f'{WORK}/export/sfx'; os.makedirs(O, exist_ok=True); R = np.random.RandomState(7)
bp = lambda x, a, b, n=2: sosfilt(butter(n, [a, b], 'band', fs=SR, output='sos'), x); lp = lambda x, f, n=2: sosfilt(butter(n, f, 'low', fs=SR, output='sos'), x); hp = lambda x, f, n=2: sosfilt(butter(n, f, 'high', fs=SR, output='sos'), x)
T = lambda s: np.arange(int(s * SR)) / SR; N = lambda s: R.normal(0, 1, int(s * SR)); env = lambda t, a, d: np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)
def pink(n): f = np.fft.rfftfreq(n, 1 / SR); X = R.normal(0, 1, len(f)) + 1j * R.normal(0, 1, len(f)); X /= np.maximum(f, 20) ** .5; x = np.fft.irfft(X, n); return x / x.std()
def brown(n): f = np.fft.rfftfreq(n, 1 / SR); X = R.normal(0, 1, len(f)) + 1j * R.normal(0, 1, len(f)); X /= np.maximum(f, 25); x = np.fft.irfft(X, n); return x / x.std()
def slow(n, per, lo, hi): k = max(4, int(n / SR / per)); p = R.uniform(0, 1, k); p = np.r_[p, p[0]]; i = np.linspace(0, k, n); j = i.astype(int) % k; u = i - np.floor(i); u = u * u * (3 - 2 * u); return lo + (hi - lo) * (p[j] * (1 - u) + p[(j + 1) % k] * u)
def verb(x, d=1.2, wet=.3, a=300, b=5000, w=2): ir = np.stack([bp(N(d), a, b) * np.exp(-T(d) * 6.9 / d) for _ in range(w)], 1); ir /= np.sqrt((ir ** 2).sum(0)); x = x if x.ndim == 2 else np.stack([x] * w, 1); y = np.stack([fftconvolve(x[:, i], ir[:, i]) for i in range(w)], 1); y[:len(x)] += x / max(wet, 1e-3); return y * wet
def save(n, x, peak=.7, loop=False): x = np.asarray(x); x = x / (np.abs(x).max() + 1e-9) * peak; sf.write(f'{O}/{n}.ogg', x.astype('f4'), SR, format='OGG', subtype='VORBIS'); print(n, round(len(x) / SR, 2), 's', os.path.getsize(f'{O}/{n}.ogg'))
def tone(f, amp, h=(1., .12, .04)): p = 2 * np.pi * np.cumsum(f) / SR; return sum(a * np.sin(p * (i + 1)) for i, a in enumerate(h)) * amp
# ---------------------------------------------------------------- 새
def tit():                                                         # 박새: 두 음 반복
    f0 = R.uniform(4300, 5000); out = []
    for k in range(R.randint(3, 6)):
        for f, d in ((f0, .10), (f0 * .76, .13)): t = T(d); e = np.sin(np.pi * t / d) ** .7; out += [tone(f * (1 + .012 * np.sin(2 * np.pi * 9 * t)) * np.ones(len(t)), e), np.zeros(int(.035 * SR))]
        out.append(np.zeros(int(.05 * SR)))
    return np.concatenate(out)
def sparrow():                                                     # 참새: 짧은 짹
    out = []
    for k in range(R.randint(2, 7)): d = R.uniform(.05, .10); t = T(d); f = R.uniform(3200, 4600) * (1 + R.uniform(.25, .5) * np.sin(np.pi * t / d) * np.exp(-t * 12)); out += [tone(f, np.sin(np.pi * t / d) ** 1.3, (1, .35, .12)) * (1 + .5 * np.sin(2 * np.pi * 120 * t)), np.zeros(int(R.uniform(.08, .30) * SR))]
    return np.concatenate(out)
def bulbul():                                                      # 직박구리: 길고 높은 삐이익
    d = R.uniform(.35, .7); t = T(d); f = R.uniform(2900, 3500) * (1 + .22 * np.sin(np.pi * t / d) + .03 * np.sin(2 * np.pi * 34 * t)); return tone(f, np.minimum(1, t / .03) * np.minimum(1, (d - t) / .08), (1, .45, .22, .1)) * (.8 + .2 * np.sin(2 * np.pi * 34 * t))
def magpie():                                                      # 까치
    out = []
    for k in range(R.randint(3, 8)): d = R.uniform(.05, .08); t = T(d); x = bp(N(d), 1100, 3600) * np.sin(np.pi * t / d) + .5 * tone(np.full(len(t), R.uniform(1200, 1500)), np.sin(np.pi * t / d), (1, .8, .6, .4)); out += [x, np.zeros(int(R.uniform(.05, .08) * SR))]
    return np.concatenate(out)
def warbler():                                                     # 휘파람새
    t = T(.75); a = tone(np.full(len(t), 1750.), np.minimum(1, t / .4) * np.minimum(1, (.75 - t) / .03) * .6, (1, .03)); u = T(.14); b = tone(np.interp(u, [0, .06, .14], [2300, 4200, 3300]), np.sin(np.pi * u / .14), (1, .05)); v = T(.16); c = tone(np.interp(v, [0, .05, .16], [2600, 3900, 2700]), np.sin(np.pi * v / .16), (1, .05)); return np.concatenate([a, np.zeros(800), b, np.zeros(700), c])
def amb_out(S=52.):
    n = int(S * SR); L = np.zeros((n, 2)); hum = np.stack([lp(brown(n), 160), lp(brown(n), 160)], 1); L += hum / hum.std() * .035; w = pink(n)
    for c in (0, 1): L[:, c] += bp(pink(n), 700, 5200) * slow(n, 5.5, .15, 1.) ** 1.6 * .030 + bp(w, 250, 1400) * slow(n, 7.5, .3, 1.) * .018
    B = np.zeros((n, 2)); birds = [(tit, 9, .10), (sparrow, 26, .10), (bulbul, 7, .10), (magpie, 5, .08), (warbler, 3, .09)]
    for f, c, g in birds:
        for i in range(c):
            x = f(); x = x / np.abs(x).max(); far = R.uniform(.12, 1.) ** 1.5; x = lp(x, 9000 * far + 2600) * far * g; pan = R.uniform(.12, .88); at = R.randint(0, n); idx = (at + np.arange(len(x))) % n; B[idx, 0] += x * np.sqrt(1 - pan); B[(idx + int((pan - .5) * 22)) % n, 1] += x * np.sqrt(pan)
    ir = np.stack([bp(N(1.5), 500, 5000) * np.exp(-T(1.5) * 5.) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0)); F = lambda a, b: np.fft.irfft(np.fft.rfft(a, n) * np.fft.rfft(b, n), n); L += B + np.stack([F(B[:, c], ir[:, c]) for c in (0, 1)], 1) * .55; save('amb_out', L, .55)
def amb_in(S=24.):
    n = int(S * SR); L = np.stack([lp(pink(n), 420) * .9 + bp(pink(n), 900, 2600) * .08 for _ in range(2)], 1); t = np.arange(n) / SR; q = round(120 * S) / S; L += (np.sin(2 * np.pi * q * t) * .10 + np.sin(4 * np.pi * q * t) * .035)[:, None] * slow(n, 6, .7, 1.)[:, None]; save('amb_in', L, .30)
# ---------------------------------------------------------------- 발소리
def step(kind, k):
    if kind == 'grass': d = .20; t = T(d); x = bp(N(d), 900, 7000) * (env(t, .02, .035) + .55 * env(np.maximum(0, t - .07), .015, .03) * (t > .07)) * (.6 + .4 * np.abs(bp(N(d), 20, 90)) / 1.) + lp(N(d), 180) * env(t, .008, .03) * 2.
    else:
        d = .26; t = T(d); f = R.uniform(95, 135); x = np.sin(2 * np.pi * f * t * (1 - t * .8)) * env(t, .003, .028) * .9 + bp(N(d), 1500, 5200) * env(t, .0008, .006) * .55 + bp(N(d), 300, 1400) * env(t, .002, .018) * .6; t2 = np.maximum(0, t - R.uniform(.075, .10)); x += (bp(N(d), 900, 4200) * env(t2, .002, .010) * .28 + bp(N(d), 2500, 7000) * env(t2, .012, .02) * .10) * (t2 > 0)
    if kind == 'in': x = verb(np.r_[x, np.zeros(int(.5 * SR))], .8, .34, 250, 3800, 1)[:int(.95 * SR), 0]
    save(f'step_{kind}{k}', x, .6)
def door():
    t = T(1.1); x = np.zeros(len(t)); a = lambda at, f0, f1, d, g: np.add.at(x, np.arange(int(at * SR), min(len(t), int((at + .25) * SR))), (bp(N(.25), f0, f1) * env(T(.25), .0015, d) * g)[:min(len(t), int((at + .25) * SR)) - int(at * SR)]); a(.02, 900, 5000, .010, .9); a(.075, 500, 2600, .016, .8); x += bp(N(1.1), 150, 700) * np.sin(np.pi * np.clip(t / .8, 0, 1)) ** 2 * .16; sq = np.interp(t, [0, .5, .9, 1.1], [420, 560, 470, 430]); x += bp(np.sign(np.sin(2 * np.pi * np.cumsum(sq) / SR)), 600, 2400) * np.sin(np.pi * np.clip((t - .15) / .6, 0, 1)) ** 2 * .035; save('door', verb(x, .9, .3, 200, 3500, 1)[:int(1.6 * SR), 0], .55)
def slide():
    t = T(1.3); f = np.interp(t, [0, .15, .8, 1.1, 1.3], [60, 190, 210, 90, 60]); p = 2 * np.pi * np.cumsum(f) / SR; e = np.interp(t, [0, .06, .85, 1.1, 1.3], [0, 1, 1, .2, 0]); x = (np.sin(p) + .5 * np.sin(2 * p) + .3 * np.sin(5 * p)) * e * .22 + bp(N(1.3), 400, 3200) * e * .16; i = int(1.02 * SR); x[i:] += lp(N(1.3), 260)[:len(x) - i] * env(T(1.3), .003, .03)[:len(x) - i] * 1.2; save('slide', verb(x, .6, .25, 200, 3500, 1)[:int(1.7 * SR), 0], .5)
def ding():
    t = T(1.8); x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((1046.5, 1., .55), (1046.5 * 2.76, .28, .22), (1046.5 * 5.4, .10, .08))); u = np.maximum(0, t - .32); x += sum(a * np.sin(2 * np.pi * f * u) * np.exp(-u / d) * (u > 0) for f, a, d in ((830.6, 1., .65), (830.6 * 2.76, .25, .25))); save('ding', x * np.minimum(1, t / .002), .45)
def motor():
    t = T(5.); e = np.interp(t, [0, .9, 4., 5.], [0, 1, 1, 0]); f = np.interp(t, [0, 1.4, 3.8, 5.], [28, 52, 52, 25]); p = 2 * np.pi * np.cumsum(f) / SR; save('motor', (np.sin(p) + .6 * np.sin(2 * p + 1) + .25 * np.sin(6 * p) + bp(N(5.), 120, 900) * .5) * e, .4)
def small():
    t = T(.09); save('btn', bp(N(.09), 1200, 6000) * env(t, .0006, .006) + np.sin(2 * np.pi * 900 * t) * env(t, .001, .015) * .4, .5); t = T(.05); save('tick', np.sin(2 * np.pi * 2100 * t) * env(t, .001, .008), .22); t = T(.38); save('tele', bp(N(.38), 300, 2200) * np.sin(np.pi * t / .38) ** 2 * np.interp(t, [0, .38], [.6, 1]), .32)
if __name__ == '__main__':
    amb_out(); amb_in(); [step(k, i) for k in ('hard', 'grass', 'in') for i in range(5)]; door(); slide(); ding(); motor(); small(); import subprocess; print(subprocess.run(['du', '-sh', O], capture_output=True, text=True).stdout)
