extends Node
## 스트리밍: 건물 LOD, 층/방 켜고 끄기, 자동문, 승강기, 노출. 매 프레임 조금씩 나눠서 한다.
var W; var I; var w; var jobs: Array[Callable] = []; var t_b := 0.; var t_f := 0.; var last := Vector3(1e9, 0, 0); var expo := .64; var act := {}; var cabs := {}; var tall := {}; var spd := 0.; var sfx = null; var dirty := false; var q := 1.; var nd := []; var nt := 0.; var look := Vector2(0, 1)
const OPEN := [1.5, 1.55, 1.6, 2.7, 0.]
func setup(world, walk):
	W = world; I = W.inner; w = walk; W.pk.mouths(w.N.get("mouths", [])); w.cabdoor = func(b, e, k): var c = cabs.get("%s:%d" % [b, e]); return c != null and c.k == k and c.t > .75
	for b in I.bld:
		for F in I.bld[b].floors.values():
			for h in F.halls: if float(I.mod[h.m].H) > float(I.info[b].H) + .6: tall[b] = true
func g3(p: Vector2, z: float) -> Vector3: return Vector3(p.x, z, -p.y)
func tick(head: Vector3, dt: float):
	var p2: Vector2 = w.p; var pos := g3(p2, w.foot); var ins: bool = w.mode != w.OUT
	doors(p2, dt); lift(p2, dt); t_b -= dt; t_f -= dt
	if W.pk.tick(p2, w.low): W.props.under(head, q)
	if t_b <= 0.: t_b = .2; buildings(head, ins); W.groundlod(head, .6 + .4 * q)
	if t_f <= 0.: t_f = .12; floors(p2, pos, ins)
	W.trees.want(head, (.55 if ins else 1.) * q)
	if W.props: W.props.want(head, (.6 if ins else 1.) * q)
	var to := 1.7 if ins else (1.35 if w.low else eye(p2)); expo += (to - expo) * (1. - exp(-dt * 2.6))
	if absf(to - expo) > .002: RenderingServer.global_shader_parameter_set("g_exposure", expo)
	drain(1.8 if spd < .5 else 2.4)
func bright(p: Vector2) -> float:                # 밝기 지도(4 m 격자)의 밝기 제곱근
	var e: PackedByteArray = w.N.ex; var x := clampf((p.x + 560.) / 4. - .5, 0., 278.99); var y := clampf((560. - p.y) / 4. - .5, 0., 248.99); var i := int(y) * 280 + int(x); var a := x - int(x); var b := y - int(y)
	return lerpf(lerpf(e[i], e[i + 1], a), lerpf(e[i + 280], e[i + 281], a), b) / 170.
func eye(p: Vector2) -> float:                   # 눈 적응: 서 있는 곳과 바라보는 쪽 바닥의 밝기로 노출을 정한다(그늘에서는 밝게, 햇빛 아래서는 조금 어둡게)
	var s := .25 * bright(p) + .35 * bright(p + look * 6.) + .25 * bright(p + look * 12.) + .15 * bright(p + look * 22.); return .64 * clampf(1.25 / maxf(s * s, .02), .8, 9.) ** .58
func drain(ms: float):
	var t := Time.get_ticks_usec()
	while Time.get_ticks_usec() - t < ms * 1000.:
		if I.queue.size(): I.queue.pop_front().call()
		elif W.queue.size(): W.queue.pop_front().call()
		else: return
func settle(head: Vector3):                       # 순간이동 직후: 한꺼번에
	var ins: bool = w.mode != w.OUT; nt = 0.; W.pk.tick(w.p, w.low); buildings(head, w.mode != w.OUT, true); W.groundlod(head, .6 + .4 * q); floors(w.p, g3(w.p, w.foot), w.mode != w.OUT, true); W.trees.update(head, true, (.55 if ins else 1.) * q); W.props.update(head, true, (.6 if ins else 1.) * q)
	while I.queue.size(): I.queue.pop_front().call()
	while W.queue.size(): W.queue.pop_front().call()
	for F in I.fl.values(): I.refresh(F, g3(w.p, w.foot))
	expo = 1.7 if w.mode != w.OUT else (1.35 if w.low else eye(w.p)); RenderingServer.global_shader_parameter_set("g_exposure", expo)
