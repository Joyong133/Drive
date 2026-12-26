extends SceneTree
# 헤드셋 없이 진짜 앱을 돌려 보는 시험. xvfb-run godot --xr-mode off --path . --resolution 1280x800 --script res://tools/sim.gd -- <저장폴더> "shot a; walk 0 1 3; ..."
# 명령: shot 이름 | walk x y 초 | rot 도 | look 위아래도 | face 방위도 | go 건물 | spot 이름 | menu | tab n | at x y | click | wait 초 | press 층 | goto x y [z] | where | stat
var M; var out := ""; var dt := 1. / 36.; var cost := []; var tc := {}
func _initialize():
	var a := OS.get_cmdline_user_args(); out = a[0]; M = load("res://main.tscn").instantiate(); root.add_child(M); run(a[1])
func run(s: String):
	var t0 := Time.get_ticks_msec(); await M.booted; print("booted ", Time.get_ticks_msec() - t0); RenderingServer.render_loop_enabled = false; M.set_process(false); M.P.opt = {smooth = true, speed = 1, turn = 0, vig = false, seat = false, vol = 1., q = 1}; M.P.menu.ui.opt = M.P.opt
	for c in s.split(";", false):
		var v := c.strip_edges().split(" ", false)
		if v.is_empty(): continue
		await do(v)
	quit()
func step(t: float):
	var n := ceili(t / dt)
	for i in n:
		var a := Time.get_ticks_usec(); M.P.tick(dt); var b := Time.get_ticks_usec(); M.S.look = M.P.fwd2(); M.S.tick(M.P.cam.global_position, dt); var c := Time.get_ticks_usec(); M.sfx.mix(1. if M.w.mode else 0., dt); cost.append([b - a, c - b]); await process_frame
