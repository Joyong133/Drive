"""지하주차장 조명 베이크(Cycles): 바닥과 천장은 그림으로, 나머지는 정점마다. ground.py 다음, export_ground.py 앞에서 돌린다.
cache/park_v.npz = 정점 빛, export/park_l.png(바닥) park_c.png(천장) = sqrt(빛 / 2). 사용: parkbake.py [샘플] [바닥 그림 크기] [park|tunnel = 그 정점 빛만]"""
import sys, time, pickle; ARG = sys.argv[1:]; SPP = int(ARG[0]) if ARG else 192; NF = int(ARG[1]) if len(ARG) > 1 else 768; ONLY = ARG[2] if len(ARG) > 2 else ''; sys.argv = ['x']
from common import *
import bpy, mats, cv2, park as K, bake_ext as BX
from PIL import Image
LA, LB, LS = -14., 17., 104.                                       # 그림이 덮는 네모(운동장 좌표). godot/shaders/park.gdshaderinc 와 같다
EM, EMT = 105., 34.                                                # 등 표면의 밝기: 주차장, 굴·계단
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = SPP; c.use_adaptive_sampling = False; c.max_bounces = 6; c.diffuse_bounces = 5; c.glossy_bounces = 0; c.transmission_bounces = 0; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 8; c.use_denoising = False
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; n = w.node_tree; n.nodes.clear(); o = n.nodes.new('ShaderNodeOutputWorld'); b = n.nodes.new('ShaderNodeBackground'); g = n.nodes.new('ShaderNodeTexCoord'); x = n.nodes.new('ShaderNodeSeparateXYZ'); m = n.nodes.new('ShaderNodeMath'); m.operation = 'GREATER_THAN'; m.inputs[1].default_value = 0.; q = n.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = .45; q.inputs[2].default_value = .12
    n.links.new(g.outputs['Generated'], x.inputs[0]); n.links.new(x.outputs['Z'], m.inputs[0]); n.links.new(m.outputs[0], q.inputs[0]); n.links.new(q.outputs[0], b.inputs['Strength']); n.links.new(b.outputs[0], o.inputs[0]); return s
def material(em=0.):
    """em 0: 정점 색 난반사. 등은 세기가 일정한 발광 재질로 따로(그래야 Cycles 가 등을 직접 겨냥한다)"""
    m = bpy.data.materials.new('m'); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); o = n.nodes.new('ShaderNodeOutputMaterial')
    if em: e = n.nodes.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = em; n.links.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'FRONT'; return m
    b = n.nodes.new('ShaderNodeBsdfDiffuse'); a = n.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'alb'; n.links.new(a.outputs['Color'], b.inputs['Color']); n.links.new(b.outputs[0], o.inputs[0]); return m
def mesh(nm, P, F, alb, uv=None, mt=None):
    F = np.asarray(F, np.int32); k = F.shape[1]; me = bpy.data.meshes.new(nm); me.vertices.add(len(P)); me.vertices.foreach_set('co', np.asarray(P, 'f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32))
    if alb is not None: a = me.attributes.new('alb', 'FLOAT_COLOR', 'POINT'); al = np.ones((len(P), 4), 'f4'); al[:, :3] = alb; a.data.foreach_set('color', al.ravel())
    if uv is not None: me.uv_layers.new(name='lm').data.foreach_set('uv', np.asarray(uv, 'f4').ravel())
    me.materials.append(mt); me.update(); o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); return o
def albedo(col, flat):
    if not flat: return BX.albedo(col, 'ground')
    A = np.array([x[3]['tint'] for x in mats.SETS['ground']] + [(1, 1, 1)] * 300)[:256]; A[255] = 1; PAL = np.array(mats.PALETTE + [(1, 1, 1)] * 256)[:256]; return np.clip(A[np.round(col[:, 0] * 255).astype(int)] * PAL[np.round(col[:, 3] * 255).astype(int)], 0, .85)
def target(nm, P, F, uv, sz):
    """빛을 받아 적기만 하는 면(그림자도 반사도 없음)을 구워 (sz, sz) 배열로"""
    im = bpy.data.images.new(nm, sz[0], sz[1], alpha=False, float_buffer=True); m = bpy.data.materials.new('t' + nm); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); o = n.nodes.new('ShaderNodeOutputMaterial'); b = n.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs['Color'].default_value = (1, 1, 1, 1); t = n.nodes.new('ShaderNodeTexImage'); t.image = im; n.nodes.active = t; n.links.new(b.outputs[0], o.inputs[0]); ob = mesh(nm, P, F, None, uv=uv, mt=m)
    for a in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow', 'visible_volume_scatter'): setattr(ob, a, False)
    v = bpy.context.view_layer; [q.select_set(False) for q in v.objects]; ob.select_set(True); v.objects.active = ob; t0 = time.time(); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=True); a = np.empty(sz[0] * sz[1] * 4, 'f4'); im.pixels.foreach_get(a); bpy.data.objects.remove(ob); print(nm, sz, round(time.time() - t0, 1), 's'); return a.reshape(sz[1], sz[0], 4)[..., :3] @ np.array([.2126, .7152, .0722], 'f4')
