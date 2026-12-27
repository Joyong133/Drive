extends Node3D
## 플레이어: 머리와 손, 걷기·달리기·돌기·순간이동, 화면 가림, 발소리, 지도 메뉴와 승강기 단추
const Panel3 = preload("res://scripts/panel.gd"); const Ui = preload("res://scripts/ui.gd")
var W; var w; var S; var sfx; var rig := XROrigin3D.new(); var cam := XRCamera3D.new(); var hand := []; var aim := []; var xr := false
var sim := {l = Vector2.ZERO, r = Vector2.ZERO, b = {}}                       # 헤드셋 없이 시험할 때의 입력
var opt := {smooth = true, speed = 1, turn = 0, vig = true, seat = false, vol = 1., q = 0}
var menu; var lift; var ptr := 1; var beam: MeshInstance3D; var dot: MeshInstance3D; var veil: ShaderMaterial; var veilq := MeshInstance3D.new(); var arc: MultiMeshInstance3D; var ring: MeshInstance3D; var vel := Vector2.ZERO; var fy := 0.; var armed := true; var aiming := false; var goal = null; var gd := {}; var tick_n := 0; var dist := 0.; var vk := 0.; var down := {}; var run := false; var toast: Label3D; var tt := 0.; var lastw := ""; var busy := false; var moved := 0.
func setup(world, walk, stream, sound):
	W = world; w = walk; S = stream; sfx = sound; load_opt(); add_child(rig); rig.add_child(cam); cam.near = .06; cam.far = 12000.; cam.position.y = 1.62; cam.fov = 80.
	for i in 2:
		var a: Array = [hand, aim]
		for j in 2: var c := XRController3D.new(); c.tracker = ["left_hand", "right_hand"][i]; c.pose = ["grip", "aim"][j]; rig.add_child(c); a[j].append(c)
		hand[i].add_child(ctl(i)); hand[i].visible = false
	var A := []; A.resize(Mesh.ARRAY_MAX); var vp := PackedVector3Array(); var vi := PackedInt32Array()
	for j in 49:
		for i in 5: vp.append(Vector3(cos(TAU * j / 48.), sin(TAU * j / 48.), i / 4.))
	for j in 48:
		for i in 4: var b := j * 5 + i; vi.append_array([b, b + 1, b + 5, b + 1, b + 6, b + 5])
	A[Mesh.ARRAY_VERTEX] = vp; A[Mesh.ARRAY_INDEX] = vi; var vm := ArrayMesh.new(); vm.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A); veil = ShaderMaterial.new(); veil.shader = load("res://shaders/veil.gdshader"); veil.render_priority = 100; veilq.mesh = vm; veilq.material_override = veil; veilq.custom_aabb = AABB(Vector3(-9, -9, -9), Vector3(18, 18, 18)); veilq.position.z = -1.; cam.add_child(veilq)
	beam = MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(.004, .004, 1.); beam.mesh = bm; beam.material_override = flat(Color(.55, .8, 1.), 40); beam.visible = false; add_child(beam)
	dot = MeshInstance3D.new(); var dm := SphereMesh.new(); dm.radius = .009; dm.height = .018; dm.radial_segments = 14; dm.rings = 7; dot.mesh = dm; dot.material_override = flat(Color.WHITE, 42); dot.visible = false; add_child(dot)
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; var sp := SphereMesh.new(); sp.radius = .022; sp.height = .044; sp.radial_segments = 8; sp.rings = 4; mm.mesh = sp; mm.instance_count = 26; arc = MultiMeshInstance3D.new(); arc.multimesh = mm; arc.material_override = flat(Color(.45, .85, 1.), 1); arc.visible = false; arc.custom_aabb = AABB(Vector3(-1e4, -1e4, -1e4), Vector3(2e4, 2e4, 2e4)); add_child(arc)
	ring = MeshInstance3D.new(); var tm := TorusMesh.new(); tm.inner_radius = .24; tm.outer_radius = .30; tm.rings = 28; tm.ring_segments = 6; ring.mesh = tm; ring.material_override = arc.material_override; ring.visible = false; add_child(ring)
	var u = Ui.new(); u.setup(w.N, w.I); u.opt = opt; u.acted = act; menu = Panel3.new(); add_child(menu); menu.setup(u, Vector2i(1800, 1120), 1.72)
	var l = Ui.new(); l.fb = u.fb; l.fr = u.fr; l.mode = "lift"; l.acted = act; lift = Panel3.new(); add_child(lift); lift.setup(l, Vector2i(414, 1620), .23)
	toast = Label3D.new(); toast.font = u.fb; toast.font_size = 64; toast.pixel_size = .0011; toast.outline_size = 18; toast.outline_modulate = Color(0, 0, 0, .75); toast.no_depth_test = true; toast.render_priority = 30; toast.outline_render_priority = 29; toast.visible = false; add_child(toast)
