class_name Stage extends Node3D
## One loaded place: a floor of the spire, or (n = 0) the village. Owns monsters, objectives, gate, great lantern, pickups.
var n := 0; var info: Dictionary; var bio: Dictionary; var bk: FloorBake; var view: FloorView; var we: WorldEnvironment; var fx: FxW; var shots: Shots; var mons: Array = []; var nodes := []; var fighting := false; var alert := false; var tokens := {}; var gate := {}; var guards := []; var phase := 0   # 0 objectives, 1 gate open, 2 guardian, 3 lantern waits, 4 relit
var chests := []; var urns := []; var crystals := []; var fires := []; var lamp := Vector3.ZERO; var lampfx := {}; var lit_t := -1.0; var clock := 0.0; var npcs := []; var prompt: Label3D; var near = null; var pickups := []; var hold := []; var hub_lights: MultiMeshInstance3D; var guard_t := 0.0; var retreat := 0; var said := {}
func build(num: int) -> void:
	n = num; info = Db.fl(n); bio = Db.biome(n); view = FloorView.new(); add_child(view); view.build(n, info, bio, Db.moods[info.mood]); view.add_halos(); bk = view.bk; we = WorldEnvironment.new(); we.environment = view.env; add_child(we); fx = FxW.new(); add_child(fx); shots = Shots.new(); shots.st = self; add_child(shots)
	Game.shader("g_lit", 1.0 if n == 0 else 0.0); Game.shader("g_wave", Vector4.ZERO); view.set_lit(1.0 if n == 0 else 0.0); prompt = FxW.label(34, .0022); prompt.visible = false; add_child(prompt); lamp = v3(bk.hd.lantern)
	for h in view.halos: h[3].visible = h[2] or n == 0
	if n == 0: _hub(); return
	for k in _keys(): hold.append(load("res://assets/monsters/%s.glb" % k)); hold.append(Mats.monster(k))
	var i := 0
	for q in bk.hd.nodes: var nd := {"i": i, "p": v3(q.p), "r": float(q.r), "role": q.role, "waves": q.waves, "w": 0, "state": 0, "t": 0.0, "live": []}; nodes.append(nd); _dress(nd); i += 1
	for u in bk.hd.urns: _urn(v3(u))
	for c in bk.hd.chests: _chest(v3(c.p), float(c.yaw))
	_gate(); _lantern()
	if nodes.is_empty(): _open_gate(true)
func v3(a) -> Vector3: return Vector3(a[0], a[1], a[2])
func _keys() -> Array:
	var s := {info.guard: 1}
	for q in bk.hd.nodes: for w in q.waves: for m in w: s[m] = 1
	for m in bio.mons: s[m] = 1
	return s.keys()
func _mi(me: Mesh, p: Vector3, y := 0.0, s := 1.0) -> MeshInstance3D: var m := MeshInstance3D.new(); m.mesh = me; m.position = p; m.rotation.y = y; m.scale = Vector3.ONE * s; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m); return m
func _dress(nd: Dictionary) -> void:
	match nd.role:
		"fight": _wave(nd, true)
		"ember", "defend": _brazier(nd); if nd.role == "defend": pass
		"seal":
			_wave(nd, true); var c := 2 if n < 40 else 3; nd.crys = []
			for i in c: var a: float = i * TAU / c + nd.i; var p: Vector3 = nd.p + Vector3(sin(a), 0, cos(a)) * nd.r * .52; p = bk.push(p, .9); p.y = bk.ground(p.x, p.z); var m := _mi(_gear("darkcrystal"), p, randf() * 6, 1.25); m.material_override = Mats.gear("darkcrystal"); var hp := 90.0 * Db.scale(n); var o := {"n": m, "p": p, "hp": hp, "max": hp, "nd": nd, "cd": 0.0, "halo": Fx.halo(p + Vector3.UP * 1.1, 2.6, Color(.45, .2, 1), .5)}; add_child(o.halo); crystals.append(o); nd.crys.append(o)
