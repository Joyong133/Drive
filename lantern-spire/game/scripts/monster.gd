class_name Monster extends Node3D
## One monster: skeleton, hit capsules, brain. The stage calls tick() every frame.
enum { SPAWN, IDLE, WAKE, CHASE, ATTACK, STAGGER, HURT, DEAD, BURROW }
var key: String; var d: Dictionary; var st; var bk: FloorBake; var sk: Skeleton3D; var an: AnimationPlayer; var mat: ShaderMaterial; var nm := ""
var hp := 1.0; var mhp := 1.0; var dmg := 1.0; var xp := 1; var poise := 1.0; var mpoise := 1.0; var armor := 0.0; var state := IDLE; var t := 0.0; var sc := 1.0; var affix: Array = []; var guard := false; var boss := false; var node := -1; var home := Vector3.ZERO; var leash := 20.0; var spd := 1.0; var aspd := 1.0
var atk := {}; var alen := 1.0; var fired := false; var struck := false; var warned := false; var acd := 1.2; var lunge := Vector3.ZERO; var hitcd := 0.0; var flinch := 0.0; var strafe := 1.0; var caps := []; var world := []; var world_f := -1; var yaw := 0.0; var charge := 0.0; var fl := 0.0; var stop := 0.0; var clip := ""; var acc := 0.0; var fr := 0
var slow := 0.0; var bleed := 0.0; var bleed_d := 0.0; var phase := 0; var shield := 0.0; var aff_t := 4.0; var summoned := 0; var quiet := 0.0; var bar: MeshInstance3D; var bmat: ShaderMaterial; var tag: Label3D; var lag := 1.0; var show_t := 0.0; var shadow: MeshInstance3D; var dead_done := false; var bur := 6.0; var dummy := false; var stagv := 1.0; var stuck := 0.0; var gap := 9.0; var gapd := 0.0
static var shmat: StandardMaterial3D; static var tally := {}   # "monster/attack" -> [tried, landed], filled only for the test bot
func count(k: String, i: int) -> void:
	if Game.player.bot: var q: Array = tally.get_or_add(key + "/" + k, [0, 0]); q[i] += 1
func _ak() -> String: return atk.clip + "." + atk.kind if atk.kind in ["melee", "leap"] else atk.kind
static func make(k: String, stage, o := {}) -> Monster:
	var m := Monster.new(); m.key = k; m.st = stage; m.bk = stage.bk; m.d = Db.mon(k); m.guard = o.get("guard", false); m.boss = m.d.get("boss", false) == true; m.affix = o.get("affix", []); m.node = o.get("node", -1); m.dummy = o.get("dummy", false); m._setup(o); return m
