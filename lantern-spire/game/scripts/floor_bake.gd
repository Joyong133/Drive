class_name FloorBake extends RefCounted
## One baked floor: geometry, light map, collision field and navigation fields, plus queries on them.
var hd: Dictionary; var x0: float; var z0: float; var res: float; var nx: int; var nz: int
var hgt: PackedFloat32Array; var dst: PackedFloat32Array; var nav: PackedByteArray; var nvx: int; var nvz: int; var nres: float
var mesh: ArrayMesh; var light: ImageTexture; var glow: ImageTexture; var grass: PackedVector4Array; var walls := []   # dynamic barriers: [ax, az, bx, bz, enabled]
static func open(n: int) -> FloorBake:
	var f := FileAccess.open("res://assets/floors/f%03d.bin" % n, FileAccess.READ)
	if f == null: push_error("floor %d missing" % n); return null
	var raw := f.get_32(); var by := f.get_buffer(f.get_length() - 4).decompress(raw, FileAccess.COMPRESSION_DEFLATE); var b := FloorBake.new(); b._parse(by); return b
func _parse(by: PackedByteArray) -> void:
	var hl := by.decode_u32(0); hd = JSON.parse_string(by.slice(4, 4 + hl).get_string_from_utf8()); var o := 4 + hl
	var g := func(k: String) -> PackedByteArray: var a = hd.arrays[k]; return by.slice(o + int(a[0]), o + int(a[0]) + int(a[1]))
	x0 = hd.x0; z0 = hd.z0; res = hd.res; nx = int(hd.nx); nz = int(hd.nz); nvx = int(hd.nvx); nvz = int(hd.nvz); nres = hd.nres
	hgt = g.call("h").to_float32_array(); dst = g.call("d").to_float32_array(); nav = g.call("nav"); grass = g.call("g").to_vector4_array()
	var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[Mesh.ARRAY_VERTEX] = g.call("v").to_vector3_array(); ar[Mesh.ARRAY_NORMAL] = g.call("n").to_vector3_array(); ar[Mesh.ARRAY_COLOR] = g.call("c").to_color_array(); ar[Mesh.ARRAY_INDEX] = g.call("i").to_int32_array()
	mesh = ArrayMesh.new(); mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar)
	var im := Image.new(); im.load_webp_from_buffer(g.call("light")); light = ImageTexture.create_from_image(im); var i2 := Image.new(); i2.load_webp_from_buffer(g.call("glow")); glow = ImageTexture.create_from_image(i2)
func _bi(a: PackedFloat32Array, x: float, z: float) -> float:
	var u := clampf((x - x0) / res, 0.0, nx - 1.001); var v := clampf((z - z0) / res, 0.0, nz - 1.001); var i := int(u); var j := int(v); u -= i; v -= j; var q := i * nz + j
	return lerpf(lerpf(a[q], a[q + 1], v), lerpf(a[q + nz], a[q + nz + 1], v), u)
func ground(x: float, z: float) -> float: return _bi(hgt, x, z)
func clear(x: float, z: float) -> float: return _bi(dst, x, z)
func grad(x: float, z: float) -> Vector2: return Vector2(_bi(dst, x + .3, z) - _bi(dst, x - .3, z), _bi(dst, x, z + .3) - _bi(dst, x, z - .3)).normalized()
## Slides a circle of radius r out of walls, props and closed veils.
func push(p: Vector3, r: float, from := Vector3.INF) -> Vector3:
	for k in 3:
		var d := clear(p.x, p.z)
		if d >= r: break
		var g := grad(p.x, p.z)
		if g == Vector2.ZERO: break
		p.x += g.x * (r - d); p.z += g.y * (r - d)
	for w in walls:
		if not w[4]: continue
		var a := Vector2(w[0], w[1]); var b := Vector2(w[2], w[3]); var q := Vector2(p.x, p.z); var c := Geometry2D.get_closest_point_to_segment(q, a, b); var n := (b - a).orthogonal().normalized(); var side := signf((q - a).dot(n))
		if from != Vector3.INF: side = signf((Vector2(from.x, from.z) - a).dot(n))
		if (q - c).length() < r + .2 or (from != Vector3.INF and Geometry2D.segment_intersects_segment(Vector2(from.x, from.z), q, a, b) != null): var t := c + n * side * (r + .21); p.x = t.x; p.z = t.y
	return p
func sees(a: Vector3, b: Vector3) -> bool:
	var d := Vector2(b.x - a.x, b.z - a.z); var l := d.length(); d /= maxf(l, .01); var t := .3
	while t < l:
		var c := clear(a.x + d.x * t, a.z + d.y * t)
		if c < .05: return false
		t += maxf(c, .4)
	return true
func nav_at(k: int, x: float, z: float) -> float:
	var i := clampi(int((x - x0) / nres + .5), 0, nvx - 1); var j := clampi(int((z - z0) / nres + .5), 0, nvz - 1); return nav.decode_u16((k * nvx * nvz + i * nvz + j) * 2) * .25
## Direction that shortens the walk to objective k.
func nav_dir(k: int, x: float, z: float) -> Vector2:
	var best := nav_at(k, x, z); var r := Vector2.ZERO
	for i in range(-2, 3): for j in range(-2, 3):
		if i == 0 and j == 0: continue
		var v := nav_at(k, x + i * nres, z + j * nres) + Vector2(i, j).length() * .05
		if v < best: best = v; r = Vector2(i, j)
	return r.normalized()
