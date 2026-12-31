class_name Shots extends Node3D
## Projectiles, danger circles, shock waves and the player's sword arts.
const COL := {"seed": Color(.62, .9, .3), "shard": Color(.6, .9, 1), "page": Color(.95, .85, .6), "ink": Color(.35, .4, 1), "feather": Color(.95, .75, .45), "dust": Color(.85, .6, 1), "spore": Color(.4, 1, .85), "ice": Color(.6, .9, 1), "fire": Color(1, .42, .1), "lava": Color(1, .35, .05), "venom": Color(.75, 1, .3), "note": Color(1, .3, .45), "star": Color(.6, .72, 1), "starfall": Color(.7, .8, 1), "bell": Color(.65, .85, 1), "bolt": Color(.75, .85, 1), "root": Color(.55, .7, .25), "tentacle": Color(.35, .45, .9), "crystal": Color(.65, .9, 1), "shroom": Color(.45, .95, .9), "spot": Color(1, .85, .5), "sand": Color(.95, .8, .45), "ember": Color(1, .6, .2)}
const SND := {"ink": "shot_ink", "spore": "shot_ink", "venom": "shot_ink", "fire": "shot_fire", "ice": "shot_ice", "shard": "shot_ice", "star": "shot_star", "note": "shot_star"}
var st; var proj := []; var haz := []; var wav := []; var pool := []; var sph: SphereMesh; var cone: CylinderMesh; var plane: PlaneMesh; var cmat := {}; var arc: ArrayMesh; var later := []
func _init() -> void:
	sph = SphereMesh.new(); sph.radius = .5; sph.height = 1.0; sph.radial_segments = 10; sph.rings = 5; cone = CylinderMesh.new(); cone.top_radius = 0.0; cone.bottom_radius = .5; cone.height = 1.0; cone.radial_segments = 6; cone.rings = 1; plane = PlaneMesh.new(); plane.size = Vector2(2, 2)
	arc = ArrayMesh.new(); var v := PackedVector3Array(); var u := PackedVector2Array(); var c := PackedColorArray()
	for i in 17: var a := lerpf(-1.15, 1.15, i / 16.0); var w := cos(a * 1.35) * .34; v.append(Vector3(sin(a), 0, cos(a) - .6)); v.append(Vector3(sin(a) * (1 - w), 0, cos(a) * (1 - w) - .6)); u.append(Vector2(i / 16.0, 1)); u.append(Vector2(i / 16.0, 0)); c.append(Color(1, 1, 1, 1)); c.append(Color(1, 1, 1, .2))
	var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[Mesh.ARRAY_VERTEX] = v; ar[Mesh.ARRAY_TEX_UV] = u; ar[Mesh.ARRAY_COLOR] = c; arc.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLE_STRIP, ar)
func core(c: Color) -> StandardMaterial3D:
	var k := c.to_html()
	if not cmat.has(k): var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = c.lerp(Color.WHITE, .55); m.disable_fog = true; cmat[k] = m
	return cmat[k]
func _node(me: Mesh, m: Material) -> MeshInstance3D: var n := MeshInstance3D.new(); n.mesh = me; n.material_override = m; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(n); return n
func fire(p: Vector3, dir: Vector3, kind: String, dm: float, src, delay := 0.0, mine := false) -> void:
	if proj.size() > 60: return
	if delay > 0: later.append([delay, _late_fire.bind(p, dir, kind, dm, weakref(src), mine)]); return
	var c: Color = COL.get(kind, Color(1, .6, .3)); var big := 1.35 if src and src.boss else 1.0; var n := _node(sph, core(c)); var flat := kind in ["page", "feather", "shard", "ice", "note"]; n.scale = Vector3(.10, .10, .30) * big if flat else Vector3(.17, .17, .20) * big; n.position = p; n.add_child(Fx.halo(Vector3.ZERO, 1.0, c, .9)); (n.get_child(0) as Node3D).top_level = true; (n.get_child(0) as Node3D).scale = Vector3.ONE * .85 * big
	var sp: float = 11.0 if mine else {"dust": 4.2, "spore": 4.5, "ink": 6.5, "seed": 7.0, "feather": 9.5, "star": 7.5, "note": 6.5, "page": 6.0}.get(kind, 7.0); proj.append({"n": n, "v": dir * sp, "life": 4.0 if mine else 5.5, "r": .22 * big, "dm": dm, "mine": mine, "c": c, "src": src, "kind": kind, "t": 0.0, "hit": []}); Sfx.at(SND.get(kind, "shot"), p, -5)
	if dir.length() > .1: n.look_at(p + dir, Vector3.UP if absf(dir.y) < .95 else Vector3.RIGHT)
