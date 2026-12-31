class_name Surface
extends Node3D
## 행성 표면: 쿼드트리 LOD 무한 지형 + 식생/바위/광물/유적/날씨/하늘
const ROOT := 8192.0
const N := 24
const CELL := 128.0
var body: Body
var active := false
var lat0 := 0.0
var lon0 := 0.0
var ox := 0.0                        # 부동 원점 (지형 좌표)
var oz := 0.0
var form := 0
var off := 0.0
var sea := -9999.0
var amp := 1.0
var pal: Array[Color] = []
var green := 1.0
var n1 := FastNoiseLite.new()
var n2 := FastNoiseLite.new()
var n3 := FastNoiseLite.new()
var root: Node3D                     # 지형 좌표계 노드 (world.outside 자식)
var mat: ShaderMaterial
var prop_mat: ShaderMaterial
var rock_mat: ShaderMaterial
var grass_mat: ShaderMaterial
var water: MeshInstance3D
var sky: MeshInstance3D
var sky_mat: ShaderMaterial
var weather: MeshInstance3D
var wmat: ShaderMaterial
var weather_kind := ""
var _chunks := {}
var _pending := {}
var _want := {}
var _mx := Mutex.new()
var _done: Array = []
var _gen := 0
var _tasks: Array[int] = []
var _cells := {}
var _cdone: Array = []
var _cbusy := {}
var _grass := {}
var species: Array = []
var rocks: Array = []
var site_flat := false
var gcol := Color.GRAY
var grass_mesh: ArrayMesh
var ores: Array = []                 # {pos(지형), ore, n, node, hp, key}
var pois: Array = []                 # {pos, type, name, node, done}
var _poi_cells := {}
var mined := {}
var fauna: Fauna
var _detail: Texture2D
var _tick := 0.0
var sun_h := 1.0
var day := 1.0
var _flash := 0.0
var wind := 0.3

func _ready() -> void:
	_detail = load("res://assets/tex/detail.png"); visible = false
	sky_mat = U.shader_mat("res://shaders/air.gdshader", -20); sky_mat.set_shader_parameter("detail", _detail); sky = U.inst(self, U.disc_mesh(16, 32), sky_mat); U.always_visible(sky)
	mat = U.shader_mat("res://shaders/terrain.gdshader"); mat.set_shader_parameter("detail", _detail)
	prop_mat = U.shader_mat("res://shaders/prop.gdshader"); prop_mat.set_shader_parameter("sway", 1.0); prop_mat.set_shader_parameter("fade_d", 430.0)
	rock_mat = U.shader_mat("res://shaders/prop.gdshader"); rock_mat.set_shader_parameter("fade_d", 430.0)
	grass_mat = U.shader_mat("res://shaders/prop.gdshader"); grass_mat.set_shader_parameter("sway", 3.0); grass_mat.set_shader_parameter("fade_d", 62.0)

static func pt_mesh(n: int, lines := false) -> ArrayMesh:
	var r := U.rng(9); var v := PackedVector3Array(); var u := PackedVector2Array()
	for i in n:
		var p := Vector3(r.randf(), r.randf(), r.randf()); v.append(p); u.append(Vector2.ZERO)
		if lines: v.append(p); u.append(Vector2(1, 0))
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_TEX_UV] = u; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_LINES if lines else Mesh.PRIMITIVE_POINTS, a); return m