func _setup(o: Dictionary) -> void:
	var row: Array = Db.MON[key]; var n: float = o.get("floor", 1); var g := Db.scale(n); nm = o.get("name", row[0]); sc = 1.0 + randf_range(-.06, .08); var hits: float = row[1]; dmg = row[2] * g; xp = int(row[3] * g); mpoise = row[4]
	if guard and not boss: sc = 1.32; hits *= 8.5; dmg *= 1.15; xp *= 7; mpoise *= 3.2
	if boss: sc = 1.0; hits *= 2.0; mpoise *= 1.4
	if "giant" in affix: sc *= 1.35; hits *= 1.35; dmg *= 1.15; mpoise *= 1.3
	if "twin" in affix: hits *= .62; xp = int(xp * .6)
	sc *= o.get("size", 1.0); spd = (1.0 + .002 * n) * (1.28 if "swift" in affix else 1.0); aspd = (.92 + .0024 * n) * (1.12 if "swift" in affix else 1.0) * [.85, 1.0, 1.12][int(Save.opt("diff"))]; mhp = hits * 10.0 * g * [.8, 1.0, 1.2][int(Save.opt("diff"))]; hp = mhp; poise = mpoise; armor = d.get("armor", 0.0) if d.get("armor") != null else 0.0; shield = 1.0 if "shield" in affix else 0.0
	var s: Node3D = (load("res://assets/monsters/%s.glb" % key) as PackedScene).instantiate(); add_child(s); s.scale = Vector3.ONE * sc; mat = Mats.monster(key)
	for mi: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false): mi.material_override = mat; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.lod_bias = .7
	sk = s.find_children("*", "Skeleton3D", true, false)[0]; an = s.find_children("*", "AnimationPlayer", true, false)[0]; an.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	for a in ["idle", "walk", "run"]: an.get_animation(a).loop_mode = Animation.LOOP_LINEAR
	for c in d.caps: var bn: String = c.bone; var i := sk.find_bone(bn.replace(".", "_")); caps.append([i, Vector3(c.a[0], c.a[1], c.a[2]), Vector3(c.b[0], c.b[1], c.b[2]), float(c.r) * sc, bn in d.weak or bn.replace(".", "_") in d.weak])
	var bio: Dictionary = st.bio; mat.set_shader_parameter("rim_col", Color.html(bio.sun).lerp(Color.html(bio.amb), .5)); strafe = 1.0 if randf() < .5 else -1.0
	if boss: mat.set_shader_parameter("fill", .50); mat.set_shader_parameter("far", 1.9)
	if guard and not boss: mat.set_shader_parameter("tint_amt", .22); mat.set_shader_parameter("tint", Color.html(bio.glow)); mat.set_shader_parameter("emis_mul", 3.4); mat.set_shader_parameter("rim", .7)
	if shmat == null: shmat = StandardMaterial3D.new(); shmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; shmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; shmat.albedo_texture = Fx.soft(); shmat.albedo_color = Color(0, 0, 0, .78); shmat.disable_fog = true
	shadow = MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2.ONE * float(d.radius) * sc * 4.4; shadow.mesh = pm; shadow.material_override = shmat; shadow.position.y = .05; shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(shadow)
	bar = MeshInstance3D.new(); var qm := QuadMesh.new(); var w := 1.9 if boss else (1.3 if guard else .62); qm.size = Vector2(w, w / (13.0 if guard else 8.0)); bar.mesh = qm; bmat = ShaderMaterial.new(); bmat.shader = load("res://shaders/bar.gdshader"); bmat.set_shader_parameter("aspect", 13.0 if guard else 8.0); bmat.render_priority = 15; bar.material_override = bmat; bar.visible = false; bar.position.y = float(d.height) * sc + .32; add_child(bar)
	if guard: tag = FxW.label(46, .0036 if boss else .0030, FxW.title); tag.text = nm; tag.visible = false; tag.position.y = bar.position.y + .22; add_child(tag)
	play("idle", 1.0, 0.0); an.seek(randf() * 2.0, true)
func place(p: Vector3, y: float) -> void: home = p; yaw = y; position = Vector3(p.x, bk.ground(p.x, p.z), p.z); rotation.y = y
func appear() -> void: state = SPAWN; t = 0.0; mat.set_shader_parameter("dissolve", 1.0); st.fx.ring(position, 1.5 * sc, Color(.5, .35, 1), .8); Sfx.at("spawn", position, -6)
func play(c: String, s := 1.0, bl := .16) -> void:
	if not an.has_animation(c): c = "idle"
	clip = c; an.play(c, bl, s)
func alive() -> bool: return state != DEAD
func mid() -> Vector3: return position + Vector3.UP * minf(float(d.height) * sc * .55, 1.9)
func bone_pos(b: String) -> Vector3: var i := sk.find_bone(b.replace(".", "_")); return sk.global_transform * sk.get_bone_global_pose(i).origin if i >= 0 else mid()
## Hit capsules in world space, refreshed at most once a frame.
func hits() -> Array:
	var f := Engine.get_process_frames()
	if f != world_f:
		world_f = f; world.clear(); var g := sk.global_transform
		for c in caps:
			if c[0] >= 0: var x: Transform3D = g * sk.get_bone_global_pose(c[0]); world.append([x * c[1], x * c[2], c[3], c[4]])
	return world
