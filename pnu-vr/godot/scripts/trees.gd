extends Node3D
## 나무와 관목. 가까이 L0(잎 카드 전부), 중간 L1, 멀리 임포스터.
## 12 m 칸마다 종류별 행을 미리 묶어 두고, 걸어가면 여러 프레임에 나눠 새 목록을 만든 뒤 한 번에 바꾼다.
const R0 := 24.; const R1 := 78.; const RS := 66.; const FC := 12.; const CELL := 96.; const STEP := 5.
var D: Dictionary; var fine := {}; var fimp := {}; var coarse := {}; var imp := {}; var cut := {}; var sets := {}; var mt := {}; var small := {}; var last := Vector3(1e9, 0, 0); var lq := 1.
var jobs: Array[Callable] = []; var G := {}; var near := {}; var newimp := {}; var bbox := AABB()
func setup(w):
	D = load("res://gen/plants.res").d; var buf: PackedFloat32Array = D.buf; var typ: PackedByteArray = D.typ; mt.l = w.mat("leaf", {leaf = "leaf", env_tex = "env"}); mt.b = w.mat("bark", {ta = "bark_a", tn = "bark_n", env_tex = "env"}); mt.i = w.mat("imp", {imp = "imp", env_tex = "env"}); var iw := []
	for i in D.names.size(): small[i] = D.names[i] in ["shrub1", "hedge1"]; iw.append(float(D.info[D.names[i]].W))
	for i in typ.size():
		var t := typ[i]; var r := buf.slice(i * 20, i * 20 + 20); var f := Vector2i(floori(r[3] / FC), floori(r[11] / FC))
		if not fine.has(f): fine[f] = {}
		if not fine[f].has(t): fine[f][t] = PackedFloat32Array()
		fine[f][t].append_array(r)
		if small[t]: continue
		r[18] = iw[t] * r[5]; r[19] = t + r[19]
		if not fimp.has(f): fimp[f] = PackedFloat32Array()
		fimp[f].append_array(r)
	for f in fimp:
		var c := Vector2i(floori(f.x * FC / CELL), floori(f.y * FC / CELL))
		if not coarse.has(c): coarse[c] = []
		coarse[c].append(f)
	var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, [PackedVector3Array([Vector3(-.5, 0, 0), Vector3(.5, 0, 0), Vector3(.5, 1, 0), Vector3(-.5, 1, 0)]), PackedVector3Array([Vector3.UP, Vector3.UP, Vector3.UP, Vector3.UP]), null, null, PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]), null, null, null, null, null, null, null, PackedInt32Array([0, 1, 2, 0, 2, 3])])
	for c in coarse: imp[c] = node(am, mt.i, AABB(Vector3(c.x * CELL - 8, 0, c.y * CELL - 8), Vector3(CELL + 16, 260, CELL + 16))); near = {}; fill(imp[c], improws(c))
	if D.has("far"):                               # 경계 밖 먼 나무(움직이지 않는다)
		var o := 0
		for c in D.farn:
			var b: PackedFloat32Array = D.far.slice(o * 20, (o + int(c)) * 20); o += int(c)
			if b.is_empty(): continue
			var bb := AABB(Vector3(b[3], b[7], b[11]), Vector3.ZERO)
			for i in int(c): bb = bb.expand(Vector3(b[i * 20 + 3], b[i * 20 + 7], b[i * 20 + 11]))
			fill(node(am, mt.i, bb.grow(22.)), b)
	for key in D.names.size() * 2:                 # 메시와 노드는 미리 만들어 둔다
		var nm := "res://gen/tree/%s_%d" % [D.names[key >> 1], key & 1]; var a := []
		for s in ["l", "b"]:
			var m = load(nm + s + ".res") if ResourceLoader.exists(nm + s + ".res") else null
			if m and m.get_surface_count(): a.append(node(m, mt[s], AABB()))
		sets[key] = a
func node(m: Mesh, mat: Material, bb: AABB) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = m; mm.custom_aabb = bb; var n := MultiMeshInstance3D.new(); n.multimesh = mm; n.material_override = mat; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.visible = false; add_child(n); return n
func fill(n: MultiMeshInstance3D, b: PackedFloat32Array):
	var c := b.size() / 20
	if n.multimesh.instance_count != c: n.multimesh.instance_count = c
	n.visible = c > 0
	if c: n.multimesh.buffer = b
func improws(c: Vector2i) -> PackedFloat32Array:
	var o := PackedFloat32Array()
	for f in coarse[c]: if not near.has(f): o.append_array(fimp[f])
	return o
func row(j: int, p: Vector3, q: float):            # 칸 한 줄
	var n := ceili(R1 / FC) + 1; var c0 := Vector2i(floori(p.x / FC), floori(p.z / FC)); var r1 := R1 * q; var rs := RS * q; var r0 := R0 * q
	for i in range(-n, n + 1):
		var f := c0 + Vector2i(i, j); var T = fine.get(f)
		if T == null: continue
		var d := Vector2((f.x + .5) * FC - p.x, (f.y + .5) * FC - p.z).length()
		if d > r1: continue
		near[f] = true
		for t in T:
			if small[t] and d > rs: continue
			var key: int = t * 2 + (0 if d < (r0 * .7 if small[t] else r0) else 1)
			if not G.has(key): G[key] = PackedFloat32Array()
			G[key].append_array(T[t])
func commit():
	for key in sets:
		var b: PackedFloat32Array = G.get(key, PackedFloat32Array())
		for s in sets[key]: 
			if b.size() or s.visible: s.multimesh.custom_aabb = bbox; fill(s, b)
	for c in newimp: fill(imp[c], newimp[c])
	G = {}; newimp = {}
func begin(p: Vector3, q: float):
	last = p; lq = q; G = {}; near = {}; newimp = {}; bbox = AABB(p - Vector3(R1 + 14, 60, R1 + 14), Vector3(R1 * 2 + 28, 140, R1 * 2 + 28)); var n := ceili(R1 / FC) + 1
	for j in range(-n, n + 1): jobs.append(row.bind(j, p, q))
	for c in coarse:
		var r := Rect2(Vector2(c) * CELL, Vector2(CELL, CELL)); var v := Vector2(p.x, p.z); var hot := v.clamp(r.position, r.end).distance_to(v) < R1 + FC
		if hot or cut.has(c):
			jobs.append(func(): newimp[c] = improws(c))
			if hot: cut[c] = true
			else: cut.erase(c)
	jobs.append(commit)
func want(p: Vector3, q := 1.):                    # 매 프레임: 조금씩
	if jobs.size():
		var t := Time.get_ticks_usec()
		while jobs.size() and Time.get_ticks_usec() - t < 350: jobs.pop_front().call()
	elif Vector2(p.x - last.x, p.z - last.z).length() > STEP or absf(q - lq) > .04: begin(p, q)
func update(p: Vector3, _force := false, q := 1.):  # 한꺼번에
	jobs.clear(); begin(p, q)
	while jobs.size(): jobs.pop_front().call()