func _late_fire(p: Vector3, dir: Vector3, kind: String, dm: float, w: WeakRef, mine: bool) -> void: if w.get_ref(): fire(p, dir, kind, dm, w.get_ref(), 0.0, mine)
func _late_wave(p: Vector3, mx: float, sp: float, dm: float, c: Color, w: WeakRef) -> void: if w.get_ref(): wave(p, mx, sp, dm, c, w.get_ref())
func erupt(p: Vector3, r: float, delay: float, dm: float, kind: String, src, mine := false) -> void:
	p.y = st.bk.ground(p.x, p.z)
	if haz.size() > 24 or st.bk.clear(p.x, p.z) < -.6: return
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/ring.gdshader"); var c: Color = COL.get(kind, Color(1, .5, .2)); m.set_shader_parameter("mode", 1); m.set_shader_parameter("col", c if mine else c.lerp(Color(1, .3, .1), .45)); var n := _node(plane, m); n.position = p + Vector3.UP * .07; n.scale = Vector3.ONE * r; haz.append({"n": n, "m": m, "p": p, "r": r, "t": 0.0, "d": delay, "dm": dm, "k": kind, "src": src, "mine": mine})
func wave(p: Vector3, mx: float, sp: float, dm: float, c: Color, src, delay := 0.0) -> void:
	if delay > 0: later.append([delay, _late_wave.bind(p, mx, sp, dm, c, weakref(src))]); return
	p.y = st.bk.ground(p.x, p.z); var m := ShaderMaterial.new(); m.shader = load("res://shaders/ring.gdshader"); m.set_shader_parameter("col", c); m.set_shader_parameter("k", 0.0); var n := _node(plane, m); n.position = p + Vector3.UP * .22; wav.append({"n": n, "m": m, "p": p, "r": .6, "mx": mx, "v": sp, "dm": dm, "hit": false, "src": src}); Sfx.at("quake", p, -4, 1.2)
## Instant blow around a point.
func blast(p: Vector3, r: float, dm: float, src) -> void:
	st.fx.ring(p, r * 1.25, Color(1, .6, .3), .5); st.fx.sparks(p + Vector3.UP * .2, Color(.9, .75, .55), Vector3.UP, 6.0, .16, .8); Sfx.at("quake", p, 2); var pl = Game.player; var q: Vector3 = pl.pos - p; q.y = 0
	if q.length() < r: src.count("slam", 1); var res: String = pl.hurt(dm, p + Vector3.UP, src, true); if res == "parry": src.parried(2)
	if q.length() < 14: pl.rumble(.5, .25)
func _burst(h: Dictionary) -> void:
	var c: Color = COL.get(h.k, Color(1, .5, .2)); var en: bool = h.k in ["fire", "lava", "starfall", "bolt", "spot", "star", "note", "bell", "ember"]; var r: float = h.r
	if en:
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/pillar.gdshader"); m.set_shader_parameter("col", c); var cy := CylinderMesh.new(); cy.top_radius = r * .55; cy.bottom_radius = r * .85; cy.height = 1.0; cy.radial_segments = 14; cy.cap_top = false; cy.cap_bottom = false; var n := _node(cy, m); var hh := 9.0 if h.k in ["bolt", "starfall", "spot"] else 3.4; n.position = h.p + Vector3.UP * hh * .5; n.scale.y = hh; var w := create_tween(); w.tween_method(func(v: float): m.set_shader_parameter("k", v), 0.0, 1.0, .55); w.tween_callback(n.queue_free); Sfx.at("thunder" if h.k == "bolt" else "explode", h.p, -5)
	else:
		for i in 6: var a := i * 1.05 + randf(); var n := _node(cone, solid(c, h.k)); var o := Vector3(sin(a), 0, cos(a)) * r * (.12 if i == 0 else .55); var hh := randf_range(1.0, 1.9) * r * (1.25 if i == 0 else .8); n.position = h.p + o + Vector3.DOWN * hh; n.scale = Vector3(.42 * r, hh, .42 * r); n.rotation = Vector3(o.z, randf() * 6, -o.x) * .45; var w := create_tween(); w.tween_property(n, "position:y", h.p.y + hh * .42, .10).set_ease(Tween.EASE_OUT); w.tween_interval(.5); w.tween_property(n, "position:y", h.p.y - hh, .35).set_ease(Tween.EASE_IN); w.tween_callback(n.queue_free)
		Sfx.at("impact" if h.k != "crystal" else "crystal_break", h.p, -3)
	st.fx.sparks(h.p + Vector3.UP * .3, c, Vector3.UP, 7.0, .13, .7); st.fx.ring(h.p, r * 1.4, c, .4)
