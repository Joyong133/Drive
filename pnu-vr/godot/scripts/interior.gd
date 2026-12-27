extends Node3D
## 건물 안: 층(복도·앞벽·방·큰 공간)을 필요할 때 붙이고 떼며, 자동문·승강기·충돌선·층 높이를 맡는다.
## 좌표 표는 블렌더 기준(동, 북), 화면은 고도 기준(x, 높이, -북).
var W; var mod: Dictionary; var bld: Dictionary; var dat: PackedFloat32Array; var mt := {}; var ms := {}; var info := {}; var fl := {}; var queue: Array[Callable] = []; var budget := 2.0
const R_VIS := 26.; const R_ROOM := 9.
var lmp: Array[Image] = []
func setup(w): for s in stages(w): s.call()
func stages(w) -> Array[Callable]:
	var L: Array[Callable] = [func(): W = w; var d: Dictionary = load("res://gen/inter.res").d; mod = d.mod; bld = d.bld; dat = d.dat; info = w.bld]; var P: Array = load("res://gen/tex/intlm.res").d.pages
	for b in P: L.append(func():
		var im := Image.new(); im.load_webp_from_buffer(b); im.convert(Image.FORMAT_R8)
		for q in 2: lmp.append(im.get_region(Rect2i(0, 1024 * q, 1024, 1024))))
	L.append(func():
		var lm := Texture2DArray.new(); lm.create_from_images(lmp); lmp = []; var p := {ta = "interior_a", tn = "interior_n", da = "dec_a", lm = lm}
		for n in ["inner", "front", "panel", "corr", "prop", "leaf"]: mt[n] = w.mat("int_" + n, p)
		p.zmode = 1.; mt.stair = w.mat("int_inner", p); mt.pane = w.mat("int_pane", {env_tex = "env"}); var s := ShaderMaterial.new(); s.shader = load("res://shaders/ctl.gdshader"); s.set_shader_parameter("lit", 0.); s.set_shader_parameter("col", Color(.17, .17, .18)); mt.dark = s)
	return L
func mesh(n: String) -> Mesh:
	if not ms.has(n): var f := "res://gen/int/%s.res" % n; ms[n] = load(f) if ResourceLoader.exists(f) else null
	return ms[n]
func rows(first: int, n: int) -> PackedFloat32Array:
	var o := PackedFloat32Array(); var one := PackedFloat32Array([1., 1., 1., 1.])
	for i in range(first, first + n): o.append_array(dat.slice(i * 16, i * 16 + 12)); o.append_array(one); o.append_array(dat.slice(i * 16 + 12, i * 16 + 16))
	return o
func mmi(m: Mesh, mat: Material, buf: PackedFloat32Array, bb: AABB, par: Node) -> MultiMeshInstance3D:
	if m == null or buf.is_empty(): return null
	var q := MultiMesh.new(); q.transform_format = MultiMesh.TRANSFORM_3D; q.use_colors = true; q.use_custom_data = true; q.mesh = m; q.instance_count = buf.size() / 20; q.buffer = buf; q.custom_aabb = bb
	var i := MultiMeshInstance3D.new(); i.multimesh = q; i.material_override = mat; i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; par.add_child(i); return i
func group(g, bb: AABB, par: Node):       # g = [이름, 시작, 개수]
	var n: String = g[0]; var k := n[0]; var nm := n.substr(2); var b := rows(int(g[1]), int(g[2]))
	match k:
		"i": return mmi(W.kitmesh("in_" + nm), mt.panel, b, bb, par)
		"f": return mmi(mesh("f_" + nm), mt.front, b, bb, par)
		"m": return mmi(mesh("m_" + nm), mt.stair if int(mod[nm].zs) == 1 else mt.inner, b, bb, par)
func v3(a, h: float) -> Vector3: return Vector3(a[0], h, -a[1])
func box_of(q, z0: float, z1: float) -> AABB:
	var r := AABB(v3(q[0], z0), Vector3.ZERO)
	for p in q: r = r.expand(v3(p, z1))
	return r.grow(.4)