func _gear(k: String) -> Mesh: return Game.player._raw(k)
func _brazier(nd: Dictionary) -> void:
	var p: Vector3 = nd.p; p.y = bk.ground(p.x, p.z); var m := _mi(Mats.prop("brazier"), p, 0, 1.15); var h := Fx.halo(p + Vector3.UP * 1.35, 2.2, Color(1, .6, .25)); h.visible = false; add_child(h); var f := _flame(p + Vector3.UP * 1.05, .5); f.emitting = false; fires.append({"p": p + Vector3.UP * 1.05, "nd": nd, "on": false, "halo": h, "f": f, "n": m})
func _flame(p: Vector3, s: float) -> CPUParticles3D:
	var f := CPUParticles3D.new(); f.amount = 22; f.lifetime = .8; f.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE; f.emission_sphere_radius = .22 * s * 2; f.direction = Vector3.UP; f.spread = 12; f.gravity = Vector3(0, 1.5, 0); f.initial_velocity_min = .6; f.initial_velocity_max = 1.6; var q := QuadMesh.new(); q.size = Vector2.ONE * .55 * s; f.mesh = q; f.material_override = Fx.dot(Color(1, .48, .14)); var c := Curve.new(); c.add_point(Vector2(0, .5)); c.add_point(Vector2(.3, 1)); c.add_point(Vector2(1, 0)); f.scale_amount_curve = c; f.position = p; f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(f); return f
## ---------------------------------------------------------------- monsters
func spawn(k: String, p: Vector3, y: float, o := {}) -> Monster:
	o.floor = n; var m := Monster.make(k, self, o); add_child(m); p = bk.push(p, minf(1.1, float(m.d.radius) * m.sc)); m.place(p, y); mons.append(m); return m
func _wave(nd: Dictionary, asleep: bool) -> void:
	var w: Array = nd.waves[nd.w]; nd.w += 1; var i := 0
	for k in w:
		var a: float = TAU * i / w.size() + randf_range(-.3, .3) + nd.i; var r: float = nd.r * randf_range(.30, .62); var p: Vector3 = nd.p + Vector3(sin(a), 0, cos(a)) * r; var m := spawn(k, p, randf() * TAU, {"node": nd.i}); m.leash = nd.r + 9.0; nd.live.append(m); i += 1
		if not asleep: m._face(Game.player.pos, 99, 1); m.appear()
func alarm(m: Monster) -> void:
	for o: Monster in mons: if o != m and o.state == Monster.IDLE and o.node == m.node and not o.dummy and not m.guard: o.state = Monster.CHASE; o.t = 0; o.acd = randf_range(.8, 2.4)
func token(m: Monster) -> bool:
	if tokens.has(m): return true
	if tokens.size() < 2 + n / 45: tokens[m] = 1; return true
	return false
func free_token(m: Monster) -> void: tokens.erase(m)
func route(a: Vector3, b: Vector3) -> Vector3:   # no straight line: feel along the clearance field
	var d := (b - a); d.y = 0; d = d.normalized(); var best := d; var bs := -9.0
	for k in range(-5, 6):
		var q := d.rotated(Vector3.UP, k * .5); var s := -absf(k) * .35
		for l in [1.2, 2.4, 3.6]: s += minf(bk.clear(a.x + q.x * l, a.z + q.z * l), 1.2)
		if s > bs: bs = s; best = q
	return best
func reinforce(g: Monster, c: int) -> void:
	for i in c: var p := g.position + Vector3(randf_range(-4, 4), 0, randf_range(-4, 4)); var m := spawn(bio.mons[i % bio.mons.size()], p, 0, {"node": 900}); m.appear()
	Game.player.toast("부름에 답하는 것들", "", Color(.8, .7, 1), 1.2)
func slain(m: Monster) -> void:
	Save.d.kills = int(Save.d.kills) + 1; Game.run.kills = int(Game.run.get("kills", 0)) + 1; Game.gain_xp(m.xp); var a := int(m.xp * .55) + 1; Game.gain_ash(a); drop(m.mid(), "ash", 3 if not m.guard else 12)
	if Game.perk() == "bloom": Game.heal(Game.max_hp() * .05)
	if randf() < (.10 if not m.guard else 1.0): drop(m.mid(), "heal", 1)
	free_token(m); shots.st = self
	if m.guard:
		guards.erase(m)
		if guards.is_empty(): _guardian_down(m)
