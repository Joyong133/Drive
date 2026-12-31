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
	var k := {"plan": plan, "size": r.randf_range(.5, 1.9) if not earth else [1.0, .4, .42][i], "speed": r.randf_range(1.2, 3.5), "name": Gen.syll(r) + {"strider": " 사슴", "hopper": " 토끼", "floater": " 해파리", "flyer": " 가오리", "crawler": " 딱정벌레"}[plan], "n": r.randi_range(2, 6), "key": "%s-%d" % [sf.body.name, i]}
	if earth: k.name = ["사슴", "갈매기", "토끼"][i]
	var ms: String = {"strider": "strider2" if r.randf() < .4 else "strider"}.get(plan, plan); if earth: ms = ["deer", "gull", "rabbit"][i]
	k["h"] = {"strider": 1.0, "hopper": .36, "floater": 3.0, "flyer": 14.0, "crawler": .25}[plan]; k["mesh"] = load("res://assets/mesh/fa_%s.res" % ms); k["foot"] = {"strider": .62, "hopper": .42, "floater": .7, "flyer": 1.0, "crawler": .6}[plan]; k["front"] = -(k.mesh as Mesh).get_aabb().position.z
	var m := U.shader_mat("res://shaders/jelly.gdshader" if plan == "floater" else "res://shaders/creature.gdshader"); k["mat"] = m; var P := {"c_back": c, "c_glow": Color.from_hsv(c2.h, .65, 1.0)}
	if plan != "floater":
		P.merge({"detail": sf._detail, "c_belly": Color.from_hsv(c.h, c.s * .45, minf(c.v * 1.25, .95)), "c_mark": c2.darkened(.25), "mark": r.randf_range(.5, 1), "hop": 1.0 if plan == "hopper" else 0.0, "flap": .55 if plan == "flyer" else 0.0})
		if earth: P.merge({"c_back": [Color(.42, .27, .15), Color(.62, .65, .70), Color(.46, .37, .28)][i], "c_belly": [Color(.72, .60, .46), Color(.93, .93, .92), Color(.80, .74, .66)][i], "c_mark": [Color(.80, .70, .55), Color(.06, .06, .07), Color(.36, .29, .22)][i], "mark": [.45, 1.0, .5][i], "c_horn": [Color(.36, .29, .21), Color(.92, .62, .12), Color(.3, .2, .16)][i], "fur": [1.0, .3, 1.0][i], "flap": .42 if i == 1 else 0.0}, true)
		var V: Array = {"strider": [Vector4(.05, -.34, -.58, -.30), Vector4(.05, .36, -.58, .52), Vector2(.16, -.42)], "strider2": [Vector4(0, -.40, -.60, -.40), Vector4(0, .42, -.60, .44), Vector2(.14, -.58)], "deer": [Vector4(.02, -.40, -.60, -.43), Vector4(.05, .42, -.60, .55), Vector2(.12, -.52)], "hopper": [Vector4(.02, -.26, -.17, -.29), Vector4(.02, .20, -.17, .16), Vector2(.14, -.30)], "rabbit": [Vector4(.02, -.26, -.17, -.29), Vector4(.02, .20, -.17, .16), Vector2(.14, -.30)]}.get(ms, []); if V: P.merge({"pf": V[0], "pb": V[1], "pn": V[2]}); k["graze"] = {"deer": -1.45, "strider": -1.0, "strider2": -.25}.get(ms, -.3)
	for q in P: m.set_shader_parameter(q, P[q])
	return k

func shift(d: Vector3) -> void: for h in herd: h.node.position += d

