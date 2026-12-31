extends Node
## Plays the game by itself in flat mode so every floor can be proven to be finishable.
## godot --headless --path . --fixed-fps 30 -- bot floors=1,2,3 [lv=auto]
var opts: PackedStringArray; var pl: Player; var list := []; var i := -1; var t := 0.0; var react := 0.0; var res := []; var stuck := 0.0; var lp := Vector3.ZERO; var side := 1.0; var hits := {}; var sees := 0.0; var skill := .55
func _ready() -> void:
	process_priority = -10; pl = Game.player; Save.d = Save.DEF.duplicate(true)
	for a in opts:
		if a.begins_with("floors="): list = Array(a.substr(7).split(",")).map(func(s): return int(s))
		if a.begins_with("skill="): skill = float(a.substr(6))
	_next()
func gear_for(n: int) -> void:
	var s := 1
	for k in 12: if int(Db.SWORDS[k][1]) < n: s = k + 1
	Save.d.sword = s; Save.d.swords = {"1": 0}; Save.d.swords[str(s)] = clampi((n % 10) / 3, 0, 3); Save.d.lv = maxi(1, int(n * .93)); Save.d.cleared = n - 1; Save.d.worn = ["heart", "edge", "guard"].slice(0, clampi(n / 12, 0, 3)); pl.equip(); Game.refill(); Game.ep = 60
func _next() -> void:
	i += 1
	if i >= list.size():
		var ks := Monster.tally.keys(); ks.sort()
		for k in ks: print("T ", k, " ", Monster.tally[k][0], " ", Monster.tally[k][1])
		print("BOT DONE ", res.size(), " ok ", res.filter(func(r): return r).size()); get_tree().quit(); return
	gear_for(list[i]); t = 0.0; hits = {}; await Game.main.travel(list[i])
func _process(dt: float) -> void:
	var st: Stage = Game.stage; var c := pl.ctrl
	if st == null or pl.frozen or Game.main.busy: return
	t += dt; c.move = Vector2.ZERO; c.ward = false; c.dash = false; c.swing = false; c.shoot = false; c.flask = false
	if st.lit_t > 3.6: _report(st, true); return
	if t > 900: _report(st, false); return
	if Game.hp < Game.max_hp() * .4 and Game.flasks > 0 and pl.drink <= 0: c.flask = true
	var tg: Monster = null; var bd := 15.0
	for m: Monster in st.mons:
		if not m.alive() or m.state == Monster.SPAWN or m.state == Monster.IDLE and m.position.distance_to(pl.pos) > 9: continue
		var d := m.position.distance_to(pl.pos)
		if d < bd and st.bk.sees(pl.pos, m.position): bd = d; tg = m
	react -= dt; var look_at := Vector3.ZERO
	if tg:
		var r := float(tg.d.radius) * tg.sc; look_at = tg.mid(); var bw := 1e9   # aim at the nearest body part
		for h in tg.hits(): var mid: Vector3 = (h[0] + h[1]) * .5; var dd := mid.distance_to(pl.head()) - (.35 if h[3] else 0.0); if dd < bw: bw = dd; look_at = mid
		var near := bw < 1.55
		if near and pl.sw_t < 0 or near and pl.sw_t > .9: c.swing = true
		if not near: c.move = Vector2(0, 1)
		elif bd < r + .5: c.move = Vector2(.3 * side, -.6)
		else: c.move = Vector2(.35 * side, 0)
		for m: Monster in st.mons:
			if m.state == Monster.ATTACK and m.position.distance_to(pl.pos) < float(m.atk.reach) * m.sc + 1.5 and m.t / m.alen > float(m.atk.t0) - .16 and m.t / m.alen < float(m.atk.t1) and react < 0:
				react = .8; var roll := randf() / maxf(skill, .001)
				if roll < .5: c.dash = true; c.move = Vector2(side, -.3)
				elif roll < 1.0: ward_until = t + .5
		if randf() < dt * .3: side = -side
		if Game.ep > 45 and near and pl.art_cd <= 0 and randf() < dt * .5 and st.n >= 3: pl._release(["h", "v", "t", "u"].pick_random())
		if not near and bd > 4 and Game.ep > 40 and pl.shot_cd <= 0 and randf() < dt: c.shoot = true
	else:
		var p := Vector3.INF; var k := st.goal_k()
		if st.phase == 3: p = st.lamp
		elif k >= 0 and st.phase == 0 and k < st.nodes.size():
			var nd: Dictionary = st.nodes[k]
			for f in st.fires: if f.nd == nd and not f.on: p = f.p
			for q in st.crystals: if q.nd == nd and q.hp > 0 and q.p.distance_to(pl.pos) < 14 and p == Vector3.INF: p = q.p + Vector3.UP
		if p != Vector3.INF and Vector2(p.x - pl.pos.x, p.z - pl.pos.z).length() < (14 if st.phase != 3 else 60) and st.bk.sees(pl.pos, pl.pos.move_toward(p, maxf(0.0, pl.pos.distance_to(p) - (2.2 if st.phase != 3 else 3.4)))):
			look_at = p if p.y > pl.pos.y + .3 else p + Vector3.UP; var d := Vector2(p.x - pl.pos.x, p.z - pl.pos.z).length()
			if d > (1.5 if st.phase != 3 else 1.0): c.move = Vector2(0, 1)
			if d < 3.4 and pl.sw_t < 0: c.swing = true
		elif k >= 0:
			var d2: Vector2 = st.bk.nav_dir(k, pl.pos.x, pl.pos.z); look_at = pl.head() + Vector3(d2.x, 0, d2.y); c.move = Vector2(0, 1)
			if d2 == Vector2.ZERO: var nd3: Vector3 = st.nodes[k].p if k < st.nodes.size() else st.v3(st.bk.hd.guard.p); look_at = nd3 + Vector3.UP * 1.6; c.move = Vector2(0, 1) if pl.pos.distance_to(nd3) > 1.5 else Vector2.ZERO
	if t < ward_until: c.ward = true
	if look_at != Vector3.ZERO: var e := look_at - pl.head(); pl.yaw = rotate_toward(pl.yaw, atan2(-e.x, -e.z), dt * 7.0); pl.pitch = move_toward(pl.pitch, clampf(atan2(e.y, Vector2(e.x, e.z).length()), -1.2, 1.2), dt * 5.0)
	stuck = stuck + dt if pl.pos.distance_to(lp) < .02 and c.move != Vector2.ZERO else 0.0; lp = pl.pos
	if stuck > 1.0: c.move = Vector2(side, randf_range(-1, 1)); if stuck > 2.0: side = -side; stuck = .6
var ward_until := 0.0
func _report(st: Stage, ok: bool) -> void:
	var r := Game.run; res.append(ok); var where := ""
	if not ok: where = " STUCK phase %d nodes %s pos %s mons %s" % [st.phase, st.nodes.map(func(q): return [q.role, q.state, q.live.size()]), pl.pos, st.mons.map(func(m): return "%s/%d" % [m.key, m.state])]
	print("F%03d %s %s t=%d kills=%d deaths=%d taken=%.1f parry=%d lv=%d ash=%d xp=%d%s" % [st.n, "OK " if ok else "FAIL", st.info.guard, int(r.get("t", 0)), int(r.get("kills", 0)), int(r.get("deaths", 0)), float(r.get("taken", 0)) / Game.max_hp(), int(r.get("parry", 0)), int(Save.d.lv), int(r.get("ash", 0)), int(r.get("xp", 0)), where]); Game.stage.lit_t = -5.0; Game.stage.phase = 4; t = -99.0; _next()
