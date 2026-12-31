class_name Catalog
extends RefCounted
## 실제 별 14,631개(HYG) + 해시로 만드는 무한 은하
const CELL := 9.0
const BIG := 180.0
var pos := PackedVector3Array()
var absmag := PackedFloat32Array()
var ci := PackedFloat32Array()
var cls := PackedInt32Array()
var names: Array = []
var proper: Array = []
var specials: Array[Dictionary] = []

func _init() -> void:
	var d := FileAccess.get_file_as_bytes("res://assets/data/stars.bin").to_float32_array()
	var n := d.size() / 6
	pos.resize(n); absmag.resize(n); ci.resize(n); cls.resize(n)
	for i in n:
		var k := i * 6; pos[i] = Vector3(d[k], d[k + 1], d[k + 2]); absmag[i] = d[k + 3]; ci[i] = d[k + 4]; cls[i] = int(d[k + 5])
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/data/star_names.json"))
	names = j.names; proper = j.proper
	var gc := gal_to_sys(0, 0)
	specials = [
		{"id": "s:sgra", "name": "궁수자리 A* (은하 중심 블랙홀)", "pos": gc * 8178.0, "kind": "bh", "rs": 1.27e10, "cls": 4, "absmag": 2.0, "gal": 0, "desc": "우리 은하의 심장. 태양 430만 개 질량의 초대질량 블랙홀. 2022년 인류가 처음으로 그 그림자를 촬영했다."},
		{"id": "s:cygx1", "name": "백조자리 X-1 (블랙홀)", "pos": gal_to_sys(71.33, 3.07) * 2220.0, "kind": "bh", "rs": 6.2e4, "cls": 0, "absmag": 2.0, "gal": 0, "desc": "1964년 발견된, 인류가 처음 블랙홀로 인정한 천체. 스티븐 호킹이 내기에서 졌다."},
		{"id": "s:crab", "name": "게성운 펄서 (중성자별)", "pos": gal_to_sys(184.56, -5.78) * 2000.0, "kind": "neutron", "cls": 0, "absmag": 2.0, "gal": 0, "neb": [Color(.9, .35, .2), Color(.2, .6, .8), Color(1, .8, .5)], "desc": "1054년 낮에도 보였던 초신성의 잔해. 매초 30번 회전한다."},
		{"id": "s:orion", "name": "오리온 대성운 (트라페지움)", "pos": gal_to_sys(209.01, -19.38) * 412.0, "kind": "star", "cls": 0, "absmag": -3.5, "gal": 0, "neb": [Color(1, .28, .42), Color(.35, .75, .85), Color(1, .85, .8)]},
		{"id": "s:eagle", "name": "독수리 성운 (창조의 기둥)", "pos": gal_to_sys(16.95, .79) * 1740.0, "kind": "star", "cls": 0, "absmag": -3.0, "gal": 0, "neb": [Color(.95, .55, .25), Color(.15, .65, .6), Color(1, .9, .6)]},
		{"id": "s:trappist", "name": "트라피스트-1", "pos": gal_to_sys(69.71, -56.65) * 12.47, "kind": "star", "cls": 6, "absmag": 14.0, "gal": 0},
	]

static func gal_matrix() -> Basis:
	## 항성계(황도 J2000, Y위) -> 은하좌표(x=중심, z=북극)
	var o := [[-0.0548755604, -0.8734370902, -0.4838350155], [0.4941094279, -0.4448296300, 0.7469822445], [-0.8676661490, -0.1980763734, 0.4559837762]]
	var rows := []
	var ce := cos(deg_to_rad(23.4392911)); var se := sin(deg_to_rad(23.4392911))
	for r in o: # 적도->황도(+Godot축) 기저로 변환
		rows.append(Vector3(r[0], -se * r[1] + ce * r[2], -(ce * r[1] + se * r[2])))
	return Basis(Vector3(rows[0].x, rows[1].x, rows[2].x), Vector3(rows[0].y, rows[1].y, rows[2].y), Vector3(rows[0].z, rows[1].z, rows[2].z))

static func gal_to_sys(l: float, b: float) -> Vector3:
	l = deg_to_rad(l); b = deg_to_rad(b); return gal_matrix().transposed() * Vector3(cos(b) * cos(l), cos(b) * sin(l), sin(b))

func cat_star(i: int) -> Dictionary:
	return {"id": "h:%d" % i, "name": names[i], "pos": pos[i], "cls": cls[i], "absmag": absmag[i], "kind": "star", "gal": 0}

