extends Node3D
## 무한우주 — 전체 게임 흐름. 함선은 항상 월드 원점에 고정되고 우주가 움직인다
var xr: XRInterface
var space: Space
var ship: Ship
var player: Player
var surface: Surface
var lounge: Lounge
var forage: Forage
var travel: Travel
var env: Environment
var sun: DirectionalLight3D
var sysnode: Node3D                 # 항성계 축 (정거장, 소행성)
var landnode: Node3D                # 지형 축
var warp: ShaderMaterial
var dust: ShaderMaterial
var dust_mi: MeshInstance3D
var panel: VRPanel
var menus: Menus
var wrist: Node3D
var mode := "SEAT"                  # SEAT CABIN FOOT EVA LOUNGE
var loc := "SPACE"                  # SPACE SURF
var landed := false
var landing := false
var bike := false
var busy := true
var docked: Body = null
var anchor: Body
var sx := 0.0
var sy := 0.0
var sz := 0.0
var att := Basis.IDENTITY           # 함선 -> 항성계(우주) / 지형(지상)
var avel := Vector3.ZERO
var speed := 0.0
var target: Body = null
var near_body: Body = null
var auto := false
var orbiting := false
var tour := false
var tour_t := 0.0
var tour_seen := {}
var act := {}
var stations := {}
var fields := {}
var marks: Array[Label3D] = []
var _mk := 0
var beam: MeshInstance3D
var beam2: MeshInstance3D
var impact: MeshInstance3D
var bike_n: Node3D
var flag_free := false
var vy := 0.0
var jet := 1.0
var air := 0.0
var step_t := 0.0
var scan_t := 0.0
var scan_marks := 0.0
var site := Vector3.ZERO
var _dash_t := 0.0
var _save_t := 0.0
var _near := 1e12
var _thr := 0.0
var lift := 0.0
var _g := 9.8
var _dtrav := Vector3.ZERO
var test_hook := Callable()

var _inn := -1.0
func _ready() -> void:
	xr = XRServer.find_interface("OpenXR"); var on := xr != null and xr.is_initialized()
	if on:
		get_viewport().use_xr = true; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); get_viewport().msaa_3d = Viewport.MSAA_4X; xr.pose_recentered.connect(recenter); xr.session_begun.connect(_xr_begun); xr.session_visible.connect(func(): G.save())
	env = Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color.BLACK; env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(.4, .5, .7); env.ambient_light_energy = .16; var we := WorldEnvironment.new(); we.environment = env; add_child(we)
	sun = DirectionalLight3D.new(); sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; sun.directional_shadow_max_distance = 9.0; sun.shadow_bias = .04; sun.shadow_normal_bias = 1.2; sun.light_energy = 1.5; add_child(sun)
	sysnode = Node3D.new(); add_child(sysnode); landnode = Node3D.new(); add_child(landnode); space = Space.new(); add_child(space); surface = Surface.new(); add_child(surface); ship = Ship.new(); add_child(ship); player = Player.new(); add_child(player); forage = Forage.new(); forage.M = self; add_child(forage); travel = Travel.new(); travel.M = self; add_child(travel)
	warp = U.shader_mat("res://shaders/warp.gdshader", 4); var wm := U.inst(self, U.disc_mesh(24, 48), warp); U.always_visible(wm); warp.set_meta("mi", wm)
	dust = U.shader_mat("res://shaders/particles.gdshader", 3); dust.set_shader_parameter("box", 60.0); dust.set_shader_parameter("color", Color(.6, .75, 1, .5)); dust.set_shader_parameter("line", 1.0); dust_mi = U.inst(self, Surface.pt_mesh(420, true), dust); U.always_visible(dust_mi)
	panel = VRPanel.make(Vector2i(1120, 760), Vector2(1.12, .76), true); add_child(panel); panel.menu_style(); panel.visible = false; menus = Menus.new(self, panel)
	var du := DashUI.new(); du.M = self; du.set_anchors_preset(Control.PRESET_FULL_RECT); ship.dash.set_ui(du)
	for i in 28: var l := U.label(self, "", .034, Vector3.ZERO); l.billboard = BaseMaterial3D.BILLBOARD_ENABLED; l.render_priority = 12; l.outline_size = 6; l.outline_modulate = Color(0, .03, .06, .6); l.visible = false; marks.append(l)
	beam = _beam(Color(.35, 1, .9)); beam2 = _beam(Color(1, .5, .25)); var im := SphereMesh.new(); im.radius = .5; im.height = 1; im.radial_segments = 10; im.rings = 5; impact = U.inst(self, im, U.shader_mat("res://shaders/holo.gdshader", 7)); impact.visible = false
	bike_n = Structs.bike(); add_child(bike_n); bike_n.visible = false; _wrist(); ship.set_shelf(); G.changed.connect(ship.set_shelf)
	apply_settings(); player.flood(1.0); RenderingServer.global_shader_parameter_set("u_fog", 0.0)
	await space.load_system(G.cat.by_id(G.d.star)); _enter_system(true); await get_tree().create_timer(.3).timeout; recenter(); Sfx.music(0); busy = false
	await _fade(1.0, 0.0, 2.0)
	if G.d.first:
		G.d.first = 0; for t in ["나래호에 오신 걸 환영합니다. 지금 진짜 지구 궤도 위에 있어요", "가고 싶은 행성이나 별을 가리키고 트리거를 당기면 이동 창이 떠요. 오른손 B를 누르면 바로 달로 갑니다", "왼손 X는 메뉴. 레이저로 가리키고 트리거, 또는 스틱으로 칸을 옮기고 A를 누르세요"]: G.say(t, Color(1, .9, .6)); await get_tree().create_timer(5.0).timeout
	else: G.say("다시 만나서 반갑습니다, %s님. 여행을 이어갑니다" % G.rank())

func _xr_begun() -> void:
	apply_settings(); await get_tree().create_timer(.5).timeout; recenter()

func apply_settings() -> void:
	Sfx.refresh(); if xr and xr.is_initialized():
		xr.render_target_size_multiplier = G.opt("scale"); var rs: Array = xr.get_available_display_refresh_rates(); if rs.has(G.opt("hz")): xr.display_refresh_rate = G.opt("hz"); Engine.max_fps = 0

func recenter() -> void:
	match mode:
		"SEAT": player.place(Ship.SEAT)
		"LOUNGE": player.place(Vector3(0, 0, 3.0), 0, true)
	panel.visible = false

func _beam(c: Color) -> MeshInstance3D: var m := U.shader_mat("res://shaders/holo.gdshader", 6); m.set_shader_parameter("color", Color(c.r, c.g, c.b, 1.6)); var cy := CylinderMesh.new(); cy.top_radius = 1; cy.bottom_radius = 1; cy.height = 1; cy.radial_segments = 6; cy.rings = 1; var mi := U.inst(self, cy, m); mi.visible = false; return mi
func _set_beam(b: MeshInstance3D, a: Vector3, e: Vector3, r: float) -> void:
	var y := e - a; var l := maxf(y.length(), .01); y /= l; var x := y.cross(Vector3.UP if absf(y.y) < .95 else Vector3.RIGHT).normalized(); b.transform = Transform3D(Basis(x * r, y * l, x.cross(y) * r), (a + e) * .5); b.visible = true

func _fade(a: float, b: float, t: float, c := Color.BLACK) -> void:
	var tw := create_tween(); tw.tween_method(func(v: float): player.flood(v, c), a, b, t); await tw.finished
func _warp_amt(v: float) -> void: warp.set_shader_parameter("amount", v); warp.get_meta("mi").visible = v > .003; _wv = v
var _wv := 0.0

# ================= 항성계 진입 =================
func _enter_system(first := false) -> void:
	for d in [stations, fields]: for k in d: d[k].queue_free()
	stations.clear(); fields.clear(); target = null; tour_seen.clear(); auto = false; orbiting = false; speed = 0; ship.throttle = 0
	for b in space.bodies: if b.kind == "station": var n := Structs.station(b.poi == "iss", b.seed); sysnode.add_child(n); stations[b] = n; var tr := Traffic.new(); n.add_child(tr); tr.build(b.seed, b.poi == "iss"); if b.poi != "iss": var f := Field.new(); sysnode.add_child(f); f.build(b); fields[b] = f
	G.d.star = space.star.id; G.d.gal = space.star.gal; var nw: bool = not G.d.visited.has(space.star.id); G.d.visited[space.star.id] = 1
	var st := space.bodies[0]; var a := st; var k := 6.0; var dir := Vector3(.5, .22, .84).normalized(); space.tick()
	if first and space.star.id == "sol":
		for b in space.bodies: if b.name == "지구": a = b
		k = 2.9
	elif first: for b in space.bodies: if b.parent == st and b.kind != "station": a = b; k = 3.0; break
	if a != st: var s := Vector3(st.x - a.x, st.y - a.y, st.z - a.z).normalized(); dir = (s * .62 + s.cross(Vector3.UP).normalized() * .78 + Vector3(0, .18, 0)).normalized()
	elif st.kind == "bh": k = 45.0
	if a.ring.y > 0: k = maxf(k, a.ring.y * 1.7)
	anchor = a; sx = dir.x * a.R * k; sy = dir.y * a.R * k; sz = dir.z * a.R * k; att = Basis.looking_at(-dir, Vector3.UP).rotated(Vector3.UP, .22); near_body = a; ship.set_orrery(space.bodies, null)
	if space.star.id == "sol" and first: for b in space.bodies: if b.name == "달": target = b
	if nw and not first: G.xp(30); G.credits(300); G.say("새로운 항성계 도착: %s   +300 cr" % space.star.name, Color(.5, 1, .8))
	elif not first: G.say("%s 항성계에 도착했습니다" % space.star.name)
	if stations.is_empty(): Missions.event("deliver", {"star": space.star.id}) # 정거장이 없으면 도착이 곧 배달
	if G.d.visited.size() >= 10: G.ach("sys10")
	if G.d.visited.size() >= 100: G.ach("sys100")
	if space.star.id == "s:sgra": G.ach("center")
	G.save()