func start(b: Body, lat: float, lon: float, parent: Node3D) -> void:
	stop(); _first = true; body = b; lat0 = lat; lon0 = lon; site_flat = b.poi in ["apollo", "rover"] and absf(lat - _poi_ll().x) < .06 and absf(wrapf(lon - _poi_ll().y, -PI, PI)) < .06; ox = 0; oz = 0; active = true; visible = true; _gen += 1
	root = Node3D.new(); parent.add_child(root); var sd := b.seed + int(lat * 40) * 31 + int(lon * 40) * 17
	for a in [[n1, .0011, 5], [n2, .0085, 3], [n3, .00042, 3]]:
		a[0].seed = b.seed + a[2] * 7; a[0].noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; a[0].frequency = a[1]; a[0].fractal_octaves = a[2]; a[0].fractal_type = FastNoiseLite.FRACTAL_FBM; a[0].offset = Vector3(int(lon * 60) * 911.0, int(lat * 60) * 877.0, 0)
	n3.fractal_type = FastNoiseLite.FRACTAL_RIDGED
	if b.is_gas(): n1.fractal_octaves = 2; n2.fractal_octaves = 1
	form = {"rock": 0, "desert": 1, "terra": 2, "toxic": 2, "ice": 3, "lava": 4, "gas": 5, "icegiant": 5, "crystal": 6}[b.kind]
	var mc := Color(.5, .5, .5); var mh := .5
	if b.img:
		var px := b.img.get_pixel(clampi(int((lon / TAU + .5) * 512), 0, 511), clampi(int((.5 - lat / PI) * 256), 0, 255)); mc = Color(px.r, px.g, px.b); mh = px.a
	var base: Array = b.pal if b.pal.size() == 4 else [mc.darkened(.3), mc, mc.lerp(Color(mc.v, mc.v, mc.v), .3).lightened(.05), mc.lightened(.14)]
	pal.assign([base[1].darkened(.25).lerp(mc, .4), (base[1] as Color).lerp(mc, .55), (base[2] as Color).lerp(mc, .2), base[3]]); sea = -9999.0; off = 0.0; amp = clampf(sqrt(9.8 / maxf(b.g, 1.5)), .6, 1.4) if form != 5 else 1.0; green = 1.0
	if form == 5: for i in 4: pal[i] = pal[i].darkened(.38)
	if b.kind == "terra": pal[1] = Color.from_hsv(pal[1].h, minf(pal[1].s * 1.35 + .12, .75), pal[1].v * .72); pal[2] = pal[2].darkened(.22); pal[3] = pal[3].darkened(.12)
	if b.sea > 0.0:
		sea = 0.0; off = clampf((mh - b.sea) * 420.0, -22.0, 95.0)
		if b.kind == "terra": green = clampf((mc.g - mc.r) * 9.0 + .55, .04, 1.3) if b.tex else clampf(.35 + n1.get_noise_2d(77, 33) * 2.0, .15, 1.2); pal[0] = Color(.78, .70, .52); if b.tex and off < 0: pal[1] = Color(.25, .36, .16); green = 1.0
		if b.kind == "toxic": pal[0] = pal[1].lightened(.15)
	var W: Array = {0: [Vector4(.7, .3, 0, 0), Vector4(1, 0, 0, 0)], 1: [Vector4(.1, .9, 0, 0), Vector4(.7, .3, 0, 0)], 2: [Vector4(0, .15, .85, 0), Vector4(.8, 0, .2, 0)], 3: [Vector4(.1, 0, 0, .9), Vector4(.3, 0, 0, .7)], 4: [Vector4(1, 0, 0, 0), Vector4(1, 0, 0, 0)], 5: [Vector4(0, 0, 0, .3), Vector4(0, 0, 0, .3)], 6: [Vector4(.5, .2, .3, 0), Vector4(.9, 0, 0, .1)]}[form]
	mat.set_shader_parameter("wflat", W[0]); mat.set_shader_parameter("whigh", W[1])
	gcol = pal[1]; for i in 4: mat.set_shader_parameter("c%d" % i, pal[i])
	mat.set_shader_parameter("cs", pal[2].lerp(Color(.4, .38, .36), .45).darkened(.12) if form != 5 else pal[1]); mat.set_shader_parameter("sea", sea); mat.set_shader_parameter("bands", {2: Vector4(1.0, 7.0, 150, 330), 5: Vector4(-200, 60, 200, 420), 4: Vector4(0, 20, 110, 260)}.get(form, Vector4(-25, 15, 60, 170))); mat.set_shader_parameter("glow", 1.4 if form == 4 else 0.0); mat.set_shader_parameter("snow", .75 if b.temp < 262 and b.kind == "terra" else 0.0)
	water = null
	if sea > -9000.0:
		var wm := U.shader_mat("res://shaders/water.gdshader", -10); wm.set_shader_parameter("detail", _detail); wm.set_shader_parameter("col", (Color(.04, .16, .24) if b.tex == "earth" else (b.pal[0] as Color).darkened(.35))); wm.set_shader_parameter("lava", 1.0 if form == 4 else 0.0); water = U.inst(root, _water_mesh(), wm); water.extra_cull_margin = 500
	_species(sd); _setup_weather(b)
	fauna = Fauna.new(); root.add_child(fauna); fauna.setup(self)
	_spawn_saved_base()
	if b.poi and absf(lat - _poi_ll().x) < .06 and absf(wrapf(lon - _poi_ll().y, -PI, PI)) < .06: _add_poi({"type": b.poi, "pos": Vector3(70, 0, -60)})

