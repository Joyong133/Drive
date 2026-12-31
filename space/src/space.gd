class_name Space
extends Node3D
## 항성계 렌더러: 1:1 실척 천체를 무한원 임포스터로 그린다
var star := {}
var bodies: Array[Body] = []
var frame := Basis.IDENTITY          # 항성계 -> 월드
var sun_vis := 1.0
var sun_dir_sys := Vector3.UP
var sky_vp: SubViewport
var _bake_vp: SubViewport
var _bake_rect: ColorRect
var _bake_mat: ShaderMaterial
var _sky_mat: ShaderMaterial
var _disc_hi: ArrayMesh
var _disc_lo: ArrayMesh
var _ring_mesh: ArrayMesh
var _dome: MeshInstance3D
var _pts: Array[MeshInstance3D] = []
var _lines: MeshInstance3D
var _orbits: MeshInstance3D
var _detail: Texture2D
var _suntex: Texture2D
var hide_body: Body = null
var star_gain := 1.0 # 낮 하늘에서는 별이 묻힌다
var fade_all := 1.0
var obs := Vector3.ZERO              # 은하 좌표(pc)
var progress := 0.0
var low := false                     # 저품질 베이크
var only := ""                       # 개발용: 이 천체만 굽기

func _ready() -> void:
	_disc_hi = U.disc_mesh(24, 48); _disc_lo = U.disc_mesh(3, 24); _detail = load("res://assets/tex/detail.png"); _suntex = load("res://assets/tex/sun.png")
	var v := PackedVector3Array(); var ix := PackedInt32Array()
	for i in 129:
		for j in 3: v.append(Vector3(j / 2.0, TAU * i / 128.0, 0))
	for i in 128:
		for j in 2:
			var a := i * 3 + j; ix.append_array([a, a + 1, a + 3, a + 1, a + 4, a + 3])
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_INDEX] = ix; _ring_mesh = ArrayMesh.new(); _ring_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	_bake_vp = _vp(Vector2i(64, 64)); _bake_mat = U.shader_mat("res://shaders/bake_planet.gdshader"); _bake_rect = _rect(_bake_vp, _bake_mat)
	sky_vp = _vp(Vector2i(4096, 2048)); _sky_mat = U.shader_mat("res://shaders/bake_sky.gdshader"); _rect(sky_vp, _sky_mat); _sky_mat.set_shader_parameter("mw", load("res://assets/tex/milkyway.png"))
	var dm := U.shader_mat("res://shaders/skydome.gdshader", -127); dm.set_shader_parameter("sky", sky_vp.get_texture()); dm.set_shader_parameter("theta", PI); dm.set_shader_parameter("p_dir", Vector3(0, 0, -1)); _dome = _cel(_disc_hi, dm)
	for i in 2: _pts.append(_cel(null, U.shader_mat("res://shaders/starpoints.gdshader", -126)))
	_pts[0].mesh = G.cat.mesh_catalog()
	var im := PackedVector3Array(); var seg: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/data/constellations.json"))
	for i in seg: im.append(G.cat.pos[int(i)])
	_lines = _cel(_line_mesh(im), U.shader_mat("res://shaders/skylines.gdshader", -125)); _orbits = _cel(null, U.shader_mat("res://shaders/skylines.gdshader", -124)); _orbits.material_override.set_shader_parameter("color", Color(.15, .5, .7, .35))

func _line_mesh(v: PackedVector3Array) -> ArrayMesh:
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_LINES, arr); return m

func _vp(s: Vector2i) -> SubViewport:
	var v := SubViewport.new(); v.size = s; v.disable_3d = true; v.transparent_bg = true; v.render_target_update_mode = SubViewport.UPDATE_DISABLED; v.gui_disable_input = true; add_child(v); return v
func _rect(v: SubViewport, m: Material) -> ColorRect:
	var r := ColorRect.new(); r.set_anchors_preset(Control.PRESET_FULL_RECT); r.material = m; v.add_child(r); return r
func _cel(m: Mesh, mat: Material) -> MeshInstance3D:
	var mi := U.inst(self, m, mat); U.always_visible(mi); return mi

func _bake(b: Body, w: int, pass_id: int) -> Image:
	_bake_vp.size = Vector2i(w, w / 2); _bake_rect.size = _bake_vp.size; var K := {"rock": 0, "desert": 1, "terra": 2, "ice": 3, "lava": 4, "gas": 5, "toxic": 6, "crystal": 7, "icegiant": 10}
	var k: int = K[b.kind]; if b.poi == "europa": k = 8
	if b.poi == "io": k = 9
	var m := _bake_mat; m.set_shader_parameter("pass_id", pass_id); m.set_shader_parameter("kind", k); m.set_shader_parameter("seed", fmod(b.seed * 0.0137, 97.0))
	for i in 4: m.set_shader_parameter("c%d" % i, b.pal[i])
	m.set_shader_parameter("sea", b.sea); m.set_shader_parameter("cloud", b.cloud); m.set_shader_parameter("ice", b.ice); m.set_shader_parameter("crater", b.crater)
	_bake_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	return _bake_vp.get_texture().get_image()

