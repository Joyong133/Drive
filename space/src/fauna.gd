class_name Fauna
extends Node3D
## 외계 동물: 씨앗마다 다른 몸, 절차적 걷기/날기, 호기심과 도망
var sf: Surface
var kinds: Array = []
var herd: Array = []
var _t := 0.0

func setup(s: Surface) -> void:
	sf = s
	if s.body.life < 2 or s.form == 5: return
	var r := U.rng(s.body.seed + 400)
	for i in 3: kinds.append(_design(r, i))

func _design(r: RandomNumberGenerator, i: int) -> Dictionary:
	var plan: String = ["strider", "hopper", "floater", "flyer", "crawler"][(i * 2 + r.randi() % 2) % 5]; var earth := sf.body.tex == "earth"; var c := Color.from_hsv(r.randf(), r.randf_range(.3, .75), r.randf_range(.45, .9)); var c2 := Color.from_hsv(fposmod(c.h + r.randf_range(.3, .6), 1), .6, .95)
	if earth: c = [Color(.6, .42, .25), Color(.85, .82, .78), Color(.4, .38, .36)][i]; c2 = Color(.95, .9, .8); plan = ["strider", "flyer", "hopper"][i]
	var gl := Color(c2.r, c2.g, c2.b, .3) if not earth else c2; var k := {"plan": plan, "size": r.randf_range(.5, 1.9) if not earth else [1.0, .4, .35][i], "speed": r.randf_range(1.2, 3.5), "name": Gen.syll(r) + {"strider": " 사슴", "hopper": " 토끼", "floater": " 해파리", "flyer": " 가오리", "crawler": " 딱정벌레"}[plan], "n": r.randi_range(2, 6), "key": "%s-%d" % [sf.body.name, i]}
	if earth: k.name = ["사슴", "갈매기", "토끼"][i]
	var b := MB.new(); var l := MB.new(); k["legs"] = 0
	match plan:
		"strider": b.rock(Vector3(0, 0, 0), Vector3(.34, .36, .75), r.randi(), c, 6, .18); b.path([Vector3(0, .15, -.6), Vector3(0, .6, -.95), Vector3(0, 1.0, -1.1)], .11, 6, c); b.sphere(Vector3(0, 1.08, -1.28), Vector3(.14, .15, .26), c, 6); for s in [-1, 1]: b.sphere(Vector3(s * .12, 1.13, -1.32), Vector3.ONE * .045, Color(.03, .03, .03), 4); b.path([Vector3(s * .07, 1.2, -1.15), Vector3(s * .28, 1.5, -1.1), Vector3(s * .22, 1.85, -1.2)], .025, 4, gl)
		"hopper": b.rock(Vector3.ZERO, Vector3(.36, .38, .5), r.randi(), c, 6, .15); b.sphere(Vector3(0, .32, -.45), Vector3(.24, .24, .26), c.lightened(.1), 6); for s in [-1, 1]: b.sphere(Vector3(s * .12, .4, -.64), Vector3.ONE * .06, Color(.03, .03, .03), 4); b.cone(Vector3(s * .1, .5, -.4), Vector3(s * .16, .98, -.28), .06, .015, 5, gl); 
		"floater": b.sphere(Vector3.ZERO, Vector3(.7, .55, .7), Color(c.r, c.g, c.b, .45), 7, 0, .55); b.sphere(Vector3(0, .02, 0), Vector3.ONE * .24, gl, 5)
		"flyer": b.sphere(Vector3.ZERO, Vector3(.16, .13, .5), c, 6); b.path([Vector3(0, 0, .45), Vector3(0, .02, 1.1)], .03, 4, c2)
		"crawler": b.sphere(Vector3.ZERO, Vector3(.45, .3, .62), c, 7, 0, .6); b.sphere(Vector3(0, .02, -.62), Vector3(.2, .16, .18), c.darkened(.3), 5); for i2 in 5: b.sphere(Vector3(0, .3 - absf(i2 - 2) * .04, -.35 + i2 * .18), Vector3.ONE * .07, gl, 4)
	match plan:
		"strider": l.path([Vector3.ZERO, Vector3(0, -.5, .08), Vector3(0, -1.0, 0)], .055, 5, c.darkened(.2)); k.legs = 4; k["h"] = 1.0
		"hopper": l.path([Vector3.ZERO, Vector3(0, -.12, .18), Vector3(0, -.34, -.05)], .06, 5, c.darkened(.15)); k.legs = 4; k["h"] = .36
		"floater": l.path([Vector3.ZERO, Vector3(.04, -.6, 0), Vector3(-.03, -1.2, 0), Vector3(.02, -1.9, 0)], .02, 4, gl); k.legs = 8; k["h"] = 3.0
		"flyer": l.tri(Vector3(0, 0, -.35), Vector3(1.3, .05, .1), Vector3(0, 0, .35), c); l.tri(Vector3(0, 0, -.35), Vector3(0, 0, .35), Vector3(1.3, .05, .1), c2); k.legs = 2; k["h"] = 14.0
		"crawler": l.path([Vector3.ZERO, Vector3(.25, .1, 0), Vector3(.42, -.25, 0)], .035, 4, c.darkened(.4)); k.legs = 6; k["h"] = .25
	k["body"] = b.build(); k["leg"] = l.build(); return k

func shift(d: Vector3) -> void: for h in herd: h.node.position += d

