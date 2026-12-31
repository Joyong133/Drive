extends Node3D
# gdx --path . res://dev/floors.tscn -- out%d.png floors(comma) [lit] [mode: tour|top]
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/data/floors.json")); var cam := Camera3D.new(); cam.fov = 78; cam.near = .05; cam.far = 400; add_child(cam); cam.current = true; var W := 640; var H := 420; get_window().size = Vector2i(W, H)
	for s in a[1].split(","):
		var n := int(s); var t := Time.get_ticks_msec(); var fl: Dictionary = J.floors[n - 1] if n > 0 else {"mood": "night", "biome": 3}; var b: Dictionary = J.biomes[int(fl.biome)]; if n == 0: b = b.duplicate(); b.merge({"sun": "#b8c8f0", "sune": .55, "amb": "#7078a8", "fog": "#283050", "fogd": .008, "grasscol": ["#38503c", "#708858"]}, true)
		var v := FloorView.new(); add_child(v); v.build(n, fl, b, J.moods[fl.mood]); v.add_halos(); var we := WorldEnvironment.new(); we.environment = v.env; add_child(we); var lit := float(a[2]) if a.size() > 2 else 1.0; v.set_lit(lit); RenderingServer.global_shader_parameter_set("g_lit", lit); print("floor %d built in %d ms" % [n, Time.get_ticks_msec() - t])
		var k := v.bk; var st: Dictionary = k.hd.start; var P := []; var sp := Vector3(st.p[0], st.p[1], st.p[2]); var sd := Vector3(sin(st.yaw), 0, cos(st.yaw)); P.append([sp + Vector3.UP * 1.65 - sd * 2.0, sp + sd * 14 + Vector3.UP * 2.2])
		for q in k.hd.nodes.slice(0, 2): var c := Vector3(q.p[0], q.p[1], q.p[2]); var d := k.nav_dir(k.hd.nodes.size() + 1, c.x, c.z); var dd := Vector3(d.x, 0, d.y); P.append([c - dd * q.r * .6 + Vector3.UP * 1.65, c + dd * 9 + Vector3.UP * 1.9])
		var g := Vector3(k.hd.guard.p[0], k.hd.guard.p[1], k.hd.guard.p[2]); var la := Vector3(k.hd.lantern[0], k.hd.lantern[1], k.hd.lantern[2]); P.append([g - (la - g) * .9 + Vector3.UP * 1.7, la + Vector3.UP * 2.6])
		if a.size() > 3 and a[3] == "top": var mid := Vector3(k.x0 + k.nx * k.res * .5, 0, k.z0 + k.nz * k.res * .5); v.env.fog_enabled = false; P = [[mid + Vector3(1, 105, 60), mid + Vector3(0, 0, 6)]]
		var cols := 2 if P.size() > 1 else 1; var img := Image.create(W * cols, H * int(ceil(P.size() / float(cols))), false, Image.FORMAT_RGB8)
		for i in P.size():
			cam.position = P[i][0]; cam.look_at(P[i][1]); var mv := RenderingServer
			for f in 4: await get_tree().process_frame
			await mv.frame_post_draw
			var im := get_viewport().get_texture().get_image(); im.convert(Image.FORMAT_RGB8); img.blit_rect(im, Rect2i(0, 0, W, H), Vector2i(W * (i % cols), H * (i / cols)))
			print("  view %d: draws %d prims %dk" % [i, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000])
		img.save_png(a[0].replace("%d", str(n))); v.free(); we.free()
	get_tree().quit()