static func ring_texture(sd: int) -> ImageTexture:
	var r := U.rng(sd); var n := FastNoiseLite.new(); n.seed = sd; n.frequency = .02; n.fractal_octaves = 5; var im := Image.create(1024, 4, false, Image.FORMAT_RGBA8); var c0 := Color.from_hsv(r.randf(), r.randf_range(.05, .35), r.randf_range(.6, .95)); var c1 := Color.from_hsv(r.randf(), r.randf_range(.05, .35), r.randf_range(.4, .8)); var gap := r.randf_range(.3, .75)
	for x in 1024:
		var u := x / 1024.0; var a := clampf(.55 + n.get_noise_1d(x) * 1.3, 0, 1) * smoothstep(0, .06, u) * smoothstep(1, .93, u) * (0.08 if absf(u - gap) < .02 else 1.0); var c := c0.lerp(c1, clampf(.5 + n.get_noise_1d(x + 5000) * 1.5, 0, 1)); c.a = a
		for y in 4: im.set_pixel(x, y, c)
	im.generate_mipmaps(); return ImageTexture.create_from_image(im)

func load_system(s: Dictionary) -> void:
	## 코루틴: 점프 터널 안에서 돌리며 천체 텍스처를 GPU로 굽는다
	progress = 0.0
	for b in bodies:
		if b.mi: b.mi.queue_free()
		if b.ringmi: b.ringmi.queue_free()
	bodies = Gen.system(s); star = s; obs = s.pos; hide_body = null; star_gain = 1.0
	for b in bodies: b.update(G.time)
	await _bake_sky(s)
	var todo := bodies.filter(func(b: Body) -> bool: return b.landable()); var n := 0
	for b: Body in bodies:
		if b.kind == "station" or (only and not b.is_star() and b.name != only and b.kind != only): continue
		if b.is_star(): _setup_star(b); continue
		if b.tex:
			b.ta = load("res://assets/tex/%s_a.png" % b.tex); b.tb = load("res://assets/tex/%s_b.png" % b.tex); b.img = (load("res://assets/tex/%s_m.png" % b.macro) as Texture2D).get_image()
		else:
			var big := b.parent.is_star() and not low; var ia: Image = await _bake(b, 2048 if big else 1024, 0); var ib: Image = await _bake(b, 1024 if big else 512, 1)
			var mc := ia.duplicate() as Image; mc.resize(512, 256, Image.INTERPOLATE_BILINEAR); var mb := ib.duplicate() as Image; mb.resize(512, 256, Image.INTERPOLATE_BILINEAR)
			b.img = Image.create(512, 256, false, Image.FORMAT_RGBA8); var da := mc.get_data(); var db := mb.get_data()
			for i in range(3, da.size(), 4): da[i] = db[i - 2]
			b.img.set_data(512, 256, false, Image.FORMAT_RGBA8, da)
			ia.generate_mipmaps(); ib.generate_mipmaps(); b.ta = ImageTexture.create_from_image(ia); b.tb = ImageTexture.create_from_image(ib)
		_setup_planet(b); n += 1; progress = float(n) / todo.size()
		await get_tree().process_frame
	_build_orbits(); progress = 1.0

func _bake_sky(s: Dictionary) -> void:
	var r := U.rng(hash(s.id) + 5); var m := _sky_mat; var gal: Basis = Catalog.gal_matrix(); if s.gal != 0: gal = gal * Basis(Vector3(r.randf(), 1, r.randf()).normalized(), U.hf(s.gal) * TAU)
	m.set_shader_parameter("gal", gal); m.set_shader_parameter("seed", r.randf() * 50.0); m.set_shader_parameter("mwgain", 2.3 if s.gal == 0 else 2.6); m.set_shader_parameter("mwtint", Color(1, 1, 1) if s.gal == 0 else Color.from_hsv(U.hf(s.gal, 3), .35, 1.0))
	var neb := 0.0 if s.id == "sol" else (r.randf_range(.25, .9) if r.randf() < .75 else 0.0); if s.gal != 0: neb = r.randf_range(.5, 1.0)
	var h := r.randf(); var cs := [Color.from_hsv(h, .75, .9), Color.from_hsv(fposmod(h + r.randf_range(.2, .5), 1), .7, .75), Color.from_hsv(fposmod(h + .08, 1), .3, 1)]; if s.has("neb"): cs = s.neb; neb = 1.15
	m.set_shader_parameter("neb", neb * .55); m.set_shader_parameter("spread", 1.0 if s.has("neb") else r.randf_range(.35, .75)); m.set_shader_parameter("nd", Vector3(r.randfn(), r.randfn() * .6, r.randfn()).normalized())
	for i in 3: m.set_shader_parameter("n%d" % (i + 1), cs[i])
	sky_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	_pts[0].visible = s.gal == 0; _pts[1].mesh = G.cat.mesh_procedural(s.pos, s.gal); _lines.visible = false
	await RenderingServer.frame_post_draw

