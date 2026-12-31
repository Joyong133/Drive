class_name Player extends XROrigin3D
## The lamplighter. Works the same in VR (controllers) and flat (mouse/keyboard or the test bot):
## both only move two hands; everything after that - blade sweeps, parries, ward - is shared.
var cam: XRCamera3D; var flat_cam: Camera3D; var ctl := {}; var aim := {}; var rh: Node3D; var lh: Node3D; var sword: MeshInstance3D; var lantern: Node3D; var lglow: MeshInstance3D; var ward: MeshInstance3D; var wmat: ShaderMaterial; var tun: ShaderMaterial; var tunm: MeshInstance3D; var beam: MeshInstance3D; var dotm: MeshInstance3D
var pos := Vector3.ZERO; var yaw := 0.0; var pitch := 0.0; var eye := 1.65; var vel := Vector3.ZERO; var dash_t := 0.0; var dash_v := Vector3.ZERO; var dash_cd := 0.0; var inv := 0.0; var chill := 0.0; var turned := false; var last_step := 0.0; var fade := 1.0; var hurt_v := 0.0; var vig := 0.0; var frozen := true; var ledge := 0.0
var blade_len := .87; var b0 := Vector3.ZERO; var b1 := Vector3.ZERO; var p0 := Vector3.ZERO; var p1 := Vector3.ZERO; var l1 := Vector3.ZERO; var speed := 0.0; var hitcd := {}; var tr := []; var trm: ImmediateMesh; var trn: MeshInstance3D; var trmat: ShaderMaterial; var smats: Array = []; var swing_snd := 0.0; var chg := 0.0; var chg_ready := false; var art_cd := 0.0; var tipv := Vector3.ZERO; var hitn := 0; var echo := []
var sw_t := -1.0; var sw_k := "h"; var sw_n := 0; var sw_q := false; var sw_art := false; var ward_t := -1.0; var ward_brk := 0.0; var guard_cd := 0.0; var trig_t := -1.0; var shot_cd := 0.0; var drink := -1.0; var pend := Vector2.ZERO; var pendv := Vector2.ZERO; var lpos := Vector3.ZERO
var hud: Node3D; var hbar: MeshInstance3D; var hmat: ShaderMaterial; var hl := {}; var toastq := []; var toast_t := 0.0; var hudy := 0.0; var hudp := 0.0; var hp_lag := 1.0; var goal: Label3D; var goal_t := 0.0; var btn := {}; var ctrl := {"move": Vector2.ZERO, "swing": false, "ward": false, "dash": false, "shoot": false, "flask": false, "use": false, "charge": false, "menu": false, "guide": false}; var bot: Node; var panel; var guide_t := 0.0; var wisp: MeshInstance3D; var wispt := 0.0
const KEYS := {   # flat-mode swings: [time, hand position, blade direction, forearm hint] in camera space
	"h": [[0.0, Vector3(.42, -.12, -.36), Vector3(.92, .30, -.2), Vector3(.2, -.5, 1)], [.5, Vector3(.12, -.20, -.74), Vector3(-.05, .06, -1), Vector3(.4, -1, .1)], [1.0, Vector3(-.36, -.30, -.46), Vector3(-.95, -.12, -.25), Vector3(.7, -.6, .5)]],
	"g": [[0.0, Vector3(-.34, -.14, -.40), Vector3(-.92, .30, -.2), Vector3(.8, -.5, .6)], [.5, Vector3(.0, -.22, -.74), Vector3(.05, .02, -1), Vector3(.4, -1, .1)], [1.0, Vector3(.44, -.30, -.42), Vector3(.95, -.15, -.25), Vector3(.2, -.6, 1)]],
	"v": [[0.0, Vector3(.20, .18, -.34), Vector3(.05, .92, .35), Vector3(.5, -.4, .8)], [.5, Vector3(.10, -.08, -.74), Vector3(0, .12, -1), Vector3(1, -.2, .1)], [1.0, Vector3(.02, -.46, -.50), Vector3(-.10, -.75, -.65), Vector3(.9, .1, .6)]],
	"t": [[0.0, Vector3(.24, -.22, -.18), Vector3(-.02, .05, -1), Vector3(.4, -.5, 1)], [.45, Vector3(.06, -.12, -.95), Vector3(0, .02, -1), Vector3(.5, -.6, .2)], [1.0, Vector3(.20, -.25, -.45), Vector3(0, .2, -1), Vector3(.4, -.6, .6)]],
	"u": [[0.0, Vector3(.16, -.50, -.36), Vector3(.2, -.85, -.4), Vector3(.6, .1, .8)], [.5, Vector3(.10, -.18, -.74), Vector3(0, -.05, -1), Vector3(1, -.3, .1)], [1.0, Vector3(.10, .18, -.44), Vector3(-.10, .9, -.2), Vector3(.6, -.4, .8)]]}
