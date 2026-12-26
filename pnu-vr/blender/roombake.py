"""방 모듈 조명 굽기(Cycles) + 미리보기.
roombake.py view <출력폴더> [모듈...]   : 확인용 렌더(문 쪽에서 창 쪽으로)
roombake.py bake <모듈...>              : 껍데기 -> 라이트맵 조각, 가구 -> 정점 밝기 (cache/rb/<모듈>.npz)
roombake.py pack                        : 조각을 1024 쪽에 모으고 export/int/*.bin, int_lm_XX.png 저장
빛은 두 겹: lamp(천장등) / win(창으로 들어오는 하늘빛). 값 = E/pi."""
import sys, time, os
from common import *
import mats, rooms
from meshlib import *
RB = f'{CACHE}/rb'; EXP = f'{WORK}/export/int'; TEX = f'{WORK}/tex'
A_INT = np.array([x[3]['tint'] for x in mats.INTERIOR]); FIN = 1
DEC = None
def slotcol(fin=1, var=0): return {i: mats.slotval(n, fin, var) for n, i in mats.SLOT.items()}
def decmean():
    """데칼 평균색: 4x4 칸별"""
    global DEC
    if DEC is None:
        from PIL import Image; DEC = {}
        for i in range(12): a = (np.asarray(Image.open(f'{TEX}/dec_{i:02d}_a.png').convert('RGB').resize((64, 64), Image.BOX), 'f4') / 255) ** 2; DEC[i] = a
    return DEC
def albedo(d, fin=1, var=0):
    """면마다 평균 반사율"""
    c = np.round(d['col'] * 255).astype(int); l, f, p = c[:, 0], c[:, 1], c[:, 3]; P = np.array(mats.PALETTE + [(1, 1, 1)] * 256)[:256]; lay = np.minimum(l, len(A_INT) - 1); lay = np.where(l >= 100, 0, lay); sl = slotcol(fin, var); ov = lay.copy(); tint = P[p]
    for i, (col, nm) in sl.items():
        k = p == i; tint[k] = col
        if nm: ov[k & (l < 100)] = mats.IDX['interior'][nm]
    a = A_INT[ov] * tint; D = decmean(); k = np.where(l >= 100)[0]
    if len(k): uv = d['uv'][k]; x = np.clip((uv[:, 0] % 1.0001 * 64).astype(int), 0, 63); y = np.clip(((1 - uv[:, 1] % 1.0001) * 64).astype(int), 0, 63); a[k] = np.array([D[min(11, m - 100)][yy, xx] for m, yy, xx in zip(l[k], y, x)]) * tint[k]
    return np.clip(a, 0, .88)
HB = {}
def hspec():
    if not HB: import halls; HB['m'] = halls; HB['bs'] = halls.bld(); HB['R'], HB['U'] = halls.spec(HB['bs'])
    return HB
def nooks(): h = hspec(); ks = sorted({h['m'].nookkey(w) for b in h['bs'].values() for w in b.wings if w.bands[0][0] == 'one'}); return [f'n{a}_{b}_{v}' for a, b in ks for v in h['m'].NKV]
def allnames(): return list(rooms.MODS) + list(hspec()['R']) + nooks()
def build(nm):
    if nm in rooms.MODS: return rooms.MODS[nm]()
    h = hspec()
    if nm[0] == 'n': a, b, v = nm[1:].split('_'); return h['m'].nook(int(a), int(b), v)
    return h['R'][nm]()
# ---------------------------------------------------------------- 블렌더
def reset(spp, bounces=6):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = False; c.max_bounces = bounces; c.diffuse_bounces = bounces; c.glossy_bounces = 0; c.transmission_bounces = 0; c.transparent_max_bounces = 4; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.use_denoising = False; s.view_settings.view_transform = 'Standard'
    s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('RBT', 1)); w = bpy.data.worlds.new('w'); s.world = w; return s
def mkmat(nm, emit=None, back=False):
    import bpy
    m = bpy.data.materials.new(nm); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); o = n.nodes.new('ShaderNodeOutputMaterial')
    if emit is None: b = n.nodes.new('ShaderNodeBsdfDiffuse'); a = n.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'alb'; n.links.new(a.outputs['Color'], b.inputs['Color'])
    else: b = n.nodes.new('ShaderNodeEmission'); b.inputs['Strength'].default_value = emit; b.inputs['Color'].default_value = (1, 1, 1, 1)
    n.links.new(b.outputs[0], o.inputs[0]); return m
def mesh(nm, d, alb, mat, uv=None, nrm=False):
    import bpy
    P, I = d['pos'], d['idx']; me = bpy.data.meshes.new(nm); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype('f4').ravel()); me.loops.add(I.size); me.loops.foreach_set('vertex_index', I.astype(np.int32).ravel()); me.polygons.add(len(I)); me.polygons.foreach_set('loop_start', np.arange(0, I.size, 3, dtype=np.int32)); me.update()
    a = me.attributes.new('alb', 'FLOAT_COLOR', 'POINT'); al = np.ones((len(P), 4), 'f4'); al[:, :3] = alb; a.data.foreach_set('color', al.ravel())
    if uv is not None: l = me.uv_layers.new(name='lm'); l.data.foreach_set('uv', uv[I.ravel()].astype('f4').ravel())
    if nrm: me.polygons.foreach_set('use_smooth', np.ones(len(I), bool)); me.normals_split_custom_set_from_vertices(d['nrm'].astype('f4').tolist())
    me.materials.append(mat); o = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(o); return o
def sub(d, k):
    """삼각형 일부만"""
    I = d['idx'][k]; u, inv = np.unique(I, return_inverse=True); r = {q: v[u] for q, v in d.items() if q != 'idx'}; r['idx'] = inv.reshape(-1, 3); return r, u
def boxmesh(B):
    g = MB(); [g.box(a, b) for a, b in B]; return g.arrays()
def quadmesh(Q):
    g = MB(); [g.quads(np.array([q], float)) for q in Q]; return g.arrays()