func _face(p: Vector3, rate: float, dt: float) -> void: var a := atan2(p.x - position.x, p.z - position.z); yaw = rotate_toward(yaw, a, rate * dt); rotation.y = yaw
func _move(dir: Vector3, v: float, dt: float) -> void:
	if dir.length() < .01 or v < .01: return
	var r := float(d.radius) * sc; var o := position; var best := dir; var bs := -9.0
	for a in [0.0, .45, -.45, .95, -.95, 1.5, -1.5]:   # feel for a free direction
		var q := dir.rotated(Vector3.UP, a); var f := bk.clear(o.x + q.x * (r + .7), o.z + q.z * (r + .7)); var s: float = minf(f, r + .2) - absf(a) * .22 * r
		if s > bs: bs = s; best = q
	var p := o + best * v * dt * (.45 if slow > 0 else 1.0)
	for m: Monster in st.mons:
		if m == self or not m.alive(): continue
		var e := p - m.position; e.y = 0; var l := e.length(); var w := (r + float(m.d.radius) * m.sc) * .9
		if l < w and l > .01: p += e / l * (w - l) * minf(1.0, dt * 8.0)
	p = bk.push(p, minf(r, 1.1), o); var pl = Game.player; var e2: Vector3 = p - pl.pos; e2.y = 0; var mn: float = r + .30
	if e2.length() < mn and e2.length() > .01: p = pl.pos + e2.normalized() * mn; p = bk.push(p, minf(r, 1.1), o)
	p.y = lerpf(o.y, bk.ground(p.x, p.z), minf(1.0, dt * 12.0)); position = p
func tick(dt: float) -> void:
	fr += 1; t += dt; acd -= dt; hitcd -= dt; flinch -= dt; slow -= dt; show_t -= dt; quiet += dt; var pl = Game.player; var to: Vector3 = pl.pos - position; to.y = 0; var dist := to.length(); var dir := to / maxf(dist, .01)
	fl = maxf(0.0, fl - dt * 6.0); mat.set_shader_parameter("flash", fl); var ct := charge; charge = move_toward(charge, 0.0, dt * 4.0) if state != ATTACK else charge
	if ct > 0 or charge > 0: mat.set_shader_parameter("charge", charge)
	if bleed > 0: bleed -= dt; hp = maxf(1.0, hp - bleed_d * dt)
	_bars(dt, dist)
	# animation: fewer updates for distant monsters
	var step := 1 if dist < 13 or state == ATTACK else (2 if dist < 24 else 4); acc += dt
	if fr % step == 0:
		if stop > 0: stop -= acc; acc = 0.0
		else: an.advance(acc * (.55 if slow > 0 else 1.0)); acc = 0.0
	if state != DEAD and state != SPAWN and guard and Game.hp > 0: _affix(dt, dist, dir)
	match state:
		SPAWN: mat.set_shader_parameter("dissolve", 1.0 - minf(1.0, t / 1.0)); _face(pl.pos, 3.0, dt); if t > 1.05: state = CHASE; t = 0.0; acd = randf_range(.4, 1.2)
		IDLE:
			if clip != "idle": play("idle", 1.0, .3)
			if dummy: return
			var see := 7.5 if not guard else 99.0
			if Game.hp > 0 and dist < see + (2.0 if st.alert else 0.0) and (dist < 4.0 or bk.sees(position, pl.pos)): wake()
		WAKE:
			_face(pl.pos, 4.0, dt)
			if t > an.get_animation(clip).length * .92: state = CHASE; t = 0.0
		CHASE: _chase(dt, dist, dir)
		ATTACK: _attack(dt, dist, dir)
		HURT: if t > .34: state = CHASE; t = 0.0
		STAGGER: if t > (2.0 if not boss else 2.8): state = CHASE; t = 0.0; poise = mpoise; acd = .5; mat.set_shader_parameter("rim", .35 if not guard else .7)
		BURROW: _burrow(dt, dist, dir)
		DEAD:
			mat.set_shader_parameter("dissolve", clampf((t - .75) / 1.5, 0.0, 1.0)); shadow.scale = Vector3.ONE * clampf(1.6 - t, 0.001, 1.0)
			if t > 2.3 and not dead_done: dead_done = true
func wake() -> void:
	if state != IDLE: return
	t = 0.0; st.alarm(self)
	if guard or randf() < .35: state = WAKE; play("roar", 1.2 if not boss else 1.0); Sfx.voice(d.voice, "roar", mid(), 2 if guard else -4, .8 if guard else 1.1)
	else: state = CHASE; acd = randf_range(.5, 1.6)
