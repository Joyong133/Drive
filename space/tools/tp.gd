extends Node3D
## 개발용: 행성 표면 스크린샷  인자: 출력, 별ID, 천체이름, [시각 오프셋 h], [위도 경도]
func _ready():
	var e := WorldEnvironment.new(); e.environment = Environment.new(); e.environment.background_mode = Environment.BG_COLOR; add_child(e)
	var c := Camera3D.new(); add_child(c); c.fov = 80; c.far = 40000; c.near = .05
	var sp := Space.new(); add_child(sp); sp.low = true; sp.only = a0(); var sf := Surface.new(); add_child(sf)
	var a := Array(OS.get_cmdline_user_args()).filter(func(x): return not x.begins_with("--")); var out: String = a[0]; var star := G.cat.by_id(a[1]); G.d.star = a[1]
	await sp.load_system(star); var b: Body = null
	for x in sp.bodies: if x.name == a[2] or (a[2].begins_with("@") and x.kind == a[2].substr(1) and b == null): b = x
	if b == null: print("no body"); get_tree().quit(); return
	var lat := .3; var lon := 0.0; var lm = Surface.landmark(b); if lm: lat = lm.x; lon = lm.y
	if a.size() > 4: lat = deg_to_rad(float(a[4])); lon = deg_to_rad(float(a[5]))
	# 해가 원하는 고도에 오도록 시간 이동
	var want := float(a[3]); var best := 9.0; var bt := G.time
	for i in 240:
		var t := G.time + absf(b.spin) * i / 240.0; for q in sp.bodies: q.update(t)
		var l := Vector3(cos(lat) * cos(lon), sin(lat), -cos(lat) * sin(lon)); var h := (b.rot(t) * l).dot(Vector3(sp.bodies[0].x - b.x, sp.bodies[0].y - b.y, sp.bodies[0].z - b.z).normalized())
		if absf(h - want) < best: best = absf(h - want); bt = t
	G.time = bt; var o := Node3D.new(); add_child(o); sf.start(b, lat, lon, o); sp.hide_body = b
	var t0 := Time.get_ticks_msec(); print('loaded ', t0); var px := 0.0; var pz := 0.0
	if sf.sea > -9000:
		for i in 400: if sf.height(px, pz) < 3.0 or sf.height(px, pz) > 60: px += 37; pz += 11
	if OS.get_cmdline_user_args().has("--shore"): # 물가를 찾아 물 쪽을 본다
		for i in 6000:
			var x := (i % 80) * 23.0 - 900; var z := (i / 80) * 23.0 - 900; var h := sf.height(x, z); if h > .5 and h < 1.4 and sf.height(x + 14, z) < -1.0 and sf.height(x + 60, z) < -3.0: px = x; pz = z; break
	var views := [[1.7, -PI / 2, -.12], [1.7, -PI / 2 + .9, -.35], [9.0, -PI / 2 - .7, -.3]] if OS.get_cmdline_user_args().has("--shore") and not OS.get_cmdline_user_args().has("--shade") else [[1.7, 0.0, -.02], [1.7, 2.2, -.05], [60.0, 1.0, -.25], [900.0, .3, -.3]]
	var shade := OS.get_cmdline_user_args().has("--shade"); if shade: views = [[1.7, 0.0, -.10], [1.7, .75, -.12], [1.7, -.75, -.12]]
	for vi in views.size():
		var v: Array = views[vi]
		for f in 200:
			var gy := sf.ground(px, pz); c.position = Vector3(px, maxf(gy, sf.sea) + v[0], pz); c.rotation = Vector3(v[2], v[1], 0)
			for q in sp.bodies: q.update(G.time)
			var S := sf.basis_sys(px, pz); sf.root.position = Vector3(sf.ox, 0, sf.oz); var up := S.y
			sp.render(b.x + up.x * b.R, b.y + up.y * b.R, b.z + up.z * b.R, S.transposed()); sf.update(.03, px, c.position.y, pz, Basis.IDENTITY, sp, Vector3.ZERO); RenderingServer.global_shader_parameter_set("u_t", 2.0 + f * .03)
			get_viewport().disable_3d = f % 12 != 11; await get_tree().process_frame
			if f > (45 if vi == 0 else 25) and sf._pending.is_empty() and sf._cbusy.is_empty() and sf._gbusy.is_empty() and not sf._nbusy: break
		if shade and vi == 0: # 기지 + 동물 배치
			var i := 0
			for t in ["statue", "habitat", "solar", "green", "antenna"]: sf.spawn_base({"t": t, "x": px - 26 + i * 13, "z": pz - 19 - (i % 2) * 5, "r": .6}); i += 1
			if sf.fauna.kinds: for q in 3: sf.fauna._spawn(px, pz)
			i = 0
			for h in sf.fauna.herd: h.node.position = Vector3(px - 9 + (i % 7) * 3.0 - sf.ox, h.node.position.y, pz - 7 - (i / 7) * 3.5 - sf.oz); h.next = 1e9; h.tsp = .6 if i % 3 == 0 else 0.0; h.sp = h.tsp; h.yaw = i * 1.1; h.ty = h.yaw; i += 1
			for q in 6: sf.update(.03, px, c.position.y, pz, Basis.IDENTITY, sp, Vector3.ZERO)
		if vi == 0: print(b.name, " ", b.kind, " ready ms ", Time.get_ticks_msec() - t0, " chunks ", sf._chunks.size(), " cells ", sf._cells.size(), " herd ", sf.fauna.herd.size(), " poi ", sf.pois.map(func(p): return p.name), " sun ", sf.sun_h, " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " prims ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
		get_viewport().disable_3d = false; await get_tree().process_frame; await RenderingServer.frame_post_draw; print('shot ', vi, ' ', Time.get_ticks_msec() - t0); get_viewport().get_texture().get_image().save_png("%s_%d.png" % [out, vi])
	sf.stop(); get_tree().quit()
func a0() -> String: return Array(OS.get_cmdline_user_args()).filter(func(x): return not x.begins_with("--"))[2].trim_prefix("@")