def env(s, fr=True):
    """앞벽(복도), 문, 외벽 판: 굽지는 않지만 빛을 막거나 새게 하는 것들"""
    W, D, t = s.W, s.D, .16; out = []; B = [((-.4, -2.6, -.3), (W + .4, -2.5, 4.2))]; op = [(cx - w / 2, cx + w / 2, h) for cx, w, h, *_ in s.opens]
    cur = -.4
    for a, b, h in sorted([(cx - w / 2, cx + w / 2, h) for cx, w, h, *_ in s.doors]): B.append(((a, .06, 0), (b, .10, h)))
    for a, b, h in op: pass
    if op: B += [((-.4, -2.5, -.1), (W + .4, 0, -.001)), ((-.4, -2.5, 2.7), (W + .4, 0, 2.8)), ((-.5, -2.5, 0), (-.4, .1, 2.8)), ((W + .4, -2.5, 0), (W + .5, .1, 2.8))]
    H = s.H
    if s.zs == 1: y0, y1 = D - .30, D - .05; B += [((0, y0 + .02, 0), (1.15, y1, H)), ((2.85, y0 + .02, 0), (4, y1, H)), ((1.97, y0 + .12, 0), (2.03, y0 + .18, H)), *[((1.15, y0 + .12, z), (2.85, y0 + .18, z + .05)) for z in (0, 1., 3.2)]]          # 계단실: 층을 관통하는 세로 창
    elif s.back:                                  # 외벽: 창(칸마다 .4~3.6 x .9~2.6) 둘레
        y0, y1 = D - .30, D - .05; top = 3.6 if s.zs else 2.62; n = int(round(W / 4)); door = s.back == 2 and not s.zs
        for i in range(n):
            x = 4 * i; dr = door and abs(4 * i + 2 - W / 2) < (2.1 if n % 2 == 0 else 1); lo = 0 if dr else .9; B += [((x, y0 + .02, -.05), (x + .4, y1, H + .1)), ((x + 3.6, y0 + .02, -.05), (x + 4, y1, H + .1)), ((x + .4, y0 + .02, -.05), (x + 3.6, y1, lo)), ((x + .4, y0 + .02, top), (x + 3.6, y1, H + .1)), ((x + 1.96, y0 + .12, lo), (x + 2.04, y0 + .18, top)), ((x + .4, y0 + .12, lo), (x + .46, y0 + .18, top)), ((x + 3.54, y0 + .12, lo), (x + 3.6, y0 + .18, top))]
    return boxmesh(B)
def wins(s):
    if not s.back: return []
    if s.zs == 1: return [(1.15, 2.85, 0., s.H)]
    top = 3.6 if s.zs else 2.62; n = int(round(s.W / 4)); return [(4 * i + .4, 4 * i + 3.6, .9, top) for i in range(n)]
def flips(s): return list(s.wch.values()) if getattr(s, 'pol', False) else [s.wch[0], s.wch[3]]          # 법선이 바깥을 보는 벽 차트
def holeq(s, off, m=0.):
    """작은 모퉁이 방의 창 자리마다 안쪽을 보는 네모판. off: 벽면에서 안쪽으로 띄운 거리, m: 둘레 여유. 반환 (메시, [(차트, 꼭짓점의 차트 안 좌표 m)])"""
    P, U = [], []
    for sd, a, b, z0, z1 in s.win:
        a, b, z0, z1 = a - m, b + m, z0 - m, z1 + m; c = [(a, z0), (b, z0), (b, z1), (a, z1)]; c = c[::-1] if sd in (0, 3) else c; f = [lambda v, z: (v, s.y0 + off, z), lambda v, z: (v, s.y1 - off, z), lambda v, z: (s.x0 + off, v, z), lambda v, z: (s.x1 - off, v, z)][sd]; o = s.x0 if sd < 2 else s.y0; P += [f(*q) for q in c]; U += [(s.wch[sd], v - o, z) for v, z in c]
    return dict(pos=np.array(P, float), idx=np.concatenate([[(j, j + 1, j + 2), (j, j + 2, j + 3)] for j in range(0, len(P), 4)])), U
def setup(nm, spp, bounces=6):
    import bpy
    s = build(nm); sc = reset(spp, bounces); X = dict(s=s, sc=sc); m = mkmat('a'); X['m'] = m; sh = s.sh.arrays(); bk = getattr(s, 'bk', G0()).arrays(); fr = s.fr.arrays(); fu = weld(s.fu.arrays())
    # 껍데기 + 창 벽을 합쳐 차트 배치
    if hasattr(s, 'wch'):                         # 벽 0, 3 은 법선이 바깥을 보므로 뒤집어서 굽는다
        bk = {q: v.copy() for q, v in bk.items()}; k = np.isin(np.round(bk['cus'][:, 2]).astype(int), flips(s)); bk['nrm'][k] *= -1; f = k[bk['idx'][:, 0]]; bk['idx'][f] = bk['idx'][f][:, ::-1]
    d = cat2(sh, bk); nb = len(sh['idx']); X['nb'] = nb; ch = d['cus'][:, 2].astype(int); R, (w, h) = packcharts(s.charts); uv = np.zeros((len(ch), 2))
    for i, (x, y, cw, chh, q) in enumerate(R): k = ch == i; uv[k] = np.c_[x + d['uv2'][k, 0] * q[0], y + d['uv2'][k, 1] * q[1]]
    X.update(d=d, uv=uv, wh=(w, h), R=R, fu=fu, fr=fr); X['alb'] = albedo(d); X['falb'] = albedo(fu)
    if len(d['idx']): X['shell'] = mesh('shell', d, X['alb'], m, uv / [w, h])
    if len(fu['idx']):
        f = np.round(fu['col'][:, 1] * 255).astype(int)[fu['idx'][:, 0]]; k = f != 2; a, u = sub(fu, k); X['fu_v'] = u
        if k.any(): X['fur'] = mesh('fur', a, X['falb'][u], m, nrm=True); proxy(X, a)
    if len(fr['idx']): mesh('front', fr, albedo(fr), m)
    if getattr(s, 'nook', False): q, _ = holeq(s, -.02); X['plug'] = mesh('plug', q, np.full((len(q['pos']), 3), .5), m)          # 등빛을 구울 때는 창 자리를 막는다(대부분 막힌 벽)
    if hasattr(s, 'wch'): place(X)
    else: e = env(s); mesh('env', e, np.full((len(e['pos']), 3), .6), m)
    if nm.startswith('stair1'): stack(X, nm)
    return X