func _ready() -> void:
	Game.player = self; process_priority = -5; FxW.fonts()
	cam = XRCamera3D.new(); cam.near = .05; cam.far = 420; add_child(cam)
	if not Game.xr: flat_cam = Camera3D.new(); flat_cam.near = .05; flat_cam.far = 420; flat_cam.fov = 76; add_child(flat_cam); flat_cam.current = true
	for s in ["left", "right"]:
		var c := XRController3D.new(); c.tracker = s + "_hand"; c.pose = "grip"; add_child(c); ctl[s] = c; var a := XRController3D.new(); a.tracker = s + "_hand"; a.pose = "aim"; add_child(a); aim[s] = a
	rh = Node3D.new(); add_child(rh); lh = Node3D.new(); add_child(lh); equip()
	for h in [rh, lh]: var g := MeshInstance3D.new(); g.mesh = _raw("gauntlet"); g.material_override = Mats.gear("gauntlet"); g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; h.add_child(g); if h == lh: g.scale.x = -1
	for h in [rh, lh]:   # a sleeve closes the cuff; long enough in flat mode to leave the screen
		var sl := MeshInstance3D.new(); var cy := CylinderMesh.new(); var ln := .10 if Game.xr else .50; cy.top_radius = .040; cy.bottom_radius = .062; cy.height = ln; cy.radial_segments = 14; cy.rings = 1; sl.mesh = cy; var cm := StandardMaterial3D.new(); cm.albedo_texture = Mats.env_tex("velour_velvet", "d"); cm.normal_enabled = true; cm.normal_texture = Mats.env_tex("velour_velvet", "n"); cm.albedo_color = Color(.55, .16, .12); cm.uv1_scale = Vector3(3, 6, 1); cm.roughness = .95; sl.material_override = cm; sl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; sl.transform = Transform3D(Basis(Vector3.RIGHT, -PI * .5), Vector3(.062 * (1 if h == rh else -1) * 0.0, 0, .20 + ln * .5)); h.add_child(sl)
	lantern = Node3D.new(); add_child(lantern); lantern.top_level = true; var lm := MeshInstance3D.new(); lm.mesh = _raw("handlantern"); lm.material_override = Mats.gear("handlantern"); lm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; lantern.add_child(lm); lglow = Fx.halo(Vector3(0, -.19, 0), .75, Color(1, .6, .25), .55); lantern.add_child(lglow)
	ward = MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(1.05, 1.05); ward.mesh = q; wmat = ShaderMaterial.new(); wmat.shader = load("res://shaders/veil.gdshader"); wmat.set_shader_parameter("kind", 1); wmat.set_shader_parameter("pulse", 0.0); wmat.set_shader_parameter("col", Color(1, .68, .28)); ward.material_override = wmat; ward.top_level = true; ward.visible = false; add_child(ward)
	tunm = MeshInstance3D.new(); var sm := SphereMesh.new(); sm.radius = .5; sm.height = 1.0; sm.radial_segments = 24; sm.rings = 12; tunm.mesh = sm; tun = ShaderMaterial.new(); tun.shader = load("res://shaders/tunnel.gdshader"); tun.render_priority = 100; tunm.material_override = tun; tunm.custom_aabb = AABB(Vector3.ONE * -3, Vector3.ONE * 6); eyes().add_child(tunm)
	trm = ImmediateMesh.new(); trn = MeshInstance3D.new(); trn.mesh = trm; trn.top_level = true; trmat = ShaderMaterial.new(); trmat.shader = load("res://shaders/trail.gdshader"); trn.material_override = trmat; add_child(trn)
	beam = MeshInstance3D.new(); var bx := BoxMesh.new(); bx.size = Vector3(.003, .003, 1); beam.mesh = bx; var bm := StandardMaterial3D.new(); bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; bm.albedo_color = Color(1, .8, .5, .5); bm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; beam.material_override = bm; beam.top_level = true; beam.visible = false; add_child(beam); dotm = Fx.halo(Vector3.ZERO, .06, Color(1, .85, .6)); dotm.top_level = true; dotm.visible = false; add_child(dotm)
	wisp = Fx.halo(Vector3.ZERO, .26, Color(.75, .42, .14)); wisp.add_child(Fx.halo(Vector3.ZERO, .10, Color(1, .8, .5))); wisp.top_level = true; add_child(wisp); _hud(); Game.stats.connect(_stats); _stats()
func _raw(n: String) -> Mesh: var s: Node = (load("res://assets/gear/%s.glb" % n) as PackedScene).instantiate(); var m: Mesh = (s if s is MeshInstance3D else s.find_children("*", "MeshInstance3D", true, false)[0]).mesh; s.free(); return m
func eyes() -> Node3D: return flat_cam if flat_cam else cam
func equip() -> void:
	if sword: sword.queue_free()
	sword = Mats.sword(int(Save.d.sword)); rh.add_child(sword); smats.clear(); blade_len = sword.get_aabb().end.y
	for k in sword.mesh.get_surface_count(): var m = sword.get_surface_override_material(k); if m is ShaderMaterial and (m as ShaderMaterial).shader.resource_path.contains("blade"): smats.append(m)
func head() -> Vector3: return eyes().global_position
func look() -> Vector3: return -eyes().global_basis.z
func flat_dir() -> Vector3: var f := look(); f.y = 0; return f.normalized()
func blade_mid() -> Vector3: return (b0 + b1) * .5
## ---------------------------------------------------------------- placement
func place(p: Vector3, y: float) -> void:
	pos = p; yaw = y + PI; pitch = 0.0; vel = Vector3.ZERO; dash_t = 0.0; ledge = p.y; dash_cd = 0; chill = 0
	if Game.xr: var fy := cam.global_rotation.y - rotation.y; rotation.y = yaw - fy; global_position = p; var o := cam.global_position - p; global_position = Vector3(p.x - o.x, p.y, p.z - o.z)
	else: global_position = p; _flat_cam()
	tr.clear(); hudy = eyes().global_rotation.y
