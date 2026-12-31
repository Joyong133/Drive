class_name Field
extends Node3D
## 정거장 근처 소행성 지대 + 폭주 드론
const CNT := 130
var rocks: Array = []
var mm: Array = []
var drones: Array = []
var center := Vector3(5200, 900, -7600)
var _t := 0.0
static var _rm: ShaderMaterial
static func _rock() -> ShaderMaterial:
	if _rm == null: _rm = U.shader_mat("res://shaders/astrock.gdshader"); _rm.set_shader_parameter("ta", U.tex_arr("res://assets/tex/ground_a.webp")); _rm.set_shader_parameter("tn", U.tex_arr("res://assets/tex/ground_n.webp"))
	return _rm
func build(b: Body) -> void:
	var r := U.rng(b.seed + 9); 
	for i in CNT:
		var R := 6.0 + pow(r.randf(), 4) * 130.0; var p := Vector3(r.randfn(0, 1), r.randfn(0, .3), r.randfn(0, 1)) * 1500.0; var li: Array = b.parent.ores if not b.parent.ores.is_empty() else Gen.ORES.slice(0, 5); var o: String = li[r.randi() % li.size()] if r.randf() < .7 else Gen.ORES[r.randi() % 9]
		rocks.append({"p": p, "r": R, "ore": o, "n": 2 + int(R / 9), "hp": 1.0, "k": i % 3, "i": 0, "b": Basis(Vector3(r.randf(), r.randf(), 1).normalized(), r.randf() * TAU).scaled(Vector3.ONE * R)})
	for k in 3:
		var m := MultiMesh.new(); m.transform_format = MultiMesh.TRANSFORM_3D; m.mesh = Structs.asteroid(k); var l := rocks.filter(func(q): return q.k == k); m.instance_count = l.size(); for j in l.size(): m.set_instance_transform(j, Transform3D(l[j].b, l[j].p)); l[j].i = j
		var mi := MultiMeshInstance3D.new(); mi.multimesh = m; mi.material_override = _rock(); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi); mm.append(m)
	position = center
func kill(q: Dictionary) -> void: mm[q.k].set_instance_transform(q.i, Transform3D(Basis.from_scale(Vector3.ONE * .001), q.p)); q.hp = 0.0

func raycast(o: Vector3, d: Vector3, mx: float):
	## 로컬 좌표 광선. {t, rock|drone}
	var best := mx; var hit = null
	for q in rocks:
		if q.hp <= 0: continue
		var c: Vector3 = q.p - o; var t := c.dot(d); if t < 0: continue
		var h := (c - d * t).length(); if h < q.r and t - q.r * .7 < best: best = maxf(t - sqrt(q.r * q.r - h * h) * .9, 0.0); hit = {"t": best, "rock": q}
	for q in drones: var c: Vector3 = q.n.position - o; var t := c.dot(d); if t > 0 and (c - d * t).length() < 7.0 + t * .012 and t < best: best = t; hit = {"t": t, "drone": q}
	return hit

func tick(dt: float, ship: Vector3, want: int) -> void:
	_t += dt
	while drones.size() < mini(want, 3): var n := Structs.drone(); add_child(n); drones.append({"n": n, "hp": 1.0, "ph": randf() * 99.0, "c": ship}); n.position = ship + Vector3(randfn(0, 300), 0, randfn(0, 300)); n.scale = Vector3.ONE * 1.8
	for q in drones: q.c = (q.c as Vector3).lerp(ship, minf(dt * .25, 1)); q.ph += dt; var a: float = q.ph * .32; var p: Vector3 = q.c + Vector3(sin(a) * 220, sin(a * 1.7) * 70, cos(a * .8) * 260 - 60); var f: Vector3 = p - q.n.position; q.n.position = p; if f.length() > .01: q.n.basis = Basis.looking_at(f.normalized(), Vector3.UP if absf(f.normalized().y) < .95 else Vector3.RIGHT).scaled(Vector3.ONE * 1.8)