func zof(b: String, k: int) -> float: return float(info[b].z0) + k * float(info[b].H)
# ---------------------------------------------------------------- 층
func floor_on(b: String, k: int, now := false):
	var key := "%s:%d" % [b, k]
	if fl.has(key): fl[key].t = Time.get_ticks_msec(); return fl[key]
	var R = bld[b].floors.get(str(k))
	if R == null: return null
	var n := Node3D.new(); add_child(n); var z := zof(b, k); var H := float(info[b].H); var bb: AABB = info[b].aabb; bb.position.y = z - .4; bb.size.y = H + .8; bb = bb.grow(.5)
	var F := {n = n, R = R, b = b, k = k, z = z, H = H, bb = bb, rooms = {}, halls = {}, t = Time.get_ticks_msec(), doors = [], leaf = {}, row = int(bld[b].row)}; fl[key] = F; shutvis(b, k, false); var jobs: Array[Callable] = []
	if R.has("mesh"): jobs.append(func(): var c := MeshInstance3D.new(); c.mesh = mesh("c_%s_%d" % [b, int(R.mesh)]); c.material_override = mt.corr; c.position.y = z; c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.add_child(c))
	for g in R.g: jobs.append(func(): group(g, bb, n))
	jobs.append(func(): doors(F))
	for j in jobs:
		if now: j.call()
		else: queue.append(func(): if is_instance_valid(n): j.call())
	return F
func floor_off(key: String): var F = fl[key]; F.n.queue_free(); fl.erase(key); shutvis(F.b, F.k, true)
func room_on(F: Dictionary, i: int):
	if F.rooms.has(i): return
	var r = F.R.rooms[i]; var n := Node3D.new(); F.n.add_child(n); F.rooms[i] = n; var bb := box_of(r.q, F.z, F.z + F.H)
	for g in r.g: group(g, bb, n)
func room_off(F: Dictionary, i: int): F.rooms[i].queue_free(); F.rooms.erase(i)
func hall_on(F: Dictionary, i: int):
	if F.halls.has(i): return
	var h = F.R.halls[i]; var n := Node3D.new(); F.n.add_child(n); F.halls[i] = n; var J: Dictionary = mod[h.m]; var bb := box_of(h.q, F.z - 1., F.z + float(J.H) + 1.)
	for g in h.g: group(g, bb, n)
	var X := v3(h.X, 0.); var Z := -v3(h.Y, 0.); var O := v3(h.O, h.O[2]); var G := {}
	var cs := 11.                                # 가구는 11 m 칸으로 묶는다: 등 뒤 칸은 안 그리고, 먼 칸은 간단한 메시로
	for p in J.get("pl", []):
		var key := "%s|%d|%d" % [p[0], floori(float(p[1]) / cs), floori(float(p[2]) / cs)]
		if not G.has(key): G[key] = PackedFloat32Array()
		var a := deg_to_rad(p[3]); var c := cos(a) * float(p[5]); var s := sin(a) * float(p[5]); var bx := X * c - Z * s; var bz := X * s + Z * c; var o := O + X * float(p[1]) - Z * float(p[2]) + Vector3(0, p[4], 0)
		G[key].append_array([bx.x, 0., bz.x, o.x, 0., float(p[5]), 0., o.y, bx.z, 0., bz.z, o.z, 1., 1., 1., 1., float(p[6]), float(p[7]) * float(h.sky), F.row, 0.])
	for q in G:
		var m := mesh("p_" + q.get_slice("|", 0))
		if m: mmi(m, mt.prop, G[q], bbox(m, G[q]), n)
func bbox(m: Mesh, b: PackedFloat32Array) -> AABB:   # 실제로 놓인 것들만 감싸는 상자
	var a := m.get_aabb(); var r := AABB()
	for i in range(0, b.size(), 20):
		var t := Transform3D(Basis(Vector3(b[i], b[i + 4], b[i + 8]), Vector3(b[i + 1], b[i + 5], b[i + 9]), Vector3(b[i + 2], b[i + 6], b[i + 10])), Vector3(b[i + 3], b[i + 7], b[i + 11])) * a; r = t if i == 0 else r.merge(t)
	return r