func _chase(dt: float, dist: float, dir: Vector3) -> void:
	if Game.hp <= 0: play("idle") if clip != "idle" else null; return
	var pl = Game.player; var rad := float(d.radius) * sc
	if d.kind == "burrow" and (bur < 0 or dist > 9.0) and t > 1.0: state = BURROW; t = 0.0; bur = 9.0; Sfx.at("quake", position, -4); return
	bur -= dt; var tok: bool = guard or st.token(self)
	if acd <= 0 and tok:
		var c := []
		for a in d.attacks:
			var re: float = float(a.reach) * sc + .1; var ok := false; var w := 1.0
			match a.kind:
				"melee": ok = dist < re + float(a.get("leap", 0) if a.get("leap") != null else 0) * .6; w = 2.0
				"slam": ok = dist < re; w = 1.4
				"leap": ok = dist < re + 1.2 and dist > rad + .5; w = 1.3 if not "leaper" in affix else 4.0
				"breath": ok = dist < re; w = 1.3
				"shot": ok = dist < float(a.reach) and dist > 1.8; w = .8 if dist < 4 else 2.0
				_: ok = dist < float(a.reach); w = .7 if dist < 4 else 1.4
			if a == atk: w *= .4   # avoid repeating the same move
			if boss and phase == 0 and a.kind in ["erupt", "wave"]: w *= .5
			if ok: for q in int(w * 5): c.append(a)
		if not c.is_empty() and (dist < 3.0 or bk.sees(position, pl.pos)): _begin(c.pick_random()); return
	var want := (1.35 * sc if not boss else 1.95) + rad if tok else 3.6 + rad; var v := 0.0; var mv := Vector3.ZERO; var run := float(d.speed) * spd; var see := dist < 3.0 or bk.sees(position, pl.pos)
	if not see: mv = st.route(position, pl.pos); v = run * .85
	elif dist > want + .3: mv = dir; v = run if dist > want + 2.0 else float(d.walk) * spd * 1.35
	elif dist < want * (.55 if not boss else .80): mv = -dir; v = float(d.walk) * spd * .8
	else: mv = dir.rotated(Vector3.UP, PI * .5 * strafe); v = float(d.walk) * spd * .6; if randf() < dt * .3: strafe = -strafe
	_face(pl.pos if see else position + mv, 4.5 * spd, dt); var o := position; _move(mv, v, dt)
	var moved := Vector2(position.x - o.x, position.z - o.z).length() / maxf(dt, .001); stuck = stuck + dt if v > .5 and moved < v * .15 else 0.0
	if stuck > 1.5: strafe = -strafe; stuck = 0.0
	var want_clip := "run" if v > float(d.walk) * 1.7 else ("walk" if moved > .15 else "idle"); var base: float = float(d.speed) if want_clip == "run" else float(d.walk)
	if clip != want_clip: play(want_clip, 1.0, .2)
	an.speed_scale = clampf(v / maxf(base, .1), .6, 1.7) if want_clip != "idle" else 1.0
	if node >= 0 and (position - home).length() > leash and dist > 14.0 and not guard: state = IDLE; hp = mhp
func _begin(a: Dictionary) -> void:
	atk = a; state = ATTACK; t = 0.0; fired = false; struck = false; warned = false; an.speed_scale = 1.0; var s := aspd * (1.18 if phase >= 2 or ("frenzy" in affix and hp < mhp * .35) else 1.0); play(a.clip, s, .12); alen = an.get_animation(a.clip).length / s; count(_ak(), 0); lunge = Vector3.ZERO
	if randf() < .3 or boss: Sfx.voice(d.voice, "hurt", mid(), -5, .9)