func do(v):
	var P = M.P; var w = M.w
	match v[0]:
		"shot":
			await step(.6); RenderingServer.render_loop_enabled = true
			for i in 3: await process_frame
			var im := root.get_texture().get_image(); im.save_jpg("%s/%s.jpg" % [out, v[1]], .9); print(v[1], " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " tris ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)); RenderingServer.render_loop_enabled = false
		"walk": P.sim.l = Vector2(float(v[1]), float(v[2])); await step(float(v[3])); P.sim.l = Vector2.ZERO; await step(.3); print("walk -> ", w.p.snappedf(.01), " z ", snappedf(w.foot, .01), " mode ", w.mode, " ", w.b, ":", w.k)
		"rot": P.turn(-deg_to_rad(float(v[1])))
		"look": P.cam.rotation.x = deg_to_rad(float(v[1]))
		"face": var f: Vector2 = P.fwd2(); P.turn(atan2(f.x, f.y) - deg_to_rad(float(v[1])))
		"go": P.act("go", v[1]); while P.busy: await step(dt)
		"spot": P.act("spot", v[1] if not v[1].is_valid_int() else int(v[1])); while P.busy: await step(dt)
		"goto": P.put(Vector2(float(v[1]), float(v[2])), float(v[3]) if v.size() > 3 else w.ground(Vector2(float(v[1]), float(v[2])), 60.)); M.S.settle(P.cam.global_position); await step(.3)
		"ev": var e = M.W.inner.bld[v[1]].evs[int(v[3]) if v.size() > 3 else 0]; var X := Vector2(e.X[0], e.X[1]); var Y := Vector2(e.Y[0], e.Y[1]); var o := Vector2(e.O[0], e.O[1]) + X * 2. - Y.normalized() * 1.1; w.b = v[1]; w.k = int(v[2]); w.mode = w.IN; P.put(o, M.W.inner.zof(v[1], int(v[2])), rad_to_deg(atan2(Y.x, Y.y))); M.S.settle(P.cam.global_position); await step(.3); print("승강기 앞 ", w.p.snappedf(.01), " mode ", w.mode, " ", w.b, ":", w.k, " X ", X)
		"lstick": P.sim.l = Vector2(float(v[1]), float(v[2])); await step(float(v[3]))          # 걷는 채로 두기(rel 로 멈춤)
		"opt": P.opt[v[1]] = (v[2] == "1") if P.opt[v[1]] is bool else float(v[2])          # 설정 바꾸기: opt vig 1
		"stick": P.sim.r = Vector2(float(v[1]), float(v[2])); await step(float(v[3])); 
		"rel": P.sim.r = Vector2.ZERO; P.sim.l = Vector2.ZERO; await step(.3); while P.busy: await step(dt)
		"grip": P.sim.b["0grip_click"] = v[1] == "1"
		"cab": print("cab ", M.S.cabs)
		"menu": P.sim.b["1ax_button"] = true; await step(dt); P.sim.b["1ax_button"] = false; await step(dt)
		"tab": P.menu.ui.tab = int(v[1]); P.menu.ui.redo()
		"at": var L = P.menu if P.menu.on else P.lift; var q: Vector3 = L.global_transform * Vector3((float(v[1]) / L.sz.x - .5) * L.wm, (.5 - float(v[2]) / L.sz.y) * L.wm * L.sz.y / L.sz.x, 0); P.sim.o = P.cam.global_position + P.cam.global_basis * Vector3(.22, -.35, -.25); P.sim.v = (q - P.sim.o).normalized(); await step(dt * 2)
		"click": P.sim.b["1trigger"] = true; await step(dt * 2); P.sim.b["1trigger"] = false; await step(dt * 2); while P.busy: await step(dt)
		"wait": await step(float(v[1]))
		"press": var c = M.S.cabs["%s:%d" % [w.b, w.cab.e]]; M.S.press(c, int(v[1]))
		"stat":
			for j in 2: var x := cost.map(func(q): return q[j]); x.sort(); print(["player", "stream"][j], " avg ", x.reduce(func(p, q): return p + q, 0) / x.size(), " p95 ", x[int(x.size() * .95)], " max ", x[-1], " us, frames ", x.size())
			cost = []
		"cost":                                      # 화면에 들어온 것을 종류별로: 드로우, 삼각형
			var fr: Array = P.cam.get_frustum(); var A := {}; var e: Vector3 = P.cam.global_position
			for n in root.find_children("*", "GeometryInstance3D", true, false):
				if not n.is_visible_in_tree(): continue
				var bb: AABB = n.global_transform * n.get_aabb(); var m = null; var c := 1
				if n is MultiMeshInstance3D: m = n.multimesh.mesh; c = n.multimesh.instance_count if n.multimesh.visible_instance_count < 0 else n.multimesh.visible_instance_count
				elif n is MeshInstance3D: m = n.mesh
				if m == null or c == 0: continue
				var d := bb.get_center().distance_to(e); if n.visibility_range_end > 0. and d > n.visibility_range_end or d < n.visibility_range_begin: continue
				var on := true
				for q in fr: if bb.get_support(-q.normal).dot(q.normal) > q.d: on = false; break
				if not on: continue
				var id: int = m.get_instance_id()
				if not tc.has(id):
					var s := 0
					for k in m.get_surface_count(): s += (m.surface_get_array_index_len(k) if m is ArrayMesh else 0) / 3
					tc[id] = s
				var f: String = m.resource_path.get_file().get_basename(); var g: String = m.resource_path.get_base_dir().get_file()
				if M.W.inner.is_ancestor_of(n):
					var fk := "cab"
					for key in M.W.inner.fl: if M.W.inner.fl[key].n.is_ancestor_of(n): fk = key
					g = "in " + fk + " " + f.get_slice("_", 0)
				elif M.W.trees.is_ancestor_of(n): g = "tree"
				elif M.W.props.is_ancestor_of(n): g = "prop"
				var a = A.get(g, [0, 0]); a[0] += m.get_surface_count(); a[1] += tc[id] * c; A[g] = a
			var K := A.keys(); K.sort_custom(func(x, y): return A[x][1] > A[y][1]); var S0 := [0, 0]; for q in K: S0[0] += A[q][0]; S0[1] += A[q][1]
			print("cost 합계 드로우 ", S0[0], " 삼각형 ", S0[1]); for q in K.slice(0, 16): print("   ", q, " ", A[q])
		"where": print("where ", w.p.snappedf(.01), " expo ", snappedf(M.S.expo, .01), " look ", M.S.look.snappedf(.01), " z ", snappedf(w.foot, .01), " mode ", w.mode, " ", w.b, ":", w.k, " head ", P.cam.global_position.snappedf(.01), " floors ", M.W.inner.fl.keys(), " queue ", M.W.inner.queue.size(), "/", M.W.queue.size())