func _flat_cam() -> void: flat_cam.global_position = pos + Vector3.UP * eye; flat_cam.global_rotation = Vector3(pitch, yaw, 0)
func lunge(d: Vector3, dist: float, t: float) -> void: dash_v = d * dist / t; dash_t = t; inv = maxf(inv, t + .15)
## ---------------------------------------------------------------- input
func _side(s: String) -> String: return ({"left": "right", "right": "left"}[s] if Save.opt("left") else s)
func _xr_input() -> void:
	var L: XRController3D = ctl[_side("left")]; var R: XRController3D = ctl[_side("right")]; ctrl.move = L.get_vector2("primary"); var tx := R.get_vector2("primary").x; ctrl.turn = tx; ctrl.charge = R.get_float("trigger") > .55; ctrl.ward = L.get_float("trigger") > .5; ctrl.dash = _edge("a", R.is_button_pressed("ax_button")); ctrl.guide = _edge("b", R.is_button_pressed("by_button")); ctrl.flask = _edge("y", L.is_button_pressed("by_button")); ctrl.menu = _edge("x", L.is_button_pressed("ax_button")) or _edge("m", L.is_button_pressed("menu_button") or R.is_button_pressed("menu_button")); ctrl.use = _edge("t", ctrl.charge)
func _edge(k: String, v: bool) -> bool: var o: bool = btn.get(k, false); btn[k] = v; return v and not o
func _flat_input() -> void:
	if bot: return
	var m := Vector2(float(Input.is_key_pressed(KEY_D)) - float(Input.is_key_pressed(KEY_A)), float(Input.is_key_pressed(KEY_W)) - float(Input.is_key_pressed(KEY_S))); ctrl.move = m.limit_length(); ctrl.charge = Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT); ctrl.ward = Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT); ctrl.dash = _edge("a", Input.is_key_pressed(KEY_SPACE) or Input.is_key_pressed(KEY_SHIFT)); ctrl.shoot = _edge("q", Input.is_key_pressed(KEY_Q)); ctrl.flask = _edge("y", Input.is_key_pressed(KEY_R)); ctrl.use = _edge("e", Input.is_key_pressed(KEY_E)); ctrl.menu = _edge("x", Input.is_key_pressed(KEY_ESCAPE)); ctrl.guide = _edge("b", Input.is_key_pressed(KEY_TAB))
func _unhandled_input(e: InputEvent) -> void:
	if Game.xr or bot or panel: return
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED: yaw -= e.relative.x * .0026; pitch = clampf(pitch - e.relative.y * .0026, -1.4, 1.4)
	elif e is InputEventMouseButton and e.pressed and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED: Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
func rumble(a: float, t: float, right := true) -> void:
	if Game.xr and Save.opt("hap"): (ctl[_side("right" if right else "left")] as XRController3D).trigger_haptic_pulse("haptic", 0.0, clampf(a, 0, 1), t, 0.0)
## ---------------------------------------------------------------- frame
func _process(dt: float) -> void:
	dt = minf(dt, .05)
	if Game.xr: _xr_input()
	else: _flat_input()
	if panel or frozen: ctrl.move = Vector2.ZERO; ctrl.charge = ctrl.charge and panel != null
	_locomotion(dt); _hands(dt); _blade(dt); _left(dt); _feedback(dt); _hud_tick(dt); _wisp(dt)
	RenderingServer.global_shader_parameter_set("g_hand", Vector4(lpos.x, lpos.y, lpos.z, 7.5)); RenderingServer.global_shader_parameter_set("g_feet", Vector4(pos.x, pos.y, pos.z, 0))
	if ctrl.menu and not frozen: Game.main.toggle_menu()
func _locomotion(dt: float) -> void:
	dash_cd -= dt; inv -= dt; chill -= dt; var bk: FloorBake = Game.stage.bk if Game.stage else null
	if bk == null: return
	var sp := 3.3 * (1.12 if Save.has_charm("step") else 1.0) * (.55 if chill > 0 else 1.0) * (.6 if ctrl.ward else 1.0) * (.5 if drink > 0 else 1.0); var mv: Vector2 = ctrl.move
	if mv.length() < .15: mv = Vector2.ZERO
	var by := yaw
	if Game.xr: by = (ctl[_side("left")] as Node3D).global_rotation.y if Save.opt("hand_dir") else cam.global_rotation.y
	var w := Vector3(mv.x, 0, -mv.y).rotated(Vector3.UP, by) * sp; vel = vel.lerp(w, 1.0 - exp(-dt * 14.0)); var d := vel * dt
	if ctrl.dash and dash_cd <= 0 and not frozen and not panel: var dd := w.normalized() if w.length() > .3 else -flat_dir(); dash_v = dd * 14.0; dash_t = .24; inv = maxf(inv, .34); dash_cd = .85 * (.7 if Save.has_charm("step") else 1.0); Sfx.ui("dash", -6); rumble(.3, .1); rumble(.3, .1, false)
	if dash_t > 0: dash_t -= dt; d += dash_v * dt * clampf(dash_t / .12, .3, 1.0)
	var o := pos
	if Game.xr:
		var tx: float = ctrl.get("turn", 0.0)
		if int(Save.opt("turn")) == 1:
			if absf(tx) > .25: _turn(-tx * 2.2 * dt)
		elif absf(tx) < .4: turned = false
		elif not turned and absf(tx) > .7: turned = true; _turn(-signf(tx) * deg_to_rad([30, 0, 45][int(Save.opt("turn"))]))
		var c := cam.global_position; var want := Vector3(c.x, pos.y, c.z) + d; var res := bk.push(want, .26, o); res = _bump(res); global_position += Vector3(res.x - c.x, 0, res.z - c.z); pos = Vector3(res.x, pos.y, res.z)
	else: pos = _bump(bk.push(pos + d, .26, o))
	pos.y = lerpf(pos.y, bk.ground(pos.x, pos.z), 1.0 - exp(-dt * 11.0))
	if Game.xr: global_position.y = pos.y + float(Save.opt("height"))
	else: global_position = pos; _flat_cam()
	last_step += Vector2(pos.x - o.x, pos.z - o.z).length()
	if last_step > 1.55: last_step = 0.0; if dash_t <= 0: Sfx.pick("step_" + Game.stage.step_kind(pos), 2, pos + Vector3.UP * .1, -13)
	var mvn := clampf(vel.length() / 3.0, 0, 1) if dash_t <= 0 else 1.0; vig = lerpf(vig, mvn if Save.opt("vig") and Game.xr else 0.0, 1.0 - exp(-dt * 8.0))
