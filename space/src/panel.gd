class_name VRPanel
extends Node3D
## 공중에 뜨는 터치 패널: SubViewport UI + 레이저/손끝 입력
var vp: SubViewport
var size_m := Vector2(1, .7)
var ui: Control
var quad: MeshInstance3D
var _down := false
var _last := Vector2.ZERO
var clickable := true
var who: Hand = null                 # 지금 이 창을 쓰는 손
var _st := {true: {}, false: {}}     # 손별 상태 {in, arm, pr, lk, block, mv, lp, sp}
var bold := false                    # 메뉴 창: 굵은 레이저와 스틱 선택을 쓴다
# 스틱으로 칸 고르기
var cur: Control = null              # 지금 고른 칸
var star := -1                       # 별지도 위라면 고른 별
var sk := false                      # 마지막으로 움직인 것이 스틱인가. 레이저를 크게 움직이면 레이저로 돌아간다
var _cp := Vector2(-1, -1)           # 고른 칸의 자리: 화면을 새로 그려도 같은 자리를 잇는다
var _list: Array = []                # 고를 수 있는 칸 [{c, i, r}]
var _age := 0
var _rep := 0.0
var _dir := Vector2.ZERO
var _free := false                   # 열린 뒤 스틱이 한 번 가운데로 왔다
var _mark: Panel

static func make(px: Vector2i, m: Vector2, hz := false) -> VRPanel:
	var p := VRPanel.new(); p.size_m = m; p.vp = SubViewport.new(); p.vp.size = px; p.vp.transparent_bg = true; p.vp.disable_3d = true; p.vp.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE if hz else SubViewport.UPDATE_DISABLED; p.add_child(p.vp)
	var q := QuadMesh.new(); q.size = m; var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mt.albedo_texture = p.vp.get_texture(); mt.render_priority = 20; mt.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR; mt.cull_mode = BaseMaterial3D.CULL_DISABLED; p.quad = U.inst(p, q, mt)
	var sb := StyleBoxFlat.new(); sb.bg_color = Color(1, .8, .3, .16); sb.border_color = Color(1, .82, .35); sb.set_border_width_all(4); sb.set_corner_radius_all(12); p._mark = Panel.new(); p._mark.add_theme_stylebox_override("panel", sb); p._mark.mouse_filter = Control.MOUSE_FILTER_IGNORE; p._mark.z_index = 50; p._mark.visible = false; p.vp.add_child(p._mark)
	return p

func menu_style() -> void: ## 메뉴 창으로 쓴다: 굵은 레이저, 스틱 선택, 위에 안내 한 줄
	bold = true; var l := U.label(self, "레이저로 가리키고 트리거   ·   스틱으로 칸 이동, A로 선택   ·   B 닫기", .019, Vector3(0, size_m.y / 2 + .022, .004), Color(.75, .92, 1)); l.render_priority = 26; l.outline_render_priority = 25

func set_ui(c: Control) -> void:
	if ui: ui.queue_free()
	ui = c; vp.add_child(c); _age = 0; _list = []; redraw()

func redraw() -> void: vp.render_target_update_mode = SubViewport.UPDATE_ONCE if vp.render_target_update_mode != SubViewport.UPDATE_WHEN_VISIBLE else SubViewport.UPDATE_WHEN_VISIBLE

func ray(o: Vector3, d: Vector3) -> Dictionary:
	if not is_visible_in_tree() or not clickable: return {}
	var i := global_transform.affine_inverse(); var a := i * o; var b := i.basis * d
	if absf(b.z) < 1e-5: return {}
	var t := -a.z / b.z
	if t < 0.0 or a.z < 0.0: return {}
	var h := a + b * t; var u := Vector2(h.x / size_m.x + .5, .5 - h.y / size_m.y)
	if u.x < 0 or u.y < 0 or u.x > 1 or u.y > 1: return {}
	return {"t": t, "uv": u, "p": global_transform * h}

func point(uv: Vector2, pressed: bool) -> void:
	var p := uv * Vector2(vp.size); var m := InputEventMouseMotion.new(); m.position = p; m.global_position = p; m.relative = p - _last; m.button_mask = MOUSE_BUTTON_MASK_LEFT if _down else 0; vp.push_input(m, true); _last = p
	if pressed != _down:
		_down = pressed; var b := InputEventMouseButton.new(); b.button_index = MOUSE_BUTTON_LEFT; b.pressed = pressed; b.position = p; b.global_position = p; b.button_mask = MOUSE_BUTTON_MASK_LEFT if pressed else 0; vp.push_input(b, true)