func solid(c: Color, k: String) -> Material:
	if not cmat.has(k): var m := StandardMaterial3D.new(); m.albedo_color = c * .55; m.roughness = .25 if k == "crystal" else .8; m.emission_enabled = true; m.emission = c * (.5 if k in ["crystal", "shroom"] else .12); m.rim_enabled = true; m.rim = .6; m.normal_enabled = true; m.normal_texture = Mats.env_tex("rock_face", "n"); m.uv1_triplanar = true; cmat[k] = m
	return cmat[k]
func clear_enemy() -> void:
	for a in [proj, haz, wav]: for q in a: if not q.get("mine", false): q.n.queue_free()
	proj = proj.filter(func(q): return q.mine); haz = haz.filter(func(q): return q.mine); wav.clear(); later.clear()
func tick(dt: float) -> void:
	var pl = Game.player; var head: Vector3 = pl.head(); var feet: Vector3 = pl.pos
	var due := []
	for q in later: q[0] -= dt; if q[0] <= 0: due.append(q[1])
	later = later.filter(func(q): return q[0] > 0)
	for cb: Callable in due: cb.call()
	for i in range(proj.size() - 1, -1, -1):
		if i >= proj.size(): continue   # a guardian died inside this loop and cleared the list
		var q: Dictionary = proj[i]; var n: MeshInstance3D = q.n; q.life -= dt; q.t += dt; var o := n.position; var gone: bool = q.life <= 0
		if not q.mine and q.kind in ["dust", "spore", "star"] and q.t < 1.6: var want: Vector3 = (head - Vector3.UP * .4 - o).normalized() * q.v.length(); q.v = q.v.lerp(want, dt * 1.1)
		var p: Vector3 = o + q.v * dt; n.position = p; (n.get_child(0) as Node3D).global_position = p
		if q.has("arc"): n.scale = Vector3.ONE * (1.0 + q.t * 1.2); if q.t > .75: gone = true
		if not q.mine:
			var c := Geometry3D.get_closest_point_to_segment(p, feet + Vector3.UP * .2, head)
			if p.distance_to(head) < 3.0 and pl.cut_shot(p, q): _send_back(q); st.fx.sparks(p, q.c, Vector3.UP, 5.0); continue
			if c.distance_to(p) < q.r + .20:
				gone = true
				if q.src and is_instance_valid(q.src): q.src.count("shot", 1)
				var res: String = pl.hurt(q.dm, o, q.src if is_instance_valid(q.src) else null, false); if res == "parry" or res == "block" and randf() < .35: _send_back(q); gone = false
		else:
			for m: Monster in st.mons:
				if not m.alive() or m in q.hit or m.position.distance_to(p) > 2.0 + float(m.d.height) * m.sc + q.r: continue
				var ok := false; var wk := false
				for h in m.hits(): if Geometry3D.get_closest_point_to_segment(p, h[0], h[1]).distance_to(p) < h[2] + q.r: ok = true; wk = wk or h[3]
				if ok: q.hit.append(m); m.damage(q.dm, p, wk and not q.has("arc"), randf() < Game.crit(), 1 if q.has("arc") else 2, 4.0 if q.has("arc") else 1.0); st.fx.sparks(p, q.c, Vector3.UP, 5.0); st.fx.flash(p, .9, q.c); Sfx.at("impact", p, -5); if not q.has("arc"): gone = true; break
			if not gone: gone = st.touch(p, q.r + .25, q.dm, true) and not q.has("arc")
		if not gone and (st.bk.clear(p.x, p.z) < -.35 and p.y < st.bk.ground(p.x, p.z) + 3.0 or p.y < st.bk.ground(p.x, p.z) - .1): gone = true; st.fx.sparks(p, q.c, Vector3.UP, 3.0)
		if gone: n.queue_free(); proj.erase(q)
	for i in range(haz.size() - 1, -1, -1):
		if i >= haz.size(): continue
		var h: Dictionary = haz[i]; h.t += dt; h.m.set_shader_parameter("k", clampf(h.t / h.d, 0.0, 1.0))
		if h.t < h.d: continue
		_burst(h); h.n.queue_free(); haz.erase(h)
		if h.mine:
			for m: Monster in st.mons: if m.alive() and Vector2(m.position.x - h.p.x, m.position.z - h.p.z).length() < h.r + float(m.d.radius) * m.sc and not m in h.src: h.src.append(m); m.damage(h.dm, m.mid(), false, randf() < Game.crit(), 1, 6.0)
			st.touch(h.p + Vector3.UP * .5, h.r, h.dm, true)
		else:
			var e: Vector3 = feet - h.p; e.y = 0
			if e.length() < h.r + .12:
				if h.src and is_instance_valid(h.src): h.src.count("erupt", 1)
				pl.hurt(h.dm, h.p, null, false)
	for i in range(wav.size() - 1, -1, -1):
		if i >= wav.size(): continue
		var w: Dictionary = wav[i]; w.r += w.v * dt; w.n.scale = Vector3.ONE * w.r; w.m.set_shader_parameter("k", clampf(w.r / w.mx, 0, 1) * .85); var e: Vector3 = feet - w.p; e.y = 0
		if not w.hit and absf(e.length() - w.r * .93) < .32:
			w.hit = true
			if is_instance_valid(w.src): w.src.count("wave", 1)
			pl.hurt(w.dm, w.p + Vector3.UP * .8, w.src if is_instance_valid(w.src) else null, false)
		if w.r >= w.mx: w.n.queue_free(); wav.remove_at(i)