func _poi_ll() -> Vector2: return {"apollo": Vector2(deg_to_rad(.674), deg_to_rad(23.473)), "rover": Vector2(deg_to_rad(18.44), deg_to_rad(77.45))}.get(body.poi, Vector2(9, 9))
static func landmark(b: Body): return {"apollo": Vector2(deg_to_rad(.674), deg_to_rad(23.473)), "rover": Vector2(deg_to_rad(18.44), deg_to_rad(77.45))}.get(b.poi)

func stop() -> void:
	_gen += 1; active = false; visible = false
	for t in _tasks: WorkerThreadPool.wait_for_task_completion(t)
	_tasks.clear(); _done.clear(); _cdone.clear()
	for c in [_chunks, _pending, _want, _cells, _cbusy, _grass, _poi_cells]: c.clear()
	ores.clear(); pois.clear(); fauna = null; water = null
	if root: root.queue_free(); root = null

# ---------- 높이 ----------
func _crater(x: float, z: float, cs: float, prob: float, k: int) -> float:
	var ix := floori(x / cs); var iz := floori(z / cs); var s := U.h(ix, iz, k, body.seed)
	if (s % 1000) * .001 > prob: return 0.0
	var r := cs * (.16 + .26 * ((s / 1000) % 100) * .01); var m := cs - 2.6 * r; if m < 0.0: m = 0.0; r = cs / 2.6
	var dx := x - (ix * cs + 1.3 * r + m * ((s / 7) % 97) / 97.0); var dz := z - (iz * cs + 1.3 * r + m * ((s / 11) % 89) / 89.0); var d := sqrt(dx * dx + dz * dz) / r
	if d > 1.3: return 0.0
	if d > 1.0: var q := (1.3 - d) / .3; return r * .11 * q * q
	return r * (.11 - .27 * (1.0 - d * d) + (.08 * maxf(0.0, 1.0 - d / .25) if r > 60 else 0.0))

func height(x: float, z: float) -> float:
	var a := n1.get_noise_2d(x, z); var b := n2.get_noise_2d(x, z); var h := 0.0
	match form:
		0: h = a * 85.0 + b * 2.5 + _crater(x, z, 900.0, .55, 1) + _crater(x + 300, z, 210.0, .5, 2) + _crater(x, z + 40, 46.0, .5, 3)
		1:
			var w := x * .021 + z * .008 + b * 1.6 + a * 6.0; var du := 1.0 - absf(sin(w)); h = a * 75.0 + du * du * 6.0 + b * 1.5; var c := n3.get_noise_2d(x * 1.6, z * 1.6); h += smoothstep(.55, .72, c) * 80.0 + smoothstep(.8, .87, c) * 45.0
			if body.crater > .1: h += _crater(x, z, 700.0, .35, 1) + _crater(x + 90, z, 120.0, .3, 2)
		2:
			var c := n3.get_noise_2d(x, z); var mt := maxf(c - .25, 0.0); h = off + a * 120.0 + b * 5.0 + mt * mt * 520.0 * (1.0 + b * .25)
			if h < 0.0: h *= .5
			elif h < 6.0: h = h * h / 6.0 * .6 + h * .4
		3: var c := absf(n2.get_noise_2d(x * .35, z * .35)); h = a * 95.0 + b * 3.0 - 26.0 * smoothstep(.05, .0, c) + _crater(x, z, 800.0, body.crater, 1) + maxf(n3.get_noise_2d(x, z) - .55, 0.0) * 190.0
		4:
			h = a * 150.0 + b * 6.0 + 14.0; var c := n3.get_noise_2d(x * .7, z * .7); h += smoothstep(.6, .95, c) * 240.0
			if h > 3.0: var t := h / 9.0; var f := floorf(t); h = lerpf(h, (f + smoothstep(.55, .95, t - f)) * 9.0, .75)
		5: h = sqrt(a * a + .004) * 620.0 + sqrt(b * b + .01) * 45.0 - 200.0
		6: var t := (a * 1.4 + .5) * 9.0; var f := floorf(t); h = (f + smoothstep(.6, .9, t - f)) * 22.0 - 80.0 + b * 3.0
	h *= amp if form != 2 and form != 4 else 1.0
	if site_flat: h *= lerpf(.05, 1.0, smoothstep(120.0, 900.0, sqrt((x - 40) * (x - 40) + (z + 30) * (z + 30)))) # 역사적 착륙지는 평지
	return h