func proc_star(gal: int, x: int, y: int, z: int, i: int) -> Dictionary:
	var s := U.h(gal * 7919 + i * 131, x, y, z); var r := U.rng(s); var q := r.randf()
	var c := 0 if q < .004 else 1 if q < .02 else 2 if q < .06 else 3 if q < .14 else 4 if q < .28 else 5 if q < .5 else 6 if q < .94 else 7
	var k := "star"; var am: float = [-4.5, -1.5, 1.5, 3.2, 4.8, 6.6, 10.5, 12.5][c] + r.randfn(0, 1.0)
	if q > .985: k = "neutron"; c = 0; am = 6.0
	elif q > .97: k = "bh"; c = 3; am = 8.0
	elif q > .45 and q < .5: am -= 6.0   # 적색거성
	var p := (Vector3(x, y, z) + Vector3(r.randf(), r.randf(), r.randf())) * CELL
	var d := {"id": "p:%d:%d:%d:%d:%d" % [gal, x, y, z, i], "name": Gen.star_name(s), "pos": p, "cls": c, "absmag": am, "kind": k, "gal": gal}
	if k == "bh": d["rs"] = r.randf_range(3e4, 4e5)
	return d

func sol() -> Dictionary: return {"id": "sol", "name": "태양계", "pos": Vector3.ZERO, "cls": 4, "absmag": 4.83, "kind": "star", "gal": 0}

func by_id(id: String) -> Dictionary:
	if id == "sol": return sol()
	if id.begins_with("h:"): return cat_star(int(id.substr(2)))
	if id.begins_with("s:"):
		for s in specials: if s.id == id: return s
	var p := id.split(":")
	if p.size() == 6: return proc_star(int(p[1]), int(p[2]), int(p[3]), int(p[4]), int(p[5]))
	return sol()

func near(p: Vector3, rad: float, gal: int, limit := 60) -> Array[Dictionary]:
	var o: Array[Dictionary] = []
	if gal == 0:
		if p.length() < rad: o.append(sol())
		var r2 := rad * rad
		for i in pos.size(): if pos[i].distance_squared_to(p) < r2: o.append(cat_star(i))
		for s in specials: if (s.pos as Vector3).distance_to(p) < rad: o.append(s)
	var rr := minf(rad, 32.0); var a := ((p - Vector3.ONE * rr) / CELL).floor(); var b := ((p + Vector3.ONE * rr) / CELL).floor()
	for x in range(int(a.x), int(b.x) + 1):
		for y in range(int(a.y), int(b.y) + 1):
			for z in range(int(a.z), int(b.z) + 1):
				for i in U.h(gal, x, y, z) % 4:
					var s := proc_star(gal, x, y, z, i)
					if (s.pos as Vector3).distance_to(p) < rr: o.append(s)
	o.sort_custom(func(q, w): return (q.pos as Vector3).distance_squared_to(p) < (w.pos as Vector3).distance_squared_to(p))
	if o.size() > limit: o.resize(limit)
	return o

func mesh_catalog() -> ArrayMesh:
	var c := PackedColorArray(); var u := PackedVector2Array(); c.resize(pos.size() + 1); u.resize(pos.size() + 1)
	var v := pos.duplicate(); v.append(Vector3.ZERO); c[pos.size()] = U.star_color(4); u[pos.size()] = Vector2(4.83, 0)
	for i in pos.size(): c[i] = _ci(ci[i]); u[i] = Vector2(absmag[i], 0)
	return _pts(v, c, u)

static func _ci(b: float) -> Color:
	b = clampf(b, -0.3, 2.0)
	if b < 0.0: return Color(.62, .74, 1).lerp(Color(.82, .88, 1), (b + .3) / .3)
	if b < 0.6: return Color(.82, .88, 1).lerp(Color(1, .96, .9), b / .6)
	return Color(1, .96, .9).lerp(Color(1, .55, .3), minf((b - .6) / 1.1, 1))

func mesh_procedural(p: Vector3, gal: int) -> ArrayMesh:
	## 먼 곳의 밝은 별: 180pc 격자마다 고정
	var v := PackedVector3Array(); var c := PackedColorArray(); var u := PackedVector2Array(); var k := (p / BIG).floor()
	for x in range(-3, 4):
		for y in range(-3, 4):
			for z in range(-3, 4):
				var r := U.rng(U.h(gal + 77, int(k.x) + x, int(k.y) + y, int(k.z) + z))
				for i in 24:
					var q := (k + Vector3(x, y, z) + Vector3(r.randf(), r.randf(), r.randf())) * BIG; var m := r.randf_range(-6.5, 1.0); var t := r.randf_range(-.3, 1.8)
					if gal == 0 and q.length() < 450.0: continue
					v.append(q); c.append(_ci(t)); u.append(Vector2(m, 0))
	if v.is_empty(): return null
	return _pts(v, c, u)

static func _pts(v: PackedVector3Array, c: PackedColorArray, u: PackedVector2Array) -> ArrayMesh:
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_COLOR] = c; arr[Mesh.ARRAY_TEX_UV2] = u; arr[Mesh.ARRAY_TEX_UV] = u
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_POINTS, arr); return m
