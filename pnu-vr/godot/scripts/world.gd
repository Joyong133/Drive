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
func _init():
	sky(); ground(); buildings(); trees = preload("res://scripts/trees.gd").new(); add_child(trees); trees.setup(self)
	if ResourceLoader.exists("res://gen/oplace.res"): props = preload("res://scripts/props.gd").new(); add_child(props); props.setup(self)
	if ResourceLoader.exists("res://gen/inter.res"): inner = preload("res://scripts/interior.gd").new(); add_child(inner); inner.setup(self)
func sky():
	var e := Environment.new(); e.background_mode = Environment.BG_SKY; e.sky = Sky.new(); e.sky.sky_material = mat("sky", {tex = "sky"}); e.sky.radiance_size = Sky.RADIANCE_SIZE_32; e.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED; e.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	var w := WorldEnvironment.new(); w.environment = e; add_child(w)
func inst(m: Mesh, mt: Material, p: Node = self) -> MeshInstance3D:
	var i := MeshInstance3D.new(); i.mesh = m; i.material_override = mt; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; p.add_child(i); return i
func files(d: String) -> Array:
	var r := []
	for f in DirAccess.get_files_at("res://gen/" + d): r.append("res://gen/%s/%s" % [d, f.trim_suffix(".remap")])
	return r
func ground():
	var m := mat("ground", {ta = "ground_a", tn = "ground_n", noise = "noise", env_tex = "env"}); var l = T("ground_lm")
	if l == null: var i := Image.create(4, 4, false, Image.FORMAT_RGBA8); i.fill(Color(.55, .58, .67, 1)); l = ImageTexture.create_from_image(i)
	m.set_shader_parameter("lm", l); ground_mat = m
	for f in files("ground"): inst(load(f), m)

# ---------- 건물 외관: 가까우면 LOD0(칸 모듈 인스턴스), 멀면 LOD1(칸 텍스처)
var bld := {}; var kit := {}; var m0: ShaderMaterial; var m1: ShaderMaterial; var ms: ShaderMaterial; var near := {}
func flat_lm(c: Color) -> Texture: var i := Image.create(4, 4, false, Image.FORMAT_RGBA8); i.fill(c); return ImageTexture.create_from_image(i)
func buildings():
	var lm = T("fac_lm"); if lm == null: lm = flat_lm(Color(.48, .51, .58, 1))
	var p := {rm = "room_a", noise = "noise", env_tex = "env", lm = lm, ta = "facade_a", tn = "facade_n"}; m0 = mat("fac0", p); ms = mat("facs", p); p.erase("ta"); p.erase("tn"); p.ba = "bay_a"; p.bn = "bay_n"; m1 = mat("fac1", p)
	bld = load("res://gen/bld.res").d
	for f in files("fac"):
		var n: String = f.get_file().get_basename(); var i := inst(load(f), ms if n.begins_with("s_") or n.begins_with("ts_") else m1)
		if n.begins_with("l_"): bld[n.substr(2)].lod1 = i
	for b in bld.values(): var q = b.box; b.aabb = AABB(Vector3(q[0], q[2], -q[4]), Vector3(q[3] - q[0], q[5] - q[2], q[4] - q[1]))
func kitmesh(n: String) -> Mesh:
	if not kit.has(n): kit[n] = load("res://gen/kit/%s.res" % n)
	return kit[n]
func lod0(b: Dictionary, on: bool):
	if on == b.has("mm"): return
	b.lod1.visible = not on
	if not on:
		for x in b.mm: x.queue_free()
		b.erase("mm"); return
	b.mm = []
	for g in b.inst:
		var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.use_colors = true; m.use_custom_data = true; m.mesh = kitmesh(g[0]); m.instance_count = g[1].size() / 20; m.buffer = g[1]; m.custom_aabb = b.aabb.grow(1.)
		var i := MultiMeshInstance3D.new(); i.multimesh = m; i.material_override = m0; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(i); b.mm.append(i)
func preview_at(p: Vector3): 
	for b in bld.values(): var c := p.clamp(b.aabb.position, b.aabb.end); lod0(b, c.distance_to(p) < 70.)
	trees.update(p, true)
	if props: props.update(p, true)
	var ins: bool = inner != null and inner.preview_at(p); RenderingServer.global_shader_parameter_set("g_exposure", 1.7 if ins else .64)
