class_name Forage
extends Node3D
## 채취: 손으로 뜯기, 멀리서 끌어오기, 나무 베기, 흙과 물 담기, 먹기, 던지기, 동물 먹이기. 함선(월드 원점) 기준 좌표를 쓴다
var M                                  # main.gd
var sf: Surface
var H := {true: null, false: null}     # 손별 상태 {st, ...}  키 = 왼손 여부
var hov := {true: null, false: null}   # 손이 가리키는 것 {q, far}
var near: Array = []                   # 가까운 후보 (붙어 있는 것 + 떨어진 것)
var loose: Array = []                  # 바닥에 떨어진 것
var bags: Array = []                   # 가방으로 들어가는 중
var falls: Array = []                  # 쓰러지는 나무
var hang := {}                         # 나무에 달린 열매 {나무 키: [항목]}
var hearts: Array = []
var buff := {}                         # 먹은 효과 {이름: 남은 초}
var _nt := 0.0
var _ht := 0.0
var _hp := {}
var _cut = null
var _cut_t := 0.0
var _gas := 0.0
var _gasn := 0
var _soil := {}
var _fx: MultiMeshInstance3D
var _pt: Array = []                    # 튀는 조각 [위치, 속도, 크기, 수명, 색]
const BUFF := {"run": "빠른 발", "jump": "높이뛰기", "jet": "제트팩 절약", "lamp": "밝은 눈", "float": "둥실둥실"}

func _ready() -> void:
	var q := PrismMesh.new(); q.size = Vector3(1, 1, .25); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = q; mm.instance_count = 72; mm.visible_instance_count = 0
	var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.vertex_color_use_as_albedo = true; _fx = MultiMeshInstance3D.new(); _fx.multimesh = mm; _fx.material_override = mt; _fx.custom_aabb = AABB(Vector3.ONE * -200, Vector3.ONE * 400); _fx.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(_fx)

# ---------- 종류/재질 ----------
static func table(s: Surface) -> Array: ## 이 행성에서 나는 것 [[이름, 비중], ...]
	var b := s.body; if s.form == 5: return []
	var t: Array = {"rock": [["운석 조각", 1.0]], "desert": [["사막장미", 1.0], ["운석 조각", .3]], "ice": [["서리꽃", 1.0], ["운석 조각", .15]], "lava": [["흑요석", 1.0], ["운석 조각", .15]], "crystal": [["수정꽃", 1.0], ["별꽃", .25]], "toxic": [["발광버섯", 1.0], ["포자 주머니", .7], ["별꽃", .6], ["젤리 열매", .8]], "terra": [["들꽃", 1.0], ["산딸기", .9], ["갓버섯", .8], ["약초", .8]]}.get(b.kind, [])
	if b.kind == "terra":
		if b.life <= 0: t = [["운석 조각", 1.0]]
		elif b.temp < 268: t.append(["서리꽃", .8])
		elif s.green < .3: t = [["사막장미", .7], ["약초", .7], ["들꽃", .3]]
	return t

static func mesh(k: String, part := "") -> Mesh: var p := "res://assets/mesh/h_%s%s.res" % [Gen.BIO[k].m, part]; return load(p) if ResourceLoader.exists(p) else null

static func mats(s: Surface, k: String, v: int) -> Array: ## [평소, 강조]
	var key := "%s|%d" % [k, v]; if s != null and s.fmats.has(key): return s.fmats[key]
	var h: float = s.pal[3].h if s != null and s.pal.size() == 4 else .6; var tint := Color(.87, .87, .87); var gl := Color(.45, .9, 1)
	match k:
		"들꽃": tint = [Color(1, 1, 1), Color(1, .84, .30), Color(1, .55, .68), Color(.72, .62, 1)][v % 4] if s == null or s.body.tex == "earth" or v % 2 == 0 else Color.from_hsv(fposmod(h + .5 + v * .1, 1), .6, 1)
		"약초": tint = [Color(1, 1, 1), Color(1, .7, .8), Color(.8, .9, 1), Color(1, 1, .8)][v % 4]
		"발광버섯", "포자 주머니", "별꽃", "젤리 열매": var q := fposmod(h + {"발광버섯": .45, "포자 주머니": .0, "별꽃": .62, "젤리 열매": .85}[k] + (v % 4) * .045, 1); tint = Color.from_hsv(q, .62, 1); gl = Color.from_hsv(fposmod(q + .04, 1), .55, 1)
		"수정꽃": tint = Color.from_hsv(fposmod(h + (v % 4) * .06, 1), .5, 1); gl = tint
		"서리꽃": tint = Color(.50, .76, 1)
		"외계 목질": tint = Color.from_hsv(s.pal[2].h if s != null and s.pal.size() == 4 else .8, .35, .85)
	if Gen.BIO[k].m == "vial": tint = Gen.BIO[k].c if k != "토양 샘플" or s == null else s.gcol.lightened(.12)
	var m := U.shader_mat("res://shaders/forage.gdshader"); m.set_shader_parameter("detail", load("res://assets/tex/detail.png")); m.set_shader_parameter("tint", tint); m.set_shader_parameter("glowc", gl); if s != null: m.set_shader_parameter("wind", (.25 + s.wind) if Gen.BIO[k].get("soft", 0) else 0.0)
	var hm: ShaderMaterial = m.duplicate(); hm.set_shader_parameter("hot", 1.0); if s != null: m.set_shader_parameter("glint", 1.0)
	if s != null: s.fmats[key] = [m, hm]
	return [m, hm]

