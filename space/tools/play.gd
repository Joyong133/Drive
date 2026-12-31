extends Node
## 개발용: 실제 게임(main.tscn)을 대본대로 돌리고 스크린샷을 남긴다  인자: 출력 시나리오
var m
var out: String
func shot(n: String, w := 6) -> void:
	for i in w: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	if get_viewport().use_xr: return # 스테레오는 창 화면을 밖에서 캡처한다
	get_viewport().get_texture().get_image().save_png("%s_%s.png" % [out, n]); print("shot ", n, " fps ", Engine.get_frames_per_second(), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " prims ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
func w(t: float) -> void: await get_tree().create_timer(t).timeout
func look(p: float, y: float) -> void: m.player.cam.rotation = Vector3(p, y, 0)
func until(f: Callable, t := 40.0) -> bool:
	var t0 := Time.get_ticks_msec(); while not f.call(): 
		if Time.get_ticks_msec() - t0 > t * 1000: print("TIMEOUT mode=", m.mode, " loc=", m.loc, " busy=", m.busy, " alt=", m.altitude(), " spd=", m.speed); return false
		await get_tree().process_frame
	return true
func body(n: String) -> Body:
	for b in m.space.bodies: if b.name == n or b.kind == n: return b
	return null
func near(b: Body, k: float) -> void:
	m.anchor = b; var s: Body = m.space.bodies[0]; var d := Vector3(s.x - b.x, s.y - b.y, s.z - b.z).normalized(); if d == Vector3.ZERO: d = Vector3.RIGHT
	d = (d + d.cross(Vector3.UP) * .5).normalized(); m.sx = d.x * b.R * k; m.sy = d.y * b.R * k; m.sz = d.z * b.R * k; m.att = Basis.looking_at(-d, Vector3.UP); m.speed = 0; m.ship.throttle = 0; b.dist = b.R * k
func _ready() -> void:
	var a := Array(OS.get_cmdline_user_args()).filter(func(x): return x != "--fresh"); out = a[0]
	if a.has("--stereo"): var mv = XRServer.find_interface("Native mobile"); mv.initialize(); mv.k1 = 0.0; mv.k2 = 0.0; mv.eye_height = 1.6; get_viewport().use_xr = true
	m = load("res://main.tscn").instantiate(); add_child(m); m.player.cam.position = Vector3(0, 1.6, 0); m.player.cam.fov = 85; m.space.low = true
	var xr := get_viewport().use_xr; if xr: get_viewport().msaa_3d = Viewport.MSAA_DISABLED; get_viewport().screen_space_aa = 0 as Viewport.ScreenSpaceAA # 시험용 SW 렌더러는 멀티뷰 MSAA 미지원
	await until(func(): return not m.busy, 50); if xr: await w(1)
	await call(a[1]); print("DONE ", a[1], " mode=", m.mode, " loc=", m.loc, " landed=", m.landed); get_tree().quit()
func cockpit() -> void:
	await w(3); await shot("a"); look(-.55, 0); await shot("b"); look(0, 1.3); await shot("c"); look(0, 0); m.toggle_menu(); await shot("d", 20); m.panel.visible = false
	m.stand(); await w(.3); look(-.1, 0); await shot("e", 20); m.player.place(Vector3(0, 0, 4.6), 0, true); await shot("f", 20)
func menus() -> void:
	await w(1); m.toggle_menu(); m.player._toasts.clear(); for p in ["nav", "map", "mission", "cargo", "up", "codex", "set", "help", "build"]: m.menus.open(p); await shot(p, 12)
func auto() -> void:
	m.start_auto(); await w(2); await shot("a"); var ok := await until(func(): return m.orbiting, 60); print("arrive ", ok, " ", m.near_body.name, " alt ", U.dist_str(m.altitude())); await w(1); await shot("b")
func land() -> void:
	near(body("달"), 1.6); await w(.3); m.enter_surface(body("달")); await until(func(): return not m.busy, 50); m._context(); m.do_act(); print("landing ", m.landing); await until(func(): return m.landed, 70); await shot("e"); m.exit_ship(); await w(.5); await shot("f"); m.player.position.z += 14; look(0, PI); m.player.rotation.y = 0; await shot("h"); m.board(); m.sit(); m.takeoff(); await until(func(): return not m.busy, 20); m.leave_surface(); await until(func(): return not m.busy, 10); await shot("g")
func foot() -> void:
	near(body("화성"), 2.5); await w(.5); m.enter_surface(body("화성")); await until(func(): return not m.busy, 60); m._find_site(); m.landing = true; m.sx = m.site.x; m.sz = m.site.z; m.sy = m.site.y + 4; await until(func(): return m.landed, 60); m.exit_ship(); await w(.4); await shot("a"); m.player.L.sim = {"stick": Vector2(0, 1)}; await w(4); await shot("b"); m.player.L.sim = {}; m._scan(); look(-.1, PI * .5); await shot("c", 14)
	print("ship dist ", m.player.head().length()); m.call_bike(); m.player.L.sim = {"stick": Vector2(0, 1)}; await w(4); await shot("d"); m.player.L.sim = {}; print("bike dist ", m.player.head().length()); m.call_bike()
	if not m.surface.ores.is_empty():
		var o = m.surface.ores[0]; o.hp = .15; var n0 := G.cargo_used(); var p: Vector3 = m.att.inverse() * (o.pos - Vector3(m.sx, m.sy, m.sz)); m.player.place(p + Vector3(0, 1.4, 4), 0); await w(.5); p = m.att.inverse() * (o.pos + Vector3(0, .45, 0) - Vector3(m.sx, m.sy, m.sz)); var hp: Vector3 = m.player.global_transform.affine_inverse() * p; var hs := Vector3(.25, 1.3, -.3); m.player.R.sim = {"aim": Transform3D(Basis.looking_at(hp - hs, Vector3.UP), hs), "trigger": 1.0}; await w(.4); await shot("e"); await w(3); print("mined ", G.cargo_used() - n0); m.player.R.sim = {}
	if not m.surface.pois.is_empty(): var q = m.surface.pois[0]; var p2: Vector3 = m.att.inverse() * (q.pos - Vector3(m.sx, m.sy, m.sz)); m.player.place(p2 + Vector3(0, 3, 15), 0); await w(1.5); look(0, 0); await shot("g", 20); m._context(); print("act ", m.act.get("label")); m.do_act(); await shot("h", 10)
	for k in Structs.BASES: for o in Structs.BASES[k][1]: G.d.cargo[o] = 50
	G.d.credits = 99999; m.build("habitat"); m.panel.visible = false; await shot("i", 20)
func to_st(nm: String, dist: float) -> Body:
	var b := body(nm); var s: Body = m.space.bodies[0]; m.anchor = b; var d := Vector3(s.x - b.x, s.y - b.y, s.z - b.z).normalized(); m.sx = d.x * dist; m.sy = d.y * dist + dist * .2; m.sz = d.z * dist; m.att = Basis.looking_at(-Vector3(m.sx, m.sy, m.sz).normalized(), Vector3.UP); b.dist = dist; return b
func dockit() -> void:
	to_st("국제우주정거장 ISS", 220); await w(.5); await shot("a"); to_st("가온 정거장", 600); await w(.5); await shot("a2"); var sn: Node3D = m.stations[body("가온 정거장")]; print("station vis ", sn.is_visible_in_tree(), " gp ", sn.global_position, " bas ", sn.global_basis, " kids ", sn.get_children(), " aabb ", sn.get_child(0).get_aabb() if sn.get_child(0) is MeshInstance3D else 0); m._context(); print("act ", m.act.get("label")); m.do_act(); await until(func(): return m.mode == "LOUNGE" and not m.busy, 20); await shot("b", 20); look(0, 1.2); await shot("c"); look(0, -1.2); await shot("d"); m.undock(); await until(func(): return not m.busy, 20); await w(1); await shot("f")
func field() -> void:
	to_st("가온 정거장", 600); await w(.6); var F = m.fields.values()[0]; print("field ", F.position.length(), " rocks ", F.rocks.size()); var o: Vector3 = m.att * F.position; m.sx += o.x * .9; m.sy += o.y * .9; m.sz += o.z * .9; m.att = Basis.looking_at(o.normalized(), Vector3.UP); await w(1); print("now ", F.position.length()); await shot("g")
	var r = null; for q in F.rocks: var gp: Vector3 = F.global_transform * (q.p as Vector3); if r == null or gp.length() < (F.global_transform * (r.p as Vector3)).length(): r = q
	var rp: Vector3 = F.global_transform * (r.p as Vector3); print("nearest rock ", rp.length(), " r ", r.r); var n0 := G.cargo_used(); m.att = (m.att * Basis.looking_at(rp - Vector3(0, .9, -5), Vector3.UP)).orthonormalized(); r.hp = .3; await w(.4); m.player.R.sim = {"aim": Transform3D(Basis.IDENTITY, Vector3(.4, .9, -.5)), "grip": 1.0}; await w(.3); m.player.R.sim = {"aim": Transform3D(Basis.IDENTITY, Vector3(.4, .9, -.5)), "grip": 1.0, "trigger": 1.0}; await w(.5); await shot("l"); await w(8); print("ship mined ", G.cargo_used() - n0, " hp ", r.hp, " grab ", m.player.R.grab_id); m.player.R.sim = {}; await w(.3); m.exit_ship(); await w(.5); m.player.position += Vector3(0, 5, -4); look(-.4, .3); await shot("h")
func jumpit() -> void:
	var c := G.cat.near(m.space.star.pos, 5, 0, 20).filter(func(s): return s.id != "sol"); m.jump(c[0]); await w(5.0); await shot("a"); await w(2); await shot("b"); await until(func(): return not m.busy, 60); await w(1); await shot("c"); print(m.space.star.name, " fuel ", G.d.fuel, " bodies ", m.space.bodies.map(func(b): return b.name)); near(m.space.bodies[0], 6); await w(1); m.toggle_tour(); await w(7); await shot("d")
func sites() -> void:
	var g := Node3D.new(); m.set_process(false); var i := 0; add_child(g)
	for t in ["apollo", "rover", "monolith", "wreck", "cache", "obelisk", "bones", "geyser", "dish"]: var n: Node3D = Structs.poi(t, 5)[0]; g.add_child(n); n.position = Vector3(300 + (i % 3 - 1) * 24, 0, -34 - (i / 3) * 26); i += 1
	i = 0; for k in Structs.BASES: var n: Node3D = Structs.base(k); g.add_child(n); n.position = Vector3(500 + (i % 5 - 2) * 13, 0, -24 - (i / 5) * 16); i += 1
	RenderingServer.global_shader_parameter_set("u_amb", Color(.3, .32, .36)); RenderingServer.global_shader_parameter_set("u_suncol", Color(1.5, 1.4, 1.3)); RenderingServer.global_shader_parameter_set("u_sun", Vector3(.4, .6, .6).normalized())
	m.player.cam.fov = 75; m.player.position = Vector3(300, 13, 0); look(-.3, 0); await shot("a"); m.player.position = Vector3(500, 8, 0); await shot("b")
	var b: Node3D = Structs.bike(); g.add_child(b); b.position = Vector3(698, 0, -4); var dr := Structs.drone(); g.add_child(dr); dr.position = Vector3(704, 1, -9); m.player.position = Vector3(700, 1, 0); look(-.15, 0); await shot("c"); m.remove_child(m.ship); g.add_child(m.ship); m.ship.position = Vector3(900, 0, 0); m.ship.rotation.y = 2.5; m.player.position = Vector3(900, 3, 13); await shot("d")
func stn() -> void:
	near(body("지구"), 3.0); await w(.3); m.target = body("가온 정거장"); m.start_auto(); print("arrive ", await until(func(): return m.orbiting, 80), " d ", m.target.dist); await w(2); print("hold d ", m.target.dist); await shot("a"); m._context(); print("act ", m.act.get("label")); m.do_act(); await until(func(): return m.mode == "LOUNGE" and not m.busy, 20); m.player.place(Vector3(0, 0, 4), 0, true); await shot("b", 20)
func star() -> void:
	near(body("태양"), 1.2); m.sx = 7e8; await w(2); print("sun d/R ", m.space.bodies[0].dist / m.space.bodies[0].R); await shot("a")
	var of := Missions.offers(m.space.star, m.space.bodies, body("station")); print("offers ", of.map(func(x): return "%s/%d" % [x.title, x.need])); Missions.accept(of[0]); print("missions ", G.d.missions.size()); m._income(); m.toggle_tour(); await until(func(): return m.tour_seen.size() >= 1, 20); await until(func(): return m.orbiting, 78); print("tour at ", m.target.name, " auto ", m.auto); await shot("b")
func hole() -> void:
	m.jump(G.cat.by_id("s:cygx1"), true); await until(func(): return not m.busy and m.space.star.id == "s:cygx1", 60); await shot("a"); var b: Body = m.space.bodies[0]; m.anchor = b; m.sx = 0; m.sy = b.R * .5; m.sz = b.R * 5; m.att = Basis.IDENTITY; m.ship.throttle = 1; await w(1); await shot("b"); print("galaxy ok ", await until(func(): return m.space.star.gal == 1 and not m.busy, 70), " ", m.space.star.name, " ", m.space.bodies.size()); await shot("c")
func save() -> void:
	print("loaded star ", G.d.star, " cr ", G.d.credits, " cargo ", G.cargo_used()); G.credits(77); G.add_cargo("금", 1); G.save(); await shot("a")
func aim_at(w0: Vector3, trig: float) -> void:
	var hs := Vector3(.25, 1.0, -.1) if m.mode == "SEAT" else Vector3(.25, 1.2, -.3); hs = m.player.global_transform.affine_inverse() * (m.player.head() + Vector3(.2, -.25, -.2)); var l: Vector3 = m.player.global_transform.affine_inverse() * w0; m.player.R.sim = {"aim": Transform3D(Basis.looking_at(l - hs, Vector3.UP), hs), "trigger": trig}
func click(w0: Vector3) -> void: aim_at(w0, 0.0); await w(.35); aim_at(w0, 1.0); await w(.35); aim_at(w0, 0.0); await w(.35)
func ui() -> void:
	await w(1); m.target = null; var mars := body("목성"); await click(m.player.head() + m.space.frame * mars.dir * 500.0); print("target ", m.target.name if m.target else "none")
	for b in m.ship.buttons: if b.id == "menu": await click(b.node.global_position)
	print("panel ", m.panel.visible, " page ", m.menus.page); await shot("a")
	for t in ["별지도", "도감", "설정"]:
		var hitb: Button = null; for q in m.panel.find_children("*", "Button", true, false): if q.text == t: hitb = q
		var c: Vector2 = hitb.get_global_rect().get_center() / Vector2(1120, 760); await click(m.panel.global_transform * Vector3((c.x - .5) * 1.12, (.5 - c.y) * .76, 0)); print("page ", m.menus.page)
	await shot("b"); m.toggle_menu(); m.player.L.sim = {"ax": true}; await w(.3); print("X menu ", m.panel.visible); m.player.L.sim = {}; m.player.R.sim = {}; await w(.3); m.toggle_menu()
	m.player.L.sim = {"stick": Vector2(0, 1)}; await w(2.5); print("throttle ", m.ship.throttle, " speed ", U.speed_str(m.speed)); m.player.L.sim = {}; var f0: Vector3 = -m.att.z; m.player.R.sim = {"stick": Vector2(1, 0)}; await w(2); print("yaw deg ", rad_to_deg(f0.angle_to(-m.att.z)), " right=", (m.att.x).dot(f0) < 0); m.player.R.sim = {"stick": Vector2(0, 1)}; f0 = -m.att.z; await w(2); print("stick fwd nose down=", (-m.att.z).dot(m.att.y) , " ", m.att.y.dot(f0) > 0)
	m.player.L.sim = {"by": true}; await w(.3); print("Y stand ", m.mode); m.player.L.sim = {}