func altitude() -> float: return maxf(sy - surface.height(sx, sz), 0) if loc == "SURF" and surface.active else (maxf(near_body.dist - near_body.R, 0) if near_body else 0.0)
func can_fly() -> bool: return mode in ["SEAT", "CABIN"] and loc == "SPACE" and not busy
func on_foot_surface() -> bool: return mode == "FOOT" and loc == "SURF"
func status() -> String:
	if busy: return "이동 중"
	if tour: return "무한 유람 중"
	if landed: return "착륙 상태"
	if landing: return "자동 착륙 중"
	if orbiting: return "궤도 비행"
	if auto: return "자동항법: " + (target.name if target else "")
	return "대기권 비행" if loc == "SURF" else "수동 비행"

func set_target(b: Body) -> void:
	target = b; auto = false; orbiting = false; ship.set_orrery(space.bodies, b); Sfx.play("confirm", -6); if b: G.say("목표: %s  %s" % [b.name, U.dist_str(b.dist - b.R)])
func start_auto() -> void:
	if target == null: show_menu("nav"); G.say("목적지를 골라 주세요"); return
	travel.go(target)
func toggle_tour() -> void:
	tour = not tour; tour_t = 0; travel.trip = {}; if tour: G.say("무한 유람을 시작합니다. 편하게 구경하세요", Color(1, .85, .6)); if panel.visible: toggle_menu()
	else: auto = false

# ================= 매 프레임 =================
func _process(dt: float) -> void:
	dt = minf(dt, .05); RenderingServer.global_shader_parameter_set("u_t", fmod(Time.get_ticks_msec() * .001, 3600.0)); player.tick(dt); _menu_input(dt)
	if space.bodies.is_empty() or anchor == null: return
	if test_hook.is_valid(): test_hook.call(dt)
	space.tick(); _fly(dt); _frames(dt); _move(dt); _hands(dt); forage.tick(dt); travel.tick(dt); _hud(dt); _sound(dt); ship.update_controls(dt, _thr); ship.tick_toys(dt, Vector3(avel.y * .4, 0, absf(_thr - _pthr) * 3.0), _g if loc == "SURF" else 0.0); _pthr = _thr
	if mode == "LOUNGE" and lounge: lounge.tick(dt, player.head())
	if tour: _tour(dt)
	_save_t += dt; if _save_t > 45: _save_t = 0; G.save(); _income()
	G.d.fuel = minf(G.d.fuel + dt * (.15 + (5.0 if space.bodies[0].kind == "star" and space.bodies[0].dist < space.bodies[0].R * 9 else 0.0)), G.fuel_max())
var _pthr := 0.0
var mo := false    # 메뉴 창이 떠 있다: 스틱과 A, B는 메뉴가 쓴다
var _hush := false # 메뉴에서 밀던 스틱은 한 번 놓아야 다시 움직임에 쓰인다
func _menu_input(dt: float) -> void:
	var L := player.L; var R := player.R; mo = not busy and (panel.visible or travel.pop.visible); L.las.visible = false; R.las.visible = false; L.dot.scale = Vector3.ONE; R.dot.scale = Vector3.ONE
	travel.pop.nav(dt, [L, R]); if not travel.pop.visible: panel.nav(dt, [L, R])
	var still := L.stick == Vector2.ZERO and R.stick == Vector2.ZERO; _hush = not still and (mo or _hush); if _hush: L.stick = Vector2.ZERO; R.stick = Vector2.ZERO
func close_menu() -> void:
	if travel.pop.visible: travel.pop.visible = false; Sfx.play("click")
	elif panel.visible: panel.visible = false; Sfx.play("click")

func _income() -> void:
	## 기지 자동 수입 (45초마다)
	for k in G.d.base:
		for b in G.d.base[k]:
			if b.t == "antenna": G.d.credits += 25
			elif b.t == "solar": G.d.fuel = minf(G.d.fuel + 1, G.fuel_max())
			elif b.t == "drill" and randf() < .3 and G.cargo_used() < G.cargo_max(): var o: String = b.get("ore", "철"); G.d.cargo[o] = int(G.d.cargo.get(o, 0)) + 1

func _controls(dt: float) -> Vector3:
	## 스틱 입력 -> ship.stick (pitch, yaw, roll)
	var L := player.L; var R := player.R; var want := Vector3.ZERO
	if mode != "SEAT" or busy: ship.stick = ship.stick.lerp(Vector3.ZERO, minf(dt * 6, 1)); return Vector3.ZERO
	if not mo:
		var inv := -1.0 if G.opt("invert") > 0 else 1.0; want = Vector3(R.stick.y * inv, R.stick.x, L.stick.x if absf(L.stick.x) > .35 else 0.0); ship.throttle = clampf(ship.throttle + L.stick.y * dt * .8, 0, 1)
	for h: Hand in [L, R]:
		if h.grab_id == "": continue
		var loc_t := player.global_transform.affine_inverse() * h.palm
		if h.grab_id == "thr": ship.throttle = clampf(h.g_val + (h.g0.origin.z - loc_t.origin.z) / .24, 0, 1); ship.throttle = 0.0 if ship.throttle < .04 else ship.throttle
		else:
			var e := (loc_t.basis.orthonormalized() * h.g0.basis.orthonormalized().inverse()).get_euler(); var f := func(v: float) -> float: var d := signf(v) * maxf(absf(v) - .06, 0) / .5; return clampf(d, -1, 1)
			want = Vector3(f.call(e.x), f.call(-e.y), f.call(-e.z))
	if (auto or landing or not travel.trip.is_empty()) and (want.length() > .25 and R.grab_id == "stk" or R.stick.length() > .7): # 조종간이나 스틱을 밀고 있으면 수동으로
		_manual += dt; if _manual > (.1 if R.grab_id == "stk" else .45): _manual = 0; travel.cancel(false); G.say("수동 조종으로 전환")
	else: _manual = 0
	ship.stick = ship.stick.lerp(want, minf(dt * 9, 1)); return ship.stick

var _manual := 0.0
var _ad := 0.0 # 자동항법 출발 때 거리

func _fly(dt: float) -> void:
	if landed and mode == "SEAT" and not busy and ship.throttle > .45: takeoff() # 추력을 올리면 이륙
	var st := _controls(dt); var cur: Vector3 = Vector3(st.x * absf(st.x), -st.y * absf(st.y), -st.z * absf(st.z)) * Vector3(.75, .7, 1.1); avel = avel.lerp(cur, minf(dt * 3.5, 1)); _g = clampf(near_body.g if near_body else 9.8, .02, 30.0)
	if mode == "EVA" or mode == "LOUNGE" or landed: _thr = U.damp(_thr, 0, 3, dt); speed = 0 if landed or mode == "LOUNGE" else U.damp(speed, 0, 3, dt)
	if not landed and mode != "LOUNGE" and not busy:
		if auto or landing: pass
		else: att = (att * Basis.from_euler(avel * dt)).orthonormalized()
		if loc == "SPACE": _fly_space(dt)
		else: _fly_surf(dt)

func _fly_space(dt: float) -> void:
	near_body = null; _near = 1e30; var lim := 1e30
	for b in space.bodies:
		var d := b.dist - (150.0 if b.kind == "station" else b.R * (1.25 if b.is_star() and b.kind != "bh" else 1.0)); if b.kind != "station" and d < _near: _near = d; near_body = b
		if d < lim: lim = d
	for f in fields: var fd: float = (fields[f].position + Vector3(f.x - _px(), f.y - _py(), f.z - _pz())).length() - 2600.0; lim = minf(lim, maxf(fd, 350.0) if not (auto and target != f) else maxf(fd, 3000.0))
	# 기준 천체 바꾸기: 가까운 천체와 함께 움직인다
	var na := space.bodies[0]; var nd := 1e30
	for b in space.bodies: if not b.is_star() and b.dist < maxf(b.R * 60.0, 3e7 if b.kind != "station" else 2e5) and b.dist < nd: nd = b.dist; na = b
	if na != anchor: var x := _px(); var y := _py(); var z := _pz(); anchor = na; sx = x - na.x; sy = y - na.y; sz = z - na.z
	_ad = maxf(_ad, target.dist) if auto and target and not orbiting else 0.0; var cap := maxf(G.max_c() * U.C, _ad / (7.0 / (1 + .1 * (G.up("engine") - 1)))) # 자동항법은 아무리 멀어도 30초 안팎
	var vmax := clampf(lim * (1.7 if auto else .55), 45.0, cap); var v := ship.throttle * vmax
	if auto and target: v = _autopilot(dt, vmax)
	if absf(v) < 1.0: v = 0.0
	speed = U.damp(speed, v, (4.0 if auto else 2.2) if v > speed else (7.0 if auto else 4.0), dt); if v > 0 and speed > vmax: speed = vmax
	_thr = U.damp(_thr, clampf(speed / maxf(vmax, 1), 0, 1) if v > 0 else 0.0, 3, dt); var f := -att.z; if not orbiting: sx += f.x * speed * dt; sy += f.y * speed * dt; sz += f.z * speed * dt
	G.d.stats.dist += speed * dt; if speed > U.C * 1.05: G.ach("speed")
	if near_body.kind == "bh" and near_body.dist < near_body.R * 2.3: _wormhole(); return
	# 소행성/정거장 충돌
	for b in stations: var q := Vector3(_px() - b.x, _py() - b.y, _pz() - b.z); if q.length() < (170.0 if b.poi != "iss" else 60.0): _bump(q.normalized())
	for fb in fields:
		var F: Field = fields[fb]; var o := Vector3(_px() - fb.x, _py() - fb.y, _pz() - fb.z) - F.position; if o.length() < 7000: for q in F.rocks: if q.hp > 0 and o.distance_squared_to(q.p) < pow(q.r + 7, 2): _bump((o - q.p).normalized()); break
	if near_body.landable() and altitude() < clampf(near_body.R * .012, 300, 50000) and -att.z.dot(near_body.dir) > .1: enter_surface(near_body)
	elif near_body.kind in ["star", "neutron"] and near_body.dist < near_body.R * 1.32:
		var nb := near_body; var o := Vector3(_px() - nb.x, _py() - nb.y, _pz() - nb.z); o = o.normalized() if o.length() > 1.0 else att.z; anchor = nb; sx = o.x * nb.R * 1.36; sy = o.y * nb.R * 1.36; sz = o.z * nb.R * 1.36; speed = 0; ship.throttle = 0; auto = false; player.L.buzz(1, .3); player.R.buzz(1, .3); Sfx.play("error"); G.say("온도 한계! 별에서 물러납니다", Color(1, .4, .2))