func _bump(p: Vector3) -> Vector3:
	if dash_t > 0: return p
	for m: Monster in Game.stage.mons: if m.alive() and m.state != Monster.SPAWN: var e := p - m.position; e.y = 0; var r := float(m.d.radius) * m.sc + .16; if e.length() < r and e.length() > .01: p += e.normalized() * (r - e.length())
	return p
func _turn(a: float) -> void: var c := cam.global_position; global_rotate(Vector3.UP, a); var n := cam.global_position; global_position += Vector3(c.x - n.x, 0, c.z - n.z); hudy += a
## ---------------------------------------------------------------- hands
func _tf(p: Vector3, up: Vector3, fore: Vector3) -> Transform3D: var y := up.normalized(); var z := (fore - y * fore.dot(y)).normalized(); return Transform3D(Basis(y.cross(z), y, z), p)
func _key(k: String, u: float) -> Transform3D:
	var K: Array = KEYS[k]; var i := 0
	while i < K.size() - 2 and u > K[i + 1][0]: i += 1
	var a: Array = K[i]; var b: Array = K[i + 1]; var s := clampf((u - a[0]) / (b[0] - a[0]), 0, 1); return _tf(a[1], a[2], a[3]).interpolate_with(_tf(b[1], b[2], b[3]), s)
func _hands(dt: float) -> void:
	if Game.xr:
		var tl := deg_to_rad(float(Save.opt("tilt"))); var R: Node3D = ctl[_side("right")]; var L: Node3D = ctl[_side("left")]; rh.global_transform = R.global_transform * Transform3D(Basis(Vector3.RIGHT, -PI * .5 + tl), Vector3.ZERO); lh.global_transform = L.global_transform * Transform3D(Basis(Vector3.RIGHT, -PI * .5 + .35), Vector3.ZERO); return
	var C := flat_cam.global_transform; var bob := sin(last_step / 1.55 * PI) * .012 * clampf(vel.length() / 3.0, 0, 1); var rest := _tf(Vector3(.27, -.30 + bob, -.56), Vector3(-.30, .80, -.55), Vector3(.10, -1, .25)); var want := rest
	if sw_t >= 0:
		sw_t += dt / (.36 if not sw_art else .30) * (.6 if chill > 0 else 1.0)
		if sw_t >= 1.25:
			sw_t = -1.0; sw_art = false
			if sw_q: sw_q = false; _flat_swing()
		else: want = _key(sw_k, clampf(sw_t, 0, 1))
	elif chg > .12: want = _tf(Vector3(.40, .02 + randf() * .004 * chg, -.34), Vector3(.35, .9, .15), Vector3(.2, -.5, 1))
	var cur := C.affine_inverse() * rh.global_transform; rh.global_transform = C * (want if sw_t > .05 else cur.interpolate_with(want, 1.0 - exp(-dt * (34.0 if sw_t >= 0 else 13.0))))
	var lw := _tf(Vector3(-.33, -.13 - bob, -.62), Vector3(.25, .45, -.85), Vector3(-.12, -1, .1))
	if ctrl.ward and ward_brk <= 0 and not panel: lw = _tf(Vector3(-.12, -.04, -.62), Vector3(.35, .45, -.8), Vector3(-.3, -1, .1))
	if drink > 0: lw = _tf(Vector3(-.06, -.12, -.30), Vector3(.5, .7, .3), Vector3(-.5, -.9, .5))
	lh.global_transform = C * (C.affine_inverse() * lh.global_transform).interpolate_with(lw, 1.0 - exp(-dt * 16.0))
	if frozen or panel: chg = 0.0; return
	if ctrl.swing: ctrl.swing = false; _flat_swing()
func _flat_swing() -> void:
	if sw_t >= 0: sw_q = sw_t > .35; return
	sw_k = ["h", "g", "v", "g", "h", "t"][sw_n % 6]; sw_n += 1; sw_t = 0.0; Sfx.pick("swing", 3, blade_mid(), -8)
## ---------------------------------------------------------------- blade
func _blade(dt: float) -> void:
	var g := rh.global_transform; p0 = b0; p1 = b1; b0 = g * Vector3(0, .09, 0); b1 = g * Vector3(0, blade_len * (1.0 if Game.xr else 1.28), 0); var loc := global_transform.affine_inverse() * b1; var lv := (loc - l1) / maxf(dt, .001); l1 = loc; tipv = tipv.lerp(global_basis * lv, .5); speed = lerpf(speed, lv.length(), .6); art_cd -= dt; swing_snd -= dt
	if p1 == Vector3.ZERO: p0 = b0; p1 = b1
	for k in hitcd.keys(): hitcd[k] -= dt; if hitcd[k] <= 0: hitcd.erase(k)
	if Game.xr and speed > 5.5 and swing_snd <= 0: swing_snd = .32; Sfx.pick("swing", 3, b1, -8, clampf(speed / 9.0, .85, 1.25))
	_charge(dt); _trail(dt)
	if frozen or panel or Game.stage == null: return
	var act := speed > 1.5 if Game.xr else (sw_t >= 0.04 and sw_t < 1.0)
	if act: _sweep(dt)
	for e in echo: e[0] -= dt; if e[0] <= 0 and is_instance_valid(e[1]) and e[1].alive(): e[1].damage(e[2], e[3], false, false, 1, .5); Game.stage.fx.flash(e[3], .8, Color(1, .9, .6))
	echo = echo.filter(func(e): return e[0] > 0)
