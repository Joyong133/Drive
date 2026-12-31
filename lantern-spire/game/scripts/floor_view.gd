class_name FloorView extends Node3D
## Builds everything visible on a floor from its bake.
var bk: FloorBake; var bio: Dictionary; var info: Dictionary; var env: Environment; var sun: DirectionalLight3D; var mood: Array; var lit := 0.0; var base := {}; var motes: CPUParticles3D; var liquid: MeshInstance3D; var spin := []; var halos := []
static var tuft: ArrayMesh
static func lin(c: String) -> Color: return Color.html(c).srgb_to_linear()
func build(n: int, fl: Dictionary, bi: Dictionary, md: Array) -> void:
	bk = FloorBake.open(n); bio = bi; info = fl; mood = md
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/terrain.gdshader"); var i := 0
	for k in [["g", bi.ground], ["p", bi.path], ["w", bi.wall]]:
		m.set_shader_parameter(k[0] + "_a", Mats.env_tex(k[1], "d")); m.set_shader_parameter(k[0] + "_n", Mats.env_tex(k[1], "n")); var c := lin(bi.tint[i]); var lu := c.get_luminance(); c = c.lerp(Color(lu, lu, lu), .25); var g := minf(Mats.GAIN.get(k[1], 1.0), 14.0); m.set_shader_parameter(k[0] + "_t", Vector3(c.r, c.g, c.b) * g * 1.65); i += 1
	m.set_shader_parameter("t_light", bk.light); m.set_shader_parameter("t_glow", bk.glow); var gc := lin(bi.glow); m.set_shader_parameter("gcol", Vector3(gc.r, gc.g, gc.b)); m.set_shader_parameter("l_map", Vector4(bk.x0, bk.z0, 1.0 / bk.hd.lsize[0], 1.0 / bk.hd.lsize[1])); m.set_shader_parameter("wet", {"b3": .7, "b9": .35, "b10": .6, "b5": .3, "b2": .25}.get(bi.key, 0.0)); m.set_shader_parameter("sat", {"b9": Vector3(.4, .0, .15), "b10": Vector3(.2, .3, .3), "b6": Vector3(.2, .4, .4), "b5": Vector3(.5, .3, .5), "b7": Vector3(.15, .2, .2), "b8": Vector3(.35, .35, .40), "b4": Vector3(.35, .4, .4)}.get(bi.key, Vector3(.55, .5, .5)))
	var t := MeshInstance3D.new(); t.mesh = bk.mesh; t.material_override = m; add_child(t)
	_props(); _grass(); _liquid(); _environment(); _motes()
	set_lit(0.0)
func _props() -> void:
	for nm in bk.hd.props:
		var me := Mats.prop(nm); var cells := {}; var cs := 1000.0 if nm in ["gate", "great_lantern"] else (13.0 if nm == "g_tree" else 26.0)
		for p in bk.hd.props[nm]: var k := Vector2i(int(p[0] / cs), int(p[2] / cs)); cells.get_or_add(k, []).append(p)
		for k in cells:
			var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = me; mm.instance_count = cells[k].size(); var i := 0
			for p in cells[k]: mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, p[3]).scaled(Vector3.ONE * p[4]), Vector3(p[0], p[1], p[2]))); i += 1
			var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; add_child(mi); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if nm in ["g_fern", "a_books", "m_cluster", "w_fence", "s_cart", "a_coral", "t_candle", "brazier", "lamppost"]: mi.visibility_range_end = 46.0
			if nm == "g_tree": mi.visibility_range_end = 62.0
			mi.lod_bias = .55
		for p in bk.hd.props[nm]:
			var b := Basis(Vector3.UP, p[3]).scaled(Vector3.ONE * p[4]); var o := Vector3(p[0], p[1], p[2])
			match nm:
				"lamppost": halos.append([o + b * Vector3(.48, 2.28, 0), .9, false])
				"m_stall": halos.append([o + b * Vector3(0, 2.1, .9), 1.5, true])
				"s_frame": halos.append([o + b * Vector3(.5, 2.82, .12), .9, true])
				"t_candle": halos.append([o + b * Vector3(0, 2.0, 0), .8, true])
				"w_mill": var v := MeshInstance3D.new(); v.mesh = Mats.prop("w_vane"); v.transform = Transform3D(b, o + b * Vector3(0, 5.0, 1.95)); add_child(v); spin.append([v, .35])
				"w_vane": pass