func _bump(n: Vector3) -> void:
	sx += n.x * maxf(speed * .06, 4.0); sy += n.y * maxf(speed * .06, 4.0); sz += n.z * maxf(speed * .06, 4.0); if speed > 20: Sfx.play("thud"); player.L.buzz(1, .2); player.R.buzz(1, .2)
	speed *= .3; ship.throttle *= .3; auto = false
func _px() -> float: return anchor.x + sx
func _py() -> float: return anchor.y + sy
func _pz() -> float: return anchor.z + sz

func _autopilot(dt: float, vmax: float) -> float:
	var t := target; var stop := t.R * 2.7; if t.kind == "station": stop = 1100.0
	elif t.is_star(): stop = t.R * (5.0 if t.kind != "bh" else 30.0)
	if t.ring.y > 0: stop = t.R * t.ring.y * 1.7
	var d := t.dist; var aim := t.dir
	for b in space.bodies: # 길을 막는 천체 피해가기
		if b == t or b.kind == "station" or b.dist > d: continue
		var c := b.dir.dot(aim); if c <= 0: continue
		var pr := aim * c - b.dir; var miss := pr.length() * b.dist
		if miss < b.R * 1.5 and t.parent != null: aim = (b.dir * b.dist + (pr.normalized() if pr.length() > 1e-6 else b.dir.cross(Vector3.UP).normalized()) * b.R * 2.4).normalized()
	if d <= stop * 1.03 or orbiting:
		if not orbiting: orbiting = true; speed = 0; Sfx.play("confirm"); G.say("%s 도착" % t.name, Color(.5, 1, .8)); _scan_body(t)
		if t != anchor and t.kind != "station": return 0.0
		var o := Vector3(sx, sy, sz) if t == anchor else -t.dir * d; var ax := (Vector3(0, 1, 0) - o.normalized() * o.normalized().y).normalized(); var w := .011 if t.kind != "station" else .025; var bo := Basis(ax, w * dt)
		if t == anchor: var n := bo * (o / d); sx = n.x * d; sy = n.y * d; sz = n.z * d
		_turn_to(t.dir.rotated(Vector3.UP, .30 if t.kind != "station" else 0.0), dt, .9); return 0.0
	var al := _turn_to(aim, dt, 2.4); return minf(vmax, maxf((d - stop) * 1.35, 8.0)) if al > .985 else 0.0

func _turn_to(d: Vector3, dt: float, rate: float) -> float:
	var up := Vector3.UP if absf(d.y) < .96 else att.y; var q := Basis.looking_at(d, up).get_rotation_quaternion(); var c := att.get_rotation_quaternion(); var an := c.angle_to(q); if an > 1e-4: att = Basis(c.slerp(q, minf(minf(rate * dt / an * .5 + rate * dt * .55, 1), 1))).orthonormalized()
	return -att.z.dot(d)

func _fly_surf(dt: float) -> void:
	var gy := maxf(surface.height(sx, sz), surface.sea); var alt := sy - gy
	if landing: _autoland(dt, gy); return
	var vmax := clampf(26 + alt * .5, 26, 1100); var v := ship.throttle * vmax; speed = U.damp(speed, v, 1.6, dt); _thr = U.damp(_thr, ship.throttle, 3, dt); var f := -att.z; sx += f.x * speed * dt; sz += f.z * speed * dt; sy += f.y * speed * dt; G.d.stats.dist += speed * dt
	# 자동 수평 유지 + 지면 회피
	if absf(ship.stick.z) < .1: var r := att.get_euler(); att = Basis.from_euler(Vector3(r.x, r.y, lerp_angle(r.z, 0, minf(dt * 1.2, 1))))
	var ah := surface.height(sx + f.x * speed * .8, sz + f.z * speed * .8); var mn := maxf(maxf(gy, ah), surface.sea) + (7.0 if not near_body.is_gas() else 40.0); if sy < mn: sy = U.damp(sy, mn, 5, dt); 
	if sy < gy + 3: sy = gy + 3
	if sy > 6500 and not busy: leave_surface()

func find_site(at := Vector3.INF) -> void: ## at 을 주면 그 둘레에서 찾는다
	var bx := sx - att.z.x * minf(speed * 2.0, 400); var bz := sz - att.z.z * minf(speed * 2.0, 400); var best := 1e9; if at != Vector3.INF: bx = at.x; bz = at.z
	for i in 160:
		var a := i * 2.4; var r := 9.0 * sqrt(i) * (1.0 + i * .012); var x := bx + cos(a) * r; var z := bz + sin(a) * r; var h := surface.height(x, z); if h < surface.sea + 1.5 or (at != Vector3.INF and r < 26.0): continue
		var s := 0.0; for k in [[5, 0], [-5, 0], [0, 6], [0, -6]]: s = maxf(s, absf(surface.height(x + k[0], z + k[1]) - h))
		var c := s * 40 + r * .25; if c < best: best = c; site = Vector3(x, h + 1.12 + s * .5, z)
	if best > 1e8: site = Vector3.INF

func _autoland(dt: float, _gy: float) -> void:
	var dx := site.x - sx; var dz := site.z - sz; var d := sqrt(dx * dx + dz * dz); var hv := clampf(d * .7, 0, maxf(170, d * .16)); if d > .05: sx += dx / d * minf(hv * dt, d); sz += dz / d * minf(hv * dt, d)
	var ty := site.y if d < 25 else maxf(maxf(site.y, surface.height(sx, sz)) + 60, surface.sea + 60); var e := ty - sy; sy += clampf(e * .8, -maxf(90, -e * .3), maxf(60, e * .3)) * dt if absf(e) > .6 else signf(e) * minf(.7 * dt, absf(e)); speed = maxf(hv, absf(e)); _thr = U.damp(_thr, .45, 3, dt)
	var r := att.get_euler(); att = Basis.from_euler(Vector3(lerp_angle(r.x, 0, minf(dt * 1.5, 1)), r.y, lerp_angle(r.z, 0, minf(dt * 1.5, 1))))
	if d < .3 and absf(site.y - sy) < .02:
		landing = false; landed = true; fresh = true; speed = 0; ship.throttle = 0; att = Basis(Vector3.UP, r.y); Sfx.play("thud"); player.L.buzz(.8, .25); player.R.buzz(.8, .25); G.d.stats.lands += 1; var b := near_body; G.say("%s 착륙 완료" % b.name, Color(.5, 1, .8)); Missions.event("land", {"kind": b.kind}); G.discover(space.star.id + b.name + "/land", b.name + " 첫 착륙", 400); G.xp(15)
		if b.name == "달": G.ach("moon")
		if b.name == "화성": G.ach("mars")
		if b.name == "지구" and G.d.visited.size() > 1: G.ach("home")
		G.save()

func _frames(dt: float) -> void:
	## 좌표계 -> 월드
	var inv := att.inverse()
	if loc == "SPACE":
		space.render(_px(), _py(), _pz(), inv, _wv if _wt_mode == 0 else 0.0); sysnode.basis = inv; sysnode.visible = _wv < .9
		for b in stations: var n: Node3D = stations[b]; var d: float = b.dist; n.visible = d < 60000 and not (docked == b); if n.visible: n.position = Vector3(b.x - _px(), b.y - _py(), b.z - _pz()); n.basis = Basis.looking_at((Vector3(b.x - b.parent.x, 0, b.z - b.parent.z)).normalized(), Vector3.UP); var rg := n.get_node_or_null("ring"); if rg: rg.rotation.z += dt * .06; n.get_node("traffic").tick(dt)
		for b in fields: var F: Field = fields[b]; var o := Vector3(b.x - _px(), b.y - _py(), b.z - _pz()); F.visible = b.dist < 40000; F.position = F.center + o if F.visible else F.position; if b.dist < 40000: var bn := 0; for m in G.d.missions: if m.type == "bounty": bn = int(m.need) - int(m.have); F.tick(dt, -F.position, bn if F.position.length() < 6000 else 0)
		var sc := Space.star_col(space.bodies[0]).lerp(Color.WHITE, .5) * (2.0 * space.sun_vis); RenderingServer.global_shader_parameter_set("u_suncol", sc); RenderingServer.global_shader_parameter_set("u_amb", Color(.10, .11, .15)); RenderingServer.global_shader_parameter_set("u_fog", 0.0); sun.light_energy = (1.7 if mode != "LOUNGE" else .55) * space.sun_vis * (1.0 - _wv); sun.directional_shadow_max_distance = 24.0 if mode == "LOUNGE" else 9.0; sun.light_color = Space.star_col(space.bodies[0]).lerp(Color.WHITE, .5); env.ambient_light_color = Color(.4, .5, .7); env.ambient_light_energy = .22 + _wv * .5
		if surface.active: surface.update(dt, 0, 2200, 0, inv, space, Vector3.ZERO) 
	else:
		var S := surface.basis_sys(sx, sz); var b := surface.body; var up := S.y; var F := inv * S.transposed(); space.render(b.x + up.x * (b.R + maxf(sy, 10)), b.y + up.y * (b.R + maxf(sy, 10)), b.z + up.z * (b.R + maxf(sy, 10)), F)
		surface.shift_origin(sx, sz); landnode.basis = inv; landnode.position = inv * -Vector3(sx - surface.ox, sy, sz - surface.oz)
		var o := Vector3(sx, sy, sz); if mode == "FOOT": o += att * player.head()
		surface.update(dt, o.x, o.y, o.z, inv, space, -att.z * speed if not landed else Vector3.ZERO); sysnode.visible = false; sun.light_energy = 1.7 * smoothstep(-.03, .1, surface.sun_h) * space.sun_vis; env.ambient_light_color = surface.body.atm_col.lerp(Color.WHITE, .4) if surface.body.atm > .2 else Color(.4, .45, .6); env.ambient_light_energy = .22 + .5 * surface.day * minf(surface.body.atm, 1)
	var sd := (space.frame * space.sun_dir_sys).normalized(); if sd.length() > .5 and absf(sd.y) < .999: sun.basis = Basis.looking_at(-sd, Vector3.UP)
	# 우주먼지: 속도감
	dust_mi.visible = loc == "SPACE" and _wv < .5 and mode != "LOUNGE"; var vis := clampf(log(1.0 + speed) * 1.4, 0, 34); _dtrav += Vector3(0, 0, -vis) * dt * 1.6; for i in 3: _dtrav[i] = fposmod(_dtrav[i], 60.0)
	dust.set_shader_parameter("travel", _dtrav); dust.set_shader_parameter("streak", Vector3(0, 0, .04 + vis * .05)); dust.set_shader_parameter("rot", Basis.IDENTITY); dust.set_shader_parameter("color", Color(.6, .75, 1, .12 + minf(vis * .015, .4)))
	var lp := player.cam.global_position if mode in ["FOOT", "EVA"] else Vector3(0, .4, -4.5); RenderingServer.global_shader_parameter_set("u_lamp_pos", lp); RenderingServer.global_shader_parameter_set("u_lamp_dir", -player.cam.global_transform.basis.z if mode in ["FOOT", "EVA"] else Vector3(0, -.18, -1).normalized()); RenderingServer.global_shader_parameter_set("u_lamp", (1.0 if ship.lamp_on or (mode == "FOOT" and loc == "SURF" and surface.day < .35) else 0.0) * (2.6 if forage.has("lamp") else 1.0))
	ship.update_orrery(space.frame)
