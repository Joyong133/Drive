class_name Flora
## 씨앗에서 식물/광물 메시를 만든다. 사진 스캔 잎 카드 + 매끈한 줄기, 가까움/멂 두 단계
static var _pm: ShaderMaterial
static func mat() -> ShaderMaterial:
	if not _pm: _pm = U.shader_mat("res://shaders/plant.gdshader"); _pm.set_shader_parameter("leaves", U.tex_arr("res://assets/tex/leaves.webp")); _pm.set_shader_parameter("fade_d", 1e9)
	return _pm

static func rot(d: Vector3, ax: Vector3, a: float) -> Vector3: return d.rotated(ax.normalized(), a)

static func grass(layer: int, col: Color, mix := 0.0, n := 6) -> ArrayMesh:
	## 풀밭 조각: 여러 장의 카드를 1m 안에 흩뿌림
	var m := PB.new(); m.tintmix = mix; var r := U.rng(layer * 7 + n)
	for i in n: var a := PI * i / n * 2.0 + r.randfn(0, .3); var s := Vector3(cos(a), 0, sin(a)); var f := Vector3(-s.z, 0, s.x) * r.randfn(0, .16); var p := Vector3(cos(a * 1.7 + 1) * .62, -.14, sin(a * 1.7 + 1) * .62) * sqrt(float(i) / n); var k := r.randf_range(.7, 1.1); var c := col * r.randf_range(.85, 1.1); m.card(p, (Vector3(0, 1, 0) + f) * k, s * .55 * k, layer, Color(c.r * .8, c.g * .8, c.b * .8), Vector3(0, -3, 0), .8, 1, 0, c, 1.0)
	return m.build()

static func plant(sd: int, kind: String, pal: Array, earth := false) -> Dictionary:
	## {mesh, far, scale, density, tall, r, h, form}
	var r0 := U.rng(sd); var forms: Array = ["conifer", "broad", "birch", "bush", "palm", "acacia", "fern"] if kind == "terra" else ["mush", "spiral", "bulb", "coral", "fan", "tendril", "xbroad", "xfern", "xpalm"] if kind == "toxic" else ["crystal", "shard", "crystal"]
	var f: String = forms[r0.randi() % forms.size()]; return form(f, sd, kind, pal, earth)

static func form(f: String, sd: int, kind: String, pal: Array, earth := false) -> Dictionary:
	var o := {"scale": Vector2(.7, 1.4), "density": .6, "tall": true, "form": f, "r": 2.0, "h": 5.0, "tw": .2, "fruit": []}; o["mesh"] = _make(f, U.rng(sd + 5), kind, pal, earth, 1, o); o["far"] = _make(f, U.rng(sd + 5), kind, pal, earth, 0, o); return o

static func _dir(r: RandomNumberGenerator) -> Vector3: var a := r.randf() * TAU; var y := r.randf_range(-.55, 1.0); var c := sqrt(maxf(1 - y * y, 0)); return Vector3(cos(a) * c, y, sin(a) * c)

static func _canopy(m: PB, r: RandomNumberGenerator, c: Vector3, s: Vector3, n: int, sz: float, layer: int, col: Color, flat := 0.0) -> void:
	for i in n:
		var d := _dir(r); var p := c + d * s * r.randf_range(.45, .8); var up := (d + Vector3(r.randfn(0, .5), r.randfn(.25, .4), r.randfn(0, .5))).normalized(); if flat > 0: up = Vector3(up.x, up.y * (1 - flat), up.z).normalized()
		var sd := up.cross(_dir(r)).normalized(); var k := sz * r.randf_range(.8, 1.2); var sh := lerpf(.62, 1.12, clampf((d.y + .6) / 1.6, 0, 1)); m.card(p - up * k * .5, up * k, sd * k * .5, layer, Color(col.r * sh, col.g * sh, col.b * sh), c - Vector3(0, s.y * .4, 0), .8, 1, 0, null, .35)