def stack(X, nm):
    """계단은 위아래 층을 실제로 쌓아 놓고 굽는다(혼자 구우면 뚫린 위아래로 하늘빛이 쏟아져 층 경계에서 밝기가 끊긴다)"""
    s, m, k = X['s'], X['m'], nm[6:9]; H = s.H; X['dz'] = [0.]; Q = []
    for dz in [-H] * (k != 'bot') + [H] * (k != 'top'):
        q = build('stair1mid' + nm[9:]); X['dz'].append(dz); fu = weld(q.fu.arrays()); fu = sub(fu, np.round(fu['col'][:, 1] * 255).astype(int)[fu['idx'][:, 0]] != 2)[0]; s.lamps += [(a, b, c, d, z + dz) for a, b, c, d, z in q.lamps]; e = env(q)
        for i, d in enumerate((q.sh.arrays(), q.bk.arrays(), fu, q.fr.arrays(), e)): mesh(f'st{dz}{i}', dict(d, pos=d['pos'] + [0, 0, dz]), np.full((len(d['pos']), 3), .6) if i == 4 else albedo(d), m)
        z = -H if dz < 0 else 2 * H; Q.append([(-.1, 0, z), (s.W + .1, 0, z), (s.W + .1, s.D, z), (-.1, s.D, z)])
    c = quadmesh(Q); mesh('cap', c, np.full((len(c['pos']), 3), .55), m)
def pmesh(nm):
    """반복 부품 메시(합치고 등 표면 제외한 것)"""
    a = weld(hspec()['m'].PR[nm]().arrays()); f = np.round(a['col'][:, 1] * 255).astype(int)[a['idx'][:, 0]]; return a, sub(a, f != 2)
def place(X):
    """큰 공간: 반복 가구 배치 + 자리마다 밝기를 재는 작은 판"""
    import bpy, mathutils
    s = X['s']; pl = getattr(s, 'pl', []); ME = {}; P = []
    for nm, x, y, a, z, sc in pl:
        if nm not in ME: full, (q, u) = pmesh(nm); o = mesh('p_' + nm, q, albedo(q), X['m']); ME[nm] = (o.data, full['pos'][:, 2].max()); bpy.context.scene.collection.objects.unlink(o)
        me, top = ME[nm]; o = bpy.data.objects.new(nm, me); o.matrix_world = mathutils.Matrix((T(x, y, z) @ Rz(np.radians(a)) @ S(sc)).tolist()); bpy.context.scene.collection.objects.link(o); h = z + min(top + .06, 2.35) if top < 2.6 else z + top + .06; h = min(h, s.H - .1); P += [(x - .15, y - .15, h), (x + .15, y - .15, h), (x + .15, y + .15, h), (x - .15, y + .15, h)]
    if pl:
        n = len(pl); d = dict(pos=np.array(P), nrm=np.tile([0, 0, 1.], (n * 4, 1)), idx=np.concatenate([[(4 * i, 4 * i + 1, 4 * i + 2), (4 * i, 4 * i + 2, 4 * i + 3)] for i in range(n)])); o = mesh('probe', d, np.full((n * 4, 3), .5), X['m'], nrm=True); X['probe'] = o
        for k in ('visible_diffuse', 'visible_glossy', 'visible_shadow', 'visible_transmission', 'visible_camera'): setattr(o, k, False)
class G0(MB): pass
def cat2(a, b): r = {k: np.concatenate([a[k], b[k]]) for k in a if k != 'idx'}; r['idx'] = np.concatenate([a['idx'], b['idx'] + len(a['pos'])]); return r
def packcharts(C, maxw=1000):
    """[(w m, h m, 밀도)] -> [(x, y, w, h, (배율x, 배율y))], 전체 크기. 가장자리 텍셀 중심에 맞춰 1px 여백"""
    S = []
    for lu, lv, q in C: w = max(3, int(round(lu * q)) + 1); h = max(3, int(round(lv * q)) + 1); S.append((w, h, ((w - 1) / lu, (h - 1) / lv)))
    A = sum((w + 2) * (h + 2) for w, h, _ in S); best = None; O = sorted(range(len(S)), key=lambda i: -S[i][1])
    for tw in sorted({max(max(w for w, *_ in S) + 2, int(A ** .5 * f)) for f in (.7, .85, 1., 1.15, 1.3, 1.6, 2., 2.6)}):
        if tw > maxw: continue
        x = y = rowh = 0; P = {}
        for i in O:
            w, h, _ = S[i]
            if x + w + 2 > tw: x = 0; y += rowh; rowh = 0
            P[i] = (x + 1, y + 1); x += w + 2; rowh = max(rowh, h + 2)
        ar = tw * (y + rowh)
        if best is None or ar < best[0]: best = (ar, tw, y + rowh, P)
    _, w, h, P = best; return [(P[i][0] + .5, P[i][1] + .5, S[i][0], S[i][1], S[i][2]) for i in range(len(S))], (w, h)
def lamps(X, on=True, power=1.):
    """천장등: 면광원. 방사휘도 L -> 바닥 E/pi 가 ~0.5 쯤 되도록 조절"""
    import bpy
    for i, (x0, y0, x1, y1, z) in enumerate(X['s'].lamps):
        l = bpy.data.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size = x1 - x0; l.size_y = y1 - y0; A = l.size * l.size_y; l.energy = power * np.pi * A * 8. * getattr(X['s'], 'lpow', 1.) * (.36 / max(A, .09) if getattr(X['s'], 'zs', 0) == 2 else 1.); o = bpy.data.objects.new('l', l); o.location = ((x0 + x1) / 2, (y0 + y1) / 2, z - .004); bpy.context.scene.collection.objects.link(o); X.setdefault('L', []).append(o)
    for cx, w, h, dz in [(*q[:3], z) for q in X['s'].opens for z in X.get('dz', [0.])]:              # 열린 통로로 들어오는 복도 빛
        l = bpy.data.lights.new('c', 'AREA'); l.shape = 'RECTANGLE'; l.size = w; l.size_y = h - .02; l.energy = power * np.pi * w * h * .30; o = bpy.data.objects.new('c', l); o.location = (cx, -.02, h / 2 + dz); o.rotation_euler = (np.pi / 2, 0, np.pi); bpy.context.scene.collection.objects.link(o); X['L'].append(o); o.visible_camera = False