func _charge(dt: float) -> void:
	var on: bool = ctrl.charge and not frozen and not panel and art_cd <= 0; var had := chg
	if not Game.xr and not bot:   # a click swings, holding charges
		if on: chg += dt
		elif had > 0:
			if had < .22: ctrl.swing = true; chg = 0.0
	else: chg = chg + dt if on else maxf(0.0, chg - dt * 4.0)
	var need := .55; var ready := chg >= need and _any_art()
	if ready and not chg_ready: Sfx.ui("ready", -7); rumble(.5, .08)
	if on and chg > .1 and not ready: rumble(.10, .03)
	chg_ready = ready; var v := clampf((chg - .1) / (need - .1), 0, 1) if _any_art() else 0.0
	for m: ShaderMaterial in smats: m.set_shader_parameter("charge", v)
	if ready and Game.xr and speed > 3.4: _release(_dir_kind())
	elif not Game.xr and not on and had >= need and not bot: _release(["h", "v", "t", "u"][sw_n % 4]); chg = 0.0
func _any_art() -> bool: return Game.art_ok("h") and Game.ep >= 30 * _cost()
func _cost() -> float: return .7 if Game.perk() == "ink" else 1.0
func _dir_kind() -> String:
	var v := eyes().global_basis.inverse() * tipv; var bd := (b1 - b0).normalized(); var hv := v.normalized()
	if tipv.normalized().dot(bd) > .72: return "t"
	if absf(hv.x) > absf(hv.y): return "h"
	return "v" if hv.y < 0 else "u"
func _release(k: String) -> void:
	if not Game.art_ok(k): k = "h"
	var c := float(Db.ARTS[k][2]) * _cost()
	if not Game.art_ok(k) or Game.ep < c or art_cd > 0: return
	Game.gain_ep(-c); art_cd = .7; chg = 0.0; chg_ready = false; rumble(.9, .22); Game.run.arts = int(Game.run.get("arts", 0)) + 1; Game.stage.shots.art(k, blade_mid(), look()); toast(Db.ARTS[k][0], "", Db.ARTS[k][4], .7)
	if not Game.xr: sw_k = k; sw_t = 0.0; sw_art = true; sw_n += 1
	if int(Save.d.sword) == 12: Game.stage.shots.fire(blade_mid(), look(), "star", Game.attack(), null, 0.0, true)
func _sweep(dt: float) -> void:
	var st = Game.stage; var trav := maxf(p1.distance_to(b1), p0.distance_to(b0)); var n := clampi(int(trav / .11) + 1, 1, 7)
	for m: Monster in st.mons:
		if not m.alive() or m.state == Monster.SPAWN or hitcd.has(m): continue
		var rr := float(m.d.height) * m.sc * .6 + 1.5; if m.mid().distance_to(b1) > rr + 1.0: continue
		var bd := 9.0; var bp := Vector3.ZERO; var wk := false; var hs := m.hits()
		for i in n:
			var s := (i + 1.0) / n; var a := p0.lerp(b0, s); var b := p1.lerp(b1, s)
			for h in hs:
				var c := Geometry3D.get_closest_points_between_segments(a, b, h[0], h[1]); var d: float = c[0].distance_to(c[1]) - h[2] - .025
				if d < 0 and (d - (.5 if h[3] else 0.0)) < bd: bd = d - (.5 if h[3] else 0.0); bp = c[1] + (c[0] - c[1]).limit_length(h[2]); wk = h[3]
		if bd < 0: _hit(m, bp, wk)
	for i in range(1, n + 1): var s := float(i) / n; if st.touch(p1.lerp(b1, s), .22, Game.attack(), false) or st.touch(p0.lerp(b0, s).lerp(p1.lerp(b1, s), .55), .22, Game.attack(), false): rumble(.4, .06)
func _hit(m: Monster, p: Vector3, wk: bool) -> void:
	hitcd[m] = .24 if Game.xr else .30; var sf := clampf(remap(speed, 1.5, 8.0, .5, 1.4), .5, 1.45) if Game.xr else 1.0; var cr := randf() < Game.crit(); Game.combo += 1; Game.combo_t = 2.6; hitn += 1; var pk := Game.perk(); var a := Game.attack() * sf * (1.0 + minf(Game.combo, 30) * (.012 if pk == "wind" else .004)); var hard: bool = m.armor > 0 and not wk
	var v := m.damage(a, p, wk, cr, 0, 1.0 * sf); Game.gain_ep(4.0 if not wk else 6.0); var c := Color(1, .75, .35) if not hard else Color(1, .95, .8); var dir := (b1 - p1).normalized(); Game.stage.fx.sparks(p, c if not wk else Color(1, .5, .2), (dir + Vector3.UP * .4).normalized(), 5.5 if not wk else 7.5, .06 if not wk else .09, .4)
	if wk or cr: Game.stage.fx.flash(p, .8, Color(1, .7, .3)); Sfx.at("crit", p, 0)
	else: Sfx.pick("hit_hard" if hard else "hit_flesh", 2, p, 0)
	rumble(.45 + .35 * sf * float(wk or cr) + (.2 if hard else 0.0), .07 if not wk else .11)
	if Save.has_charm("leech"): Game.heal(Game.max_hp() * .006)
	match pk:
		"shatter": if wk: Game.stage.shots.fire(p + Vector3.UP * .3, Vector3(randf_range(-1, 1), .4, randf_range(-1, 1)).normalized(), "shard", a * .5, null, 0.0, true); m.damage(a * .4, p, false, false, 1, .5)
		"spore": m.bleed = 3.0; m.bleed_d = Game.attack() * .22
		"frost": m.slow = 1.6
		"fire": if hitn % 5 == 0: Game.stage.fx.flash(p, 2.0, Color(1, .5, .15), .3); Sfx.at("explode", p, -6, 1.3); m.damage(a * 1.2, p, false, false, 1, 2.0)
		"mirage": echo.append([.28, m, v * .4, p])
		"star": if sf > 1.15 or not Game.xr and hitn % 3 == 0: Game.stage.shots.fire(p + Vector3.UP * .5, look(), "star", a * .6, null, 0.0, true)
		"hundred": if hitn % 4 == 0: Game.heal(Game.max_hp() * .01); Game.gain_ep(4); m.damage(a * .5, p, false, false, 1, 1.0)