# ---------- 배치 (작업 스레드) ----------
static func scatter(s: Surface, c: Vector2i) -> Array:
	var out := []; var T := s.finds; if T.is_empty(): return out
	var r := U.rng(U.h(c.x, c.y, s.body.seed, 91)); var G0 := Surface.GS; var x0 := c.x * G0; var z0 := c.y * G0
	if r.randf() < (.46 if s.body.life > 0 else .34):
		var tot := 0.0; for q in T: tot += q[1]
		var u := r.randf() * tot; var k: String = T[0][0]; for q in T: u -= q[1]; if u <= 0: k = q[0]; break
		var soft: bool = Gen.BIO[k].get("soft", 0) > 0; var cx := r.randf_range(3, 17); var cz := r.randf_range(3, 17); var v := r.randi() % 4
		for i in (r.randi_range(3, 6) if soft else r.randi_range(1, 3)):
			var x := clampf(cx + r.randfn(0, 1.1), 0, G0); var z := clampf(cz + r.randfn(0, 1.1), 0, G0); var h := s.ground(x0 + x, z0 + z); if h < s.sea + 1.2 or absf(s.ground(x0 + x + .7, z0 + z) - h) + absf(s.ground(x0 + x, z0 + z + .7) - h) > .9: continue
			out.append([k, Vector3(x, h, z), r.randf() * TAU, r.randf_range(1.25, 1.8) if soft else r.randf_range(1.2, 2.1), "F%d,%d,%d" % [c.x, c.y, i], v])
	if s.sea > -9000 and s.form == 2 and s.body.life > 0: # 물가의 조개
		for i in 9:
			var x := r.randf() * G0; var z := r.randf() * G0; var h := s.ground(x0 + x, z0 + z); if h > s.sea + .10 and h < s.sea + 1.0: out.append(["조개껍데기", Vector3(x, h, z), r.randf() * TAU, r.randf_range(1.1, 1.9), "S%d,%d,%d" % [c.x, c.y, i], 0])
	return out

static func make(s: Surface, par: Node3D, a: Array, cell) -> void: ## 배치 자료 -> 노드
	var k: String = a[0]; var B: Dictionary = Gen.BIO[k]; var key: String = s.body.name + a[4]; var gone: bool = s.mined.has(key); var bm := mesh(k, "_b"); if gone and bm == null: return
	var m := mats(s, k, a[5]); var n := Node3D.new(); par.add_child(n); n.position = a[1] + Vector3(0, B.get("up", 0.0) * a[3], 0); n.rotation.y = a[2]; n.scale = Vector3.ONE * a[3]; var base: MeshInstance3D = null
	if bm: base = _mi(n, bm, m[0], 0, 9 if not gone else 16)
	if gone: return
	s.items.append({"k": k, "node": n, "pick": _mi(n, mesh(k), m[0], 0, 9), "lod": _mi(n, mesh(k, "_l"), m[0], 9, 50), "base": base, "s": a[3], "gy": B.get("gy", 0.0), "key": key, "cell": cell, "var": a[5], "m": m})
static func _mi(p: Node3D, me: Mesh, m: Material, r0: float, r1: float) -> MeshInstance3D: var i := U.inst(p, me, m); i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; i.visibility_range_begin = r0; i.visibility_range_end = r1; return i

# ---------- 떨어진 물체 ----------
func _obj(k: String, m: Array, s: float, T: Transform3D, v := 0) -> Dictionary: ## T: 모델 원점의 월드 자세
	var gy: float = Gen.BIO[k].get("gy", 0.0); var n := Node3D.new(); add_child(n); var i := U.inst(n, mesh(k), m[0], Vector3(0, -gy, 0)); i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var B := T.basis.orthonormalized(); n.global_transform = Transform3D(B.scaled_local(Vector3.ONE * s), T.origin + B * Vector3(0, gy * s, 0)); return {"k": k, "n": n, "mi": i, "s": s, "gy": gy, "m": m, "v": Vector3.ZERO, "w": Vector3.ZERO, "rest": false, "age": 0.0, "var": v}
func _drop(o: Dictionary, v: Vector3, w := Vector3.ZERO) -> void:
	o.erase("hover"); o.v = v; o.w = w; o.rest = false; o.age = 0.0; loose.append(o); near.append(o)
	if loose.size() > 40: var q: Dictionary = loose.pop_front(); near.erase(q); q.n.queue_free()