var _wt_mode := 0

# ================= 장면 전환 =================
func enter_surface(b: Body) -> void:
	if busy: return
	busy = true; auto = false; orbiting = false; landing = false; _wt_mode = 1; var at := b.atm > .08 or b.is_gas(); warp.set_shader_parameter("mode", 1.0); warp.set_shader_parameter("tint", Color(1, .35, .1) if not b.is_gas() else b.atm_col); G.say(("%s 대기권 진입" if at else "%s 강하 시작") % b.name)
	var l := b.rot(G.time).transposed() * Vector3(_px() - b.x, _py() - b.y, _pz() - b.z).normalized(); var lat := clampf(asin(clampf(l.y, -1, 1)), -1.35, 1.35); var lon := atan2(-l.z, l.x); var fwd := -att.z
	var lm = Surface.landmark(b); if lm:
		lat = lm.x; lon = lm.y; G.say("유적 신호를 따라 강하합니다", Color(1, .85, .5)); var site_l := Vector3(cos(lat) * cos(lon), sin(lat), -cos(lat) * sin(lon))
		if b.parent and b.parent.is_star() and _sunward(b).dot(site_l) < .25: _want_day = [b, site_l]
	elif l.dot(_sunward(b)) < .05: # 밤이면 낮 쪽 가장자리로 착륙 유도
		var s := _sunward(b); var q := (l + s * 1.2).normalized(); lat = clampf(asin(q.y), -1.35, 1.35); lon = atan2(-q.z, q.x)
	if at:
		var tw := create_tween(); tw.tween_method(_warp_amt, 0.0, 1.0, 2.2); _entry_snd = 1.0; await tw.finished
	else: await _fade(0, 1, 1.2)
	if not _want_day.is_empty(): # 유적지가 밤이면 낮이 되도록 자전 위상을 맞춘다
		var s0 := b.spin0; var bs := 9.0; var bv := s0; for i in 72: b.spin0 = fmod(s0 + TAU * i / 72.0, TAU); var e := absf(_sunward(b).dot(site_day()) - .55); if e < bs: bs = e; bv = b.spin0
		b.spin0 = bv; _want_day = []
	surface.start(b, lat, lon, landnode); var t0 := Time.get_ticks_msec()
	while surface.ready_ratio() < 1.0 and Time.get_ticks_msec() - t0 < 25000: await get_tree().process_frame
	var S := surface.basis_sys(0, 0); var f := S.transposed() * fwd; loc = "SURF"; near_body = b; space.hide_body = b; sx = 0; sz = 0; sy = maxf(surface.height(0, 0), 0) + (1500 if not b.is_gas() else 900); att = Basis(Vector3.UP, atan2(-f.x, -f.z)) * Basis(Vector3.RIGHT, -.12); speed = 220; ship.throttle = .35
	if lm: sx = 60 + sin(atan2(-f.x, -f.z)) * 900; sz = -60 + cos(atan2(-f.x, -f.z)) * 900; sy = 700
	if b.is_gas(): G.ach("gasdive"); G.discover(space.star.id + b.name + "/gas", b.name + " 구름층 진입", 500)
	if at: var tw := create_tween(); tw.tween_method(_warp_amt, 1.0, 0.0, 2.0); await tw.finished
	else: await _fade(1, 0, 1.0)
	_entry_snd = 0.0; busy = false; Sfx.music(1 + (b.seed % 3)); G.discover(space.star.id + b.name, "%s (%s)" % [b.name, b.kind_ko()], 250)
	G.say("A: 자동 착륙   또는 직접 날아서 내려가세요" if not b.is_gas() else "단단한 땅이 없습니다. 구름 사이를 날아 보세요. A: 우주로 복귀")
var _entry_snd := 0.0
var _want_day := []
func site_day() -> Vector3: return _want_day[1]
func _sunward(b: Body) -> Vector3: var s := space.bodies[0]; return b.rot(G.time).transposed() * Vector3(s.x - b.x, s.y - b.y, s.z - b.z).normalized()

func leave_surface() -> void:
	if busy: return
	busy = true; G.say("대기권을 벗어납니다"); await _fade(0, 1, 1.0); var b := surface.body; var S := surface.basis_sys(sx, sz); var u := S.y; att = (S * att).orthonormalized(); surface.stop(); space.star_gain = 1.0; loc = "SPACE"; landed = false; landing = false; space.hide_body = null; anchor = b; var r := b.R * 1.09 + 30000; sx = u.x * r; sy = u.y * r; sz = u.z * r; att = Basis.looking_at((u * .6 - S.z * .8).normalized(), u).orthonormalized(); speed = 0; ship.throttle = 0; await get_tree().process_frame; await _fade(1, 0, 1.0); busy = false; Sfx.music(0)

var fresh := false # 막 내려서 아직 밖에 안 나가 봤다
var _going := false
func to_space() -> void: ## 어디에 있든 함선을 타고 우주로
	if _going or busy: return
	_going = true
	match mode:
		"LOUNGE": await undock()
		"FOOT", "EVA": busy = true; await _fade(0, 1, .4); busy = false; board(); sit(); _fade(1, 0, .6)
	if loc == "SURF":
		landing = false; if landed: await takeoff(true)
		await leave_surface()
	_going = false

func takeoff(quiet := false) -> void:
	if busy or not landed: return
	landed = false; busy = true; landing = false; Sfx.play("jet", 0, .6); var y0 := sy; var tw := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT); _thr = .8; tw.tween_method(func(v: float): sy = y0 + v; _thr = .8, 0.0, 70.0, 4.0); await tw.finished; busy = false; ship.throttle = .25; if not quiet: G.say("위로 기수를 들어 올라가면 우주로 나갑니다. 메뉴에서 목적지를 골라도 됩니다")

func dock(b: Body) -> void:
	busy = true; auto = false; orbiting = false; G.say("%s 도킹 중" % b.name); await _fade(0, 1, 1.2); docked = b; mode = "LOUNGE"; speed = 0; ship.throttle = 0; anchor = b; var p := b.parent; var d := Vector3(p.x - b.x, p.y - b.y, p.z - b.z).normalized(); sx = d.x * 60; sy = d.y * 60; sz = d.z * 60; att = Basis.looking_at(d.rotated(Vector3.UP, .15), Vector3.UP)
	if lounge: lounge.queue_free()
	lounge = Lounge.new(); add_child(lounge); lounge.build(ship.mats, b.name); ship.visible = false; Sfx.play("thud", -6); await get_tree().process_frame; recenter(); Missions.event("deliver", {"star": space.star.id}); G.save(); Sfx.music(2); await _fade(1, 0, 1.0); busy = false; G.say("%s에 오신 것을 환영합니다" % b.name, Color(1, .85, .5))

func undock() -> void:
	busy = true; panel.visible = false; await _fade(0, 1, .8); lounge.queue_free(); lounge = null; ship.visible = true; var b := docked; docked = null; mode = "SEAT"; var p := b.parent; var d := Vector3(p.x - b.x, p.y - b.y, p.z - b.z).normalized(); var sd := d.cross(Vector3.UP).normalized(); sx = sd.x * 900; sy = sd.y * 900 + 80; sz = sd.z * 900; att = Basis.looking_at((-sd + d * .5).normalized(), Vector3.UP); recenter(); Sfx.music(0); await _fade(1, 0, .8); busy = false

func plan_jump(s: Dictionary) -> void: travel.go_star(s)

func next_hop() -> void:
	if G.d.get("route", {}).is_empty() or not can_fly(): return
	var to := G.cat.by_id(G.d.route.id); var here: Vector3 = space.star.pos; var rng := G.jump_range(); if to.gal != space.star.gal: G.d.route = {}; return
	if (to.pos as Vector3).distance_to(here) <= rng: G.d.route = {}; jump(to); return
	var best := {}; var bd := here.distance_to(to.pos) - .05
	for s in G.cat.near(here, rng, space.star.gal, 400): var d := (s.pos as Vector3).distance_to(to.pos); if d < bd: bd = d; best = s
	if best.is_empty(): G.say("이 거리로는 길이 없습니다. 점프 드라이브를 개조하세요", Color(1, .5, .3)); G.d.route = {}; return
	jump(best)

