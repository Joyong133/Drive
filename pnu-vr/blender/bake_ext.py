"""야외 조명 베이크(Cycles): 바닥 = 위에서 본 직교 렌더, 옥상 = 같은 방식, 외벽 = 아틀라스 베이크.
사용: bake_ext.py <ground|roof|wall|all> [축소배율] [샘플]
      bake_ext.py patch 1 48 <x0> <y0> <x1> <y1>   (바닥의 그 네모만 다시. lmpack.py patch 가 붙인다)"""
import sys, pickle, glob, time
from common import *
import bpy, mats, trees, kit
from meshlib import *
X = {}; ARG = sys.argv[1:]; WHAT = ARG[0] if ARG else 'all'; SC = float(ARG[1]) if len(ARG) > 1 else 1.; SPP = int(ARG[2]) if len(ARG) > 2 else 48
SUN_AZ, SUN_EL = 138., 46.; SUN_L = 2.05; AW, AH, CELL = LMW, LMH, LMC
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = SPP; c.use_adaptive_sampling = False; c.max_bounces = 4; c.diffuse_bounces = 3; c.glossy_bounces = 0; c.transmission_bounces = 0; c.transparent_max_bounces = 2; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 6; c.use_denoising = False
    s.render.threads_mode = 'AUTO'; s.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); s.world = w
    if w.node_tree is None: w.use_nodes = True
    n = w.node_tree; n.nodes.clear(); o = n.nodes.new('ShaderNodeOutputWorld'); b = n.nodes.new('ShaderNodeBackground'); t = n.nodes.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(f'{CACHE}/sky_bake.hdr'); m = n.nodes.new('ShaderNodeMapping'); g = n.nodes.new('ShaderNodeTexCoord'); n.links.new(g.outputs['Generated'], m.inputs[0]); n.links.new(m.outputs[0], t.inputs[0]); n.links.new(t.outputs[0], b.inputs[0]); n.links.new(b.outputs[0], o.inputs[0]); X['bg'] = b
    d = bpy.data.lights.new('sun', 'SUN'); d.energy = SUN_L * np.pi; d.angle = np.radians(.6); d.color = (1, .93, .82); L = bpy.data.objects.new('sun', d); s.collection.objects.link(L); a, e = np.radians(SUN_AZ), np.radians(SUN_EL); import mathutils; v = mathutils.Vector((np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e))); L.rotation_mode = 'QUATERNION'; L.rotation_quaternion = v.to_track_quat('Z', 'Y'); X['sun'] = L
    m = bpy.data.materials.new('vc'); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); o = n.nodes.new('ShaderNodeOutputMaterial'); b = n.nodes.new('ShaderNodeBsdfDiffuse'); a = n.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'alb'; lp = n.nodes.new('ShaderNodeLightPath'); mx = n.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; ci = [i for i in mx.inputs if i.type == 'RGBA']; ci[1].default_value = (1, 1, 1, 1); n.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); n.links.new(a.outputs['Color'], ci[0]); n.links.new([q for q in mx.outputs if q.type == 'RGBA'][0], b.inputs['Color']); n.links.new(b.outputs[0], o.inputs[0]); X['vc'] = m; X['bnode'] = b; return s