func flat(c: Color, pr := 0) -> ShaderMaterial: var m := ShaderMaterial.new(); m.shader = load("res://shaders/ctl.gdshader"); m.set_shader_parameter("col", c); m.set_shader_parameter("lit", 0.); m.render_priority = pr; return m
func ctl(i: int) -> Node3D:                       # 단순한 컨트롤러 모양
	var st := SurfaceTool.new(); var s := -1. if i == 0 else 1.; var M := func(m: PrimitiveMesh, t: Transform3D, c: Color):
		var a := m.get_mesh_arrays(); var n: int = a[0].size(); var cc := PackedColorArray(); cc.resize(n); cc.fill(c); a[Mesh.ARRAY_COLOR] = cc; a[Mesh.ARRAY_TANGENT] = null; var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); st.append_from(am, 0, t)
	var cap := CapsuleMesh.new(); cap.radius = .017; cap.height = .105; cap.radial_segments = 14; cap.rings = 4; M.call(cap, Transform3D(Basis(Vector3.RIGHT, 1.35), Vector3(0, -.006, .032)), Color(.80, .81, .83))
	var hd := SphereMesh.new(); hd.radius = .031; hd.height = .036; hd.radial_segments = 20; hd.rings = 8; M.call(hd, Transform3D(Basis(Vector3.RIGHT, .35), Vector3(-s * .004, .010, -.030)), Color(.14, .14, .15))
	var k := CylinderMesh.new(); k.top_radius = .0085; k.bottom_radius = .006; k.height = .012; k.radial_segments = 14; k.rings = 1; M.call(k, Transform3D(Basis(Vector3.RIGHT, .35), Vector3(-s * .012, .031, -.030)), Color(.07, .07, .08))
	for q in 2: var b := CylinderMesh.new(); b.top_radius = .0048; b.bottom_radius = .0048; b.height = .006; b.radial_segments = 10; b.rings = 1; M.call(b, Transform3D(Basis(Vector3.RIGHT, .35), Vector3(s * (.006 + q * .008), .0285 - q * .001, -.024 - q * .010)), Color(.30, .30, .32))
	var n := MeshInstance3D.new(); n.mesh = st.commit(); var m := flat(Color.WHITE, 41); m.set_shader_parameter("lit", 1.); n.material_override = m; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return n
# ---------------------------------------------------------------- 설정 저장
func load_opt():
	var c := ConfigFile.new()
	if c.load("user://opt.cfg") == OK:
		for k in opt: opt[k] = c.get_value("o", k, opt[k])
func save_opt():
	var c := ConfigFile.new()
	for k in opt: c.set_value("o", k, opt[k])
	c.save("user://opt.cfg")
# ---------------------------------------------------------------- 입력
func stick(i: int) -> Vector2: return hand[i].get_vector2("primary") if xr else sim[["l", "r"][i]]
func pressed(i: int, n: String) -> bool:
	if xr: return hand[i].get_float("trigger") > .6 if n == "trigger" else hand[i].is_button_pressed(n)
	return sim.b.get("%d%s" % [i, n], false)
