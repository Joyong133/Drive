extends SceneTree
# 가짜 헤드셋(Monado)에서 진짜 앱을 XR 모드로 돌려 보는 시험. 명령: go 건물 | spot 이름 | goto x y [z] | menu | wait 초 | face 도 | shot 이름 | q 화질(0 자동 1 높음 2 낮음) | walk x y 초
var M; var out := ""
func _initialize():
	var a := OS.get_cmdline_user_args(); out = a[0]; M = load("res://main.tscn").instantiate(); root.add_child(M); run(a[1])
func wait(t: float):
	var e := Time.get_ticks_msec() + int(t * 1000.); while Time.get_ticks_msec() < e: await process_frame
func watch(dt: float):                              # load 초: 불러오는 동안 화면을 dt 초마다 찍는다
	var i := 0
	while not M.ready_done: await wait(dt); OS.execute("import", ["-window", "root", "%s/load%d.png" % [out, i]]); print("load", i, " ", M.msg.text if is_instance_valid(M.msg) else "-", " ", Time.get_ticks_msec()); i += 1
func run(s: String):
	var t0 := Time.get_ticks_msec()
	if s.begins_with("load"): watch(float(s.split(";")[0].split(" ")[1]))
	await M.booted; print("xr ", M.live, " booted ", Time.get_ticks_msec() - t0, " size ", M.xr.get_render_target_size(), " views ", M.xr.get_view_count())
	for c in s.split(";", false):
		var v := c.strip_edges().split(" ", false); var P = M.P; var w = M.w
		match v[0]:
			"wait": await wait(float(v[1]))
			"go": P.act("go", v[1]); while P.busy: await process_frame
			"spot": P.act("spot", v[1]); while P.busy: await process_frame
			"goto": P.put(Vector2(float(v[1]), float(v[2])), float(v[3]) if v.size() > 3 else w.ground(Vector2(float(v[1]), float(v[2])), 60.)); M.S.settle(P.cam.global_position)
			"face": var f: Vector2 = P.fwd2(); P.turn(atan2(f.x, f.y) - deg_to_rad(float(v[1])))
			"menu": P.open_menu()
			"hide": P.menu.hide_it()
			"q": P.opt.q = int(v[1]); await wait(1.5); print("화질 ", v[1], " 배율 ", M.xr.render_target_size_multiplier, " 크기 ", M.xr.get_render_target_size(), " 그림 메모리 %.1f MB" % (Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0))
			"walk": P.sim.l = Vector2(float(v[1]), float(v[2])); P.xr = false; await wait(float(v[3])); P.sim.l = Vector2.ZERO; P.xr = true
			"shot": await wait(.6); OS.execute("import", ["-window", "root", "%s/%s.png" % [out, v[1]]]); print(v[1], " at ", w.p.snappedf(.1), " mode ", w.mode, " ", w.b, ":", w.k, " cam ", P.cam.global_position.snappedf(.01), " fps ", Engine.get_frames_per_second(), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " tris ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
			"end": break
	quit()