func phase_up(m: Monster) -> void: Game.player.toast(["", "불길이 옮겨붙는다", "마지막 심지"][m.phase], m.nm, Color(1, .6, .35), 2.0); fx.flash(m.mid(), 6.0, Color(1, .6, .3), .5)
## little orbs that fly to the player
func drop(p: Vector3, k: String, c: int) -> void:
	for i in mini(c, 14): var h := Fx.halo(p, .16 if k == "ash" else .34, Color(1, .75, .4) if k == "ash" else Color(.5, 1, .5)); add_child(h); pickups.append({"n": h, "k": k, "v": Vector3(randf_range(-2, 2), randf_range(2, 4), randf_range(-2, 2)), "t": 0.0})
## ---------------------------------------------------------------- gate, guardian, lantern
func _gate() -> void:
	var g: Dictionary = bk.hd.gate; var p := Vector3(g.p[0], 0, g.p[1]); var y: float = g.yaw; var s := Vector3(cos(y), 0, -sin(y)) * float(g.w); p.y = bk.ground(p.x, p.z); var q := QuadMesh.new(); q.size = Vector2(float(g.w) * 2.3, 5.2); var m := _mi(q, p + Vector3.UP * 2.3, y); var mt := ShaderMaterial.new(); mt.shader = load("res://shaders/veil.gdshader"); mt.set_shader_parameter("col", Color.html(bio.glow).lerp(Color(.35, .2, .8), .6)); m.material_override = mt; var w := [p.x - s.x, p.z - s.z, p.x + s.x, p.z + s.z, true]; bk.walls.append(w); gate = {"n": m, "m": mt, "w": w, "p": p, "yaw": y, "open": false}
func _veil(open: bool) -> void:
	if gate.open == open: return
	gate.open = open; gate.w[4] = not open; gate.n.visible = true; var w := create_tween(); w.tween_method(func(v: float): gate.m.set_shader_parameter("open", v), 0.0 if open else 1.0, 1.0 if open else 0.0, 1.3)
	if open: w.tween_callback(gate.n.hide)
func _open_gate(quiet := false) -> void: phase = 1; _veil(true); if not quiet: Sfx.at("gate_open", gate.p, 4); Game.player.toast("층지기의 문이 열렸다", info.gname, Color(1, .8, .5)); Game.player.say("불씨를 따라 층지기의 방으로 가세요")
func _spawn_guard() -> void:
	var g := v3(bk.hd.guard.p); var y: float = bk.hd.gate.yaw + PI; var tw: bool = "twin" in info.affix; var parts: Array = [info.gname]
	if tw and "와" in info.gname or tw and "과" in info.gname: var q: String = info.gname; var a := q.find("'"); var inner := q.substr(a + 1).trim_suffix("'"); for sep in ["과 ", "와 "]: if inner.contains(sep): parts = Array(inner.split(sep))
	for i in (2 if tw else 1): var p := g + Vector3(cos(y), 0, -sin(y)) * (0.0 if not tw else (i * 2 - 1) * 2.6); var m := spawn(info.guard, p, y, {"guard": true, "affix": info.affix, "name": parts[i % parts.size()], "node": 500}); m.leash = 99; guards.append(m)
func _start_guard() -> void:
	phase = 2; guard_t = 0.0; Game.player.goal_t = minf(Game.player.goal_t, .5); _veil(false); Sfx.at("gate_close", gate.p, 2); if guards.is_empty(): _spawn_guard()
	for m: Monster in guards: m.wake()
	var ax := []; for a in info.affix: ax.append(Db.AFFIX.get(a, a))
	Game.player.toast(info.gname, Db.TITLE.get(info.guard, "") if n % 10 == 0 else ("층지기" + (" · " + " · ".join(ax) if not ax.is_empty() else "")), Color(1, .55, .35), 3.4); Sfx.music(("boss3" if n >= 90 else ("boss2" if n >= 50 else "boss1")) if n % 10 == 0 else "boss" + str(1 + n % 2))
