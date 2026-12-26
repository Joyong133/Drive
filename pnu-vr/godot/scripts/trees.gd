extends Node3D
## 나무와 관목. 가까이 L0(잎 카드 전부), 중간 L1, 멀리 임포스터. 걸어가면서 목록을 다시 만든다.
const R0 := 24.; const R1 := 78.; const RS := 75.; const CELL := 96.
var D: Dictionary; var buf: PackedFloat32Array; var typ: PackedByteArray; var cells := {}; var fine := {}; var imp := {}; var sets := {}; var mt := {}; var last := Vector3(1e9, 0, 0); var small := {}; var iw: PackedFloat32Array
func setup(w):
	D = load("res://gen/plants.res").d; buf = D.buf; typ = D.typ; mt.l = w.mat("leaf", {leaf = "leaf", env_tex = "env"}); mt.b = w.mat("bark", {ta = "bark_a", tn = "bark_n", env_tex = "env"}); mt.i = w.mat("imp", {imp = "imp", env_tex = "env"})
	for i in D.names.size(): small[i] = D.names[i] in ["shrub1", "hedge1"]; iw.append(D.info[D.names[i]].W)
	for i in typ.size():
		var x := buf[i * 20 + 3]; var z := buf[i * 20 + 11]; var f := Vector2i(floori(x / 16.), floori(z / 16.))
		if not fine.has(f): fine[f] = PackedInt32Array()
		fine[f].append(i)
		if small[typ[i]]: continue
		var c := Vector2i(floori(x / CELL), floori(z / CELL))
		if not cells.has(c): cells[c] = PackedInt32Array()
		cells[c].append(i)
	var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, [PackedVector3Array([Vector3(-.5, 0, 0), Vector3(.5, 0, 0), Vector3(.5, 1, 0), Vector3(-.5, 1, 0)]), PackedVector3Array([Vector3.UP, Vector3.UP, Vector3.UP, Vector3.UP]), null, null, PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]), null, null, null, null, null, null, null, PackedInt32Array([0, 1, 2, 0, 2, 3])])
	for c in cells: imp[c] = node(am, mt.i, AABB(Vector3(c.x * CELL - 8, 0, c.y * CELL - 8), Vector3(CELL + 16, 260, CELL + 16))); fill(imp[c], improws(cells[c], {}))
func node(m: Mesh, mat: Material, bb: AABB) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.use_custom_data = true; mm.mesh = m; mm.custom_aabb = bb; var n := MultiMeshInstance3D.new(); n.multimesh = mm; n.material_override = mat; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(n); return n
func fill(n: MultiMeshInstance3D, b: PackedFloat32Array): n.multimesh.instance_count = b.size() / 20; n.visible = b.size() > 0; set_buf(n, b)
func set_buf(n: MultiMeshInstance3D, b: PackedFloat32Array):
	if b.size(): n.multimesh.buffer = b
func improws(L: PackedInt32Array, skip: Dictionary) -> PackedFloat32Array:
	var o := PackedFloat32Array()
	for i in L:
		if skip.has(i): continue
		var r := buf.slice(i * 20, i * 20 + 20); r[18] = iw[typ[i]] * r[5]; r[19] = typ[i] + r[19]; o.append_array(r)
	return o
func update(p: Vector3, force := false):
	if not force and Vector2(p.x - last.x, p.z - last.z).length() < 4.: return
	last = p; var near := {}; var G := {}; var c0 := Vector2i(floori(p.x / 16.), floori(p.z / 16.)); var n := ceili(R1 / 16.) + 1
	for i in range(-n, n + 1):
		for j in range(-n, n + 1):
			var L = fine.get(c0 + Vector2i(i, j))
			if L == null: continue
			for k in L:
				var dx := buf[k * 20 + 3] - p.x; var dz := buf[k * 20 + 11] - p.z; var d := sqrt(dx * dx + dz * dz); var t := typ[k]; var sm: bool = small[t]
				if d > (RS if sm else R1): continue
				if not sm: near[k] = true
				var key := t * 2 + (0 if d < (R0 * .8 if sm else R0) else 1)
				if not G.has(key): G[key] = PackedFloat32Array()
				G[key].append_array(buf.slice(k * 20, k * 20 + 20))
	var bb := AABB(p - Vector3(R1 + 10, 60, R1 + 10), Vector3(R1 * 2 + 20, 140, R1 * 2 + 20))
	for key in range(D.names.size() * 2):
		if not G.has(key) and not sets.has(key): continue
		if not sets.has(key):
			var nm := "res://gen/tree/%s_%d" % [D.names[key >> 1], key & 1]; var a := []
			for s in ["l", "b"]:
				var m = load(nm + s + ".res") if ResourceLoader.exists(nm + s + ".res") else null
				if m and m.get_surface_count(): a.append(node(m, mt[s], bb))
			sets[key] = a
		for q in sets[key]: q.multimesh.custom_aabb = bb; fill(q, G.get(key, PackedFloat32Array()))
	for c in cells:
		var r := Rect2(Vector2(c) * CELL, Vector2(CELL, CELL)); var q := Vector2(p.x, p.z).clamp(r.position, r.end).distance_to(Vector2(p.x, p.z)); var hot := q < R1
		if hot or imp[c].has_meta("cut"):
			fill(imp[c], improws(cells[c], near))
			if hot: imp[c].set_meta("cut", true)
			else: imp[c].remove_meta("cut")
