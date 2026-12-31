class_name MB
## 버텍스 컬러 절차 메시 빌더. mat 0=본체(조명) 1=발광 2=유리
var st: Array[SurfaceTool] = []
var used := [false, false, false]
var cur := 0
var xf := Transform3D.IDENTITY

func _init() -> void:
	for i in 3:
		var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); st.append(s)

func tri(a: Vector3, b: Vector3, c: Vector3, col: Color) -> void:
	a = xf * a; b = xf * b; c = xf * c
	var n := (c - a).cross(b - a)
	if n.length_squared() < 1e-14: return
	n = n.normalized(); var s := st[cur]; used[cur] = true
	for p: Vector3 in [a, b, c]:
		s.set_color(col); s.set_normal(n); s.add_vertex(p)

func tri_n(p: Array, n: Array, c: Array) -> void:
	var s := st[cur]; used[cur] = true
	for i in 3:
		s.set_color(c[i]); s.set_normal((xf.basis * n[i]).normalized()); s.add_vertex(xf * p[i])

func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color) -> void:
	tri(a, b, c, col); tri(a, c, d, col)

func quad2(a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color) -> void:
	quad(a, b, c, d, col); quad(d, c, b, a, col)

func box(c: Vector3, s: Vector3, col: Color, b := Basis.IDENTITY, bev := 0.0) -> void:
	var o := s * 0.5
	if bev > 0.0:
		# 모서리를 깎은 상자: 6면 + 12 모따기
		var e := Vector3(minf(bev, o.x * .9), minf(bev, o.y * .9), minf(bev, o.z * .9))
		var i := o - e
		var f := func(x: float, y: float, z: float) -> Vector3: return c + b * Vector3(x, y, z)
		for g in [1.0, -1.0]:
			_f(f.call(o.x*g, -i.y, -i.z), f.call(o.x*g, i.y, -i.z), f.call(o.x*g, i.y, i.z), f.call(o.x*g, -i.y, i.z), col, g < 0)
			_f(f.call(-i.x, o.y*g, -i.z), f.call(-i.x, o.y*g, i.z), f.call(i.x, o.y*g, i.z), f.call(i.x, o.y*g, -i.z), col, g < 0)
			_f(f.call(-i.x, -i.y, o.z*g), f.call(i.x, -i.y, o.z*g), f.call(i.x, i.y, o.z*g), f.call(-i.x, i.y, o.z*g), col, g < 0)
			for k in [1.0, -1.0]:
				_f(f.call(o.x*g, i.y*k, -i.z), f.call(i.x*g, o.y*k, -i.z), f.call(i.x*g, o.y*k, i.z), f.call(o.x*g, i.y*k, i.z), col.lightened(.08), g * k < 0)
				_f(f.call(o.x*g, -i.y, i.z*k), f.call(o.x*g, i.y, i.z*k), f.call(i.x*g, i.y, o.z*k), f.call(i.x*g, -i.y, o.z*k), col.lightened(.08), g * k < 0)
				_f(f.call(-i.x, o.y*g, i.z*k), f.call(-i.x, i.y*g, o.z*k), f.call(i.x, i.y*g, o.z*k), f.call(i.x, o.y*g, i.z*k), col.lightened(.08), g * k < 0)
				for l in [1.0, -1.0]:
					if g * k * l > 0: tri(f.call(o.x*g, i.y*k, i.z*l), f.call(i.x*g, i.y*k, o.z*l), f.call(i.x*g, o.y*k, i.z*l), col)
					else: tri(f.call(o.x*g, i.y*k, i.z*l), f.call(i.x*g, o.y*k, i.z*l), f.call(i.x*g, i.y*k, o.z*l), col)
		return
	var p := []
	for i in 8: p.append(c + b * Vector3(o.x if i & 1 else -o.x, o.y if i & 2 else -o.y, o.z if i & 4 else -o.z))
	quad(p[1], p[3], p[7], p[5], col); quad(p[0], p[4], p[6], p[2], col); quad(p[2], p[6], p[7], p[3], col)
	quad(p[0], p[1], p[5], p[4], col); quad(p[4], p[5], p[7], p[6], col); quad(p[0], p[2], p[3], p[1], col)

func _f(a: Vector3, b: Vector3, c: Vector3, d: Vector3, col: Color, flip: bool) -> void:
	if flip: quad(d, c, b, a, col)
	else: quad(a, b, c, d, col)

func frame(a: Vector3, b: Vector3) -> Basis:
	var z := (b - a).normalized(); var x := z.cross(Vector3.UP if absf(z.y) < 0.95 else Vector3.RIGHT).normalized()
	return Basis(x, z.cross(x) * 1.0, z)

func cone(a: Vector3, b: Vector3, r0: float, r1: float, seg: int, col: Color, cap := true, col1 = null) -> void:
	var f := frame(a, b); var cb: Color = col if col1 == null else col1; var sl := (r0 - r1) / maxf(a.distance_to(b), 1e-5)
	for i in seg:
		var t0 := TAU * i / seg; var t1 := TAU * (i + 1) / seg
		var d0 := f.x * cos(t0) + f.y * sin(t0); var d1 := f.x * cos(t1) + f.y * sin(t1)
		var n0 := (d0 + f.z * sl).normalized(); var n1 := (d1 + f.z * sl).normalized()
		if r0 > 0.0: tri_n([a + d0*r0, a + d1*r0, b + d1*r1], [n0, n1, n1], [col, col, cb])
		if r1 > 0.0: tri_n([a + d0*r0, b + d1*r1, b + d0*r1], [n0, n1, n0], [col, cb, cb])
		if cap:
			if r0 > 0.0: tri(a, a + d1*r0, a + d0*r0, col)
			if r1 > 0.0: tri(b, b + d0*r1, b + d1*r1, cb)