func _trail(dt: float) -> void:
	for q in tr: q[2] -= dt * 6.0
	while not tr.is_empty() and tr[0][2] <= 0: tr.pop_front()
	if speed > 3.0 or sw_t >= 0 and sw_t < 1.05: tr.append([rh.global_transform * Vector3(0, .25, 0), rh.global_transform * Vector3(0, blade_len, 0), 1.0])
	trm.clear_surfaces()
	if tr.size() < 2: return
	trm.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in tr.size(): var q = tr[i]; var a: float = q[2] * .8; trm.surface_set_color(Color(1, 1, 1, a)); trm.surface_set_uv(Vector2(0, 0)); trm.surface_add_vertex(q[0]); trm.surface_set_color(Color(1, 1, 1, a)); trm.surface_set_uv(Vector2(0, 1)); trm.surface_add_vertex(q[1])
	trm.surface_end(); trmat.set_shader_parameter("power", .55 + (1.6 if chg_ready or sw_art else 0.0))
## 0 no, 1 parry, 2 perfect
func try_parry(m: Monster, bones: Array, hot: bool) -> int:
	if panel or Game.hp <= 0: return 0
	var tol := (.30 + .12 * m.sc) * (1.45 if Save.has_charm("parry") else 1.0)
	if Game.xr:
		if speed < 2.0: return 0
	elif sw_t < 0.02 or sw_t > .7: return 0
	var near := false
	for b: Vector3 in bones: if Geometry3D.get_closest_point_to_segment(b, b0, b1).distance_to(b) < tol: near = true
	if not near and not Game.xr and m.position.distance_to(pos) < float(m.atk.reach) * m.sc * .95 and flat_dir().dot((m.position - pos).normalized()) > .75: near = sw_t < .4
	if not near: return 0
	var lv := 2 if hot and (speed > 4.0 or not Game.xr) else 1; _parry_fx(m.bone_pos(m.atk.bones[0]), lv); return lv
func _parry_fx(p: Vector3, lv: int) -> void: inv = maxf(inv, .35); Game.gain_ep(10.0 if lv == 1 else 20.0); Sfx.at("parry" if lv == 1 else "perfect", p, 3); Game.stage.fx.flash(p, 1.3 if lv == 1 else 2.4, Color(1, .85, .55), .2); rumble(1.0, .14); rumble(.6, .1, false); Game.run.parry = int(Game.run.get("parry", 0)) + 1; toast("받아쳤다!" if lv == 1 else "완벽한 받아치기!", "", Color(1, .9, .6), .6)
func cut_shot(p: Vector3, q: Dictionary) -> bool:
	var act := speed > 2.0 if Game.xr else (sw_t >= 0 and sw_t < .9)
	if not act: return false
	return Geometry3D.get_closest_point_to_segment(p, b0, b1).distance_to(p) < q.r + (.16 if Game.xr else .35)
## ---------------------------------------------------------------- left hand: lantern, bolt, ward, oil
func _left(dt: float) -> void:
	shot_cd -= dt; guard_cd -= dt; ward_brk -= dt; var a := lh.global_position; var acc := (a - lpos) / maxf(dt, .001); lpos = a; acc = acc.limit_length(6.0)   # the lantern swings like a pendulum
	pendv += (Vector2(-acc.x, -acc.z) * 1.6 - pend * 60.0 - pendv * 5.0) * dt; pend = (pend + pendv * dt).limit_length(.8); lantern.global_transform = Transform3D(Basis(Vector3(-pend.y, 0, pend.x).normalized() if pend.length() > .001 else Vector3.UP, pend.length()) * Basis(Vector3.UP, eyes().global_rotation.y), a)
	var lp := lantern.global_transform * Vector3(0, -.19, 0); (lglow as Node3D).scale = Vector3.ONE * (1.0 + .06 * sin(Time.get_ticks_msec() * .011) + .4 * float(ward.visible))
	var on: bool = ctrl.ward and not frozen and not panel and Game.hp > 0
	if on: trig_t = maxf(0.0, trig_t) + dt
	elif trig_t >= 0: if trig_t < .20 and Game.xr: ctrl.shoot = true
	if not on: trig_t = -1.0
	var up := on and ward_brk <= 0 and (trig_t > .16 or not Game.xr)
	if up and ward_t < 0: ward_t = 0.0; Sfx.at("shot_star", lp, -10, .8)
	elif up: ward_t += dt
	else: ward_t = -1.0
	ward.visible = up
	if up:
		var o := head() - Vector3.UP * .25; var dir := (lp - o); dir.y *= .35
		if dir.length() < .15: dir = flat_dir()
		dir = dir.normalized(); ward.global_transform = Transform3D(Basis.looking_at(-dir, Vector3.UP), lp + dir * .16 + Vector3.UP * .06); wmat.set_shader_parameter("pulse", maxf(0.0, float(wmat.get_shader_parameter("pulse")) - dt * 5.0)); wmat.set_shader_parameter("open", clampf(1.0 - Game.guard / 100.0, 0, 1) * .75)
	elif guard_cd <= 0: Game.guard = minf(100.0, Game.guard + dt * 16.0)
	if ctrl.shoot and shot_cd <= 0 and Game.ep >= 7 and not frozen and not panel: ctrl.shoot = false; shot_cd = .32; Game.gain_ep(-7); _bolt(lp)
	ctrl.shoot = false
	if ctrl.flask and drink <= 0 and Game.flasks > 0 and Game.hp < Game.max_hp() * .99 and Game.hp > 0: drink = .7; Game.flasks -= 1; Game.stats.emit(); Sfx.ui("ignite", -8, 1.3)
	elif ctrl.flask and Game.flasks <= 0: Sfx.ui("deny", -6)
	ctrl.flask = false
	if drink > 0: drink -= dt; if drink <= 0: var h := Game.max_hp() * (.45 if not Save.has_charm("oil") else .54); Game.heal(h); Sfx.ui("heal", -4); Game.stage.fx.number(head() + flat_dir() * .8 - Vector3.UP * .2, h, 4); Game.stage.fx.sparks(lp, Color(.6, 1, .5), Vector3.UP, 2.5, .05, .8, 1.0)
