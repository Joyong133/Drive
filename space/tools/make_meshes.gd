extends SceneTree
## 스캔 모델(glTF)을 가볍게 줄여 assets/mesh/*.res로 저장. 인자: 원본폴더
const ROCKS := ["boulder_01", "namaqualand_boulder_02", "namaqualand_boulder_03", "namaqualand_boulder_04", "namaqualand_boulder_05", "rock_07", "rock_09", "moon_rock_01", "moon_rock_02", "moon_rock_03", "moon_rock_06", "moon_rock_04"]
const PLANTS := {"potted_plant_04": [[-1, 9000]], "calathea_orbifolia_01": [[0, 5900], [1, 3500]], "anthurium_botany_01": [[1, 3900], [3, 4500]]}
var D := ""
var count := 0
func collect(n: Node, x: Transform3D, o: Array) -> void:
	if n is Node3D: x = x * n.transform
	if n is ImporterMeshInstance3D: o.append([n.mesh, x])
	elif n is MeshInstance3D: o.append([n.mesh, x])
	for c in n.get_children(): collect(c, x, o)
func arrays(nm: String, pick := -1) -> Array:
	var g := GLTFDocument.new(); var st := GLTFState.new(); g.append_from_file("%s/%s/%s.gltf" % [D, nm, nm], st, 8); var sc := g.generate_scene(st); var o := []; collect(sc, Transform3D.IDENTITY, o)
	if pick >= 0: o = [o[pick]]
	count = o.size()
	var V := PackedVector3Array(); var N := PackedVector3Array(); var T := PackedFloat32Array(); var UV := PackedVector2Array(); var I := PackedInt32Array()
	for q in o:
		var im = q[0]; var x: Transform3D = q[1]
		for s in im.get_surface_count():
			var a: Array = im.surface_get_arrays(s) if im is ArrayMesh else im.get_surface_arrays(s); var b := V.size()
			for i in a[0].size():
				V.append(x * (a[0][i] as Vector3)); N.append((x.basis * (a[1][i] as Vector3)).normalized()); UV.append(a[4][i] if a[4] else Vector2.ZERO)
			for i in a[12]: I.append(i + b)
	sc.free(); var r := []; r.resize(13); r[0] = V; r[1] = N; r[4] = UV; r[12] = I; return r
func lod(a: Array, tris: Array) -> Array:
	var im := ImporterMesh.new(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a); im.generate_lods(60, 25, []); var L := [a[12]]
	for i in im.get_surface_lod_count(0): L.append(im.get_surface_lod_indices(0, i))
	var out := []
	for t in tris:
		var best = L[0]
		for l in L: if absf(log(l.size() / 3.0 / t)) < absf(log(best.size() / 3.0 / t)): best = l
		out.append(best)
	return out
func compact(a: Array, ix: PackedInt32Array, layer := 0.0) -> ArrayMesh:
	var mp := {}; var V := PackedVector3Array(); var N := PackedVector3Array(); var UV := PackedVector2Array(); var U2 := PackedVector2Array(); var I := PackedInt32Array()
	for i in ix:
		if not mp.has(i): mp[i] = V.size(); V.append(a[0][i]); N.append(a[1][i]); UV.append(a[4][i]); U2.append(Vector2(layer, 0))
		I.append(mp[i])
	var r := []; r.resize(13); r[0] = V; r[1] = N; r[4] = UV; r[5] = U2; r[12] = I
	var st := SurfaceTool.new(); st.create_from_arrays(r); st.generate_tangents(); return st.commit()
func _init() -> void:
	D = OS.get_cmdline_user_args()[0]
	var only: PackedStringArray = OS.get_cmdline_user_args().slice(1)
	for k in ROCKS.size():
		if not only.is_empty() and not only.has(ROCKS[k]): continue
		var a := arrays(ROCKS[k]); var ab := AABB(a[0][0], Vector3.ZERO); for v in a[0]: ab = ab.expand(v)
		var c := ab.get_center(); var s := 2.0 / maxf(ab.size.x, ab.size.z); var V: PackedVector3Array = a[0]
		for i in V.size(): V[i] = (V[i] - Vector3(c.x, ab.position.y, c.z)) * s
		a[0] = V; var l := lod(a, [900, 260, 70])
		for j in 3: var m := compact(a, l[j], k); ResourceSaver.save(m, "res://assets/mesh/rock_%d_%d.res" % [k, j], ResourceSaver.FLAG_COMPRESS)
		print(ROCKS[k], " ", a[12].size() / 3, " -> ", l.map(func(x): return x.size() / 3), " h ", ab.size.y * s)
	for n in PLANTS:
		if not only.is_empty() and not only.has(n): continue
		for qi in PLANTS[n].size():
			var q: int = PLANTS[n][qi][0]; var a := arrays(n, q); var ab := AABB(a[0][0], Vector3.ZERO); for v in a[0]: ab = ab.expand(v)
			var V: PackedVector3Array = a[0]; var o := Vector3(ab.get_center().x, 0, ab.get_center().z); for i in V.size(): V[i] -= o
			a[0] = V; var l := lod(a, [PLANTS[n][qi][1]]); var m := compact(a, l[0]); ResourceSaver.save(m, "res://assets/mesh/%s_%d.res" % [n, qi], ResourceSaver.FLAG_COMPRESS); print(n, " ", qi, " ", a[12].size() / 3, " -> ", l[0].size() / 3, " size ", m.get_aabb().size)
	quit()