func jump(s: Dictionary, free := false) -> void:
	if busy: return
	var c := G.jump_cost((s.pos as Vector3).distance_to(space.star.pos)); if not free:
		if G.d.fuel < c: G.say("연료 부족 (%d 필요). 별 가까이에서 충전하세요" % c, Color(1, .5, .3)); Sfx.play("error"); return
		G.d.fuel -= c
	busy = true; auto = false; orbiting = false; G.say("점프 준비: %s" % s.name, Color(.75, .7, 1)); var d := ((s.pos as Vector3) - (space.star.pos as Vector3)).normalized() if s.gal == space.star.gal else -att.z; var tq := Basis.looking_at(d, Vector3.UP if absf(d.y) < .95 else Vector3.RIGHT).get_rotation_quaternion(); var q0 := att.get_rotation_quaternion()
	var tw := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT); tw.tween_method(func(v: float): att = Basis(q0.slerp(tq, v)), 0.0, 1.0, 2.2); await tw.finished
	_wt_mode = 0; warp.set_shader_parameter("mode", 0.0); warp.set_shader_parameter("tint", U.star_color(s.cls).lerp(Color(.25, .45, 1), .65)); Sfx.play("jump_charge"); ship.boost = 2.0; tw = create_tween().set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN); tw.tween_method(_warp_amt, 0.0, 1.0, 3.1); await tw.finished; Sfx.play("jump_boom"); player.L.buzz(1, .4); player.R.buzz(1, .4)
	_warp_snd = 1.0; var t0 := Time.get_ticks_msec(); await space.load_system(s); _enter_system(); while Time.get_ticks_msec() - t0 < 6500: await get_tree().process_frame
	_warp_snd = 0.0; Sfx.play("jump_boom", -3, 1.3); tw = create_tween().set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT); tw.tween_method(_warp_amt, 1.0, 0.0, 1.6); await tw.finished; ship.boost = 0; busy = false; G.d.stats.jumps += 1; G.ach("first_jump"); G.xp(12); Sfx.music(hash(s.id) % 4)
	if not G.d.get("route", {}).is_empty() and travel.trip.is_empty(): G.say("항로: %s까지 계속 가려면 A" % G.d.route.name)
var _warp_snd := 0.0

func gate(s: Dictionary, cr: int) -> void:
	if G.d.credits < cr: return
	G.credits(-cr); await undock(); jump(s, true)

func _wormhole() -> void:
	G.say("사건의 지평선을 넘습니다...", Color(1, .6, 1)); G.ach("bh"); var g := int(space.star.gal) + 1; var p := Vector3(randfn(0, 1), randfn(0, .05), randfn(0, 1)) * 4000.0; var c := G.cat.near(p, 30, g, 40).filter(func(s): return s.kind == "star"); if c.is_empty(): c = [G.cat.near(p, 32, g, 60)[0]]
	await jump(c[0], true); G.say("여기는 %d번째 은하. 아무도 본 적 없는 하늘입니다" % (g + 1), Color(1, .8, 1)); G.xp(150)

func _tour(dt: float) -> void:
	if busy or _going: return
	if mode in ["LOUNGE", "EVA", "FOOT"] or loc == "SURF": to_space(); return
	if auto and not orbiting: return
	tour_t -= dt; if tour_t > 0: return
	var c := space.bodies.filter(func(b): return not tour_seen.has(b.id) and b != near_body and (b.kind != "station" or randf() < .5)); if tour_seen.size() < 6 and not c.is_empty():
		c.sort_custom(func(a, b): return a.dist < b.dist); var b: Body = c[randi() % mini(3, c.size())]; tour_seen[b.id] = 1; target = b; ship.set_orrery(space.bodies, b); auto = true; orbiting = false; tour_t = 32.0; G.say("다음 목적지: %s" % b.name); if b.desc: G.say(b.desc, Color(.8, .9, 1))
	else: var n := G.cat.near(space.star.pos, G.jump_range() * 1.5, space.star.gal, 30).filter(func(s): return s.id != space.star.id); tour_t = 6.0; if not n.is_empty(): jump(n[randi() % n.size()], true)

# ================= 플레이어 이동 =================
func sit() -> void: mode = "SEAT"; bike = false; player.place(Ship.SEAT); Sfx.play("click")
func stand() -> void: mode = "CABIN"; player.place(Vector3(0, 0, 1.4), PI, true); Sfx.play("click"); G.say("객실: 무중력 장난감을 잡아 던져 보세요. 뒤쪽 문에서 밖으로 나갈 수 있어요")
func exit_ship() -> void:
	if loc == "SURF" and landed:
		mode = "FOOT"; fresh = false; ship.throttle = 0; vy = 0; player.place(Vector3(0, _foot_y(0, 8.6), 8.6), PI, true); Sfx.play("jet", -8); G.say("%s 표면  중력 %.2fg" % [near_body.name, near_body.g / 9.81])
		if not G.d.has("hint") and not surface.finds.is_empty(): G.say("반짝이는 것에 손을 대거나 가리키고 그립을 쥐면 채취합니다. 왼손 트리거로 스캔해 보세요", Color(1, .9, .6))
	elif loc == "SPACE" and speed < 60: mode = "EVA"; auto = false; orbiting = false; ship.throttle = 0; speed = 0; player.place(Vector3(0, 1.3, 8.2), 0); player.vel = Vector3(0, 0, .5); Sfx.play("jet"); G.ach("eva"); G.say("우주 유영: 왼쪽 스틱 이동, 오른쪽 스틱 위아래 상승/하강")
	elif loc == "SPACE": # 멈춘 다음 알아서 나간다
		travel.cancel(false); ship.throttle = 0; G.say("멈춘 뒤 밖으로 나갑니다"); var t0 := Time.get_ticks_msec(); while speed >= 60 and Time.get_ticks_msec() - t0 < 9000 and not travel.active(): await get_tree().process_frame
		if speed < 60 and loc == "SPACE" and mode in ["SEAT", "CABIN"] and not busy and not travel.active(): exit_ship()
	elif surface.body.is_gas(): G.say("가스 행성에는 내릴 땅이 없어요", Color(1, .6, .4))
	else: G.say("착륙한 뒤 나갈 수 있어요. 착륙합니다"); travel.go(surface.body, "land")
func board() -> void: bike = false; bike_n.visible = false; mode = "CABIN"; player.place(Vector3(0, 0, 4.3), 0, true); Sfx.play("jet", -8); G.save()

func bounds(z: float) -> Array: return [Vector3(-6.6, 0, -4.7), Vector3(6.6, 0, 5.6)] if mode == "LOUNGE" else [Vector3(-1.05, 0, -.3), Vector3(.62 if z > 3.0 else 1.05, 0, 5.0)]
func terr(w: Vector3) -> Vector3: return att * w + Vector3(sx, sy, sz)   # 월드 -> 지형 좌표
func _foot_y(x: float, z: float) -> float: var t := terr(Vector3(x, 0, z)); return maxf(surface.ground(t.x, t.z), surface.sea - 1.0) - sy

func _move(dt: float) -> void:
	var L := player.L; var R := player.R; var mv := player.move_vec(); var turning := 0.0
	if mode in ["FOOT", "CABIN", "LOUNGE", "EVA"] and not busy and not travel.aiming:
		if G.opt("turn") > 0 and not bike: player.turn(-deg_to_rad(G.opt("turn")) * R.flick())
		elif absf(R.stick.x) > .2: player.turn(-R.stick.x * dt * 1.7); turning = absf(R.stick.x)
	match mode:
		"CABIN", "LOUNGE":
			if busy: return
			player.position += mv * dt * 1.9; var h := player.head(); var B := bounds(h.z); var lo: Vector3 = B[0]; var hi: Vector3 = B[1]
			player.position.x += clampf(h.x, lo.x, hi.x) - h.x; player.position.z += clampf(h.z, lo.z, hi.z) - h.z; player.position.y = 0; _steps(mv.length() * dt * 1.9); player.vignette(mv.length() * .7 + turning * .5, dt)
		"FOOT":
			var sp := 26.0 if bike else (3.4 + (2.2 if L.click else 0.0)) * (1.6 if forage.has("run") else 1.0); var g := maxf(near_body.g, .35) * (.38 if forage.has("float") else 1.0); var v := mv * sp
			if bike: var fw := player.head_yaw() * Vector3(0, 0, -1); v = fw * L.stick.y * sp + player.head_yaw() * Vector3(L.stick.x * 6, 0, 0)
			player.vel = player.vel.lerp(Vector3(v.x, 0, v.z), minf(dt * (3.0 if bike else 9.0 if air <= 0 else 1.2), 1)); player.position += player.vel * dt; var hd := player.head(); var gy := _foot_y(hd.x, hd.z); G.d.stats.steps += player.vel.length() * dt
			if bike: player.position.y = U.damp(player.position.y, gy + .5, 7, dt); vy = 0; air = 0
			else:
				var by := player.position.y; vy -= g * dt
				if R.hit("ax") and air <= .05 and not mo: vy = 3.6 * (1.7 if forage.has("jump") else 1.0); air = .1; Sfx.play("footstep", -4)
				elif R.ax and not mo and vy < 5.0 * (1 + .2 * G.up("jet")) and air > .28 and jet > 0: vy += (g + 7.0) * dt; jet -= dt * .28 / (1 + .35 * (G.up("jet") - 1)) * (.4 if forage.has("jet") else 1.0); _jetting = .15
				by += vy * dt
				if by <= gy: if vy < -4: Sfx.play("thud", -12); 
				if by <= gy: by = gy; vy = 0; air = 0; jet = minf(jet + dt * .5, 1)
				elif by > gy + .12: air += dt
				if air <= 0: _steps(player.vel.length() * dt)
				player.position.y = by
			if gy < surface.sea - sy - .8 and not bike and surface.form == 4: player.position -= player.vel * dt * 2; player.vel = -player.vel; G.say("용암입니다!", Color(1, .4, .1))
			var am := player.vel.length() / 6.0 + (.3 if air > .3 else 0.0); player.vignette(clampf(am, 0, .9) + turning * .5, dt); if Vector2(hd.x, hd.z).length() > 20000: board()
		"EVA":
			var cb := player.cam.global_transform.basis; var a := (cb * Vector3(L.stick.x, 0, -L.stick.y) + Vector3(0, R.stick.y, 0)) * 5.0; player.vel += a * dt; player.vel *= pow(.72 if a.length() < .1 else .9, dt); if player.vel.length() > 40: player.vel = player.vel.normalized() * 40
			player.position += player.vel * dt; if a.length() > .5: _jetting = .1
			var h := player.head(); if h.length() > 2500: player.position -= h - h.normalized() * 2500; player.vel = Vector3.ZERO
			var c := Vector3(clampf(h.x, -1.7, 1.7), clampf(h.y, -.6, 2.5), clampf(h.z, -4.6, 6.0)); if h.distance_to(c) < .45: var n := (h - c).normalized() if h.distance_to(c) > .01 else Vector3.UP; player.position += n * (.46 - h.distance_to(c)); player.vel = player.vel.slide(n)
			player.vignette(clampf(player.vel.length() / 14, 0, .6), dt)
		"SEAT": player.vignette(0, dt)
	_jetting = maxf(_jetting - dt, 0)
	if bike and mode == "FOOT": bike_n.visible = true; var hp := player.head(); var yw := player.head_yaw(); bike_n.position = Vector3(hp.x, player.position.y - .12, hp.z) + yw * Vector3(0, 0, .05); bike_n.basis = bike_n.basis.slerp(yw * Basis(Vector3.FORWARD, L.stick.x * .15), minf(dt * 5, 1)).orthonormalized()