func _guardian_down(m: Monster) -> void:
	phase = 3; _veil(true); shots.clear_enemy(); Sfx.ui("bell", -4); Sfx.music(bio.key); drop(m.mid(), "ash", 14); drop(m.mid(), "heal", 3)
	for o: Monster in mons: if o.alive() and not o.guard and not o.dummy: o.hp = 0; o._die()
	Game.player.toast("층지기가 잠들었다", "큰 등불에 검을 대어 불을 켜세요", Color(1, .85, .55), 3.2); Game.player.say("큰 등불에 다가가 검이나 불씨탄으로 불을 켜세요", 12); lampfx.halo.visible = true
func _lantern() -> void: var h := Fx.halo(lamp + Vector3.UP * 2.9, 3.5, Color(1, .6, .25), .35); h.visible = false; add_child(h); lampfx = {"halo": h, "f": null}
func relight() -> void:
	if phase != 3: return
	phase = 4; lit_t = 0.0; Game.player.goal_t = minf(Game.player.goal_t, .3); Sfx.ui("grand_ignite", 2); Game.player.rumble(1, .5); Game.player.rumble(1, .5, false); lampfx.f = _flame(lamp + Vector3.UP * 2.7, 1.6); lampfx.f.amount = 70; lampfx.f.emission_sphere_radius = 1.0; lampfx.halo.scale = Vector3.ONE * 3.4; lampfx.halo.visible = true; fx.flash(lamp + Vector3.UP * 2.6, 16.0, Color(1, .8, .5), .9)
	for i in 6: fx.ring(lamp, 6.0 + i * 5, Color(1, .65, .3), .9 + i * .25)
	Game.heal(Game.max_hp())
func _process(dt: float) -> void:
	dt = minf(dt, .05); clock += dt; var pl = Game.player
	if pl == null or pl.frozen: return
	for m: Monster in mons: m.tick(dt)
	for i in range(mons.size() - 1, -1, -1): if mons[i].dead_done: mons[i].queue_free(); mons.remove_at(i)
	shots.tick(dt); _pick(dt); _interact(dt); var f := false
	for m: Monster in mons: if m.alive() and not m.dummy and m.state != Monster.IDLE and m.position.distance_to(pl.pos) < 22: f = true
	if f != fighting: fighting = f; Sfx.set_fight(f and phase != 2)
	if n == 0: _hub_tick(dt); return
	for c in crystals: c.cd -= dt; if c.hp > 0: c.halo.scale = Vector3.ONE * (1.0 + .15 * sin(clock * 3.0))
	if Game.hp > 0: _flow(dt, pl)
	if lampfx.halo.visible: var c0 := lamp + Vector3.UP * 3.4; lampfx.halo.position = c0 + (pl.head() - c0).normalized() * 1.7   # keep the glow in front of the cage
	if lit_t >= 0 and lit_t < 9.0:
		lit_t += dt; var r := lit_t * lit_t * 5.5 + lit_t * 10.0; Game.shader("g_wave", Vector4(lamp.x, lamp.y, lamp.z, r)); view.set_lit(smoothstep(0.0, 3.2, lit_t)); for h in view.halos: if not h[3].visible and h[0].distance_to(lamp) < r: h[3].visible = true
		if lit_t > 3.4 and not said.has("clear"): said.clear = 1; Game.main.cleared(self)
		if lit_t > 7.5: Game.shader("g_lit", 1.0); Game.shader("g_wave", Vector4.ZERO); lit_t = 99.0