func gp(q: Dictionary) -> Vector3: return q.n.global_position if q.has("n") else (q.node.global_transform * Vector3(0, q.gy, 0) if is_instance_valid(q.node) else Vector3(0, -1e5, 0))
func ok(q) -> bool: return q != null and is_instance_valid(q.n if q.has("n") else q.node)
func _hot(q, on: bool) -> void:
	if not ok(q): return
	var m: Material = q.m[1 if on else 0]; if q.has("n"): q.mi.material_override = m
	else: q.pick.material_override = m; q.lod.material_override = m
func _ptype(q: Dictionary) -> bool: return Gen.BIO[q.k].get("soft", 0) > 0

func detach(q: Dictionary) -> Dictionary: ## 붙어 있던 것을 떼어 낸다
	if q.has("n"): loose.erase(q); near.erase(q); return q
	sf.mined[q.key] = 1; sf.items.erase(q); near.erase(q); var o := _obj(q.k, q.m, q.s, (q.pick as Node3D).global_transform, q.var); q.pick.queue_free(); q.lod.queue_free(); if q.base: q.base.visibility_range_end = 16
	else: q.node.queue_free()
	burst(gp(o), Gen.BIO[q.k].c if not _ptype(q) else Color(.35, .5, .2).lerp(Gen.BIO[q.k].c, .4), 7, .7, .012); Sfx.play("pluck" if _ptype(q) or q.k == "나무열매" else "scoop", -4, randf_range(.9, 1.15) if _ptype(q) else 1.35); return o

# ---------- 손 ----------
func busy(h: Hand) -> bool: return H[h.left] != null
func hand(h: Hand, dt: float) -> bool: ## true 면 이 손은 채취에 쓰는 중
	var s = H[h.left]; var pm := h.palm.origin
	if s == null: _hover(h); return _begin(h) if h.hit("grip") else false
	match s.st:
		"pull": # 줄기를 잡고 당기는 중
			var q: Dictionary = s.q; if not ok(q) or h.grip < .35: _relax(q); H[h.left] = null; return true
			var d := pm - (s.p0 as Vector3); var need := .11 if _ptype(q) else .035; var k := d.length() / need; h.buzz(clampf(.08 + k * .45, 0, .6), .03)
			if s.get("m2"): var e: Vector3 = q.node.global_basis.inverse() * d; s.m2.set_shader_parameter("pull", e * minf(1.0 / (6.0 * maxf(q.gy * q.gy, .004)), 9.0) * .8)
			if k >= 1.0: _take(h, detach(q)); h.buzz(.9, .07)
		"tug": # 멀리서 끌어오기: 잠깐 흔들리다 뽑혀 날아온다
			s.t += dt; if not ok(s.q): H[h.left] = null; return true
			h.buzz(.25, .03); if s.t > .17: var o := detach(s.q); H[h.left] = {"st": "fly", "o": o, "p0": o.n.global_position, "t": 0.0, "d": .28 + .028 * (o.n.global_position as Vector3).distance_to(pm), "b": o.n.global_basis.orthonormalized(), "ax": Vector3(randf() - .5, randf() - .5, randf() - .5).normalized()}
		"fly":
			var o: Dictionary = s.o; s.t += dt; var e := clampf(s.t / s.d, 0, 1); var u := e * e * (3 - 2 * e); var at := _at(h); o.n.global_position = (s.p0 as Vector3).lerp(at, u) + Vector3(0, sin(PI * u) * minf(.10 * (s.p0 as Vector3).distance_to(at), .8), 0); o.n.global_basis = (Basis(s.ax, u * TAU) * (s.b as Basis)).scaled_local(Vector3.ONE * o.s)
			if e >= 1.0:
				h.buzz(.7, .05); if h.grip > .35: _take(h, o); Sfx.play("bag", -12, 1.5)
				else: H[h.left] = null; store(o)
		"hold": _hold(h, s, dt)
		"scoop":
			s.t += dt; h.buzz(.2 + .4 * randf(), .03); if h.grip < .35: H[h.left] = null; return true
			if randf() < dt * 22: burst(s.p, s.c, 1, .8, .010)
			if s.t > .5: H[h.left] = null; _soil[s.k] = int(_soil.get(s.k, 0)) + 1; var o := _obj(s.k, mats(sf, s.k, 0), 1.25, Transform3D(Basis.IDENTITY, pm)); _take(h, o); h.buzz(.8, .06)
	return true

func _at(h: Hand) -> Vector3: return h.palm.origin + h.palm.basis.orthonormalized() * Vector3(0, -.02, -.05)
func _thumb(h: Hand) -> Vector3: var b := h.palm.basis.orthonormalized(); return (b.x if h.left else -b.x) if h.bare else -b.z # 쥔 주먹의 엄지 쪽
func _take(h: Hand, o: Dictionary) -> void: H[h.left] = {"st": "hold", "o": o, "t": 0.0, "b": h.palm.basis.orthonormalized().inverse() * o.n.global_basis.orthonormalized(), "sniff": false}; hov[h.left] = null; _hot(o, false)
func _relax(q) -> void: if q != null and ok(q) and not q.has("n"): _hot(q, false)