var _jetting := 0.0
func _steps(d: float) -> void: step_t += d; if step_t > 1.5: step_t = 0; Sfx.play("footstep", -14, randf_range(.85, 1.15))

# ================= 손/상호작용 =================
func _wrist() -> void:
	wrist = Node3D.new(); add_child(wrist); wrist.visible = false; var i := 0
	for d in [["menu", "메뉴"], ["act", "행동"], ["jumpup", "점프"], ["bike", "바이크"]]: var p := VRPanel.make(Vector2i(200, 90), Vector2(.075, .034)); wrist.add_child(p); p.position = Vector3((i % 2 - .5) * .082, .10 - (i / 2) * .042, 0); var b := Label.new(); b.text = d[1]; b.set_anchors_preset(Control.PRESET_FULL_RECT); b.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; b.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; b.add_theme_font_override("font", G.font); b.add_theme_font_size_override("font_size", 42); var sb := StyleBoxFlat.new(); sb.bg_color = Color(.05, .25, .38, .92); sb.set_corner_radius_all(18); b.add_theme_stylebox_override("normal", sb); p.set_ui(b); p.set_meta("id", d[0]); p.set_meta("t", 0.0); i += 1

func show_menu(pg: String) -> void:
	if not panel.visible: toggle_menu()
	menus.open(pg)
func toggle_menu() -> void:
	var hd := player.head(); var lost := panel.visible and (panel.global_position.distance_to(hd) > 2.4 or (player.head_yaw() * Vector3(0, 0, -1)).dot((panel.global_position - hd).normalized()) < .2) # 두고 온 창은 닫지 말고 앞으로
	panel.visible = lost or not panel.visible; travel.pop.visible = false; Sfx.play("click")
	if panel.visible:
		var h := player.head(); var f := player.head_yaw() * Vector3(0, 0, -1); var p := h + f * (.92 if mode == "SEAT" else 1.25) + Vector3(0, -.02 if mode != "SEAT" else .06, 0); if mode == "FOOT" and loc == "SURF": p.y = maxf(p.y, maxf(_foot_y(p.x, p.z), _foot_y(p.x - f.x * .4, p.z - f.z * .4)) + .5)
		panel.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP), p); panel.reset_nav(); menus.open()

func _button(id: String) -> void:
	Sfx.play("click")
	match id:
		"auto": if travel.active() or landing: travel.cancel() 
		else: start_auto()
		"action", "act": do_act()
		"jump": if not G.d.get("route", {}).is_empty(): next_hop() 
		else: show_menu("map")
		"menu": toggle_menu()
		"scan": _scan()
		"lamp": ship.lamp_on = not ship.lamp_on
		"music": Sfx.music((Sfx.track + 1) % 4); G.say("음악 %d번" % (Sfx.track + 1))
		"stand": stand()
		"sit": sit()
		"exit": exit_ship()
		"coffee": G.say(["커피 한 잔. 우주에서도 아메리카노", "뜨거우니 조심하세요. 무중력이면 방울로 떠다닙니다", "오늘의 원두: 지구산"][randi() % 3], Color(1, .8, .6)); Sfx.play("pickup", -6)
		"bike": call_bike()
		"jumpup": if air <= .05: vy = 3.6; air = .1

func call_bike() -> void:
	if mode != "FOOT" or loc != "SURF": return
	bike = not bike; bike_n.visible = bike; Sfx.play("confirm"); G.say("호버바이크 탑승: 왼쪽 스틱으로 달리기" if bike else "바이크를 돌려보냈습니다")

func _context() -> void:
	act = {}
	if busy: return
	match mode:
		"SEAT":
			if loc == "SURF":
				if landed: act = {"label": "내리기", "f": exit_ship} if fresh else {"label": "이륙", "f": takeoff}
				elif landing: act = {"label": "착륙 취소", "f": travel.cancel}
				elif near_body.is_gas() or att.z.y < -.45 or sy > 4500: act = {"label": "우주로", "f": leave_surface}
				else: act = {"label": "자동 착륙", "f": travel.go.bind(surface.body, "land")}
			else:
				for b in stations: if b.dist < 5000: act = {"label": "도킹: " + b.name, "f": dock.bind(b)}; return
				if near_body and near_body.landable() and near_body.dist < near_body.R * 3.4: act = {"label": "%s 착륙" % near_body.name if not near_body.is_gas() else "%s 구름 진입" % near_body.name, "f": travel.go.bind(near_body, "land")}
				elif not G.d.get("route", {}).is_empty() and travel.trip.is_empty(): act = {"label": "다음 점프", "f": func(): travel.go_star(G.cat.by_id(G.d.route.id))}
				elif target and not auto: act = {"label": "%s 출발" % target.name, "f": start_auto}
		"CABIN": var z := player.head().z; act = {"label": "밖으로 나가기", "f": exit_ship} if z > 3.3 else {"label": "조종석 앉기", "f": sit}
		"EVA": if player.head().distance_to(Vector3(0, 1, 6)) < 5: act = {"label": "함선 탑승", "f": board}
		"LOUNGE":
			var h := player.head(); if h.z > 4.2 and absf(h.x) < 1.2: act = {"label": "출항", "f": undock}; return
			for k in lounge.kiosks: if Vector2(h.x - k.pos.x, h.z - k.pos.z).length() < 1.5: act = {"label": k.label, "f": show_menu.bind(k.id)}
		"FOOT":
			var h := player.head(); if Vector2(h.x, h.z).length() < 11: act = {"label": "함선 탑승", "f": board}; 
			var t := terr(h); for p in surface.pois: if not p.done and (p.pos as Vector3).distance_to(t) < 17: act = {"label": "조사: " + p.name, "f": _investigate.bind(p)}
			for b in G.d.base.get(surface.site_key(), []): if b.t == "green" and Vector2(b.x - t.x, b.z - t.z).length() < 9 and Time.get_unix_time_from_system() - float(b.get("hv", 0)) > 600: act = {"label": "온실 수확", "f": _harvest.bind(b)}

func _harvest(b: Dictionary) -> void: ## 온실: 10분마다 익는다
	b["hv"] = Time.get_unix_time_from_system(); Sfx.play("pluck"); for k in ["산딸기", "약초", "나무열매", "들꽃"]: if randf() < .75: forage.got(k, randi_range(2, 4))

func do_act() -> void:
	if not act.is_empty(): Sfx.play("confirm", -4); var f: Callable = act.f; act = {}; f.call()

func _investigate(p: Dictionary) -> void:
	p.done = true; G.say(p.name, Color(1, .85, .5)); G.say(p.lore, Color(.85, .95, 1)); var first: bool = G.discover(p.key, p.name, 600)
	if p.type in ["monolith", "obelisk"]: G.ach("ruin"); if first: G.add_cargo("고대 합금", 2)
	if p.type in ["cache", "wreck"] and first: var o: String = Gen.ORES[randi() % 9]; var n := randi_range(4, 12); if G.add_cargo(o, n): G.say("%s %d개를 얻었습니다" % [o, n], Color(.6, 1, .7))

func build(k: String) -> void:
	if not on_foot_surface(): return
	var b: Array = Structs.BASES[k]; for o in b[1]: G.d.cargo[o] = int(G.d.cargo[o]) - int(b[1][o])
	G.credits(-int(b[2])); var t := terr(player.head() + player.head_yaw() * Vector3(0, 0, -11 if k in ["habitat", "green", "pad"] else -5)); var e := {"t": k, "x": t.x, "z": t.z, "r": player.cam.global_rotation.y, "ore": surface.body.ores[0]}; var key := surface.site_key(); if not G.d.base.has(key): G.d.base[key] = []
	G.d.base[key].append(e); surface.spawn_base(e); Sfx.play("levelup", -4); G.ach("base"); G.xp(20); toggle_menu(); G.say("%s 설치 완료. 이 별에 당신의 흔적이 남았습니다" % b[0], Color(.6, 1, .7)); G.save()

func _scan_body(b: Body) -> void:
	if G.discover(space.star.id + b.name, "%s (%s)" % [b.name, b.kind_ko()], 200 if b.kind != "station" else 50): Missions.event("scan", {})
	if b.desc: G.say(b.desc, Color(.8, .9, 1))

