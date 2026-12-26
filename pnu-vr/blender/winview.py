"""창 너머로 보이는 방 그림: 실제 방 모듈을 창 바깥 5 m 에서 찍는다(창이 난 벽은 카메라에만 안 보이게 잘라낸다).
세이더(fac_core.gdshaderinc glass)의 상자 투영과 같은 카메라라서 걸어가며 봐도 깊이감이 맞는다.
사용: winview.py [번호 ...]   결과: tex/room_XX_a.png (RGB = sqrt 밝기, 천장등 = 1)"""
import sys, os, time
from common import *
import rooms, roombake as rb
from rooms import *
from PIL import Image
TEX = f'{WORK}/tex'; N = 512; CAM = 5.; HV = 2.7
# 번호: (모듈, 보이는 폭 m, 왼쪽 시작 x, 창 빛 세기)
VIEW = ['prof1S', 'prof1bS', 'off2S', 'off3', 'sem2S', 'lect3S', 'wet2S', 'wet3', 'corr', 'stair1midS', 'lobby3S', 'dorm1S', 'read3', 'store1S', 'comp3S', 'cafe2', 'conv2', 'rest2', 'wear2']
def corr():
    """복도 한 칸: 12 m 짜리를 만들고 가운데 4 m 만 찍는다"""
    s = Room(12, 2.75); s.shell('f_corr', 'f_wall', dado=1); s.lampgrid([2., 6., 10.], [1.3], w=1.2, h=.3); f = G(); f.b((.0, .16, 0), (12., .175, 1.15), 'wall', 'f_wall', 'zy')
    for x in (1.2, 6.6, 9.4): f.b((x - .5, .165, 0), (x + .5, .20, 2.12), 'plastic', 'f_frame', 'zy'); f.b((x - .45, .2, .01), (x + .45, .212, 2.07), 'plastic', 'f_door', 'zy'); f.b((x + .16, .212, 1.1), (x + .30, .215, 1.8), 'glass' if False else 'plastic', 'black', 'zy'); f.b((x - .40, .212, 1.0), (x - .28, .27, 1.02), 'metal', 'steel'); f.b((x + .62, .165, 1.5), (x + .92, .185, 1.75), 'plastic', 'white', 'zy')
    f.b((3.4, .17, .9), (4.9, .20, 2.0), 'fabric', 'maroon', 'zy'); [f.b((3.5 + .34 * k, .20, 1.05 + .3 * (k % 2)), (3.5 + .34 * k + .21, .204, 1.35 + .3 * (k % 2)), 'plastic', 'white', 'zy') for k in range(4)]
    s.put(f, 0, 0, blk=False); return s
def rest():
    """동네 식당: 식탁 여섯, 안쪽 계산대와 차림표"""
    s = Room(8, 6.2); s.shell(fl=('tile_floor', 'beige')); s.lampgrid(); f = G()
    for i in range(3):
        for j in range(2):
            x, y = 1.4 + 2.5 * i, 2.7 + 1.9 * j; s.put(table(1.2, .7, .73, 'veneer', 'walnut'), x, y); [s.put(chair_s(), x + q * .32, y + d * .62, (180 if d > 0 else 0) + 7 * q, blk=False) for q in (-1, 1) for d in (-1, 1)]; f.b((x - .08, y - .06, .74), (x + .08, y + .06, .92), 'plastic', ('red', 'yellow', 'white')[(i + j) % 3])
    s.put(counter(2.2, 'white', 'plastic', .95, True), 6.0, 1.1, 180)
    for i, c_ in enumerate(('red', 'yellow', 'orange', 'white')): f.b((.6 + 1.15 * i, .165, 1.65), (1.6 + 1.15 * i, .19, 2.35), 'plastic', c_, 'zy'); [f.b((.68 + 1.15 * i, .19, 1.75 + .13 * k), (1.35 + 1.15 * i, .193, 1.80 + .13 * k), 'plastic', 'white' if c_ != 'white' else 'char', 'zy') for k in range(4)]
    s.put(f, 0, 0, blk=False); return s