func _hold(h: Hand, s: Dictionary, dt: float) -> void:
	var o: Dictionary = s.o; var B: Dictionary = Gen.BIO[o.k]; s.t += dt; var pb := h.palm.basis.orthonormalized(); var up := _thumb(h); var f := up.cross(pb.y if absf(up.dot(pb.y)) < .9 else pb.x).normalized(); var want := Basis(f.cross(up).normalized() * -1.0, up, f) if B.m != "log" else Basis(up, f.cross(up), f); want = want.orthonormalized()
	if want.determinant() < 0: want.x = -want.x
	s.b = Basis((s.b as Basis).get_rotation_quaternion().slerp((pb.inverse() * want).get_rotation_quaternion(), 1.0 - exp(-dt * 7.0))); o.n.global_transform = Transform3D((pb * (s.b as Basis)).scaled_local(Vector3.ONE * o.s), _at(h))
	var c: Transform3D = M.player.cam.global_transform; var mouth := c.origin + c.basis * Vector3(0, -.09, -.07)
	if s.t > .3 and _at(h).distance_to(mouth) < .17:
		if B.has("eat"): H[h.left] = null; o.n.queue_free(); burst(mouth + c.basis * Vector3(0, -.03, -.1), B.c, 6, .4, .006); h.buzz(.5, .1); eat(o.k); return
		elif not s.sniff: s.sniff = true; G.say(B.t, Color(1, .9, .8))
	if h.grip < .35 and h.trigger < .35:
		H[h.left] = null; var v: Vector3 = h.vel - M.player.vel
		if v.length() > 1.6: _drop(o, h.vel * 1.15, Vector3(randf() - .5, randf() - .5, randf() - .5) * v.length() * 4)
		else: store(o)

func _begin(h: Hand) -> bool:
	var v = hov[h.left]
	if v != null and ok(v.q):
		var q: Dictionary = v.q; hov[h.left] = null; h.buzz(.4, .04)
		for x in [true, false]: if H[x] != null and H[x].get("q") == q: return false # 다른 손이 이미 잡음
		if v.far: H[h.left] = {"st": "tug", "q": q, "t": 0.0}; Sfx.play("pluck", -16, .6)
		elif q.has("n"): _take(h, detach(q))
		else:
			var s := {"st": "pull", "q": q, "p0": h.palm.origin}; H[h.left] = s; if _ptype(q): var m2: ShaderMaterial = q.m[1].duplicate(); m2.set_shader_parameter("hot", .45); q.pick.material_override = m2; s["m2"] = m2
		return true
	# 흙/물 담기: 손이 바닥 가까이 있거나 발밑을 가리킬 때
	var r := h.ray(); var p := h.palm.origin; var d: Vector3 = r[1]; var hit := false; var gy: float = _floor(p)
	if p.y - gy < .24: p.y = gy; hit = true
	elif d.y < -.25: # 흙은 발밑만, 액체는 비스듬히 가리켜도 된다
		for i in 17:
			var e: Vector3 = r[0] + d * (.2 + i * .2); if e.y >= _floor(e): continue
			var q: Vector3 = M.terr(e); hit = d.y < -.6 or (sf.water != null and sf.ground(q.x, q.z) < sf.sea - .03); p = Vector3(e.x, _floor(e), e.z); break
	if not hit: return false
	var t: Vector3 = M.terr(p); var wet: bool = sf.water != null and sf.ground(t.x, t.z) < sf.sea - .03; var k := "토양 샘플"; if wet: k = {"toxic": "산성 용액", "lava": "용암 시료"}.get(sf.body.kind, "물")
	if int(_soil.get(k, 0)) >= (3 if not wet else 8): G.say("%s은 이미 충분히 담았어요" % k if k != "토양 샘플" else "이 행성의 흙은 충분히 담았어요", Color(1, .75, .5)); return false
	H[h.left] = {"st": "scoop", "p": p, "t": 0.0, "k": k, "c": Gen.BIO[k].c if wet else sf.gcol}; Sfx.play("splash" if wet else "scoop", -4); return true

func _floor(w: Vector3) -> float: var t: Vector3 = M.terr(w); return maxf(sf.ground(t.x, t.z), sf.sea if sf.water != null else -1e9) - M.sy

func _hover(h: Hand) -> void:
	var pm := h.palm.origin; var best = null; var bs := 1e9; var far := false; var bp := Vector3.ZERO
	for q in near:
		if not ok(q): continue
		var g := gp(q); var d := pm.distance_to(g); if d < .17 + .07 * q.s and d < bs: bs = d; best = q; bp = g
	if best == null and h.trigger < .3:
		var r := h.ray(); var o: Vector3 = r[0]; var dr: Vector3 = r[1]; bs = 1.0
		for q in near:
			if not ok(q): continue
			var g := gp(q); var c := g - o; var t := c.dot(dr); if t < .3 or t > 16.0: continue
			var e := (c - dr * t).length() / (.09 + t * .05); if e + t * .015 < bs: bs = e + t * .015; best = q; far = true; bp = g
	var old = hov[h.left]; var oq = old.q if old != null else null
	if not is_same(oq, best):
		var o2 = hov[not h.left]; if oq != null and (o2 == null or not is_same(o2.q, oq)): _hot(oq, false)
		if best != null: _hot(best, true); h.buzz(.18, .02)
	hov[h.left] = {"q": best, "far": far, "p": bp} if best != null else null
	if far and best != null: var dd := (bp - h.aim.global_position); h.beam.visible = true; h.beam.scale = Vector3(.7, .7, dd.length()); h.dot.visible = true; h.dot.global_position = bp

