"""캠퍼스 전체를 블렌더 파일 하나로 모은다(바닥·건물·나무·소품·동네·하늘·카메라, 질감 포함).
앱에 들어가는 것과 같은 메시·배치를 읽는다. 같은 모양은 메시를 함께 써서 가볍다.
사용: blend.py [결과.blend] | blend.py map | blend.py inside <건물 번호> [결과.blend] (건물 하나를 안까지: 모든 층의 방·복도·계단·가구·문)"""
import sys, glob, time, io
from common import *
import bpy, mathutils, mats, trees
from PIL import Image
E = f'{WORK}/export'; TX = f'{WORK}/tex'; G = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]]); PAL = np.array(mats.PALETTE + [(1, 1, 1)] * 256)[:256]; M_ = {}; N_ = 1024; CLEAR = False          # CLEAR: 비치는 유리(건물 안을 볼 때)
TMP = f'{CACHE}/blend'; CARC = [tuple(float(v) for v in q.split(',')) for q in __import__('re').findall(r'vec3\(([^)]+)\)', next(l for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../godot/shaders/oprop.gdshaderinc')) if 'CARC[12]' in l).split('=', 1)[1])]          # 앱과 같은 차 색
def rd(f):
    b = open(f, 'rb').read(); n = int.from_bytes(b[:4], 'little'); h = json.loads(b[4:4 + n]); o = 4 + n; g = lambda k, d, w: np.frombuffer(b, d, count=h['arrays'][k][1] // 4, offset=o + h['arrays'][k][0]).reshape(-1, w); P = g('pos', '<f4', 3); return np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1), g('uv', '<f4', 2), g('col', '<f4', 4), g('idx', '<i4', 3)[:, ::-1]
def img(nm, data=False):
    """질감을 줄여 담는다"""
    p = f'{TMP}/{nm}.jpg'
    if nm in bpy.data.images: return bpy.data.images[nm]
    if not os.path.exists(p) or os.path.getmtime(p) < os.path.getmtime(f'{TX}/{nm}.png'): os.makedirs(TMP, exist_ok=True); im = Image.open(f'{TX}/{nm}.png').convert('RGB'); s = min(1, (N_ if not data else N_ // 2) / max(im.size)); im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS).save(p, quality=84)
    i = bpy.data.images.load(p); i.name = nm; i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; i.pack(); return i
def paint():
    """차 도장: 색은 물체마다(Object Color)"""
    if 'paint' not in M_:
        m = bpy.data.materials.new('차 도장'); m.use_nodes = True; t = m.node_tree; b = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); o = t.nodes.new('ShaderNodeObjectInfo'); t.links.new(o.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .32; b.inputs['Metallic'].default_value = .25; b.inputs['Coat Weight'].default_value = .7; b.inputs['Coat Roughness'].default_value = .06; M_['paint'] = m
    return M_['paint']
TINT = [tuple(float(v) for v in q.split(',')) for q in __import__('re').findall(r'vec3\(([^)]+)\)', next(l for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../godot/shaders/fac_core.gdshaderinc')) if 'TINT[8]' in l).split('=', 1)[1])]
def glass(g):
    """창 유리: 앱과 같은 색. 16 을 더한 것은 뒤가 막힌 유리판(층 사이)"""
    k = f'glass{g}'
    if k in M_: return M_[k]
    m = bpy.data.materials.new(f'유리 {g % 16}{" 막힘" if g >= 16 else ""}'); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); t = np.array(TINT[min(g % 16, 7)]); c = t * (.30 if g >= 16 else .10); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .05; b.inputs['IOR'].default_value = 1.75; b.inputs['Specular Tint'].default_value = (*(t ** .6), 1); m.diffuse_color = (*c, 1); M_[k] = m; return m
def mat(st, i):
    """질감 재질: 색 x 팔레트, 요철(R,G), 거칠기(B)"""
    if st == 'interior' and i == 254: return paint()
    if st == 'interior' and 60 <= i < 77: return mat('ground', i - 60)
    if i >= 1000: return glass(i - 1000)
    k = f'bay1_{i:03d}' if st == 'bay' else f'{"dec" if CLEAR else "odec"}_{i - 100:02d}' if st == 'interior' and 100 <= i < 255 else f'{st}_{i:02d}'
    if k in M_: return M_[k]
    nm = mats.SETS[st][i][0] if st in mats.SETS and i < len(mats.SETS[st]) else k; m = bpy.data.materials.new(f'{st} {nm}'); m.use_nodes = True; t = m.node_tree; n = t.nodes; L = t.links; b = next(q for q in n if q.type == 'BSDF_PRINCIPLED'); M_[k] = m
    if i == 255 and CLEAR: b.inputs['Base Color'].default_value = (.8, .9, .88, 1); b.inputs['Roughness'].default_value = .02; b.inputs['Alpha'].default_value = .16; m.diffuse_color = (.6, .8, .85, .3); return m
    if i == 255: b.inputs['Base Color'].default_value = (.02, .03, .035, 1); b.inputs['Roughness'].default_value = .04; m.diffuse_color = (.05, .08, .1, 1); return m
    if not os.path.exists(f'{TX}/{k}_a.png'): b.inputs['Base Color'].default_value = (.5, .5, .5, 1); return m
    a = n.new('ShaderNodeTexImage'); a.image = img(f'{k}_a'); v = n.new('ShaderNodeAttribute'); v.attribute_name = 'tint'; x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; c = [q for q in x.inputs if q.type == 'RGBA']; L.new(a.outputs[0], c[0]); L.new(v.outputs['Color'], c[1]); L.new([q for q in x.outputs if q.type == 'RGBA'][0], b.inputs['Base Color'])
    if os.path.exists(f'{TX}/{k}_n.png'): d = n.new('ShaderNodeTexImage'); d.image = img(f'{k}_n', True); s = n.new('ShaderNodeSeparateColor'); j = n.new('ShaderNodeCombineColor'); j.inputs[2].default_value = 1; w = n.new('ShaderNodeNormalMap'); w.inputs['Strength'].default_value = .8; L.new(d.outputs[0], s.inputs[0]); L.new(s.outputs[0], j.inputs[0]); L.new(s.outputs[1], j.inputs[1]); L.new(j.outputs[0], w.inputs['Color']); L.new(w.outputs[0], b.inputs['Normal']); L.new(s.outputs[2], b.inputs['Roughness'])
    return m
def leafmat(i):
    k = f'leaf{i}'
    if k in M_: return M_[k]
    m = bpy.data.materials.new(f'잎 {i}'); m.use_nodes = True; t = m.node_tree; b = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); M_[k] = m; p = f'{TX}/leaf_{i:02d}.png'; a = t.nodes.new('ShaderNodeTexImage'); I = bpy.data.images.load(p); I.scale(512, 512) if I.size[0] > 512 else None; I.pack(); a.image = I; t.links.new(a.outputs[0], b.inputs['Base Color']); t.links.new(a.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .6; return m
def glow(nm, col, e, tex=None):
    """빛나는 재질(등, 켜진 화면)"""
    if nm in M_: return M_[nm]
    m = bpy.data.materials.new(nm); m.use_nodes = True; t = m.node_tree; b = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = e; M_[nm] = m
    if tex: a = t.nodes.new('ShaderNodeTexImage'); a.image = img(tex); t.links.new(a.outputs[0], b.inputs['Emission Color'])
    return m
def inmesh(nm, P, U, C, F, row, H=None):
    """실내 메시: 건물마다 다른 마감(팔레트 자리)을 풀고, 등과 화면은 빛나게. H: 천장 높이(문보다 위쪽만 늘인다)"""
    C = C.copy(); q = np.round(C * 255).astype(int); tint = PAL[q[:, 3]].copy()
    for n, i in mats.SLOT.items():
        k = q[:, 3] == i; c, l = mats.slotval(n, row % 4, row // 4); tint[k] = c
        if l: C[k & (q[:, 0] < 100), 0] = mats.IDX['interior'][l] / 255.
    if H: P = P.copy(); k = P[:, 2] > 2.2; P[k, 2] = 2.2 + (P[k, 2] - 2.2) * (H - 2.2) / .5
    me = mesh(nm, P, U, C, F, 'interior', tint=tint); fl = q[F][:, 0, 1]
    for g, m in ((2, lambda i: glow('등', (1., .96, .9), 6.)), (3, lambda i: glow(f'화면 {i}', (1, 1, 1), 1.2, f'dec_{i - 100:02d}_a' if i >= 100 and os.path.exists(f'{TX}/dec_{i - 100:02d}_a.png') else None))):
        k = np.nonzero(fl == g)[0]
        for i in np.unique(q[F[k]][:, 0, 0]) if len(k) else []:
            x = m(int(i)); j = me.materials.find(x.name)
            if j < 0: me.materials.append(x); j = len(me.materials) - 1
            for f in k[q[F[k]][:, 0, 0] == i]: me.polygons[int(f)].material_index = j
    return me
def mesh(nm, P, U, C, F, st, leaf=False, tint=None):
    P = np.asarray(P, 'f4'); F = np.asarray(F, np.int32); q = np.round(C * 255).astype(int); fa = q[F]; ly = fa[:, 0, 0]
    if not leaf and st in ('ground', 'facade'): ly = np.where((C[F][:, :, 2].mean(1) > .5) & (ly != 255), fa[:, 0, 1], ly)
    if not leaf and st == 'interior': ly = np.where(fa[:, 0, 3] == 220, 254, ly)
    if not leaf and st == 'facade' and not CLEAR: ly = np.where(ly == 255, 1000 + fa[:, 0, 1], ly)
    if st == 'bay': ly = fa[:, 0, 0] + 256 * fa[:, 0, 3]          # 멀리 보이는 칸 그림: 모듈 번호가 두 바이트
    ids, mi = np.unique(ly, return_inverse=True); me = bpy.data.meshes.new(nm); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32)); me.polygons.foreach_set('material_index', mi.astype(np.int32).ravel())
    if st == 'interior' and not leaf: z = np.array([mats.SIZE['interior'].get(x[0], 1.) for x in mats.SETS['interior']] + [1.] * 300); z[60:77] = [x[2] for x in mats.SETS['ground']]; U = U / z[np.clip(q[:, 0], 0, 299)][:, None]      # 소품 UV 는 미터
    u = me.uv_layers.new(name='UV'); u.data.foreach_set('uv', np.asarray(U, 'f4')[F].ravel())
    if not leaf: a = me.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); c = np.ones((len(P), 4), 'f4'); c[:, :3] = np.clip(np.where((q[:, 0] == 255)[:, None], 1., (PAL[np.clip(q[:, 3], 0, 255)] if tint is None else tint) if st != 'bay' else 1.), 0, 2); a.data.foreach_set('color', c.ravel())
    for i in ids: me.materials.append(leafmat(int(i)) if leaf else mat(st, int(i)))
    me.update(); me.validate(); return me
def simple(k, col, rough, alpha=1., bump=0., trans=0.):
    if k in M_: return M_[k]
    m = bpy.data.materials.new(k); m.use_nodes = True; t = m.node_tree; b = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Alpha'].default_value = alpha; m.diffuse_color = (*col, alpha); M_[k] = m
    if bump: w = t.nodes.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 3.2; w.inputs['Detail'].default_value = 3.; u = t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .1; g = t.nodes.new('ShaderNodeNewGeometry'); t.links.new(g.outputs['Position'], w.inputs['Vector']); t.links.new(w.outputs[0], u.inputs['Height']); t.links.new(u.outputs[0], b.inputs['Normal'])
    return m
def slots_(nm, P, C, F, key, mk):
    """삼각형마다 key 로 재질을 나눈 메시(그물·유리·물, 노면 표시)"""
    F = np.asarray(F, np.int32); q = np.round(C * 255).astype(int)[F[:, 0]]; ks, mi = np.unique(key(q), axis=0, return_inverse=True); me = bpy.data.meshes.new(nm); me.from_pydata(np.asarray(P, float).tolist(), [], F.tolist()); [me.materials.append(mk(*[int(v) for v in np.atleast_1d(k)])) for k in ks]; me.polygons.foreach_set('material_index', np.asarray(mi, np.int32).ravel()); me.update(); return me
def netmesh(nm, P, U, C, F):
    """비치는 소품: 7 유리, 8~10 그물, 11 못, 12 개울"""
    def mk(f, p):
        c = np.clip(PAL[p], 0, 1)
        return simple('물 고인', (.012, .02, .016), .03, .62, .10) if f == 11 else simple('물 흐르는', (.02, .028, .024), .04, .5, .45) if f == 12 else simple('맑은 유리', (.55, .68, .66), .02, .22) if f == 7 else simple(f'그물 {f} {p}', tuple(float(v) for v in c), .8, .16 if f != 10 else .35)
    return slots_(nm, P, C, F, lambda q: q[:, [1, 3]], mk)
def markmesh(nm, P, U, C, F):
    """노면 표시: 색 면은 그대로, 글자판 조각은 흰 바탕 질감"""
    me = slots_(nm, P, C, F, lambda q: np.where(q[:, :1] < 100, [0, 0], q[:, :2] * [1, 1]) * 256 + np.where(q[:, :1] < 100, q[:, 3:4], 0), lambda a, b: simple(f'노면 색 {a % 256}', tuple(float(v) for v in np.clip(PAL[a % 256] * .52, 0, 1)), .7) if a < 256 * 100 else decal(a // 256 - 100, b // 256)); u = me.uv_layers.new(name='UV'); u.data.foreach_set('uv', np.asarray(U, 'f4')[np.asarray(F)].ravel()); return me
def decal(i, f):
    k = f'노면 그림 {i} {f}'
    if k in M_: return M_[k]
    m = simple(k, (1, 1, 1), .7); t = m.node_tree; b = next(q for q in t.nodes if q.type == 'BSDF_PRINCIPLED'); a = t.nodes.new('ShaderNodeTexImage'); a.image = img(f'odec_{i:02d}_a'); t.links.new(a.outputs[0], b.inputs['Base Color'])
    if f == 1: t.links.new(a.outputs[0], b.inputs['Alpha'])
    return m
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
        D = rd(f'{E}/oprop/{nm.removeprefix("pk_")}.bin'); R = PD[int(a):int(a) + int(n)]; W = mats4(R)
        if nm in ('totem', 'plate'):                               # 건물 이름: 인스턴스마다 이름표 칸이 다르다
            P, U, C, F = D; k = np.round(C[:, 1] * 255) == 7
            for M, i in zip(W, np.round(R[:, 14]).astype(int)): u, q = U.copy(), C.copy(); j = i % 22; q[k, 0] = (100 + i // 22) / 255.; u[k] = np.c_[(j % 2 + np.clip(U[k, 0], .003, .997)) * .5, 1 - (j // 2 + 1 - np.clip(U[k, 1], .01, .99)) / 11.]; put(mesh(f'소품 {nm} {i}', P, u, q, F, 'interior'), c, M)
            continue
        me = mesh('소품 ' + nm, *D, 'interior')
        for M, r in zip(W, R): o = put(me, c, M); o.color = (*CARC[int(r[14] + .5) % 12], 1) if nm.startswith('car') else (1, 1, 1, 1)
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
def inside(k):
    """건물 k 하나: 겉과 모든 층의 안. 가구가 많은 건물도 물체 수천 개면 된다"""
    global CLEAR
    CLEAR = True; t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.unit_settings.system = 'METRIC'; J = json.load(open(f'{E}/fac/bld.json')); KJ = {v['id']: q for q, v in json.load(open(f'{E}/kit.json')).items()}; B = open(f'{E}/fac/inst.dat', 'rb').read(); b = J[k]; I = json.load(open(f'{E}/int/inter.json'))[k]; D = np.fromfile(f'{E}/int/inter.dat', '<f4').reshape(-1, 16); MD = json.load(open(f'{E}/int/int.json')); H = b['H']; row = int(I['row']); Hc = 2.7 + (H - 3.6) * .6; K = {}
    c = coll('겉')
    for f in glob.glob(f'{E}/fac/s_{k}.bin'): put(mesh(os.path.basename(f)[:-4], *rd(f), 'facade'), c)
    for q, off, n in b['inst']:
        me = mesh('칸 ' + KJ[q], *rd(f'{E}/kit/{KJ[q]}.bin'), 'facade'); [put(me, c, M) for M in mats4(np.frombuffer(B, '<f4', n * 16, off).reshape(n, 16))]
    def get(g):
        if g not in K:
            a, n = g[0], g[2:]; f = f'{E}/kit/in_{n}.bin' if a == 'i' else f'{E}/int/{a}_{n}.bin'
            if not os.path.exists(f): f = f'{E}/kit/in_{n.rsplit("_", 1)[0]}_win.bin'
            P, U, C, F = rd(f); C = C.copy(); C[:, 0] = 1. if n.endswith('_p') else C[:, 0]; K[g] = inmesh(g, P, U, C, F, row, Hc if a in 'mf' and MD[n]['zs'] == 0 else None)
        return K[g]
    def groups(L, c):
        for g, a, n in L:
            for M in mats4(D[int(a):int(a) + int(n)]):
                if g[0] in 'mf' and MD[g[2:]]['zs'] == 0: M[2, 2] = 1.
                put(get(g), c, M)
    for q, R in sorted(I['floors'].items(), key=lambda r: int(r[0])):
        i = int(q); z = b['z0'] + i * H; cf = coll(f'{i + 1}층' if i >= 0 else f'지하 {-i}층'); f = f'{E}/int/c_{k}_{i}.bin'
        if R.get('mesh') and os.path.exists(f): put(inmesh(f'복도 {i}', *rd(f), row), cf, mathutils.Matrix.Translation((0, 0, z)))
        groups(R['g'], cf)
        for r in R['rooms']: groups(r['g'], cf)
        for h in R['halls']:
            groups(h['g'], cf); X, Y, O = np.array(h['X']), np.array(h['Y']), np.array(h['O'])
            for p in MD[h['m']].get('pl', []):
                a = np.radians(p[3]); ex = (X * np.cos(a) + Y * np.sin(a)) * p[5]; ey = (Y * np.cos(a) - X * np.sin(a)) * p[5]; o = O[:2] + X * p[1] + Y * p[2]; M = np.eye(4); M[:2, 0] = ex; M[:2, 1] = ey; M[2, 2] = p[5]; M[:3, 3] = [*o, O[2] + p[4]]; put(get('p:' + p[0]), cf, M)
        for d in R['doors']:                                                # 닫힌 문짝: x y  ox oy  ix iy  폭 높이 종류 경첩
            ty = int(d[8]); nm = 'abgx'[ty]; two = ty == 3 or int(d[9]) == 0; w = d[6]; lw = w / 2 if two else w; ox, iy = np.array(d[2:4]), np.array(d[4:6]); sc = lw / dict(a=.95, b=.80, g=.80, x=.95)[nm]
            for sg in ((-1, 1) if two else (-1 if d[9] < 0 else 1,)):       # 문짝 메시는 경첩이 원점, 오른쪽 짝은 180도 돌린다
                M = np.eye(4); M[:2, 0] = -ox * sg * sc; M[:2, 1] = -iy * sg; M[:2, 3] = np.array(d[:2]) + ox * sg * w / 2; M[2, 3] = z; [put(get('l:' + v), cf, M) for v in ([nm, nm + '_p'] if nm in 'gx' else [nm])]
        for e in I['evs']:                                                  # 승강기 문
            ox, iy = np.array(e['X'][:2]), np.array(e['Y'][:2]); ox, iy, c0 = ox / np.hypot(*ox), iy / np.hypot(*iy), np.array(e['O'][:2]) + ox * 2.
            for sg in (-1, 1): M = np.eye(4); M[:2, 0] = -ox * sg; M[:2, 1] = -iy * sg; M[:2, 3] = c0 + iy * .08 + ox * sg * .475; M[2, 3] = z; put(get('l:e'), cf, M)
    w = bpy.data.worlds.new('하늘'); s.world = w; w.use_nodes = True; b_ = next(q for q in w.node_tree.nodes if q.type == 'BACKGROUND'); b_.inputs[0].default_value = (.55, .7, 1, 1); b_.inputs[1].default_value = .9; d = bpy.data.lights.new('해', 'SUN'); d.energy = 2.05 * np.pi; o = bpy.data.objects.new('해', d); s.collection.objects.link(o); a, e = np.radians(138.), np.radians(46.); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = mathutils.Vector((np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e))).to_track_quat('Z', 'Y')
    s.render.engine = 'CYCLES'; s.cycles.samples = 64; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 1920, 1080; print('건물', k, b.get('name'), len(bpy.data.objects), '물체', round(time.time() - t0, 1), 's', flush=True); return s, I, b
def cam(s, nm, p, yaw, pitch=0., lens=18):
    d = bpy.data.cameras.new(nm); d.lens = lens; d.clip_start = .05; d.clip_end = 6000; o = bpy.data.objects.new(nm, d); s.collection.objects.link(o); o.location = p; o.rotation_euler = (np.radians(90 + pitch), 0, -np.radians(yaw)); s.camera = o; return o
def mapshot(out):
    """앱 지도에 까는 항공사진: 위에서 똑바로 내려다본 직교 그림(1 m = 2 px)"""
    s = bpy.context.scene; d = bpy.data.cameras.new('지도'); d.type = 'ORTHO'; d.ortho_scale = X1 - X0; d.clip_end = 3000; o = bpy.data.objects.new('지도', d); s.collection.objects.link(o); o.location = ((X0 + X1) / 2, (Y0 + Y1) / 2, 900); s.camera = o
    s.render.resolution_x, s.render.resolution_y = int(X1 - X0) * 2, int(Y1 - Y0) * 2; s.cycles.samples = 16; s.cycles.max_bounces = 3; s.render.filepath = out; s.render.image_settings.file_format = 'PNG'; s.view_settings.exposure = .45; s.render.film_transparent = True; bpy.ops.render.render(write_still=True); print('지도 사진', out)
if __name__ == '__main__':
    if sys.argv[1:2] == ['map']: build(); mapshot(f'{E}/ui/map_photo.png'); sys.exit()          # blend.py map
    if sys.argv[1:2] == ['inside']:
        k = sys.argv[2]; out = sys.argv[3] if len(sys.argv) > 3 else f'{WORK}/out/inside_{k}.blend'; s, I, b = inside(k); R = I['floors'].get('0') or next(iter(I['floors'].values())); r = (R['halls'] or R['rooms'])[0]; q = np.mean(r['q'], 0); cam(s, '안', (*q, r['O'][2] + 1.6), np.degrees(np.arctan2(r['X'][0], r['X'][1]))); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print(out, round(os.path.getsize(out) / 1e6, 1), 'MB'); sys.exit()
    out = sys.argv[1] if len(sys.argv) > 1 else f'{WORK}/out/campus.blend'; build(); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print(out, round(os.path.getsize(out) / 1e6, 1), 'MB')
