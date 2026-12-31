extends Node3D
## 채취물 촬영: 출력 이름 [목록,] [가까이]  예: a berry,mush,flower
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var cam := Camera3D.new(); add_child(cam); cam.fov = 34; cam.near = .01; var env := WorldEnvironment.new(); env.environment = Environment.new(); env.environment.background_mode = Environment.BG_COLOR; env.environment.background_color = Color(.17, .19, .16); add_child(env)
	var P := {"u_sun": Vector3(.55, .65, .5).normalized(), "u_suncol": Color(1.5, 1.42, 1.3), "u_amb": Color(.34, .38, .42), "u_fogcol": Color(.5, .6, .7), "u_fog": 0.0, "u_t": 1.0}; for q in P: RenderingServer.global_shader_parameter_set(q, P[q])
	var ks := a[2].split(","); var i := 0; var n := ks.size(); var dt := load("res://assets/tex/detail.png")
	for k in ks:
		var c := k.split(":"); var nm := c[0]; var m := U.shader_mat("res://shaders/forage.gdshader"); m.set_shader_parameter("detail", dt); m.set_shader_parameter("tint", Color(c[1]) if c.size() > 1 else Color.WHITE); m.set_shader_parameter("hot", 1.0 if c.size() > 2 else 0.0)
		var x := (i % 3 - 1) * .34; var y := -(i / 3) * .40
		for s in ["", "_b"]: var pt := "res://assets/mesh/h_%s%s.res" % [nm, s]; if ResourceLoader.exists(pt): U.inst(self, load(pt), m, Vector3(x, y, 0)).rotation = Vector3(.9 if nm in ["shell", "frost"] else (.35 if a.has("up") else 0.0), .5 if nm != "log" else .9, 0)
		if ResourceLoader.exists("res://assets/mesh/h_%s_l.res" % nm) and a.has("lod"): U.inst(self, load("res://assets/mesh/h_%s_l.res" % nm), m, Vector3(x, y, -.4)).rotation.y = .5
		i += 1
	var rows := (n + 2) / 3; cam.look_at_from_position(Vector3(0, .34 - (rows - 1) * .2, 1.15 + rows * .42 - .42), Vector3(0, .12 - (rows - 1) * .2, 0)); for f in 4: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s_%s.png" % [a[0], a[1]]); get_tree().quit()
