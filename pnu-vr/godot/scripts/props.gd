extends Node3D
## 야외 소품과 노면 표시. 종류마다 MultiMesh 하나, 걸어가면서 가까운 것만 담는다.
const CELL := 32.
var D: Dictionary; var buf: PackedFloat32Array; var T := []; var last := Vector3(1e9, 0, 0); var mo: ShaderMaterial; var mn: ShaderMaterial; var marks := []; var full := 1.
# 종류별 보이는 거리(없으면 크기로 계산)
const FAR := {arch = 900., clockt = 700., gatep = 500., floodl = 600., lampA = 190., lampB = 120., bus = 260., plate = 130., totem = 110., busstop = 200., goal = 200., flag0 = 240., flag1 = 240., flag2 = 240., goaln = 60., sgoaln = 45., tnetn = 60., fencen = 95., fencep = 130., tnet = 110.}
func setup(w):
	D = load("res://gen/oplace.res").d; buf = D.buf; var p := {ta = "interior_a", tn = "interior_n", od = "odec_a", env_tex = "env"}; mo = w.mat("oprop", p); mn = w.mat("onet", p)
	for n in D.idx:
		var q = D.idx[n]; var bb: Array = D.box[n]; var sz := maxf(maxf(bb[3] - bb[0], bb[4] - bb[1]), bb[5] - bb[2]); var far: float = FAR.get(n, clampf(sz * 42., 38., 150.)); var c := {}
		for i in range(int(q[0]), int(q[0]) + int(q[1])):
			var k := Vector2i(floori(buf[i * 20 + 3] / CELL), floori(buf[i * 20 + 11] / CELL))
			if not c.has(k): c[k] = PackedInt32Array()
			c[k].append(i)
		var t := {n = n, far = far, c = c, L = [], net = n in ["goaln", "sgoaln", "tnetn", "fencen"], near = 26. if n.begins_with("car") else 1e9}; T.append(t)
	if DirAccess.dir_exists_absolute("res://gen/mark"):
		var m = w.mat("mark", {od = "odec_a", noise = "noise", env_tex = "env"}); m.set_shader_parameter("lm", w.ground_mat.get_shader_parameter("lm")); m.render_priority = -1
		for f in w.files("mark"): var i = w.inst(load(f), m, self); i.visibility_range_end = 230.; marks.append(i)
func node(t: Dictionary, l: int) -> MultiMeshInstance3D:
	while t.L.size() <= l: t.L.append(null)
	if t.L[l] == null:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = load("res://gen/oprop/%s%s.res" % [t.n, "_1" if l == 1 else ""]); var i := MultiMeshInstance3D.new(); i.multimesh = mm; i.material_override = mn if t.net else mo; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(i); t.L[l] = i
	return t.L[l]
func put(t: Dictionary, l: int, b: PackedFloat32Array, bb: AABB):
	if b.is_empty() and (t.L.size() <= l or t.L[l] == null): return
	var i := node(t, l); i.multimesh.custom_aabb = bb; i.multimesh.instance_count = b.size() / 20; i.visible = b.size() > 0
	if b.size(): i.multimesh.buffer = b
func update(p: Vector3, force := false):
	if not force and Vector2(p.x - last.x, p.z - last.z).length() < 5.: return
	last = p
	for t in T:
		var far: float = t.far * full; var a := PackedFloat32Array(); var b := PackedFloat32Array(); var n := ceili(far / CELL); var c0 := Vector2i(floori(p.x / CELL), floori(p.z / CELL)); var lo := Vector3(1e9, 1e9, 1e9); var hi := -lo
		var S = t.c.keys() if t.c.size() < (2 * n + 1) * (2 * n + 1) else null
		if S == null:
			S = []
			for i in range(-n, n + 1):
				for j in range(-n, n + 1): if t.c.has(c0 + Vector2i(i, j)): S.append(c0 + Vector2i(i, j))
		for k in S:
			if absi(k.x - c0.x) > n or absi(k.y - c0.y) > n: continue
			for i in t.c[k]:
				var q := Vector3(buf[i * 20 + 3], buf[i * 20 + 7], buf[i * 20 + 11]); var d := Vector2(q.x - p.x, q.z - p.z).length()
				if d > far: continue
				lo = lo.min(q); hi = hi.max(q)
				if d < t.near: a.append_array(buf.slice(i * 20, i * 20 + 20))
				else: b.append_array(buf.slice(i * 20, i * 20 + 20))
		var bb := AABB(lo, hi - lo).grow(14.) if hi.x > -1e8 else AABB(); put(t, 0, a, bb)
		if t.near < 1e8: put(t, 1, b, bb)