func _setup_star(b: Body) -> void:
	if b.kind == "bh":
		b.mat = U.shader_mat("res://shaders/blackhole.gdshader"); b.mat.set_shader_parameter("sky", sky_vp.get_texture()); var r := U.rng(b.seed); b.mat.set_shader_parameter("disk_n", Vector3(r.randf_range(-.3, .3), 1, r.randf_range(-.3, .3)).normalized()); b.mat.set_shader_parameter("disk_col", Color.from_hsv(r.randf_range(.02, .1), .75, 1) if r.randf() < .8 else Color(.4, .6, 1))
	else:
		b.mat = U.shader_mat("res://shaders/star.gdshader"); b.mat.set_shader_parameter("surf", _suntex); b.mat.set_shader_parameter("color", star_col(b))
	b.mi = _cel(_disc_hi, b.mat)

static func star_col(b: Body) -> Color:
	if b.kind == "neutron": return Color(.6, .75, 1)
	if b.kind == "bh": return Color(1, .75, .5)
	var t := b.temp; return U.star_color(0 if t > 28000 else 1 if t > 10000 else 2 if t > 7600 else 3 if t > 6000 else 4 if t > 5200 else 5 if t > 3800 else 6)

func _setup_planet(b: Body) -> void:
	var m := U.shader_mat("res://shaders/planet.gdshader"); b.mat = m
	m.set_shader_parameter("tex_a", b.ta); m.set_shader_parameter("tex_b", b.tb); m.set_shader_parameter("detail", _detail); m.set_shader_parameter("tex_w", float(b.ta.get_width()))
	m.set_shader_parameter("sun_col", star_col(bodies[0]).lerp(Color.WHITE, .55)); m.set_shader_parameter("atm_col", b.atm_col); m.set_shader_parameter("atm", b.atm); m.set_shader_parameter("atm_h", .012 + .012 * b.atm); m.set_shader_parameter("bump", 0.0 if b.is_gas() or b.name == "금성" else .55); m.set_shader_parameter("gas", 1.0 if b.is_gas() or b.name == "금성" else 0.0)
	m.set_shader_parameter("emis_col", Color(1, .32, .06) if b.kind == "lava" else (b.pal[3] if b.kind == "crystal" else Color(1, .75, .42)))
	if b.ring.y > 0.0:
		var rt: Texture2D = load("res://assets/tex/%s.png" % b.ring_tex) if b.ring_tex else ring_texture(b.seed); m.set_shader_parameter("ring_tex", rt); m.set_shader_parameter("ring_r", b.ring); m.set_shader_parameter("ring_n", b.pole())
		var rm := U.shader_mat("res://shaders/ring.gdshader"); rm.set_shader_parameter("ring_tex", rt); rm.set_shader_parameter("ring_r", b.ring); rm.set_shader_parameter("sun_col", star_col(bodies[0]).lerp(Color.WHITE, .5)); b.ringmi = _cel(_ring_mesh, rm)
	b.mi = _cel(_disc_hi, m)
	var dm := U.shader_mat("res://shaders/dot.gdshader", -123); dm.set_shader_parameter("color", b.atm_col.lerp(Color.WHITE, .5) if b.atm > .3 else Color(.9, .87, .8)); b.mi.set_meta("dot", dm)

func _build_orbits() -> void:
	var v := PackedVector3Array()
	for b in bodies:
		if b.a <= 0.0 or not b.parent.is_star(): continue
		var o := []
		for i in 129: var p := b._orbit(b.period * i / 128.0); o.append(Vector3(p[0] / U.AU, p[1] / U.AU, p[2] / U.AU))
		for i in 128: v.append(o[i]); v.append(o[i + 1])
	_orbits.mesh = _line_mesh(v) if v.size() else null

func tick() -> void:
	for b in bodies: b.update(G.time)