# ---------------------------------------------------------------- 건물 LOD
func buildings(head: Vector3, ins: bool, all := false):
	var R := (34. if ins else 62.) * (.5 + .5 * q); var n := 0
	for id in W.bld:
		var b = W.bld[id]; var d: float = head.clamp(b.aabb.position, b.aabb.end).distance_to(head); var on: bool = d < (R + 9. if b.has("mm") else R) or (ins and id == w.b)
		if on != b.has("mm"): W.lod0(b, on, all); n += 1
		if n >= 2 and not all: return
# ---------------------------------------------------------------- 층
func floors(p2: Vector2, pos: Vector3, ins: bool, now := false):
	var need := {}; var ms := Time.get_ticks_msec()
	if ins:
		need["%s:%d" % [w.b, w.k]] = 2; var near: bool = tall.has(w.b)
		for s in I.bld[w.b].stairs: var l: Vector2 = w.loc(s.O, s.X, s.Y, p2); if w.k <= int(s.t) + 1 and l.x > -5. and l.x < 9. and l.y > -6. and l.y < float(s.D) + 1.: near = true
		if near: for q in [w.k - 1, w.k + 1]: need["%s:%d" % [w.b, q]] = 1
		if tall.has(w.b): for q in I.bld[w.b].floors: need["%s:%s" % [w.b, q]] = maxi(1, need.get("%s:%s" % [w.b, q], 0))
		if w.cab != null: var c = cabs.get("%s:%d" % [w.b, w.cab.e]); if c != null: need["%s:%d" % [w.b, c.to]] = 1
	for E in w.exc.get(Vector2i(floori(p2.x / 8.), floori(p2.y / 8.)), []) + ([] if ins else around(p2)):
		if E.c.distance_to(p2) < 16. and absf(E.z - w.foot) < 7.: var key := "%s:%d" % [E.b, E.k]; need[key] = maxi(1, need.get(key, 0))
	for key in need:
		var a: PackedStringArray = key.split(":"); var F = I.floor_on(a[0], int(a[1]), now)
		if F: F.keep = ms
	for key in I.fl.keys(): if not need.has(key) and ms - int(I.fl[key].get("keep", 0)) > 2500: I.floor_off(key); act.erase(key)
	if dirty or now or pos.distance_to(last) > .45:
		last = pos; dirty = false
		for key in need: if I.fl.has(key): I.refresh(I.fl[key], pos)
func around(p: Vector2) -> Array:
	var r := []; var c := Vector2i(floori(p.x / 8.), floori(p.y / 8.))
	for i in [-2, 0, 2]:
		for j in [-2, 0, 2]: if i or j: r += w.exc.get(c + Vector2i(i, j), [])
	return r
# ---------------------------------------------------------------- 자동문
func doors(p: Vector2, dt: float):
	nt -= dt
	if nt <= 0.:                                   # 가까운 문 목록은 0.25초마다
		nt = .25; nd = []
		for key in I.fl:
			var F = I.fl[key]
			if absf(F.z - w.foot) > F.H * .8: continue
			for D in F.doors: if D.ty != 4 and (D.t > 0. or Vector2(D.c.x - p.x, -D.c.z - p.y).length_squared() < 30.): nd.append([F, D])
	for e in nd:
			var F = e[0]; var D = e[1]
			if not is_instance_valid(F.n): continue
			var dx: float = D.c.x - p.x; var dy: float = -D.c.z - p.y; var d := dx * dx + dy * dy
			if D.ty == 3 and not D.has("dead"): D.dead = w.N.dead.has("%s:%d:%d" % [F.b, F.k, extidx(F, D)])
			if D.get("dead", false): continue
			var o: float = OPEN[D.ty]; var pre := d < 9.
			if pre != D.get("pre", false): D.pre = pre; dirty = true
			var want := 1. if d < (o * o if D.t <= 0. else (o + .7) * (o + .7)) else 0.
			if want == D.t: continue
			if D.t <= 0. and want > 0.: play("slide" if D.ty == 3 else "door", D.c)
			var t0: float = D.t; D.t = move_toward(D.t, want, dt / (.75 if D.ty == 3 else .62))
			if (t0 <= 0.) != (D.t <= 0.): dirty = true
			I.move_door(F, D)
