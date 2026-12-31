extends Node3D
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); var names := a[1].split(","); var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(.13, .15, .19); var pm := PanoramaSkyMaterial.new(); pm.panorama = load("res://assets/env/sky_b4.jpg"); var sky := Sky.new(); sky.sky_material = pm; env.sky = sky; env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; env.tonemap_mode = Environment.TONE_MAPPER_ACES; env.tonemap_white = 5.0
	var we := WorldEnvironment.new(); we.environment = env; add_child(we); var key := DirectionalLight3D.new(); key.rotation_degrees = Vector3(-35, 30, 0); key.light_energy = 2.2; add_child(key); var cam := Camera3D.new(); cam.fov = 24; cam.near = .01; add_child(cam); cam.current = true
	var W := 260; var H := 640; if a.size() > 2: W = 520; H = 520
	get_window().size = Vector2i(W, H); var img := Image.create(W * names.size(), H, false, Image.FORMAT_RGB8)
	for i in names.size():
		var n: Node3D = Mats.sword(int(names[i].substr(5))) if names[i].begins_with("sword") else (load("res://assets/gear/%s.glb" % names[i]) as PackedScene).instantiate(); add_child(n); var bb := AABB()
		if names[i].begins_with("sword"): bb = n.get_aabb()
		for mi in n.find_children("*", "MeshInstance3D", true, false): mi.material_override = Mats.gear(names[i]); bb = mi.get_aabb()
		if n is MeshInstance3D and not names[i].begins_with("sword"): n.material_override = Mats.gear(names[i]); bb = n.get_aabb()
		var c := bb.get_center(); var r := bb.size.length() * .5; cam.position = c + Vector3(.45, .25, 1).normalized() * r / tan(deg_to_rad(12)) * (.9 if a.size() < 3 else .8); cam.look_at(c)
		for k in 3: await get_tree().process_frame
		await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); im.convert(Image.FORMAT_RGB8); img.blit_rect(im, Rect2i(0, 0, W, H), Vector2i(W * i, 0)); n.free()
	img.save_png(a[0]); get_tree().quit()