# ---------- 가방/먹기 ----------
func store(o: Dictionary) -> void: bags.append({"o": o, "t": 0.0, "p0": o.n.global_position}); Sfx.play("bag", -6, randf_range(.95, 1.1))
func got(k: String, n: int) -> int:
	var B: Dictionary = Gen.BIO[k]; var m := G.add_cargo(k, n); if m <= 0: return 0
	G.say("+%d %s  (%d)" % [m, k, G.d.cargo[k]], (B.c as Color).lightened(.25)); G.xp(2); G.ach("pick"); if G.discover("bio|" + k, "채취물: " + k, int(B.p) * 6): G.say(B.t, Color(.85, .95, 1))
	var kinds := 0; for q in Gen.BIO: if G.d.disc.has("bio|" + q): kinds += 1
	if kinds >= 12: G.ach("herbal")
	return m
func eat(k: String) -> void:
	var B: Dictionary = Gen.BIO[k]; Sfx.play("eat"); G.say(B.t, (B.c as Color).lightened(.3)); if not B.has("eat"): return
	buff[B.eat] = maxf(buff.get(B.eat, 0.0), 0.0) + (150.0 if not B.get("made") else 420.0); G.say("%s  %d초" % [BUFF[B.eat], buff[B.eat]], Color(.6, 1, .8)); G.d.stats["eaten"] = int(G.d.stats.get("eaten", 0)) + 1; if B.eat == "jet": M.jet = 1.0
func has(b: String) -> bool: return buff.get(b, 0.0) > 0.0
func take_out(k: String) -> void: ## 가방에서 꺼내 오른손 앞에 띄운다
	if int(G.d.cargo.get(k, 0)) <= 0 or not M.on_foot_surface(): return
	G.d.cargo[k] = int(G.d.cargo[k]) - 1; G.changed.emit(); var p: Vector3 = M.player.head() + M.player.head_yaw() * Vector3(.12, -.35, -.55); var o := _obj(k, mats(sf, k, 0), 1.3, Transform3D(Basis.IDENTITY, p)); _drop(o, Vector3(0, .6, 0)); o["hover"] = 6.0

# ---------- 나무 ----------
func tree_ray(t: Vector3, d: Vector3, mx: float): ## 지형 좌표 광선 -> [칸, 종, 번호, 거리]
	var q := d.x * d.x + d.z * d.z; var best = null; if q < .01: return null
	for c: Vector2i in sf._bufs:
		var dx := c.x * Surface.CELL - t.x; var dz := c.y * Surface.CELL - t.z; if Vector2(dx + 64, dz + 64).length() > 92.0 + mx: continue
		for si in sf.species.size():
			var sp: Dictionary = sf.species[si]; if not sp.tall: continue
			var b: PackedFloat32Array = sf._bufs[c][si]
			for i in range(0, b.size(), 12):
				var x := b[i + 3] + dx; var z := b[i + 11] + dz; var u := (x * d.x + z * d.z) / q; if u <= 0.0 or u >= mx: continue
				var ex := x - d.x * u; var ez := z - d.z * u; var sy := b[i + 5]; if sy < .05: continue
				var rr := .22 + .14 * sy + .012 * u; if ex * ex + ez * ez > rr * rr: continue
				var y := t.y + d.y * u - b[i + 7]; if y < -.3 or y > sp.h * sy: continue
				mx = u; best = [c, si, i / 12, u]
	return best
func aim_tree(t: Vector3, d: Vector3, mx: float, dt: float):
	_cut_t -= dt; if _cut_t <= 0: _cut_t = .08; _cut = tree_ray(t, d, mx)
	return _cut
func chop(c: Array, p: Vector3, dt: float, pw: float) -> void:
	var sp: Dictionary = sf.species[c[1]]; var key := "%d,%d,%d,%d" % [c[0].x, c[0].y, c[1], c[2]]; var h: float = _hp.get(key, 1.0); var h1 := h - dt * .62 * pw / clampf(sp.h / 7.0, .5, 1.6); _hp[key] = h1; var cr: bool = sp.form in ["crystal", "shard"]
	if randf() < dt * 26: burst(p, Color(.72, .52, .30) if not cr else sf.pal[3].lightened(.2), 1, 1.6, .022)
	if h > .4 and h1 <= .4: Sfx.play("creak", -4, randf_range(.9, 1.1) if not cr else 1.8)
	if h1 <= 0: _hp.erase(key); _cut = null; fell(c)
