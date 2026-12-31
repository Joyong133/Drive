class_name Travel
extends Node3D
## 이동: 목적지만 고르면 어디에 있든 데려간다. 가리켜서 고르기, 목적지 창, 발밑 가리켜 순간 이동
var M                                  # main.gd
var trip := {}                         # 가는 중 {body|star|place, then, n}
var spots: Array = []                  # 가리킬 수 있는 곳 [{p, label, f, tol}] (이번 프레임)
var pop: VRPanel                       # 가리킨 곳 옆에 뜨는 작은 창
var pop_b: Body = null
var aiming := false                    # 순간 이동 조준 중
var _pop_t := 0.0
var _hov := {true: null, false: null}
var _dots: MultiMeshInstance3D
var _ring: MeshInstance3D
var _rm: StandardMaterial3D
var _to := Vector3.ZERO
var _ok := false
var _seek := 0.0
var _said := ""

func _ready() -> void:
	pop = VRPanel.make(Vector2i(660, 290), Vector2(.56, .246), true); add_child(pop); pop.menu_style(); pop.visible = false; pop.quad.material_override.render_priority = 24
	_rm = StandardMaterial3D.new(); _rm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; _rm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; _rm.render_priority = 28; _rm.albedo_color = Color(.4, .95, 1, .9)
	var s := SphereMesh.new(); s.radius = .014; s.height = .028; s.radial_segments = 8; s.rings = 4; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = s; mm.instance_count = 40; mm.visible_instance_count = 0; _dots = MultiMeshInstance3D.new(); _dots.multimesh = mm; _dots.material_override = _rm; _dots.custom_aabb = AABB(Vector3.ONE * -9999, Vector3.ONE * 19998); _dots.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(_dots)
	var t := TorusMesh.new(); t.inner_radius = .27; t.outer_radius = .34; t.rings = 32; t.ring_segments = 6; _ring = U.inst(self, t, _rm); _ring.visible = false; _ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

# ---------- 출발 ----------
func active() -> bool: return not trip.is_empty() or M.auto
func go(b: Body, then := "") -> void: ## then: "" 궤도까지 / land 착륙(진입) / dock 도킹
	if b == null: return
	_begin()
	if M.loc == "SURF" and M.surface.body == b and (M.landed or M.mode == "FOOT"): G.say("지금 %s에 있어요. 다른 곳을 골라 보세요" % b.name, Color(1, .85, .5)); return
	if M.docked == b: G.say("지금 이 정거장에 있어요", Color(1, .85, .5)); return
	M.target = b; M.ship.set_orrery(M.space.bodies, b); trip = {"body": b, "then": "touch" if M.loc == "SURF" and M.surface.body == b else then, "n": b.name, "try": 0}; Sfx.play("confirm"); G.say("출발: %s" % b.name, Color(.6, 1, .8))
func go_star(s: Dictionary, then := "") -> void:
	if s.is_empty(): return
	_begin()
	if s.id == M.space.star.id:
		if then == "dock": _dock_any()
		else: G.say("지금 %s에 있어요" % s.name, Color(1, .85, .5))
		return
	if s.gal != M.space.star.gal: G.say("다른 은하의 별입니다. 블랙홀을 지나야 갈 수 있어요", Color(1, .6, .4)); return
	trip = {"star": s, "then": then, "n": s.name.split(" (")[0]}; Sfx.play("confirm"); G.say("출발: %s" % s.name, Color(.75, .7, 1))
func go_place(p: Vector3, n: String) -> void: ## 행성 표면의 한 곳 (지형 좌표)
	if M.loc != "SURF": return
	_begin(); trip = {"place": p, "n": n}; Sfx.play("confirm")
func go_ship() -> void: ## 걷다가 함선 문 앞으로
	if M.mode != "FOOT": return
	_begin(); Sfx.play("confirm"); await _hop(Vector3(0, 0, 9.2), 0.0)
func ride() -> void: ## 어디서든 바로 탑승
	if M.busy or not M.mode in ["FOOT", "EVA"]: return
	_begin(); M.busy = true; await M._fade(0, 1, .3); M.busy = false; M.board(); await M._fade(1, 0, .3)
