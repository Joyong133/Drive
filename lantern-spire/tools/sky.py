"""Grade skies and composite the colossal ribs of the spire onto every horizon."""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
SRC = sys.argv[1]; OUT = '../game/assets/env'; W, H = 2048, 1024; rng = np.random.default_rng(7)
lon, lat = np.meshgrid((np.arange(W)+.5)/W*2*np.pi, (0.5-(np.arange(H)+.5)/H)*np.pi)
dirs = np.stack([np.cos(lat)*np.sin(lon), np.sin(lat), np.cos(lat)*np.cos(lon)], -1)
def noise(f, seed, o=5):
    r = np.random.default_rng(seed); out = 0; a = 1
    for i in range(o):
        n = int(6*f*2**i)+2; n = min(n, 150); g = r.random((n, n, n)).astype(np.float32); p = (dirs*.5+.5)*(min(6*f*2**i, n-2)); out = out+a*ndimage.map_coordinates(g, [p[..., 0], p[..., 1], p[..., 2]], order=1, mode='wrap'); a *= .5
    return out/(2-2**(1-o))
def stars(n, s=1.0):
    im = np.zeros((H, W)); u = rng.random(n); y = np.arccos(1-2*u)/np.pi*H; x = rng.random(n)*W; b = rng.random(n)**6*s
    np.add.at(im, (y.astype(int) % H, x.astype(int)), b); return im+ndimage.gaussian_filter(im, .8)*1.8+ndimage.gaussian_filter(im, 3)*4
G = {  # tint (shadow, light), exposure, haze colour, rib colour, star amount
 'hub': ((.30, .26, .42), (1.25, .92, .70), .62, (.85, .52, .38), (.20, .13, .20), .25), 'b1': ((.16, .28, .30), (1.05, 1.05, .82), .50, (.66, .72, .50), (.17, .25, .21), 0), 'b2': ((.05, .12, .17), (.45, .85, 1.0), .42, (.12, .32, .40), (.035, .09, .12), .8), 'b3': ((.08, .09, .18), (.62, .70, 1.05), .62, (.22, .30, .46), (.05, .07, .13), .7),
 'b4': ((.24, .22, .22), (1.15, .92, .66), .62, (1.0, .74, .42), (.30, .20, .13), 0), 'b5': ((.10, .05, .20), (.70, .52, 1.12), .48, (.36, .22, .62), (.08, .05, .16), .8), 'b6': ((.30, .38, .50), (.90, 1.02, 1.18), .62, (.72, .84, .98), (.30, .38, .50), 0), 'b7': ((.14, .04, .03), (1.15, .50, .28), .52, (.80, .26, .09), (.10, .035, .03), 0), 'b8': ((.20, .20, .30), (1.20, .92, .74), .62, (.95, .66, .46), (.36, .19, .15), 0), 'b9': ((.10, .03, .07), (.85, .38, .55), .42, (.42, .10, .18), (.06, .02, .04), .5)}
def ribs(img, haze, col, k, n=14):
    """columns every 360/n degrees rising into vault arches, faded by distance haze"""
    ph = (lon*n/(2*np.pi)) % 1.0; d = np.abs(ph-.5)*2; e = np.degrees(lat); w = .10+.05*np.exp(-np.clip(e, 0, 90)/5)
    col_m = np.clip((w-(1-d))/.012, 0, 1)*(e > -4); base = 34; arch = base+15*np.sqrt(np.clip(1-(1-d)**2*.0-(d*0+np.abs(ph-.5)*2-0)**2, 0, 1)); am = np.exp(-((e-arch)/1.5)**2*3)
    ring = np.clip(1.4-np.abs(e-52)/.9, 0, 1)*.9+np.clip(1.3-np.abs(e-base)/.6, 0, 1)*.8+np.clip(1.2-np.abs(e-9)/.5, 0, 1)*.8; rib2 = np.clip((.045-(1-d))/.012, 0, 1)*(e > 52)*(e < 78)
    col_m = col_m*(e < base+6); m = np.clip(np.maximum.reduce([col_m, am*.95, ring, rib2*.8]), 0, 1); shade = .75+.5*np.clip(np.sin((ph-.5)*2*np.pi*8)*.5+.5, 0, 1)*col_m
    fade = np.clip((e+3)/26, 0, 1)*.60+.18; fade = np.where(e > 45, fade*np.clip((92-e)/42, 0, 1), fade); a = (m*fade)[..., None]; return img*(1-a)+np.array(col)*shade[..., None]*a