func edge(i: int, n: String) -> bool: var key := "%d%s" % [i, n]; var p := pressed(i, n); var o: bool = down.get(key, false); down[key] = p; return p and not o
func buzz(i: int, a := .25, t := .02): if xr: hand[i].trigger_haptic_pulse("haptic", 0., a, t, 0.)
func fwd2() -> Vector2:
	var f := -cam.global_basis.z; var v := Vector2(f.x, -f.z)
	if v.length() < .25: var u := cam.global_basis.y * (-1. if f.y > 0. else 1.); v = Vector2(u.x, -u.z)
	return v.normalized()
func turn(a: float): var c := cam.global_position; rig.global_transform = Transform3D(Basis(Vector3.UP, a), c) * Transform3D(Basis.IDENTITY, -c) * rig.global_transform
func shift(d: Vector2): rig.position += Vector3(d.x, 0, -d.y)
func height() -> float: return .46 if opt.seat else 0.
# ---------------------------------------------------------------- 매 프레임
func tick(dt: float):
	tick_n += 1
	for i in 2: hand[i].visible = xr and hand[i].get_has_tracking_data()
	var c := cam.global_position; var h := Vector2(c.x, -c.z); var p0: Vector2 = w.p; var d := h - p0
	if d.length() > .012 and not busy: w.go(d.limit_length(.8))
	var q: Vector2 = w.clear(h); if q.distance_to(w.p) > .32: q = w.p + (q - w.p).limit_length(.32)
	shift(q - h); var s := stick(0); var m := s.length(); var want := Vector2.ZERO
	if edge(0, "primary_click"): run = true
	if m < .2: run = false
	if m > .16 and opt.smooth and not busy:
		var f := fwd2(); var r := Vector2(f.y, -f.x); var sp: float = ([1.3, 1.9, 2.8] if w.mode != w.OUT else [1.7, 2.6, 4.2])[opt.speed]; if run or pressed(0, "grip_click"): sp *= 2.4 if w.mode == w.OUT else 1.7
		want = (f * s.y + r * s.x).limit_length(1.) * sp * clampf((m - .16) / .74, 0., 1.)
		if menu.on: moved += dt; if moved > .5: menu.hide_it()
	else: moved = 0.
	vel = vel.move_toward(want, dt * 16.)
	if vel.length() > .01: shift(w.go(vel * dt))
	S.spd = vel.length(); var t: Vector2 = stick(1); turning(t, dt); teleport(t); var fo: float = w.foot
	fy = fo if absf(fo - fy) > 1.2 or w.mode == w.CAB else lerpf(fy, fo, 1. - exp(-dt * 13.)); rig.position.y = fy + height()
	steps(p0, dt); pointer(); signs(dt); var g := 0.
	if opt.vig: g = clampf((S.spd - 1.2) / 6., 0., .72) + (.5 if opt.turn == 1 and absf(t.x) > .3 else 0.)
	vk = move_toward(vk, clampf(g, 0., 1.), dt * 3.); veil.set_shader_parameter("k", vk); var fd = veil.get_shader_parameter("fade"); veilq.visible = vk > .001 or (fd != null and fd > 0.)          # 안 쓸 때는 아예 그리지 않는다
func turning(t: Vector2, dt: float):
	if aiming: return
	if opt.turn == 1:
		if absf(t.x) > .25: turn(-signf(t.x) * (absf(t.x) - .25) / .75 * 1.9 * dt)
	else:
		if armed and absf(t.x) > .62: armed = false; turn(-signf(t.x) * PI / 6.); buzz(1, .12)
		elif absf(t.x) < .32: armed = true
func teleport(t: Vector2):
	var i := 1; var a := t
	if not opt.smooth and stick(0).y > .5: i = 0; a = stick(0)
	if a.y > .68 and absf(a.x) < .6 and not busy and (w.mode != w.CAB or w.cabdoor.call(w.b, w.cab.e, w.k)): aiming = true; ptr = i
	if not aiming: return
	if (stick(ptr)).length() < .35:
		aiming = false; arc.visible = false; ring.visible = false
		if goal != null: jump(goal[0], goal[1], null)
		goal = null; return
	if tick_n % 3 == 0 or goal == null: aimarc()