func hall_off(F: Dictionary, i: int): F.halls[i].queue_free(); F.halls.erase(i)
# ---------------------------------------------------------------- 문
func doors(F: Dictionary):
	var G := {}; var i := 0
	for d in F.R.doors:       # x y  ox oy  ix iy  폭 높이  종류(a b g 바깥)  경첩  방번호
		var c := v3(d, F.z); var ox := v3([d[2], d[3]], 0.); var iy := v3([d[4], d[5]], 0.); var w := float(d[6]); var ty := int(d[8]); var hg := int(d[9]); var D := {c = c, ox = ox, iy = iy, w = w, ty = ty, t = 0., room = int(d[10]), L = [], i = i}; var nm: String = ["a", "b", "g", "x"][ty]; var two := ty == 3 or hg == 0; var lw := w / 2. if two else w
		for s in ([-1, 1] if two else [-1 if hg < 0 else 1]):
			if not G.has(nm): G[nm] = PackedFloat32Array()
			D.L.append([nm, G[nm].size() / 20, s, lw / {a = .95, b = .80, g = .80, x = .95}[nm], lw]); G[nm].append_array(leafrow(D, D.L[-1], F))
		F.doors.append(D); i += 1
	for e in bld[F.b].evs.size():          # 승강기 문
		var q = bld[F.b].evs[e]
		if F.k > int(q.t): continue
		var ox := v3(q.X, 0.).normalized(); var iy := v3(q.Y, 0.).normalized(); var D := {c = v3(q.O, F.z) + v3(q.X, 0.) * 2. + iy * .08, ox = ox, iy = iy, w = .95, ty = 4, t = 0., room = -1, L = [], i = i, ev = e}
		for s in [-1, 1]:
			if not G.has("e"): G["e"] = PackedFloat32Array()
			D.L.append(["e", G["e"].size() / 20, s, 1., .475]); G["e"].append_array(leafrow(D, D.L[-1], F))
		F.doors.append(D); i += 1
	var bb: AABB = F.bb
	for nm in G:
		F.leaf[nm] = mmi(mesh("l_" + nm), mt.leaf, G[nm], bb, F.n)
		if nm in ["g", "x"]: var P: PackedFloat32Array = G[nm].duplicate(); for q in range(0, P.size(), 20): P[q + 16] = 1. if nm == "x" else 0.
		if nm in ["g", "x"]: F.leaf[nm + "_p"] = mmi(mesh("l_" + nm + "_p"), mt.pane, G[nm], bb, F.n); F.leaf[nm + "_p"].multimesh.set_meta("ext", nm == "x")
	for D in F.doors: move_door(F, D)
func shut(b: String) -> Node3D:                    # 안을 아직 안 불러왔을 때 보이는 닫힌 바깥문
	var n := Node3D.new(); add_child(n)
	for ks in bld[b].floors:
		var F := {row = 0}; var R = bld[b].floors[ks]; var B := PackedFloat32Array(); var Q := PackedFloat32Array(); var z := zof(b, int(ks))
		for d in R.doors:
			if int(d[8]) != 3: continue
			var ox := v3([d[2], d[3]], 0.); var iy := v3([d[4], d[5]], 0.); var D := {c = v3(d, z), ox = ox, iy = iy, w = float(d[6]), ty = 3, t = 0.}; var c: Vector3 = D.c + iy * 1.1 + Vector3(0, 1.45, 0); var s: float = D.w + 1.6
			for g in [-1, 1]: B.append_array(leafrow(D, ["x", 0, g, D.w / 2. / .95, D.w / 2.], F))
			Q.append_array([ox.x * s, 0, -iy.x, c.x, 0, 2.9, 0, c.y, ox.z * s, 0, -iy.z, c.z, 1., 1., 1., 1., 0, 0, 0, 0])
		if B.is_empty(): continue
		var h := Node3D.new(); h.name = "k%s" % ks; n.add_child(h); var bb: AABB = info[b].aabb.grow(2.); mmi(mesh("l_x"), mt.leaf, B, bb, h); var P := B.duplicate()
		for i in range(16, P.size(), 20): P[i] = 1.
		mmi(mesh("l_x_p"), mt.pane, P, bb, h); mmi(quad(), mt.dark, Q, bb, h); h.visible = not fl.has("%s:%s" % [b, ks])
	return n
var _q: ArrayMesh
func quad() -> Mesh:
	if _q == null: _q = ArrayMesh.new(); _q.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, [PackedVector3Array([Vector3(-.5, -.5, 0), Vector3(.5, -.5, 0), Vector3(.5, .5, 0), Vector3(-.5, .5, 0)]), PackedVector3Array([Vector3.BACK, Vector3.BACK, Vector3.BACK, Vector3.BACK]), null, null, null, null, null, null, null, null, null, null, PackedInt32Array([0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2])])
	return _q