func extidx(F, D) -> int:
	var i := -1; var best := 0; var bd := 1e9
	for e in F.R.get("ext", []): i += 1; var d := Vector2(e[0] - D.c.x, e[1] + D.c.z).length(); if d < bd: bd = d; best = i
	return best
func play(n: String, at: Vector3, vol := 0.): if sfx: sfx.at(n, at + Vector3(0, 1.2, 0), vol)
# ---------------------------------------------------------------- 승강기: 문 앞에 서면 오고, 안에서 층을 누르면 간다
func cab_of(b: String, e: int) -> Dictionary:
	var key := "%s:%d" % [b, e]
	if not cabs.has(key): var ks: Array = I.bld[b].floors.keys().map(func(q): return int(q)).filter(func(q): return q <= int(I.bld[b].evs[e].t)); ks.sort(); var k0: int = w.k; cabs[key] = {b = b, e = e, k = k0, to = k0, y = I.zof(b, k0), t = 0., st = "idle", wait = 0., ks = ks}; I.cab_at(b, e, cabs[key].y)
	return cabs[key]
func press(c: Dictionary, k: int):
	if c.st == "move" or k == c.k: c.st = "open" if c.st != "move" else c.st; return
	c.to = k; c.st = "close"; play("btn", I.cab[c.b + ":" + str(c.e)].n.position + Vector3(0, .2, 0), -6.)
func hold(c: Dictionary, open: bool):              # 열림·닫힘 단추
	if c.st == "move": return
	c.st = "open" if open else "hold"; c.wait = 4.
func lift(p: Vector2, dt: float):
	if w.mode == w.IN:
		for i in w.nev:
			var l: Vector2 = w.evloc(i, p)
			if l.y > -1.5 and l.y < 0. and absf(l.x) < 1.1:
				var c := cab_of(w.b, i); c.wait = 1.2
				if c.st == "idle":
					if c.k == w.k: c.st = "open"
					elif c.t <= 0.: c.k = w.k; c.to = w.k; c.y = I.zof(w.b, w.k); I.cab_at(c.b, c.e, c.y); c.st = "come"; c.wait = 1.4
	for key in cabs:
		var c = cabs[key]; var inn: bool = w.cab != null and w.b == c.b and int(w.cab.e) == int(c.e); c.wait -= dt
		match c.st:
			"come": if c.wait < .3: c.st = "open"; play("ding", ev3(c), 0.)
			"open":
				c.t = move_toward(c.t, 1., dt / .9)
				if inn: c.wait = maxf(c.wait, .8)
				if c.t >= 1. and c.wait < 0.: c.st = "shut"
			"shut": 
				c.t = move_toward(c.t, 0., dt / .9)
				if inn or c.wait > 0.: c.st = "open"
				elif c.t <= 0.: c.st = "idle"
			"hold":                                  # 닫힘 단추: 층을 고를 때까지 닫힌 채 기다린다
				c.t = move_toward(c.t, 0., dt / .9)
				if not inn: c.st = "idle" if c.t <= 0. else "shut"
			"close":
				c.t = move_toward(c.t, 0., dt / .9)
				if c.t <= 0.: c.st = "move"; c.v = 0.; play("motor", ev3(c), -4.)
			"move":
				var y1: float = I.zof(c.b, c.to); var d: float = y1 - c.y; var vm := minf(2.2, sqrt(2. * .9 * absf(d)) + .04); c.v = minf(c.v + dt * .9, vm); c.y = move_toward(c.y, y1, c.v * dt); I.cab_at(c.b, c.e, c.y); c.k = int(round((c.y - I.zof(c.b, 0)) / float(I.info[c.b].H)))
				if inn: w.foot = c.y; w.k = c.k if I.bld[c.b].floors.has(str(c.k)) else w.k
				if absf(c.y - y1) < .001: c.k = c.to; w.k = c.to if inn else w.k; c.st = "open"; c.wait = 2.5; play("ding", ev3(c), 0.); dirty = true
		leaves(c)
func ev3(c) -> Vector3: var o: Vector3 = I.cab[c.b + ":" + str(c.e)].n.position; return o + Vector3(0, 1., 0)
func leaves(c):
	var F = I.fl.get("%s:%d" % [c.b, c.k]); I.cab_doors(c.b, c.e, c.t)
	if F == null: return
	for D in F.doors: if D.ty == 4 and D.ev == c.e and D.t != c.t: D.t = c.t; I.move_door(F, D)