def probes(d, skip):
    """정점마다 1 cm 네모 하나: 삼각형 안쪽으로 6 cm(면을 따라), 면에서 2 cm 뜬 자리(비탈이 꺾이는 곳에서 바닥 속으로 들어가지 않게)"""
    P, I, N = d['pos'].astype(float), d['idx'], d['nrm'].astype(float); c = P[I].mean(1); s = np.zeros_like(P); w = np.zeros(len(P)); [(np.add.at(s, I[:, j], c), np.add.at(w, I[:, j], 1)) for j in range(3)]; e = s / np.maximum(w, 1)[:, None] - P; e -= N * (e * N).sum(1)[:, None]; l = np.linalg.norm(e, axis=1) + 1e-9; Q = P + e * np.minimum(1, .06 / l)[:, None] + N * .02; k = np.where(~skip & (w > 0))[0]; Q, N = Q[k], N[k]
    a = np.cross(N, np.where(np.abs(N[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]])); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(N, a); h = .005; V = np.stack([Q - a * h - b * h, Q + a * h - b * h, Q + a * h + b * h, Q - a * h + b * h], 1).reshape(-1, 3); m = len(k); S = int(np.ceil(np.sqrt(m) / 8)) * 8; i = np.arange(m); x, y = i % S, i // S; uv = np.stack([np.c_[x + .02, y + .02], np.c_[x + .98, y + .02], np.c_[x + .98, y + .98], np.c_[x + .02, y + .98]], 1).reshape(-1, 2) / S; return k, V, np.arange(m * 4).reshape(m, 4), uv, S