func shutvis(b: String, k: int, on: bool):
	var B: Dictionary = info[b]
	if B.has("shut") and is_instance_valid(B.shut) and B.shut.has_node("k%d" % k): B.shut.get_node("k%d" % k).visible = on
func leafxf(D: Dictionary, L: Array) -> Transform3D:
	var s: int = L[2]; var X: Vector3 = D.ox * -s; var Y: Vector3 = D.iy; var o: Vector3 = D.c + D.ox * (s * float(D.w) / 2.); var f := smoothstep(0., 1., float(D.t))
	if D.ty >= 3: o -= X * (f * float(L[4]) * .93); o += Y * (.03 * f)
	else: var a := f * 1.48; var x2 := X * cos(a) + Y * sin(a); Y = Y * cos(a) - X * sin(a); X = x2
	return Transform3D(Basis(X * float(L[3]), Vector3.UP, X.cross(Vector3.UP)), o)          # 거울 뒤집기 대신 반 바퀴 돌린다(면이 안 뒤집히게)
func leafrow(D, L, F) -> PackedFloat32Array:
	var t := leafxf(D, L); var b := t.basis; return PackedFloat32Array([b.x.x, b.y.x, b.z.x, t.origin.x, b.x.y, b.y.y, b.z.y, t.origin.y, b.x.z, b.y.z, b.z.z, t.origin.z, 1., 1., 1., 1., F.row if D.ty != 3 else 0, 0., .25, .06])
func move_door(F: Dictionary, D: Dictionary):
	for L in D.L:
		var t := leafxf(D, L)
		for n in [L[0], L[0] + "_p"]:
			if F.leaf.get(n) != null: F.leaf[n].multimesh.set_instance_transform(L[1], t); if n.ends_with("_p"): F.leaf[n].multimesh.set_instance_custom_data(L[1], Color(1. if D.ty == 3 else 0., 0, 0, 0))
# ---------------------------------------------------------------- 보이는 것 갱신
func inside_quad(q, p: Vector2) -> bool:
	if q.size() != 4:                              # 꺾인 모퉁이 로비
		var r := false; var j: int = q.size() - 1
		for i in q.size():
			if (q[i][1] > p.y) != (q[j][1] > p.y) and p.x < (q[j][0] - q[i][0]) * (p.y - q[i][1]) / (q[j][1] - q[i][1]) + q[i][0]: r = not r
			j = i
		return r
	var s := 0
	for i in 4:
		var a := Vector2(q[i][0], q[i][1]); var b := Vector2(q[(i + 1) % 4][0], q[(i + 1) % 4][1]); var c := (b - a).cross(p - a)
		if absf(c) < 1e-6: continue
		if s == 0: s = signi(int(signf(c)))
		elif signf(c) != s: return false
	return true
func room_at(F: Dictionary, p: Vector2) -> int:
	for i in F.R.rooms.size():
		if inside_quad(F.R.rooms[i].q, p): return i
	return -1
func refresh(F: Dictionary, p: Vector3, all := false):       # 층 F 에서 보일 방/큰 공간 고르기
	var q := Vector2(p.x, -p.z); var here := room_at(F, q) if absf(p.y - F.z - 1.) < F.H * .8 else -1; var same: bool = absf(p.y - F.z) < F.H * .8          # 다른 층의 방·큰 공간은 안 보인다(높은 홀만 예외)
	var tall: bool = not same and F.R.halls.any(func(h): return float(mod[h.m].H) > F.H + .6)      # 난간 통로에서 홀 바닥을 내려다볼 때: 홀에 이어진 트인 방도 보인다
	for i in F.R.rooms.size():
		var r = F.R.rooms[i]; var J: Dictionary = mod[r.m]; var c := (Vector2(r.q[0][0], r.q[0][1]) + Vector2(r.q[2][0], r.q[2][1])) * .5; var d := c.distance_to(q); var on: bool = i == here or (int(J.vis) == 1 and d < (R_VIS if same else 13. if int(J.zs) == 1 else R_VIS if tall else 0.)) or (all and d < R_ROOM)      # 위아래 층은 계단실만 보인다
		if not on:
			for D in F.doors:
				if D.ty < 3 and D.room == int(r.num) and (D.t > .001 or D.get("pre", false)) and inside_quad(r.q, Vector2(D.c.x + D.iy.x * .5, -(D.c.z + D.iy.z * .5))): on = true; break
		if on: room_on(F, i)
		elif F.rooms.has(i): room_off(F, i)
	for i in F.R.halls.size():
		if same or float(mod[F.R.halls[i].m].H) > F.H + .6: hall_on(F, i)
		elif F.halls.has(i): hall_off(F, i)