func _flow(dt: float, pl) -> void:
	Game.run.t = float(Game.run.get("t", 0.0)) + (dt if phase < 4 else 0.0); var left := 0
	for nd in nodes:
		if nd.state == 2: continue
		left += 1; nd.live = nd.live.filter(func(m): return is_instance_valid(m) and m.alive()); var d: float = Vector2(pl.pos.x - nd.p.x, pl.pos.z - nd.p.z).length()
		match nd.role:
			"fight":
				if nd.live.is_empty() and nd.w < nd.waves.size(): nd.t += dt; if nd.t > .8: nd.t = 0.0; _wave(nd, false)
				if nd.live.is_empty() and nd.w >= nd.waves.size(): _done(nd, "소굴을 비웠다")
			"ember":
				if nd.state == 1 and nd.live.is_empty() and nd.w < nd.waves.size(): nd.t += dt; if nd.t > .8: nd.t = 0.0; _wave(nd, false)
				if nd.state == 1 and nd.live.is_empty() and nd.w >= nd.waves.size(): _done(nd, "화로가 타오른다")
			"seal":
				if nd.w < nd.waves.size() and nd.live.is_empty() and d < nd.r + 2 and nd.crys.any(func(c): return c.hp > 0): nd.t += dt; if nd.t > 2.5: nd.t = 0.0; _wave(nd, false)
				if nd.crys.all(func(c): return c.hp <= 0) and nd.live.is_empty(): _done(nd, "봉인이 풀렸다")
			"defend":
				if nd.state == 1:
					nd.t += dt; var need := 40.0 + n * .15
					if nd.live.size() < 2 + n / 40 and nd.t < need - 6 and fmod(nd.t, 3.0) < dt: var w: Array = nd.waves[int(nd.t / 9.0) % nd.waves.size()]; var a := randf() * TAU; var m := spawn(w[randi() % w.size()], nd.p + Vector3(sin(a), 0, cos(a)) * nd.r * .75, 0, {"node": nd.i}); m.leash = 99; m.appear(); nd.live.append(m)
					if fmod(nd.t, 1.0) < dt: pl.say("화로를 지키세요  %d초" % maxi(0, int(need - nd.t)), 1.4)
					if nd.t >= need and nd.live.is_empty(): _done(nd, "불씨를 지켜 냈다")
	if phase == 0 and left == 0 and not nodes.is_empty(): _open_gate()
	var g := v3(bk.hd.guard.p); var dg := Vector2(pl.pos.x - g.x, pl.pos.z - g.z).length()
	if phase == 1 and guards.is_empty() and dg < 45: _spawn_guard()
	if phase == 1:
		var gd := Vector2(sin(gate.yaw), cos(gate.yaw)); var past := Vector2(pl.pos.x - gate.p.x, pl.pos.z - gate.p.z).dot(gd)
		if dg < float(bk.hd.guard.r) - 1.0 and past > 1.6: _start_guard()
func _done(nd: Dictionary, s: String) -> void:
	nd.state = 2; var left := 0
	for q in nodes: if q.state != 2: left += 1
	Sfx.ui("pickup", -4, .8); if left > 0: Game.player.toast(s, "남은 곳 %d" % left, Color(1, .85, .55), 2.0)
	if left > 0: Game.player.say(goal_text(), 6)
func goal_k() -> int:   # index of the navigation field that leads to what matters now
	if n == 0: return -1
	if phase == 0:
		var b := -1; var bd := 1e9
		for nd in nodes: if nd.state != 2: var d := bk.nav_at(nd.i, Game.player.pos.x, Game.player.pos.z); if d < bd: bd = d; b = nd.i
		return b
	return nodes.size() + 1 if phase < 4 else -1
func goal_text() -> String:
	if n == 0: return "첫불 마을 — 승강기에서 층을 골라 오르세요"
	if phase >= 3: return "큰 등불에 불을 켜세요" if phase == 3 else "등불이 켜졌습니다"
	if phase >= 1: return "층지기 %s" % info.gname
	var left := 0
	for q in nodes: if q.state != 2: left += 1
	return {"hunt": "소굴을 비우세요 (%d곳 남음)", "embers": "꺼진 화로에 검을 대어 불을 붙이세요 (%d곳 남음)", "seal": "어둠 수정을 부수세요 (%d곳 남음)", "defend": "소굴을 비우고 화로를 지키세요 (%d곳 남음)"}.get(info.obj, "%d") % left