def skywin(X):
    """창마다 하늘(위)/땅(아래) 빛이 들어오는 면. 하늘 휘도 1, 땅 .35"""
    import bpy
    w = X['sc'].world; n = w.node_tree; n.nodes.clear(); o = n.nodes.new('ShaderNodeOutputWorld'); b = n.nodes.new('ShaderNodeBackground'); g = n.nodes.new('ShaderNodeTexCoord'); p = n.nodes.new('ShaderNodeSeparateXYZ'); r = n.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = -.05; r.inputs[2].default_value = .10; r.inputs[3].default_value = .35; r.inputs[4].default_value = 1.; n.links.new(g.outputs['Generated'], p.inputs[0]); n.links.new(p.outputs[2], r.inputs[0]); n.links.new(r.outputs[0], b.inputs['Strength']); n.links.new(b.outputs[0], o.inputs[0]); X['bg'] = b
    s = X['s']
    for sd, a0, a1, z0, z1 in s.win if getattr(s, 'pol', False) else []:
        l = bpy.data.lights.new('p', 'AREA'); l.shape = 'RECTANGLE'; l.size = a1 - a0; l.size_y = z1 - z0; l.cycles.is_portal = True; o = bpy.data.objects.new('p', l); o.location = (*s.pt(sd, (a0 + a1) / 2, -.04), (z0 + z1) / 2); m = -s.nn[sd]; o.rotation_euler = (np.pi / 2, 0, np.arctan2(m[1], m[0]) - np.pi / 2); bpy.context.scene.collection.objects.link(o); X.setdefault('PO', []).append(o)
    for sd, a0, a1, z0, z1 in getattr(s, 'win', []) if not getattr(s, 'pol', False) else []:
        l = bpy.data.lights.new('p', 'AREA'); l.shape = 'RECTANGLE'; l.size = a1 - a0; l.size_y = z1 - z0; l.cycles.is_portal = True; o = bpy.data.objects.new('p', l); c_ = (a0 + a1) / 2; e = .04; o.location = [(c_, s.y0 - e, (z0 + z1) / 2), (c_, s.y1 + e, (z0 + z1) / 2), (s.x0 - e, c_, (z0 + z1) / 2), (s.x1 + e, c_, (z0 + z1) / 2)][sd]; o.rotation_euler = [(np.pi / 2, 0, 0), (-np.pi / 2, 0, 0), (np.pi / 2, 0, -np.pi / 2), (np.pi / 2, 0, np.pi / 2)][sd]; o.rotation_euler = [(np.pi / 2, 0, np.pi), (np.pi / 2, 0, 0), (np.pi / 2, 0, np.pi / 2), (np.pi / 2, 0, -np.pi / 2)][sd]; bpy.context.scene.collection.objects.link(o); X.setdefault('PO', []).append(o)
    for x0, x1, z0, z1 in [(a, b, c + z, d + z) for a, b, c, d in wins(s) for z in X.get('dz', [0.])]:
        l = bpy.data.lights.new('p', 'AREA'); l.shape = 'RECTANGLE'; l.size = x1 - x0; l.size_y = z1 - z0; l.cycles.is_portal = True; o = bpy.data.objects.new('p', l); o.location = ((x0 + x1) / 2, X['s'].D - .04, (z0 + z1) / 2); o.rotation_euler = (np.pi / 2, 0, 0); o.rotation_euler = (-np.pi / 2, 0, 0); bpy.context.scene.collection.objects.link(o); X.setdefault('PO', []).append(o)
def show(X, lamp, win):
    for o in X.get('L', []): o.hide_render = not lamp
    for o in X.get('PO', []): o.hide_render = not win
    if 'plug' in X: X['plug'].hide_render = not lamp
    for q in X['sc'].world.node_tree.nodes:
        if q.type == 'MAP_RANGE': q.inputs[3].default_value = .35 * win; q.inputs[4].default_value = 1. * win
def view(out, names):
    import bpy, mathutils
    os.makedirs(out, exist_ok=True)
    for nm in names:
        t = time.time(); X = setup(nm, 24, 4); lamps(X); skywin(X); show(X, 1, 1.); sc = X['sc']; s = X['s']; c = bpy.data.cameras.new('c'); c.lens_unit = 'FOV'; c.angle = np.radians(95); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o; W, D = s.W, s.D; p = np.array([.35 if W > 5 else .5, .45, 1.75]); q = np.array([W * .62, D * .75, .75])
        if s.zs == 2: p = np.array([1.2, .8, 1.75 if s.H < 4 else 3.2]); q = np.array([W * .5, D * .6, .6])
        if getattr(s, 'pol', False): g_ = s.gates[0]; a_ = s.pt(g_[0], (g_[1] + g_[2]) / 2, .3); p = np.array([*a_, 1.7]); b_ = np.array(s.poly.centroid.coords[0]); q = np.array([*b_, .9])
        if nm.startswith('ev'): p = np.array([2, -2.2, 1.6]); q = np.array([2, 0, 1.3])
        if nm.startswith('stair'): p = np.array([2, -1.2, 1.6]); q = np.array([2.2, D * .7, 1.3])
        d = mathutils.Vector(q - p); o.location = p; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('-Z', 'Y'); sc.render.resolution_x, sc.render.resolution_y = 480, 320; sc.render.film_transparent = False; sc.cycles.use_denoising = True; sc.view_settings.exposure = .3; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = f'{out}/{nm}.png'; bpy.ops.render.render(write_still=True); print(nm, round(time.time() - t, 1), flush=True)
# ---------------------------------------------------------------- 굽기
def bakeimg(X, w, h):
    import bpy
    o = X['shell']; im = X.get('img')
    if im is None:
        im = bpy.data.images.new('lm', w, h, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'; X['img'] = im; n = X['m'].node_tree; q = n.nodes.new('ShaderNodeTexImage'); q.image = im; X['tn'] = q
    X['m'].node_tree.nodes.active = X['tn']; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; im.pixels.foreach_set(np.full(w * h * 4, -1, 'f4'))
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=False, target='IMAGE_TEXTURES'); a = np.empty(w * h * 4, 'f4'); im.pixels.foreach_get(a); return a.reshape(h, w, 4)[..., :3] @ np.array([.2126, .7152, .0722], 'f4')
def proxy(X, q, k='fur'):
    """정점 굽기용 대역: 삼각형마다 꼭짓점을 가운데로 당겨 잰다(모서리가 옆 부품에 묻혀 까맣게 되는 것 방지)"""
    P, N, I = q['pos'], q['nrm'], q['idx']; V = P[I]; e = V.mean(1, keepdims=True) - V; L = np.linalg.norm(e, axis=2, keepdims=True); V = V + e * np.clip(np.maximum(.24, .055 / np.maximum(L, 1e-4)), 0, .55); fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); ar = np.linalg.norm(fn, axis=1); fn = fn / (ar[:, None] + 1e-12); fn *= np.sign((fn * N[I].mean(1)).sum(1) + 1e-9)[:, None]
    d = dict(pos=(V + fn[:, None] * .003).reshape(-1, 3), nrm=N[I].reshape(-1, 3), idx=np.arange(I.size).reshape(-1, 3)); o = mesh(k + '_px', d, np.full((I.size, 3), .5), X['m'], nrm=True); X[k + '_px'] = (o, I, np.repeat(np.sqrt(ar) + 1e-5, 3), len(P))
    for a in ('visible_diffuse', 'visible_glossy', 'visible_shadow', 'visible_transmission', 'visible_camera'): setattr(o, a, False)