func cancel(say := true) -> void:
	var was: bool = active() or M.landing; trip = {}; M.auto = false; M.orbiting = false; M.landing = false; M.tour = false; if say and was: G.say("멈췄습니다"); Sfx.play("click")
func _begin() -> void:
	trip = {}; M.tour = false; M.auto = false; M.orbiting = false; M.panel.visible = false; pop.visible = false; _said = ""
func _dock_any() -> void:
	for b in M.space.bodies: if b.kind == "station" and b.poi != "iss": go(b, "dock"); return
func _once(t: String, c := Color(.8, .95, 1)) -> void: if _said != t: _said = t; G.say(t, c)

# ---------- 매 프레임 ----------
func tick(dt: float) -> void:
	_pop_t -= dt; if pop.visible and (_pop_t <= 0 or M.busy): pop.visible = false
	if pop.visible and (pop.who != null or pop.sk): _pop_t = maxf(_pop_t, 5.0)
	_aim(dt); if trip.is_empty() or M.busy or trip.get("run", false): return
	if trip.has("place"): _place()
	elif trip.get("then", "") == "touch": _touch(dt)
	elif M.loc != "SPACE" or not M.mode in ["SEAT", "CABIN"]: var t := trip; t["run"] = true; await M.to_space(); t["run"] = false
	elif trip.has("star"): _star()
	else: _body()

func _body() -> void:
	var b: Body = trip.body
	if M.auto and M.orbiting and M.target == b:
		match trip.then:
			"dock": trip = {}; if b.dist < 5000: M.dock(b)
			"land": trip.then = "touch"; trip["try"] = 0; M.enter_surface(b)
			_: trip = {}; G.say("도착했습니다. " + ("내려가려면 A" if b.landable() and not b.is_gas() else "구름 속으로 들어가려면 A" if b.is_gas() else "들어가려면 A" if b.kind == "station" else "천천히 구경하세요"), Color(.6, 1, .8))
		return
	if not M.auto:
		trip["try"] += 1; if trip["try"] > 8: G.say("길이 막혔습니다. 조금 옮긴 뒤 다시 골라 주세요", Color(1, .6, .4)); trip = {}; return
		M.target = b; M.auto = true; M.orbiting = false

func _star() -> void:
	var s: Dictionary = trip.star; var here: Dictionary = M.space.star
	if here.id == s.id:
		var th: String = trip.then; trip = {}; if th == "dock": _dock_any()
		return
	var need := G.jump_cost(minf((s.pos as Vector3).distance_to(here.pos), G.jump_range()))
	if G.d.fuel < need: # 별에 다가가 연료를 채우고 이어서 간다
		var st: Body = M.space.bodies[0]
		if st.kind == "star" and not (M.auto and M.target == st): M.target = st; M.auto = true; M.orbiting = false
		_once("연료가 모자라 별에서 채우고 이어서 갑니다", Color(1, .85, .5)); return
	_said = ""; if M.mode == "CABIN": M.sit()
	M.auto = false; M.orbiting = false; G.d.route = {"id": s.id, "name": s.name}; M.next_hop(); if not M.busy: trip = {}

func _touch(dt: float) -> void: ## 대기권에 들어온 뒤 땅을 찾아 내린다
	var b: Body = trip.body; if M.loc != "SURF" or b.is_gas(): trip = {}; return
	if M.landed: trip = {}; G.say("%s에 내렸습니다. A를 누르면 밖으로 나갑니다" % b.name, Color(.6, 1, .8)); return
	if M.landing: return
	_seek -= dt; if _seek <= 0:
		_seek = 2.0; M.find_site(); if M.site != Vector3.INF: M.landing = true; return
		trip["try"] += 1; var q := _shore(); if q == Vector3.INF or trip["try"] > 45: G.say("근처에 내릴 땅이 없습니다", Color(1, .6, .4)); trip = {}; return
		trip["land"] = q; _once("육지를 찾아 날아갑니다")
	if trip.has("land"): var d: Vector3 = trip.land - Vector3(M.sx, M.sy, M.sz); d.y = 0; M._turn_to(d.normalized(), dt, 1.6); M.ship.throttle = clampf(d.length() / 1500.0, .35, 1.0)