func _scan() -> void:
	if scan_t > 0: return
	scan_t = 1.6; scan_marks = 18.0; Sfx.play("scan")
	if loc == "SPACE":
		var n := 0; for b in space.bodies: if b.dist < maxf(b.R * 45, 4e7) * (1 + .4 * (G.up("scan") - 1)): _scan_body(b); n += 1
		if n == 0: G.say("스캔 범위에 천체가 없습니다. 더 가까이 가 보세요")
	else:
		var t := terr(player.head()); var hit := 0
		for h in surface.fauna.herd: var p: Vector3 = h.node.position; if Vector2(p.x + surface.ox - t.x, p.z + surface.oz - t.z).length() < 60 * (1 + .4 * (G.up("scan") - 1)): if G.discover(space.star.id + h.k.key, "%s의 생물: %s" % [surface.body.name, h.k.name], 450): Missions.event("scan", {}); G.ach("life"); hit += 1
		if t.y - surface.height(t.x, t.z) < 60: for i in surface.species.size(): if G.discover("%s%s-f%d" % [space.star.id, surface.body.name, i], "%s의 %s: %s" % [surface.body.name, "식물" if surface.body.life > 0 else "수정", Gen.star_name(surface.body.seed + i * 77)], 180): Missions.event("scan", {}); hit += 1
		if G.discover(space.star.id + surface.body.name + "/scan", "%s 지질 자료" % surface.body.name, 150): Missions.event("scan", {}); hit += 1
		if hit == 0: G.say("광맥 %d곳, 구조물 %d곳 표시" % [surface.ores.size(), surface.pois.size()])

func _hands(dt: float) -> void:
	var L := player.L; var R := player.R; scan_t = maxf(scan_t - dt, 0); scan_marks = maxf(scan_marks - dt, 0); _context(); beam.visible = false; beam2.visible = false; impact.visible = false; _lz = 0.0
	if busy: for h: Hand in [L, R]: h.beam.visible = false; h.dot.visible = false; h.grab_id = ""
	if busy: return
	if L.hit("ax") or L.hit("menu"): toggle_menu()
	var P: VRPanel = travel.pop if travel.pop.visible else panel
	if mo:
		if R.hit("ax"): P.act()
		elif R.hit("by") or L.hit("by"): close_menu()
	elif L.hit("by"):
		if mode == "SEAT": stand()
		else: do_act()
	if R.hit("ax") and mode != "FOOT" and not mo: do_act()
	if R.hit("by") and not mo:
		if mode == "SEAT": _button("auto")
		elif mode == "FOOT": call_bike()
		else: _scan()
	R.tool_mesh.visible = mode in ["FOOT", "EVA"] and not forage.busy(R)
	var far := mode in ["FOOT", "EVA"] and player.head().distance_to(ship.global_position) > 26.0; if far == ship.inner.visible: ship.show_inside(not far) # 멀리서는 선내를 그리지 않는다
	var inn := 0.0 if mode in ["FOOT", "EVA"] else 1.0; if inn != _inn: _inn = inn; L.light(inn); R.light(inn)
	# 손목 메뉴 (맨손)
	var wp := L.palm.origin; var to := wp - player.head(); wrist.visible = L.bare and to.length() < .65 and -player.cam.global_transform.basis.z.dot(to.normalized()) > .9
	if wrist.visible:
		wrist.global_transform = Transform3D(Basis.looking_at(to.normalized(), Vector3.UP), wp - to.normalized() * .06 + Vector3(0, .03, 0))
		for p in wrist.get_children(): var q: Vector3 = p.global_transform.affine_inverse() * R.tip; p.set_meta("t", maxf(p.get_meta("t") - dt, 0)); if absf(q.x) < .04 and absf(q.y) < .02 and absf(q.z) < .018 and p.get_meta("t") <= 0: p.set_meta("t", .8); R.buzz(); _button(p.get_meta("id"))
	for h: Hand in [L, R]: _hand(h, dt)
	if mo and P.visible and P.sk: for h: Hand in [L, R]: if not h.over_ui and h.held == null and h.grab_id == "" and h.hit("trigger"): P.act(); break # 스틱으로 고른 칸은 어디를 향해 있든 트리거로 눌린다
	if scan_t <= 0 and not mo and L.hit("trigger") and not L.over_ui and L.held == null and not forage.busy(L) and mode in ["FOOT", "EVA", "CABIN"]: _scan()
var _lz := 0.0

func _hand(h: Hand, dt: float) -> void:
	h.over_ui = false; h.beam.visible = false; h.dot.visible = false
	if not h.active(): h.grab_id = ""; panel.drop(h); travel.pop.drop(h); ship.dash.drop(h); return
	# 창이 먼저다: 그립을 쥐고 있어도 누를 수 있다
	var used := h.held != null; for p: VRPanel in [travel.pop, panel]: if used: p.drop(h)
	else: used = p.feed(h)
	if used and h.held == null: h.grab_id = ""; ship.dash.drop(h); return
	var loc_t := player.global_transform.affine_inverse() * h.palm
	# 잡고 있는 것
	if h.held != null:
		if h.grip < .35 and h.trigger < .35: h.held.held = false; h.held.v = h.vel; h.held.w = Vector3(randf() - .5, randf() - .5, randf() - .5) * h.vel.length() * 4; h.held = null
		else: h.held.node.global_position = h.palm.origin + h.palm.basis * Vector3(0, -.02, -.06); h.held.node.global_basis = h.palm.basis.orthonormalized() * (h.held.b as Basis); return
	if h.grab_id != "":
		if h.grip < .35: h.grab_id = ""
		else:
			if h.grab_id == "stk" and h.trigger > .5: _ship_laser(dt)
			return
	if h.hit("grip"):
		if ship.visible and mode in ["SEAT", "CABIN", "EVA"]: for t in ship.toys: if not t.held and t.node.global_position.distance_to(h.palm.origin) < .2: t.held = true; t.b = h.palm.basis.orthonormalized().inverse() * t.node.global_basis.orthonormalized(); h.held = t; h.buzz(); if t.cat: Sfx.play("meow", -6, randf_range(.9, 1.15)); G.say("야옹", Color(1, .8, .5)); 
		if h.held != null: return
		if mode == "SEAT" and (not (panel.visible or travel.pop.visible) or h.palm.origin.distance_to((ship.throttle_node if h.left else ship.stick_node).global_position) < .3): h.grab_id = "thr" if h.left else "stk"; h.g0 = loc_t; h.g_val = ship.throttle; h.buzz(.5, .05); return
	var ray := h.ray(); var o: Vector3 = ray[0]; var d: Vector3 = ray[1]; var low := d.y < -.12 # 수평보다 위를 가리키면 계기판이 아니라 하늘을 고르는 것이다
	if mode == "FOOT" and loc == "SURF" and forage.hand(h, dt): return
	if mo: # 메뉴가 떠 있는 동안 손에서 레이저가 늘 나온다
		h.laser(2.5, false); if panel.visible or travel.pop.sk: return
	# 함선 버튼: 손끝 또는 레이저
	if ship.visible and mode in ["SEAT", "CABIN"]:
		for b in ship.buttons:
			var p: Vector3 = b.node.global_position; var tip := h.tip.distance_to(p); if tip < maxf(b.r * .75, .026): if b.t <= 0 and not b.get("in", false): b.t = 1.0; b["in"] = true; h.buzz(.7, .05); _button(b.id); return
			elif tip > b.r + .03 and (not b.get("in", false) or player.L.tip.distance_to(p) > .06 and player.R.tip.distance_to(p) > .06): b["in"] = false
			var c := p - o; var t := c.dot(d); if (low or mode != "SEAT") and t > .02 and t < 2.5 and (c - d * t).length() < b.r * .95 + t * .008: h.beam.visible = true; h.beam.scale = Vector3(1, 1, t); h.dot.visible = true; h.dot.global_position = o + d * t; h.over_ui = true; if h.hit("trigger"): b.t = 1.0; h.buzz(); _button(b.id); return
	if h.over_ui: return
	if mode == "SEAT" and ship.visible and ship.dash.feed(h, low): return # 계기판 화면의 단추
	ship.dash.drop(h)
	# 가리켜서 고르기: 행성, 별, 유적 신호, 함선, 문, 좌석, 가게
	if travel.hover(h): return
	if mode == "SEAT":
		if h.hit("trigger"): travel.pick_sky(h)
		if h.trigger > .15: h.beam.visible = true; h.beam.scale = Vector3(1, 1, 3)
	if not h.left and mode in ["FOOT", "EVA"] and h.trigger > .5: _tool(h, o, d, dt)

func _mine_rock(F: Field, r: Dictionary, dt: float, pw: float) -> void:
	r.hp -= dt * pw * 14.0 / (r.r + 6.0); if r.hp <= 0: F.kill(r); Sfx.play("explode", -4); if G.add_cargo(r.ore, r.n): G.say("+%d %s" % [r.n, r.ore], Gen.ORE_COL[r.ore]); G.xp(4); Sfx.play("pickup")

func _ship_laser(dt: float) -> void:
	_lz = 1.0; var pw := 1 + .4 * (G.up("laser") - 1); var e := Vector3(0, .9, -1500)
	if loc == "SPACE":
		for b in fields: var F: Field = fields[b]; if not F.visible: continue
		else:
			var o := F.global_transform.affine_inverse() * Vector3(0, .9, -5); var d := F.global_transform.basis.inverse() * Vector3(0, 0, -1); var h = F.raycast(o, d.normalized(), 2200.0); if h == null: continue
			e = Vector3(0, .9, -5 - h.t); impact.visible = true; impact.position = e; impact.scale = Vector3.ONE * (3 + randf() * 3 + h.t * .006)
			if h.has("rock"): _mine_rock(F, h.rock, dt, pw * 1.6)
			else: h.drone.hp -= dt * pw * 1.1; if h.drone.hp <= 0: Sfx.play("explode"); h.drone.n.queue_free(); F.drones.erase(h.drone); G.d.stats.kills += 1; Missions.event("bounty", {}); G.xp(10); G.say("드론 정지 완료", Color(.6, 1, .7))
	_set_beam(beam, Vector3(-1.5, .2, -1), e, .035); _set_beam(beam2, Vector3(1.5, .2, -1), e, .035)