def bakepx(X, k='fur'):
    o, I, w, n = X[k + '_px']; X['_px'] = o; v = np.maximum(bakevert(X, '_px'), 0); j = I.ravel(); mx = np.zeros(n); np.maximum.at(mx, j, v); w = w * np.where(v > .3 * mx[j], 1., .05); a = np.bincount(j, v * w, n); b = np.bincount(j, w, n); return (a / np.maximum(b, 1e-9)).astype('f4')
def bakevert(X, k='fur'):
    import bpy
    o = X[k]; me = o.data
    if 'bk' not in me.color_attributes: me.color_attributes.new('bk', 'FLOAT_COLOR', 'POINT')
    me.color_attributes.active_color = me.color_attributes['bk']; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS', use_clear=True); a = np.empty(len(me.vertices) * 4, 'f4'); me.color_attributes['bk'].data.foreach_get('color', a); return a.reshape(-1, 4)[:, :3] @ np.array([.2126, .7152, .0722], 'f4')
def clean(a):
    """빈 칸 채우기 + 약한 잡음 제거. 차트 사이는 섞이지 않게 유효 칸만"""
    import cv2
    m = (a > -.5).astype('f4'); v = np.where(m > 0, np.maximum(a, 0), 0).astype('f4'); md = cv2.medianBlur(v, 3); v = np.where((m > 0) & (cv2.erode(m, np.ones((3, 3))) > 0) & (np.abs(v - md) > .06 + .25 * md), md, v)
    g = cv2.GaussianBlur(v, (0, 0), .75); q = cv2.GaussianBlur(m, (0, 0), .75); r = np.where(m > 0, g / np.maximum(q, 1e-4), 0); w = m.copy()
    for _ in range(40):
        if w.min() > 0: break
        k = np.ones((3, 3), 'f4'); s = cv2.filter2D(r * w, -1, k, borderType=cv2.BORDER_CONSTANT); n = cv2.filter2D(w, -1, k, borderType=cv2.BORDER_CONSTANT); f = (w == 0) & (n > 0); r = np.where(f, s / np.maximum(n, 1e-4), r); w = np.where(f, 1, w)
    return r
def props(names=None, spp=96):
    """부품 하나씩: 열린 바닥 위에서 천장 전체 빛 / 옆 하늘빛에 대한 상대 밝기(윗면 = 1)"""
    import bpy
    out = {}
    for nm in names or list(hspec()['m'].PR):
        sc = reset(spp, 3); X = dict(s=None, sc=sc); m = mkmat('a'); X['m'] = m; full, (q, u) = pmesh(nm); X['fur'] = mesh('fur', q, albedo(q), m, nrm=True); proxy(X, q); fz = -.002 if full['pos'][:, 2].min() > -.05 else full['pos'][:, 2].min() - 3; mesh('floor', dict(pos=np.array([(-9, -9, fz), (9, -9, fz), (9, 9, fz), (-9, 9, fz.real)], float), idx=np.array([(0, 1, 2), (0, 2, 3)])), np.full((4, 3), .38), m); r = {}
        w = sc.world; n = w.node_tree; n.nodes.clear(); o = n.nodes.new('ShaderNodeOutputWorld'); b = n.nodes.new('ShaderNodeBackground'); g = n.nodes.new('ShaderNodeTexCoord'); p = n.nodes.new('ShaderNodeSeparateXYZ'); rp = n.nodes.new('ShaderNodeValToRGB'); n.links.new(g.outputs['Generated'], p.inputs[0]); n.links.new(p.outputs[2], rp.inputs[0]); n.links.new(rp.outputs[0], b.inputs['Color']); n.links.new(b.outputs[0], o.inputs[0]); cr = rp.color_ramp
        for k, st in dict(lamp=[(0., .12), (.35, .30), (.60, 1.), (1., 1.6)], win=[(0., .5), (.02, 1.), (.40, 1.), (.55, .22)]).items():
            while len(cr.elements) > 1: cr.elements.remove(cr.elements[-1])
            cr.elements[0].position = st[0][0]; cr.elements[0].color = (*[st[0][1]] * 3, 1)
            for a, v in st[1:]: e = cr.elements.new(a); e.color = (v, v, v, 1)
            th = np.linspace(0, np.pi / 2, 400); z = np.sin(th) if False else np.cos(th); L = np.interp(z, [a for a, _ in st], [v for _, v in st]); ref = np.trapezoid(L * np.cos(th) * np.sin(th) * 2, th); a = np.ones(len(full['pos']), 'f4'); a[u] = bakepx(X) / ref; r[k] = np.clip(a, 0, 3)
        np.savez_compressed(f'{RB}/P_{nm}.npz', **r); print('prop', nm, len(full['pos']), r['lamp'].mean().round(2), r['win'].mean().round(2), flush=True)