func _ignite(f: Dictionary) -> void:
	if f.on or f.nd.state != 0: return
	f.on = true; f.halo.visible = true; f.f.emitting = true; Sfx.at("ignite", f.p, 5); fx.flash(f.p, 5.0, Color(1, .6, .3), .4); fx.ring(f.nd.p, 6.0, Color(1, .6, .3), .7); f.nd.state = 1; f.nd.t = 0.0; Game.player.rumble(.8, .2)
	if f.nd.role == "ember": _wave(f.nd, false)
	else: Game.player.toast("화로를 지켜라", "불씨가 자리 잡을 때까지", Color(1, .7, .4), 2.0)
## Sword tip, bolts and arts against the scenery. Returns true if something was struck.
func touch(p: Vector3, r: float, dm: float, shot: bool) -> bool:
	var ok := false
	for u in urns: if u.n and u.p.distance_to(p) < .42 + r: u.n.queue_free(); u.n = null; ok = true; Sfx.at("urn", u.p, 0); fx.sparks(u.p + Vector3.UP * .3, Color(.85, .6, .4), Vector3.UP, 4.0, .10, .7); _loot(u.p + Vector3.UP * .4, 1)
	urns = urns.filter(func(u): return u.n != null)
	for f in fires: if not f.on and (f.p as Vector3).distance_to(p) < .75 + r: _ignite(f); ok = true
	for c in crystals:
		if c.hp <= 0 or c.cd > 0: continue
		var q := Geometry3D.get_closest_point_to_segment(p, c.p, c.p + Vector3.UP * 2.0)
		if q.distance_to(p) < .55 + r:
			ok = true; c.cd = .24; c.hp -= dm; fx.sparks(p, Color(.6, .3, 1), Vector3.UP, 5.0); fx.number(p, dm); Sfx.at("hit_crystal", p, 0); c.n.scale = Vector3.ONE * 1.25 * (.75 + .25 * maxf(0, c.hp / c.max))
			if c.hp <= 0: c.n.visible = false; c.halo.visible = false; Sfx.at("crystal_break", c.p, 4); fx.flash(c.p + Vector3.UP, 4.0, Color(.6, .35, 1), .4); fx.sparks(c.p + Vector3.UP, Color(.6, .35, 1), Vector3.UP, 7.0, .16, 1.0); fx.ring(c.p, 4.0, Color(.6, .35, 1)); drop(c.p + Vector3.UP, "ash", 4); Game.gain_ash(int(4 * Db.scale(n)))
	if phase == 3:
		var q := Geometry3D.get_closest_point_to_segment(p, lamp + Vector3.UP * .2, lamp + Vector3.UP * 4.0)
		if q.distance_to(p) < 1.5 + r: relight(); ok = true
	return ok
func _urn(p: Vector3) -> void: p.y = bk.ground(p.x, p.z); urns.append({"n": _mi(Mats.prop("urn"), p, randf() * 6, randf_range(.85, 1.1)), "p": p + Vector3.UP * .3})
func _loot(p: Vector3, q: int) -> void:
	Game.gain_ash(int(randf_range(2, 5) * Db.scale(n) * q)); drop(p, "ash", 2 * q)
	if randf() < .22: drop(p, "heal", 1)
func _chest(p: Vector3, y: float) -> void:
	p.y = bk.ground(p.x, p.z); var b := _mi(Mats.prop("chest"), p, y); var lid := _mi(Mats.prop("chest_lid"), Vector3.ZERO); lid.reparent(b, false); var h := Fx.halo(p + Vector3.UP * .6, 1.3, Color(1, .75, .35), .45); add_child(h); chests.append({"n": b, "lid": lid, "p": p, "open": false, "halo": h})
