extends Node
## 개발용: 실제 게임(main.tscn)을 대본대로 돌리고 스크린샷을 남긴다  인자: 출력 시나리오
var m
var out: String
func shot(n: String, w := 6) -> void: # 소프트웨어 렌더러에서도 게임 시간이 제대로 흐르도록 찍을 때만 3D 를 그린다
	for i in w - 3: await get_tree().process_frame
	get_viewport().disable_3d = false; for i in 3: await get_tree().process_frame
	await RenderingServer.frame_post_draw
	if get_viewport().use_xr: return # 스테레오는 창 화면을 밖에서 캡처한다
	get_viewport().get_texture().get_image().save_png("%s_%s.png" % [out, n]); print("shot ", n, " fps ", Engine.get_frames_per_second(), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " prims ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)); get_viewport().disable_3d = true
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
	get_viewport().disable_3d = not xr; await call(a[1]); print("DONE ", a[1], " mode=", m.mode, " loc=", m.loc, " landed=", m.landed); get_tree().quit()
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
	near(body("화성"), 2.5); await w(.5); m.enter_surface(body("화성")); await until(func(): return not m.busy, 60); m.find_site(); m.landing = true; m.sx = m.site.x; m.sz = m.site.z; m.sy = m.site.y + 4; await until(func(): return m.landed, 60); m.exit_ship(); await w(.4); await shot("a"); m.player.L.sim = {"stick": Vector2(0, 1)}; await w(4); await shot("b"); m.player.L.sim = {}; m._scan(); look(-.1, PI * .5); await shot("c", 14)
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
func grab(p: Vector3, off := Vector3.ZERO, gr := 0.0, left := true) -> void: ## 손바닥을 월드 p 에 둔다
	var h: Hand = m.player.L if left else m.player.R; var inv: Transform3D = m.player.global_transform.affine_inverse(); h.sim = {"aim": Transform3D(Basis(Vector3.RIGHT, -.5), inv * (p + off)), "grip": gr}
func point(p: Vector3, gr := 0.0, tr := 0.0, left := true) -> void:
	var h: Hand = m.player.L if left else m.player.R; var inv: Transform3D = m.player.global_transform.affine_inverse(); var hs: Vector3 = inv * (m.player.head() + m.player.head_yaw() * Vector3(-.2 if left else .2, -.35, -.35)); h.sim = {"aim": Transform3D(Basis.looking_at(inv * p - hs, Vector3.UP), hs), "grip": gr, "trigger": tr}
func face(p: Vector3, d: float, up := 1.6) -> void: ## p 를 d 만큼 떨어져 바라본다
	var a: Vector3 = p + Vector3(.35, 0, 1).normalized() * d; m.player.cam.rotation = Vector3.ZERO; m.player.place(Vector3(a.x, m._foot_y(a.x, a.z), a.z), atan2(a.x - p.x, a.z - p.z), true); await w(.15); var q: Vector3 = p - m.player.head(); look(atan2(q.y, Vector2(q.x, q.z).length()), 0)
func toland(n: String, lat := INF, lon := 0.0, high := .5) -> void:
	near(body(n), 2.5); await w(.3); m.enter_surface(body(n)); await until(func(): return not m.busy, 60)
	if lat != INF: m.surface.start(body(n), deg_to_rad(lat), deg_to_rad(lon), m.landnode); m.sx = 0; m.sz = 0; await w(.5)
	m.find_site(); m.landing = true; m.sx = m.site.x; m.sz = m.site.z; m.sy = m.site.y + 4; await until(func(): return m.landed, 60); await until(func(): return not m.surface.items.is_empty() or m.surface.finds.is_empty(), 15); m.exit_ship(); await w(.6)
func pick() -> void:
	await toland("지구", 40, 20); var F: Forage = m.forage; print("items ", m.surface.items.size(), " kinds ", m.surface.items.reduce(func(a, q): a[q.k] = a.get(q.k, 0) + 1; return a, {}), " finds ", m.surface.finds)
	var its: Array = m.surface.items.filter(func(q): return q.k != "나무열매" and q.k != "조개껍데기"); its.sort_custom(func(a, b): return F.gp(a).length() < F.gp(b).length()); var it = its[0]; var p := F.gp(it); await face(p, .85); await w(.5); await shot("a"); print("near ", F.near.size())
	grab(p, Vector3(0, .02, .02)); await w(.4); print("hover ", F.hov[true] != null, " far ", F.hov[true].far if F.hov[true] else "-"); await shot("b"); grab(p, Vector3(0, .02, .02), 1.0); await w(.2); print("state ", F.H[true].st if F.H[true] else "none"); grab(p, Vector3(0, .08, .05), 1.0); await w(.2); await shot("c"); grab(p, Vector3(.02, .22, .10), 1.0); await w(.3); print("state ", F.H[true].st if F.H[true] else "none"); var hd: Vector3 = m.player.head() + m.player.head_yaw() * Vector3(-.05, -.12, -.38); grab(hd, Vector3.ZERO, 1.0); await w(.8); look(-.1, 0); await shot("d"); grab(hd, Vector3.ZERO, 0.0); await w(.7); print("bag ", G.d.cargo, " used ", G.bag_used())
	# 멀리서 끌어와 먹기
	its = m.surface.items.filter(func(q): return Gen.BIO[q.k].has("eat") and q.k != "나무열매"); print("edible ", its.size()); if not its.is_empty():
		it = its[0]; p = F.gp(it); await face(p, 5.0); await w(.5); p = F.gp(it); point(p); await w(.4); print("far hover ", F.hov[true] != null and F.hov[true].far, " ", F.hov[true].q.k if F.hov[true] else ""); await shot("e"); point(p, 1.0); await w(1.2); print("held ", F.H[true].st if F.H[true] else "none"); var c: Transform3D = m.player.cam.global_transform; grab(c.origin + c.basis * Vector3(0, -.09, -.10), Vector3.ZERO, 1.0); await w(.8); print("buff ", F.buff, " state ", F.H[true])
	m.player.L.sim = {}
	# 흙 담기
	var g0: Vector3 = m.player.head() + m.player.head_yaw() * Vector3(0, 0, -.7); g0.y = m._foot_y(g0.x, g0.z); point(g0, 0.0); await w(.2); point(g0, 1.0); await w(1.0); print("scoop ", F.H[true].o.k if F.H[true] and F.H[true].has("o") else F.H[true]); await shot("f"); point(g0, 0.0); await w(.7); print("bag ", G.d.cargo)
func chop() -> void:
	await toland("지구", 40, 20); var F: Forage = m.forage; var S: Surface = m.surface; var best := []; var bd := 1e9; var me: Vector3 = m.terr(m.player.head())
	for c in S._bufs: for si in S.species.size(): if S.species[si].tall: var b: PackedFloat32Array = S._bufs[c][si]; for i in range(0, b.size(), 12): var q := Vector3(b[i + 3] + c.x * Surface.CELL, b[i + 7], b[i + 11] + c.y * Surface.CELL); var d := q.distance_to(me) + (0.0 if S.species[si].form == "broad" else 60.0); if d < bd: bd = d; best = [q, S.species[si].form, c, si, i / 12]
	print("tree ", best.slice(1), " d ", bd); var tp: Vector3 = best[0]; m.player.place(m.att.inverse() * (tp - Vector3(m.sx, m.sy, m.sz)) + Vector3(0, 0, 7), 0, true); await w(2.5); var p: Vector3 = m.att.inverse() * (tp - Vector3(m.sx, m.sy, m.sz)); print("hang ", F.hang.size(), " fruit ", S.items.filter(func(q): return q.k == "나무열매").size()); look(.12, 0); await shot("a")
	point(p + Vector3(0, 1.1, 0), 0.0, 1.0, false); await w(.6); await shot("b"); var t0 := Time.get_ticks_msec(); await until(func(): return not F.falls.is_empty(), 25); print("felled in ", Time.get_ticks_msec() - t0, " cut ", S._cutd.size()); m.player.R.sim = {}; await w(.9); await shot("c"); await until(func(): return F.falls.is_empty(), 20); await w(1.2); print("loose ", F.loose.map(func(o): return o.k)); look(-.25, 0); await shot("d")
	if not F.loose.is_empty(): var o = F.loose[0]; await face(o.n.global_position, 2.2); await w(.5); point(o.n.global_position, 0, 0, false); await w(.4); print("hov ", F.hov[false] != null); point(o.n.global_position, 1.0, 0, false); await w(1.2); print("hold ", F.H[false].st if F.H[false] else "none"); look(-.3, 0); await shot("e"); point(o.n.global_position, 0, 0, false); await w(.6); print("bag ", G.d.cargo)
func feed() -> void:
	await toland("지구", 40, 20); var F: Forage = m.forage; var S: Surface = m.surface; G.d.cargo["산딸기"] = 3; var t: Vector3 = m.terr(m.player.head()); var tr := 0
	while S.fauna.herd.filter(func(h): return h.k.plan == "strider").is_empty() and tr < 60: S.fauna._spawn(t.x, t.z); tr += 1
	var h: Dictionary = S.fauna.herd.filter(func(q): return q.k.plan == "strider")[0]; var a: Vector3 = m.player.head() + m.player.head_yaw() * Vector3(0, 0, -8); var ta: Vector3 = m.terr(a); h.node.position = Vector3(ta.x - S.ox, h.node.position.y, ta.z - S.oz); print("herd ", S.fauna.herd.size(), " ", h.k.name); F.take_out("산딸기"); await w(.4); print("out ", F.loose.size()); var o = F.loose[-1]; grab(o.n.global_position, Vector3.ZERO, 0.0, false); await w(.35); grab(o.n.global_position, Vector3.ZERO, 1.0, false); await w(.3); print("hold ", F.H[false].st if F.H[false] else "none"); var hp: Vector3 = m.player.head() + m.player.head_yaw() * Vector3(.15, -.45, -.6); grab(hp, Vector3.ZERO, 1.0, false); look(-.2, 0); print("munch ", await until(func(): return h.get("mu", 0.0) > .5, 25)); var hm: Vector3 = h.node.global_transform * Vector3(0, .1, -h.k.front * .8); print("muzzle to hand ", hm.distance_to(hp), " front ", h.k.front); m.player._toasts.clear(); look(-.3, 0); await shot("a"); print("tame ", await until(func(): return h.get("tame", false), 25), " d ", h.node.global_position.distance_to(m.player.head()), " fed ", G.d.stats.get("fed")); await shot("b"); m.player.R.sim = {}; await w(3); print("follow d ", h.node.global_position.distance_to(m.player.head())); var mn := 99.0; for i in 40: await w(.2); mn = minf(mn, h.node.global_position.distance_to(m.player.head()))
	print("closest ", mn)
func craft() -> void:
	for k in Gen.BIO: if not Gen.BIO[k].has("made"): G.d.cargo[k] = 5
	G.d.fuel = 20.0; m.toggle_menu(); m.menus.open("cargo"); await shot("a", 12); m.menus.open("craft"); await shot("b", 12); for c in Gen.CRAFT: if c[1].keys().all(func(k): return int(G.d.cargo.get(k, 0)) >= c[1][k]): m.menus._make(c); print("made ", c[0], " fuel ", G.d.fuel)
	m.menus.open("cargo"); m.menus._scroll = 3; m.menus.open(); await shot("c", 12); m.menus.open("codex"); await shot("d", 12); m.menus.open("help"); await shot("e", 12); m.toggle_menu(); m.ship.set_shelf(); m.stand(); m.player.place(Vector3(.4, 0, 4.0), -PI / 2, true); look(-.05, 0); await shot("f", 12)
func gas() -> void:
	near(body("목성"), 2.5); await w(.3); m.enter_surface(body("목성")); await until(func(): return not m.busy, 60); m.ship.throttle = 1.0; await w(20); print("speed ", m.speed, " bag ", G.d.cargo)
func alien(sid: String, n: String) -> void: ## 외계 행성에 내려 종류별로 하나씩 찍고 뜯어 본다
	if sid != "": await m.space.load_system(G.cat.by_id(sid)); m._enter_system(); await w(.3)
	await toland(n); await w(2); var F: Forage = m.forage; var its: Array = m.surface.items.duplicate(); print(n, " ", m.surface.body.kind, " n ", its.size(), " ", its.reduce(func(a, q): a[q.k] = a.get(q.k, 0) + 1; return a, {}), " finds ", m.surface.finds.map(func(q): return q[0])); var done := {}
	its.sort_custom(func(a, b): return F.gp(a).length() < F.gp(b).length()); var i := 0
	for it in its:
		if done.has(it.k) or not F.ok(it) or i >= 3: continue
		done[it.k] = 1; var p := F.gp(it); await face(p, .95 if i else .75); await w(.5); p = F.gp(it); await shot("%d" % i); i += 1; point(p); await w(.4); point(p, 1.0); await w(1.0); print("pick ", it.k, " -> ", F.H[true].o.k if F.H[true] and F.H[true].has("o") else F.H[true]); var hd: Vector3 = m.player.head() + m.player.head_yaw() * Vector3(-.05, -.12, -.42); grab(hd, Vector3.ZERO, 1.0); look(-.12, 0); await w(.7); await shot("%dh" % i); grab(hd, Vector3.ZERO, 0.0); await w(.6); m.player.L.sim = {}
	print("bag ", G.d.cargo)
func al_moon() -> void: await alien("", "달")
func al_mars() -> void: await alien("", "화성")
func al_lava() -> void: await alien("h:1", "카노푸스 b")
func al_crys() -> void: await alien("h:1", "카노푸스 b-I")
func al_toxic() -> void: await alien("h:1", "카노푸스 d")
func al_ice() -> void: await alien("h:1", "카노푸스 e")
func al_terra() -> void: await alien("h:2", "아르크투루스 d")
func al_sand() -> void: await alien("h:1", "카노푸스 c")
func cost() -> void: ## 채취물이 차지하는 그리기 비용
	await toland("지구", 40, 20); await w(3); for y in 4:
		look(-.12, y * PI / 2); await shot("on%d" % y); for q in m.surface.items: q.node.visible = false
		await shot("off%d" % y); for q in m.surface.items: q.node.visible = true
	print("items ", m.surface.items.size()); var t0 := Time.get_ticks_usec(); for i in 200: m.forage.tick(.0001)
	print("tick us ", (Time.get_ticks_usec() - t0) / 200.0); t0 = Time.get_ticks_usec(); for i in 50: m.forage._hang_tick()
	print("hang us ", (Time.get_ticks_usec() - t0) / 50.0); var t: Vector3 = m.terr(m.player.head()); t0 = Time.get_ticks_usec(); for i in 50: m.forage.tree_ray(t, Vector3(.6, -.05, -.8).normalized(), 34.0)
	print("tree us ", (Time.get_ticks_usec() - t0) / 50.0, " near ", m.forage.near.size()); m.player.L.sim = {"aim": Transform3D(Basis.IDENTITY, Vector3(0, 1.2, -.3))}; await w(.2); t0 = Time.get_ticks_usec(); for i in 200: m.forage._hover(m.player.L)
	print("hover us ", (Time.get_ticks_usec() - t0) / 200.0)
func glint() -> void: ## 스쳐 가는 반짝임이 실제로 보이는지 밝기로 잰다
	await toland("달"); var F: Forage = m.forage; var its: Array = m.surface.items.duplicate(); its.sort_custom(func(a, b): return F.gp(a).length() < F.gp(b).length()); await face(F.gp(its[0]), .8); await w(.5); get_viewport().disable_3d = false; var L := []; var mx := 0.0; var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 11000:
		await RenderingServer.frame_post_draw; var im := get_viewport().get_texture().get_image(); var c: Vector2 = m.player.cam.unproject_position(F.gp(its[0])); var s := 0.0; for y in range(-14, 15, 2): for x in range(-14, 15, 2): s += im.get_pixel(int(c.x) + x, int(c.y) + y).get_luminance()
		L.append("%.1f:%.3f" % [(Time.get_ticks_msec() - t0) / 1000.0, s / 225.0]); if s > mx: mx = s; im.save_png(out + "_max.png")
	print(" ".join(L))
func toss() -> void: ## 던지기, 다시 줍기, 가득 찬 가방, 온실, 채취 의뢰
	await toland("지구", 40, 20); var F: Forage = m.forage; G.d.cargo["나무열매"] = 3; F.take_out("나무열매"); await w(.4); var o = F.loose[-1]; var P := func() -> Vector3: return F.loose[-1].n.global_position if not F.loose.is_empty() else Vector3.ZERO
	grab(P.call(), Vector3.ZERO, 0.0, false); await w(.35); grab(P.call(), Vector3.ZERO, 1.0, false); await w(.4); print("hold ", F.H[false].st if F.H[false] else "none"); var b: Vector3 = m.player.head() + m.player.head_yaw() * Vector3(.2, -.2, -.2); var f: Vector3 = m.player.head_yaw() * Vector3(0, .25, -1)
	for i in 9: grab(b + f * i * .07, Vector3.ZERO, 1.0 if i < 8 else 0.0, false); await get_tree().physics_frame; await get_tree().process_frame
	await get_tree().process_frame; print("thrown ", F.loose.has(o), " v ", o.v.length(), " held ", F.H[false]); await w(2.5); print("rest ", o.rest, " d ", P.call().distance_to(m.player.head()), " above ground ", P.call().y - F._floor(P.call())); point(P.call(), 0, 0, false); await w(.4); print("hov ", F.hov[false] != null, " same ", F.hov[false] != null and is_same(F.hov[false].q, o)); point(P.call(), 1.0, 0, false); await w(1.2); point(P.call(), 0, 0, false); await w(.7); print("bag ", G.d.cargo)
	G.d.cargo["들꽃"] = G.bag_max() - G.bag_used(); F.take_out("나무열매"); G.d.cargo["들꽃"] += 1; await w(.3); o = F.loose[-1]; var pp: Vector3 = P.call(); grab(pp, Vector3.ZERO, 0.0, false); await w(.3); grab(pp, Vector3.ZERO, 1.0, false); await w(.4); grab(pp, Vector3.ZERO, 0.0, false); await w(.8); print("full ", G.bag_used(), "/", G.bag_max(), " dropped back ", F.loose.size()); m.player.R.sim = {}
	G.d.cargo.clear(); for k in Structs.BASES: for q in Structs.BASES[k][1]: G.d.cargo[q] = 50
	G.d.credits = 99999; var hp: Vector3 = m.player.head(); m.player.place(Vector3(hp.x + 45, m._foot_y(hp.x + 45, hp.z), hp.z), 0, true); await w(.5); m.build("green"); m.panel.visible = false; hp = m.player.head() + m.player.head_yaw() * Vector3(0, 0, -5); m.player.place(Vector3(hp.x, m._foot_y(hp.x, hp.z), hp.z), 0, true); await w(.3); m._context(); print("act ", m.act.get("label")); m.do_act(); await w(.2); print("harvest ", G.bag_used()); m._context(); print("act2 ", m.act.get("label"))
	var n := 0; var bad := 0; var st: Body = null; for q in m.space.bodies: if q.kind == "station": st = q
	for i in range(1, 40): for q in Missions.offers(G.cat.by_id("h:%d" % i), m.space.bodies, st): if q.type == "mine" and Gen.BIO.has(q.ore): n += 1; if n <= 3: print(q.title, " ", q.cr)
	print("bio missions ", n); G.d.missions = [{"id": "t", "type": "mine", "ore": "들꽃", "need": 2, "have": 0, "title": "t", "cr": 500, "text": ""}]; var c0: int = G.d.credits; F.got("들꽃", 2); print("mission left ", G.d.missions.size(), " cr +", G.d.credits - c0)
func crys() -> void: ## 수정 기둥 부수기 + 비싼 시점
	await m.space.load_system(G.cat.by_id("h:1")); m._enter_system(); await w(.3); await toland("카노푸스 b-I"); var F: Forage = m.forage; var S: Surface = m.surface; print("species ", S.species.map(func(q): return q.form)); var best := []; var bd := 1e9; var me: Vector3 = m.terr(m.player.head())
	for c in S._bufs: for si in S.species.size(): if S.species[si].tall: var b: PackedFloat32Array = S._bufs[c][si]; for i in range(0, b.size(), 12): var q := Vector3(b[i + 3] + c.x * Surface.CELL, b[i + 7], b[i + 11] + c.y * Surface.CELL); var d := q.distance_to(me); if d < bd: bd = d; best = [q, c, si, i / 12]
	if best.is_empty(): print("no tall"); return
	m.player.place(m.att.inverse() * (best[0] - Vector3(m.sx, m.sy, m.sz)) + Vector3(0, 0, 6), 0, true); await w(.6); await shot("a"); point(m.att.inverse() * (best[0] - Vector3(m.sx, m.sy, m.sz)) + Vector3(0, 1.0, 0), 0.0, 1.0, false); print("cut ", await until(func(): return not S._cutd.is_empty(), 12), " cargo ", G.d.cargo); m.player.R.sim = {}; await shot("b")
func dip(sid: String, n: String, lat := INF, lon := 0.0) -> void: ## 물가를 찾아가 병에 담는다
	if sid != "": await m.space.load_system(G.cat.by_id(sid)); m._enter_system(); await w(.3)
	await toland(n, lat, lon); var S: Surface = m.surface; var F: Forage = m.forage; var t: Vector3 = m.terr(m.player.head()); var q := Vector2.INF
	for r in range(4, 1500, 4):
		for a in 32: var x := t.x + cos(a * TAU / 32) * r; var z := t.z + sin(a * TAU / 32) * r; if S.ground(x, z) < S.sea - .3: q = Vector2(x, z); break
		if q != Vector2.INF: break
	print(n, " sea ", S.sea, " water ", S.water != null, " at ", Vector2(t.x, t.z).distance_to(q) if q != Vector2.INF else -1.0); if q == Vector2.INF: return
	var u := (Vector2(t.x, t.z) - q).normalized(); var c := q; for i in 400: if S.ground(c.x, c.y) < S.sea + .05: c += u * .1 # 물가까지 되짚어 나온다
	var sh: Vector3 = m.att.inverse() * (Vector3(c.x, S.sea, c.y) - Vector3(m.sx, m.sy, m.sz)); var wa: Vector3 = m.att.inverse() * (Vector3(c.x - u.x * 1.1, S.sea, c.y - u.y * 1.1) - Vector3(m.sx, m.sy, m.sz)); m.player.place(Vector3(sh.x, m._foot_y(sh.x, sh.z), sh.z), atan2(sh.x - wa.x, sh.z - wa.z), true); await w(1.5); var g := wa; g.y = F._floor(wa); point(g, 0.0); await w(.3); point(g, 1.0); await w(1.0); print("scoop ", F.H[true].o.k if F.H[true] and F.H[true].has("o") else F.H[true]); look(-.35, 0); await shot("a"); point(g, 0.0); await w(.7); print("bag ", G.d.cargo)
func dip_w() -> void: await dip("", "지구", 40, 20)
func dip_t() -> void: await dip("h:3", "센타우루스자리 알파 A c")
func dip_l() -> void: await dip("h:1", "카노푸스 b")
func find_btn(t: String, n: Node = null, k := 0) -> Button: ## 메뉴 안에서 글자로 단추 찾기 (k 번째)
	var L := []; var st: Array = [n if n else m.panel.ui]
	while not st.is_empty(): var q: Node = st.pop_front(); if q is Button and (q.text as String).begins_with(t): L.append(q)
	else: st.append_array(q.get_children())
	return L[k] if L.size() > k else null
func at_btn(b: Button) -> Vector3: var c := b.get_global_rect().get_center(); var P: VRPanel = m.panel; return P.global_transform * Vector3((c.x / P.vp.size.x - .5) * P.size_m.x, (.5 - c.y / P.vp.size.y) * P.size_m.y, 0)
func fixed() -> void: ## 누르기: 그립 쥔 채, 흔들림, 손끝
	await w(.5); m.toggle_menu(); await w(.4); var p := at_btn(find_btn("가기", null, 3)); var R: Hand = m.player.R
	point(p, 0.0, 0.0, false); await w(.2); point(p, 1.0, 0.0, false); await w(.2); print("grab ", R.grab_id, " hover ", m.panel.who == R); point(p, 1.0, 1.0, false); await w(.3); print("1 그립 쥔 채: trip=", m.travel.trip.get("n", "-"), " auto=", m.auto, " panel=", m.panel.visible); R.sim = {}; m.travel.cancel(); await w(.3)
	m.toggle_menu(); await w(.3); p = at_btn(find_btn("가기", null, 4)); point(p, 0.0, 0.0, false); await w(.2); for i in 6: point(p + Vector3(0, .008 * i, 0), 0.0, i * .1, false); await get_tree().process_frame; await get_tree().process_frame
	point(p + Vector3(0, .05, 0), 0.0, 1.0, false); await w(.2); print("2 당기며 5cm 흔들림: trip=", m.travel.trip.get("n", "-")); R.sim = {}; m.travel.cancel(); await w(.3)
	m.toggle_menu(); await w(.3); p = at_btn(find_btn("별지도")); var inv: Transform3D = m.player.global_transform.affine_inverse(); var nrm: Vector3 = m.panel.global_transform.basis.z; var off := Vector3.ZERO
	for k in [.10, .05, .03, .015, .0, -.02, -.01, .03, .08]:
		for i in 2: R.sim = {"aim": Transform3D(Basis.IDENTITY, inv * (p + nrm * k - off)), "grip": 1.0}; await get_tree().process_frame; await get_tree().process_frame; off = R.tip - R.aim.global_position
	print("3 손끝으로 누르기: page=", m.menus.page); R.sim = {}; m.panel.visible = false; await w(.2)
	var d: VRPanel = m.ship.dash; m.set_target(body("금성")); await w(.4); var c := Vector2(678, 261) / Vector2(900, 300); p = d.global_transform * Vector3((c.x - .5) * d.size_m.x, (.5 - c.y) * d.size_m.y, 0); point(p, 0, 0, false); await w(.3); await shot("dash"); point(p, 0, 1, false); await w(.3); print("4 계기판 가기: trip=", m.travel.trip.get("n", "-")); R.sim = {}; m.travel.cancel(); await w(.3)
	R.sim = {"aim": Transform3D(Basis.IDENTITY, Vector3(.3, 1.0, .1))}; var J := body("목성"); p = m.player.head() + m.space.frame * J.dir * 300.0; m.att = Basis.looking_at(J.dir, Vector3.UP); await w(.3); p = m.player.head() + m.space.frame * J.dir * 300.0; point(p, 0, 0, false); await w(.3); await shot("sky"); point(p, 0, 1, false); await w(.3); point(p, 0, 0, false); await w(.2); print("5 하늘 가리키기: 창=", m.travel.pop.visible, " ", m.travel.pop_b.name if m.travel.pop_b else "-"); await shot("pop"); R.sim = {}
	var P: VRPanel = m.travel.pop; var b := find_btn("가기", P.ui); var q := b.get_global_rect().get_center() / Vector2(P.vp.size); p = P.global_transform * Vector3((q.x - .5) * P.size_m.x, (.5 - q.y) * P.size_m.y, 0); point(p, 0, 0, false); await w(.25); point(p, 0, 1, false); await w(.25); R.sim = {}; var t0 := Time.get_ticks_msec(); print("trip ", m.travel.trip.get("n", "-")); await w(3); await shot("go"); await until(func(): return m.orbiting, 60); print("6 목성 도착 ", (Time.get_ticks_msec() - t0) / 1000.0, "초"); await w(.3); await shot("arr")
func far() -> void: ## 가장 먼 곳, 은하 이동
	await w(.5); for n in ["명왕성", "수성", "토성"]: var t0 := Time.get_ticks_msec(); m.travel.go(body(n)); await until(func(): return m.travel.trip.is_empty(), 60); print(n, " ", (Time.get_ticks_msec() - t0) / 1000.0, "초 orbit=", m.orbiting, " d/R ", body(n).dist / body(n).R)
func trips() -> void: ## 행성에 내려 걷는 중 -> 메뉴로 다른 행성 착륙
	await toland("달"); m.toggle_menu(); await w(.3); await shot("a", 10); m.menus._here = false; m.menus.open(); await w(.2); await shot("b", 10); var b := find_btn("착륙", null, 0); print("btn ", b != null and not b.disabled); var p := at_btn(b); point(p, 0, 0, false); await w(.3); point(p, 0, 1, false); await w(.2); m.player.R.sim = {}; var t0 := Time.get_ticks_msec(); print("trip ", m.travel.trip.get("n", "-"), " ", m.travel.trip.get("then", "-")); await until(func(): return m.travel.trip.is_empty(), 95); print("도착 ", (Time.get_ticks_msec() - t0) / 1000.0, "초 landed=", m.landed, " on ", m.surface.body.name if m.surface.body else "-", " mode ", m.mode); await w(.3); m._context(); print("act ", m.act.get("label")); await shot("c"); m.do_act(); await w(.5); print("mode ", m.mode)
func place() -> void: ## 표면: 신호로 이동, 순간 이동, 함선 복귀
	await toland("화성"); var T: Travel = m.travel; var R: Hand = m.player.R; print("places ", T.places().map(func(q): return "%s %d" % [q.n, q.d])); await w(.4); print("spots ", T.spots.map(func(q): return q.label)); var sp = null; for q in T.spots: if (q.label as String).begins_with("◇"): sp = q
	if sp: var d: Vector3 = sp.p - m.player.head(); m.player.place(m.player.head(), atan2(-d.x, -d.z)); await w(.4); for q in T.spots: if q.label.begins_with("◇"): sp = q; break
	if sp: point(sp.p, 0, 0, false); await w(.3); await shot("a"); point(sp.p, 0, 1, false); await w(.2); R.sim = {}; await until(func(): return not m.busy, 20); await w(.5); m._context(); print("at ", m.act.get("label"), " ship ", m.player.head().length()); await shot("b")
	var h0: Vector3 = m.player.head(); var hs := Vector3(.2, 1.2, -.3); R.sim = {"aim": Transform3D(Basis(Vector3.RIGHT, .15), hs), "stick": Vector2(0, 1)}; await w(.5); print("aim ", T.aiming, " ok ", T._ok); await shot("c"); R.sim = {"aim": Transform3D(Basis(Vector3.RIGHT, .15), hs)}; await w(.6); print("blink ", h0.distance_to(m.player.head()))
	m.toggle_menu(); await w(.3); await shot("d", 10); var p := at_btn(find_btn("가기", null, 0)); point(p, 0, 0, false); await w(.2); point(p, 0, 1, false); await w(.2); R.sim = {}; await until(func(): return not m.busy, 20); print("ship d ", m.player.head().length()); await w(.3); await shot("e"); m.toggle_menu(); await w(.2); p = at_btn(find_btn("함선 타기")); point(p, 0, 0, false); await w(.2); point(p, 0, 1, false); await w(.2); R.sim = {}; await w(1.2); print("mode ", m.mode, " spots ", T.spots.map(func(q): return q.label))
	await shot("f"); for q in T.spots: if q.label == "조종석": sp = q
	point(sp.p, 0, 0, false); await w(.2); point(sp.p, 0, 1, false); await w(.3); R.sim = {}; print("sit ", m.mode); m.player.L.sim = {"stick": Vector2(0, 1)}; await w(1.5); m.player.L.sim = {}; print("throttle takeoff ", not m.landed); await until(func(): return not m.busy, 10); T.go_place(T.places()[0].p, T.places()[0].n); await until(func(): return m.landed, 60); print("poi landing ", m.landed, " d ", T.places()[0].d)
func hops() -> void: ## 행성 표면에서 먼 별까지 (연료 보충 포함), 정거장 도킹
	await toland("달"); var s: Dictionary = {}; for q in G.cat.near(m.space.star.pos, 12, 0, 200): if (q.pos as Vector3).length() > 6.5 and q.kind == "star": s = q; break
	G.d.fuel = 30.0; print("star ", s.name, " pc ", (s.pos as Vector3).length(), " range ", G.jump_range()); var t0 := Time.get_ticks_msec(); m.travel.go_star(s); await until(func(): return m.travel.trip.is_empty(), 108); print("도착 ", m.space.star.name, " ", (Time.get_ticks_msec() - t0) / 1000.0, "초 fuel ", G.d.fuel, " mode ", m.mode)
func dockin() -> void: ## 메뉴 한 번으로 도킹, 라운지에서 다른 행성으로, 유람
	m.travel._dock_any(); await until(func(): return m.mode == "LOUNGE" and not m.busy, 60); print("dock ", m.mode); await w(.4); print("spots ", m.travel.spots.map(func(q): return q.label)); await shot("a"); var sp = m.travel.spots[1]; m.player.place(m.player.head(), PI); await w(.3); sp = m.travel.spots[1]; point(sp.p, 0, 0, false); await w(.3); await shot("b"); point(sp.p, 0, 1, false); await w(.3); m.player.R.sim = {}; print("kiosk ", m.panel.visible, " ", m.menus.page); m.panel.visible = false
	var h0: Vector3 = m.player.head(); m.player.R.sim = {"aim": Transform3D(Basis(Vector3.RIGHT, -.2), Vector3(.2, 1.2, -.3)), "stick": Vector2(0, 1)}; await w(.4); await shot("c"); m.player.R.sim = {"aim": m.player.R.sim.aim}; await w(.5); m.player.R.sim = {}; print("lounge blink ", h0.distance_to(m.player.head())); m.travel.go(body("달")); await until(func(): return m.travel.trip.is_empty(), 60); print("달 orbit ", m.orbiting, " ", m.mode); await toland("달"); m.toggle_tour(); await until(func(): return m.loc == "SPACE" and m.auto, 25); print("tour from foot ", m.loc, " ", m.mode, " auto ", m.auto)
func skyt() -> void:
	await w(.6); var R: Hand = m.player.R; var J := body("목성"); m.travel.cancel(false); m.att = Basis.looking_at(J.dir, Vector3.UP); await w(.3)
	for k in 5:
		var p: Vector3 = m.player.head() + m.space.frame * J.dir * 300.0; point(p, 0, 1.0 if k == 3 else 0.0, false); await get_tree().process_frame; await get_tree().process_frame; await w(.1); var r := R.ray(); print(k, " act ", R.active(), " d ", r[1], " want ", m.space.frame * J.dir, " ui ", R.over_ui, " hov ", m.travel._hov[false], " sky ", m.travel._sky(r[1]), " who ", m.panel.who, " trig ", R.trigger, " pop ", m.travel.pop.visible, " busy ", m.busy, " dash ", m.ship.dash.who, " tip ", R.tip, " dd ", R.tip.distance_to(m.ship.dash.global_position), " held ", R.held, " btn ", m.ship.buttons.filter(func(b): return b.t > 0).map(func(b): return b.id))
func cxl() -> void: ## 멈추기, 조종간으로 끊기, 객실, 선외, 바이크에서 출발
	await w(.5); var R: Hand = m.player.R; m.travel.go(body("화성")); await w(2); m._button("auto"); await w(.2); print("B 멈춤 ", not m.travel.active(), " tour ", m.tour); m.travel.go(body("화성")); await w(1.5); R.sim = {"aim": Transform3D(Basis.IDENTITY, Vector3(.3, .9, -.3)), "stick": Vector2(1, 0)}; await w(1.2); R.sim = {}; print("스틱으로 끊기 ", not m.travel.active())
	m.stand(); await until(func(): return m.mode == "CABIN" and not m.busy, 5); m.travel.go(body("달")); await until(func(): return m.travel.trip.is_empty(), 40); print("객실에서 달 ", m.mode, " orbit ", m.orbiting); m.exit_ship(); await until(func(): return m.mode == "EVA" and not m.busy, 15); print("mode ", m.mode); m.travel.go(body("지구")); await until(func(): return m.travel.trip.is_empty(), 45); print("선외에서 지구 ", m.mode, " orbit ", m.orbiting, " d/R ", body("지구").dist / body("지구").R)
func ocean() -> void: ## 바다 위에서 착륙: 육지를 찾아간다. 가스 행성 진입
	await w(.4); m.travel.go(body("지구"), "land"); await until(func(): return m.travel.trip.is_empty(), 100); print("지구 landed ", m.landed, " h ", m.surface.ground(m.sx, m.sz) - m.surface.sea, " form ", m.surface.form)
func gasin() -> void:
	await w(.4); m.travel.go(body("토성"), "land"); await until(func(): return m.travel.trip.is_empty(), 60); await w(.5); print("토성 loc ", m.loc, " ", m.surface.body.name if m.surface.body else "-"); m.travel.go(body("달")); await until(func(): return m.travel.trip.is_empty(), 60); print("달 ", m.loc, " orbit ", m.orbiting)
func bikego() -> void:
	await toland("화성"); m.bike = true; m.bike_n.visible = true; await w(.3); m.travel.go_place(m.travel.places()[0].p, "신호"); await until(func(): return not m.busy and m.travel.trip.is_empty(), 20); print("bike ", m.bike, " ship ", m.player.head().length()); m.bike = true; m.travel.go(body("달")); await until(func(): return m.travel.trip.is_empty(), 60); print("달 ", m.loc, " ", m.mode, " bike ", m.bike, " orbit ", m.orbiting)
func evat() -> void:
	await w(.4); m.stand(); await w(1.0); m.travel.go(body("달")); await until(func(): return m.travel.trip.is_empty(), 40); print("pre mode ", m.mode, " spd ", m.speed, " busy ", m.busy, " auto ", m.auto, " orb ", m.orbiting); m.exit_ship()
	for i in 14: print(i, " ", m.mode, " spd ", m.speed, " busy ", m.busy, " act ", m.travel.active(), " auto ", m.auto, " trip ", m.travel.trip, " thr ", m.ship.throttle); await w(.4)
func gripf() -> void: ## 손으로 레버와 조종간 잡기: 비트는 대로 기수가 돌아야 한다
	await w(.5); m.travel.cancel(false); var R: Hand = m.player.R; var L: Hand = m.player.L; var hs := Vector3(.35, .8, -.35)
	for q in [["앞으로 기울임", Vector3(-.4, 0, 0)], ["오른쪽 비틀기", Vector3(0, -.4, 0)], ["오른쪽 기울임", Vector3(0, 0, -.4)]]:
		R.sim = {"aim": Transform3D(Basis.IDENTITY, hs)}; await w(.2); R.sim = {"aim": Transform3D(Basis.IDENTITY, hs), "grip": 1.0}; await w(.2); var a0: Basis = m.att; R.sim = {"aim": Transform3D(Basis.from_euler(q[1]), hs), "grip": 1.0}; await w(1.2); var r: Vector3 = (a0.inverse() * m.att).get_euler(); print(q[0], " grab=", R.grab_id, " 기수 pitch %.0f yaw %.0f roll %.0f" % [rad_to_deg(r.x), rad_to_deg(r.y), rad_to_deg(r.z)]); R.sim = {}; await w(.6)
	hs = Vector3(-.35, .8, -.25); L.sim = {"aim": Transform3D(Basis.IDENTITY, hs)}; await w(.2); L.sim = {"aim": Transform3D(Basis.IDENTITY, hs), "grip": 1.0}; await w(.2); var a1: Basis = m.att; L.sim = {"aim": Transform3D(Basis.from_euler(Vector3(.3, .3, 0)), hs + Vector3(0, 0, -.15)), "grip": 1.0}; await w(1); print("레버 ", m.ship.throttle, " 기수 변화 ", rad_to_deg((a1.inverse() * m.att).get_rotation_quaternion().get_angle())); L.sim = {}
	R.sim = {"stick": Vector2(0, 1)}; var a2: Basis = m.att; await w(1); print("스틱 앞 pitch ", rad_to_deg((a2.inverse() * m.att).get_euler().x)); R.sim = {}; await w(.4)
	m.stand(); await w(.8); for t in [30, 0]: G.d.opt["turn"] = t; await w(.2); var y0: float = m.player.rotation.y; R.sim = {"stick": Vector2(1, 0)}; await w(.8); R.sim = {}; await w(.2); print("회전 설정 ", t, ": ", rad_to_deg(angle_difference(y0, m.player.rotation.y)))
	m.toggle_menu(); await w(.3); m.menus.open("nav"); await w(.2); var p := at_btn(find_btn("별지도")); point(p + Vector3(0, 1.2, 0), 0, 1, false); await w(.2); point(p, 0, 1, false); await w(.4); print("누른 채 들어오기(무시해야 함): ", m.menus.page); point(p, 0, 0, false); await w(.2); point(p, 0, 1, false); await w(.2); print("다시 누르기: ", m.menus.page)
func lavad() -> void: ## 용암 행성 여러 곳의 채취물 수
	await m.space.load_system(G.cat.by_id("h:1")); m._enter_system(); await w(.3)
	for q in [[10, 20], [-30, 80], [45, 200], [-5, 300]]: await toland("카노푸스 b", q[0], q[1]); await w(1); print("lat ", q, " n ", m.surface.items.size(), " ", m.surface.items.reduce(func(a, x): a[x.k] = a.get(x.k, 0) + 1; return a, {})); m.board(); m.sit(); await m.to_space(); await until(func(): return not m.busy, 10)
func toxl() -> void: ## 외계 정글 풍경
	await m.space.load_system(G.cat.by_id("h:1")); m._enter_system(); await w(.3); await toland("카노푸스 d", 12, 40); await w(2); m.player.place(Vector3(0, m._foot_y(0, 22), 22), PI, true); await w(.6); await shot("0"); look(-.35, .6); await shot("1")
func st(d: Vector2, n := 1, left := false, aim = null) -> void: ## 스틱 한 번 밀었다 놓기
	var h: Hand = m.player.L if left else m.player.R
	for i in n: for v in [d, Vector2.ZERO]: h.sim = {"stick": v, "aim": aim if aim != null else Transform3D(Basis(Vector3.RIGHT, .5), Vector3(.25 * (-1 if left else 1), 1.0, -.3))}; await w(.09)
func cn() -> String: var P: VRPanel = m.travel.pop if m.travel.pop.visible else m.panel; return "없음" if P.cur == null else ("별:" + P.cur.stars[P.star].name if P.star >= 0 else (P.cur.text if P.cur is Button else "지도"))
func press(k := "ax") -> void: var h: Hand = m.player.R; var a: Transform3D = h.aim.transform; h.sim = {"aim": a, k: 1.0 if k == "trigger" else true}; await w(.1); h.sim = {"aim": a}; await w(.15)
func stickm() -> void: ## 메뉴: 레이저 항상 보이기, 스틱으로 칸 옮기기
	await w(.6); m.travel.cancel(false); var R: Hand = m.player.R; m.player.L.sim = {"aim": Transform3D(Basis(Vector3.RIGHT, .3), Vector3(-.25, 1.0, -.3))}; R.sim = {"aim": Transform3D(Basis(Vector3.RIGHT, .5), Vector3(.25, 1.0, -.3))}; print("메뉴 전 레이저 ", R.las.visible); m.toggle_menu(); await w(.4); print("메뉴 뒤 레이저 L ", m.player.L.las.visible, " R ", R.las.visible, " 첫 칸 ", cn()); await shot("a")
	await st(Vector2(1, 0)); print("오른쪽 -> ", cn()); await st(Vector2(0, -1), 2); print("아래 2 -> ", cn(), " ", m.panel._cp); await shot("b"); await st(Vector2(-1, 0), 2); print("왼쪽 2 -> ", cn(), " page ", m.menus.page); await st(Vector2(0, -1)); print("아래 -> ", cn(), " page ", m.menus.page)
	print("page ", m.menus.page); await st(Vector2(1, 0)); print("지도 안 -> ", cn()); await st(Vector2(1, 0), 2); print("지도 오른쪽 2 -> ", cn()); await shot("c"); await press(); print("A 로 별 고르기 ", m.menus.sel_star.get("name", "-")); await shot("d")
	m.show_menu("nav"); await w(.2); m.panel.reset_nav(); await w(.2); print("다시 첫 칸 ", cn()); var pg: int = m.menus._scroll; await st(Vector2(1, 0), 2); print("오른쪽 끝에서 더 -> 쪽 ", pg, " -> ", m.menus._scroll, " ", cn()); await st(Vector2(-1, 0)); print("왼쪽 -> ", cn())
	print("자동항법 전 ", m.auto, " throttle ", m.ship.throttle, " att 그대로"); await press(); print("A 출발: trip ", m.travel.trip.get("n", "-"), " panel ", m.panel.visible, " auto ", m.auto); m.travel.cancel(false)
	m.toggle_menu(); await w(.3); await st(Vector2(0, -1), 1); var c1 := cn() + str(m.panel._cp); await press("trigger"); print("스틱 뒤 트리거(허공): 칸 ", c1, " trip ", m.travel.trip.get("n", "-")); m.travel.cancel(false); m.toggle_menu(); await w(.3); await press("by"); print("B 닫기 ", not m.panel.visible, " auto ", m.auto)
	m.toggle_menu(); await w(.3); await st(Vector2(0, -1), 1); var p := at_btn(find_btn("도움말")); point(p, 0, 0, false); await w(.25); print("레이저로 돌아오기 -> ", cn()); point(p, 0, 1, false); await w(.2); print("page ", m.menus.page); point(p, 0, 0, false); await w(.2); await shot("e")
	var a := Transform3D(R.aim.transform); m.toggle_menu(); m.show_menu("nav"); await w(.3); p = at_btn(find_btn("별지도")); point(p, 0, 0, false); await w(.2); a = R.aim.transform; print("레이저 ", cn()); await st(Vector2(1, 0), 1, false, a); print("레이저 둔 채 스틱 오른쪽 -> ", cn()); R.sim = {"aim": a, "trigger": 1.0}; await w(.15); print("트리거: trip ", m.travel.trip.get("n", "-"), " page ", m.menus.page); R.sim = {}; m.travel.cancel(false)
	m.travel.show_body(body("화성")); await w(.3); print("작은 창 첫 칸 ", cn()); await st(Vector2(1, 0)); print("오른쪽 -> ", cn()); await shot("f"); await press(); print("trip ", m.travel.trip.get("n", "-"), " ", m.travel.trip.get("then", "-")); m.travel.cancel(false)
	m.toggle_menu(); await w(.3); var a0: Basis = m.att; await st(Vector2(1, 0)); a0 = m.att; R.sim = {"stick": Vector2(1, 0), "aim": a}; await w(.15); m.toggle_menu(); await w(.6); print("닫은 뒤 밀던 스틱은 무시 ", rad_to_deg((a0.inverse() * m.att).get_rotation_quaternion().get_angle()) < 1.0); R.sim = {"aim": a}; await w(.1); R.sim = {"stick": Vector2(1, 0), "aim": a}; await w(.8); print("놓았다 밀면 회전 ", rad_to_deg((a0.inverse() * m.att).get_rotation_quaternion().get_angle()))
func stickf() -> void: ## 걷는 중 메뉴: 스틱이 몸을 움직이지 않는다
	await toland("화성"); m.toggle_menu(); await w(.4); var h0: Vector3 = m.player.head(); print("첫 칸 ", cn()); await shot("a"); await st(Vector2(0, -1), 1, true); print("왼손 스틱 아래 -> ", cn(), " ", m.panel._cp); m.player.L.sim = {}; m.player.R.sim = {"stick": Vector2(0, -1), "aim": Transform3D(Basis(Vector3.RIGHT, .4), Vector3(.25, 1.0, -.3))}; await w(1.0); print("길게 아래 -> ", cn(), " ", m.panel._cp); print("몸 이동 ", h0.distance_to(m.player.head())); m.player.R.sim = {}; await w(.1); await shot("b"); m.panel.reset_nav(); await w(.2); await st(Vector2(0, -1)); await press(); await until(func(): return not m.busy and m.travel.trip.is_empty(), 15); print("신호로 이동 ", m.player.head().length(), " 공중 ", m.air); await shot("c")