func ground(x: float, z: float) -> float:
	## 가장 촘촘한 격자의 삼각형과 일치하는 발밑 높이
	var s := 64.0 / N; var fx := x / s; var fz := z / s; var ix := floorf(fx); var iz := floorf(fz); fx -= ix; fz -= iz
	var h00 := height(ix * s, iz * s); var h11 := height((ix + 1) * s, (iz + 1) * s)
	if fx > fz: var h10 := height((ix + 1) * s, iz * s); return h00 + (h10 - h00) * fx + (h11 - h10) * fz
	var h01 := height(ix * s, (iz + 1) * s); return h00 + (h01 - h00) * fz + (h11 - h01) * fx

func normal(x: float, z: float) -> Vector3: return Vector3(ground(x - 1.5, z) - ground(x + 1.5, z), 3.0, ground(x, z - 1.5) - ground(x, z + 1.5)).normalized()

# ---------- 지형 LOD ----------
func _build(key: Vector3i, gen: int) -> void:
	var sz := ROOT / float(1 << key.z); var s := sz / N; var x0 := key.x * sz; var z0 := key.y * sz; var w := N + 3; var H := PackedFloat32Array(); H.resize(w * w)
	for j in w:
		for i in w: H[j * w + i] = height(x0 + (i - 1) * s, z0 + (j - 1) * s)
	if gen != _gen: return
	var v := PackedVector3Array(); var n := PackedVector3Array(); var u := PackedVector2Array(); var ix := PackedInt32Array(); var m := N + 1
	for j in m:
		for i in m:
			var k := (j + 1) * w + i + 1; v.append(Vector3(i * s, H[k], j * s)); n.append(Vector3(H[k - 1] - H[k + 1], 2.0 * s, H[k - w] - H[k + w]).normalized()); u.append(Vector2(x0 + i * s, z0 + j * s))
	for j in N:
		for i in N: var a := j * m + i; ix.append_array([a, a + 1, a + m + 1, a, a + m + 1, a + m])
	var sk := s * 1.6 + 1.0
	for e in 4:   # 스커트: LOD 경계 틈 가리기
		for i in m:
			var k: int = [i, N * m + i, i * m, i * m + N][e]; v.append(v[k] - Vector3(0, sk, 0)); n.append(n[k]); u.append(u[k])
			if i > 0:
				var p: int = [i - 1, N * m + i - 1, (i - 1) * m, (i - 1) * m + N][e]; var q := v.size() - 1
				if e == 0 or e == 3: ix.append_array([p, q - 1, k, k, q - 1, q])
				else: ix.append_array([p, k, q - 1, k, q, q - 1])
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_NORMAL] = n; arr[Mesh.ARRAY_TEX_UV] = u; arr[Mesh.ARRAY_INDEX] = ix
	_mx.lock(); _done.append([key, arr, gen]); _mx.unlock()

func _leaves(key: Vector3i, px: float, pz: float, alt: float, out: Dictionary) -> void:
	var sz := ROOT / float(1 << key.z); var cx := (key.x + .5) * sz; var cz := (key.y + .5) * sz; var dx := maxf(absf(px - cx) - sz * .5, 0.0); var dz := maxf(absf(pz - cz) - sz * .5, 0.0); var d := sqrt(dx * dx + dz * dz + alt * alt)
	if key.z < 7 and d < sz * .8:
		for i in 4: _leaves(Vector3i(key.x * 2 + (i & 1), key.y * 2 + (i >> 1), key.z + 1), px, pz, alt, out)
	else: out[key] = true

func _task(c: Callable) -> void: _tasks.append(WorkerThreadPool.add_task(c))

func _update_terrain(px: float, pz: float, alt: float) -> void:
	if _pending.is_empty():
		# 직전 묶음이 모두 준비됨 -> 한 번에 교체해 구멍이 안 보이게
		if not _want.is_empty():
			for k in _chunks.keys():
				if not _want.has(k): _chunks[k].queue_free(); _chunks.erase(k)
				else: _chunks[k].visible = true
		var w := {}; var rx := floori(px / ROOT); var rz := floori(pz / ROOT)
		for i in range(-2, 3): for j in range(-2, 3): _leaves(Vector3i(rx + i, rz + j, 0), px, pz, alt, w)
		_want = w
		for k in w: if not _chunks.has(k): _pending[k] = true; _task(_build.bind(k, _gen))
	var t0 := Time.get_ticks_usec()
	while Time.get_ticks_usec() - t0 < 2500:
		_mx.lock(); var it = _done.pop_front(); _mx.unlock()
		if it == null: break
		if it[2] != _gen: continue
		var k: Vector3i = it[0]; var sz := ROOT / float(1 << k.z); var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, it[1]); var mi := U.inst(root, m, mat, Vector3(k.x * sz - ox, 0, k.y * sz - oz)); mi.visible = _chunks.is_empty() or _first; _chunks[k] = mi; _pending.erase(k)
	if _first and _pending.is_empty(): _first = false
	for i in range(_tasks.size() - 1, -1, -1):
		if WorkerThreadPool.is_task_completed(_tasks[i]): WorkerThreadPool.wait_for_task_completion(_tasks[i]); _tasks.remove_at(i)