func render(px: float, py: float, pz: float, fr: Basis, warp := 0.0) -> void:
	frame = fr; RenderingServer.global_shader_parameter_set("u_frame", Projection(Transform3D(fr, Vector3.ZERO))); visible = warp < .98
	if bodies.is_empty(): return
	var s0 := bodies[0]; var o := obs + Vector3(px / U.PC, py / U.PC, pz / U.PC)
	for p in _pts: p.material_override.set_shader_parameter("obs", o); p.material_override.set_shader_parameter("gain", star_gain)
	_lines.visible = G.opt("lines") >= 1 and star.gal == 0 and star.pos.length() < 6.0; _orbits.visible = G.opt("lines") >= 1 and hide_body == null
	if _lines.visible: _lines.material_override.set_shader_parameter("obs", o)
	if _orbits.visible: _orbits.material_override.set_shader_parameter("obs", Vector3(px / U.AU, py / U.AU, pz / U.AU))
	var order: Array[Body] = []
	for b in bodies:
		var dx := b.x - px; var dy := b.y - py; var dz := b.z - pz; b.dist = sqrt(dx * dx + dy * dy + dz * dz); var k := 1.0 / maxf(b.dist, 1.0); b.dir = Vector3(dx * k, dy * k, dz * k).normalized()
		if b.mi: order.append(b)
	sun_dir_sys = s0.dir; sun_vis = 1.0
	order.sort_custom(func(a, c): return a.dist > c.dist); var pr := -110
	for b in order:
		pr += 2; var q := b.dist / b.R; var mi := b.mi; mi.visible = b != hide_body
		if b.is_star():
			b.mat.render_priority = pr; b.mat.set_shader_parameter("p_dir", b.dir)
			if b.kind == "bh": b.mat.set_shader_parameter("dist", q); b.mat.set_shader_parameter("theta", PI if q < 17.0 else asin(16.0 / q) * 1.02); continue
			var ang := 1.0 / q; b.mat.set_shader_parameter("dist", maxf(q, 1.0005)); b.mat.set_shader_parameter("ang", ang); var th := clampf(maxf(ang * 6.0, .32), 0, PI); b.mat.set_shader_parameter("theta", PI if q < 3.0 else th); b.mat.set_shader_parameter("glare", clampf(pow(ang / .0046, .5), .12, 1.4) * (1.0 - .93 * smoothstep(.015, .25, ang)))
			continue
		var ah := 1.0 + (.012 + .012 * b.atm) * 3.0 if b.atm > 0.0 else 1.0
		if q > 900.0:
			var dm: ShaderMaterial = mi.get_meta("dot"); mi.material_override = dm; mi.mesh = _disc_lo; dm.set_shader_parameter("p_dir", b.dir); dm.set_shader_parameter("theta", .0035); var ph := .5 - .5 * b.dir.dot(-(Vector3(b.x - s0.x, b.y - s0.y, b.z - s0.z).normalized())); dm.set_shader_parameter("gain", clampf(pow(900.0 / q, .45) * (.35 + ph), .0, 1.2) * lerpf(.15, 1.0, star_gain))
			if b.ringmi: b.ringmi.visible = false
			continue
		mi.mesh = _disc_hi if q < 40.0 else _disc_lo
		var m := b.mat; mi.material_override = m; m.render_priority = pr; var sd := Vector3(s0.x - b.x, s0.y - b.y, s0.z - b.z).normalized(); var R := b.rot(G.time).transposed()
		m.set_shader_parameter("p_dir", b.dir); m.set_shader_parameter("dist", maxf(q, 1.00002)); m.set_shader_parameter("theta", PI if q < ah + .03 else minf(asin(minf(ah / q, 1.0)) * 1.04, PI)); m.set_shader_parameter("rot", R); m.set_shader_parameter("sun_dir", sd); m.set_shader_parameter("cloud_shift", fmod(G.time * 2e-6, 1.0))
		if b.ringmi:
			b.ringmi.visible = mi.visible; var rm: ShaderMaterial = b.ringmi.material_override; rm.render_priority = pr + 1; rm.set_shader_parameter("p_dir", b.dir); rm.set_shader_parameter("dist", q); rm.set_shader_parameter("rot", R); rm.set_shader_parameter("sun_dir", sd)
		# 태양 가림(식)
		if b.dist < s0.dist and b != hide_body:
			var sep := b.dir.angle_to(s0.dir); var ra := asin(clampf(b.R / b.dist, 0, 1)); var rs := asin(clampf(s0.R / s0.dist, 0, 1)); sun_vis = minf(sun_vis, smoothstep(ra - rs, ra + rs, sep))
	RenderingServer.global_shader_parameter_set("u_sun", (fr * s0.dir).normalized())

func nearest(solid := false) -> Body:
	var n: Body = null; var d := 1e30
	for b in bodies:
		if solid and b.kind == "station": continue
		var k := b.dist - b.R
		if k < d: d = k; n = b
	return n