static func make_tuft() -> ArrayMesh:
	if tuft: return tuft
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var r := RandomNumberGenerator.new(); r.seed = 4
	for k in 6:
		var a := k * 1.05 + r.randf() * .5; var d := Vector3(sin(a), 0, cos(a)); var s := d.cross(Vector3.UP) * .032; var o := d * r.randf_range(.02, .15); var h := r.randf_range(.26, .46); var n := (d + Vector3.UP * .6).normalized()
		var p := [o - s, o + s, o + d * .07 + Vector3.UP * h * .6 - s * .7, o + d * .07 + Vector3.UP * h * .6 + s * .7, o + d * .20 + Vector3.UP * h]
		for q in [[0, 1, 2], [1, 3, 2], [2, 3, 4]]: for i in q: st.set_normal(n); st.set_uv(Vector2(0, [0.0, 0.0, .6, .6, 1.0][i])); st.add_vertex(p[i])
	tuft = st.commit(); return tuft
func _grass() -> void:
	if bk.grass.is_empty(): return
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/grass.gdshader"); m.set_shader_parameter("a", Color.html(bio.grasscol[0])); m.set_shader_parameter("b", Color.html(bio.grasscol[1])); m.set_shader_parameter("glow", .5 if bio.key == "b5" else 0.0); m.set_shader_parameter("tall", {"b4": 1.45, "b8": .8}.get(bio.key, 1.0)); var cells := {}
	for g in bk.grass: var k := Vector2i(floori(g.x / 9.0), floori(g.z / 9.0)); cells.get_or_add(k, []).append(g)
	for k in cells:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = make_tuft(); mm.instance_count = cells[k].size(); var i := 0
		for g in cells[k]: var sh := floorf(g.w / 10.0); var s: float = g.w - sh * 10.0; mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, g.x * 7.3 + g.z * 3.1).scaled(Vector3(1.5, s * 1.15, 1.5)), Vector3(g.x, g.y - .02, g.z))); mm.set_instance_custom_data(i, Color(fposmod(g.x * 3.7 + g.z * 1.9, 1.0), sh / 9.0, 0, 0)); i += 1
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = m; mi.visibility_range_end = 23.0; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)
static var _noise: Texture2D
static func noise() -> Texture2D:
	if _noise == null:
		var f := FastNoiseLite.new(); f.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; f.frequency = .018; f.fractal_octaves = 4; var im := f.get_seamless_image(256, 256); im.convert(Image.FORMAT_L8); im.generate_mipmaps(); _noise = ImageTexture.create_from_image(im)
	return _noise
func _liquid() -> void:
	if bio.liquid == "": return
	var pm := PlaneMesh.new(); pm.size = Vector2(420, 420) if bio.liquid == "cloud" else Vector2(bk.nx, bk.nz) * bk.res; liquid = MeshInstance3D.new(); liquid.mesh = pm; var m := ShaderMaterial.new(); m.shader = load("res://shaders/liquid.gdshader"); var k: int = {"water": 0, "cloud": 1, "lava": 2, "glow": 3}[bio.liquid]; m.set_shader_parameter("kind", k)
	var c: Array = {"water": ["#0c2a34", "#3c8090"], "cloud": [bio.fog, "#fff4e0"], "lava": ["#000000", "#ff6010"], "glow": ["#0c1840", "#40a8d0"]}[bio.liquid]; m.set_shader_parameter("a", Color.html(c[0])); m.set_shader_parameter("b", Color.html(c[1])); m.set_shader_parameter("t_n", Mats.env_tex("snow_02", "n")); m.set_shader_parameter("t_noise", noise()); liquid.material_override = m
	liquid.position = Vector3(bk.x0 + bk.nx * bk.res * .5, float(bk.hd.low) + {"water": .07, "cloud": -12.0, "lava": -1.25, "glow": -.16}[bio.liquid], bk.z0 + bk.nz * bk.res * .5); add_child(liquid)