func _bones() -> Array: return atk.bones.map(bone_pos)
func _attack(dt: float, dist: float, dir: Vector3) -> void:
	var pl = Game.player; var u := t / alen; var t0: float = atk.t0; var t1: float = atk.t1; var k: String = atk.kind; charge = smoothstep(0.0, t0, u) * (1.0 if u < t1 else 0.0)
	if u < t0 - .12: _face(pl.pos, 5.0 * spd, dt)
	var far: float = float(atk.get("leap", 0) if atk.get("leap") != null else 0) * sc
	if k == "melee": far = maxf(far, .55 * sc if not boss else 1.3)   # step into the blow
	if not warned and t0 * alen - t < .30: warned = true; st.fx.flash(_bones()[0], .5 * sc if not boss else 1.1, Color(1, .55, .2), .22); Sfx.at("warn", mid(), -12 if not guard else -6, 1.0 if not guard else .8)
	if (k == "leap" or far > 0) and u > t0 - .16 and u < t1:   # carry the body towards the player
		if lunge == Vector3.ZERO: lunge = dir * clampf(dist - (float(d.radius) * sc + (.55 if not boss else 1.15)), 0.0, maxf(far, 1.6 * sc)) / maxf(.05, (t1 - t0 + .16) * alen)
		_move(lunge.normalized(), lunge.length(), dt)
	if u > t0 - .10 and u < t1 and k in ["melee", "leap"] and not struck:
		var bs := _bones(); var pr: int = pl.try_parry(self, bs, u >= t0 - .02)
		if pr > 0: struck = true; parried(pr); return
	if u >= t0:
		match k:
			"melee", "leap":
				if u < t1 and not struck: _strike(dist, dir)
			"slam":
				if not fired and u >= t1 - .02: fired = true; var p: Vector3 = _bones()[0]; p = (p + position + dir * float(atk.reach) * sc * .6) * .5; p.y = bk.ground(p.x, p.z); st.shots.blast(p, float(atk.get("radius", 1.9) if atk.get("radius") != null else 1.9) * sc, dmg * float(atk.dmg), self); if "quake" in affix or phase >= 2: st.shots.wave(p, 11.0, 6.5, dmg * .7, Color(1, .6, .3), self)
			"breath":
				if u < maxf(t1, t0 + .30): _breath(dt, dist, dir)
			_:
				if not fired: fired = true; _cast()
	if u >= 1.0:
		if gap < 9.0 and not struck: print("GAP %s %s miss by %.2f at dist %.2f reach %.2f" % [key, _ak(), gap, gapd, float(atk.reach) * sc])
		gap = 9.0
		if "quake" in affix and k == "leap": st.shots.wave(position, 9.0, 6.0, dmg * .6, Color(1, .6, .3), self)
		if "fire" in affix and k in ["melee", "leap", "slam"]: st.shots.erupt(position + dir * 1.2, 1.2, 1.0, dmg * .6, "fire", self)
		state = CHASE; t = 0.0; var c := 1.5 if not guard else (1.0 if not boss else .95); acd = randf_range(.6, 1.4) * c * lerpf(1.2, .75, minf(1.0, n01())) * (.65 if phase >= 1 else 1.0) * (.7 if "swift" in affix else 1.0) / spd; play("idle", 1.0, .2); charge = 0.0; mat.set_shader_parameter("charge", 0.0); st.free_token(self)
const SHORT := {"gearbeetle": "attack2", "icespider": "attack1 attack2", "starseraph": "attack2", "inkeel": "attack1"}   # thin limbs that pass beside a standing player: judged by distance instead
## A blow lands only if the striking limb really comes close to the player's body (so ducking and side-stepping work).
func _strike(dist: float, dir: Vector3) -> void:
	var pl = Game.player; var a: Vector3 = pl.pos + Vector3.UP * .25; var b: Vector3 = pl.head(); var face := Vector3(sin(yaw), 0, cos(yaw)); var m := .34 + .22 * sc + (.35 if boss else 0.0); var best := 99.0
	for p in _bones(): var q := Geometry3D.get_closest_point_to_segment(p, a, b); best = minf(best, p.distance_to(q) - m)
	if OS.has_environment("LS_GAP"): gap = minf(gap, best); gapd = dist
	if "wpn" in atk.bones or SHORT.get(key, "").contains(str(atk.clip)) or boss and t / alen > (float(atk.t0) + float(atk.t1)) * .5: best = minf(best, dist - float(atk.reach) * sc * .92) if face.dot(dir) > .72 and not (atk.get("dir") == "h" and b.y - pl.pos.y < 1.05) else best
	if best < 0.0:
		struck = true; var r: String = pl.hurt(dmg * float(atk.dmg), mid(), self, true); count(_ak(), 1)
		if r == "parry": parried(2)
		if r == "hit" and "frost" in affix: pl.chill = 2.5