func aimarc():
	var o: Vector3 = aim[ptr].global_position if xr else cam.global_position + Vector3(0, -.3, 0); var v: Vector3 = (-aim[ptr].global_basis.z if xr else -cam.global_basis.z) * 8.2; var P := [o]; var hit := false; var y := Vector3.ZERO
	for j in 40:
		y = o + v * (j + 1) * .05 + Vector3(0, -4.9, 0) * pow((j + 1) * .05, 2.); var z: float = w.ground(Vector2(y.x, -y.z), w.foot) if w.mode == w.OUT else w.foot
		P.append(y)
		if z > 0. and y.y <= z: hit = true; break
	goal = null
	if hit or w.mode != w.OUT:
		var r: Array = w.probe(Vector2(y.x, -y.z))
		if r[0].distance_to(w.p) > .3: goal = r
	var n := arc.multimesh.instance_count; arc.visible = true
	for j in n: var f := float(j) / n * (P.size() - 1); var k := int(f); arc.multimesh.set_instance_transform(j, Transform3D(Basis.IDENTITY, P[k].lerp(P[mini(k + 1, P.size() - 1)], f - k)))
	ring.visible = goal != null
	if goal: ring.position = Vector3(goal[0].x, goal[1] + .03, -goal[0].y); ring.scale = Vector3(1, .25, 1)
func steps(p0: Vector2, _dt: float):
	if w.mode == w.CAB or busy: return
	dist += w.p.distance_to(p0); var L := .74 if S.spd < 3.2 else 1.15
	if dist > L:
		dist = 0.
		if S.spd > .3: sfx.step("in" if w.mode == w.IN else "grass" if w.soft(w.p) and not w.low else "hard", -15. if S.spd < 3.2 else -11.)
# ---------------------------------------------------------------- 자리 옮기기(깜빡임 뒤에)
func fade(v: float, t := .12): var a: float = veil.get_shader_parameter("fade") if veil.get_shader_parameter("fade") != null else 0.; var tw := create_tween(); tw.tween_method(func(x): veil.set_shader_parameter("fade", x), a, v, t); await tw.finished
func jump(q: Vector2, z: float, yaw, far := false):
	busy = true; sfx.flat("tele"); await fade(1., .10); put(q, z, yaw)
	if far:
		await get_tree().process_frame; S.settle(cam.global_position); await get_tree().process_frame
	busy = false; fade(0., .16)
func put(q: Vector2, z: float, yaw = null):       # yaw: 바라볼 방위(북쪽 0, 시계 방향, 도)
	w.place(q, z); fy = w.foot; rig.position.y = fy + height()
	if yaw != null:
		var f := fwd2(); turn(atan2(f.x, f.y) - deg_to_rad(yaw))
	var c := cam.global_position; shift(q - Vector2(c.x, -c.z)); vel = Vector2.ZERO
