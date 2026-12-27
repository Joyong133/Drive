extends Node3D
## 월드 조립: 하늘, 바닥, 건물, 나무, 소품
const TexPack = preload("res://scripts/texpack.gd")
var tex := {}
func T(n: String) -> Texture:
	if not tex.has(n): tex[n] = TexPack.tex(n) if ResourceLoader.exists("res://gen/tex/%s.res" % n) else null
	return tex[n]
func mat(sh: String, p := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % sh)
	for q in p: m.set_shader_parameter(q, T(p[q]) if p[q] is String else p[q])
	return m
var trees
var inner
var props
var ground_mat: ShaderMaterial
var out := Node3D.new()                           # 바깥에 보이는 것 전부
var pk = preload("res://scripts/park.gd").new(); var park_mat: ShaderMaterial          # 지하주차장
func _init(staged := false):
	add_child(out); pk.setup(self)
	if not staged: for s in stages(false): s.call()
func stages(all := true) -> Array[Callable]:      # 불러오기를 짧은 단계로 나눈 것(all: 메시까지 전부 미리)
	var L: Array[Callable] = []
	if all:
		for f in files("tex"):
			var n: String = f.get_file().get_basename()
			if n != "intlm" and n != "pal": L.append(T.bind(n))
	L.append_array([sky, ground, faraway, buildings])
	L.append(func(): trees = preload("res://scripts/trees.gd").new(); out.add_child(trees); trees.setup(self))
	L.append(func(): props = preload("res://scripts/props.gd").new(); out.add_child(props); props.setup(self))
	inner = preload("res://scripts/interior.gd").new(); add_child(inner); L.append_array(inner.stages(self))
	if all:
		for d in ["int", "kit", "oprop"]:
			var F := files(d)
			for i in range(0, F.size(), 24): L.append(pre.bind(d, F.slice(i, i + 24)))
	return L
var keep := []
func pre(d: String, F: Array):
	for f in F:
		var n: String = f.get_file().get_basename(); var m = load(f)
		if d == "int": inner.ms[n] = m
		elif d == "kit": kit[n] = m
		else: keep.append(m)
func sky():
	var e := Environment.new(); e.background_mode = Environment.BG_SKY; e.sky = Sky.new(); e.sky.sky_material = mat("sky", {tex = "sky"}); e.sky.radiance_size = Sky.RADIANCE_SIZE_32; e.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED; e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	var w := WorldEnvironment.new(); w.environment = e; add_child(w)
func inst(m: Mesh, mt: Material, p: Node = null) -> MeshInstance3D:
	var i := MeshInstance3D.new(); i.mesh = m; i.material_override = mt; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; (p if p else out).add_child(i); return i
func files(d: String) -> Array:
	var r := []
	for f in DirAccess.get_files_at("res://gen/" + d): r.append("res://gen/%s/%s" % [d, f.trim_suffix(".remap")])
	return r
func ground():
	var m := mat("ground", {ta = "ground_a", tn = "ground_n", noise = "noise", env_tex = "env"}); var l = T("ground_l"); var lc = T("ground_c")
	if l == null: var i := Image.create_empty(4, 4, false, Image.FORMAT_RGBA8); i.fill(Color(.55, .58, .67, 1)); l = ImageTexture.create_from_image(i); lc = l
	m.set_shader_parameter("lm", l); m.set_shader_parameter("lc", lc); ground_mat = m
	park_mat = mat("park", {ta = "ground_a", tn = "ground_n", noise = "noise", env_tex = "env", pl = "park_l", pc = "park_c"})
	for f in files("ground"):                      # g_ 가까운 조각(96 m)  f_ 먼 바닥(192 m, 턱 없음)  p_ 현관·계단  b_ 다리와 굴(늘 보임)  u_ 지하주차장 안  k_ 그 안을 안 그릴 때 굴 끝을 막는 판
		var q: PackedStringArray = f.get_file().get_basename().split("_"); var i := inst(load(f), park_mat if q[0] == "u" else m, pk.und if q[0] == "u" else self if q[0] == "b" else out)
		if q[0] == "k": pk.plug.append(i)
		if q[0] in ["b", "u", "k"]: continue
		var c := Vector2i(int(q[1]), int(q[2])); if q[0] == "g": c = Vector2i(floori(c.x / 2.), floori(c.y / 2.))
		if not gr.has(c): gr[c] = {g = [], f = [], p = [], r = Rect2(c.x * 192., -(c.y + 1) * 192., 192., 192.)}
		gr[c][q[0]].append(i)
	groundlod(Vector3(1e6, 0, 0))