func cyl(a: Vector3, b: Vector3, r: float, seg: int, col: Color, cap := true) -> void: cone(a, b, r, r, seg, col, cap)

func path(pts: Array, r: float, seg: int, col: Color) -> void:
	for i in pts.size() - 1: cyl(pts[i], pts[i + 1], r, seg, col, true)

func sphere(c: Vector3, s: Vector3, col: Color, n := 8, y0 := 0.0, y1 := 1.0, flip := false, col1 = null) -> void:
	var nl := n * 2
	for i in n:
		var a0 := PI * lerpf(y0, y1, float(i) / n); var a1 := PI * lerpf(y0, y1, float(i + 1) / n)
		for j in nl:
			var p := []; var q := []; var cc := []
			for k in [[a0, j], [a0, j + 1], [a1, j + 1], [a1, j]]:
				var d := Vector3(sin(k[0]) * cos(TAU * k[1] / nl), cos(k[0]), sin(k[0]) * sin(TAU * k[1] / nl))
				p.append(c + d * s); q.append((d / s).normalized() * (-1.0 if flip else 1.0)); cc.append(col if col1 == null else col.lerp(col1, k[0] / PI))
			if flip:
				tri_n([p[0], p[2], p[1]], [q[0], q[2], q[1]], [cc[0], cc[2], cc[1]]); tri_n([p[0], p[3], p[2]], [q[0], q[3], q[2]], [cc[0], cc[3], cc[2]])
			else:
				tri_n([p[0], p[1], p[2]], [q[0], q[1], q[2]], [cc[0], cc[1], cc[2]]); tri_n([p[0], p[2], p[3]], [q[0], q[2], q[3]], [cc[0], cc[2], cc[3]])

func torus(c: Vector3, ax: Basis, R: float, r: float, n: int, m: int, col: Color, a0 := 0.0, a1 := TAU, sq := Vector2(1, 1)) -> void:
	for i in n:
		var t := [lerpf(a0, a1, float(i) / n), lerpf(a0, a1, float(i + 1) / n)]
		for j in m:
			var p := []; var q := []
			for k in [[0, j], [1, j], [1, j + 1], [0, j + 1]]:
				var d := Vector3(cos(t[k[0]]), sin(t[k[0]]), 0); var f: float = TAU * k[1] / m
				var o := d * cos(f) * sq.x + Vector3(0, 0, sin(f) * sq.y)
				p.append(c + ax * (d * R + o * r)); q.append(ax * o.normalized())
			tri_n([p[0], p[2], p[1]], [q[0], q[2], q[1]], [col, col, col]); tri_n([p[0], p[3], p[2]], [q[0], q[3], q[2]], [col, col, col])

func loft(rings: Array, cols: Array, closed := true, flip := false, capped := true) -> void:
	## rings: 같은 점 개수의 PackedVector3Array 목록
	for i in rings.size() - 1:
		var a: PackedVector3Array = rings[i]; var b: PackedVector3Array = rings[i + 1]; var n := a.size()
		for j in (n if closed else n - 1):
			var k := (j + 1) % n; var c: Color = cols[mini(i * n + j, cols.size() - 1)] if cols.size() > rings.size() else cols[mini(i, cols.size() - 1)]
			_f(a[j], a[k], b[k], b[j], c, flip)
	if capped and closed:
		for e in 2:
			var r: PackedVector3Array = rings[0 if e == 0 else rings.size() - 1]; var m := Vector3.ZERO
			for p in r: m += p
			m /= r.size()
			for j in r.size():
				var k := (j + 1) % r.size()
				if (e == 0) != flip: tri(m, r[k], r[j], cols[0])
				else: tri(m, r[j], r[k], cols[cols.size() - 1])

func rock(c: Vector3, s: Vector3, sd: int, col: Color, n := 5, rough := 0.35) -> void:
	var nz := FastNoiseLite.new(); nz.seed = sd; nz.frequency = 0.9; nz.fractal_octaves = 2; var nl := n * 2
	var f := func(i: int, j: int) -> Vector3:
		var d := Vector3(sin(PI * i / n) * cos(TAU * (j % nl) / nl), cos(PI * i / n), sin(PI * i / n) * sin(TAU * (j % nl) / nl))
		return c + d * s * (1.0 + rough * 1.8 * nz.get_noise_3dv(d * 1.4))
	for i in n:
		for j in nl:
			var sh := 0.85 + 0.3 * U.hf(sd, i, j)
			quad(f.call(i, j), f.call(i, j + 1), f.call(i + 1, j + 1), f.call(i + 1, j), Color(col.r * sh, col.g * sh, col.b * sh, col.a))

func build() -> ArrayMesh:
	var m := ArrayMesh.new()
	for i in 3:
		if used[i]: st[i].commit(m); m.surface_set_name(m.get_surface_count() - 1, str(i))
	return m

func add_to(parent: Node3D, mats: Array, shadow := true) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); mi.mesh = build()
	for i in mi.mesh.get_surface_count(): mi.set_surface_override_material(i, mats[int(mi.mesh.surface_get_name(i))])
	if not shadow: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi); return mi