func fell(c: Array) -> void:
	var sp: Dictionary = sf.species[c[1]]; var cr: bool = sp.form in ["crystal", "shard"]; var tw: float = sp.get("tw", .2); var T := sf.cut(c[0], c[1], c[2], 0.0 if cr else tw); var sy := T.basis.y.length(); var key := "%d,%d,%d,%d" % [c[0].x, c[0].y, c[1], c[2]]; var w: Vector3 = sf.root.global_transform * (T.origin - Vector3(sf.ox, 0, sf.oz)); G.d.stats["felled"] = int(G.d.stats.get("felled", 0)) + 1
	for q in hang.get(key, []): if ok(q): _drop(detach(q), Vector3(randf() - .5, 0, randf() - .5))
	hang.erase(key)
	if cr: Sfx.play("explode", -8, 1.9); burst(w + Vector3(0, 1, 0), sf.pal[3].lightened(.25), 30, 3.5, .06); var n := G.add_cargo("수정", 2 + int(sp.h * sy * .7)); if n: G.say("+%d 수정" % n, Gen.col("수정").lightened(.2)); G.xp(4)
	if cr: return
	var n := Node3D.new(); sf.root.add_child(n); n.transform = Transform3D(T.basis, T.origin - Vector3(sf.ox, 0, sf.oz)); U.inst(n, sp.mesh, Flora.mat()).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var a: Vector3 = w - M.player.head(); a.y = 0; a = a.normalized().rotated(Vector3.UP, randf_range(-.5, .5)); var la: Vector3 = sf.root.global_basis.inverse() * a
	falls.append({"n": n, "B": T.basis, "ax": Vector3.UP.cross(la).normalized(), "d": a, "a": .015, "v": 0.0, "h": sp.h * sy, "w": w, "t": -1.0, "sp": sp}); Sfx.play("creak", 0, .8)

func _falls(dt: float) -> void:
	for i in range(falls.size() - 1, -1, -1):
		var f: Dictionary = falls[i]; if not is_instance_valid(f.n): falls.remove_at(i); continue
		if f.t < 0:
			f.v += sin(f.a) * minf(_g(), 14.0) * 1.5 / maxf(f.h * .66, 1.0) * dt; f.a += f.v * dt; f.n.basis = Basis(f.ax, f.a) * (f.B as Basis); var tip: Vector3 = f.w + (f.d * sin(f.a) + Vector3.UP * cos(f.a)) * f.h * .8
			if tip.y < _floor(tip) + .35 or f.a > 2.2: f.t = 0.0; Sfx.play("treefall", clampf(2.0 - f.w.distance_to(M.player.head()) * .25, -14, 2)); M.player.L.buzz(.6, .15); M.player.R.buzz(.6, .15); for j in 5: burst(f.w + (f.d * sin(f.a) + Vector3.UP * cos(f.a)) * f.h * (.3 + j * .15) + Vector3(0, .3, 0), Color(.36, .48, .2) if sf.body.kind == "terra" else sf.pal[1].lightened(.2), 8, 2.6, .06)
		else:
			f.t += dt; if f.t < 1.1: continue
			var k := "목재" if sf.body.kind == "terra" else "외계 목질"; var n := clampi(roundi(f.h / 2.4), 2, 5); var ax: Vector3 = f.d * sin(f.a) + Vector3.UP * cos(f.a); f.n.queue_free(); falls.remove_at(i); Sfx.play("creak", -10, 1.7)
			for j in n: var p: Vector3 = f.w + ax * f.h * .62 * (j + .8) / n; p.y = maxf(p.y, _floor(p) + .2); burst(p, Color(.5, .4, .28), 5, 1.4, .03); _drop(_obj(k, mats(sf, k, 0), randf_range(1.0, 1.25), Transform3D(Basis(Vector3.UP, atan2(-f.d.z, f.d.x) + randfn(0, .25)), p)), Vector3(randfn(0, .4), .8, randfn(0, .4)), Vector3(0, randfn(0, 1.5), 0))

func _hang_tick() -> void: ## 가까운 넓은잎나무에 열매를 단다
	var t: Vector3 = M.terr(M.player.head()); var made := 0
	for key in hang.keys():
		var L: Array = hang[key]; L = L.filter(func(q): return ok(q) and not sf.mined.has(q.key)); hang[key] = L
		if not L.is_empty() and gp(L[0]).distance_to(M.player.head()) > 46: for q in L: sf.items.erase(q); near.erase(q); q.node.queue_free()
		if not L.is_empty() and L[0].node.is_queued_for_deletion(): hang.erase(key)
	for c: Vector2i in sf._bufs:
		var dx := c.x * Surface.CELL - t.x; var dz := c.y * Surface.CELL - t.z; if Vector2(dx + 64, dz + 64).length() > 124: continue
		for si in sf.species.size():
			var sp: Dictionary = sf.species[si]; var fr: Array = sp.get("fruit", []); if fr.is_empty() or sf.body.kind != "terra": continue
			var b: PackedFloat32Array = sf._bufs[c][si]
			for i in range(0, b.size(), 12):
				var x := b[i + 3] + dx; var z := b[i + 11] + dz; if x * x + z * z > 1000 or b[i + 5] < .05 or U.h(c.x, c.y, si, i) % 3 != 0: continue
				var key := "%d,%d,%d,%d" % [c.x, c.y, si, i / 12]; if hang.has(key): continue
				var T := Transform3D(Basis(Vector3(b[i], b[i + 4], b[i + 8]), Vector3(b[i + 1], b[i + 5], b[i + 9]), Vector3(b[i + 2], b[i + 6], b[i + 10])), Vector3(b[i + 3] + c.x * Surface.CELL - sf.ox, b[i + 7], b[i + 11] + c.y * Surface.CELL - sf.oz)); var n0 := sf.items.size()
				for j in fr.size(): make(sf, sf.root, ["나무열매", T * (fr[j] as Vector3), j * 1.7, 1.55, "T%s,%d" % [key, j], 0], null)
				hang[key] = sf.items.slice(n0); made += 1; if made >= 2: return

