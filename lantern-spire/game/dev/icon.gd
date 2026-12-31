extends Node3D
# renders the launcher art: gdx --path . res://dev/icon.tscn
func _ready() -> void:
	get_window().size = Vector2i(1024, 1024); get_viewport().msaa_3d = Viewport.MSAA_8X; var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(.035, .045, .10); var pm := PanoramaSkyMaterial.new(); pm.panorama = load("res://assets/env/sky_b4.jpg"); var sky := Sky.new(); sky.sky_material = pm; env.sky = sky; env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.ambient_light_energy = .5; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; env.tonemap_mode = Environment.TONE_MAPPER_ACES; env.tonemap_white = 5
	var we := WorldEnvironment.new(); we.environment = env; add_child(we); var k := DirectionalLight3D.new(); k.rotation_degrees = Vector3(-30, 35, 0); k.light_energy = 1.4; k.light_color = Color(.75, .85, 1); add_child(k); RenderingServer.global_shader_parameter_set("g_hand", Vector4(0, -.19, .3, 2.0))
	var m := MeshInstance3D.new(); var s: Node = load("res://assets/gear/handlantern.glb").instantiate(); m.mesh = (s if s is MeshInstance3D else s.find_children("*", "MeshInstance3D", true, false)[0]).mesh; m.material_override = Mats.gear("handlantern"); m.material_override.set_shader_parameter("emis_mul", 2.4); m.rotation_degrees = Vector3(6, 24, -5); add_child(m)
	add_child(Fx.halo(Vector3(0, -.18, -.25), 1.15, Color(1, .50, .14), .85)); add_child(Fx.halo(Vector3(0, -.18, -.24), .62, Color(1, .70, .3), .8)); add_child(Fx.halo(Vector3(0, -.19, .14), .34, Color(1, .62, .25), .55))
	var r := RandomNumberGenerator.new(); r.seed = 8
	for i in 100: var a := r.randf() * TAU; var d := r.randf_range(.24, .52); add_child(Fx.halo(Vector3(cos(a) * d, -.16 + sin(a) * d, -.6), r.randf_range(.008, .026), Color(1, .82, .55), r.randf_range(.3, 1)))
	var cam := Camera3D.new(); cam.fov = 26; cam.position = Vector3(0, -.165, 1.18); add_child(cam); cam.current = true
	for i in 6: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(OS.get_cmdline_user_args()[0]); get_tree().quit()
