class_name PB
## 식물 메시 빌더: 잎 카드 + 매끈한 줄기. UV2=(잎배열 번호+물들임, 바람)
var V := PackedVector3Array(); var N := PackedVector3Array(); var U1 := PackedVector2Array(); var U2 := PackedVector2Array(); var C := PackedColorArray(); var I := PackedInt32Array()
var tintmix := 0.0

func _v(p: Vector3, n: Vector3, u: Vector2, l: float, w: float, c: Color) -> void: V.append(p); N.append(n); U1.append(u); U2.append(Vector2(l + tintmix, w)); C.append(c)

func tube(pts: Array, rad: Array, seg: int, layer: int, col: Color, vs := .6, wind := 0.0, col1 = null) -> void:
	var b := V.size(); var L := 0.0; var x := Vector3.RIGHT; var n := pts.size()
	for i in n:
		var d: Vector3 = ((pts[mini(i + 1, n - 1)] as Vector3) - pts[maxi(i - 1, 0)]).normalized(); x = (x - d * x.dot(d)).normalized(); var y := d.cross(x)
		if i > 0: L += (pts[i] as Vector3).distance_to(pts[i - 1])
		for j in seg + 1:
			var a := TAU * j / seg; var o := x * cos(a) + y * sin(a); _v(pts[i] + o * rad[i], o, Vector2(float(j) / seg * (2 if rad[0] > .2 else 1), -L * vs), layer, wind * float(i) / n, col if col1 == null else col.lerp(col1, float(i) / (n - 1)))
	for i in n - 1: for j in seg: var k := b + i * (seg + 1) + j; I.append_array([k, k + seg + 1, k + 1, k + 1, k + seg + 1, k + seg + 2])

func card(base: Vector3, up: Vector3, side: Vector3, layer: int, col: Color, ctr: Vector3, wind := 1.0, segs := 1, droop := 0.0, col1 = null, nup := .25) -> void:
	## 밑동에서 up 방향 카드. ctr에서 바깥을 향하는 둥근 법선
	var b := V.size(); var n0 := side.cross(up).normalized()
	for i in segs + 1:
		var t := float(i) / segs; var p := base + up * t + Vector3(0, -droop * t * t, 0)
		for s in [-1.0, 1.0]: var q: Vector3 = p + side * s; var n := ((q - ctr).normalized() + Vector3(0, nup, 0) + n0 * .15).normalized(); _v(q, n, Vector2(.01 + .98 * (s * .5 + .5), .995 - .985 * t), layer, wind * (.25 + .75 * t), col if col1 == null else col.lerp(col1, t))
	for i in segs: var k := b + i * 2; I.append_array([k, k + 2, k + 1, k + 1, k + 2, k + 3])

func ball(c: Vector3, s: Vector3, layer: int, col: Color, n := 6, y0 := 0.0, y1 := 1.0, wind := 0.0, col1 = null, lump := 0.0, sd := 0) -> void:
	var b := V.size(); var m := n * 2
	for i in n + 1:
		var a := PI * lerpf(y0, y1, float(i) / n)
		for j in m + 1:
			var f := TAU * j / m; var d := Vector3(sin(a) * cos(f), cos(a), sin(a) * sin(f)); var k := 1.0 + lump * sin(d.x * 4 + sd) * cos(d.z * 5 + sd * 2) * sin(d.y * 4 + sd); _v(c + d * s * k, (d / s).normalized(), Vector2(2.0 * j / m, 1.5 * i / n), layer, wind, col if col1 == null else col.lerp(col1, float(i) / n))
	for i in n: for j in m: var k := b + i * (m + 1) + j; I.append_array([k, k + 1, k + m + 2, k, k + m + 2, k + m + 1])

func prism(a: Vector3, d: Vector3, h: float, w: float, seg: int, col: Color, tip := .25, r: RandomNumberGenerator = null) -> void:
	## 뾰족한 육각 결정 (면마다 평평한 법선)
	var x := d.cross(Vector3.RIGHT if absf(d.x) < .8 else Vector3.UP).normalized(); var y := d.cross(x); var ap: Vector3 = a + d * h + x * w * (.3 if r == null else r.randf_range(-.5, .5)); var hh := h * (1.0 - tip)
	for j in seg:
		var q := []
		for k in 2: var f := TAU * (j + k) / seg; q.append(x * cos(f) * w + y * sin(f) * w)
		var p0: Vector3 = a + q[0] * .8; var p1: Vector3 = a + q[1] * .8; var p2: Vector3 = a + d * hh + q[1]; var p3: Vector3 = a + d * hh + q[0]; var dk := Color(col.r * .55, col.g * .55, col.b * .55, lerpf(col.a, 1, .6)); var sh := .85 + .3 * float((j * 7) % 5) / 5; var c2 := Color(col.r * sh, col.g * sh, col.b * sh, col.a); var n := (p1 - p0).cross(p3 - p0).normalized(); if n.dot(q[0]) < 0: n = -n
		var b := V.size(); _v(p0, n, Vector2.ZERO, 20, 0, dk); _v(p1, n, Vector2.ZERO, 20, 0, dk); _v(p2, n, Vector2.ZERO, 20, 0, c2); _v(p3, n, Vector2.ZERO, 20, 0, c2); I.append_array([b, b + 1, b + 2, b, b + 2, b + 3])
		n = (p2 - p3).cross(ap - p3).normalized(); if n.dot(q[0]) < 0: n = -n
		b = V.size(); _v(p3, n, Vector2.ZERO, 20, 0, c2); _v(p2, n, Vector2.ZERO, 20, 0, c2); _v(ap, n, Vector2.ZERO, 20, 0, c2.lightened(.25)); I.append_array([b, b + 1, b + 2])

func build() -> ArrayMesh:
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = V; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_TEX_UV] = U1; a[Mesh.ARRAY_TEX_UV2] = U2; a[Mesh.ARRAY_COLOR] = C; a[Mesh.ARRAY_INDEX] = I; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); return m
func tris() -> int: return I.size() / 3
