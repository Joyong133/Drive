class_name DashUI
extends Control
## 조종석 계기판 (900x300)
var M
var zones: Array = []      # 누를 수 있는 칸 [Rect2, 함수]
var _m := Vector2(-99, -99)
func _notification(w: int) -> void:
	if w == NOTIFICATION_MOUSE_EXIT: _m = Vector2(-99, -99)
func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouse: _m = e.position
	if e is InputEventMouseButton and e.pressed: for z in zones: if (z[0] as Rect2).has_point(e.position): Sfx.play("click"); (z[1] as Callable).call(); return
func _key(r: Rect2, t: String, c: Color, f: Callable) -> void:
	var on := r.has_point(_m); draw_rect(r, Color(c.r, c.g, c.b, .55 if on else .22)); draw_rect(r, c.lightened(.4) if on else c, false, 3 if on else 2); _t(r.position + Vector2(0, r.size.y * .5 + 9), t, 25, c.lightened(.55), HORIZONTAL_ALIGNMENT_CENTER, r.size.x); zones.append([r, f])
func _t(p: Vector2, s: String, sz: int, c := Color(.75, .95, 1), al := HORIZONTAL_ALIGNMENT_LEFT, w := -1.0) -> void: draw_string(G.font, p, s, al, w, sz, c)
func _bar(p: Vector2, w: float, v: float, c: Color, name: String) -> void:
	_t(p + Vector2(0, -7), name, 17, Color(.55, .75, .85)); draw_rect(Rect2(p, Vector2(w, 9)), Color(.1, .2, .28)); draw_rect(Rect2(p, Vector2(w * clampf(v, 0, 1), 9)), c)
func _draw() -> void:
	zones.clear()
	draw_rect(Rect2(0, 0, 900, 300), Color(.008, .025, .045)); for x in [300, 600]: draw_line(Vector2(x, 14), Vector2(x, 286), Color(.15, .4, .55), 1.5)
	# 왼쪽: 속도
	_t(Vector2(18, 34), "속도", 18, Color(.55, .75, .85)); _t(Vector2(18, 84), U.speed_str(M.speed), 44, Color(1, .9, .6)); _bar(Vector2(18, 122), 264, M.ship.throttle, Color(1, .65, .2), "추력"); _bar(Vector2(18, 166), 264, G.d.fuel / G.fuel_max(), Color(.35, .75, 1), "점프 연료  %d" % G.d.fuel); _bar(Vector2(18, 210), 264, float(G.cargo_used()) / G.cargo_max(), Color(.5, 1, .6), "화물  %d/%d" % [G.cargo_used(), G.cargo_max()])
	_t(Vector2(18, 254), "%s  Lv.%d" % [G.rank(), G.level()], 19, Color(1, .85, .5)); _t(Vector2(18, 282), "%s cr" % U.comma(G.d.credits), 21, Color(.6, 1, .7))
	# 가운데: 상태
	var c: Body = M.near_body; _t(Vector2(318, 34), "현재 위치", 18, Color(.55, .75, .85)); _t(Vector2(318, 68), str(M.space.star.get("name", "")).split(" (")[0], 28, Color(.75, .95, 1), HORIZONTAL_ALIGNMENT_LEFT, 274); if c: _t(Vector2(318, 100), "%s  고도 %s" % [c.name.split(" (")[0], U.dist_str(M.altitude())], 21, Color(.75, .95, 1), HORIZONTAL_ALIGNMENT_LEFT, 274)
	var st: String = M.status(); _t(Vector2(318, 140), st, 25, Color(.5, 1, .7)); var a: Dictionary = M.act; if not a.is_empty(): _key(Rect2(312, 152, 276, 62), ("" if M.mo else "A  ") + a.label, Color(1, .7, .2), M.do_act)
	elif M.travel.active() or M.landing: _key(Rect2(312, 152, 276, 62), ("" if M.mo else "B  ") + "멈추기", Color(1, .5, .35), M.travel.cancel)
	var dt := Time.get_datetime_dict_from_unix_time(int(G.time + 946728000.0)); _t(Vector2(318, 240), "%04d.%02d.%02d %02d:%02d UTC%s" % [dt.year, dt.month, dt.day, dt.hour, dt.minute, "  x%d" % G.time_scale if G.time_scale != 1 else ""], 19, Color(.6, .8, .9)); if not G.d.missions.is_empty(): var m: Dictionary = G.d.missions[0]; _t(Vector2(318, 276), "의뢰: %s %d/%d" % [m.title, m.have, m.need], 18, Color(1, .8, .5))
	# 오른쪽: 목표
	_t(Vector2(618, 34), "목표", 18, Color(.55, .75, .85)); var t: Body = M.target
	if t: 
		_t(Vector2(618, 70), t.name, 28, Color(1, .8, .4), HORIZONTAL_ALIGNMENT_LEFT, 274); _t(Vector2(618, 98), U.dist_str(maxf(t.dist - t.R, 0)) + ("   도착 %s" % U.time_str((t.dist - t.R) / M.speed) if M.speed > 10 and (t.dist - t.R) / M.speed < (600 if M.auto else 86400) else ""), 19); var y := 130
		for l in Array(t.facts().split("\n")).slice(0, 4): _t(Vector2(618, y), l, 17, Color(.7, .87, .95)); y += 25
	else: _t(Vector2(618, 72), "행성을 가리키고 트리거", 21, Color(.5, .65, .75))
	if t and not M.busy:
		var w: Array = Travel.land_word(t); _key(Rect2(612, 232, 132, 58), "가기", Color(.35, .8, 1), M.travel.go.bind(t)); if w[0] != "": _key(Rect2(756, 232, 132, 58), w[0], Color(.4, 1, .65), M.travel.go.bind(t, w[1]))
	elif not M.busy: _key(Rect2(612, 232, 276, 58), "목적지 고르기", Color(.35, .8, 1), M.show_menu.bind("nav"))