var _first := true
func ready_ratio() -> float: return 1.0 - float(_pending.size()) / maxf(_want.size(), 1.0) if not _want.is_empty() else 0.0

func _water_mesh() -> ArrayMesh:
	var v := PackedVector3Array(); var ix := PackedInt32Array(); var n := 28; var m := 48
	for i in n + 1: for j in m + 1: var r := 1.5 * (pow(9000.0, float(i) / n) - 1.0) ; v.append(Vector3(cos(TAU * j / m) * r, 0, sin(TAU * j / m) * r))
	for i in n: for j in m: var a := i * (m + 1) + j; ix.append_array([a, a + 1, a + m + 1, a + 1, a + m + 2, a + m + 1])
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_INDEX] = ix; var q := ArrayMesh.new(); q.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr); return q

# ---------- 식생/바위/광물 ----------
func _species(sd: int) -> void:
	species.clear(); rocks.clear(); var r := U.rng(sd); grass_mesh = null
	for i in 2: rocks.append(Flora.rock_mesh(sd + i, pal[2].lerp(Color(.5, .48, .46), .3)))
	if form == 5: return
	if body.life > 0:
		var gp := [pal[0], pal[1], pal[2], body.pal[3] if body.pal.size() == 4 and body.kind == "toxic" else Color(.85, .7, .3)]; if body.tex == "earth": gp[1] = Color(.24, .40, .16)
		for i in 3: species.append(Flora.plant(sd + 100 + i * 13, body.kind, gp))
		grass_mesh = Flora.grass(r, (gp[1] as Color).lightened(.12))
	elif body.kind == "crystal": for i in 2: species.append(Flora.plant(sd + 100 + i * 13, "crystal", pal))

func _scatter(c: Vector2i, gen: int) -> void:
	var r := U.rng(U.h(c.x, c.y, body.seed, 3)); var sets := []; var x0 := c.x * CELL; var z0 := c.y * CELL
	for si in species.size() + rocks.size():
		var buf := PackedFloat32Array(); var isr := si >= species.size(); var sp: Dictionary = {} if isr else species[si]; var cnt := (14 if form in [0, 3, 6] else 8) if isr else int((34 if body.life > 0 else 14) * sp.density * (green if body.kind == "terra" else 1.0)); var cl := n2.get_noise_2d(x0 * .4 + si * 500, z0 * .4)
		if not isr: cnt = int(cnt * clampf(.9 + cl * 3.0, .1, 2.0))
		for i in cnt:
			var x := r.randf() * CELL; var z := r.randf() * CELL; var h := height(x0 + x, z0 + z)
			var s: float = r.randf_range(sp.scale.x, sp.scale.y) if not isr else .25 + pow(r.randf(), 5.0) * 4.5
			if h < sea + (1.2 if not isr else -2.0) or (form == 2 and not isr and h > 210): continue
			var h2 := height(x0 + x + 1.5, z0 + z); if not isr and absf(h2 - h) > 1.2: continue
			var b := Basis(Vector3.UP, r.randf() * TAU).scaled(Vector3(s, s * r.randf_range(.8, 1.2), s)); if isr: b = Basis(Vector3(r.randf(), 1, r.randf()).normalized(), r.randf() * TAU).scaled(Vector3(s, s * r.randf_range(.6, 1.1), s))
			buf.append_array([b.x.x, b.y.x, b.z.x, x, b.x.y, b.y.y, b.z.y, h - .15 * s, b.x.z, b.y.z, b.z.z, z])
		sets.append(buf)
	var os := []; var on := 1 + (r.randi() % 3 if r.randf() < .6 else 0)
	for i in on:
		var x := r.randf() * CELL; var z := r.randf() * CELL; var h := height(x0 + x, z0 + z); if h < sea + .3: continue
		var q := r.randf(); var li: Array = body.ores; var oi := mini(int(q * q * li.size()), li.size() - 1); os.append([Vector3(x0 + x, h, z0 + z), li[oi], r.randi_range(3, 9), "%d,%d,%d" % [c.x, c.y, i]])
	_mx.lock(); _cdone.append([c, sets, os, gen]); _mx.unlock()