def conv():
    """편의점: 창에서 안쪽 냉장 진열장이 보이게 놓는다"""
    s = Room(8, 6.4); s.shell(fl=('tile_floor', 'offwhite')); s.lampgrid([1.4, 4., 6.6], [1.4, 3.2, 5.0]); [s.put(showcase(2.4, k), 1.5 + 2.45 * k, .56, 180) for k in range(3)]; [s.put(gondola(1.9, k), 2.3 + 2.4 * (k % 2), 2.6 + 1.6 * (k // 2), 0) for k in range(4)]
    s.put(gondola(2.0, 9, False), 7.88, 3.4, -90); s.put(gondola(2.0, 11, False), .12, 3.6, 90); s.put(counter(1.8, 'white', 'plastic', .95, True), 6.7, 5.3, 90); return s
def wear():
    """동네 옷 가게: 옷걸이 줄과 선반"""
    import random; r = random.Random(4); s = Room(8, 5.6); s.shell(fl=('gymwood', 'none')); s.lampgrid([1.4, 4., 6.6], [1.3, 2.8, 4.3], w=.6, h=.6); f = G(); C = ('navy', 'white', 'black', 'beige', 'maroon', 'sky', 'grey', 'mint', 'pink', 'cream')
    def hang(x0, y0, x1, y1):
        n = 26; dx, dy = (x1 - x0) / n, (y1 - y0) / n; al = abs(dx) > abs(dy); f.b((min(x0, x1) - .015, min(y0, y1) - .015, 1.55), (max(x0, x1) + .015, max(y0, y1) + .015, 1.58), 'metal', 'steel')
        for q in ((x0, y0), (x1, y1)): f.b((q[0] - .015, q[1] - .015, 0), (q[0] + .015, q[1] + .015, 1.56), 'metal', 'steel')
        for i in range(n): x, y = x0 + dx * (i + .5), y0 + dy * (i + .5); a, b = (.018, .24) if al else (.24, .018); f.b((x - a, y - b, 1.52 - r.uniform(.65, 1.05)), (x + a, y + b, 1.52), 'fabric', r.choice(C))
    hang(2.6, 3.9, 4.6, 3.9); hang(2.6, 2.4, 4.6, 2.4); hang(.42, 1.0, .42, 4.6); hang(7.58, 1.0, 7.58, 4.6)
    for k in range(5):
        for i in range(7): f.b((1.3 + .72 * i, .17, .45 + .42 * k), (1.95 + .72 * i, .47, .47 + .42 * k), 'plastic', 'white'); f.b((1.38 + .72 * i, .2, .47 + .42 * k), (1.85 + .72 * i, .44, .47 + .42 * k + r.uniform(.12, .28)), 'fabric', r.choice(C))
    s.put(counter(1.6, 'oakl', 'veneer', .95, True), 6.4, 1.4, 180); s.put(f, 0, 0, blk=False); return s
EXTRA = dict(corr=corr, conv2=conv, rest2=rest, wear2=wear)
def post(i, W):
    """EXR -> 512 그림. 양옆 벽 두께(6 cm)는 잘라낸다"""
    import OpenEXR
    a = list(OpenEXR.File(f'{CACHE}/win_{i:02d}.exr').channels().values())[0].pixels.astype('f4')[..., :3]; h, w = a.shape[:2]; g = np.sqrt(np.clip(a / .8, 0, 1)); im = Image.fromarray((g * 255 + .5).astype('u1')); m = 0 if VIEW[i] == 'corr' else .075 * w / W
    im.crop((round(m), 0, round(w - m), h)).resize((N, N), Image.LANCZOS).save(f'{TEX}/room_{i:02d}_a.png'); return a
def one(i):
    import bpy, mathutils
    t = time.time(); nm = VIEW[i]
    if nm in EXTRA: rooms.MODS[nm] = EXTRA[nm]
    X = rb.setup(nm, 24, 4); rb.lamps(X); rb.skywin(X); rb.show(X, 1, .55); sc = X['sc']; s = X['s']; W = 4. if nm == 'corr' else float(s.W); x0 = 4. if nm == 'corr' else 0.; yw = s.D - .30
    m = bpy.data.materials.new('lamp'); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); e = n.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = 3.; n.links.new(e.outputs[0], n.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    for x0_, y0_, x1_, y1_, z_ in s.lamps:                     # 켜진 등판: 카메라에만 보인다(빛은 lamps() 가 낸다)
        d = rb.quadmesh([[(x0_, y0_, z_ - .03), (x0_, y1_, z_ - .03), (x1_, y1_, z_ - .03), (x1_, y0_, z_ - .03)]]); q = rb.mesh('l', d, np.ones((4, 3)), m)
        for a in ('visible_diffuse', 'visible_glossy', 'visible_shadow', 'visible_transmission'): setattr(q, a, False)
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o; c.sensor_fit = 'HORIZONTAL'; c.angle = 2 * np.arctan(W / 2 / CAM); c.clip_start = CAM + .02; c.clip_end = 60; o.location = (x0 + W / 2, yw + CAM, HV / 2); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = mathutils.Vector((0, -1, 0)).to_track_quat('-Z', 'Y')
    w = int(max(640, W * 128)); h = int(round(w * HV / W)); r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.film_transparent = False; sc.cycles.use_denoising = True; q = r.image_settings; q.file_format = 'OPEN_EXR'; q.color_depth = '16'; r.filepath = f'{CACHE}/win_{i:02d}.exr'; bpy.ops.render.render(write_still=True)
    a = post(i, W); print(i, nm, 'W', W, 'D', s.D, '평균', a.mean((0, 1)).round(3), round(time.time() - t, 1), 's', flush=True)
if __name__ == '__main__' and sys.argv[1:2] == ['post']: [post(i, 4. if VIEW[i] == 'corr' else float({**rooms.MODS, **EXTRA}[VIEW[i]]().W)) for i in range(len(VIEW))]
elif __name__ == '__main__': [one(i) for i in ([int(q) for q in sys.argv[1:]] or range(len(VIEW)))]