func _tool(h: Hand, o: Vector3, d: Vector3, dt: float) -> void:
	_lz = .7; h.buzz(.15, .02); var s: Vector3 = h.tool_mesh.global_transform * Vector3(0, .022, -.264) if h.tool_mesh and h.tool_mesh.visible else o + d * .25; var e := o + d * 40.0; var pw := 1 + .4 * (G.up("laser") - 1)
	if loc == "SURF":
		var t := terr(s); var td := (att * d).normalized(); var best = null; var bt := 34.0
		for q in surface.ores: var c: Vector3 = q.pos + Vector3(0, .45, 0) - t; var k := c.dot(td); if k > 0 and k < bt and (c - td * k).length() < .95 + k * .02: bt = k; best = q
		if best == null: for i in 40: var p := t + td * i * .8; if p.y < surface.height(p.x, p.z): bt = i * .8; break
		var tree = forage.aim_tree(t, td, bt, dt) if best == null else null; if tree != null: bt = tree[3]
		e = s + d * bt; impact.visible = bt < 33; impact.position = e; impact.scale = Vector3.ONE * (.12 + randf() * .12)
		if tree != null: forage.chop(tree, e, dt, pw)
		if best != null:
			best.hp -= dt * .55 * pw; best.node.scale = Vector3.ONE * (.35 + .65 * best.hp) * (1 + randf() * .06); if best.hp <= 0: surface.mined[best.key] = 1; best.node.queue_free(); surface.ores.erase(best); Sfx.play("explode", -14, 1.6); if G.add_cargo(best.ore, best.n): Sfx.play("pickup"); G.say("+%d %s" % [best.n, best.ore], (Gen.ORE_COL[best.ore] as Color).lightened(.2)); G.xp(3)
	else:
		for b in fields: var F: Field = fields[b]; if not F.visible: continue
		else:
			var r = F.raycast(F.global_transform.affine_inverse() * s, (F.global_transform.basis.inverse() * d).normalized(), 90.0); if r != null: e = s + d * r.t; impact.visible = true; impact.position = e; impact.scale = Vector3.ONE * .4; if r.has("rock"): _mine_rock(F, r.rock, dt, pw)
	_set_beam(beam, s, e, .008)

# ================= HUD =================
func _spot(p: Vector3, t: String, c: Color, sz: float, f: Callable, tol := .055) -> void: ## 가리켜 누를 수 있는 표시
	var on := false; for q in travel._hov.values(): on = on or q != null and q.label == t
	_mark(p, t + ("\n트리거: 가기" if on else ""), c.lightened(.5) if on else c, sz * (1.25 if on else 1.0)); if _mk > 0: marks[_mk - 1].no_depth_test = on; travel.add(marks[_mk - 1].position, t, f, tol)
func _mark(p: Vector3, t: String, c: Color, sz := 1.0) -> void:
	if _mk >= marks.size(): return
	var l := marks[_mk]; _mk += 1; var h := player.head(); var d := p - h; var k := minf(d.length(), 22.0); l.position = h + d.normalized() * k; l.no_depth_test = false; l.pixel_size = .034 / 48.0 * k * .82 * sz; l.text = t; l.modulate = c; l.visible = true

func _hud(dt: float) -> void:
	_mk = 0; travel.spots.clear(); var h := player.head(); var hb = travel._hov[true].get("body") if travel._hov[true] else null; if travel._hov[false] and travel._hov[false].has("body"): hb = travel._hov[false].body
	if not busy and mode != "LOUNGE":
		if G.opt("labels") > 0:
			var shown := 0; var used: Array[Vector3] = []; var bs := space.bodies.duplicate(); bs.sort_custom(func(a, b): return a.dist < b.dist)
			for b in bs:
				if b == space.hide_body or shown > 9 and b != target and b != hb: continue
				var big: float = b.R / maxf(b.dist, 1); if b != target and b != hb and ((b.parent and not b.parent.is_star() and b.dist > b.parent.R * 250) or big > .7): continue
				var w: Vector3 = space.frame * b.dir; if w.y < 0 and loc == "SURF" and landed: continue
				if b != target and b != hb and used.any(func(q): return q.angle_to(w) < .075): continue
				used.append(w)
				var up := player.cam.global_transform.basis.y * (big * 1.05 + .035); _mark(h + (w + up).normalized() * 100, ("◎ " if b == target else "") + b.name + "\n" + U.dist_str(b.dist - b.R) + ("\n트리거: 고르기" if b == hb else ""), Color(1, 1, .8) if b == hb else Color(1, .8, .35) if b == target else Color(.6, .85, 1, .75), 1.15 if b == hb else 1.0 if b == target else .8); shown += 1
			if not G.d.get("route", {}).is_empty() and mode == "SEAT": var s := G.cat.by_id(G.d.route.id); if s.gal == space.star.gal: _mark(h + space.frame * ((s.pos as Vector3) - (space.star.pos as Vector3)).normalized() * 100, "✦ %s\n%.1f 광년" % [s.name.split(" (")[0], (s.pos as Vector3).distance_to(space.star.pos) * 3.2616], Color(.8, .65, 1))
		if loc == "SPACE": for b in fields: if fields[b].visible and b.dist < 25000: _mark(sysnode.basis * fields[b].position, "소행성 지대\n" + U.dist_str(fields[b].position.length()), Color(.8, .75, .6), .8); for q in fields[b].drones: _mark(fields[b].global_transform * q.n.position, "▼ 드론", Color(1, .3, .2), .8)
		if loc == "SURF":
			if mode == "FOOT": if Vector2(h.x, h.z).length() > 14: _spot(Vector3(0, 3.5, 2), "나래호", Color(.5, 1, .7), .9, travel.go_ship)
			var t := terr(h) if mode == "FOOT" else Vector3(sx, sy, sz); for p in surface.pois: var pd := (p.pos as Vector3).distance_to(t); if pd < (900 if scan_marks <= 0 else 2500) and pd > 20 and not p.done: var pn: String = p.name if pd < 150 or scan_marks > 0 else "미확인 신호"; _spot(att.inverse() * (p.pos + Vector3(0, 8, 0) - Vector3(sx, sy, sz)), "◇ %s  %s" % [pn, U.dist_str(pd)], Color(1, .85, .5), .8, travel.go_place.bind(p.pos, pn))
			if scan_marks > 0: var n := 0; for q in surface.ores: var od := (q.pos as Vector3).distance_to(t); if od < 160 and n < 9: _mark(att.inverse() * (q.pos + Vector3(0, 1.8, 0) - Vector3(sx, sy, sz)), "%s %d" % [q.ore, q.n], (Gen.ORE_COL[q.ore] as Color).lightened(.25), .7); n += 1
		if loc == "SURF" and mode == "FOOT":
			forage.labels(); if scan_marks > 0: var n := 0; for q in surface.items: if n < 10 and forage.ok(q): var gp: Vector3 = forage.gp(q); if gp.distance_to(h) < 60 and gp.distance_to(h) > 3: _mark(gp + Vector3(0, .5, 0), q.k, (Gen.BIO[q.k].c as Color).lightened(.3), .5); n += 1
	if not busy and not panel.visible: # 실내에서 가리켜 갈 수 있는 곳
		if mode == "CABIN": _spot(Vector3(0, 1.52, .55), "조종석", Color(.5, .9, 1), .55, sit, .13); _spot(Vector3(0, 1.35, 5.3), "밖으로", Color(.5, 1, .7), .55, exit_ship, .13)
		elif mode == "LOUNGE" and lounge: for k in lounge.kiosks: _spot(k.pos + Vector3(0, 1.45, .6), k.label, Color(1, .85, .5), .6, show_menu.bind(k.id), .11)
		if mode == "LOUNGE": _spot(Vector3(0, 1.5, 5.2), "출항", Color(.5, 1, .7), .7, undock, .09)
		elif mode == "EVA" and h.length() > 7: _spot(Vector3(0, 3.0, 2), "나래호", Color(.5, 1, .7), .9, travel.ride, .08)
	for i in range(_mk, marks.size()): marks[i].visible = false
	var key := "A" if mode == "SEAT" else "Y"; var s := ""
	if not act.is_empty() and mode != "SEAT" or (not act.is_empty() and not auto and not panel.visible): s = "[%s] %s" % [key, act.label]
	if mode == "FOOT" and loc == "SURF": s = "%s   %.2fg   %d°C%s\n%s" % [near_body.name, near_body.g / 9.81, near_body.temp - 273, "   제트 %d%%" % (jet * 100) if jet < .99 else "", (forage.status() + "\n" if not forage.buff.is_empty() else "") + s]
	elif mode == "EVA": s = "우주 유영   함선 %s   %.1f m/s\n%s" % [U.dist_str(h.length()), player.vel.length(), s]
	var ln := travel.line(); if ln != "" and mode in ["SEAT", "CABIN"]: s = ln + ("\n[B] 멈추기" if mode == "SEAT" else "") 
	player.toast_l.position.y = .66 if panel.visible else .16; player.info_l.text = s if not busy and not mo else ""; _dash_t += dt
	if _dash_t > .16 and ship.visible and mode == "SEAT": _dash_t = 0; ship.dash.ui.queue_redraw(); ship.dash.redraw()

func _sound(_dt: float) -> void:
	var inn := mode in ["SEAT", "CABIN"]; Sfx.loop("engine_loop", (.10 + _thr * .5) if inn else 0.0, .75 + _thr * .7); Sfx.loop("cabin_loop", .16 if inn or mode == "LOUNGE" else 0.0); Sfx.loop("cruise_loop", clampf((log(speed + 1) - 11) * .035, 0, .4) if inn and loc == "SPACE" else 0.0, .8 + clampf(log(speed + 1) * .012, 0, .4)); Sfx.loop("wind_loop", clampf(minf(surface.body.atm, 1.0) * (.22 + surface.wind * .3 + (minf(speed / 900.0, .5) if not landed else 0.0)), 0, .7) * (1.0 if not inn else .35) if loc == "SURF" and surface.active else 0.0, .8 + speed * .0005); Sfx.loop("laser_loop", _lz * .4); Sfx.loop("entry_loop", maxf(_entry_snd, _warp_snd * .5) * .7, 1.0 + _warp_snd * .4); Sfx.loop("rover_loop", .25 + player.vel.length() * .01 if bike and mode == "FOOT" else 0.0, .7 + player.vel.length() * .03); if _jetting > 0 and randf() < .12: Sfx.play("jet", -12)
