extends Node3D
## 야외 소품과 노면 표시. 종류마다 MultiMesh 하나(차는 LOD1 하나 더), 걸어가면서 가까운 칸만 담는다.
var D: Dictionary; var T := []; var last := Vector3(1e9, 0, 0); var lq := 1.; var mo: ShaderMaterial; var mn: ShaderMaterial; var mp: ShaderMaterial; var W; var marks := []; var jobs: Array[Callable] = []; const STEP := 5.
# 종류별 보이는 거리(없으면 크기로 계산)
const FAR := {arch = 900., clockt = 700., gatep = 500., floodl = 600., lampA = 190., lampB = 120., bus = 260., plate = 130., totem = 110., busstop = 200., goal = 200., flag0 = 240., flag1 = 240., flag2 = 240., goaln = 60., sgoaln = 45., tnetn = 60., fencen = 95., fencep = 130., tnet = 110., tnet3 = 140., tnet3g = 110., utow = 700., uwall = 200., ghouse = 240., gbox = 200., ltn = 450., ltng = 200., lts = 450., ltsg = 200., pbs = 260., pbsg = 120., pbn = 260., pbng = 120., floodp = 500., tlamp = 220., fgoal = 160., gbal = 110., gbalg = 80., mstone = 200., s1016 = 200., sclock = 150., blamp = 130., blamp1 = 130., pergc = 260., perg = 200., let0 = 110., let1 = 110., let2 = 110., hplate = 60., nsign = 140., ringw = 150.}
const NET := ["goaln", "sgoaln", "tnetn", "fencen", "ltng", "ltsg", "pbsg", "pbng", "gbalg", "tnet3g", "wat0", "wat1", "wat2", "wat3", "wat4", "wat5"]      # 비치는 것(그물, 유리)
func setup(w):
	D = load("res://gen/oplace.res").d; var buf: PackedFloat32Array = D.buf; var p := {ta = "interior_a", tn = "interior_n", od = "odec_a", ga = "ground_a", gn = "ground_n", env_tex = "env"}; W = w; mo = w.mat("oprop", p); mn = w.mat("onet", p); p.pl = "park_l"; p.pc = "park_c"; mp = w.mat("opark", p)
	for n0 in D.idx:
		var u: bool = n0.begins_with("pk_"); var n: String = n0.trim_prefix("pk_"); var q = D.idx[n0]; var bb: Array = D.box[n]; var sz := maxf(maxf(bb[3] - bb[0], bb[4] - bb[1]), bb[5] - bb[2]); var far: float = FAR.get(n, clampf(sz * 42., 38., 150.)); var car: bool = n.begins_with("car"); var cs := 8. if car else clampf(far / 6., 6., 32.); var c := {}
		for i in range(int(q[0]), int(q[0]) + int(q[1])):
			var r := buf.slice(i * 20, i * 20 + 20); var k := Vector2i(floori(r[3] / cs), floori(r[11] / cs)); var v := Vector3(r[3], r[7], r[11])
			if not c.has(k): c[k] = [PackedFloat32Array(), v, v]
			c[k][0].append_array(r); c[k][1] = v.min(c[k][1]); c[k][2] = v.max(c[k][2])
		T.append({n = n, far = 95. if u else far, c = c, L = [], net = n in NET, near = (18. if u else 26.) if car else 1e9, sz = sz, u = u})          # u: 지하주차장 안에 있는 것
	if DirAccess.dir_exists_absolute("res://gen/mark"):
		var m = w.mat("mark", {od = "odec_a", noise = "noise", env_tex = "env"}); m.set_shader_parameter("lm", w.ground_mat.get_shader_parameter("lm")); m.set_shader_parameter("lc", w.ground_mat.get_shader_parameter("lc")); m.render_priority = -1
		for f in w.files("mark"): var i = w.inst(load(f), m, self); i.visibility_range_end = 230.; marks.append(i)
func node(t: Dictionary, l: int) -> MultiMeshInstance3D:
	while t.L.size() <= l: t.L.append(null)
	if t.L[l] == null:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = load("res://gen/oprop/%s%s.res" % [t.n, "_1" if l == 1 else ""]); var i := MultiMeshInstance3D.new(); i.multimesh = mm; i.material_override = mp if t.u else mn if t.net else mo; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; (W.pk.und if t.u else self).add_child(i); t.L[l] = i
	return t.L[l]
func put(t: Dictionary, l: int, b: PackedFloat32Array, bb: AABB):
	if b.is_empty() and (t.L.size() <= l or t.L[l] == null): return
	var i := node(t, l); var c := b.size() / 20; i.visible = c > 0
	if i.multimesh.instance_count != c: i.multimesh.instance_count = c
	if c: i.multimesh.custom_aabb = bb; i.multimesh.buffer = b
func one(t: Dictionary, p: Vector3, q: float):
	if t.u and not W.pk.on: return
	var far: float = t.far * (q if t.far < 400. else 1.); var a := PackedFloat32Array(); var b := PackedFloat32Array(); var la := Vector3(1e9, 1e9, 1e9); var ha := -la; var lb := la; var hb := ha
	for k in t.c:
		var c = t.c[k]; var lo: Vector3 = c[1]; var hi: Vector3 = c[2]; var d := Vector2(maxf(maxf(lo.x - p.x, p.x - hi.x), 0.), maxf(maxf(lo.z - p.z, p.z - hi.z), 0.)).length()
		if d > far: continue
		if d < t.near: a.append_array(c[0]); la = la.min(lo); ha = ha.max(hi)
		else: b.append_array(c[0]); lb = lb.min(lo); hb = hb.max(hi)
	put(t, 0, a, AABB(la, ha - la).grow(t.sz + 1.) if a.size() else AABB())
	if t.near < 1e8: put(t, 1, b, AABB(lb, hb - lb).grow(t.sz + 1.) if b.size() else AABB())
func want(p: Vector3, q := 1.):
	if jobs.size():
		var t := Time.get_ticks_usec()
		while jobs.size() and Time.get_ticks_usec() - t < 250: jobs.pop_front().call()
	elif Vector2(p.x - last.x, p.z - last.z).length() > STEP or absf(q - lq) > .04:
		last = p; lq = q
		for t in T: jobs.append(one.bind(t, p, q))
func update(p: Vector3, _force := false, q := 1.):
	jobs.clear(); last = p; lq = q
	for t in T: one(t, p, q)
func under(p: Vector3, q := 1.):                  # 지하주차장이 막 보이기 시작했을 때
	for t in T: if t.u: one(t, p, q)