def bake(names, spp=int(os.environ.get('SPP', 96))):
    import json as J
    for nm in names:
        t = time.time(); s = build(nm)
        if not s.charts: np.savez_compressed(f'{RB}/{nm}.npz', wh=(0, 0)); continue
        X = setup(nm, spp); lamps(X); skywin(X); w, h = X['wh']; o = {}
        for k, (l, q) in dict(lamp=(1, 0.), win=(0, 1.)).items():
            if k == 'win' and not X['s'].back and not getattr(X['s'], 'win', None): o['p_win'] = np.zeros(len(getattr(s, 'pl', [])), 'f4'); o['s_win'] = np.zeros((h, w), 'f4'); o['f_win'] = np.zeros(len(X.get('fu_v', [])), 'f4'); continue
            show(X, l, q); X['sc'].cycles.samples = spp; o['s_' + k] = clean(bakeimg(X, w, h)); X['sc'].cycles.samples = max(16, spp * 2 // 3); o['f_' + k] = bakepx(X) if 'fur' in X else np.zeros(0, 'f4'); o['p_' + k] = bakevert(X, 'probe').reshape(-1, 4).mean(1) if 'probe' in X else np.zeros(0, 'f4')
        np.savez_compressed(f'{RB}/{nm}.npz', wh=(w, h), uv=X['uv'], R=np.array([(a, b, c, d, *q) for a, b, c, d, q in X['R']]), fu_v=X.get('fu_v', np.zeros(0, int)), nfu=len(X['fu']['pos']), **o); print(nm, (w, h), 'lamp', o['s_lamp'].mean().round(3), 'win', o['s_win'].mean().round(3), 'verts', len(o['f_lamp']), round(time.time() - t, 1), 's', flush=True)
def refu(names, spp=int(os.environ.get('SPP', 48))):
    """가구 정점 밝기만 다시 굽기(라이트맵 조각은 그대로)"""
    for nm in names:
        t = time.time(); f = f'{RB}/{nm}.npz'; z = dict(np.load(f)); s = build(nm)
        if not s.charts or not len(s.fu.arrays()['idx']): continue
        X = setup(nm, spp); lamps(X); skywin(X)
        for k, (l, q) in dict(lamp=(1, 0.), win=(0, 1.)).items():
            if k == 'win' and not s.back and not getattr(s, 'win', None): z['f_win'] = np.zeros(len(X['fu_v']), 'f4'); continue
            show(X, l, q); z['f_' + k] = bakepx(X)
        z['fu_v'] = X['fu_v']; z['nfu'] = len(X['fu']['pos']); np.savez_compressed(f, **z); print(nm, 'fu', len(z['f_lamp']), round(time.time() - t, 1), 's', flush=True)
def rewall(names, spp=int(os.environ.get('SPP', 48))):
    """벽 차트 0, 3 만 다시 굽기(나머지 조각은 그대로)"""
    for nm in names:
        t = time.time(); f = f'{RB}/{nm}.npz'; z = dict(np.load(f)); s = build(nm)
        if not hasattr(s, 'wch'): continue
        X = setup(nm, spp); lamps(X); skywin(X); w, h = X['wh']; assert (w, h) == tuple(int(v) for v in z['wh']), nm; ch = X['d']['cus'][:, 2].astype(int); sel = np.isin(ch[X['d']['idx'][:, 0]], flips(s)); import bpy
        bpy.data.objects.remove(X['shell']); a, u = sub(X['d'], ~sel); mesh('rest', a, X['alb'][u], X['m']); a, u = sub(X['d'], sel); X['shell'] = mesh('wsel', a, X['alb'][u], X['m'], (X['uv'] / [w, h])[u])
        for k, (l, q) in dict(lamp=(1, 0.), win=(0, 1.)).items():
            if k == 'win' and not s.back and not getattr(s, 'win', None): continue
            show(X, l, q); b = bakeimg(X, w, h); m = b > -.5; c = clean(b); r = z['s_' + k].copy()
            for i in flips(s): x, y, cw, chh = [int(v) for v in X['R'][i][:4]]; x0, y0, x1, y1 = max(0, x - 1), max(0, y - 1), min(w, x + cw + 1), min(h, y + chh + 1); r[y0:y1, x0:x1] = c[y0:y1, x0:x1]
            z['s_' + k] = r
        np.savez_compressed(f, **z); print(nm, 'wall', round(float(z['s_lamp'].mean()), 3), round(time.time() - t, 1), 's', flush=True)
def holes(names, spp=int(os.environ.get('SPP', 64))):
    """창이 막힌 칸에서 보이는 벽: 창 구멍 자리에도 벽이 있다고 치고 밝기를 잰다(둘레 값으로 메우면 삼각형 얼룩이 생긴다)"""
    for nm in names:
        t = time.time(); f = f'{RB}/{nm}.npz'; s = build(nm)
        nk = getattr(s, 'nook', False); st = nm.startswith('stair1')
        if not nk and not st and (s.back != 1 or not s.charts or not hasattr(s, 'bw') or hasattr(s, 'wch')): continue
        z = dict(np.load(f)); X = setup(nm, spp); lamps(X); skywin(X); w, h = X['wh']; assert (w, h) == tuple(int(v) for v in z['wh']), nm; d = X['d']
        if nk: q, U = holeq(s, .012, .015); n = len(U); o = mesh('hole', q, np.full((n, 3), .5), X['m'], np.array([((X['R'][c][0] + u * X['R'][c][4][0]) / w, (X['R'][c][1] + v * X['R'][c][4][1]) / h) for c, u, v in U]))
        else:
            k = d['cus'][:, 2].astype(int) == s.bw; x0 = float((d['pos'][k, 0] - d['uv2'][k, 0]).mean()); y1 = float(d['pos'][k, 1].mean()); rx, ry, _, _, q = X['R'][s.bw]; P, U = [], []
            for i in range(int(round(s.W / 4))): a, b, z0, z1, y_ = (1.135, 2.865, 0., s.H, y1 - .02) if st else (4 * i + .385, 4 * i + 3.615, .885, min(2.75, s.H), y1 - .02); P += [(a, y_, z0), (b, y_, z0), (b, y_, z1), (a, y_, z1)]; U += [((rx + (e - x0) * q[0]) / w, (ry + g * q[1]) / h) for e, g in ((a, z0), (b, z0), (b, z1), (a, z1))]
            n = len(P); o = mesh('hole', dict(pos=np.array(P), idx=np.concatenate([[(j, j + 1, j + 2), (j, j + 2, j + 3)] for j in range(0, n, 4)])), np.full((n, 3), .5), X['m'], np.array(U))
        X['shell'] = o
        for v in ('visible_diffuse', 'visible_glossy', 'visible_shadow', 'visible_transmission', 'visible_camera'): setattr(o, v, False)
        for p, (l, g) in dict(lamp=(1, 0.), win=(0, 1.)).items(): show(X, l, g); b = bakeimg(X, w, h); c = clean(b); z['s_' + p] = np.where(b > -.5, c, z['s_' + p])
        np.savez_compressed(f, **z); print(nm, 'holes', n // 4, round(time.time() - t, 1), 's', flush=True)
def stale(names):
    """구운 뒤에 모양이 바뀐 모듈 찾기: 라이트맵 배치, 가구 정점 수, 반복 부품 수를 다시 계산해 견준다"""
    out = []
    for nm in names:
        f = f'{RB}/{nm}.npz'
        if not os.path.exists(f): out.append(nm); print(nm, '없음'); continue
        z = np.load(f); s = build(nm)
        if not s.charts: continue
        d = cat2(s.sh.arrays(), getattr(s, 'bk', G0()).arrays()); ch = d['cus'][:, 2].astype(int); R, wh = packcharts(s.charts); uv = np.zeros((len(ch), 2))
        for i, (x, y, cw, chh, q) in enumerate(R): k = ch == i; uv[k] = np.c_[x + d['uv2'][k, 0] * q[0], y + d['uv2'][k, 1] * q[1]]
        why = '크기' if tuple(wh) != tuple(int(v) for v in z['wh']) else '껍데기' if uv.shape != z['uv'].shape or np.abs(uv - z['uv']).max() > .02 else '가구' if len(weld(s.fu.arrays())['pos']) != int(z['nfu']) else '부품' if 'p_lamp' in z.files and len(getattr(s, 'pl', [])) != len(z['p_lamp']) else ''
        if why: out.append(nm); print(nm, why)
    print('다시 구울 것', len(out), ' '.join(out)); return out
# ---------------------------------------------------------------- 묶기
def unhide(z, s=None):
    """가구나 계단판에 가려진 벽 조각은 새까맣게 구워져 옆으로 번지고, 방을 늘여 쓰면 물건 옆으로 삐져나온다: 가장 가까운 보이는 조각의 밝기로 메운다(차트마다 따로).
    벽과 천장은 둘레 밝기의 8 % 보다 어두운 곳도 가려진 것으로 본다. 바닥은 물건 밑 그늘을 남기려고 완전히 까만 곳만"""
    from scipy.ndimage import distance_transform_edt, binary_dilation
    up = np.zeros(len(z['R']), bool)
    if s is not None: d = s.sh.arrays(); c = d['cus'][:, 2].astype(int); up = np.array([bool(np.any(d['nrm'][c == i, 2] > .5)) for i in range(len(up))])
    for i, (x, y, w, h) in enumerate(z['R'][:, :4].astype(int)):
        q = np.s_[y:y + h, x:x + w]; a = z['s_lamp'][q]; v = a[a > .004]; lim = .002 if up[i] or not len(v) else max(.002, .08 * float(np.median(v))); m = binary_dilation(a < lim, np.ones((3, 3)))
        if m.all() or not m.any(): continue
        j, i_ = distance_transform_edt(m, return_distances=False, return_indices=True)
        for k in ('s_lamp', 's_win'): z[k] = z[k].copy(); z[k][q] = z[k][q][j, i_]
def stitch(n, z, q):
    """계단 벽: 아래층 꼭대기와 이어지는 바닥 1.2 m 를 아래층 밝기에 맞추고, 맨 위층은 천장 위(하늘이 보이는 곳) 값이 새지 않게 덮는다"""
    from scipy.ndimage import gaussian_filter1d
    unhide(q)
    for i in range(4):
        x, y, w, h = z['R'][i][:4].astype(int); X, Y = q['R'][i][:2].astype(int)
        for k in ('s_lamp', 's_win'):
            a = z[k][y:y + h, x:x + w].copy()
            if n[6:9] == 'top': a[62:] = a[61]
            if n[6:9] != 'bot' and i < 3: r = np.clip(gaussian_filter1d((q[k][Y + h - 1, X:X + w] + .008) / (a[0] + .008), 4.), .5, 2.); e = np.clip(1 - np.arange(h) / 24., 0, 1); a *= 1 + (r - 1)[None] * (e * e * (3 - 2 * e))[:, None]
            z[k][y:y + h, x:x + w] = a
def cutz(d, z):
    """벽 삼각형을 높이 z 에서 자른다: 천장이 높은 건물에서 z 위쪽만 늘어나므로(셰이더의 hy) 벽 그림자가 가구와 어긋나지 않게"""
    P, I = d['pos'], d['idx']; q = P[I][:, :, 2]; m = (q.min(1) < z - .01) & (q.max(1) > z + .01) & (np.abs(d['nrm'][I[:, 0], 2]) < .1)
    if not m.any(): return d
    A = {k: [v] for k, v in d.items() if k != 'idx'}; n = len(P); J = [I[~m]]
    def mid(a, b):
        nonlocal n
        t = (z - P[a, 2]) / (P[b, 2] - P[a, 2]); [A[k].append((d[k][a] * (1 - t) + d[k][b] * t)[None]) for k in A]; n += 1; return n - 1
    for t in I[m]:
        up = P[t, 2] > z + 1e-6; k = int(np.argmax(up)) if up.sum() == 1 else int(np.argmin(up)); a, b, c = np.roll(t, -k); e, f = mid(a, b), mid(a, c); J.append(np.array([(a, e, f), (e, b, c), (e, c, f)]))
    return {**{k: np.concatenate(v) for k, v in A.items()}, 'idx': np.concatenate(J)}
PG = 1024; HUNG = ('truss', 'hb', 'pend', 'crane')
def pack():
    """모든 모듈의 라이트맵 조각을 1024 쪽에 모으고 메시(UV2 확정)와 int.json 을 쓴다"""
    from PIL import Image
    NM = [n for n in allnames() if os.path.exists(f'{RB}/{n}.npz')]; miss = [n for n in allnames() if n not in NM]; Z = {n: np.load(f'{RB}/{n}.npz') for n in NM}; J = {}; pages = []; pos = {}
    for n in sorted(NM, key=lambda n: -int(Z[n]['wh'][1])):
        w, h = [int(v) for v in Z[n]['wh']]
        if w == 0: pos[n] = (0, 0, 0); continue
        best = None
        for pi, pg in enumerate(pages):
            for sh in pg:
                if sh[2] + w <= PG and h <= sh[1] and (best is None or sh[1] - h < best[0]): best = (sh[1] - h, pi, sh)
        if best and best[0] <= max(24, h * .35): _, pi, sh = best
        else:
            pi = next((i for i, pg in enumerate(pages) if pg[-1][0] + pg[-1][1] + h <= PG), None)
            if pi is None: pages.append([[0, h, 0]]); pi = len(pages) - 1; sh = pages[pi][0]
            else: sh = [pages[pi][-1][0] + pages[pi][-1][1], h, 0]; pages[pi].append(sh)
        pos[n] = (pi, sh[2], sh[0]); sh[2] += w
    IM = np.zeros((len(pages), 2, PG, PG), 'f4'); [os.remove(f'{EXP}/{f}') for f in os.listdir(EXP)]; tv = tt = 0
    for i, n in enumerate(NM):
        z = dict(Z[n]); pi, ox, oy = pos[n]; av = z['s_lamp'][z['s_lamp'] > .01] if 's_lamp' in z else []; av = float(av.mean()) if len(av) else .1; q = 1.25 if n.startswith('stair1') else .5 if n[:5] in ('lobby', 'clean') else min(1.35, max(1., (.085 / av) ** .6)) if n[0] != 'h' else 1.          # 현관 로비는 하얗게 날지 않게, 어두운 방은 조금만 올린다
        if 's_lamp' in z and len(z['R']): unhide(z, build(n))
        if n.startswith('stair1'): stitch(n, z, dict(Z['stair1mid' + n[9:]])); z['s_lamp'] = z['s_lamp'] + .015; z['f_lamp'] = z['f_lamp'] + .015
        for k_ in ('s_lamp', 'f_lamp'):
            if k_ in z: z[k_] = z[k_] * q
        w, h = [int(v) for v in z['wh']]; s = build(n); M = dict(id=i, W=round(s.W, 4), D=round(s.D, 4), H=round(s.H, 4), zs=s.zs, vis=s.vis, nm=s.nm, page=pi, doors=[[float(v) if not isinstance(v, str) else v for v in q] for q in s.doors], opens=[[float(v) for v in q[:3]] for q in s.opens], lamps=[[round(float(v), 3) for v in q] for q in s.lamps], blk=[[round(float(v), 3) for v in q] for q in s.blk]); fr = s.fr.arrays()
        if w:
            IM[pi, 0, oy:oy + h, ox:ox + w] = z['s_lamp']; IM[pi, 1, oy:oy + h, ox:ox + w] = z['s_win']; R = z['R']; g = lambda k: [round(float(v), 3) for v in (R[k][0] + ox, R[k][1] + oy, R[k][4], R[k][5])]
            if hasattr(s, 'bw'): M['bw'] = g(s.bw)
            if hasattr(s, 'wch'): M['wch'] = [g(s.wch[k]) for k in range(len(s.wch))]; M.update(eo=[round(float(v), 4) for v in s.eo], il=[round(float(v), 4) for v in s.il]) if getattr(s, 'pol', False) else None; M['ext'] = [round(float(v), 4) for v in (s.x0, s.x1, s.y0, s.y1)]
            sh = s.sh.arrays(); m = len(sh['pos']); uv = z['uv'][:m]; sh = dict(sh); sh['uv2'] = (uv + [ox, oy]) / PG; sh['col'] = sh['col'].copy(); sh['col'][:, 2] = pi / 255.; fu = weld(s.fu.arrays()); fu['uv2'] = np.zeros((len(fu['pos']), 2)); assert int(z['nfu']) == len(fu['pos']), (n, int(z['nfu']), len(fu['pos'])); fu['uv2'][z['fu_v']] = np.c_[z['f_lamp'], z['f_win']]; fu['uv2'] = np.clip(np.nan_to_num(fu['uv2']), 0, 2); d = cat2(sh, fu)
            if s.zs != 1 and abs(s.H - 2.7) < .01: d = cutz(d, 2.2)
            if s.back or n.startswith('link1'): d['pos'] = d['pos'].copy(); ye = s.D - .30; d['pos'][np.abs(d['pos'][:, 1] - ye) < 1e-3, 1] = ye + .10      # 깊이가 늘어난 방에서도 바닥·천장·옆벽 끝이 바깥벽 안쪽 면 밑으로 들어가게
            save(f'{EXP}/m_{n}.bin', weld(d), {}); tv += len(d['pos']); tt += len(d['idx'])
        if len(fr['idx']): fr = dict(fr); fr['col'] = fr['col'].copy(); k = (np.round(fr['col'][:, 1] * 255) == 7) & (np.round(fr['col'][:, 0] * 255) == 108); fr['col'][k, 2] = s.nm / 255.; save(f'{EXP}/f_{n}.bin', weld(fr), {}); M['front'] = 1; tv += len(fr['pos']); tt += len(fr['idx'])
        if hasattr(s, 'pl'):
            fl = z['s_lamp'][z['s_lamp'] > .004]; fw = z['s_win'][z['s_win'] > .004]; md = (float(np.median(fl)) if len(fl) else .1, float(np.median(fw)) if len(fw) else 0.)
            for i_, p_ in enumerate(s.pl):
                if p_[4] > 2.2 or p_[0] in HUNG: z['p_lamp'][i_], z['p_win'][i_] = md[0] * .75, md[1] * .75
            M['pl'] = [[p[0], *[round(v, 3) for v in p[1:]], round(float(a), 3), round(float(b), 3)] for p, a, b in zip(s.pl, z['p_lamp'], z['p_win'])]
        for k in ('hf', 'pool', 'name', 'rail', 'st', 'elev', 'stage'):
            if hasattr(s, k) and getattr(s, k): M[k] = json.loads(json.dumps(getattr(s, k), default=float))
        J[n] = M
    P = hspec()['m'].PR; miss += ['P_' + q for q in P if not os.path.exists(f'{RB}/P_{q}.npz')]
    for q in P:
        if os.path.exists(f'{RB}/P_{q}.npz'): z = np.load(f'{RB}/P_{q}.npz'); a = weld(P[q]().arrays()); assert len(a['pos']) == len(z['lamp']), q; a['uv2'] = np.c_[z['lamp'], z['win']] if q not in HUNG else np.repeat((.8 - .25 * a['nrm'][:, 2:3]), 2, 1); a['cus'] = 0 * a['cus']; save(f'{EXP}/p_{q}.bin', a, {}); tv += len(a['pos']); tt += len(a['idx'])
    e = lambda a: (np.sqrt(np.clip(a / 1.2, 0, 1)) * 255 + .5).astype('u1')
    import cv2; from concurrent.futures import ThreadPoolExecutor as TP; cv2.setNumThreads(1); dn = lambda a: cv2.fastNlMeansDenoising(e(a), None, h=4, templateWindowSize=5, searchWindowSize=11)
    with TP(4) as tp: D_ = list(tp.map(dn, [IM[i, q] for i in range(len(pages)) for q in (0, 1)]))
    for i in range(len(pages)): Image.fromarray(np.vstack(D_[2 * i:2 * i + 2])).save(f'{EXP}/lm_{i:02d}.png')
    json.dump(J, open(f'{EXP}/int.json', 'w'), ensure_ascii=False); print(len(NM), 'modules', len(pages), 'pages', 'verts', tv, 'tris', tt, 'missing', miss)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'view': view(a[1], a[2:] or list(rooms.MODS))
    if a[0] == 'bake': bake(a[1:] or allnames())
    if a[0] == 'props': props(a[1:], int(os.environ.get('SPP', 96)))
    if a[0] == 'refu': refu(a[1:])
    if a[0] == 'rewall': rewall(a[1:])
    if a[0] == 'holes': holes(a[1:] or allnames())
    if a[0] == 'stale': stale(a[1:] or allnames())
    if a[0] == 'pack': pack()