def mesh(nm, P, F, alb=None, uv=None, link=True):
    """F: (m,3) 또는 (m,4). alb: 정점 색"""
    F = np.asarray(F, np.int32); k = F.shape[1]; me = bpy.data.meshes.new(nm); me.vertices.add(len(P)); me.vertices.foreach_set('co', np.asarray(P, 'f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32))
    try: me.polygons.foreach_set('loop_total', np.full(len(F), k, np.int32))
    except Exception: pass
    if alb is not None: a = me.attributes.new('alb', 'FLOAT_COLOR', 'POINT'); al = np.ones((len(P), 4), 'f4'); al[:, :3] = alb; a.data.foreach_set('color', al.ravel())
    if uv is not None: l = me.uv_layers.new(name='lm'); l.data.foreach_set('uv', np.asarray(uv, 'f4').ravel())
    me.materials.append(X['vc']); me.update(); o = bpy.data.objects.new(nm, me)
    if link: bpy.context.scene.collection.objects.link(o)
    return o
def albedo(col, st):
    A = np.array([x[3]['tint'] for x in mats.SETS[st]] + [(0, 0, 0)] * 300)[:256]; A[255] = (.10, .11, .12); PAL = np.array(mats.PALETTE + [(1, 1, 1)] * 256)[:256]; a = np.round(col[:, 0] * 255).astype(int); b = np.round(col[:, 1] * 255).astype(int); w = col[:, 2:3]; p = np.round(col[:, 3] * 255).astype(int); g = a == 255; r = A[a] * (1 - w) + A[np.where(g, 255, b)] * w; r = np.where(g[:, None], A[255], r * PAL[np.where(g, 0, p)]); return np.clip(r, 0, .9)
def readbin(f):
    b = open(f, 'rb').read(); n = int.from_bytes(b[:4], 'little'); h = json.loads(b[4:4 + n]); o = 4 + n; g = lambda k, d, w: np.frombuffer(b, d, count=h['arrays'][k][1] // 4, offset=o + h['arrays'][k][0]).reshape(-1, w); P = g('pos', '<f4', 3); return dict(pos=np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1), col=g('col', '<f4', 4), idx=g('idx', '<i4', 3)[:, ::-1])
def merge(D): P = []; I = []; n = 0; [(P.append(p), I.append(i + n), n := n + len(p)) if False else None for p, i in ()]; return P, I
def cat(L):
    P, I, C = [], [], []; n = 0
    for d, c in L: P.append(d['pos']); I.append(d['idx'] + n); C.append(c); n += len(d['pos'])
    return np.concatenate(P), np.concatenate(I), np.concatenate(C)
def inst(me, M, nm, coll):
    """점 인스턴싱 대신 객체 복제(메시 공유)"""
    import mathutils
    for k, m in enumerate(M): o = bpy.data.objects.new(f'{nm}{k}', me); o.matrix_world = mathutils.Matrix(m.tolist()); coll.objects.link(o)
def scene():
    s = reset(); t0 = time.time(); E = f'{WORK}/export'; g = pickle.load(open(f'{CACHE}/ground.pkl', 'rb'))
    P, I, C = cat([(d, albedo(d['col'], 'ground')) for d in g['ch'].values()]); X['ground'] = [mesh('ground', P, I, C)]; F = [(d, albedo(d['col'], 'facade') * 0 + .3) for d in g['met'].values()]; P, I, C = cat(F); X['ground'].append(mesh('met', P, I, C))
    X['bcol'] = bpy.data.collections.new('b'); s.collection.children.link(X['bcol']); X['tcol'] = bpy.data.collections.new('t'); s.collection.children.link(X['tcol'])
    def opaque(d): r, g = (np.round(d['col'][d['idx'][:, 0], q] * 255) for q in (0, 1)); return dict(d, idx=d['idx'][(r < 255) | (g >= 16)])      # 비치는 유리는 그늘을 만들지 않는다(뒤쪽 벽과 방이 까매지는 것 방지)
    P, I, C = cat([(opaque(d), albedo(d['col'], 'facade')) for d in (readbin(f) for f in glob.glob(f'{E}/fac/s_*.bin') + glob.glob(f'{E}/fac/ts_*.bin'))]); o = mesh('stat', P, I, C, link=False); X['bcol'].objects.link(o)
    L = []                                                    # 동네 LOD1: 칸 텍스처 평균색
    for f in glob.glob(f'{E}/fac/tl_*.bin'): d = readbin(f); L.append((d, np.full((len(d['pos']), 3), .32)))
    P, I, C = cat(L); o = mesh('town', P, I, C, link=False); X['bcol'].objects.link(o)
    J = json.load(open(f'{E}/fac/bld.json')); B = open(f'{E}/fac/inst.dat', 'rb').read(); X['inst'] = {}
    for k, b in J.items():
        for q, off, n in b['inst']: X['inst'].setdefault(q, []).append(np.frombuffer(B, '<f4', n * 16, off).reshape(n, 16))
    KJ = json.load(open(f'{E}/kit.json')); X['kit'] = {v['id']: (k, v, readbin(f'{E}/kit/{k}.bin')) for k, v in KJ.items()}; G = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])     # 고도->블렌더
    for q, R in X['inst'].items():
        R = np.concatenate(R); X['inst'][q] = R; d = X['kit'][q][2]; me = mesh(f'k{q}', d['pos'], d['idx'], albedo(d['col'], 'facade'), link=False).data; M = np.tile(np.eye(4), (len(R), 1, 1)); M[:, :3] = R[:, :12].reshape(-1, 3, 4); inst(me, G @ M @ G.T, f'k{q}_', X['bcol'])
    L = [readbin(f) for f in sorted(glob.glob(f'{E}/far/b_*.bin')) if int(f[-6:-4]) < 12]; P, I, C = cat([(d, np.full((len(d['pos']), 3), .36)) for d in L]); o = mesh('far', P, I, C, link=False); X['bcol'].objects.link(o); d = readbin(f'{E}/far/g.bin'); k = (np.abs(d['pos'][:, :2]) < 1500).all(1)[d['idx']].all(1); X['ground'].append(mesh('farg', d['pos'], d['idx'][k], np.full((len(d['pos']), 3), .13))); X['ground'][-1].visible_camera = False
    PJ = json.load(open(f'{E}/oprop/place.json')); PD = np.fromfile(f'{E}/oprop/place.dat', '<f4').reshape(-1, 16)      # 차·소품·시계탑: 바닥에 닿은 그림자
    for nm, (a, n) in PJ.items():
        if nm in ('tnetn', 'goaln', 'sgoaln') or nm.startswith(('ban', 'pk_')): continue
        d = readbin(f'{E}/oprop/{nm}.bin'); me = mesh('o_' + nm, d['pos'], d['idx'], np.full((len(d['pos']), 3), .22), link=False).data; M = np.tile(np.eye(4), (int(n), 1, 1)); M[:, :3] = PD[int(a):int(a) + int(n), :12].reshape(-1, 3, 4); inst(me, G @ M @ G.T, f'o_{nm}_', X['tcol'])
    T = np.load(f'{CACHE}/plants.npz'); T = {k: np.concatenate([T[k], np.load(f'{CACHE}/farplants.npz')[k]]) for k in ('t', 'p', 's', 'a')}
    for t, sn in enumerate(trees.SN):
        z = np.load(f'{CACHE}/prox_{sn}.npz'); q = z['q']; n = len(q); P = np.concatenate([q.reshape(-1, 3), z['bv']]); F = np.concatenate([np.stack([np.arange(n) * 4, np.arange(n) * 4 + 1, np.arange(n) * 4 + 2], 1), np.stack([np.arange(n) * 4, np.arange(n) * 4 + 2, np.arange(n) * 4 + 3], 1), z['bi'] + n * 4]); C = np.concatenate([np.tile(z['col'], (n * 4, 1)), np.full((len(z['bv']), 3), .13)]); me = mesh(sn, P, F, C, link=False).data; k = T['t'] == t
        c, w = np.cos(T['a'][k]) * T['s'][k], np.sin(T['a'][k]) * T['s'][k]; M = np.zeros((k.sum(), 4, 4)); M[:, 0, 0] = c; M[:, 0, 1] = -w; M[:, 1, 0] = w; M[:, 1, 1] = c; M[:, 2, 2] = T['s'][k]; M[:, :3, 3] = T['p'][k]; M[:, 3, 3] = 1; inst(me, M, sn, X['tcol'])
    print('scene', round(time.time() - t0, 1), 's objects', len(bpy.data.objects), flush=True); return s
def light(sky, sun): X['bg'].inputs['Strength'].default_value = float(sky); X['sun'].hide_render = not sun
def ortho(s, W, H, nm, spp, bounces=3, denoise=False):
    """위에서 내려다본 조도(카메라 광선에는 흰 재질)"""
    if 'cam' not in X: c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.clip_end = 2000; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; X['cam'] = o; o.location = ((X0 + X1) / 2, (Y0 + Y1) / 2, 900); o.rotation_euler = (0, 0, 0)
    X['cam'].data.ortho_scale = max(X1 - X0, Y1 - Y0); s.render.resolution_x, s.render.resolution_y = W, H; s.render.resolution_percentage = 100; c = s.cycles; c.samples = max(1, int(spp)); c.max_bounces = c.diffuse_bounces = bounces; c.use_denoising = denoise; s.render.film_transparent = True
    q = s.render.image_settings; q.file_format = 'OPEN_EXR'; q.color_depth = '16'; q.color_mode = 'RGBA'; s.render.filepath = f'{CACHE}/lm_{nm}.exr'; t = time.time(); bpy.ops.render.render(write_still=True); print(nm, W, H, spp, round(time.time() - t, 1), 's', flush=True)
def camvis(o, v): o.visible_camera = v
def ground(s, roof=False):
    W = int(4096 * SC) if not roof else int(2048 * min(1, SC * 2)); H = int(round(W * (Y1 - Y0) / (X1 - X0)))
    for o in X['tcol'].objects: camvis(o, False)
    for o in X['bcol'].objects: camvis(o, roof)
    n = 'roof' if roof else 'ground'; w2, h2 = (W, H) if roof else (W // 2, H // 2)
    light(1, False); ortho(s, W, H, f'{n}_sky', SPP, 3, True); light(0, True); ortho(s, W, H, f'{n}_sun', max(12, SPP // 3), 0); ortho(s, w2, h2, f'{n}_sund', max(12, SPP // 3), 0); ortho(s, w2, h2, f'{n}_sunt', SPP, 3)
def patch(s, x0, y0, x1, y1):
    """소품이나 덤불이 바뀐 네모만 다시 굽는다. 네모는 32 화소 격자에 맞춘다"""
    k = 4096 / (X1 - X0) / 32; H = int(round(4096 * (Y1 - Y0) / (X1 - X0))); a, c = int(np.floor((x0 - X0) * k)) * 32, int(np.ceil((x1 - X0) * k)) * 32; b, d = int(np.floor((Y1 - y1) * k)) * 32, int(np.ceil((Y1 - y0) * k)) * 32; r = s.render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = a / 4096, c / 4096, 1 - d / H, 1 - b / H; json.dump([a, b, c, d], open(f'{CACHE}/lm_patch.json', 'w'))
    for o in X['tcol'].objects: camvis(o, False)
    for o in X['bcol'].objects: camvis(o, False)
    light(1, False); ortho(s, 4096, H, 'patch_sky', SPP, 3, True); light(0, True); ortho(s, 4096, H, 'patch_sun', max(12, SPP // 3), 0); ortho(s, 2048, H // 2, 'patch_sund', max(12, SPP // 3), 0); ortho(s, 2048, H // 2, 'patch_sunt', SPP, 3)
def wallmesh():
    """외벽 베이크용 표면: 큰 벽면 -> 칸 모듈 앞면(튀어나온 것이 나중)"""
    out = pickle.load(open(f'{CACHE}/faclm.pkl', 'rb')); P, U, F, PR = [], [], [], []; n = 0
    for w in out['walls']:
        bid, x, y, R, z0, H, nf = w[:7]; c = w[7] if len(w) > 7 else CELL; a, b, nn = np.array(R[0][0]), np.array(R[-1][1]), np.array(R[0][2]); o = nn * .012; z1 = z0 + nf * H; q = np.array([[*(a + o), z0], [*(b + o), z0], [*(b + o), z1], [*(a + o), z1]]); W = len(R) * c; h = nf * c; P.append(q); U.append(np.array([(x, y), (x + W, y), (x + W, y + h), (x, y + h)], float)); PR.append(-1.)
    P = np.concatenate(P); U = np.concatenate(U); Fq = np.arange(len(P)).reshape(-1, 4); T3 = np.concatenate([Fq[:, [0, 1, 2]], Fq[:, [0, 2, 3]]]); pr = np.full(len(T3), -1.); LP, LU, LF, LR = [P], [U], [T3], [pr]; n = len(P); G = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])
    for q, R in X['inst'].items():
        nm, info, d = X['kit'][q]; p = d['pos']; t = d['idx']; nr = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-12; dep = -p[t][:, :, 1].max(1); k = (nr[:, 1] < -.7) & (dep > -.004); t = t[k]; dep = dep[k]; V = p[t].reshape(-1, 3).copy(); V[:, 1] -= .012
        for h in info['holes']: V = np.concatenate([V, np.array([(h[0], -.012, h[2]), (h[1], -.012, h[2]), (h[1], -.012, h[3]), (h[0], -.012, h[2]), (h[1], -.012, h[3]), (h[0], -.012, h[3])])]); dep = np.r_[dep, .001, .001]
        uv = np.stack([np.clip(V[:, 0] / info['bw'], 0, 1), np.clip(V[:, 2] / 3.6, 0, 1)], 1); Vg = V @ G.T.T if False else np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1); M = R[:, :12].reshape(-1, 3, 4); Q = np.einsum('nij,vj->nvi', M[:, :, :3], Vg) + M[:, None, :, 3]; Q = np.stack([Q[..., 0], -Q[..., 2], Q[..., 1]], -1); UU = R[:, None, 12:14] * 4 + uv[None] * CELL
        m = Q.shape[0] * Q.shape[1]; LP.append(Q.reshape(-1, 3)); LU.append(UU.reshape(-1, 2)); LF.append(np.arange(m).reshape(-1, 3) + n); LR.append(np.tile(dep, len(R))); n += m
    P, U, F, pr = map(np.concatenate, (LP, LU, LF, LR)); o = np.argsort(pr, kind='stable'); F = F[o]; return P, F, U / [AW, AH]
def wall(s):
    P, F, U = wallmesh(); print('wall faces', len(F), flush=True); o = mesh('wall', P, F, np.full((len(P), 3), .5), U[F].reshape(-1, 2)); W, H = int(AW * SC), int(AH * SC)
    for q in X['bcol'].objects: q.visible_camera = True
    for q in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow', 'visible_volume_scatter', 'visible_camera'): setattr(o, q, False)      # 굽는 판끼리 겹친 곳이 서로를 가려 까만 점이 생기는 것 방지
    m = bpy.data.materials.new('bake'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); so = t.nodes.new('ShaderNodeOutputMaterial'); b = t.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs['Color'].default_value = (.45, .44, .42, 1); t.links.new(b.outputs[0], so.inputs[0]); im = t.nodes.new('ShaderNodeTexImage'); o.data.materials.clear(); o.data.materials.append(m); t.nodes.active = im
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o; r = s.render.bake; r.margin = 3; r.use_clear = True
    for nm, sky, sun, pf, spp in (('sky', 1, False, {'DIRECT', 'INDIRECT'}, SPP), ('bounce', 0, True, {'INDIRECT'}, SPP), ('sun', 0, True, {'DIRECT'}, max(16, SPP // 3))):
        light(sky, sun); I = bpy.data.images.new(nm, W, H, alpha=False, float_buffer=True); im.image = I; s.cycles.samples = spp; r.use_pass_direct = 'DIRECT' in pf; r.use_pass_indirect = 'INDIRECT' in pf; r.use_pass_color = False; k = time.time(); bpy.ops.object.bake(type='DIFFUSE', pass_filter=pf, margin=3, use_clear=True); a = np.empty(W * H * 4, 'f4'); I.pixels.foreach_get(a); np.save(f'{CACHE}/lm_wall_{nm}.npy', a.reshape(H, W, 4)[:, :, :3].astype('f2')); print('wall', nm, round(time.time() - k, 1), 's', flush=True)
if __name__ == '__main__':
    s = scene()
    if WHAT in ('ground', 'all'): ground(s)
    if WHAT == 'patch': patch(s, *map(float, ARG[3:7]))
    if WHAT in ('roof', 'all'): ground(s, True)
    if WHAT in ('wall', 'all'): wall(s)