# ---------- 매 프레임 ----------
func _g() -> float: return maxf(M.near_body.g if M.near_body else 9.8, .35)
func tick(dt: float) -> void:
	sf = M.surface; for k in buff.keys(): buff[k] -= dt; if buff[k] <= 0: buff.erase(k); G.say("%s 효과가 끝났습니다" % BUFF[k], Color(.7, .8, .9))
	if M.mode != "FOOT":
		for x in H:
			var s = H[x]; if s == null: continue
			H[x] = null
			if s.has("o"): store(s.o)
			else: _relax(s.get("q"))
		for x in hov: if hov[x] != null: _hot(hov[x].q, false); hov[x] = null
	if M.loc != "SURF" or not M.landed: _clear()
	elif M.mode == "FOOT":
		_nt -= dt; _ht -= dt; var hd: Vector3 = M.player.head()
		if _nt <= 0: _nt = .3; near = sf.items.filter(func(q): return ok(q) and gp(q).distance_squared_to(hd) < 290.0) + loose.filter(func(q): return ok(q) and q.n.global_position.distance_squared_to(hd) < 290.0)
		if _ht <= 0: _ht = .7; _hang_tick()
		_feed()
	_phys(dt); _falls(dt); _bags(dt); _parts(dt); _gas_tick(dt); for i in range(hearts.size() - 1, -1, -1): hearts[i].t -= dt; if hearts[i].t <= 0: hearts.remove_at(i)

func _clear() -> void:
	for o in loose: if ok(o): o.n.queue_free()
	loose.clear(); near.clear(); hang.clear(); falls.clear(); _hp.clear(); _soil.clear(); if sf: sf.lures.clear()

func _phys(dt: float) -> void:
	var g := _g()
	for i in range(loose.size() - 1, -1, -1):
		var o: Dictionary = loose[i]; if not ok(o): loose.remove_at(i); continue
		o.age += dt; if o.age > 240: o.n.queue_free(); loose.remove_at(i); continue
		if o.rest: continue
		if o.get("hover", 0.0) > 0: o.hover -= dt; o.v = (o.v as Vector3) * exp(-dt * 5.0); o.n.global_position += o.v * dt; o.n.rotate_y(dt * .8); continue # 꺼낸 것은 잠시 떠 있다
		o.v.y -= g * dt; var p: Vector3 = o.n.global_position + o.v * dt; var r: float = Gen.BIO[o.k].get("r", .03) * o.s; var fy := _floor(p) + r
		if p.y < fy:
			p.y = fy; var im: float = -o.v.y; if im > .8: Sfx.play("thud", clampf(-26 + im * 2.5, -26, -10), 1.5)
			o.v = Vector3(o.v.x * .62, im * .30 if im > .5 else 0.0, o.v.z * .62); o.w = (o.w as Vector3) * .6; if (o.v as Vector3).length() < .18: o.rest = true
		o.n.global_position = p; if (o.w as Vector3).length() > .05: o.n.global_rotate((o.w as Vector3).normalized(), (o.w as Vector3).length() * dt)

func _bags(dt: float) -> void:
	for i in range(bags.size() - 1, -1, -1):
		var b: Dictionary = bags[i]; var o: Dictionary = b.o; if not ok(o): bags.remove_at(i); continue
		b.t += dt / .30; var e := minf(b.t, 1.0); var tg: Vector3 = M.player.head() + M.player.head_yaw() * Vector3(-.16, -.55, .16); o.n.global_position = (b.p0 as Vector3).lerp(tg, e * e); o.n.scale = Vector3.ONE * o.s * lerpf(1.0, .15, e * e)
		if e >= 1.0:
			bags.remove_at(i); if got(o.k, Gen.BIO[o.k].get("n", 1)) > 0: o.n.queue_free()
			else: o.n.scale = Vector3.ONE * o.s; o.n.global_position = M.player.head() + M.player.head_yaw() * Vector3(0, -.5, -.6); _drop(o, Vector3.ZERO)

