"""메뉴 자료: 글꼴(쓰는 글자만), 캠퍼스 지도 그림(1 m = 1 px). -> export/ui/{b,r}.ttf, map.webp"""
from common import *
import sys, layout, re, subprocess, halls, trees
from PIL import Image, ImageDraw, ImageFilter
O = f'{WORK}/export/ui'; os.makedirs(O, exist_ok=True); GD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'godot')
def fonts():
    s = ''.join(open(f'{GD}/scripts/{f}').read() for f in os.listdir(f'{GD}/scripts') if f.endswith('.gd')) + open(f'{GD}/main.gd').read() + ''.join(p['name'] for p in json.load(open(f'{WORK}/export/nav/nav.json'))['places']); ch = ''.join(sorted(set(re.sub(r'\s', '', s)) | set(map(chr, range(32, 127))) | set('←→↑↓©·℃㎡')))
    open(f'{O}/ch.txt', 'w').write(ch)
    for k, f in (('b', 'B'), ('r', 'R')): subprocess.run([sys.executable, '-m', 'fontTools.subset', f'/usr/share/fonts/truetype/nanum/NanumSquareRound{f}.ttf', f'--text-file={O}/ch.txt', f'--output-file={O}/{k}.ttf', '--layout-features=', '--no-hinting'], check=True)
    print('글자', len(ch), [os.path.getsize(f'{O}/{k}.ttf') for k in 'br'])
def draw():
    """항공사진(map_photo.png)이 있으면 그 위에, 없으면 그림 지도로"""
    import infill as INF; L = layout.get(); INF.wild(L); R = L['regions']; S = 3; W, H = int(X1 - X0), int(Y1 - Y0); im = Image.new('RGB', (W * S, H * S), (46, 58, 62)); d = ImageDraw.Draw(im); pt = lambda c: [((x - X0) * S, (Y1 - y) * S) for x, y in np.array(c)[:, :2]]
    def fill(g, c, to=None):                                       # 구멍 있는 다각형
        m = Image.new('L', (W * S, H * S), 0); q = ImageDraw.Draw(m)
        for p in polys(g): q.polygon(pt(p.exterior.coords), fill=255); [q.polygon(pt(r.coords), fill=0) for r in p.interiors]
        (to or im).paste(c, (0, 0), m)
    f = f'{O}/map_photo.png'; photo = os.path.exists(f)
    if photo:                                                      # 캠퍼스 밖은 남색, 나무 그늘은 조금 밝게
        p = Image.open(f).convert('RGBA').resize((W * S, H * S), Image.LANCZOS); a = np.asarray(p, 'f4') / 255; k = a[..., 3:]; c = np.clip(a[..., :3] / np.maximum(k, .02), 0, 1) ** .82 * [1.04, 1.03, .97]; c = np.clip(c + (c - c.mean(2, keepdims=True)) * .12, 0, 1); im = Image.fromarray(((c * k + np.array([.10, .14, .20]) * (1 - k)) * 255 + .5).astype('u1')); d = ImageDraw.Draw(im)
    else:
        for k, c in (('forest', (52, 84, 58)), ('grass', (84, 122, 74)), ('grass2', (84, 122, 74)), ('apron', (118, 122, 116)), ('block', (92, 98, 98)), ('pave', (150, 146, 136)), ('water', (58, 104, 132)), ('track', (158, 82, 62)), ('pitch', (70, 120, 72)), ('walk', (160, 156, 146)), ('path', (150, 138, 116)), ('steps', (172, 166, 152)), ('road', (104, 108, 114))):
            if k in R: fill(R[k], c)
        sh = Image.new('L', im.size, 0); own = halls.bld(); city = [g for g, _ in load('building')]
        import shapely.affinity as af
        fill(unary_union([af.translate(g, 3, -4) for g in city]), 150, sh)
        im = Image.composite(Image.new('RGB', im.size, (18, 24, 26)), im, sh.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * .7))); d = ImageDraw.Draw(im); fill(unary_union(city), (150, 150, 146)); Z = np.load(f'{CACHE}/plants.npz')
        for (x, y, _), t, s in zip(Z['p'], Z['t'], Z['s']):
            if trees.SN[t] in ('shrub1', 'hedge1'): continue
            r = trees.SP[trees.SN[t]][4] * s * .8; a, b = (x - X0) * S, (Y1 - y) * S; q = (int(44 + 22 * ((x * 7) % 1)), int(84 + 30 * ((y * 5) % 1)), 50); d.ellipse([a - r * S + 4, b - r * S + 5, a + r * S + 4, b + r * S + 5], fill=(26, 44, 32)); d.ellipse([a - r * S, b - r * S, a + r * S, b + r * S], fill=q)
        for b in own.values():
            for w in b.wings: d.polygon(pt(w.q if hasattr(w, 'q') else np.array(b.poly.exterior.coords)), fill=(226, 224, 216)) if False else None
        J = json.load(open(f'{WORK}/export/int/inter.json'))
        for b in J.values():
            for w in b['wings']: d.polygon(pt(w), fill=(232, 230, 222)); d.line(pt(w + w[:1]), fill=(120, 124, 128), width=2)
    im = im.resize((W, H), Image.LANCZOS); out = Image.new('RGBA', (W, H)); m = Image.new('L', (W * 2, H * 2), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, W * 2 - 1, H * 2 - 1], 36, fill=255); out.paste(im, (0, 0), m.resize((W, H), Image.LANCZOS)); out.save(f'{O}/map.webp', quality=88, method=6); out.save(f'{O}/map.png'); print('지도', out.size, os.path.getsize(f'{O}/map.webp'))
if __name__ == '__main__': fonts(); draw()