# ---------------------------------------------------------------- 메뉴와 승강기 단추
func pointer():
	var e0 := edge(0, "ax_button"); var e1 := edge(1, "ax_button"); var e2 := edge(0, "menu_button")
	if e0 or e1 or e2:
		if menu.on: menu.hide_it()
		else: open_menu()
	var L = null
	if menu.on: L = menu
	elif lift.on: L = lift
	if w.mode == w.CAB:
		var c = S.cabs.get("%s:%d" % [w.b, w.cab.e])
		if c != null and not lift.on: lift.ui.cabs = c; lift.ui.k = w.k; lift.show_at(cabpanel())
		if c != null and lift.on:
			lift.global_transform = cabpanel(); var key := "%d%s%d" % [w.k, c.st, c.to]
			if key != gd.get("lk", ""): gd.lk = key; lift.ui.k = w.k; lift.ui.redo()
	elif lift.on: lift.hide_it()
	beam.visible = L != null and not aiming; dot.visible = false
	if L == null: return
	for i in 2:
		if pressed(i, "trigger") and ptr != i: ptr = i; down["%dtrigger" % i] = true
	var o: Vector3 = aim[ptr].global_position if xr else sim.get("o", cam.global_position); var v: Vector3 = -aim[ptr].global_basis.z if xr else sim.get("v", -cam.global_basis.z); var r = L.hit(o, v); var ln: float = r[1] if r != null else 2.5
	if L.ui.point(r[0] if r != null else null): buzz(ptr, .1, .01); sfx.flat("tick", -16.)
	dot.visible = r != null and not aiming; dot.position = o + v * ln
	beam.global_transform = Transform3D(Basis.looking_at(v, Vector3.UP if absf(v.y) < .98 else Vector3.RIGHT).scaled_local(Vector3(1, 1, ln)), o + v * ln * .5)
	if edge(ptr, "trigger") and L.ui.click(): buzz(ptr, .4, .03); sfx.flat("btn", -10.)
func cabpanel() -> Transform3D:                   # 칸 안 앞기둥의 조작반
	var c = w.I.cab["%s:%d" % [w.b, w.cab.e]]; var o: Vector3 = c.n.position + c.Y * .0625 - c.X * .6125 + Vector3(0, 1.28, 0); return Transform3D(Basis.looking_at(-c.Y, Vector3.UP), o)
func open_menu():
	var f := fwd2(); var o := cam.global_position + Vector3(f.x, -.10, -f.y) * 1.22; var u = menu.ui; u.pos = w.p; u.yaw = -atan2(f.x, f.y); u.b = w.b if w.mode != w.OUT else ""; u.k = w.k; moved = 0.; menu.show_at(Transform3D(Basis.looking_at(Vector3(f.x, -.06, -f.y)), o)); sfx.flat("btn", -12.)
func act(n: String, v):
	match n:
		"go": var p = menu.ui.byid[v]; menu.hide_it(); jump(Vector2(p.x, p.y), p.z, p.yaw, true)
		"spot":
			menu.hide_it()
			if v is String:
				var s = w.N.spots[v]; var z: float = s[3] if s.size() > 3 else w.ground(Vector2(s[0], s[1]), 60.); jump(Vector2(s[0], s[1]), z, s[2], true)
			else: act("go", str(int(v)))
		"out": act("go", menu.ui.b)
		"floor": var c = S.cabs["%s:%d" % [w.b, w.cab.e]]; S.press(c, v)
		"door": S.hold(S.cabs["%s:%d" % [w.b, w.cab.e]], v)
		"bell": S.play("ding", S.ev3(S.cabs["%s:%d" % [w.b, w.cab.e]]), 0.)
		"opt": opt[v[0]] = v[1]; save_opt(); sfx.vol = opt.vol; menu.ui.redo()
func signs(dt: float):                            # 건물에 들어서거나 층이 바뀌면 이름을 잠깐 띄움
	var key := "%s:%d" % [w.b, w.k] if w.mode != w.OUT else ""
	if key != lastw:
		if key != "" and w.mode != w.CAB:
			var p = menu.ui.byid.get(w.b); var nm: String = p.name if p != null else ""; toast.text = ("%s  %s" % [nm, menu.ui.fname(w.k)]) if nm != "" else menu.ui.fname(w.k); tt = 2.6
		lastw = key
	tt -= dt; toast.visible = tt > 0.
	if tt > 0.:
		var f := fwd2(); var o := cam.global_position + Vector3(f.x * 1.5, -.34, -f.y * 1.5); toast.global_position = toast.global_position.lerp(o, 1. - exp(-dt * 6.)) if tt < 2.5 else o; toast.look_at(toast.global_position * 2. - cam.global_position, Vector3.UP); toast.modulate.a = clampf(tt * 2., 0., 1.); toast.outline_modulate.a = .75 * toast.modulate.a