func _shore() -> Vector3:
	for i in 60: for k in 24: var r := 300.0 * pow(1.075, i); var a := k * TAU / 24; var x: float = M.sx + cos(a) * r; var z: float = M.sz + sin(a) * r; if M.surface.height(x, z) > M.surface.sea + 4: return Vector3(x, 0, z)
	return Vector3.INF

func _place() -> void:
	var p: Vector3 = trip.place
	if M.loc != "SURF": trip = {}; return
	if M.mode == "FOOT":
		var h: Vector3 = M.terr(M.player.head()); var d := Vector3(h.x - p.x, 0, h.z - p.z); d = d.normalized() * 11.0 if d.length() > .5 else Vector3(0, 0, 11); var n: String = trip.n; trip = {}; var w: Vector3 = M.att.inverse() * (p + d - Vector3(M.sx, M.sy, M.sz)); var f: Vector3 = M.att.inverse() * -d; await _hop(w, atan2(-f.x, -f.z)); G.say(n, Color(1, .85, .5)); return
	if M.landed: var t := trip; t["run"] = true; await M.takeoff(true); t["run"] = false; return
	M.find_site(p); if M.site == Vector3.INF: G.say("그 근처에는 내릴 땅이 없습니다", Color(1, .6, .4))
	else: M.landing = true; G.say("%s 근처로 내려갑니다" % trip.n)
	trip = {}

func _hop(w: Vector3, yaw: float) -> void: ## 걷는 중 먼 곳으로: 눈을 감았다 뜨는 동안 옮긴다
	M.busy = true; M.bike = false; M.bike_n.visible = false; await M._fade(0, 1, .25); M.player.place(Vector3(w.x, M._foot_y(w.x, w.z), w.z), yaw, true); M.vy = 0; for i in 4: await get_tree().process_frame
	var t0 := Time.get_ticks_msec(); while M.surface.ready_ratio() < 1.0 and Time.get_ticks_msec() - t0 < 6000: await get_tree().process_frame
	M.player.place(Vector3(w.x, M._foot_y(w.x, w.z), w.z), yaw, true); await M._fade(1, 0, .3); M.busy = false

# ---------- 순간 이동 (오른쪽 스틱을 앞으로 밀고 놓기) ----------
func _aim(_dt: float) -> void:
	var R: Hand = M.player.R; var can: bool = not M.busy and (M.mode in ["CABIN", "LOUNGE"] or M.mode == "FOOT" and M.loc == "SURF" and not M.bike) and R.active()
	if not aiming: if can and R.stick.y > .72 and absf(R.stick.x) < .5 and not M.panel.visible: aiming = true; R.buzz(.3, .03); Sfx.play("hover")
	if not aiming: return
	if not can: _stop(); return
	if R.stick.length() < .35:
		var go: bool = _ok; var q := _to; _stop(); if go: _blink(q)
		return
	var ray := R.ray(); var p: Vector3 = ray[0]; var v: Vector3 = ray[1] * (11.0 if M.mode == "FOOT" else 5.2); var mm := _dots.multimesh; var n := 0; _ok = false
	for i in 80:
		var a := p; v.y -= 9.8 * .04; p += v * .04; if i > 1 and n < 40: mm.set_instance_transform(n, Transform3D(Basis.from_scale(Vector3.ONE * (.45 + .16 * a.distance_to(ray[0]))), a)); n += 1
		var gy: float = M._foot_y(p.x, p.z) if M.mode == "FOOT" else 0.0
		if p.y <= gy: _to = Vector3(p.x, gy, p.z); _ok = true; break
	if _ok and M.mode == "FOOT": var t: Vector3 = M.terr(_to); if M.surface.form == 4 and M.surface.ground(t.x, t.z) < M.surface.sea: _ok = false # 용암
	if _ok and M.mode != "FOOT": var B: Array = M.bounds(_to.z); _to = Vector3(clampf(_to.x, B[0].x, B[1].x), 0, clampf(_to.z, B[0].z, B[1].z))
	mm.visible_instance_count = n; _ring.visible = _ok; if _ok: _ring.position = _to + Vector3(0, .04, 0)
	_rm.albedo_color = Color(.4, .95, 1, .9) if _ok else Color(1, .35, .25, .8)