func _mm(mesh: Mesh, buf: PackedFloat32Array, m: Material, p: Vector3, par: Node) -> void:
	if buf.is_empty(): return
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = mesh; mm.instance_count = buf.size() / 12; mm.buffer = buf; var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.position = p; par.add_child(mi)

func _grass_cell(c: Vector2i) -> void:
	var S := 20.0; var r := U.rng(U.h(c.x, c.y, 88)); var buf := PackedFloat32Array(); var x0 := c.x * S; var z0 := c.y * S
	for i in int(70 * clampf(green, .1, 1.0)):
		var x := r.randf() * S; var z := r.randf() * S; var h := ground(x0 + x, z0 + z); if h < sea + 1.5 or h > 190: continue
		var s := r.randf_range(.6, 1.5); var b := Basis(Vector3.UP, r.randf() * TAU).scaled(Vector3(s, s, s)); buf.append_array([b.x.x, b.y.x, b.z.x, x, 0, b.y.y, 0, h, b.x.z, b.y.z, b.z.z, z])
	var n := Node3D.new(); root.add_child(n); n.position = Vector3(x0 - ox, 0, z0 - oz); _mm(grass_mesh, buf, grass_mat, Vector3.ZERO, n); _grass[c] = n

func _update_props(px: float, pz: float, alt: float) -> void:
	var cc := Vector2i(floori(px / CELL), floori(pz / CELL)); var R := 3 if alt < 500 else 0
	if form != 5 and R > 0:
		for i in range(-R, R + 1): for j in range(-R, R + 1):
			var c := cc + Vector2i(i, j); if i * i + j * j > 11 or _cells.has(c) or _cbusy.has(c) or _cbusy.size() > 5: continue
			_cbusy[c] = true; _task(_scatter.bind(c, _gen))
	_mx.lock(); var it = _cdone.pop_front(); _mx.unlock()
	if it != null and it[3] == _gen:
		var c: Vector2i = it[0]; var n := Node3D.new(); root.add_child(n); n.position = Vector3(c.x * CELL - ox, 0, c.y * CELL - oz); _cells[c] = n; _cbusy.erase(c)
		for i in it[1].size(): _mm(species[i].mesh if i < species.size() else rocks[i - species.size()], it[1][i], prop_mat if i < species.size() else rock_mat, Vector3.ZERO, n)
		for o in it[2]:
			if mined.has(body.name + o[3]): continue
			var node := U.inst(root, Flora.ore_mesh(o[1], hash(o[3])), rock_mat, Vector3(o[0].x - ox, o[0].y, o[0].z - oz)); node.scale = Vector3.ONE * (.7 + o[2] * .06); ores.append({"pos": o[0], "ore": o[1], "n": o[2], "node": node, "hp": 1.0, "key": body.name + o[3], "cell": c})
	for c in _cells.keys():
		if absi(c.x - cc.x) > 4 or absi(c.y - cc.y) > 4 or alt > 700:
			_cells[c].queue_free(); _cells.erase(c)
			for i in range(ores.size() - 1, -1, -1): if ores[i].cell == c: ores[i].node.queue_free(); ores.remove_at(i)
	if grass_mesh and green > .12:
		var g := Vector2i(floori(px / 20.0), floori(pz / 20.0)); var made := 0
		if alt < 40: for i in range(-3, 4): for j in range(-3, 4):
			var c := g + Vector2i(i, j); if not _grass.has(c) and made < 1: _grass_cell(c); made += 1
		for c in _grass.keys(): if absi(c.x - g.x) > 4 or absi(c.y - g.y) > 4 or alt > 60: _grass[c].queue_free(); _grass.erase(c)

# ---------- 유적 ----------
func _add_poi(p: Dictionary) -> void:
	p.pos.y = height(p.pos.x, p.pos.z)
	if p.pos.y < sea: return
	var b := Structs.poi(p.type, int(p.pos.x) * 7 + int(p.pos.z)); p["name"] = b[1]; p["lore"] = b[2]; p["done"] = false; p["key"] = "%s|%s|%d,%d" % [body.name, p.type, int(lat0 * 50 + p.pos.x), int(lon0 * 50 + p.pos.z)]; var n: Node3D = b[0]; root.add_child(n); n.position = p.pos - Vector3(ox, 0, oz); n.rotation.y = U.hf(int(p.pos.x)) * TAU; p["node"] = n; pois.append(p)