func _spawn(px: float, pz: float) -> void:
	var k: Dictionary = kinds[randi() % kinds.size()]; var a := randf() * TAU; var d := randf_range(28, 75)
	for i in k.n:
		var x := px + cos(a) * d + randfn(0, 5); var z := pz + sin(a) * d + randfn(0, 5); var h := sf.ground(x, z); if h < sf.sea + .3 and k.plan != "flyer" and k.plan != "floater": continue
		var n := Node3D.new(); add_child(n); U.inst(n, k.body, Structs.mat()); var legs := []
		for j in k.legs:
			var p := Vector3.ZERO; var ry := 0.0; var sx: float = -1 if j % 2 else 1
			match k.plan:
				"strider": p = Vector3(sx * .2, -.05, -.45 if j < 2 else .5)
				"hopper": p = Vector3(sx * .2, -.02, -.25 if j < 2 else .25)
				"floater": p = Vector3(cos(TAU * j / 8) * .4, 0, sin(TAU * j / 8) * .4)
				"flyer": ry = 0.0 if j == 0 else PI
				"crawler": p = Vector3(sx * .3, -.02, -.35 + .35 * (j / 2)); ry = 0.0 if sx > 0 else PI
			var lg := U.inst(n, k.leg, Structs.mat(), p); lg.rotation.y = ry; legs.append(lg)
		var s: float = k.size * randf_range(.75, 1.2); n.scale = Vector3.ONE * s; n.position = Vector3(x - sf.ox, h, z - sf.oz); herd.append({"k": k, "node": n, "legs": legs, "s": s, "yaw": randf() * TAU, "ty": randf() * TAU, "ph": randf() * 9.0, "sp": 0.0, "tsp": 1.0, "next": 0.0, "y": h})

func tick(dt: float, px: float, pz: float, alt: float) -> void:
	if kinds.is_empty(): return
	_t += dt
	if herd.size() < 14 and alt < 60 and randf() < dt * .6: _spawn(px, pz)
	for i in range(herd.size() - 1, -1, -1):
		var h: Dictionary = herd[i]; var n: Node3D = h.node; var x := n.position.x + sf.ox; var z := n.position.z + sf.oz; var dx := px - x; var dz := pz - z; var d := sqrt(dx * dx + dz * dz)
		if d > 170 or alt > 200: n.queue_free(); herd.remove_at(i); continue
		var k: Dictionary = h.k
		if _t > h.next:
			h.next = _t + randf_range(1.5, 6); h.ty = randf() * TAU; h.tsp = 0.0 if randf() < .4 else randf_range(.4, 1)
			if d < 30 and randf() < .45: h.ty = atan2(-dx, -dz); h.tsp = .5      # 다가와서 구경
			if d < 40 and randf() < .12: Sfx.play("creature", -14 - d * .3, 1.3 / h.s)
		if d < 3.5 and k.plan != "floater": h.ty = atan2(dx, dz); h.tsp = 2.2; h.next = _t + 2.5  # 놀라 도망
		h.yaw = lerp_angle(h.yaw, h.ty, minf(dt * 1.6, 1)); h.sp = U.damp(h.sp, h.tsp * k.speed, 2.5, dt); h.ph += dt * (1.0 + h.sp * 2.2 / h.s)
		var f := Vector3(-sin(h.yaw), 0, -cos(h.yaw)); n.position += f * h.sp * dt; var gy := sf.ground(n.position.x + sf.ox, n.position.z + sf.oz); if gy < sf.sea + .2 and k.plan in ["strider", "hopper", "crawler"]: n.position -= f * h.sp * dt; h.ty = h.yaw + PI; h.next = _t + 3; gy = h.y
		h.y = U.damp(h.y, maxf(gy, sf.sea), 8, dt); var y: float = h.y + k.h * h.s; var pitch := 0.0; var ph: float = h.ph
		match k.plan:
			"hopper": y += absf(sin(ph * 1.6)) * .55 * h.s * clampf(h.sp, 0, 1.4)
			"floater": y = h.y + 3.0 + sin(ph * .4) * .8; n.scale = Vector3(1 + .08 * sin(ph * 1.5), 1 - .1 * sin(ph * 1.5), 1 + .08 * sin(ph * 1.5)) * h.s
			"flyer": y = h.y + 14 + sin(ph * .2) * 4; n.position += f * 4.0 * dt
			"strider": y += sin(ph * 2) * .03; pitch = sin(ph) * .02
		n.position.y = y; n.rotation = Vector3(pitch, h.yaw, 0)
		for j in h.legs.size():
			var l: MeshInstance3D = h.legs[j]; var w := clampf(h.sp, 0, 1.2)
			match k.plan:
				"strider", "hopper": l.rotation.x = sin(ph * 2 + (PI if (j == 1 or j == 2) else 0.0)) * .5 * w
				"floater": l.rotation = Vector3(sin(ph + j) * .16, 0, cos(ph * .8 + j) * .16)
				"flyer": l.rotation.z = sin(ph * 2.4) * .55 * (1 if j == 0 else -1) * (1 if j == 0 else -1)
				"crawler": l.rotation.z = sin(ph * 4 + j * 2.1) * .2 * w; l.rotation.y = (0.0 if j % 2 == 0 else PI) + cos(ph * 4 + j * 2.1) * .25 * w