func burst(p: Vector3, c: Color, n: int, sp: float, sz: float) -> void:
	for i in n: if _pt.size() < 72: _pt.append([p, Vector3(randfn(0, 1), randf_range(.2, 1.6), randfn(0, 1)) * sp * .6, sz * randf_range(.5, 1.3), randf_range(.4, .9), c * randf_range(.65, 1.1), randf() * TAU])
func _parts(dt: float) -> void:
	var mm := _fx.multimesh; if _pt.is_empty(): mm.visible_instance_count = 0; return
	var g := _g()
	for i in range(_pt.size() - 1, -1, -1):
		var q: Array = _pt[i]; q[3] -= dt; if q[3] <= 0: _pt.remove_at(i); continue
		q[1].y -= g * .55 * dt; q[0] += q[1] * dt; q[5] += dt * 9
	for i in _pt.size(): var q: Array = _pt[i]; mm.set_instance_transform(i, Transform3D(Basis(Vector3(.3, .8, .5).normalized(), q[5]).scaled(Vector3.ONE * q[2] * minf(q[3] * 5, 1)), q[0])); var L := lerpf(.25, 1.0, sf.day) if sf else 1.0; mm.set_instance_color(i, Color(q[4].r * L, q[4].g * L, q[4].b * L))
	mm.visible_instance_count = _pt.size()

func _gas_tick(dt: float) -> void: ## 가스 행성: 날면서 흡입구로 수소를 모은다
	if M.loc != "SURF" or sf.form != 5 or M.mode != "SEAT" or M.busy: _gasn = 0; return
	_gas += absf(M.speed) * dt; if _gas < 900: return
	_gas = 0; _gasn += 1; if _gasn == 1: G.say("흡입구 개방: 날면서 구름 속 수소를 모읍니다", Color(.7, .95, 1))
	if _gasn % 4 == 0 and G.bag_used() < G.bag_max(): got("수소", 4); if randf() < .25 and G.cargo_used() < G.cargo_max(): G.add_cargo("헬륨-3", 1); G.say("+1 헬륨-3", Gen.col("헬륨-3"))

func _feed() -> void: ## 손에 들었거나 바닥에 놓인 먹이를 동물에게 알린다
	var L := []
	for x in H: var s = H[x]; if s != null and s.st == "hold" and Gen.BIO[s.o.k].has("eat"): L.append([s.o, x])
	for o in loose: if ok(o) and o.rest and Gen.BIO[o.k].has("eat"): L.append([o, null])
	for u in sf.lures: if u.get("done") != null: _fed(u)
	sf.lures = L.map(func(q): var t: Vector3 = M.terr(q[0].n.global_position); return {"x": t.x, "z": t.z, "up": t.y - sf.ground(t.x, t.z), "o": q[0], "hand": q[1], "done": null})
func _fed(u: Dictionary) -> void:
	var o: Dictionary = u.o; if not ok(o): return
	if u.hand != null:
		if H[u.hand] == null or not is_same(H[u.hand].get("o"), o): return
		H[u.hand] = null; var hd: Hand = M.player.L if u.hand else M.player.R; hd.buzz(.5, .2)
	else: loose.erase(o); near.erase(o)
	burst(o.n.global_position, Gen.BIO[o.k].c, 8, .6, .010); o.n.queue_free(); var h: Dictionary = u.done; Sfx.play("munch", 0, clampf(1.2 / h.s, .7, 1.5)); hearts.append({"h": h, "t": 3.5}); G.d.stats["fed"] = int(G.d.stats.get("fed", 0)) + 1; if not h.get("tame"): h["tame"] = true; G.say("%s 친구가 생겼습니다. 이제 따라다녀요" % h.k.name, Color(1, .7, .8)); G.xp(12); G.ach("friend")

func labels() -> void: ## HUD 표시
	for x in hov:
		var v = hov[x]; if v == null or not ok(v.q) or H[x] != null: continue
		M._mark(gp(v.q) + Vector3(0, .12 + .10 * v.q.s, 0), "%s\n%s" % [v.q.k, "그립: 줍기" if v.q.has("n") else ("그립: 끌어오기" if v.far else "그립 쥐고 당기기")], (Gen.BIO[v.q.k].c as Color).lightened(.35), .52)
	if int(G.d.get("hint", 0)) < 6:
		for x in H:
			var s = H[x]; if s == null or s.st != "hold" or s.t < .5: continue
			M._mark(s.o.n.global_position + Vector3(0, .24, 0), ("입으로 가져가면 먹기\n" if Gen.BIO[s.o.k].has("eat") else "") + "놓으면 가방 · 휘두르면 던지기", Color(.85, .95, 1), .45); if not s.get("hint"): s["hint"] = true; G.d["hint"] = int(G.d.get("hint", 0)) + 1
	for q in hearts: if is_instance_valid(q.h.node): M._mark(q.h.node.global_position + Vector3(0, .9 * q.h.s + .25 * (3.5 - q.t), 0), "♥", Color(1, .45, .6, clampf(q.t, 0, 1)), 1.3)
func status() -> String: return "   ".join(buff.keys().map(func(k): return "%s %d초" % [BUFF[k], buff[k]]))