var gr := {}
func groundlod(p: Vector3, q := 1.):               # 가까운 묶음만 자세한 바닥으로
	var v := Vector2(p.x, p.z)
	for c in gr:
		var G: Dictionary = gr[c]; var d := v.clamp(G.r.position, G.r.end).distance_to(v); var on: bool = d < (58. if G.get("on", false) else 50.) * q; var pon: bool = d < (135. if G.get("pon", false) else 120.) * q
		if not G.has("on") or on != G.on:
			G.on = on
			for i in G.g: i.visible = on
			for i in G.f: i.visible = not on
		if not G.has("pon") or pon != G.pon:
			G.pon = pon
			for i in G.p: i.visible = pon

var fm := []
func faraway():                                    # 캠퍼스 밖: 산, 부산 시가지, 먼 나무
	if not ResourceLoader.exists("res://gen/far/g.res"): return
	var g := mat("farg", {t0 = "far_edge", t1 = "far_near", t2 = "far_wide", noise = "noise"}); var b := mat("farb", {env_tex = "env"}); fm = [g, b]
	for f in files("far"): inst(load(f), g if f.ends_with("/g.res") else b)

# ---------- 건물 외관: 가까우면 LOD0(칸 모듈 인스턴스), 멀면 LOD1(칸 텍스처)
var bld := {}; var kit := {}; var m0: ShaderMaterial; var m1: ShaderMaterial; var ms: ShaderMaterial; var near := {}
func flat_lm(c: Color) -> Texture: var i := Image.create_empty(4, 4, false, Image.FORMAT_RGBA8); i.fill(c); return ImageTexture.create_from_image(i)
func buildings():
	var lm = T("fac_l"); var lc = T("fac_c"); if lm == null: lm = flat_lm(Color(.51, .51, .51, 1)); lc = flat_lm(Color(.46, .5, .64, 1))
	var p := {rm = "room_a", noise = "noise", env_tex = "env", lm = lm, lc = lc, ta = "facade_a", tn = "facade_n"}; m0 = mat("fac0", p); ms = mat("facs", p); p.erase("ta"); p.erase("tn"); p.ba = "bay_a"; p.bn = "bay_n"; m1 = mat("fac1", p)
	bld = load("res://gen/bld.res").d
	for f in files("fac"):
		var n: String = f.get_file().get_basename(); var i := inst(load(f), ms if n.begins_with("s_") or n.begins_with("ts_") else m1)
		if n.begins_with("l_"): bld[n.substr(2)].lod1 = i
	for b in bld.values(): var q = b.box; b.aabb = AABB(Vector3(q[0], q[2], -q[4]), Vector3(q[3] - q[0], q[5] - q[2], q[4] - q[1]))
func kitmesh(n: String) -> Mesh:
	if not kit.has(n): kit[n] = load("res://gen/kit/%s.res" % n)
	return kit[n]
var queue: Array[Callable] = []
func lod0(b: Dictionary, on: bool, now := true):
	if on == b.has("mm"): return
	if not on:
		b.lod1.visible = true
		for x in b.mm: x.queue_free()
		b.erase("mm")
		if b.has("shut"): b.shut.queue_free(); b.erase("shut")
		return
	var L := []; b.mm = L; var left := [b.inst.size()]; var bid = b.get("id", bld.find_key(b)); b.id = bid
	if inner: b.shut = inner.shut(bid)
	for g in b.inst:
		var j := func():
			if b.get("mm") != L: return            # 그 사이 꺼졌다
			var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_colors = true; m.use_custom_data = true; m.mesh = kitmesh(g[0]); m.instance_count = g[1].size() / 20; m.buffer = g[1]; m.custom_aabb = b.aabb.grow(1.)
			var i := MultiMeshInstance3D.new(); i.multimesh = m; i.material_override = m0; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; i.visible = false; out.add_child(i); L.append(i); left[0] -= 1
			if left[0] == 0:
				b.lod1.visible = false
				for q in L: q.visible = true
		if now: j.call()
		else: queue.append(j)
func preview_at(p: Vector3): 
	for b in bld.values(): var c := p.clamp(b.aabb.position, b.aabb.end); lod0(b, c.distance_to(p) < 70.)
	groundlod(p); trees.update(p, true)
	if props: props.update(p, true)
	var ins: bool = inner != null and inner.preview_at(p); RenderingServer.global_shader_parameter_set("g_exposure", 1.7 if ins else .64)