func n01() -> float: return st.n / 100.0
func parried(lv: int) -> void:
	st.fx.sparks(Game.player.blade_mid(), Color(1, .85, .5), Vector3.UP, 7.0, .06, .45); poise -= 3.0 if lv == 1 else 6.0 * (1.4 if Save.has_charm("parry") else 1.0); shield = 0.0; charge = 0.0; mat.set_shader_parameter("charge", 0.0); st.free_token(self); show_t = 4.0
	if Game.perk() == "encore": Game.buff = 4.0
	if poise <= 0 or (lv >= 2 and not guard): stagger()
	else: state = HURT; t = -.25; play("hit", .8, .05); acd = 1.0
func stagger() -> void:
	state = STAGGER; t = 0.0; poise = 0.0; play("stagger", 1.0 if not boss else .75, .08); Sfx.at("stagger", mid(), 0); st.fx.flash(mid(), 2.2 * sc, Color(1, .8, .4), .3); charge = 0.0; mat.set_shader_parameter("charge", 0.0); mat.set_shader_parameter("rim", 1.6); show_t = 5.0; st.free_token(self)
func _breath(dt: float, dist: float, dir: Vector3) -> void:
	var p: Vector3 = _bones()[0]; var f := (Vector3(sin(yaw), 0, cos(yaw)) + Vector3.DOWN * clampf(p.y / float(atk.reach) / sc, 0, .5)).normalized(); _face(Game.player.pos, .9, dt)
	if fr % 3 == 0: st.fx.sparks(p, Color(1, .45, .12), f, float(atk.reach) * sc * 2.6, .5 * sc, .45, 1.0, 16.0)
	if not fired: fired = true; Sfx.at("shot_fire", p, 4, .7); aff_t = 0.0
	stagv -= dt
	if stagv <= 0 and dist < float(atk.reach) * sc and Vector3(sin(yaw), 0, cos(yaw)).dot(dir) > .82: stagv = .32; Game.player.hurt(dmg * .5, p, self, false); count("breath", 1)
func _cast() -> void:
	var pl = Game.player; var p: Vector3 = _bones()[0]; var kd: String = atk.get("shot", "star") if atk.get("shot") != null else "star"; var n := int(atk.get("n", 1) if atk.get("n") != null else 1); var dm := dmg * float(atk.dmg) * .8; Sfx.voice(d.voice, "roar" if boss else "hurt", p, 0 if boss else -6)
	match atk.kind:
		"shot":
			var aim: Vector3 = (pl.head() - Vector3.UP * .35 - p).normalized(); if n >= 7 and phase >= 1: n += 3
			for i in n:
				var a := 0.0 if n == 1 else (i - (n - 1) * .5) * (.17 if n <= 5 else .20); var v := aim.rotated(Vector3.UP, a); st.shots.fire(p, v, kd, dm * (1.0 if n < 4 else .75), self, 0.0 if n < 7 else absf(i - (n - 1) * .5) * .05)
		"erupt":
			for i in n: var o := Vector3.ZERO if i == 0 else Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)).normalized() * randf_range(1.8, 5.5); st.shots.erupt(pl.pos + o, 1.25 if kd != "bolt" else 1.05, 1.05 + i * .12, dm, kd, self)
		"wave":
			for i in n: st.shots.wave(position, float(atk.reach), 6.0, dm, Fx_col(kd), self, i * .75)