func leave() -> void:
	if _down: point(_last / Vector2(vp.size), false)
	var m := InputEventMouseMotion.new(); m.position = Vector2(-99, -99); vp.push_input(m, true)

func drop(h: Hand) -> void: ## 손이 창을 벗어났다
	_st[h.left] = {}; if who == h: who = null; leave()

func feed(h: Hand, laser := true) -> bool: ## 레이저와 손끝을 받는다. 이 창을 가리키는 중이면 true. laser=false 면 손끝만
	if not is_visible_in_tree() or not clickable: drop(h); return false
	var s: Dictionary = _st[h.left]; var q := global_transform.affine_inverse() * h.tip; var u := Vector2(q.x / size_m.x + .5, .5 - q.y / size_m.y); var press := false; var hit := {}
	if u.x > 0 and u.y > 0 and u.x < 1 and u.y < 1 and absf(q.z) < .07: # 손끝으로 직접 누르기
		if q.z > .014: s["arm"] = true
		press = s.get("arm", false) and q.z < (.012 if _down and who == h else .003); hit = {"uv": u, "p": global_transform * Vector3(q.x, q.y, .002), "t": 0.0}
	else:
		s["arm"] = false
		if laser: var r := h.ray(); hit = ray(r[0], r[1])
	if hit.is_empty(): drop(h); return false
	# 트리거를 당기며 손이 흔들려도 처음 겨눈 곳이 눌리게 잠깐 고정한다
	if h.trigger < .1 or not s.has("lk"): s["lk"] = hit.uv
	elif ((hit.uv - (s.lk as Vector2)) * Vector2(vp.size)).length() < 60.0: hit.uv = s.lk
	var px: Vector2 = hit.uv * Vector2(vp.size); s["mv"] = lerpf(s.get("mv", 0.0), px.distance_to(s.get("lp", px)), .25); s["lp"] = px
	s["block"] = h.trigger > .55 and (s.get("block", false) or not s.get("in", false)) # 누른 채 들어온 것은 무시
	press = press or (h.trigger > .55 and not s.get("block", false)); s["in"] = true; var edge: bool = press and not s.get("pr", false); s["pr"] = press
	if who != h and (who == null or edge or s.mv > float(_st[who.left].get("mv", 0.0)) + 1.5): # 누르거나 더 움직인 손이 주인이 된다
		if who: leave()
		who = h
	h.over_ui = true; if edge: h.buzz(.4, .03)
	if hit.t > .02:
		if bold: h.laser(hit.t, true)
		else: h.beam.visible = true; h.beam.scale = Vector3(1, 1, hit.t)
	h.dot.visible = true; h.dot.global_position = hit.p; if who != h: return true
	if sk:
		if not s.has("sp"): s["sp"] = px
		if hit.t > .02 and px.distance_to(s.sp) < 90.0: # 스틱으로 고른 칸을 그대로 둔다
			if edge: act()
			return true
		sk = false
	point(_snap(px) / Vector2(vp.size), press); if not bold: return true
	var hc := vp.gui_get_hovered_control(); if hc is Button and not (hc as Button).disabled and hc != cur: cur = hc; star = -1; _cp = hc.get_global_rect().get_center()
	if hc and hc.has_method("dots"): cur = hc; star = hc.get("_hov")
	return true

func _snap(p: Vector2) -> Vector2: ## 칸 사이의 빈 곳을 겨누면 가장 가까운 칸으로
	var best := 34.0; var o := p
	for q in _list:
		var r: Rect2 = q.r; if not is_instance_valid(q.c): continue
		if r.has_point(p) or (q.i >= 0 and (q.c as Control).get_global_rect().has_point(p)): return p
		var n := Vector2(clampf(p.x, r.position.x + 4, r.end.x - 4), clampf(p.y, r.position.y + 4, r.end.y - 4)); var d := n.distance_to(p); if d < best: best = d; o = n
	return o

# ---------- 스틱으로 칸 고르기 ----------
func reset_nav() -> void: cur = null; star = -1; _cp = Vector2(-1, -1); sk = false; _free = false
func act() -> void: ## 고른 칸 누르기
	if cur == null or not is_instance_valid(cur) or cur.is_queued_for_deletion() or not is_visible_in_tree(): return
	if star >= 0: cur.call("pick", star)
	elif cur is Button and not (cur as Button).disabled: (cur as Button).pressed.emit()

func _items() -> Array:
	var L := []; if ui == null: return L
	for n in ui.find_children("*", "Control", true, false):
		if n is Button and n.is_visible_in_tree() and not n.disabled and n.size.x > 1: L.append({"c": n, "i": -1, "r": n.get_global_rect()})
		elif n.has_method("dots"):
			var k := 0; for p: Vector2 in n.dots(): L.append({"c": n, "i": k, "r": Rect2(n.global_position + p - Vector2(12, 12), Vector2(24, 24))}); k += 1
	return L

