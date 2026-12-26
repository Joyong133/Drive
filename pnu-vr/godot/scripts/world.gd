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
func _init(): sky(); ground()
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
	m.set_shader_parameter("lm", l)
	for f in files("ground"): inst(load(f), m)
