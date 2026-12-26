"""캠퍼스 전체를 블렌더 파일 하나로 모은다(바닥·건물·나무·소품·동네·하늘·카메라, 질감 포함).
앱에 들어가는 것과 같은 메시·배치를 읽는다. 사용: blend.py [결과.blend]   같은 모양은 메시를 함께 써서 가볍다."""
import sys, glob, time, io
from common import *
import bpy, mathutils, mats, trees
from PIL import Image
E = f'{WORK}/export'; TX = f'{WORK}/tex'; G = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]); PAL = np.array(mats.PALETTE + [(1, 1, 1)] * 256)[:256]; M_ = {}; N_ = 1024
TMP = f'{CACHE}/blend'
def rd(f):
    b = open(f, 'rb').read(); n = int.from_bytes(b[:4], 'little'); h = json.loads(b[4:4 + n]); o = 4 + n; g = lambda k, d, w: np.frombuffer(b, d, count=h['arrays'][k][1] // 4, offset=o + h['arrays'][k][0]).reshape(-1, w); P = g('pos', '<f4', 3); return np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1), g('uv', '<f4', 2), g('col', '<f4', 4), g('idx', '<i4', 3)[:, ::-1]
def img(nm, data=False):
    """질감을 줄여 담는다"""
    p = f'{TMP}/{nm}.jpg'
    if nm in bpy.data.images: return bpy.data.images[nm]
    if not os.path.exists(p): os.makedirs(TMP, exist_ok=True); im = Image.open(f'{TX}/{nm}.png').convert('RGB'); s = min(1, (N_ if not data else N_ // 2) / max(im.size)); im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS).save(p, quality=84)
    i = bpy.data.images.load(p); i.name = nm; i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; i.pack(); return i
def mat(st, i):
    """질감 재질: 색 x 팔레트, 요철(R,G), 거칠기(B)"""
    k = f'bay_{i:03d}' if st == 'bay' else f'odec_{i - 100:02d}' if st == 'interior' and 100 <= i < 255 else f'{st}_{i:02d}'
    if k in M_: return M_[k]
    nm = mats.SETS[st][i][0] if st in mats.SETS and i < len(mats.SETS[st]) else k; m = bpy.data.materials.new(f'{st} {nm}'); m.use_nodes = True; t = m.node_tree; n = t.nodes; L = t.links; b = next(q for q in n if q.type == 'BSDF_PRINCIPLED'); M_[k] = m
    if i == 255: b.inputs['Base Color'].default_value = (.02, .03, .035, 1); b.inputs['Roughness'].default_value = .04; m.diffuse_color = (.05, .08, .1, 1); return m
    if not os.path.exists(f'{TX}/{k}_a.png'): b.inputs['Base Color'].default_value = (.5, .5, .5, 1); return m
    a = n.new('ShaderNodeTexImage'); a.image = img(f'{k}_a'); v = n.new('ShaderNodeAttribute'); v.attribute_name = 'tint'; x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; c = [q for q in x.inputs if q.type == 'RGBA']; L.new(a.outputs[0], c[0]); L.new(v.outputs['Color'], c[1]); L.new([q for q in x.outputs if q.type == 'RGBA'][0], b.inputs['Base Color'])
    if os.path.exists(f'{TX}/{k}_n.png'): d = n.new('ShaderNodeTexImage'); d.image = img(f'{k}_n', True); s = n.new('ShaderNodeSeparateColor'); j = n.new('ShaderNodeCombineColor'); j.inputs[2].default_value = 1; w = n.new('ShaderNodeNormalMap'); w.inputs['Strength'].default_value = .8; L.new(d.outputs[0], s.inputs[0]); L.new(s.outputs[0], j.inputs[0]); L.new(s.outputs[1], j.inputs[1]); L.new(j.outputs[0], w.inputs['Color']); L.new(w.outputs[0], b.inputs['Normal']); L.new(s.outputs[2], b.inputs['Roughness'])
    return m
def leafmat(i):
    k = f'leaf{i}'
    if k in M_: return M_[k]
    m = bpy.data.materials.new(f'잎 {i}'); m.use_nodes = True; t = m.node_tree; b = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); M_[k] = m; p = f'{TX}/leaf_{i:02d}.png'; a = t.nodes.new('ShaderNodeTexImage'); I = bpy.data.images.load(p); I.scale(512, 512) if I.size[0] > 512 else None; I.pack(); a.image = I; t.links.new(a.outputs[0], b.inputs['Base Color']); t.links.new(a.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .6; return m
def mesh(nm, P, U, C, F, st, leaf=False):
    P = np.asarray(P, 'f4'); F = np.asarray(F, np.int32); q = np.round(C * 255).astype(int); fa = q[F]; ly = fa[:, 0, 0]
    if not leaf and st in ('ground', 'facade'): ly = np.where((C[F][:, :, 2].mean(1) > .5) & (ly != 255), fa[:, 0, 1], ly)
    ids, mi = np.unique(ly, return_inverse=True); me = bpy.data.meshes.new(nm); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32)); me.polygons.foreach_set('material_index', mi.astype(np.int32).ravel())
    if st == 'interior' and not leaf: z = np.array([mats.SIZE['interior'].get(x[0], 1.) for x in mats.SETS['interior']] + [1.] * 300); U = U / z[np.clip(q[:, 0], 0, 299)][:, None]      # 소품 UV 는 미터
    u = me.uv_layers.new(name='UV'); u.data.foreach_set('uv', np.asarray(U, 'f4')[F].ravel())
    if not leaf: a = me.attributes.new('tint', 'BYTE_COLOR', 'POINT'); c = np.ones((len(P), 4), 'f4'); c[:, :3] = np.clip(np.where((q[:, 0] == 255)[:, None], 1., PAL[np.clip(q[:, 3], 0, 255)] if st != 'bay' else 1.), 0, 1); a.data.foreach_set('color', c.ravel())
    for i in ids: me.materials.append(leafmat(int(i)) if leaf else mat(st, int(i)))
    me.update(); me.validate(); return me
def coll(nm, par=None): c = bpy.data.collections.new(nm); (par or bpy.context.scene.collection).children.link(c); return c
def put(me, c, M=None, nm=None):
    o = bpy.data.objects.new(nm or me.name, me); c.objects.link(o)
    if M is not None: o.matrix_world = mathutils.Matrix(np.asarray(M).tolist())
    return o
def mats4(R): M = np.tile(np.eye(4), (len(R), 1, 1)); M[:, :3] = R[:, :12].reshape(-1, 3, 4); return G @ M @ G.T
def build():
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.unit_settings.system = 'METRIC'; J = json.load(open(f'{E}/fac/bld.json')); B = open(f'{E}/fac/inst.dat', 'rb').read(); KJ = {v['id']: k for k, v in json.load(open(f'{E}/kit.json')).items()}
    c = coll('바닥')
    for f in sorted(glob.glob(f'{E}/ground/[gpb]_*.bin')): put(mesh(os.path.basename(f)[:-4], *rd(f), 'ground' if os.path.basename(f)[0] == 'g' else 'ground'), c)
    top = coll('건물'); K = {}; NM = {str(b['id']): b.get('name') for b in json.load(open(f'{E}/nav/places.json'))} if os.path.exists(f'{E}/nav/places.json') else {}
    for k, b in J.items():
        cb = coll(f'{b.get("name") or NM.get(str(k)) or "이름 없는 건물"} ({k})', top)
        for f in glob.glob(f'{E}/fac/s_{k}.bin') + glob.glob(f'{E}/fac/s_{k}_*.bin'): put(mesh(os.path.basename(f)[:-4], *rd(f), 'facade'), cb)
        for q, off, n in b['inst']:
            R = np.frombuffer(B, '<f4', n * 16, off).reshape(n, 16)
            if q not in K: K[q] = mesh('칸 ' + KJ[q], *rd(f'{E}/kit/{KJ[q]}.bin'), 'facade')
            for M in mats4(R): put(K[q], cb, M)
    c = coll('동네'); [put(mesh(os.path.basename(f)[:-4], *rd(f), 'bay' if os.path.basename(f)[1] == 'l' else 'facade'), c) for f in sorted(glob.glob(f'{E}/fac/t*.bin'))]
    c = coll('소품'); PJ = json.load(open(f'{E}/oprop/place.json')); PD = np.fromfile(f'{E}/oprop/place.dat', '<f4').reshape(-1, 16)
    for nm, (a, n) in PJ.items():
        me = mesh('소품 ' + nm, *rd(f'{E}/oprop/{nm}.bin'), 'interior')
        for M in mats4(PD[int(a):int(a) + int(n)]): put(me, c, M)
    c = coll('나무'); T = np.load(f'{CACHE}/plants.npz')
    for t, sn in enumerate(trees.SN):
        k = np.nonzero(T['t'] == t)[0]
        if not len(k): continue
        ms = [mesh(f'{sn} {"가지" if z == "b" else "잎"}', *rd(f), 'bark', z == 'l') for z in 'bl' for f in (f'{E}/tree/{sn}_1{z}.bin',) if os.path.exists(f)]
        for i in k: a = T['a'][i]; q = T['s'][i]; M = np.array([[np.cos(a) * q, -np.sin(a) * q, 0, T['p'][i][0]], [np.sin(a) * q, np.cos(a) * q, 0, T['p'][i][1]], [0, 0, q, T['p'][i][2]], [0, 0, 0, 1]]); [put(me, c, M) for me in ms if len(me.polygons)]
    # 하늘, 해, 카메라
    w = bpy.data.worlds.new('하늘'); s.world = w; w.use_nodes = True; n = w.node_tree; b = next(q for q in n.nodes if q.type == 'BACKGROUND'); t = n.nodes.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(f'{CACHE}/sky_bake.hdr'); t.image.pack(); n.links.new(t.outputs[0], b.inputs[0])
    d = bpy.data.lights.new('해', 'SUN'); d.energy = 2.05 * np.pi; d.angle = np.radians(.6); d.color = (1, .93, .82); o = bpy.data.objects.new('해', d); s.collection.objects.link(o); a, e = np.radians(138.), np.radians(46.); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = mathutils.Vector((np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e))).to_track_quat('Z', 'Y')
    c = coll('카메라')
    for nm, p, q, lens in (('전경', (620, -560, 330), (60, 20, 60), 30), ('정문', (463, -219, 28.9), (400, -190, 33), 24), ('새벽벌도서관', (125, 200, 63), (171, 251, 70), 24), ('인문관', (205, -190, 52), (160, -131, 58), 24), ('넉넉한터', (420, -180, 44), (300, -160, 40), 28)):
        d = bpy.data.cameras.new(nm); d.lens = lens; d.clip_end = 6000; o = bpy.data.objects.new(nm, d); c.objects.link(o); o.location = p; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (mathutils.Vector(q) - mathutils.Vector(p)).to_track_quat('-Z', 'Y'); s.camera = s.camera or o
    s.render.engine = 'CYCLES'; s.cycles.samples = 64; s.cycles.use_denoising = True; s.view_settings.exposure = -.6; s.render.resolution_x, s.render.resolution_y = 1920, 1080
    print('블렌더 장면', len(bpy.data.objects), '물체', len(bpy.data.meshes), '메시', round(time.time() - t0, 1), 's', flush=True); return s
def mapshot(out):
    """앱 지도에 까는 항공사진: 위에서 똑바로 내려다본 직교 그림(1 m = 2 px)"""
    s = bpy.context.scene; d = bpy.data.cameras.new('지도'); d.type = 'ORTHO'; d.ortho_scale = X1 - X0; d.clip_end = 3000; o = bpy.data.objects.new('지도', d); s.collection.objects.link(o); o.location = ((X0 + X1) / 2, (Y0 + Y1) / 2, 900); s.camera = o
    s.render.resolution_x, s.render.resolution_y = int(X1 - X0) * 2, int(Y1 - Y0) * 2; s.cycles.samples = 16; s.cycles.max_bounces = 3; s.render.filepath = out; s.render.image_settings.file_format = 'PNG'; s.view_settings.exposure = -.35; bpy.ops.render.render(write_still=True); print('지도 사진', out)
if __name__ == '__main__':
    if sys.argv[1:2] == ['map']: build(); mapshot(f'{E}/ui/map_photo.png'); sys.exit()          # blend.py map
    out = sys.argv[1] if len(sys.argv) > 1 else f'{WORK}/out/campus.blend'; build(); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print(out, round(os.path.getsize(out) / 1e6, 1), 'MB')