func _pick(q: Dictionary) -> void: cur = q.c; star = q.i; _cp = (q.r as Rect2).get_center(); if q.i >= 0: cur.call("hov", q.i)

func _go(d: Vector2, h: Hand) -> void:
	sk = true; leave(); var A := Rect2(_cp - Vector2(12, 12), Vector2(24, 24)) if star >= 0 or cur == null else cur.get_global_rect(); var best := {}; var bc := 1e9; var ca := A.get_center()
	for q in _list:
		if not is_instance_valid(q.c) or (q.c == cur and q.i == star): continue
		var B: Rect2 = q.r; var cb := B.get_center(); var gap := 0.0; var cross := 0.0; var off := 0.0
		if (cb - ca).dot(d) < 4.0 or (d.y != 0 and cur != null and q.c.has_meta("tab") != cur.has_meta("tab")): continue # 위아래로는 목록과 내용을 넘나들지 않는다
		if d.x != 0:
			if (B.position.x < A.position.x + 4) if d.x > 0 else (B.end.x > A.end.x - 4): continue
			gap = B.position.x - A.end.x if d.x > 0 else A.position.x - B.end.x; cross = maxf(B.position.y - A.end.y, A.position.y - B.end.y) * 4.0; off = absf(cb.y - ca.y)
		else:
			if (B.position.y < A.position.y + 4) if d.y > 0 else (B.end.y > A.end.y - 4): continue
			gap = B.position.y - A.end.y if d.y > 0 else A.position.y - B.end.y; cross = maxf(B.position.x - A.end.x, A.position.x - B.end.x) * 1.5; off = absf(cb.x - ca.x)
		var c := maxf(gap, 0) + maxf(cross, 0) + off * .3; if c < bc: bc = c; best = q
	if best.is_empty(): # 오른쪽 끝에서 더 밀면 다음 쪽
		if d.x > 0: for q in _list: if is_instance_valid(q.c) and q.c.has_meta("next"): Sfx.play("click"); (q.c as Button).pressed.emit(); return
		return
	if best.c.has_meta("tab") and not (cur != null and cur.has_meta("tab")): # 내용에서 왼쪽 목록으로 갈 때는 지금 열린 항목으로
		for q in _list: if q.c.get_meta("tab", 0) == 1 and (q.c as Button).button_pressed: best = q
	_pick(best); Sfx.play("hover"); h.buzz(.25, .02)
	if cur.get_meta("tab", 0) == 1 and not (cur as Button).button_pressed: (cur as Button).pressed.emit() # 왼쪽 목록은 옮기는 대로 화면이 바뀐다

func nav(dt: float, hs: Array) -> void:
	if not is_visible_in_tree(): _free = false; _mark.visible = false; return
	_age += 1; if _age < 3: return # 칸 배치가 끝난 뒤
	if _age == 3: _list = _items()
	if cur == null or not is_instance_valid(cur) or cur.is_queued_for_deletion() or not cur.is_inside_tree():
		cur = null; star = -1; var bd := 1e9; var b := {}
		for q in _list:
			var d: float = (q.r as Rect2).get_center().distance_to(_cp) if _cp.x >= 0 else (0.0 if q.c.has_meta("def") else 1.0 if not q.c.has_meta("tab") else 2.0); if d < bd: bd = d; b = q
		if not b.is_empty(): _pick(b)
	var s := Vector2.ZERO; var hh: Hand = null
	for h: Hand in hs: if h.active() and not h.bare and h.grab_id == "" and h.stick.length() > s.length(): s = h.stick; hh = h
	if s.length() < .35: _free = true; _dir = Vector2.ZERO
	elif s.length() > .55 and _free:
		var hz := absf(s.x) > absf(s.y) * (1.6 if _dir.y != 0 else .62 if _dir.x != 0 else 1.0); var d := Vector2(signf(s.x), 0) if hz else Vector2(0, -signf(s.y)); _rep -= dt; _st[true].erase("sp"); _st[false].erase("sp")
		if d != _dir: _dir = d; _rep = .4; _go(d, hh)
		elif _rep <= 0: _rep = .14; _go(d, hh)
	_mark.visible = cur != null and is_instance_valid(cur) and (star >= 0 or cur is Button); if not _mark.visible: return
	var r := Rect2(cur.global_position + (cur.call("dots")[star] as Vector2) - Vector2(17, 17), Vector2(34, 34)) if star >= 0 else cur.get_global_rect().grow(4); _mark.position = r.position; _mark.size = r.size