func _spawn(px: float, pz: float) -> void:
	var k: Dictionary = kinds[randi() % kinds.size()]; var a := randf() * TAU; var d := randf_range(28, 75)
	for i in k.n:
		var x := px + cos(a) * d + randfn(0, 5); var z := pz + sin(a) * d + randfn(0, 5); var h := sf.ground(x, z); if h < sf.sea + .3 and k.plan != "flyer" and k.plan != "floater": continue
		var n := Node3D.new(); add_child(n); var mt: ShaderMaterial = k.mat.duplicate(); var mi := U.inst(n, k.mesh, mt); mi.extra_cull_margin = 1.0; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var s: float = k.size * randf_range(.75, 1.2); n.scale = Vector3.ONE * s; n.position = Vector3(x - sf.ox, h, z - sf.oz); herd.append({"k": k, "node": n, "mat": mt, "nod": 0.0, "turn": 0.0, "s": s, "yaw": randf() * TAU, "ty": randf() * TAU, "ph": randf() * 9.0, "sp": 0.0, "tsp": 1.0, "next": 0.0, "y": h})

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
		var lu = null; var ld := 14.0; if k.plan in ["strider", "hopper", "crawler"]: for q in sf.lures: var e := Vector2(q.x - x, q.z - z).length(); if e < ld: ld = e; lu = q
		var mun := false; var low := 1.0
		if lu != null: # 먹이를 보면 다가와 먹는다
			h.ty = atan2(x - lu.x, z - lu.z); h.next = _t + .6; var gap: float = ld - k.front * h.s - .04; h.tsp = clampf(gap * .8, -.3, 1.2); low = clampf(1.15 - lu.up / maxf(.95 * h.s, .1), 0, 1); if absf(gap) < .22 and absf(wrapf(h.ty - h.yaw, -PI, PI)) < .35: mun = true; h["mu"] = h.get("mu", 0.0) + dt; if h.mu > 1.4: h.mu = 0.0; lu.done = h # 입이 먹이에 닿게 멈춘다
		elif h.get("tame"):
			if d > 6.5: h.ty = atan2(-dx, -dz); h.tsp = clampf(d * .14, .6, 2.0); h.next = _t + .8 # 친구는 따라온다
			elif d < k.front * h.s + .9: h.ty = atan2(-dx, -dz); h.tsp = 0.0; h.next = _t + .5 # 몸에 부딪히지 않고 앞에 선다
		elif d < 3.5 and k.plan != "floater": h.ty = atan2(dx, dz); h.tsp = 2.2; h.next = _t + 2.5  # 놀라 도망
		h.yaw = lerp_angle(h.yaw, h.ty, minf(dt * (3.2 if lu != null else 1.6), 1)); h.sp = U.damp(h.sp, h.tsp * k.speed, 2.5, dt); h.ph += dt * (1.0 + h.sp * 2.2 / h.s)
		var f := Vector3(-sin(h.yaw), 0, -cos(h.yaw)); n.position += f * h.sp * dt; var gy := sf.ground(n.position.x + sf.ox, n.position.z + sf.oz); if gy < sf.sea + .2 and k.plan in ["strider", "hopper", "crawler"]: n.position -= f * h.sp * dt; h.ty = h.yaw + PI; h.next = _t + 3; gy = h.y
		h.y = U.damp(h.y, maxf(gy, sf.sea), 8, dt); var y: float = h.y + k.h * h.s; var pitch := 0.0; var ph: float = h.ph
		match k.plan:
			"hopper": y += absf(sin(ph * 1.6)) * .55 * h.s * clampf(h.sp, 0, 1.4)
			"floater": y = h.y + 3.0 + sin(ph * .4) * .8; n.scale = Vector3(1 + .08 * sin(ph * 1.5), 1 - .1 * sin(ph * 1.5), 1 + .08 * sin(ph * 1.5)) * h.s
			"flyer": y = h.y + 14 + sin(ph * .2) * 4; n.position += f * 4.0 * dt
			"strider": y += sin(ph * 2) * .03; pitch = sin(ph) * .02
		n.position.y = y; n.rotation = Vector3(pitch, h.yaw, 0)
		var mt: ShaderMaterial = h.mat; var idle: bool = h.sp < .25 and k.plan in ["strider", "hopper"]; var toy := wrapf(atan2(-dx, -dz) - h.yaw, -PI, PI); var see: bool = d < 16 # 가까우면 이쪽을 본다
		h.nod = U.damp(h.nod, (k.get("graze", 0.0) if idle and not see and sin(ph * .35) > -.2 else k.get("graze", 0.0) * low + sin(_t * 11.0) * .06 if mun else sin(ph * 2.0) * .05 * clampf(h.sp, 0, 1)), 1.6, dt); h.turn = U.damp(h.turn, clampf(toy, -.9, .9) if see and absf(toy) < 2.0 else sin(ph * .23) * .25, 2.2, dt)
		mt.set_shader_parameter("ph", ph); if k.plan != "floater": mt.set_shader_parameter("gait", clampf(absf(h.sp) * .75, 0, 1.15)); mt.set_shader_parameter("nod", h.nod); mt.set_shader_parameter("turn", -h.turn)