func _stop() -> void: aiming = false; _ok = false; _ring.visible = false; _dots.multimesh.visible_instance_count = 0
func _blink(q: Vector3) -> void:
	Sfx.play("footstep", -4); await M._fade(0, 1, .07); var h: Vector3 = M.player.head(); M.player.position += Vector3(q.x - h.x, q.y - M.player.position.y, q.z - h.z); M.player.vel = Vector3.ZERO; M.vy = 0; await M._fade(1, 0, .12)

# ---------- 가리켜서 고르기 ----------
func add(p: Vector3, label: String, f: Callable, tol := .055) -> void: spots.append({"p": p, "label": label, "f": f, "tol": tol})
func places() -> Array: ## 이 행성에서 갈 수 있는 곳 [{n, p, d}]
	var L := []; if M.loc != "SURF": return L
	var t: Vector3 = M.terr(M.player.head()) if M.mode == "FOOT" else Vector3(M.sx, M.sy, M.sz)
	for q in M.surface.pois: var d := (q.pos as Vector3).distance_to(t); if d < 6000: L.append({"n": q.name if q.done or d < 150 else "미확인 신호", "p": q.pos, "d": d, "done": q.done})
	for b in G.d.base.get(M.surface.site_key(), []): var p := Vector3(b.x, M.surface.ground(b.x, b.z), b.z); L.append({"n": "내 기지: " + Structs.BASES[b.t][0], "p": p, "d": p.distance_to(t), "done": true})
	L.sort_custom(func(a, b): return a.d < b.d); return L

func hover(h: Hand) -> bool: ## 손이 가리키는 곳을 찾아 강조하고, 트리거를 누르면 실행
	_hov[h.left] = null; if aiming and not h.left: return false
	var r := h.ray(); var o: Vector3 = r[0]; var d: Vector3 = r[1]; var best = null; var ba := 1.0
	for s in spots: var e: Vector3 = s.p - o; var a: float = e.angle_to(d) / float(s.tol); if a < ba: ba = a; best = s
	if best == null and M.mode == "SEAT": best = _sky(d)
	if best == null: return false
	_hov[h.left] = best; h.over_ui = true; var L := minf((best.p - o).length(), 6.0); h.beam.visible = true; h.beam.scale = Vector3(1, 1, L); if L < 6.0: h.dot.visible = true; h.dot.global_position = best.p
	if h.hit("trigger"): h.buzz(.4, .04); Sfx.play("click"); (best.f as Callable).call()
	return true
func _sky(d: Vector3): ## 하늘의 천체
	var best: Body = null; var ba := .06
	for b in M.space.bodies:
		if b == M.space.hide_body: continue
		var w: Vector3 = M.space.frame * b.dir; if M.loc == "SURF" and w.y < .02: continue
		var a := maxf(d.angle_to(w) - asin(minf(b.R / maxf(b.dist, 1), 1)), 0.0) + (.03 if b == M.near_body and M.loc == "SPACE" else 0.0) + (.03 if b.parent and not b.parent.is_star() and d.angle_to(M.space.frame * b.parent.dir) < .12 and b.dir.angle_to(b.parent.dir) < .03 else 0.0); if a < ba: ba = a; best = b
	return {"p": M.player.head() + M.space.frame * best.dir * 60.0, "label": best.name, "f": show_body.bind(best), "body": best} if best else null
func pick_sky(h: Hand) -> void: ## 빈 하늘을 눌렀을 때: 점프할 별 찾기
	var sd: Vector3 = M.space.frame.transposed() * h.ray()[1]; var best := {}; var ba := .04; var here: Vector3 = M.space.star.pos
	for s in G.cat.near(here, G.jump_range(), M.space.star.gal, 80): if s.id != M.space.star.id: var a := sd.angle_to((s.pos as Vector3) - here); if a < ba: ba = a; best = s
	if not best.is_empty(): show_star(best)