func _environment() -> void:
	env = Environment.new(); env.background_mode = Environment.BG_SKY; var pm := PanoramaSkyMaterial.new(); pm.panorama = load("res://assets/env/sky_%s.jpg" % (bio.sky if bk.hd.n > 0 else "hub")); var sky := Sky.new(); sky.sky_material = pm; sky.radiance_size = Sky.RADIANCE_SIZE_128; env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color.html(bio.amb); env.ambient_light_sky_contribution = .45; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; env.tonemap_mode = Environment.TONE_MAPPER_ACES; env.tonemap_white = 5.0
	env.fog_enabled = true; env.fog_mode = Environment.FOG_MODE_EXPONENTIAL; env.fog_light_color = Color.html(bio.fog); env.fog_density = bio.fogd * mood[3]; env.fog_sky_affect = clampf(.14 * mood[3], .06, .6) if bio.style != "cave" else .9; env.fog_sun_scatter = .12
	sun = DirectionalLight3D.new(); var s := Vector3(bk.hd.sun[0], bk.hd.sun[1], bk.hd.sun[2]); add_child(sun); sun.look_at_from_position(s * 10.0, Vector3.ZERO, Vector3.UP); sun.light_color = Color.html(bio.sun) * Color.html(mood[0]); sun.shadow_enabled = false
	base = {"sun": bio.sune * mood[1] * 1.6, "amb": .85 * mood[2] * {"b9": 1.7, "b7": 1.3, "b2": 1.15}.get(bio.key, 1.0), "sky": {"b9": .45, "b4": .85}.get(bio.key, 1.0), "exp": mood[4]}
func _motes() -> void:
	var c: Dictionary = {"pollen": ["#fff0a0", .02, .10, 70], "dust": ["#c8e8ff", .015, -.05, 60], "bubble": ["#a0f0ff", .03, .35, 60], "seed": ["#fff4d8", .025, .08, 60], "spore": ["#80f0ff", .03, .16, 90], "snow": ["#ffffff", .03, -.8, 170], "ember": ["#ff8030", .025, .7, 100], "sand": ["#ffe0a0", .016, .0, 80], "mote": ["#ffd8a0", .015, -.04, 60], "star": ["#c8d8ff", .025, .12, 80]}
	var q: Array = c[bio.part]; var p := CPUParticles3D.new(); p.amount = q[3]; p.lifetime = 7.0; p.preprocess = 7.0; p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX; p.emission_box_extents = Vector3(13, 5, 13); p.direction = Vector3(.3, signf(q[2]), .2); p.spread = 35; p.gravity = Vector3.ZERO; p.initial_velocity_min = absf(q[2]) * .6; p.initial_velocity_max = absf(q[2]) * 1.3 + .1
	if bio.part == "sand": p.direction = Vector3(1, .02, .3); p.spread = 8; p.initial_velocity_min = 2.5; p.initial_velocity_max = 5.0
	var me := QuadMesh.new(); me.size = Vector2.ONE * q[1] * 2.2; me.material = Fx.dot(Color.html(q[0])); p.mesh = me; p.scale_amount_min = .5; p.scale_amount_max = 1.4; p.local_coords = false; p.position.y = 3; var cv := Curve.new(); cv.add_point(Vector2(0, 0)); cv.add_point(Vector2(.2, 1)); cv.add_point(Vector2(.8, 1)); cv.add_point(Vector2(1, 0)); p.scale_amount_curve = cv; motes = p; add_child(p)
func add_halos() -> void:
	for h in halos: var b := Fx.halo(h[0], h[1], Color(1, .62, .28), .8); add_child(b); h.append(b); b.visible = h[2]
## 0 = dark floor, 1 = relit. The shader handles the travelling wave; this eases the global light.
func set_lit(k: float) -> void:
	lit = k; sun.light_energy = base.sun * lerpf(.72, 1.0, k); env.ambient_light_energy = base.amb * lerpf(.82, 1.0, k); env.background_energy_multiplier = lerpf(.60, 1.0, k) * base.sky; env.fog_light_energy = lerpf(.60, .95, k); env.tonemap_exposure = base.exp
func _process(dt: float) -> void:
	for s in spin: (s[0] as Node3D).rotate_object_local(Vector3.BACK, s[1] * dt * lerpf(.25, 1.0, lit))
	var c := get_viewport().get_camera_3d()
	if c and motes: motes.global_position = Vector3(c.global_position.x, c.global_position.y + 1.5, c.global_position.z)