func _bolt(p: Vector3) -> void:
	var dir := look()
	if Game.xr: dir = -(aim[_side("left")] as Node3D).global_basis.z
	var best := .93; var tg := Vector3.ZERO
	for m: Monster in Game.stage.mons: if m.alive(): var e := m.mid() - p; if e.length() < 22 and e.normalized().dot(dir) > best: best = e.normalized().dot(dir); tg = m.mid()
	if tg != Vector3.ZERO: dir = (tg - p).normalized()
	Game.stage.shots.fire(p, dir, "ember", Game.attack() * .7, null, 0.0, true); rumble(.4, .07, false)
## Everything that wants to harm the player goes through here.
func hurt(a: float, from: Vector3, src, melee: bool) -> String:
	if Game.hp <= 0 or frozen: return "dodge"
	if inv > 0:
		if dash_t > -.3 and dash_cd > .3: Game.gain_ep(4)
		return "dodge"
	var v := a * Game.dmg_mul()
	if ward.visible:
		var d := from - head(); d.y = 0; var wd := lantern.global_position - head(); wd.y = 0
		if not Game.xr: wd = flat_dir()
		if d.normalized().dot(wd.normalized()) > .30 or d.length() < .4:
			wmat.set_shader_parameter("pulse", 1.0)
			if ward_t < (.26 if not Save.has_charm("parry") else .38): _parry_fx(ward.global_position, 2); return "parry"
			Game.guard -= 100.0 * v / Game.max_hp() * 1.25; guard_cd = 1.4; inv = .18; Sfx.at("block", ward.global_position, 1); rumble(.8, .12, false); Game.stage.fx.sparks(ward.global_position, Color(1, .75, .35), Vector3.UP, 5.0)
			if Game.guard <= 0: Game.guard = 0; ward_brk = 3.0; Sfx.at("crystal_break", head(), 0); toast("방패가 깨졌다", "", Color(.7, .8, 1), .8); v *= .5
			else: Game.stats.emit(); return "block"
	Game.hp -= v; inv = .5; hurt_v = 1.0; Sfx.ui("hurt", -2); rumble(1.0, .2); rumble(1.0, .2, false); Game.combo = 0; Game.run.taken = float(Game.run.get("taken", 0.0)) + v; Game.stats.emit()
	if not Game.xr and src: var k: Vector3 = pos - src.position; k.y = 0; vel += k.normalized() * 3.0
	if Game.hp <= 0:
		if Save.has_charm("last") and not Game.revived: Game.revived = true; Game.hp = Game.max_hp() * .4; inv = 2.0; Sfx.ui("grand_ignite", -4); toast("꺼지지 않는 불씨", "한 번 더, 불이 살아났다", Color(1, .6, .25)); Game.stats.emit(); return "hit"
		Game.hp = 0; Game.main.died()
	return "hit"
func sting(a: float) -> void: if Game.hp > a: Game.hp -= a; hurt_v = maxf(hurt_v, .4); Game.stats.emit()
## ---------------------------------------------------------------- feedback and HUD
func _feedback(dt: float) -> void:
	hurt_v = maxf(0.0, hurt_v - dt * 1.8); var low := Game.hp / Game.max_hp(); var hv := hurt_v
	if low < .3 and Game.hp > 0: hv = maxf(hv, .35 + .25 * sin(Time.get_ticks_msec() * .006)); guide_t -= dt; if guide_t < 0: guide_t = 1.0; Sfx.ui("heart", -6)
	tun.set_shader_parameter("vig", vig); tun.set_shader_parameter("hurt", hv); tun.set_shader_parameter("fade", fade); tun.set_shader_parameter("tint", Color(.7, .05, .03) if chill <= 0 or hurt_v > .3 else Color(.3, .6, 1)); tunm.visible = vig > .02 or hv > .02 or fade > .01
	Game.gain_ep(dt * (2.5 if not Game.stage or not Game.stage.fighting else .8)) if fmod(Time.get_ticks_msec() * .001, .25) < dt else null
	if Game.stage and not Game.stage.fighting and Game.hp > 0 and Game.hp < Game.max_hp() * .6: Game.hp = minf(Game.max_hp() * .6, Game.hp + Game.max_hp() * .012 * dt)
