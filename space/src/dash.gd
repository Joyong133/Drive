class_name DashUI
extends Control
## 조종석 계기판 (900x300)
var M
func _t(p: Vector2, s: String, sz: int, c := Color(.75, .95, 1), al := HORIZONTAL_ALIGNMENT_LEFT, w := -1.0) -> void: draw_string(G.font, p, s, al, w, sz, c)
func _bar(p: Vector2, w: float, v: float, c: Color, name: String) -> void:
	_t(p + Vector2(0, -7), name, 17, Color(.55, .75, .85)); draw_rect(Rect2(p, Vector2(w, 9)), Color(.1, .2, .28)); draw_rect(Rect2(p, Vector2(w * clampf(v, 0, 1), 9)), c)
func _draw() -> void:
	draw_rect(Rect2(0, 0, 900, 300), Color(.008, .025, .045)); for x in [300, 600]: draw_line(Vector2(x, 14), Vector2(x, 286), Color(.15, .4, .55), 1.5)
	# 왼쪽: 속도
	_t(Vector2(18, 34), "속도", 18, Color(.55, .75, .85)); _t(Vector2(18, 84), U.speed_str(M.speed), 44, Color(1, .9, .6)); _bar(Vector2(18, 122), 264, M.ship.throttle, Color(1, .65, .2), "추력"); _bar(Vector2(18, 166), 264, G.d.fuel / G.fuel_max(), Color(.35, .75, 1), "점프 연료  %d" % G.d.fuel); _bar(Vector2(18, 210), 264, float(G.cargo_used()) / G.cargo_max(), Color(.5, 1, .6), "화물  %d/%d" % [G.cargo_used(), G.cargo_max()])
	_t(Vector2(18, 254), "%s  Lv.%d" % [G.rank(), G.level()], 19, Color(1, .85, .5)); _t(Vector2(18, 282), "%s cr" % U.comma(G.d.credits), 21, Color(.6, 1, .7))
	# 가운데: 상태
	var c: Body = M.near_body; _t(Vector2(318, 34), "현재 위치", 18, Color(.55, .75, .85)); _t(Vector2(318, 68), str(M.space.star.get("name", "")).split(" (")[0], 28, Color(.75, .95, 1), HORIZONTAL_ALIGNMENT_LEFT, 274); if c: _t(Vector2(318, 100), "%s  고도 %s" % [c.name.split(" (")[0], U.dist_str(M.altitude())], 21, Color(.75, .95, 1), HORIZONTAL_ALIGNMENT_LEFT, 274)
	var st: String = M.status(); _t(Vector2(318, 140), st, 25, Color(.5, 1, .7)); var a: Dictionary = M.act; if not a.is_empty(): draw_rect(Rect2(316, 158, 268, 46), Color(.9, .6, .15, .25)); draw_rect(Rect2(316, 158, 268, 46), Color(1, .7, .2), false, 2); _t(Vector2(316, 190), "A  " + a.label, 25, Color(1, .88, .55), HORIZONTAL_ALIGNMENT_CENTER, 268)
	var dt := Time.get_datetime_dict_from_unix_time(int(G.time + 946728000.0)); _t(Vector2(318, 240), "%04d.%02d.%02d %02d:%02d UTC%s" % [dt.year, dt.month, dt.day, dt.hour, dt.minute, "  x%d" % G.time_scale if G.time_scale != 1 else ""], 19, Color(.6, .8, .9)); if not G.d.missions.is_empty(): var m: Dictionary = G.d.missions[0]; _t(Vector2(318, 276), "의뢰: %s %d/%d" % [m.title, m.have, m.need], 18, Color(1, .8, .5))
	# 오른쪽: 목표
	_t(Vector2(618, 34), "목표", 18, Color(.55, .75, .85)); var t: Body = M.target
	if t: 
		_t(Vector2(618, 70), t.name, 28, Color(1, .8, .4), HORIZONTAL_ALIGNMENT_LEFT, 274); _t(Vector2(618, 98), U.dist_str(maxf(t.dist - t.R, 0)) + ("   도착 %s" % U.time_str((t.dist - t.R) / M.speed) if M.speed > 10 and (t.dist - t.R) / M.speed < 86400 else ""), 19); var y := 130
		for l in t.facts().split("\n"): _t(Vector2(618, y), l, 17, Color(.7, .87, .95)); y += 25
	else: _t(Vector2(618, 72), "하늘을 가리키고 트리거", 21, Color(.5, .65, .75))