static func _make(f: String, r: RandomNumberGenerator, kind: String, pal: Array, earth: bool, q: int, o: Dictionary) -> ArrayMesh:
	var m := PB.new(); var acc: Color = pal[3]; var W := Color(1, 1, 1); var leaf := W; var alien := f.begins_with("x")
	if kind == "terra": leaf = Color(1.0, .97, .92) if earth else Color(r.randf_range(.92, 1.12), r.randf_range(.9, 1.08), r.randf_range(.75, 1.05)); m.tintmix = 0.0 if earth or r.randf() < .55 else .55; leaf = (pal[1] as Color).lightened(.18) if m.tintmix > 0 else leaf
	elif kind == "toxic": m.tintmix = .82; leaf = (pal[1] as Color).lerp(acc, r.randf_range(.1, .7)).lightened(.22)
	if alien: f = f.substr(1)
	var trunk := W if kind == "terra" else (pal[2] as Color).darkened(.1); var glow := func(c: Color, k: float) -> Color: return Color(c.r, c.g, c.b, 1.0 - k)
	match f:
		"conifer":
			var h := r.randf_range(8, 15); var w := h * r.randf_range(.19, .27); o.r = w; o.h = h; o.density = .75; o.tw = h * .021
			if q:
				m.tube([Vector3.ZERO, Vector3(0, h * .5, 0), Vector3(0, h * .96, 0)], [h * .022, h * .013, .02], 7, 18, trunk); var n := int(h * 1.05)
				for i in n:
					var t := float(i) / n; var y := h * (.10 + .84 * t); var l := w * (1.0 - t * .9) * r.randf_range(.88, 1.12) + .25; var k := 6 if t < .6 else 5
					for j in k: var a := TAU * j / k + i * 1.1 + r.randfn(0, .12); var d := Vector3(cos(a), r.randf_range(.02, .22) + t * .5, sin(a)).normalized(); var sh := lerpf(.72, 1.1, t); m.card(Vector3(0, y, 0), d * l, d.cross(Vector3.UP).normalized() * l * .5, (i + j) % 2, Color(leaf.r * sh, leaf.g * sh, leaf.b * sh), Vector3(0, y - l * .8, 0), .5, 2, l * .28, null, .3)
				for j in 2: m.card(Vector3(0, h * .86, 0), Vector3(0, h * .16, 0), Vector3(1 - j, 0, j) * h * .06, 0, leaf, Vector3(0, h * .8, 0), .4)
			else:
				for j in 3: var a := PI * j / 3; m.card(Vector3(0, h * .04, 0), Vector3(0, h * .97, 0), Vector3(cos(a), 0, sin(a)) * w * 1.25, j % 2, leaf * .82, Vector3(0, h * .1, 0), .2, 1, 0, null, .3)
		"broad", "birch", "acacia":
			var bi := f == "birch"; var ac := f == "acacia"; var h := r.randf_range(5.5, 10.0); var tw := h * (.028 if bi else .042); var bk := 19 if bi else 16; if ac: bk = 18
			var top := Vector3(r.randfn(0, .5), h * (.5 if not ac else .62), r.randfn(0, .5)); var lay: int = 4 if bi else (5 if ac else 2 + r.randi() % 2); var nl := r.randi_range(4, 6); var R := h * (.2 if bi else .27); o.r = R * 1.7; o.h = h; o.tw = tw
			m.tube([Vector3(0, -.2, 0), Vector3(0, .35, 0), top * .55 + Vector3(r.randfn(0, .15), 0, r.randfn(0, .15)), top], [tw * 1.6, tw * 1.05, tw * .85, tw * .6], 8 if q else 4, bk, trunk); var sh := Color(leaf.r, leaf.g, leaf.b)
			for i in nl:
				var a := TAU * i / nl + r.randfn(0, .25); var up := r.randf_range(.35, 1.0) if not ac else r.randf_range(.12, .3); var c := top + Vector3(cos(a) * R * (.75 if not ac else 1.15), h * .36 * up, sin(a) * R * (.75 if not ac else 1.15)); if i == nl - 1: c = top + Vector3(0, h * (.36 if not ac else .2), 0)
				if q: m.tube([top * .82, top * .9 + (c - top) * .45 + Vector3(0, .1, 0), c], [tw * .5, tw * .3, tw * .12], 5, bk, trunk)
				var s := Vector3(R, R * (.72 if not ac else .3), R) * r.randf_range(.75, 1.05); if q and f == "broad" and i < 5: o.fruit.append(c + Vector3(cos(a) * s.x * .35, -s.y * .86, sin(a) * s.z * .35))
				var rr := U.rng(r.randi()); _canopy(m, rr, c, s, (13 if not ac else 10) if q else 4, R * (1.0 if q else 1.75), lay, sh, .75 if ac else 0.0)
		"bush":
			o.density = 1.1; o.scale = Vector2(.5, 1.5); o.tall = false; o.r = .9; o.h = 1.1; var lay := [2, 3, 4, 5, 13][r.randi() % 5] as int
			for i in (15 if q else 5): var a := r.randf() * TAU; var t := r.randf_range(.1, 1.1); var d := Vector3(cos(a) * sin(t), cos(t), sin(a) * sin(t)); var l := r.randf_range(.9, 1.35) * (1.0 if q else 1.3); m.card(Vector3(cos(a), 0, sin(a)) * .12 - Vector3(0, .1, 0), d * l, d.cross(_dir(r)).normalized() * l * .45, lay, leaf * r.randf_range(.75, 1.1), Vector3(0, -.2, 0), .7, 1, .1)
			if q: for i in 14: var d := _dir(r); if d.y > 0: m.ball(Vector3(0, .25, 0) + d * Vector3(.85, .85, .85), Vector3.ONE * .045, 17, Color.from_hsv(fposmod(acc.h + .02 * i, 1), .8, 1.0), 3, 0, 1, .5)
		"fern":
			o.density = 1.4; o.scale = Vector2(.6, 1.7); o.tall = false; o.r = .8; o.h = .8
			for i in (7 if q else 3): var a := TAU * i / (7 if q else 3) + r.randfn(0, .2); var d := Vector3(cos(a), r.randf_range(.45, 1.0), sin(a)).normalized(); m.card(-d * .1, d * 1.25, d.cross(Vector3.UP).normalized() * .62, 7, leaf * r.randf_range(.85, 1.2), Vector3(0, -.8, 0), .8, 3 if q else 1, .42, null, .5)
		"palm":
			var h := r.randf_range(6, 11); var lean := Vector3(r.randfn(0, .16), 0, r.randfn(0, .16)); var pts := []; var rad := []; var nn := 7 if q else 3; o.r = 2.6; o.h = h + 1
			for i in nn + 1: var t := float(i) / nn; pts.append(Vector3(0, h * t, 0) + lean * h * t * t + Vector3(sin(t * 4), 0, cos(t * 3)) * .08); rad.append(lerpf(.24, .13, sqrt(t)) + (.1 if i == 0 else 0.0))
			m.tube(pts, rad, 8 if q else 4, 17, trunk, .5); var p: Vector3 = pts[-1]; var nf := 17 if q else 8
			for i in nf: var a := TAU * i * .382 * 1.0 + r.randfn(0, .1); var e := lerpf(1.1, -.15, float(i) / nf); var d := Vector3(cos(a), e, sin(a)).normalized(); var l := r.randf_range(3.0, 3.9); var tilt := rot(d.cross(Vector3.UP).normalized(), d, r.randfn(0, .35)); m.card(p, d * l, tilt * l * .30, 6, leaf * lerpf(1.1, .7, float(i) / nf), p - Vector3(0, 1.6, 0), .55, 5 if q else 2, l * r.randf_range(.45, .75), null, .5)
			if q and not alien: for i in 5: m.ball(p + Vector3(cos(i * 1.3) * .22, -.18, sin(i * 1.3) * .22), Vector3(.12, .15, .12), 17, Color(.42, .3, .18), 4)
		"mush":
			var h := r.randf_range(2.5, 10); var w := h * r.randf_range(.3, .55); var k := r.randf_range(.45, .85); var b := Vector3(r.randfn(0, .06), 1, r.randfn(0, .06)) * h; o.r = w; o.h = h; o.tw = h * .06; var n := 9 if q else 4
			m.tube([Vector3(0, -.2, 0), Vector3(0, h * .12, 0), b * .55, b * .97], [h * .10, h * .062, h * .045, h * .055], n, 17, trunk.lightened(.35)); m.ball(b * .93, Vector3(w, w * k, w), 14, glow.call(acc, .12), n, 0, .5, .1, glow.call(acc.darkened(.25), .3), .06, r.randi())
			m.tube([b * .93, b * .89], [w, h * .05], n * 2, 15, glow.call(pal[0], .75)); if q:
				for i in 22: var a := r.randf() * TAU; var e := r.randf_range(.15, 1.35); m.ball(b * .93 + Vector3(sin(e) * cos(a) * w, cos(e) * w * k, sin(e) * sin(a) * w), Vector3.ONE * w * r.randf_range(.03, .085) * Vector3(1, .5, 1), 17, glow.call(acc.lightened(.5), .75), 3)
				for i in 12: var a := TAU * i / 12; m.card(b * .92 + Vector3(cos(a), 0, sin(a)) * w * .8, Vector3(0, -h * r.randf_range(.12, .25), 0), Vector3(-sin(a), 0, cos(a)) * w * .14, 15, glow.call(acc, .5), b, 1.2)
		"spiral":
			var h := r.randf_range(4, 9); var pts := [Vector3.ZERO]; var rad := [.34]; var turns := r.randf_range(1, 2.6); var n := 26 if q else 10; o.r = h * .25; o.h = h
			for i in n: var u := (i + 1.0) / n; var rr := (1.0 - u) * h * .22 + .1; pts.append(Vector3(cos(u * turns * TAU) * rr - h * .22, u * h, sin(u * turns * TAU) * rr)); rad.append(.30 * (1.0 - u) + .035)
			m.tube(pts, rad, 8 if q else 4, 17, trunk, .5, .2, leaf); m.ball(pts[-1], Vector3.ONE * .45, 14, glow.call(acc, .85), 6 if q else 3, 0, 1, .2)
			for i in range(3, n, 1 if q else 3): var d := Vector3(cos(i * 2.4), .5, sin(i * 2.4)).normalized(); var l := 1.5 * (1.1 - float(i) / n) + .4; m.card(pts[i], d * l, d.cross(Vector3.UP).normalized() * l * .4, 7 if i % 2 else 15, leaf, pts[i] - Vector3(0, .5, 0), .8, 2 if q else 1, l * .3)
		"bulb":
			o.density = .8; o.r = 1.3; o.h = 3
			for i in r.randi_range(4, 7):
				var p := Vector3(r.randfn(0, .8), r.randf_range(1.2, 3.8), r.randfn(0, .8)); m.tube([Vector3(p.x * .3, -.1, p.z * .3), Vector3(p.x * .4, p.y * .6, p.z * .4), p], [.09, .055, .05], 6 if q else 3, 17, trunk, .6, .3); var s := r.randf_range(.75, 1.35); m.ball(p, Vector3(.38, .55, .38) * s, 14, glow.call(acc, .7), 7 if q else 3, 0, 1, .3, glow.call(leaf, .2), .08, i)
				if q: for j in 6: var a := TAU * j / 6; m.card(p - Vector3(0, .5 * s, 0), Vector3(cos(a) * .6, .55, sin(a) * .6) * s, Vector3(-sin(a), 0, cos(a)) * .22 * s, 14, leaf, p, .3, 2, .15)
			for i in (8 if q else 3): var a := TAU * i / 8; var d := Vector3(cos(a), .7, sin(a)).normalized(); m.card(Vector3.ZERO, d * 1.3, d.cross(Vector3.UP).normalized() * .4, 13, leaf, Vector3(0, -1, 0), .6, 2, .4)
		"coral":
			o.r = 1.8; o.h = 3.5; var rec := func(me: Callable, p: Vector3, d: Vector3, l: float, k: int) -> void:
				var e := p + d * l; m.tube([p, p + d * l * .5 + Vector3(r.randfn(0, .06), 0, r.randfn(0, .06)), e], [.085 * k, .07 * k, .075 * (k - 1) + .03], 7 if q else 3, 19, leaf.lerp(glow.call(acc, .5), 1.0 - k / 4.0), .8, .15)
				if k > 1: for i in 3: me.call(me, e, (d + Vector3(r.randfn(0, .6), .25, r.randfn(0, .6))).normalized(), l * .72, k - 1)
				else: m.ball(e, Vector3.ONE * .09, 17, glow.call(acc.lightened(.3), .9), 4 if q else 2)
			rec.call(rec, Vector3(0, -.1, 0), Vector3.UP, r.randf_range(1.1, 2.0), 4)
		"fan":
			var h := r.randf_range(2, 5); o.r = h * .8; o.h = h
			for k in (3 if q else 1): for i in 9: var a := lerpf(-1.25, 1.25, i / 8.0); var y := k * 1.05; var d := Vector3(sin(a) * cos(y), cos(a), sin(a) * sin(y)); m.card(Vector3.ZERO, d * h * r.randf_range(.85, 1.1), Vector3(cos(a) * cos(y), -sin(a), cos(a) * sin(y)) * h * .17, 14 if i % 2 else 7, leaf if i % 2 else glow.call(acc, .35), Vector3(0, -h * .2, 0) + Vector3(sin(y), 0, -cos(y)) * .6, .5, 2 if q else 1, h * .08)
		"tendril":
			o.r = 1.8; o.h = 2.6
			for k in 7:
				var a := TAU * k / 7 + r.randf(); var p := Vector3.ZERO; var d := Vector3(cos(a) * .5, 1, sin(a) * .5); var pts := [p]; var rad := [.13]
				for i in 8: p += d.normalized() * .55; pts.append(p); rad.append(.12 - .0125 * i); d += Vector3(cos(a) * .35, -.22, sin(a) * .35)
				m.tube(pts, rad, 7 if q else 3, 17, trunk, .8, 1.0, leaf); m.ball(p, Vector3.ONE * .15, 17, glow.call(acc, .95), 4 if q else 2, 0, 1, 1.0)
				if q: for i in range(2, 8): m.card(pts[i], Vector3(cos(a + i), .4, sin(a + i)) * .5, Vector3(-sin(a + i), 0, cos(a + i)) * .18, 15, leaf, pts[i], 1.2)
		"crystal", "shard":
			var big := f == "crystal"; o.r = 1.6; o.h = 4.0 if big else 1.6; o.density = .8
			for i in r.randi_range(6, 11) + (0 if big else 5): var d := Vector3(r.randfn(0, .5), 1, r.randfn(0, .5)).normalized(); var h := (r.randf_range(.9, 6.5) if big else r.randf_range(.5, 2.4)) * (1.2 - d.angle_to(Vector3.UP)); var c: Color = glow.call((pal[2] as Color).lerp(acc, r.randf()).lightened(.12), .30); m.prism(d * -.2 + Vector3(d.x, 0, d.z) * .5, d, h, h * .085 + .06, 6, c, r.randf_range(.15, .35), r)
	return m.build()

static func ore_mesh(ore: String, sd: int) -> ArrayMesh:
	var r := U.rng(sd); var m := PB.new(); var c: Color = Gen.ORE_COL[ore]; m.tintmix = .6; m.ball(Vector3(0, .05, 0), Vector3(.85, .42, .8), 19, Color(.42, .39, .37), 9, 0, .75, 0, null, .28, sd % 10); m.tintmix = 0
	for i in 3: var a := i * 2.1 + r.randf(); m.tintmix = .6; m.ball(Vector3(cos(a) * .7, 0, sin(a) * .7), Vector3(.3, .22, .28), 19, Color(.36, .34, .33), 5, 0, .8, 0, null, .25, i)
	m.tintmix = 0
	for i in 15: var d := Vector3(r.randfn(0, .6), 1, r.randfn(0, .6)).normalized(); var h := r.randf_range(.25, 1.15) * (1.15 - d.angle_to(Vector3.UP) * .6); m.prism(Vector3(d.x * .45, .22, d.z * .45), d, h, h * .13 + .02, 6, Color(c.r, c.g, c.b, .55), r.randf_range(.18, .4), r)
	return m.build()
