extends Node3D
## 장갑/공구/동물 촬영: 출력 이름 종류
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var cam := Camera3D.new(); add_child(cam); cam.fov = 40; cam.near = .01; var env := WorldEnvironment.new(); env.environment = Environment.new(); env.environment.background_mode = Environment.BG_COLOR; env.environment.background_color = Color(.20, .23, .28); env.environment.tonemap_mode = Environment.TONE_MAPPER_ACES; add_child(env)
	var sd := Vector3(.55, .65, .5).normalized(); var sun := DirectionalLight3D.new(); add_child(sun); sun.basis = Basis.looking_at(-sd); sun.light_energy = 1.2
	for q in {"u_sun": sd, "u_suncol": Color(1, .95, .88) * 1.0, "u_amb": Color(.32, .36, .42), "u_fog": 0.0}: RenderingServer.global_shader_parameter_set(q, {"u_sun": sd, "u_suncol": Color(1, .95, .88), "u_amb": Color(.32, .36, .42), "u_fog": 0.0}[q])
	var view: Array
	match a[2]:
		"hand":
			var O := Node3D.new(); add_child(O); var P := [[0.0, 0.0, false, false], [0.0, 1.0, false, false], [1.0, 1.0, true, false], [0.0, 0.0, false, true]]
			for i in 4:
				var h := Hand.new(); O.add_child(h); h.setup(P[i][3], O); h.light(1.0); h.trigger = P[i][0]; h.grip = P[i][1]; h.ax = P[i][2]; h.glove.visible = true; h.beam.visible = false; var j: PackedVector3Array
				for k in 40: j = h._pose(Transform3D(Basis(Vector3.UP, .3), Vector3(-.27 + i * .18, .05, 0)))
				if i == 0: j = PackedVector3Array(h.rest); for k in 26: j[k] = Basis(Vector3.RIGHT, .9) * j[k] + Vector3(-.27, .03, 0)
				h._skin(j)
			view = [Vector3(0, .24, .62), Vector3(0, .03, 0)]
		"tool":
			var h := Hand.new(); add_child(h); h.setup(false, self); h.light(1.0); h.tool_mesh.visible = true; h.beam.visible = false; h.glove.visible = true; h._skin(h._pose(Transform3D(Basis(Vector3.RIGHT, .75), Vector3(0, -.045, .02)))); view = [Vector3(.26, .20, .24), Vector3(0, 0, -.06)]
		_:
			var f := Fauna.new(); add_child(f); var s := Surface.new(); s._detail = load("res://assets/tex/detail.png"); f.sf = s; var b := Body.new(); b.name = "x"; b.tex = "earth" if a[2] == "earth" else ""; s.body = b; var r := U.rng(int(a[3]) if a.size() > 3 else 3)
			for i in 3:
				var k := f._design(r, i); var mt: ShaderMaterial = k.mat; var mi := U.inst(f, k.mesh, mt, Vector3(-1.9 + i * 1.9, 0, 0)); mi.rotation.y = .9; mt.set_shader_parameter("ph", 1.0); if k.plan != "floater": mt.set_shader_parameter("gait", .8)
				if k.plan in ["hopper"]: mi.scale = Vector3.ONE * 1.7
			view = [Vector3(.2, 1.1, 6.2), Vector3(0, .2, 0)]
	cam.look_at_from_position(view[0], view[1]); for i in 4: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s_%s.png" % [a[0], a[1]]); get_tree().quit()