func _open_chest(c: Dictionary) -> void:
	c.open = true; Sfx.at("chest", c.p, 3); c.halo.visible = false; create_tween().tween_property(c.lid, "rotation:x", -1.9, .7).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT); fx.flash(c.p + Vector3.UP * .7, 3.0, Color(1, .8, .45), .5); var a := Game.gain_ash(int(randf_range(26, 40) * Db.scale(n))); drop(c.p + Vector3.UP * .6, "ash", 10); drop(c.p + Vector3.UP * .6, "heal", 1); Game.run.chests = int(Game.run.get("chests", 0)) + 1; Game.gain_xp(int(12 * Db.scale(n)))
	var un := Db.CHARMS.keys().filter(func(k): return not k in Save.d.charms and Db.CHARMS[k][2] <= 1 + n / 22)
	if not un.is_empty() and randf() < .16:
		var k: String = un.pick_random(); Save.d.charms.append(k)
		if Save.d.worn.size() < 3: Save.d.worn.append(k)
		Game.player.toast(Db.CHARMS[k][0], Db.CHARMS[k][1], Color(1, .85, .5))
	else: Game.flasks = mini(Game.max_flask(), Game.flasks + 1); Game.stats.emit(); Game.player.toast("재 %d" % a, "등유 한 병을 채웠다", Color(1, .85, .5), 1.4)
func _pick(dt: float) -> void:
	var pl = Game.player
	for i in range(pickups.size() - 1, -1, -1):
		var q: Dictionary = pickups[i]; q.t += dt; var h: Node3D = q.n; var to: Vector3 = pl.head() - Vector3.UP * .5 - h.position
		if q.t < .55: q.v.y -= 9.0 * dt; h.position += q.v * dt
		else: h.position += to.normalized() * minf(to.length(), (6.0 + q.t * 8.0) * dt)
		if q.t > .55 and to.length() < .45 or q.t > 5.0:
			if q.k == "heal": Game.heal(Game.max_hp() * .14); Sfx.ui("heal", -12, 1.2)
			else: Sfx.ui("ember", -20, randf_range(1.2, 1.7))
			h.queue_free(); pickups.remove_at(i)
func _interact(_dt: float) -> void:
	var pl = Game.player; near = null
	if pl.panel == null and not fighting:
		for c in chests: if not c.open and c.p.distance_to(pl.pos) < 1.7: near = c; prompt.text = "상자 열기"; prompt.global_position = c.p + Vector3.UP * 1.1
		for c in npcs: if c.p.distance_to(pl.pos) < c.get("d", 2.4): near = c; prompt.text = c.say; prompt.global_position = c.p + Vector3.UP * c.h
	prompt.visible = near != null
	if near:
		var key := "방아쇠" if Game.xr else "E"; prompt.text += "  [%s]" % key; prompt.scale = Vector3.ONE * clampf(prompt.global_position.distance_to(pl.head()) * .55, .7, 1.6)
		if pl.ctrl.use:
			pl.ctrl.use = false; Sfx.ui("ui_click")
			if near.has("lid"): _open_chest(near)
			else: near.act.call()
func step_kind(p: Vector3) -> String:
	if n == 0: return "stone"
	var s: String = {"b1": "grass", "b2": "stone", "b3": "stone", "b4": "grass", "b5": "grass", "b6": "snow", "b7": "stone", "b8": "sand", "b9": "stone", "b10": "metal"}[bio.key]; return s if bk.clear(p.x, p.z) < 60 else "stone"