func _hud() -> void:
	hud = Node3D.new(); hud.top_level = true; add_child(hud); hbar = MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(.36, .062); hbar.mesh = q; hmat = ShaderMaterial.new(); hmat.shader = load("res://shaders/bar.gdshader"); hmat.set_shader_parameter("rows", 3); hmat.set_shader_parameter("aspect", 5.8); hmat.set_shader_parameter("bill", false); hmat.render_priority = 30; hbar.material_override = hmat; hud.add_child(hbar)
	for k in [["lv", Vector3(-.235, .006, 0), 48, Color(1, .88, .6)], ["fl", Vector3(-.12, -.056, 0), 34, Color(1, .75, .4)], ["ash", Vector3(.12, -.056, 0), 34, Color(.8, .82, .9)], ["combo", Vector3(.255, .006, 0), 64, Color(1, .8, .4)]]: var l := FxW.label(k[2], .0007, FxW.body, false); l.position = k[1]; l.modulate = k[3]; l.render_priority = 31; l.outline_render_priority = 30; hud.add_child(l); hl[k[0]] = l
	goal = FxW.label(40, .0010, FxW.body, false); goal.top_level = true; goal.modulate = Color(1, .92, .78); add_child(goal); var t1 := FxW.label(76, .0021, FxW.title, false); var t2 := FxW.label(34, .0020, FxW.body, false)
	for t in [t1, t2]: t.top_level = true; t.visible = false; add_child(t)
	hl.t1 = t1; hl.t2 = t2
func _stats() -> void:
	if hl.is_empty(): return
	hl.lv.text = "Lv.%d" % int(Save.d.lv); hl.fl.text = "등유 " + "●".repeat(Game.flasks) + "○".repeat(maxi(0, Game.max_flask() - Game.flasks)); hl.ash.text = "재 %d" % int(Save.d.ash)
## Big centred words: floor names, warnings, new swords.
func toast(a: String, b := "", c := Color(1, .9, .7), t := 2.6) -> void:
	if t >= 2.0: toastq.append([a, b, c, t]); return
	if toast_t > .9: return
	_show(a, b, c, t, .6)
func _show(a: String, b: String, c: Color, t: float, s := 1.0) -> void: hl.t1.text = a; hl.t2.text = b; hl.t1.modulate = c; hl.t1.scale = Vector3.ONE * s; toast_t = t; hl.t1.visible = true; hl.t2.visible = b != ""
func say(s: String, t := 7.0) -> void: goal.text = s; goal_t = t
func _hud_tick(dt: float) -> void:
	var e := eyes(); var ey := e.global_rotation.y; var vis: bool = not frozen and not panel; hud.visible = vis
	if not Game.xr: hudy = ey
	elif absf(angle_difference(hudy, ey)) > .30 or vel.length() > .5: hudy = lerp_angle(hudy, ey, 1.0 - exp(-dt * 5.0))
	var B := Basis(Vector3.UP, hudy); var h := e.global_position
	if Game.xr: hud.global_position = h + B * Vector3(0, -.42, -.95); hud.global_basis = B * Basis(Vector3.RIGHT, -.42)
	else: var ar := get_viewport().get_visible_rect().size.aspect(); hud.global_transform = e.global_transform * Transform3D(Basis().scaled(Vector3.ONE * .95), Vector3(-.5625 * ar + .30, .485, -.72))
	var f := Game.hp / Game.max_hp(); hp_lag = move_toward(hp_lag, f, dt * .45) if hp_lag > f else f; hmat.set_shader_parameter("a", f); hmat.set_shader_parameter("a_lag", hp_lag); hmat.set_shader_parameter("b", Game.ep / Game.max_ep()); hmat.set_shader_parameter("c", Game.guard / 100.0 if ward_brk <= 0 else 0.0); hl.combo.text = "%d" % Game.combo if Game.combo > 2 else ""
	if ctrl.guide and Game.stage: say(Game.stage.goal_text(), 6.0); wispt = 0.0
	goal_t -= dt; goal.visible = goal_t > 0 and vis; goal.modulate.a = clampf(goal_t, 0, 1); toast_t -= dt
	if toast_t <= 0: hl.t1.visible = false; hl.t2.visible = false; if not toastq.is_empty() and not panel: var q = toastq.pop_front(); _show(q[0], q[1], q[2], q[3])
	var al := clampf(toast_t * 2.5, 0, 1); hl.t1.modulate.a = al; hl.t2.modulate.a = al; hl.t1.outline_modulate.a = al; hl.t2.outline_modulate.a = al; goal.outline_modulate.a = goal.modulate.a
	var P := B if Game.xr else e.global_basis; var small: bool = hl.t1.scale.x < .9
	goal.global_transform = Transform3D(P, h + P * Vector3(0, .40 if Game.xr else .56, -1.25)); hl.t1.global_transform = Transform3D(P.scaled(Vector3.ONE * (hl.t1.scale.x)), h + P * Vector3(0, .30 if not small else .22, -2.2)); hl.t2.global_transform = Transform3D(P, h + P * Vector3(0, .12, -2.2))
## A little flame that floats towards the next objective.
func _wisp(dt: float) -> void:
	var st = Game.stage; wispt += dt; var on: bool = st != null and not frozen and st.goal_k() >= 0 and not st.fighting and not panel; wisp.visible = on
	if not on: return
	var p := pos; var k: int = st.goal_k()
	if st.phase == 3: p = p.move_toward(st.lamp, minf(4.0, maxf(0.0, p.distance_to(st.lamp) - 1.8)))
	else: for i in 5: var d: Vector2 = st.bk.nav_dir(k, p.x, p.z); p.x += d.x * .8; p.z += d.y * .8
	p.y = st.bk.ground(p.x, p.z) + 1.35 + .12 * sin(wispt * 2.1); p += Vector3(sin(wispt * 1.3), 0, cos(wispt * 1.7)) * .12; wisp.global_position = wisp.global_position.lerp(p, 1.0 - exp(-dt * 2.6)) if wisp.global_position.distance_to(p) < 9 else p
	if fmod(wispt, .22) < dt: st.fx.sparks(wisp.global_position, Color(1, .6, .2), Vector3.DOWN, .5, .05, .9, -.4)