func _update_pois(px: float, pz: float) -> void:
	var S := 900.0; var c := Vector2i(floori(px / S), floori(pz / S))
	for i in range(-1, 2): for j in range(-1, 2):
		var k := c + Vector2i(i, j); if _poi_cells.has(k): continue
		_poi_cells[k] = true; var s := U.h(k.x, k.y, body.seed, 55); if (s % 100) > (62 if k != Vector2i.ZERO else 100) or form == 5: continue
		var ty: Array = ["monolith", "wreck", "cache", "obelisk", "cache", "bones", "geyser", "dish"];
		if k == Vector2i.ZERO and body.poi in ["apollo", "rover"]: continue
		var bp := Vector3.ZERO; var bs := 1e9
		for q in 12: # 셀 안에서 가장 평평한 자리
			var u := U.h(k.x * 31 + q, k.y, s, 9); var x := k.x * S + 100 + u % 700; var z := k.y * S + 100 + (u / 700) % 700; var h0 := height(x, z); var e := absf(height(x + 7, z) - h0) + absf(height(x, z + 7) - h0) + absf(height(x - 7, z) - h0) + absf(height(x, z - 7) - h0) + (1e6 if h0 < sea + 1 else 0.0); if e < bs: bs = e; bp = Vector3(x, 0, z)
		_add_poi({"type": ty[(s / 100) % ty.size()], "pos": bp})

func _spawn_saved_base() -> void:
	for b in G.d.base.get(site_key(), []): spawn_base(b)
func site_key() -> String: return "%s|%s|%d|%d" % [G.d.star, body.name, roundi(lat0 * 100), roundi(lon0 * 100)]
func spawn_base(b: Dictionary) -> void:
	var n := Structs.base(b.t); root.add_child(n); n.position = Vector3(b.x - ox, ground(b.x, b.z), b.z - oz); n.rotation.y = b.get("r", 0.0)

# ---------- 날씨/하늘 ----------
func _setup_weather(b: Body) -> void:
	if weather: weather.queue_free(); weather = null
	var r := U.rng(b.seed + int(Time.get_unix_time_from_system() / 900)); weather_kind = ""
	match b.kind:
		"terra": weather_kind = ("snow" if b.temp < 270 else "rain") if r.randf() < .35 else ""
		"ice": weather_kind = "snow" if b.atm > .05 else ""
		"desert": weather_kind = "dust" if b.atm > .2 else ""
		"lava": weather_kind = "ember"
		"toxic": weather_kind = "spore"
		"crystal": weather_kind = "spore"
	wind = r.randf_range(.1, 1.0) * clampf(b.atm, 0, 1)
	if weather_kind == "": return
	wmat = U.shader_mat("res://shaders/particles.gdshader", 5); weather = U.inst(self, pt_mesh(1400 if weather_kind == "rain" else 900, weather_kind == "rain"), wmat); U.always_visible(weather)
	var P: Array = {"snow": [Color(1, 1, 1, .7), 3.0, .4, 24.0], "rain": [Color(.6, .7, .85, .28), 1.0, 0.0, 22.0], "dust": [Color(.8, .55, .35, .22), 4.0, .6, 30.0], "ember": [Color(1, .45, .1, .9), 2.6, 1.2, 30.0], "spore": [b.pal[3].lightened(.2) if b.pal.size() == 4 else Color.WHITE, 2.4, 1.6, 26.0]}[weather_kind]
	wmat.set_shader_parameter("line", 1.0 if weather_kind == "rain" else 0.0);	wmat.set_shader_parameter("color", P[0]); wmat.set_shader_parameter("size", P[1]); wmat.set_shader_parameter("wob", P[2]); wmat.set_shader_parameter("box", P[3]); wmat.set_shader_parameter("streak", Vector3(wind, -9, 0) * .07 if weather_kind == "rain" else Vector3.ZERO)

func basis_sys(px: float, pz: float) -> Basis:
	## 지형 좌표(동,위,남) -> 항성계
	var lat := clampf(lat0 - pz / body.R, -1.5, 1.5); var lon := lon0 + px / (body.R * maxf(cos(lat0), .1)); var up := Vector3(cos(lat) * cos(lon), sin(lat), -cos(lat) * sin(lon)); var e := Vector3(-sin(lon), 0, -cos(lon)); return body.rot(G.time) * Basis(e, up, e.cross(up))

func shift_origin(px: float, pz: float) -> void:
	if absf(px - ox) < 6000 and absf(pz - oz) < 6000: return
	var nx := roundf(px / 1024) * 1024; var nz := roundf(pz / 1024) * 1024; var d := Vector3(ox - nx, 0, oz - nz); ox = nx; oz = nz
	for c in root.get_children(): if c is Node3D and c != water and c != fauna: c.position += d
	if fauna: fauna.shift(d)