def out(k, img): Image.fromarray((np.clip(img, 0, 1)**(1/2.2)*255+rng.random((H, W, 1))-.5).clip(0, 255).astype(np.uint8)).save(f'{OUT}/sky_{k}.jpg', quality=94)
for k, (sh, li, ex, hz, rc, st) in G.items():
    h = np.clip(np.nan_to_num(np.load(f'{SRC}/{k}.npy').astype(np.float32), nan=1, posinf=6e4), 0, 6e4); L = h @ np.array([.25, .6, .15]); L = L/np.median(L[:H//2]); t = 1-np.exp(-L*ex*.9); sat = h/(h.mean(-1, keepdims=True)+1e-6); c = (np.array(sh)*(1-t[..., None])+np.array(li)*t[..., None])*(.55+.45*sat)*(.30+.85*t[..., None])
    e = np.degrees(lat); hzm = np.exp(-(np.clip(e, 0, 90)/9.0))[..., None]*.85; hzm = np.where(e[..., None] < 0, .92, hzm); c = c*(1-hzm)+np.array(hz)*hzm; c = c+(stars(4200)*st*np.clip((e-12)/30, 0, 1))[..., None]*np.array([.85, .92, 1.0])
    c = ribs(c, hz, rc, k); c *= np.where(e < 0, np.clip(1+e/50, .25, 1), 1)[..., None]; out(k, c)
# floor 91-100: a star-sea with nebula and one dead sun
n1 = noise(.55, 3); n2 = noise(1.0, 9); n3 = noise(.35, 21); band = np.exp(-((dirs @ np.array([.35, .75, -.56]))/.34)**2); neb = np.clip((n1-.44)*3.0, 0, 1)*(.35+.9*band); c = np.array([.010, .012, .035])+neb[..., None]*(np.array([.16, .10, .46])*(1-n2[..., None])+np.array([.05, .30, .52])*n2[..., None])*1.5+(np.clip((n2-.55)*4, 0, 1)*band)[..., None]*np.array([.65, .25, .42])*.65
c = c*(1-.65*np.clip((n3-.52)*5, 0, 1)*band)[..., None]; sd = dirs @ (np.array([.0, .62, -.78])/np.linalg.norm([0, .62, -.78])); a = np.degrees(np.arccos(np.clip(sd, -1, 1))); disc = np.clip((11-a)/.25, 0, 1); cor = np.exp(-np.clip(a-11, 0, 90)/2.4)*(a > 10.6); c = c*(1-disc)[..., None]+(cor*(.8+.8*noise(1.6, 4)))[..., None]*np.array([1.0, .80, .55])*1.1
e = np.degrees(lat); c = ribs(c, None, (.05, .055, .13), 'b10', 10); hzm = np.exp(-(np.clip(e, 0, 90)/6))[..., None]*.55; hzm = np.where(e[..., None] < 0, .6, hzm); c = c*(1-hzm)+np.array([.07, .08, .20])*hzm
c = np.repeat(np.repeat(c, 2, 0), 2, 1); c = ndimage.gaussian_filter(c, (1, 1, 0)); up2 = lambda a: np.repeat(np.repeat(a, 2, 0), 2, 1); W, H = 4096, 2048; im = np.zeros((H, W)); n = 9000; u = rng.random(n); y = np.arccos(1-2*u)/np.pi*H; x = rng.random(n)*W; b = rng.random(n)**9*1.6+.10; np.add.at(im, (y.astype(int) % H, x.astype(int)), b); im = im*.8+ndimage.gaussian_filter(im, .8)*1.6+ndimage.gaussian_filter(im, 2.2)*1.6; el = up2(e); c = c+(im*(.45+up2(band))*np.clip((el+2)/12, 0, 1)*(1-up2(disc)))[..., None]*np.array([.9, .95, 1.05]); out('b10', c)
