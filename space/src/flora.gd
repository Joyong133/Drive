class_name Flora
## 씨앗에서 식물/바위/생물 메시를 만든다. COLOR.a: 1=보통, 0=발광
static func rock_mesh(sd: int, col: Color) -> ArrayMesh:
	var m := MB.new(); m.rock(Vector3(0, .08, 0), Vector3(1, .75, .9), sd, col, 4, .5); return m.build()

static func grass(r: RandomNumberGenerator, col: Color) -> ArrayMesh:
	var m := MB.new()
	for i in 14:
		var a := r.randf() * TAU; var d := r.randf() * .5; var p := Vector3(cos(a) * d, -.05, sin(a) * d); var h := r.randf_range(.25, .7); var t := Vector3(r.randfn(0, .15), h, r.randfn(0, .15)); var w := Vector3(cos(a * 3), 0, sin(a * 3)) * .035
		m.tri(p - w, p + w, p + t, col.darkened(r.randf() * .25))
	return m.build()

static func plant(sd: int, kind: String, pal: Array) -> Dictionary:
	## {mesh, scale, density, tall}
	var r := U.rng(sd); var m := MB.new(); var leaf: Color = (pal[1] as Color).lightened(.12); var acc: Color = pal[3]; var trunk := Color(.32, .24, .18) if kind == "terra" else (pal[2] as Color).darkened(.35); var o := {"scale": Vector2(.7, 1.4), "density": .6, "tall": true}
	var forms := ["conifer", "broad", "birch", "bush", "palm"] if kind == "terra" else ["mush", "spiral", "bulb", "coral", "fan", "tendril", "broad"] if kind == "toxic" else ["crystal", "shard", "spiral"]
	var f: String = forms[r.randi() % forms.size()]; o["form"] = f; var glow := func(c: Color, k: float) -> Color: return Color(c.r, c.g, c.b, 1.0 - k)
	match f:
		"conifer":
			var h := r.randf_range(7, 13); m.cone(Vector3.ZERO, Vector3(0, h * .3, 0), .22, .16, 5, trunk, false); var n := r.randi_range(3, 5)
			for i in n: var y := h * (.16 + .75 * i / n); var w := h * .24 * (1.0 - .8 * i / n); m.cone(Vector3(0, y, 0), Vector3(0, y + h * .34, 0), w, 0, 7, leaf.darkened(.32), true, leaf.lightened(.05))
		"broad", "birch":
			var h := r.randf_range(4, 8); if f == "birch": trunk = Color(.8, .78, .72)
			var top := Vector3(r.randfn(0, .4), h * .6, r.randfn(0, .4)); m.cone(Vector3.ZERO, top, .26, .13, 6, trunk, false)
			for i in r.randi_range(4, 6): var p := top + Vector3(r.randfn(0, 1.1), r.randf_range(-.3, 1.9), r.randfn(0, 1.1)); m.cone(top * .85, p, .1, .04, 4, trunk, false); m.rock(p, Vector3.ONE * r.randf_range(1.0, 1.9) * Vector3(1, .75, 1), r.randi(), leaf.lerp(acc, .12 * r.randf()), 4, .4)
		"bush": 
			o.density = 1.0; o.scale = Vector2(.5, 1.3); o.tall = false
			for i in 5: m.rock(Vector3(r.randfn(0, .6), .45, r.randfn(0, .6)), Vector3(.7, .6, .7), r.randi(), leaf, 3, .5)
			for i in 9: m.sphere(Vector3(r.randfn(0, .7), r.randf_range(.6, 1.15), r.randfn(0, .7)), Vector3.ONE * .09, Color.from_hsv(r.randf(), .7, .95), 2)
		"palm":
			var h := r.randf_range(5, 9); var p := Vector3.ZERO; var b := Vector3(r.randfn(0, .12), 1, r.randfn(0, .12))
			for i in 6: var q := p + b * h / 6; m.cone(p, q, .24 - .02 * i, .2 - .02 * i, 6, trunk.lightened(.05 * (i % 2)), false); p = q; b.x += .06
			for i in 9:
				var a := TAU * i / 9; var d := Vector3(cos(a), 0, sin(a)); var s := d.cross(Vector3.UP) * .35; var q := p + d * 1.5 + Vector3(0, .5, 0); var e := p + d * 3.2 + Vector3(0, -.7, 0); m.tri(p, q - s, q + s, leaf); m.tri(q + s, q - s, e, leaf.darkened(.15))
		"mush":
			var h := r.randf_range(2, 9); var w := h * r.randf_range(.3, .6); m.cone(Vector3.ZERO, Vector3(0, h, 0), h * .07, h * .045, 7, trunk.lightened(.35), false); m.sphere(Vector3(0, h * .95, 0), Vector3(w, w * r.randf_range(.45, .9), w), glow.call(acc, .25), 6, 0, .5); m.cone(Vector3(0, h * .95, 0), Vector3(0, h * .9, 0), w, h * .05, 12, glow.call(pal[0], .8), false)
			for i in 7: var a := r.randf() * TAU; m.sphere(Vector3(cos(a) * w * .6, h * .95 + w * .45, sin(a) * w * .6), Vector3.ONE * w * .1, glow.call(acc.lightened(.5), .7), 3)
		"spiral":
			var h := r.randf_range(4, 9); var p := Vector3.ZERO; var turns := r.randf_range(1, 2.6)
			for i in 18: var u := (i + 1) / 18.0; var rr := (1.0 - u) * h * .22 + .1; var q := Vector3(cos(u * turns * TAU) * rr - h * .22, u * h, sin(u * turns * TAU) * rr); m.cone(p, q, .24 * (1.05 - u), .24 * (1.0 - u) + .02, 5, trunk.lerp(leaf, u), false); p = q
			m.sphere(p, Vector3.ONE * .45, glow.call(acc, .9), 5)
		"bulb":
			o.density = .8
			for i in r.randi_range(3, 6): var p := Vector3(r.randfn(0, .8), r.randf_range(1.2, 3.8), r.randfn(0, .8)); m.cone(Vector3(p.x * .3, 0, p.z * .3), p, .07, .05, 4, trunk, false); m.sphere(p, Vector3(.4, .55, .4) * r.randf_range(.7, 1.3), glow.call(acc, .75), 5)
		"coral":
			var rec := func(me: Callable, p: Vector3, d: Vector3, l: float, k: int) -> void:
				var q := p + d * l; m.cone(p, q, .09 * k, .07 * k, 5, leaf.lerp(glow.call(acc, .6), 1.0 - k / 4.0), false)
				if k > 1: for i in 3: me.call(me, q, (d + Vector3(r.randfn(0, .6), .25, r.randfn(0, .6))).normalized(), l * .72, k - 1)
			rec.call(rec, Vector3.ZERO, Vector3.UP, r.randf_range(1.1, 2.0), 4)
		"fan":
			var h := r.randf_range(2, 5)
			for i in 11: var a := lerpf(-1.2, 1.2, i / 10.0); var b := a + .13; var p := Vector3(sin(a), cos(a), sin(a * 4) * .1) * h; var q := Vector3(sin(b), cos(b), sin(b * 4) * .1) * h; m.tri(Vector3.ZERO, p, q, leaf if i % 2 else glow.call(acc, .4))
		"tendril":
			for k in 6:
				var a := TAU * k / 6 + r.randf(); var p := Vector3.ZERO; var d := Vector3(cos(a) * .5, 1, sin(a) * .5)
				for i in 7: var q := p + d.normalized() * .6; m.cone(p, q, .11 - .013 * i, .1 - .013 * i, 4, trunk.lerp(leaf, i / 7.0), false); p = q; d += Vector3(cos(a) * .35, -.22, sin(a) * .35)
				m.sphere(p, Vector3.ONE * .16, glow.call(acc, 1), 3)
		"crystal", "shard":
			for i in r.randi_range(4, 8): var d := Vector3(r.randfn(0, .45), 1, r.randfn(0, .45)).normalized(); var h := r.randf_range(1.2, 6.5) if f == "crystal" else r.randf_range(.8, 2.5); var w := h * .11; var c: Color = glow.call((pal[2] as Color).lerp(acc, r.randf()), .45); m.cone(Vector3.ZERO, d * h * .8, w * .8, w, 6, c.darkened(.25), false); m.cone(d * h * .8, d * h, w, 0, 6, c, false)
	o["mesh"] = m.build(); return o

static func ore_mesh(ore: String, sd: int) -> ArrayMesh:
	var r := U.rng(sd); var m := MB.new(); var c: Color = Gen.ORE_COL[ore]; m.rock(Vector3(0, .1, 0), Vector3(.8, .45, .8), sd, Color(.35, .33, .32), 4, .4)
	for i in 7: var d := Vector3(r.randfn(0, .55), 1, r.randfn(0, .55)).normalized(); var h := r.randf_range(.5, 1.25); var w := r.randf_range(.08, .15); var k := Color(c.r, c.g, c.b, .45); m.cone(d * .2, d * h * .8, w, w, 6, k, false); m.cone(d * h * .8, d * h, w, 0, 6, k.lightened(.3), false)
	return m.build()