static func Fx_col(k: String) -> Color: return Shots.COL.get(k, Color(1, .6, .3))
func _burrow(dt: float, dist: float, dir: Vector3) -> void:
	var h := float(d.height) * sc * 1.15; var vis: Node3D = get_child(0); charge = 0.0
	if t < .9: vis.position.y = -h * smoothstep(0.0, .9, t)
	elif t < 2.6 and dist > 3.2:
		_move(dir, 7.5, dt); vis.position.y = -h
		if fr % 5 == 0: st.fx.sparks(position + Vector3.UP * .1, Color(.9, .75, .45), Vector3.UP, 4.0, .22, .6)
	elif t < 90.0:
		if t < 80.0: t = 80.0; st.shots.erupt(position, 1.9, .7, dmg, "sand", self)
		if t > 80.7: vis.position.y = -h * (1.0 - smoothstep(80.7, 81.4, t)); _face(Game.player.pos, 6.0, dt)
		if t > 81.4: vis.position.y = 0.0; state = CHASE; t = 0.0; acd = .6; play("idle")
## Special traits of the ninety floor guardians.
func _affix(dt: float, dist: float, dir: Vector3) -> void:
	aff_t -= dt; var f := hp / mhp; var pl = Game.player
	if boss:
		var np := 2 if f < .30 else (1 if f < .62 else 0)
		if np > phase and state in [CHASE, HURT]: phase = np; state = WAKE; t = 0.0; play("roar"); poise = mpoise; Sfx.voice(d.voice, "roar", mid(), 4, .75); st.shots.wave(position, 12.0, 7.0, dmg * .4, Color(1, .5, .25), self); st.phase_up(self); mat.set_shader_parameter("emis_mul", 2.2 + 1.3 * phase); mat.set_shader_parameter("rim", .5 + .3 * phase)
		return
	if "regen" in affix and quiet > 3.0: hp = minf(mhp, hp + mhp * .02 * dt)
	if "shield" in affix and shield <= 0 and state != STAGGER: shield -= dt; if shield < -11.0: shield = 1.0; st.fx.flash(mid(), 2.4, Color(.4, .7, 1), .4)
	if "shield" in affix: mat.set_shader_parameter("rim_col", Color(.35, .65, 1.6) if shield > 0 else Color(1, .7, .4)); mat.set_shader_parameter("rim", 2.4 if shield > 0 else .5)
	if "frenzy" in affix and f < .35 and phase < 2: phase = 2; spd *= 1.25; mat.set_shader_parameter("tint", Color(1, .3, .15)); mat.set_shader_parameter("tint_amt", .45); Sfx.voice(d.voice, "roar", mid(), 2, .8)
	if "summon" in affix and summoned < 2 and f < [.68, .34][summoned]: summoned += 1; st.reinforce(self, 2 + st.n / 50)
	if aff_t > 0 or dist > 18: return
	aff_t = randf_range(4.2, 6.0) if f > .4 else randf_range(3.0, 4.4)
	if "storm" in affix: for i in 3: st.shots.erupt(pl.pos + Vector3(randf_range(-2.4, 2.4), 0, randf_range(-2.4, 2.4)) * (0.0 if i == 0 else 1.0), 1.0, 1.1 + .2 * i, dmg * .8, "bolt", self)
	elif "volley" in affix: for i in 3: st.shots.fire(mid(), (pl.head() - Vector3.UP * .3 - mid()).normalized().rotated(Vector3.UP, (i - 1) * .16), {0: "seed", 1: "shard", 2: "page", 3: "feather", 4: "dust", 5: "ice", 6: "fire", 7: "shard", 8: "note", 9: "star"}[int(Db.fl(st.n).biome)] if st.n > 0 else "star", dmg * .6, self, .12 * i)
	elif "blink" in affix and state == CHASE and dist > 1.5:
		var q: Vector3 = pl.pos - dir.rotated(Vector3.UP, randf_range(-.9, .9)) * -1.0 * (1.6 + float(d.radius) * sc); q = bk.push(q, float(d.radius) * sc)
		if bk.sees(pl.pos, q): st.fx.flash(mid(), 2.6, Color(.55, .35, 1), .3); st.fx.sparks(mid(), Color(.6, .4, 1)); position = Vector3(q.x, bk.ground(q.x, q.z), q.z); st.fx.flash(mid(), 2.6, Color(.55, .35, 1), .35); Sfx.at("shot_star", position, -2, .7); acd = maxf(acd, .45); _face(pl.pos, 99.0, 1.0)
	elif "quake" in affix and dist < 9: st.shots.wave(position, 10.0, 5.5, dmg * .6, Color(1, .6, .3), self)
	elif "fire" in affix: st.shots.erupt(pl.pos, 1.3, 1.2, dmg * .7, "fire", self)
	elif "leaper" in affix and state == CHASE and dist > 3.0:
		for a in d.attacks: if a.kind == "leap" or a.clip == "attack3": var b: Dictionary = a.duplicate(); b.leap = 6.0; _begin(b); break