# ---------- 목적지 창 ----------
func _open(dir: Vector3, title: String, sub: String, L: Array) -> void:
	var h: Vector3 = M.player.head(); var f := Vector3(dir.x, clampf(dir.y - .16, -.35, .55), dir.z).normalized(); if Vector2(f.x, f.z).length() < .3: f = (M.player.head_yaw() * Vector3(0, .3, -1)).normalized()
	pop.global_transform = Transform3D(Basis.looking_at(f, Vector3.UP), h + f * .85); var me: Menus = M.menus; var root := PanelContainer.new(); root.theme = me._th; root.set_anchors_preset(Control.PRESET_FULL_RECT); var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 10); root.add_child(v)
	var t := me.lab(v, title, 40, Color(1, .85, .5)); t.clip_text = true; me.para(v, sub, 24, Color(.75, .9, 1)); var sp := Control.new(); sp.size_flags_vertical = Control.SIZE_EXPAND_FILL; v.add_child(sp); var r := me.row(v)
	for q in L: var b := me.btn(r, q[0], q[1]); b.size_flags_horizontal = Control.SIZE_EXPAND_FILL; b.custom_minimum_size.y = 84; b.add_theme_font_size_override("font_size", 32)
	pop.reset_nav(); pop.set_ui(root); pop.visible = true; M.panel.visible = false; _pop_t = 14.0
static func land_word(b: Body) -> Array: return ["도킹", "dock"] if b.kind == "station" else (["진입", "land"] if b.is_gas() else (["착륙", "land"] if b.landable() else ["", ""]))
func show_body(b: Body) -> void:
	pop_b = b; M.target = b; M.ship.set_orrery(M.space.bodies, b); var L := [["가기", go.bind(b)]]; var w := land_word(b); if w[0] != "": L.append([w[0], go.bind(b, w[1])])
	L.append(["닫기", func(): pop.visible = false]); _open(M.space.frame * b.dir, b.name, "%s · %s" % [b.kind_ko(), U.dist_str(maxf(b.dist - b.R, 0))], L)
func show_star(s: Dictionary) -> void:
	M.menus.sel_star = s; var d := (s.pos as Vector3).distance_to(M.space.star.pos); _open(M.space.frame * ((s.pos as Vector3) - (M.space.star.pos as Vector3)).normalized(), s.name.split(" (")[0], "별 · %.1f 광년 · 연료 %d" % [d * 3.2616, G.jump_cost(minf(d, G.jump_range()))], [["점프", go_star.bind(s)], ["별지도", func(): pop.visible = false; M.show_menu("map")], ["닫기", func(): pop.visible = false]])

# ---------- 지금 할 수 있는 일 (메뉴, 계기판) ----------
func extras() -> Array: ## [[이름, 함수], ...]
	var L := []; if M.busy: return L
	if active() or M.landing or M.tour: L.append(["멈추기", cancel])
	match M.mode:
		"SEAT", "CABIN":
			if M.landed: L.append(["내리기", M.exit_ship]); L.append(["이륙", M.takeoff])
			elif M.loc == "SURF" and not M.landing and not M.near_body.is_gas(): L.append(["착륙", go.bind(M.surface.body, "land")])
			if M.loc == "SURF" and not M.landed: L.append(["우주로", M.leave_surface])
			if M.loc == "SPACE" and M.near_body and not active():
				for b in M.stations: if b.dist < 5000: L.append(["도킹", M.dock.bind(b)])
				if M.near_body.landable() and M.near_body.dist < M.near_body.R * 3.4: L.append(["%s %s" % [M.near_body.name, land_word(M.near_body)[0]], go.bind(M.near_body, "land")])
			L.append(["객실로", M.stand] if M.mode == "SEAT" else ["조종석", M.sit])
		"FOOT": L.append(["함선 타기", ride])
		"EVA": L.append(["함선 타기", ride])
		"LOUNGE": L.append(["출항", M.undock])
	return L
func line() -> String: ## 가는 동안 보이는 한 줄
	if trip.is_empty() and not (M.auto and M.target and not M.orbiting): return ""
	if trip.has("star") and M.auto: return "%s 가는 길: 별에서 연료 충전 중 %d%%" % [trip.n, G.d.fuel / G.fuel_max() * 100]
	if M.auto and M.target: var b: Body = M.target; var e := maxf(b.dist - b.R * 2.7, 0.0); return "%s(으)로 이동 중   남은 거리 %s   %s" % [b.name, U.dist_str(e), U.speed_str(M.speed)]
	return "%s(으)로 이동 중" % trip.get("n", "")