func update(dt: float, px: float, py: float, pz: float, to_world: Basis, space: Space, vel: Vector3) -> void:
	## px,py,pz: 관찰자(함선 또는 플레이어)의 지형 좌표
	var g := maxf(py - maxf(height(px, pz), sea), 0.0); _update_terrain(px, pz, g)
	_tick += dt; _update_props(px, pz, g)
	if _tick > .5: _tick = 0.0; _update_pois(px, pz)
	if water: water.position = Vector3(px - ox, sea, pz - oz); water.material_override.set_shader_parameter("off", Vector2(px, pz))
	var up := to_world.y; var sun := (space.frame * space.sun_dir_sys).normalized(); sun_h = sun.dot(up); day = smoothstep(-.14, .18, sun_h); var b := body; var mars := b.name == "화성"
	var sc := Space.star_col(space.bodies[0]).lerp(Color.WHITE, .5); var dens := clampf(1.0 - exp(-b.atm * 3.2), 0.0, 1.0); var low := 1.0 - clampf(sun_h * 3.0, 0, 1)
	var setc := (Color(1, .45, .18) if not mars else Color(.35, .55, .85)) * sc; var hor := b.atm_col.lerp(Color.WHITE, .35 if b.kind == "terra" else .15) * sc; var zen := Color(b.atm_col.r * b.atm_col.r, b.atm_col.g * b.atm_col.g, b.atm_col.b) * sc * .75
	var thin := exp(-maxf(py, 0.0) / 9000.0); var fog := hor.lerp(setc, low * .45) * (day * minf(dens * 1.4, 1.0)); fog += Color(.012, .016, .03) * dens
	var hz := {"rain": 2.6, "snow": 2.2, "dust": 2.4, "ember": 1.6}.get(weather_kind, 1.0) as float
	if form == 5: hz = 2.2
	var sv := smoothstep(-.02, .06, sun_h) * space.sun_vis; var tint := sc.lerp(setc, low * dens * .7) * sv * lerpf(2.3, 1.5, dens)
	var gl := RenderingServer; gl.global_shader_parameter_set("u_suncol", tint); gl.global_shader_parameter_set("u_fogcol", fog); gl.global_shader_parameter_set("u_fog", dens * .00019 * hz * thin + 1e-7)
	var amb := (hor * day * .95 * dens + Color(.05, .055, .075) + (setc * .12 * low * day * dens) + gcol.lerp(Color.WHITE, .4) * sc * maxf(sun_h + .1, 0) * .13); if form == 5: amb += hor * day * .3
	if _flash > 0: _flash = maxf(_flash - dt * 4.0, 0); amb += Color(.8, .85, 1) * _flash
	elif form == 5 and randf() < dt * .12: _flash = randf_range(.5, 1.2); if g < 3000: Sfx.play("thud", -8, .5)
	gl.global_shader_parameter_set("u_amb", amb); sky.visible = b.atm > .04 or b.kind == "ice"
	var S := sky_mat; S.set_shader_parameter("to_local", to_world.transposed()); S.set_shader_parameter("zen", zen); S.set_shader_parameter("hor", hor); S.set_shader_parameter("setc", setc); S.set_shader_parameter("dens", dens * thin); S.set_shader_parameter("day", day); S.set_shader_parameter("cloud", b.cloud if form != 5 else .8); S.set_shader_parameter("off", Vector2(px, pz) * 4e-5); S.set_shader_parameter("flash", _flash); S.set_shader_parameter("aurora", 1.0 if b.kind == "ice" else (.6 if absf(lat0) > 1.0 else 0.0)); if b.pal.size() == 4 and b.kind == "ice": S.set_shader_parameter("aur", Color(.2, 1, .6))
	if weather:
		var wv: Vector3 = {"snow": Vector3(wind * 2, -1.4, .4), "rain": Vector3(wind, -9, 0), "dust": Vector3(4 + wind * 9, -.1, 1), "ember": Vector3(.5, .9, .2), "spore": Vector3(.25, .08, .1)}[weather_kind]; _wt += (vel * -1.0 + wv) * dt
		wmat.set_shader_parameter("rot", to_world); wmat.set_shader_parameter("travel", -_wt); weather.visible = g < 900
	if fauna: fauna.tick(dt, px, pz, g)
var _wt := Vector3.ZERO