## Returns the damage really dealt. kind: 0 blade, 1 art, 2 shot
func damage(a: float, p: Vector3, weak: bool, crit: bool, kind := 0, pd := 1.0) -> float:
	if state == DEAD or state == SPAWN and t < .5: return 0.0
	quiet = 0.0; show_t = 5.0
	if state == IDLE and not dummy: state = CHASE; acd = .8; st.alarm(self)
	var v := a * randf_range(.93, 1.07)
	if weak: v *= 1.7
	elif armor > 0 and kind == 0: v *= 1.0 - armor
	if crit: v *= 1.8
	if state == STAGGER: v *= 1.6
	if shield > 0:
		if weak or kind == 1: shield = 0.0; st.fx.flash(p, 1.6, Color(.4, .7, 1), .3); Sfx.at("crystal_break", p, -4, 1.4)
		else: v *= .2
	if not dummy: hp -= v
	lag = maxf(lag, (hp + v) / mhp); fl = 1.0; stop = .05 if kind == 0 else .08; poise -= pd * (1.6 if weak else 1.0); st.fx.number(p, v, 2 if state == STAGGER else (1 if weak or crit else 0)); Game.run.dealt = float(Game.run.get("dealt", 0.0)) + v
	if "thorns" in affix and kind == 0 and not weak and state != STAGGER and randf() < .35: Game.player.sting(dmg * .12); st.fx.sparks(p, Color(.6, .9, .3), Vector3.UP, 4.0)
	if hp <= 0 and not dummy: _die(); return v
	if poise <= 0 and state != STAGGER and not dummy: stagger()
	elif not guard and flinch <= 0 and state != STAGGER and not (state == ATTACK and t / alen > float(atk.t0) * .55): state = HURT if not dummy else IDLE; t = 0.0; flinch = 1.5 + 1.5 * n01(); play("hit", 1.2, .04); charge = 0.0; mat.set_shader_parameter("charge", 0.0); st.free_token(self); var b: Vector3 = position - Game.player.pos; b.y = 0; _move(b.normalized(), 1.0, .22)
	if randf() < .3: Sfx.voice(d.voice, "hurt", mid(), -7, 1.0 / sqrt(sc))
	return v
func _die() -> void:
	state = DEAD; t = 0.0; hp = 0.0; an.speed_scale = 1.0; play("death", 1.15 if not boss else .8, .08); stop = 0.0; bar.visible = false; charge = 0.0; mat.set_shader_parameter("charge", 0.0); st.free_token(self); Sfx.at("die", mid(), 0 if not guard else 5, 1.1 if not guard else .7); Sfx.voice(d.voice, "roar", mid(), -6, 1.15 if not guard else .75)
	if tag: tag.visible = false
	st.fx.sparks(mid(), Color(1, .6, .25), Vector3.UP, 5.0 * sc, .14 * sc, 1.2, 1.5); st.slain(self)
func _bars(dt: float, dist: float) -> void:
	var on := state != DEAD and state != SPAWN and not dummy and (show_t > 0 or (guard and state != IDLE)); bar.visible = on
	if tag: tag.visible = on
	if on: lag = move_toward(lag, hp / mhp, dt * .5); bmat.set_shader_parameter("a", hp / mhp); bmat.set_shader_parameter("a_lag", lag); var k := clampf(dist * .22, .8, 3.5); bar.scale = Vector3.ONE * k; bmat.set_shader_parameter("ca", Color(1, .75, .3) if state == STAGGER else (Color(.4, .65, 1) if shield > 0 else Color(.95, .25, .18)))
	if on and tag: tag.scale = bar.scale; tag.position.y = bar.position.y + .18 * bar.scale.x
