class_name Traffic
extends Node3D
## 정거장을 드나드는 셔틀과 지나가는 화물선 (정거장 좌표: 도킹구 +Z)
var L: Array = []

func build(sd: int, iss: bool) -> void:
	name = "traffic"; if iss: return
	var r := U.rng(sd + 77)
	for i in 5:
		var fr := i > 2; var n := Structs.model("freighter" if fr else "shuttle", null, Color.from_hsv(r.randf(), .7, .95)); add_child(n)
		for s in ([Vector3(-4, -2.6, 46.5), Vector3(4, -2.6, 46.5), Vector3(0, 3.2, 46.5)] if fr else [Vector3(-2.7, .7, 7.3), Vector3(2.7, .7, 7.3)]): _plume(n, s, 2.3 if fr else .5)
		if fr: var z := r.randf_range(450, 1100); var y := r.randf_range(-260, 260); var a := r.randf_range(-.5, .5); L.append({"n": n, "f": true, "t": r.randf(), "d": 210.0, "a": Vector3(-4200, y, z).rotated(Vector3.UP, a), "b": Vector3(4200, -y, z + 200).rotated(Vector3.UP, a)})
		else: L.append({"n": n, "f": false, "t": r.randf(), "d": r.randf_range(75, 120), "a": _far(r), "b": _far(r)})
	tick(0)

func _far(r: RandomNumberGenerator) -> Vector3: return Vector3(r.randf_range(-1, 1), r.randf_range(-.6, .6), r.randf_range(.5, 1.0)).normalized() * 3200.0

static var _pm: StandardMaterial3D
func _plume(n: Node3D, p: Vector3, s: float) -> void:
	if _pm == null: _pm = StandardMaterial3D.new(); _pm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; _pm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; _pm.vertex_color_use_as_albedo = true; _pm.cull_mode = BaseMaterial3D.CULL_DISABLED
	var m := MB.new(); m.cone(Vector3.ZERO, Vector3(0, 0, 9), .9, 0, 12, Color(.25, .5, 1), false, Color(0, 0, 0)); m.cone(Vector3.ZERO, Vector3(0, 0, 4), .5, 0, 10, Color(.8, .9, 1), false, Color(0, 0, 0)); U.inst(n, m.build(), _pm, p).scale = Vector3.ONE * s

static func bez(a: Vector3, b: Vector3, c: Vector3, t: float) -> Vector3: return a.lerp(b, t).lerp(b.lerp(c, t), t)

func at(q: Dictionary, t: float) -> Vector3:
	if q.f: return (q.a as Vector3).lerp(q.b, t)
	var d := Vector3(0, 0, 96); var m := Vector3(0, 0, 1000)
	if t < .42: var u := t / .42; return bez(q.a, m, d, 1.0 - pow(1.0 - u, 1.9))
	if t > .58: var u := (t - .58) / .42; return bez(d, m, q.b, pow(u, 1.9))
	return d

func tick(dt: float) -> void:
	for q in L:
		q.t = fposmod(q.t + dt / q.d, 1.0); var n: Node3D = q.n; n.visible = q.f or q.t < .43 or q.t > .57; if not n.visible: continue
		var p := at(q, q.t); var v := at(q, minf(q.t + .004, 1.0)) - p
		if v.length() < .01: v = Vector3(0, 0, -1 if q.t < .5 else 1)
		n.position = p; n.basis = Basis.looking_at(v.normalized(), Vector3.UP)