## ---------------------------------------------------------------- village
func _hub() -> void:
	var s: Dictionary = bk.hd.spots; var ui := Game.main
	for q in [["elder", "점등 장로 '밀랍'", "이야기 듣기", ui.elder], ["smith", "대장장이 '풀무'", "검 벼리기", ui.smith], ["shop", "떠돌이 상인 '방글'", "부적 보기", ui.shop]]:
		var p := v3(s[q[0]]); p.y = bk.ground(p.x, p.z); var m: Node3D = (load("res://assets/gear/npc_%s.glb" % q[0]) as PackedScene).instantiate(); add_child(m); m.position = p; m.rotation.y = atan2(-p.x, 4.0 - p.z) if q[0] != "elder" else atan2(3.0, 12.0)
		for mi: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false): mi.material_override = Mats.gear("npc_" + q[0]); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var ap: AnimationPlayer = m.find_children("*", "AnimationPlayer", true, false)[0]; ap.get_animation("idle").loop_mode = Animation.LOOP_LINEAR; ap.play("idle"); var l := FxW.label(30, .0022); l.text = q[1]; l.modulate = Color(1, .88, .65); l.position = p + Vector3.UP * 2.25; add_child(l); bk.walls.append([p.x - .3, p.z, p.x + .3, p.z, true]); npcs.append({"p": p, "say": q[2], "act": q[3], "h": 2.02, "n": m, "d": 2.7})
	var lp := v3(s.lift); lp.y = bk.ground(lp.x, lp.z); npcs.append({"p": lp, "say": "승강기 — 층 고르기", "act": ui.lift, "h": 1.5, "d": 3.4}); var r := Fx.halo(lp + Vector3.UP * 1.0, 3.0, Color(1, .7, .35), .5); add_child(r)
	var dp := v3(s.dummy); var dm := spawn("marionette", dp, atan2(-dp.x, 20.0 - dp.z), {"dummy": true, "name": "연습용 꼭두각시"}); var dl := FxW.label(28, .0022); dl.text = "연습용 꼭두각시"; dl.position = dm.position + Vector3.UP * 2.45; add_child(dl); _tower()
## The spire itself, far across the sea: one window lights up for every floor you have relit.
func _tower() -> void:
	var o := Vector3(30, -20, -190); var c := CylinderMesh.new(); c.top_radius = 8; c.bottom_radius = 21; c.height = 170; c.radial_segments = 20; c.rings = 8; var m := _mi(c, o + Vector3.UP * 85); var mt := StandardMaterial3D.new(); mt.albedo_color = Color(.24, .21, .30); mt.roughness = 1; mt.albedo_texture = Mats.env_tex("castle_brick_07", "d"); mt.uv1_scale = Vector3(14, 22, 1); mt.emission_enabled = true; mt.emission = Color(.035, .03, .06); mt.disable_fog = true; m.material_override = mt; var top := CylinderMesh.new(); top.top_radius = 2; top.bottom_radius = 12; top.height = 14; top.radial_segments = 20; var t := _mi(top, o + Vector3.UP * 182); t.material_override = mt
	for i in 10:   # a balcony for every ten floors, in the colour of its realm
		var y := 8.0 + (i * 10 + 9.5) * 1.6; var ring := CylinderMesh.new(); var r0 := lerpf(21, 8, y / 170.0); ring.top_radius = r0 + 2.2; ring.bottom_radius = r0 + .6; ring.height = 1.8; ring.radial_segments = 20; var rm := _mi(ring, o + Vector3.UP * y); var m2 := mt.duplicate() as StandardMaterial3D; m2.uv1_scale = Vector3(14, 1, 1)
		if int(Save.d.cleared) >= i * 10 + 10: m2.emission = Color.html(Db.biomes[i].glow) * .8
		rm.material_override = m2
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; var q := QuadMesh.new(); q.size = Vector2.ONE; mm.mesh = q; mm.instance_count = 100
	for i in 100: var h := 8.0 + i * 1.6; var a := i * .62; var rr := lerpf(21, 8, h / 170.0) + .6; var on := i < int(Save.d.cleared); mm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * (11.0 if (i + 1) % 10 == 0 else 7.0) * (1.0 if on else .35)), o + Vector3(sin(sin(a) * 1.2) * rr, h, cos(sin(a) * 1.2) * rr))); mm.set_instance_color(i, Color(1, .72, .36) if on else Color(.25, .3, .5))
	hub_lights = MultiMeshInstance3D.new(); hub_lights.multimesh = mm; hub_lights.material_override = Fx.dot(Color.WHITE); add_child(hub_lights)
	if int(Save.d.cleared) >= 100: add_child(Fx.halo(o + Vector3.UP * 176, 90, Color(1, .8, .45), .9))
func _hub_tick(dt: float) -> void:
	for c in npcs: if c.has("n") and c.p.distance_to(Game.player.pos) < 5: var d: Vector3 = Game.player.pos - c.p; c.n.rotation.y = rotate_toward(c.n.rotation.y, atan2(d.x, d.z), dt * 1.8)