func locate(p: Vector3) -> Array:          # 블렌더식 위치 -> [건물, 층]
	for b in bld:
		var B: Dictionary = info[b]
		if not B.aabb.grow(.5).has_point(p): continue
		var k := int(floor((p.y - float(B.z0) + .3) / float(B.H)))
		if not bld[b].floors.has(str(k)): continue
		var q := Vector2(p.x, -p.z); var R = bld[b].floors[str(k)]
		for r in R.rooms + R.halls: if inside_quad(r.q, q): return [b, k]
		var hole: bool = bld[b].get("vf", []).any(func(v): return int(v) == k); var pas: Array = bld[b].get("pas", []).map(func(v): return int(v))       # 1층이 뚫린 필로티 밑은 바깥이다
		for i in bld[b].wings.size(): if k <= int(bld[b].wt[i]) and inside_quad(bld[b].wings[i], q) and not (hole and pas.has(i)): return [b, k]
	return []
# ---------------------------------------------------------------- 승강기 칸
var cab := {}
func cab_at(b: String, e: int, y: float) -> Dictionary:       # 칸 하나를 (만들고) 높이 y 에 놓는다
	var key := "%s:%d" % [b, e]; var q = bld[b].evs[e]
	if not cab.has(key):
		var X := v3(q.X, 0.).normalized(); var Y := v3(q.Y, 0.).normalized(); var o := v3(q.O, 0.) + v3(q.X, 0.) * 2. + Y * .17; var r := int(bld[b].row)
		var n := mmi(mesh("l_cab"), mt.leaf, PackedFloat32Array([X.x, 0, -Y.x, 0, X.y, 1, -Y.y, 0, X.z, 0, -Y.z, 0, 1., 1., 1., 1., r, 1., .62, 0.]), AABB(Vector3(-2, -1, -2), Vector3(4, 4, 4)), self); var L := PackedFloat32Array(); for s in 2: L.append_array([X.x, 0, -Y.x, 0, X.y, 1, -Y.y, 0, X.z, 0, -Y.z, 0, 1., 1., 1., 1., r, 0., .34, 0.])
		cab[key] = {n = n, o = o, X = X, Y = Y, y = y, b = b, e = e, d = mmi(mesh("l_e"), mt.leaf, L, AABB(Vector3(-2, -1, -2), Vector3(4, 4, 4)), n), t = -1.}
	cab[key].y = y; cab[key].n.position = cab[key].o + Vector3(0, y, 0); return cab[key]
func cab_doors(b: String, e: int, t: float):          # 칸 안쪽 문 두 짝
	var c = cab.get("%s:%d" % [b, e])
	if c == null or c.t == t: return
	c.t = t; var f := smoothstep(0., 1., t); c.n.multimesh.set_instance_custom_data(0, Color(float(bld[b].row), 1., .62, f))
	for i in 2:
		var s := -1. if i == 0 else 1.; var X: Vector3 = c.X * -s; c.d.multimesh.set_instance_transform(i, Transform3D(Basis(X, Vector3.UP, X.cross(Vector3.UP)), c.X * (s * .475 * (1. + .95 * f)) + c.Y * .025)); c.d.multimesh.set_instance_custom_data(i, Color(float(bld[b].row), 2., s, f))
func preview_at(p: Vector3):
	for key in fl.keys(): floor_off(key)
	var a := locate(p); print("  at ", a)
	if a.is_empty(): return false
	var F = floor_on(a[0], a[1], true)
	for D in F.doors: 
		if D.c.distance_to(p - Vector3(0, 1.6, 0)) < 3.2: D.t = 1.; move_door(F, D)
	for e in bld[a[0]].evs.size(): if a[1] <= int(bld[a[0]].evs[e].t): cab_at(a[0], e, F.z)
	refresh(F, p)
	for k in [a[1] - 1, a[1] + 1]:
		var G = floor_on(a[0], k, true)
		if G: refresh(G, p); G.t = 0
	return true
