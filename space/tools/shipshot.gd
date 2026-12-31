extends Node3D
## 배/라운지만 빠르게 찍는 도구. 인자: 접두사 대상(ship|lounge) 태양("on"|"off") 시점들...
const V := {"seat": [Vector3(0, 1.25, .02), Vector3(0, .95, -1)], "seatl": [Vector3(0, 1.25, .02), Vector3(-.9, .75, -.5)], "seatr": [Vector3(0, 1.25, .02), Vector3(.9, .75, -.5)], "down": [Vector3(0, 1.3, .05), Vector3(0, .3, -.6)], "up": [Vector3(0, 1.2, -.1), Vector3(0, 2.0, .15)], "aft": [Vector3(0, 1.55, .95), Vector3(0, 1.15, 5)], "fore": [Vector3(0, 1.55, 4.6), Vector3(0, 1.25, 0)], "galley": [Vector3(-.4, 1.5, 3.3), Vector3(1.1, 1.0, 4.3)], "bed": [Vector3(.35, 1.5, 3.0), Vector3(-1.0, .7, 4.3)], "desk": [Vector3(.35, 1.5, 2.2), Vector3(-1.2, .9, 2.9)], "bench": [Vector3(-.3, 1.5, 2.2), Vector3(1.2, .7, 1.3)], "ext1": [Vector3(-7, 3, -8), Vector3(0, .8, 1)], "ext2": [Vector3(8, 2.5, 10), Vector3(0, .8, 2)], "ext3": [Vector3(-5, .9, 2), Vector3(0, .8, 2)], "ext4": [Vector3(3.2, 1.2, -5.5), Vector3(0, .5, -2)],
	"st1": [Vector3(210, 110, 260), Vector3(0, 0, 0)], "st2": [Vector3(30, 40, 170), Vector3(0, 0, 60)], "st3": [Vector3(118, 30, 60), Vector3(110, 60, 0)], "iss1": [Vector3(35, 26, 48), Vector3(0, 0, 0)], "iss2": [Vector3(10, 4, -30), Vector3(0, -3, 0)],
	"l1": [Vector3(0, 1.6, 5), Vector3(0, 1.4, -2)], "l2": [Vector3(-2, 1.6, -2), Vector3(5, 1.2, 4)], "l3": [Vector3(1, 1.6, 0), Vector3(-4, 1.4, 6)], "l4": [Vector3(3.5, 1.6, 2.5), Vector3(6.5, 1.2, 3.6)], "l5": [Vector3(4.6, 1.6, 4.6), Vector3(-5, 1.0, -4)]}
func _ready() -> void:
	var a := OS.get_cmdline_user_args(); G.reset() if G.has_method("reset") else null
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(.012, .016, .03); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(.4, .5, .7); env.ambient_light_energy = .22; var we := WorldEnvironment.new(); we.environment = env; add_child(we)
	var on := a[2] == "on"; RenderingServer.global_shader_parameter_set("u_amb", Color(.10, .11, .15)); RenderingServer.global_shader_parameter_set("u_fog", 0.0); RenderingServer.global_shader_parameter_set("u_sun", -Vector3(-.62, -.5, -.45).normalized() if a[1] != "lounge" else Vector3.UP); RenderingServer.global_shader_parameter_set("u_suncol", Color(1.8, 1.75, 1.6) if on else Color(0, 0, 0))
	var sun := DirectionalLight3D.new(); sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; sun.directional_shadow_max_distance = 24.0 if a[1] == "lounge" or a[3].begins_with("ext") else 9.0; sun.shadow_bias = .04; sun.shadow_normal_bias = 1.2; sun.light_energy = 1.7 if on else 0.0; sun.basis = Basis.looking_at((Vector3(.62, -.5, .45) if a[1] == "ship" else Vector3(-.62, -.5, -.45)).normalized() if a[1] != "lounge" else Vector3(.3, -.45, .7).normalized()); add_child(sun)
	var n: Node3D
	if a[1] == "ship": n = Ship.new(); add_child(n)
	elif a[1] == "lounge": n = Lounge.new(); add_child(n); n.build([], "센타우루스 정거장")
	elif a[1] == "station" or a[1] == "iss": n = Structs.station(a[1] == "iss", 7); add_child(n)
	else: # 모델 하나: 크기에 맞춰 찍기
		n = Structs.model(a[1]) if a[1] != "field" else Node3D.new(); add_child(n)
		if a[1] == "field": for i in 5: var q := U.inst(n, Structs.asteroid(i), Field._rock(), Vector3(i * 2.4 - 4.8, 0, 0)); q.rotation = Vector3(i, i * 2, 0)
	var cam := Camera3D.new(); cam.fov = 80; cam.near = .03; add_child(cam); cam.current = true
	if not V.has(a[3]): # 자유 시점: "거리 높이 각도"
		var r := float(a[3]); var h := float(a[4]); var ly := float(a[5]) if a.size() > 5 else h * .4; cam.fov = 50; cam.look_at_from_position(Vector3(r * .75, h, r * .66), Vector3(0, ly, 0)); for k in 3: await get_tree().process_frame
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s_%s.png" % [a[0], a[1]]); print("draws 1"); get_tree().quit(); return
	for i in range(3, a.size()):
		if not V.has(a[i]): continue
		cam.look_at_from_position(V[a[i]][0], V[a[i]][1]); if a[i].begins_with("ext"): cam.fov = 60
		for k in 3: await get_tree().process_frame
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s_%s.png" % [a[0], a[i]])
	print("draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " prims ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)); get_tree().quit()
