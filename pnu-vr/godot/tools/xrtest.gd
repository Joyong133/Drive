extends SceneTree
# 가짜 헤드셋(Monado)에서 진짜 앱을 XR 모드로 돌려 보는 시험. 명령: go 건물 | spot 이름 | goto x y [z] | menu | wait 초 | face 도 | shot 이름 | q 화질(0 자동 1 높음 2 낮음) | walk x y 초
# 진짜 입력 시험(REMOTE=1 xrtest.sh): rin(연결) | btn l|r a|b|menu|sc 초 | trig l|r 초 | grip l|r 0|1 | rstick l|r x y 초 | headmv x y z | aimpx x y(메뉴 그림의 화소 겨누기) | aimdir 방위차 고도(도) | state
var M; var out := ""; var net := StreamPeerTCP.new(); var hd := Transform3D(Basis.IDENTITY, Vector3(0, 1.6, 0)); var hn := [Transform3D(Basis.IDENTITY, Vector3(-.2, 1.25, -.35)), Transform3D(Basis.IDENTITY, Vector3(.2, 1.25, -.35))]; var bt := [{}, {}]
func put_pose(b: StreamPeerBuffer, t: Transform3D):
	var q := t.basis.get_rotation_quaternion()
	for v in [q.x, q.y, q.z, q.w, t.origin.x, t.origin.y, t.origin.z]: b.put_float(v)
func send():                                        # Monado remote 드라이버의 r_remote_data (376 바이트)
	var b := StreamPeerBuffer.new(); b.put_data("mndrmt3".to_ascii_buffer()); b.put_u8(0)
	for i in 24: b.put_float(0.)
	put_pose(b, hd); b.put_u32(0)
	for i in 2:
		var s: Dictionary = bt[i]; var k: Vector2 = s.get("stick", Vector2.ZERO); put_pose(b, hn[i])
		for j in 11: b.put_float(0.)
		for x in [s.get("trig", 0.), s.get("grip", 0.), 0., k.x, k.y, 0., 0., 0.]: b.put_float(x)
		for x in [0, 1, s.get("menu", 0), 0, s.get("a", 0), 0, s.get("b", 0), 0, int(s.get("trig", 0.) > .5), 0, s.get("sc", 0), 0, 0, 0, 0, 0]: b.put_u8(x)
	net.poll(); net.put_data(b.data_array)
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
			"rin": net.connect_to_host("127.0.0.1", 4242); await wait(.5); net.poll(); send(); await wait(.7); print("입력 연결 ", net.get_status() == StreamPeerTCP.STATUS_CONNECTED)
			"btn", "trig": var h: Dictionary = bt[int(v[1] == "r")]; var key := v[2] if v[0] == "btn" else "trig"; h[key] = 1; send(); await wait(float(v[v.size() - 1])); h.erase(key); send(); await wait(.3)
			"grip": bt[int(v[1] == "r")].grip = float(v[2]); send()
			"rstick": var h: Dictionary = bt[int(v[1] == "r")]; h.stick = Vector2(float(v[2]), float(v[3])); send(); await wait(float(v[4])); h.erase("stick"); send(); await wait(.5)
			"headmv": hd.origin += Vector3(float(v[1]), float(v[2]), float(v[3])); send(); await wait(.7)
			"aimpx": var L = P.lift if P.lift.on else P.menu; var g: Vector3 = L.global_transform * Vector3((float(v[1]) / L.sz.x - .5) * L.wm, (.5 - float(v[2]) / L.sz.y) * L.wm * L.sz.y / L.sz.x, 0.); var a: Vector3 = P.rig.global_transform.affine_inverse() * g; hn[1].basis = Basis.looking_at(a - hn[1].origin); send(); await wait(.5)
			"aimdir": hn[1].basis = Basis(Vector3.UP, -deg_to_rad(float(v[1]))) * Basis(Vector3.RIGHT, deg_to_rad(float(v[2]))); send(); await wait(.3)
			"state": var f: Vector2 = P.fwd2(); print("상태 자리 ", w.p.snappedf(.01), " 높이 ", snappedf(w.foot, .01), " 방위 ", snappedf(fposmod(rad_to_deg(atan2(f.x, f.y)), 360.), .1), " 칸 ", w.mode, " ", w.b, ":", w.k, " 메뉴 ", P.menu.on, " 승강기판 ", P.lift.on, " 뛰기 ", P.run)
			"menu": P.open_menu()
			"ctl":                                            # 컨트롤러가 잡히는지, 자세 이름이 맞는지
				for i in 2: var tr = XRServer.get_tracker(["left_hand", "right_hand"][i]); print("손 ", i, " 잡힘 ", P.hand[i].get_has_tracking_data(), " / 겨눔 ", P.aim[i].get_has_tracking_data(), " 자리 ", (P.hand[i].global_position - P.cam.global_position).snappedf(.01), " 종류 ", tr.profile if tr else "-", " 보임 ", P.hand[i].visible)
			"hands":                                          # 손을 눈앞에 두고 찍기
				for i in 2: P.hand[i].set_process(false); P.hand[i].visible = true; var hc: Node3D = P.hand[i].get_child(0); hc.top_level = true; hc.global_transform = P.cam.global_transform * Transform3D(Basis(Vector3.RIGHT, .5), Vector3(.09 * (i * 2 - 1), -.08, -.28))
			"hide": P.menu.hide_it()
			"q": P.opt.q = int(v[1]); await wait(1.5); print("화질 ", v[1], " 배율 ", M.xr.render_target_size_multiplier, " 크기 ", M.xr.get_render_target_size(), " 그림 메모리 %.1f MB" % (Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0))
			"walk": P.sim.l = Vector2(float(v[1]), float(v[2])); P.xr = false; await wait(float(v[3])); P.sim.l = Vector2.ZERO; P.xr = true
			"shot": await wait(.6); OS.execute("import", ["-window", "root", "%s/%s.png" % [out, v[1]]]); print(v[1], " at ", w.p.snappedf(.1), " mode ", w.mode, " ", w.b, ":", w.k, " cam ", P.cam.global_position.snappedf(.01), " fps ", Engine.get_frames_per_second(), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " tris ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
			"end": break
	quit()
