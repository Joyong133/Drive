class_name U
## 해시 / 포맷 / 지오메트리 도우미
const AU := 1.495978707e11
const LY := 9.4607e15
const PC := 3.0857e16
const C := 299792458.0

static func h(a: int, b: int = 0, c: int = 0, d: int = 0) -> int:
	var x := a * 374761393 + b * 668265263 + c * 2147483647 + d * 1274126177 + 0x5bd1e995
	x = (x ^ ((x >> 13) & 0x7ffffffffffff)) * 1274126177
	x = (x ^ ((x >> 16) & 0xffffffffffff)) * 1103515245
	return (x ^ ((x >> 15) & 0x1ffffffffffff)) & 0x7fffffff

static func hf(a: int, b: int = 0, c: int = 0, d: int = 0) -> float:
	return float(h(a, b, c, d) % 1000003) / 1000003.0

static func rng(s: int) -> RandomNumberGenerator:
	var r := RandomNumberGenerator.new(); r.seed = s; return r

static func dist_str(m: float) -> String:
	m = absf(m)
	if m < 1000.0: return "%d m" % m
	if m < 1.0e6: return "%.1f km" % (m / 1e3)
	if m < 1.0e9: return "%s km" % comma(m / 1e3)
	if m < 0.1 * AU: return "%.1f만 km" % (m / 1e7)
	if m < 0.5 * LY: return "%.2f AU" % (m / AU)
	return "%.2f 광년" % (m / LY)

static func speed_str(v: float) -> String:
	v = absf(v)
	if v < 1000.0: return "%d m/s" % v
	if v < 0.05 * C: return "%s km/s" % comma(v / 1e3)
	return "%.2f c" % (v / C)

static func comma(v: float) -> String:
	var s := str(int(absf(v))); var o := ""
	while s.length() > 3:
		o = "," + s.right(3) + o; s = s.left(s.length() - 3)
	return ("-" if v < 0 else "") + s + o

static func time_str(sec: float) -> String:
	if sec > 86400.0 * 3: return "%d일" % (sec / 86400.0)
	if sec > 3600.0: return "%d시간 %d분" % [int(sec / 3600.0), int(sec / 60.0) % 60]
	if sec > 60.0: return "%d분 %d초" % [int(sec / 60.0), int(sec) % 60]
	return "%d초" % sec

static func damp(a: float, b: float, k: float, dt: float) -> float:
	return lerpf(a, b, 1.0 - exp(-k * dt))

static func star_color(cls: int) -> Color:
	return [Color(0.55, 0.68, 1.0), Color(0.65, 0.76, 1.0), Color(0.82, 0.88, 1.0), Color(1.0, 0.97, 0.92), Color(1.0, 0.92, 0.78), Color(1.0, 0.76, 0.5), Color(1.0, 0.5, 0.28), Color(0.85, 0.92, 1.0)][clampi(cls, 0, 7)]

static func shader_mat(path: String, prio := 0) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load(path); m.render_priority = prio
	if raw(): # 소프트웨어 렌더링 테스트: 비등방 필터 끔
		if not _rs.has(path): var q := Shader.new(); q.code = (m.shader as Shader).code.replace("_mipmap_anisotropic", "_mipmap").replace("#include \"", "#include \"res://shaders/"); _rs[path] = q
		m.shader = _rs[path]
	return m
static var _rs := {}
static var _raw := -1
static func raw() -> bool:
	if _raw < 0: _raw = 1 if OS.has_feature("editor") and "--raw" in OS.get_cmdline_user_args() else 0
	return _raw == 1
static func tex_arr(path: String) -> TextureLayered:
	var t: TextureLayered = load(path)
	if not raw(): return t
	if not _rs.has(path):
		var im: Array[Image] = []
		for i in t.get_layers():
			var g := t.get_layer_data(i); g.clear_mipmaps(); g.decompress()
			if g.get_width() > 512: g.resize(512, 512, Image.INTERPOLATE_BILINEAR)
			g.convert(Image.FORMAT_RGBA8); g.generate_mipmaps(); im.append(g)
		var o := Texture2DArray.new(); o.create_from_images(im); _rs[path] = o
	return _rs[path]

static func tex2(path: String) -> Texture2D:
	var t: Texture2D = load(path)
	if not raw(): return t
	if not _rs.has(path):
		var g := t.get_image(); g.clear_mipmaps(); g.decompress(); g.convert(Image.FORMAT_RGBA8); g.generate_mipmaps(); _rs[path] = ImageTexture.create_from_image(g)
	return _rs[path]

static func disc_mesh(nr: int, na: int) -> ArrayMesh:
	## x=반경 0..1, y=각도 (셰이더가 방향으로 변환)
	var v := PackedVector3Array(); var ix := PackedInt32Array()
	for i in nr + 1:
		for j in na + 1: v.append(Vector3(float(i) / nr, TAU * j / na, 0))
	for i in nr:
		for j in na:
			var a := i * (na + 1) + j
			ix.append_array([a, a + 1, a + na + 1, a + 1, a + na + 2, a + na + 1])
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr); return m

static func inst(parent: Node, mesh: Mesh, mat: Material, pos := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); mi.mesh = mesh; mi.position = pos
	if mat: mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi); return mi

static func always_visible(mi: GeometryInstance3D) -> void:
	mi.custom_aabb = AABB(Vector3(-1e5, -1e5, -1e5), Vector3(2e5, 2e5, 2e5))

static func label(parent: Node, text: String, size: float, pos: Vector3, col := Color.WHITE) -> Label3D:
	var l := Label3D.new(); l.text = text; l.font = G.font; l.font_size = 48; l.pixel_size = size / 48.0
	l.position = pos; l.modulate = col; l.outline_size = 0; l.shaded = false; l.double_sided = true
	parent.add_child(l); return l