def main():
    t0 = time.time(); g = pickle.load(open(f'{CACHE}/ground.pkl', 'rb')); met = g['met']; s = reset(); mt = material(); pk, tn = met['park'], met['tunnel']; fl = np.round(pk['col'][:, 1] * 255).astype(int); tl = tn['uv2'][:, 0] > 3
    e_ = lambda d, k: d['idx'][k[d['idx'][:, 0]]]; line = (np.round(tn['col'][:, 3] * 255) == mats.PNAME['yellow']) & (tn['nrm'][:, 2] > .9)          # 바닥에 붙은 노란 선은 바로 밑 정점을 까맣게 가리므로 뺀다
    for nm, d, k, c, em in (('park', pk, fl == 3, albedo(pk['col'], True), EM), ('tunnel', tn, tl, albedo(tn['col'], False), EMT)): mesh(nm, d['pos'], e_(d, ~(k | line) if nm == 'tunnel' else ~k), c, mt=mt); mesh(nm + '_e', d['pos'], e_(d, k), c, mt=material(em))
    mesh('ramps', met['ramps']['pos'], met['ramps']['idx'], np.full((len(met['ramps']['pos']), 3), .4), mt=mt)
    for S in K.ST:                                             # 계단실 지붕과 앞뒤 벽(옆은 유리)
        w = S.x1 + .16; q = lambda x, y, z: (*S.p(x, y), z); L_ = S.L - .28; z0, z1 = S.top, S.top + 2.6; V = [q(-w, -.28, z1), q(w, -.28, z1), q(w, L_, z1), q(-w, L_, z1), q(-w, L_ - .1, z0 - .7), q(w, L_ - .1, z0 - .7), q(w, L_ - .1, z1), q(-w, L_ - .1, z1), q(-w, -.1, z0 - .7), q(w, -.1, z0 - .7), q(w, -.1, z1), q(-w, -.1, z1)]; mesh('booth', V, [(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10, 11)], np.full((12, 3), .6), mt=mt)
    PC = {}
    for p, f, k, c, i in K.cars():
        if k not in PC: PC[k] = BX.readbin(f'{WORK}/export/oprop/car{k}.bin')
        d = PC[k]; r = np.array([-f[1], f[0]]); M = np.array([[r[0], -f[0], 0], [r[1], -f[1], 0], [0, 0, 1.]]); mesh('car', d['pos'] @ M.T + [*p, K.ZH], d['idx'], np.full((len(d['pos']), 3), .16), mt=mt)
    o = {}; out = {}
    if ONLY: z = np.load(f'{CACHE}/park_v.npz'); out = {k: z[k] for k in z.files}
    for nm, d, sk in (('park', pk, np.isin(fl, (1, 2, 3))), ('tunnel', tn, tl)):
        if ONLY and nm != ONLY: continue
        k, V, F, uv, S = probes(d, sk); a = target('v_' + nm, V, F, uv, (S, S)); v = np.full(len(d['pos']), -1., 'f4'); v[k] = a.ravel()[:len(k)]; out[nm] = v; out[nm + '_p'] = d['pos'].astype('f4'); print(nm, '정점', len(k), '빛', np.percentile(v[k], [1, 25, 50, 75, 99]).round(2), '해석식', np.percentile(d['uv2'][k, 0], [1, 25, 50, 75, 99]).round(2))
    out = {k: np.minimum(v, 1.6) if v.dtype.kind == 'f' and v.ndim == 1 else v for k, v in out.items()}; print({k: (v.shape, str(v.dtype)) for k, v in out.items()})          # 등 갓처럼 등에 붙은 면은 끝없이 밝다: 1.6 에서 자른다
    np.savez(f'{CACHE}/park_v.npz', **out)
    if ONLY: print('끝', round(time.time() - t0, 1), 's'); return
    a = np.array([LA, LA + LS, LA + LS, LA]); b = np.array([LB, LB, LB + LS, LB + LS]); xy = K.W(a, b); uv = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float); in_ = lambda n, e: (lambda A, B: shapely.contains_xy(K.H.buffer(-e), A, B))(*np.meshgrid(LA + (np.arange(n) + .5) / n * LS, LB + (np.arange(n) + .5) / n * LS))
    for nm, z, n, flip in (('park_l', K.ZH + .004, NF, 0), ('park_c', K.ZH + K.HC - .004, NF // 2, 1)):
        P = np.c_[xy, np.full(4, z)]; up = np.cross(P[1] - P[0], P[3] - P[0])[2] > 0; f = np.array([0, 1, 2, 3]) if up != bool(flip) else np.array([3, 2, 1, 0]); im = target(nm, P, f[None], uv[f], (n, n)); m = in_(n, .06); w = m.astype('f4'); q = im * w
        for sg in (1, 2, 4, 8, 16): g_, h_ = cv2.GaussianBlur(q, (0, 0), sg), cv2.GaussianBlur(w, (0, 0), sg); k = (w < .5) & (h_ > 1e-3); q = np.where(k, g_ / np.maximum(h_, 1e-5), q); w = np.where(k, 1, w)
        q = cv2.GaussianBlur(cv2.medianBlur(q.astype('f4'), 3), (0, 0), .7); print(nm, '빛', np.percentile(q[m], [1, 10, 50, 90, 99]).round(3)); np.save(f'{CACHE}/{nm}.npy', q); L = np.round(np.sqrt(np.clip(q / 2, 0, 1)) * 255).astype('u1'); Image.fromarray(np.dstack([L, L, L])).save(f'{WORK}/export/{nm}.png')
    print('끝', round(time.time() - t0, 1), 's')
if __name__ == '__main__': main()
