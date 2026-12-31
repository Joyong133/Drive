extends Node3D
# gdx --path . res://dev/props.tscn -- out.png [names,comma] [lit]
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var out := a[0]; var names: PackedStringArray
	if a.size() > 1 and a[1] != "all": names = a[1].split(",")
	else: for f in DirAccess.get_files_at("res://assets/props"): if f.ends_with(".glb"): names.append(f.get_basename())
	RenderingServer.global_shader_parameter_set("g_lit", float(a[2]) if a.size() > 2 else 1.0); RenderingServer.global_shader_parameter_set("g_wave", Vector4(0, 0, 0, 0)); RenderingServer.global_shader_parameter_set("g_hand", Vector4(0, 0, 0, 0))
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(.16, .19, .24)
	var pm := PanoramaSkyMaterial.new(); pm.panorama = load("res://assets/env/sky_b1.jpg"); var sky := Sky.new(); sky.sky_material = pm; env.sky = sky; env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; env.ambient_light_energy = 1.0; env.tonemap_mode = Environment.TONE_MAPPER_FILMIC; env.glow_enabled = true; env.glow_intensity = .5
	var we := WorldEnvironment.new(); we.environment = env; add_child(we)
	var key := DirectionalLight3D.new(); key.rotation_degrees = Vector3(-40, 35, 0); key.light_color = Color(1, .9, .74); key.light_energy = 1.8; key.shadow_enabled = true; key.directional_shadow_max_distance = 40; key.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; add_child(key)
	var fl := MeshInstance3D.new(); var pl := PlaneMesh.new(); pl.size = Vector2(80, 80); fl.mesh = pl; var fm := StandardMaterial3D.new(); fm.albedo_color = Color(.2, .2, .2); fl.material_override = fm; add_child(fl)
	var cam := Camera3D.new(); cam.fov = 30; add_child(cam); cam.current = true; var W := 300; var H := 270; var cols := 9 if names.size() > 12 else 4
	if names.size() <= 12: W = 480; H = 440
	get_window().size = Vector2i(W, H); var img := Image.create(W * cols, H * int(ceil(names.size() / float(cols))), false, Image.FORMAT_RGB8); var tri := 0
	for i in names.size():
		var mi := MeshInstance3D.new(); mi.mesh = Mats.prop(names[i]); add_child(mi); var bb := mi.mesh.get_aabb(); var r := bb.size.length() * .5; var c := bb.get_center(); var yaw := .6; var d := r / tan(deg_to_rad(15.0)) * .9
		cam.position = c + Vector3(sin(yaw) * d, r * .55, cos(yaw) * d); cam.look_at(c); fl.position.y = bb.position.y if names[i] in ["c_float", "w_vane"] else 0.0
		for k in 3: await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var im := get_viewport().get_texture().get_image(); im.convert(Image.FORMAT_RGB8); im.resize(W, H); img.blit_rect(im, Rect2i(0, 0, W, H), Vector2i(W * (i % cols), H * (i / cols))); mi.queue_free()
	img.save_png(out); print(", ".join(names)); get_tree().quit()