func _send_back(q: Dictionary) -> void:
	q.mine = true; q.life = 3.0; q.dm = maxf(q.dm, Game.attack() * 1.5); var d: Vector3 = -q.v.normalized()
	if q.src and is_instance_valid(q.src) and q.src.alive(): d = (q.src.mid() - q.n.position).normalized()
	q.v = d * 15.0; Sfx.at("parry", q.n.position, -4, 1.3)
## Sword arts. dir = where the player looks, k = h/v/t/u
func art(k: String, p: Vector3, dir: Vector3) -> void:
	var a: Array = Db.ARTS[k]; var dm := Game.attack() * float(a[3]) * (1.25 if Save.has_charm("burst") else 1.0); var c: Color = a[4]; var f := Vector3(dir.x, 0, dir.z).normalized()
	match k:
		"h": var m := ShaderMaterial.new(); m.shader = load("res://shaders/trail.gdshader"); m.set_shader_parameter("col", c); m.set_shader_parameter("power", 2.2); var n := _node(arc, m); n.position = p + dir * .6; n.add_child(Fx.halo(Vector3.ZERO, 2.0, c, .5)); n.look_at(n.position - dir, Vector3.UP); proj.append({"n": n, "v": dir * 15.0, "life": 1.0, "r": .85, "dm": dm, "mine": true, "c": c, "src": null, "kind": "ember", "t": 0.0, "hit": [], "arc": true}); Sfx.at("art1", p, 2)
		"v": Sfx.at("art2", p, 2); var seen := []; for i in 6: erupt(Game.player.pos + f * (1.3 + i * 1.25), 1.15, .06 + i * .07, dm, "fire", seen, true)
		"t":
			Sfx.at("art3", p, 2); var a0: Vector3 = Game.player.pos; Game.player.lunge(f, 5.0, .22); st.fx.flash(p, 2.0, c, .3)
			for m: Monster in st.mons: var q := Geometry3D.get_closest_point_to_segment(m.position, a0, a0 + f * 6.2); if m.alive() and Vector2(q.x - m.position.x, q.z - m.position.z).length() < .9 + float(m.d.radius) * m.sc: m.damage(dm, m.mid(), true, randf() < Game.crit(), 1, 5.0); st.fx.flash(m.mid(), 1.6, c, .3)
			for i in 5: st.touch(a0 + f * (1.2 + i) + Vector3.UP * .8, .9, dm, true)
		"u":
			Sfx.at("art4", p, 3); var g: Vector3 = Game.player.pos; st.fx.ring(g, 4.4, c, .6); st.fx.ring(g, 3.0, Color(1, .95, .7), .45); st.fx.flash(g + Vector3.UP, 5.0, c, .35); Game.heal(Game.max_hp() * .15)
			for i in 8: var o := Vector3(sin(i * .785), 0, cos(i * .785)); st.fx.sparks(g + o * 1.8 + Vector3.UP * .3, c, o + Vector3.UP * .8, 6.0, .13, .8)
			for m: Monster in st.mons: if m.alive() and (m.position - g).length() < 3.9 + float(m.d.radius) * m.sc: m.damage(dm, m.mid(), false, randf() < Game.crit(), 1, 6.0)
			st.touch(g + Vector3.UP * .5, 3.8, dm, true)
			for q in proj: if not q.mine and (q.n.position - g).length() < 5.0: _send_back(q)
