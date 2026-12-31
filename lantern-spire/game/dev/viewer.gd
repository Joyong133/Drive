extends Node3D
# godot --path . -s? no: run scene dev/viewer.tscn -- name out.png mode
func mat_for(n: String) -> ShaderMaterial: return Mats.monster(n)
func spawn(n: String) -> Node3D:
	var s: Node3D = (load("res://assets/monsters/%s.glb" % n) as PackedScene).instantiate(); add_child(s)
	for mi in s.find_children("*", "MeshInstance3D", true, false): (mi as MeshInstance3D).material_override = mat_for(n)
	return s
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var names := a[0].split(","); var out := a[1]; var mode := a[2] if a.size() > 2 else "turn"
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.10, 0.12, 0.15); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	var sm := ProceduralSkyMaterial.new(); sm.sky_top_color = Color(.25, .35, .55); sm.sky_horizon_color = Color(.75, .72, .68); sm.ground_bottom_color = Color(.08, .07, .07); sm.ground_horizon_color = Color(.5, .45, .42); var sky := Sky.new(); sky.sky_material = sm; env.sky = sky; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.ambient_light_color = Color(0.45, 0.55, 0.7); env.ambient_light_energy = 0.55; env.tonemap_mode = Environment.TONE_MAPPER_FILMIC; env.glow_enabled = true; env.glow_intensity = 0.6; env.glow_hdr_threshold = 1.0
	var we := WorldEnvironment.new(); we.environment = env; add_child(we)
	var key := DirectionalLight3D.new(); key.rotation_degrees = Vector3(-42, 38, 0); key.light_color = Color(1, .92, .78); key.light_energy = 1.9; key.shadow_enabled = true; key.directional_shadow_max_distance = 40; key.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; add_child(key)
	var bk := DirectionalLight3D.new(); bk.rotation_degrees = Vector3(-20, 205, 0); bk.light_color = Color(.5, .7, 1); bk.light_energy = 0.8; add_child(bk)
	var fl := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(60, 60); fl.mesh = pm; var fm := StandardMaterial3D.new(); fm.albedo_color = Color(.16, .16, .17); fl.material_override = fm; add_child(fl)
	var cam := Camera3D.new(); cam.fov = 32; add_child(cam); cam.current = true
	var W := 640; var H := 560
	for n in names:
		if not ResourceLoader.exists("res://assets/monsters/%s.glb" % n): print("ERROR missing ", n); continue
		var s := spawn(n); var md: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/monsters/%s.json" % n))
		var lo := Vector3(md.lo[0], md.lo[1], md.lo[2]); var hi := Vector3(md.hi[0], md.hi[1], md.hi[2]); var c := (lo + hi) * .5; var r := (hi - lo).length() * .5
		var ap: AnimationPlayer = s.find_child("AnimationPlayer", true, false); var shots := []
		if mode == "turn": for y in [35, -40, 90, 180]: shots.append([y, "idle", .1])
		elif mode == "one": shots = [[35, "idle", .1]]
		elif mode == "face": shots = [[20, "idle", .1]]
		else:
			for an in ap.get_animation_list(): if mode == "anim" or an in mode.split("+"): for k in 5: shots.append([68, an, (k + .5) / 5.0])
		var cols := 4 if mode == "turn" else (1 if mode in ["one", "face"] else 5); var w := W if cols < 5 else 300; var h := H if cols < 5 else 260
		get_window().size = Vector2i(w, h); var img := Image.create(w * cols, h * int(ceil(shots.size() / float(cols))), false, Image.FORMAT_RGB8)
		for i in shots.size():
			var q = shots[i]; var an: Animation = ap.get_animation(q[1]); ap.play(q[1]); ap.seek(an.length * q[2], true); ap.pause()
			var yaw := deg_to_rad(q[0]); var d := r / tan(deg_to_rad(16.0)) * (0.82 if cols < 5 else 1.0); var tc := c
			if mode == "face": tc = Vector3(0, hi.y - (hi.y - lo.y) * .22, hi.z * .5); d *= .5
			cam.position = tc + Vector3(sin(yaw) * d, r * .55, cos(yaw) * d); cam.look_at(tc)
			for k in 3: await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var im := get_viewport().get_texture().get_image(); im.convert(Image.FORMAT_RGB8); im.resize(w, h); img.blit_rect(im, Rect2i(0, 0, w, h), Vector2i(w * (i % cols), h * (i / cols)))
		img.save_png(out.replace("%s", n)); s.free()
	get_tree().quit()
