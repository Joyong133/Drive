class_name Surface
extends Node3D
## 행성 표면: 쿼드트리 LOD 무한 지형 + 식생/바위/광물/유적/날씨/하늘
const ROOT := 8192.0
const N := 24
const CELL := 128.0
const MICRO := [.35, .30, .45, .30, .5, 0.0, .35]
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
var pm: Array[ShaderMaterial] = []    # 식물 [가까움, 멂, 풀]
var rm: Array[ShaderMaterial] = []    # 바위 [가까움, 멂, 자갈]
var blob_mat: ShaderMaterial
const NEAR := Vector2(34, 24)          # 식물/바위 고해상도 반경
static var _rk := {}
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
var grass: Array = []                # {mesh, n, rock}
var _bufs := {}
var _gbusy := {}
var _gdone: Array = []
var _ndone: Array = []
var _nodes := {}
var _npos := Vector2(1e9, 1e9)
var _nbusy := false
var _nver := 0
var ores: Array = []                 # {pos(지형), ore, n, node, hp, key}
var pois: Array = []                 # {pos, type, name, node, done}
var _poi_cells := {}
var mined := {}
var items: Array = []                # 채취물 (forage.gd)
var finds: Array = []
var fmats := {}
var lures: Array = []                # 동물이 관심을 갖는 먹이
var _cutd := {}                      # 베어 낸 나무 {칸: [[종, 번호, 위치, 굵기]]}
var fauna: Fauna
var _detail: Texture2D
var _tick := 0.0
var sun_h := 1.0
var day := 1.0
var _flash := 0.0
var wind := 0.3

func _ready() -> void:
	_detail = load("res://assets/tex/detail.png"); visible = false
	sky_mat = U.shader_mat("res://shaders/air.gdshader", -20); sky_mat.set_shader_parameter("detail", _detail); sky_mat.set_shader_parameter("ctex", load("res://assets/tex/cloud.png")); sky = U.inst(self, U.disc_mesh(16, 32), sky_mat); U.always_visible(sky)
	mat = U.shader_mat("res://shaders/terrain.gdshader"); mat.set_shader_parameter("detail", _detail)
	mat.set_shader_parameter("ga", U.tex_arr("res://assets/tex/ground_a.webp")); mat.set_shader_parameter("gn", U.tex_arr("res://assets/tex/ground_n.webp"))
	for i in 3:
		var a := U.shader_mat("res://shaders/plant.gdshader"); a.set_shader_parameter("leaves", U.tex_arr("res://assets/tex/leaves.webp")); pm.append(a); var b := U.shader_mat("res://shaders/rock.gdshader"); b.set_shader_parameter("ra", U.tex_arr("res://assets/tex/rocks_a.webp")); b.set_shader_parameter("rn", U.tex_arr("res://assets/tex/rocks_n.webp")); rm.append(b)
		a.set_shader_parameter("range", [Vector2(0, NEAR.x), Vector2(NEAR.x, 1e9), Vector2(0, 1e9)][i]); b.set_shader_parameter("range", [Vector2(0, NEAR.y), Vector2(NEAR.y, 1e9), Vector2(0, 1e9)][i]); a.set_shader_parameter("fade_d", [430.0, 430.0, 62.0][i]); b.set_shader_parameter("fade_d", [430.0, 430.0, 46.0][i])
	blob_mat = U.shader_mat("res://shaders/blob.gdshader", -15); blob_mat.set_shader_parameter("detail", _detail)

static func rock(k: int, l: int) -> ArrayMesh:
	var q := k * 3 + l; if not _rk.has(q): _rk[q] = load("res://assets/mesh/rock_%d_%d.res" % [k, l])
	return _rk[q]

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
		if b.kind == "terra": green = clampf((mc.g - mc.r) * 9.0 + .55, .04, 1.3) if b.tex else clampf(.35 + n1.get_noise_2d(77, 33) * 2.0, .15, 1.2); pal[0] = Color(.78, .70, .52); if b.tex and off < 0: pal[1] = Color(.30, .37, .13); green = 1.0
		if b.kind == "toxic": pal[0] = pal[1].lightened(.15)
	# 지면 층 [낮은곳, 평지, 얼룩, 높은곳, 절벽]: 0풀숲 1모래 2자갈 3월면토 4눈 5갈라진바위 6퇴적절벽 7바위 8마른진흙 9이끼바위 10낙엽 11풀밭
	var ly: Array = {0: [3, 3, 2, 3, 7], 1: [1, 1, 2, 5, 6], 2: [1, 11, 0, 9, 9], 3: [4, 4, 8, 4, 5], 4: [5, 5, 2, 7, 5], 5: [3, 3, 3, 3, 3], 6: [2, 8, 5, 5, 7]}[form]
	if b.kind == "toxic": ly = [8, 10, 8, 9, 9]
	elif b.kind == "terra" and green < .3: ly = [1, 2, 8, 5, 6]
	mat.set_shader_parameter("lay", Vector4(ly[0], ly[1], ly[2], ly[3])); mat.set_shader_parameter("lays", float(ly[4])); mat.set_shader_parameter("soft", .92 if form == 5 else 0.0); mat.set_shader_parameter("gloss", {3: .55, 6: .35, 4: .12}.get(form, 0.0)); mat.set_shader_parameter("bump", {3: 1.0, 0: 1.15}.get(form, 1.3)); mat.set_shader_parameter("crat", 1.0 if form == 0 and b.atm < .1 else 0.0); mat.set_shader_parameter("patchy", {0: .38, 3: .36, 1: .45}.get(form, .5))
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
	for c in [_chunks, _pending, _want, _cells, _cbusy, _grass, _poi_cells, _bufs, _gbusy, _nodes]: c.clear()
	_gdone.clear(); _ndone.clear(); _nbusy = false; _npos = Vector2(1e9, 1e9)
	ores.clear(); pois.clear(); _sh_fix.clear(); items.clear(); finds = []; fmats.clear(); lures.clear(); _cutd.clear(); fauna = null; water = null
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
	h += n2.get_noise_2d(x * 5.0 + 900, z * 5.0) * MICRO[form]
	h *= amp if form != 2 and form != 4 else 1.0
	if site_flat: h *= lerpf(.05, 1.0, smoothstep(120.0, 900.0, sqrt((x - 40) * (x - 40) + (z + 30) * (z + 30)))) # 역사적 착륙지는 평지
	return h

func ground(x: float, z: float) -> float:
	## 가장 촘촘한 격자의 삼각형과 일치하는 발밑 높이
	var s := 32.0 / N; var fx := x / s; var fz := z / s; var ix := floorf(fx); var iz := floorf(fz); fx -= ix; fz -= iz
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
	var v := PackedVector3Array(); var n := PackedVector3Array(); var u := PackedVector2Array(); var u2 := PackedVector2Array(); var ix := PackedInt32Array(); var m := N + 1
	for j in m:
		for i in m:
			var k := (j + 1) * w + i + 1; v.append(Vector3(i * s, H[k], j * s)); n.append(Vector3(H[k - 1] - H[k + 1], 2.0 * s, H[k - w] - H[k + w]).normalized()); u.append(Vector2(x0 + i * s, z0 + j * s)); u2.append(Vector2(clampf(1.0 - ((H[k - 1] + H[k + 1] + H[k - w] + H[k + w]) * .25 - H[k]) / s * 2.2, .5, 1.12), 0))
	for j in N:
		for i in N: var a := j * m + i; ix.append_array([a, a + 1, a + m + 1, a, a + m + 1, a + m])
	var sk := s * 1.6 + 1.0
	for e in 4:   # 스커트: LOD 경계 틈 가리기
		for i in m:
			var k: int = [i, N * m + i, i * m, i * m + N][e]; v.append(v[k] - Vector3(0, sk, 0)); n.append(n[k]); u.append(u[k]); u2.append(u2[k])
			if i > 0:
				var p: int = [i - 1, N * m + i - 1, (i - 1) * m, (i - 1) * m + N][e]; var q := v.size() - 1
				if e == 0 or e == 3: ix.append_array([p, q - 1, k, k, q - 1, q])
				else: ix.append_array([p, k, q - 1, k, q, q - 1])
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_NORMAL] = n; arr[Mesh.ARRAY_TEX_UV] = u; arr[Mesh.ARRAY_TEX_UV2] = u2; arr[Mesh.ARRAY_INDEX] = ix
	_mx.lock(); _done.append([key, arr, gen]); _mx.unlock()

func _leaves(key: Vector3i, px: float, pz: float, alt: float, out: Dictionary) -> void:
	var sz := ROOT / float(1 << key.z); var cx := (key.x + .5) * sz; var cz := (key.y + .5) * sz; var dx := maxf(absf(px - cx) - sz * .5, 0.0); var dz := maxf(absf(pz - cz) - sz * .5, 0.0); var d := sqrt(dx * dx + dz * dz + alt * alt)
	if key.z < 8 and d < sz * .8:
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
	species.clear(); rocks.clear(); grass.clear(); var r := U.rng(sd); var life := body.life > 0; var terra := body.kind == "terra"
	var tint := (pal[2] as Color).lerp(Color(.5, .48, .46), .35); if form == 4: tint = Color(.20, .17, .16)
	for m in rm: m.set_shader_parameter("tint", tint); m.set_shader_parameter("ground", pal[1]); m.set_shader_parameter("dust", {0: .75, 1: .7, 3: .3, 4: .1}.get(form, .3)); m.set_shader_parameter("snow", .9 if form == 3 or (terra and body.temp < 262) else 0.0); m.set_shader_parameter("gloss", .5 if form in [3, 6] else 0.0)
	pm[2].set_shader_parameter("root", Color(pal[1].r, pal[1].g, pal[1].b, 1.0))
	if form == 5: return
	var pool: Array = [7, 8, 9, 10, 11] if form == 0 else [0, 1, 2, 3, 4, 5, 6]
	for i in 4: var k: int = pool[r.randi() % pool.size()]; pool.erase(k); rocks.append(k)
	if life:
		var gp := [pal[0], pal[1], pal[2], body.pal[3] if body.pal.size() == 4 and body.kind == "toxic" else Color(.85, .7, .3)]; if body.tex == "earth": gp[1] = Color(.24, .40, .16)
		if terra:
			# 기후에 맞춘 식생: 추우면 침엽수, 더우면 야자, 메마르면 아카시아
			var al := absf(lat0); var set: Array = ["broad", "birch", "bush", "fern"]
			if body.temp < 275 or al > .85: set = ["conifer", "conifer", "birch", "bush"]
			elif al < .4 and green > .5: set = ["palm", "broad", "fern", "bush"]
			elif green < .45: set = ["acacia", "bush", "acacia"]
			elif r.randf() < .4: set = ["conifer", "broad", "fern", "bush"]
			for i in set.size(): species.append(Flora.form(set[i], sd + 100 + i * 13, body.kind, gp, body.tex == "earth"))
			var gc := Color(.86, .82, .70).lerp(Color(1.0, .9, .68), clampf(1.0 - green, 0, 1)); var mx := 0.0; if body.tex != "earth" and r.randf() < .4: gc = (gp[1] as Color).lightened(.2); mx = .6
			for q in ([[9, 120], [8, 80], [12, 6], [11, 7]] if green > .45 else [[10, 60], [9, 24], [15, 10]]): grass.append({"mesh": Flora.grass(q[0], gc if q[0] < 11 else Color(.85, .82, .8), mx if q[0] < 11 else 0.0, 6 if q[0] < 11 else 2), "n": q[1], "rock": false})
		else:
			for i in 4: species.append(Flora.plant(sd + 100 + i * 13, body.kind, gp))
			var gc := (gp[1] as Color).lerp(gp[3], .3).lightened(.25)
			for q in [[15, 70], [7, 14], [8, 50]]: grass.append({"mesh": Flora.grass(q[0], gc if q[0] != 7 else (gp[3] as Color).lightened(.1), .85), "n": q[1], "rock": false})
	elif body.kind == "crystal": for i in 3: species.append(Flora.plant(sd + 100 + i * 13, "crystal", pal))
	finds = Forage.table(self)
	for i in 2: grass.append({"mesh": rock(rocks[i], 2), "n": 6 if life else 20, "rock": true})

func _scatter(c: Vector2i, gen: int) -> void:
	var r := U.rng(U.h(c.x, c.y, body.seed, 3)); var sets := []; var x0 := c.x * CELL; var z0 := c.y * CELL; var blob := PackedFloat32Array()
	for si in species.size() + rocks.size():
		var buf := PackedFloat32Array(); var isr := si >= species.size(); var sp: Dictionary = {} if isr else species[si]; var cnt := (10 if form in [0, 3, 6] else 6) if isr else int((30 if body.life > 0 else 12) * sp.density * (green if body.kind == "terra" else 1.0)); var cl := n2.get_noise_2d(x0 * .4 + si * 500, z0 * .4)
		if not isr: cnt = int(cnt * clampf(.9 + cl * 3.0, .1, 2.0))
		var gx := r.randf() * CELL; var gz := r.randf() * CELL
		for i in cnt:
			var x := r.randf() * CELL; var z := r.randf() * CELL
			if i % 3 > 0: x = fposmod(gx + r.randfn(0, 14), CELL); z = fposmod(gz + r.randfn(0, 14), CELL) # 무리 짓기
			if i % 9 == 8: gx = r.randf() * CELL; gz = r.randf() * CELL
			var h := height(x0 + x, z0 + z); var s: float = r.randf_range(sp.scale.x, sp.scale.y) if not isr else .22 + pow(r.randf(), 5.0) * 4.2
			if h < sea + (1.2 if not isr else -2.0) or (form == 2 and not isr and h > 210): continue
			var hx := height(x0 + x + 1.5, z0 + z) - h; var hz := height(x0 + x, z0 + z + 1.5) - h; if not isr and absf(hx) + absf(hz) > 1.6: continue
			var up := Vector3(-hx, 1.5, -hz).normalized(); var b := Basis(Vector3.UP, r.randf() * TAU).scaled(Vector3(s, s * r.randf_range(.85, 1.2), s))
			if isr: b = Basis(Quaternion(Vector3.UP, up)) * Basis(Vector3.UP, r.randf() * TAU) * Basis(Vector3.RIGHT, r.randfn(0, .18)).scaled(Vector3(s, s * r.randf_range(.7, 1.15), s))
			var y := h - (.16 * s if isr else .1 * s); buf.append_array([b.x.x, b.y.x, b.z.x, x, b.x.y, b.y.y, b.z.y, y, b.x.z, b.y.z, b.z.z, z])
			var br: float = s * .95 if isr else s * sp.r; var bh: float = s * .9 if isr else s * sp.h * .85
			if br > .3: var t := up.cross(Vector3.FORWARD).normalized() * br; var u := up * bh; blob.append_array([t.x, u.x, 0, x, t.y, u.y, 0, h, t.z, u.z, 1, z])
		sets.append(buf)
	var os := []; var on := 1 + (r.randi() % 3 if r.randf() < .6 else 0)
	for i in on:
		var x := r.randf() * CELL; var z := r.randf() * CELL; var h := height(x0 + x, z0 + z); if h < sea + .3: continue
		var q := r.randf(); var li: Array = body.ores; var oi := mini(int(q * q * li.size()), li.size() - 1); os.append([Vector3(x0 + x, h, z0 + z), li[oi], r.randi_range(3, 9), "%d,%d,%d" % [c.x, c.y, i]])
	_mx.lock(); _cdone.append([c, sets, os, gen, blob]); _mx.unlock()

func _mm(mesh: Mesh, buf: PackedFloat32Array, m: Material, p: Vector3, par: Node) -> MultiMeshInstance3D:
	if buf.is_empty(): return null
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = mesh; mm.instance_count = buf.size() / 12; mm.buffer = buf; var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.material_override = m; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.position = p; par.add_child(mi); return mi

const GS := 20.0
func _scatter_grass(c: Vector2i, gen: int) -> void:
	var r := U.rng(U.h(c.x, c.y, 88)); var x0 := c.x * GS; var z0 := c.y * GS; var out := []
	for gi in grass.size():
		var g: Dictionary = grass[gi]; var buf := PackedFloat32Array(); var dn := clampf(1.0 + n2.get_noise_2d(x0 * 3.0 + gi * 700, z0 * 3.0) * 2.2, .15, 1.8); var k := int(g.n * dn * (1.0 if g.rock else clampf(green, .25, 1.0)))
		for i in k:
			var x := r.randf() * GS; var z := r.randf() * GS; var h := ground(x0 + x, z0 + z); if h < sea + (1.5 if not g.rock else -1.0) or (not g.rock and form == 2 and h > 190): continue
			var s := r.randf_range(.28, .5) + pow(r.randf(), 4.0) * .55 if not g.rock else .03 + pow(r.randf(), 3.0) * .22; var b := Basis(Vector3.UP, r.randf() * TAU).scaled(Vector3(s, s, s)); if g.rock: b = Basis(Vector3(r.randf(), 1, r.randf()).normalized(), r.randf() * TAU).scaled(Vector3(s, s, s)); h -= s * .25
			buf.append_array([b.x.x, b.y.x, b.z.x, x, b.x.y, b.y.y, b.z.y, h, b.x.z, b.y.z, b.z.z, z])
		out.append(buf)
	var its: Array = Forage.scatter(self, c); _mx.lock(); _gdone.append([c, out, gen, its]); _mx.unlock()

func _gather(px: float, pz: float, cells: Dictionary, gen: int, bx: float, bz: float) -> void:
	## 가까운 식물/바위만 모아 고해상도 메시로 그린다
	var out := []; var ns := species.size()
	for si in ns + rocks.size():
		var R := (NEAR.x if si < ns else NEAR.y) + 9.0; var buf := PackedFloat32Array(); var R2 := R * R
		for c: Vector2i in cells:
			var dx := c.x * CELL; var dz := c.y * CELL; if px < dx - R or px > dx + CELL + R or pz < dz - R or pz > dz + CELL + R: continue
			var b: PackedFloat32Array = cells[c][si]
			for i in range(0, b.size(), 12):
				var x := b[i + 3] + dx; var z := b[i + 11] + dz
				if (x - px) * (x - px) + (z - pz) * (z - pz) < R2 and absf(b[i + 5]) + absf(b[i + 6]) + absf(b[i + 4]) > 1e-5: var q := b.slice(i, i + 12); q[3] = x - bx; q[11] = z - bz; buf.append_array(q)
		out.append(buf)
	_mx.lock(); _ndone.append([out, bx, bz, gen]); _mx.unlock()

func _update_props(px: float, pz: float, alt: float) -> void:
	var cc := Vector2i(floori(px / CELL), floori(pz / CELL)); var R := 3 if alt < 500 else 0; var ns := species.size()
	if form != 5 and R > 0:
		for i in range(-R, R + 1): for j in range(-R, R + 1):
			var c := cc + Vector2i(i, j); if i * i + j * j > 11 or _cells.has(c) or _cbusy.has(c) or _cbusy.size() > 5: continue
			_cbusy[c] = true; _task(_scatter.bind(c, _gen))
	_mx.lock(); var it = _cdone.pop_front(); var gt = _gdone.pop_front(); var nt = _ndone.pop_front(); _mx.unlock()
	if it != null and it[3] == _gen:
		var c: Vector2i = it[0]; var n := Node3D.new(); root.add_child(n); n.position = Vector3(c.x * CELL - ox, 0, c.y * CELL - oz); _cells[c] = n; _cbusy.erase(c); for q in _cutd.get(c, []): _wipe(it[1], it[4], q[0], q[1]); _stump(n, q)
		_bufs[c] = it[1]; _nver += 1
		var close := maxi(absi(c.x - cc.x), absi(c.y - cc.y)) <= 1
		for i in it[1].size():
			var mi := _mm(species[i].far if i < ns else rock(rocks[i - ns], 1 if close else 2), it[1][i], pm[1] if i < ns else rm[1], Vector3.ZERO, n); if mi and i >= ns: mi.set_meta("rk", rocks[i - ns])
			elif mi: mi.set_meta("si", i)
		var bm := _mm(_blob_mesh(), it[4], blob_mat, Vector3.ZERO, n); if bm: bm.extra_cull_margin = 30; bm.set_meta("blob", 1)
		for o in it[2]:
			if mined.has(body.name + o[3]): continue
			var node := U.inst(root, Flora.ore_mesh(o[1], hash(o[3])), Flora.mat(), Vector3(o[0].x - ox, o[0].y, o[0].z - oz)); node.scale = Vector3.ONE * (.7 + o[2] * .06); ores.append({"pos": o[0], "ore": o[1], "n": o[2], "node": node, "hp": 1.0, "key": body.name + o[3], "cell": c})
	if cc != _lcc: # 칸이 바뀌면 바위 LOD 교체
		_lcc = cc
		for c in _cells: for mi in _cells[c].get_children(): if mi.has_meta("rk"): mi.multimesh.mesh = rock(mi.get_meta("rk"), 1 if maxi(absi(c.x - cc.x), absi(c.y - cc.y)) <= 1 else 2)
	for c in _cells.keys():
		if absi(c.x - cc.x) > 4 or absi(c.y - cc.y) > 4 or alt > 700:
			_cells[c].queue_free(); _cells.erase(c); _bufs.erase(c)
			for i in range(ores.size() - 1, -1, -1): if ores[i].cell == c: ores[i].node.queue_free(); ores.remove_at(i)
	# 가까운 고해상도 묶음
	if form != 5 and not _nbusy and alt < 60 and (Vector2(px, pz).distance_to(_npos) > 4.0 or _nseen != _nver): _nbusy = true; _npos = Vector2(px, pz); _nseen = _nver; _task(_gather.bind(px, pz, _bufs.duplicate(), _gen, roundf(px), roundf(pz)))
	if nt != null and nt[3] == _gen:
		_nbusy = false
		for i in nt[0].size():
			var mi: MultiMeshInstance3D = _nodes.get(i)
			if not mi: mi = MultiMeshInstance3D.new(); mi.multimesh = MultiMesh.new(); mi.multimesh.transform_format = MultiMesh.TRANSFORM_3D; mi.multimesh.mesh = species[i].mesh if i < ns else rock(rocks[i - ns], 0); mi.material_override = pm[0] if i < ns else rm[0]; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; root.add_child(mi); _nodes[i] = mi
			var b: PackedFloat32Array = nt[0][i]; mi.multimesh.instance_count = b.size() / 12; mi.position = Vector3(nt[1] - ox, 0, nt[2] - oz); mi.visible = not b.is_empty(); if not b.is_empty(): mi.multimesh.buffer = b
	if form != 5 and not grass.is_empty():
		var g := Vector2i(floori(px / GS), floori(pz / GS))
		if alt < 40: for i in range(-3, 4): for j in range(-3, 4):
			var c := g + Vector2i(i, j); if i * i + j * j < 13 and not _grass.has(c) and not _gbusy.has(c) and _gbusy.size() < 4: _gbusy[c] = true; _task(_scatter_grass.bind(c, _gen))
		if gt != null and gt[2] == _gen:
			var c: Vector2i = gt[0]; _gbusy.erase(c); var n := Node3D.new(); root.add_child(n); n.position = Vector3(c.x * GS - ox, 0, c.y * GS - oz); _grass[c] = n
			for i in gt[1].size(): _mm(grass[i].mesh, gt[1][i], rm[2] if grass[i].rock else pm[2], Vector3.ZERO, n)
			for a in gt[3]: Forage.make(self, n, a, c)
		for c in _grass.keys(): if absi(c.x - g.x) > 4 or absi(c.y - g.y) > 4 or alt > 60: _grass[c].queue_free(); _grass.erase(c); items = items.filter(func(q): return q.cell != c)
## 나무 한 그루를 배치에서 지운다 (blob: 접지 그림자)
static func _wipe(sets: Array, blob: PackedFloat32Array, si: int, i: int) -> void:
	var b: PackedFloat32Array = sets[si]; var k := i * 12; var x := b[k + 3]; var z := b[k + 11]; for j in 12: if j % 4 != 3: b[k + j] = 0.0
	sets[si] = b
	for q in range(0, blob.size(), 12): if absf(blob[q + 3] - x) < .001 and absf(blob[q + 11] - z) < .001: for j in 12: if j % 4 != 3: blob[q + j] = 0.0
func _stump(n: Node3D, q: Array) -> void:
	if q[3] > 0.0: var k: float = q[3] / .17; var mi := U.inst(n, load("res://assets/mesh/h_stump.res"), Forage.mats(self, "목재" if body.kind == "terra" else "외계 목질", 0)[0], q[2] + Vector3(0, .10 * k, 0)); mi.scale = Vector3.ONE * k; mi.rotation.y = q[1]; mi.visibility_range_end = 90; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
func cut(c: Vector2i, si: int, i: int, tw: float) -> Transform3D:
	var sets: Array = _bufs[c].duplicate(); var b: PackedFloat32Array = sets[si].duplicate(); sets[si] = b; var k := i * 12; var T := Transform3D(Basis(Vector3(b[k], b[k + 4], b[k + 8]), Vector3(b[k + 1], b[k + 5], b[k + 9]), Vector3(b[k + 2], b[k + 6], b[k + 10])), Vector3(b[k + 3] + c.x * CELL, b[k + 7], b[k + 11] + c.y * CELL))
	var bm: MultiMeshInstance3D = null; var fm: MultiMeshInstance3D = null
	for m in _cells[c].get_children(): if m.has_meta("blob"): bm = m
	else: if m.get_meta("si", -1) == si: fm = m
	var bl := bm.multimesh.buffer if bm else PackedFloat32Array(); _wipe(sets, bl, si, i); _bufs[c] = sets; _nver += 1; if bm: bm.multimesh.buffer = bl
	if fm: fm.multimesh.buffer = sets[si]
	if not _cutd.has(c): _cutd[c] = []
	var q := [si, i, T.origin - Vector3(c.x * CELL, 0, c.y * CELL), tw * T.basis.y.length()]; _cutd[c].append(q); _stump(_cells[c], q); return T
var _lcc := Vector2i(99999, 0)
var _nseen := -1
static var _bq: ArrayMesh
static func _blob_mesh() -> ArrayMesh:
	if not _bq:
		var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(-1, 0, -1), Vector3(1, 0, -1), Vector3(1, 0, 1), Vector3(-1, 0, 1)]); a[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3]); _bq = ArrayMesh.new(); _bq.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	return _bq

# ---------- 유적 ----------
func _add_poi(p: Dictionary) -> void:
	p.pos.y = height(p.pos.x, p.pos.z)
	if p.pos.y < sea: return
	var b := Structs.poi(p.type, int(p.pos.x) * 7 + int(p.pos.z)); p["name"] = b[1]; p["lore"] = b[2]; p["done"] = false; p["key"] = "%s|%s|%d,%d" % [body.name, p.type, int(lat0 * 50 + p.pos.x), int(lon0 * 50 + p.pos.z)]; var n: Node3D = b[0]; root.add_child(n); n.position = p.pos - Vector3(ox, 0, oz); n.rotation.y = U.hf(int(p.pos.x)) * TAU; p["node"] = n; pois.append(p); _shadow_for(n, p.type)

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
# ---------- 접지 그림자 (구조물, 동물) ----------
var _sh_mm: MultiMeshInstance3D
var _sh_fix: Array = [] # [node, 반지름, 높이]
func _shadows(fa: Fauna) -> void:
	if not is_instance_valid(_sh_mm):
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = _blob_mesh(); mm.instance_count = 64; _sh_mm = MultiMeshInstance3D.new(); _sh_mm.multimesh = mm; _sh_mm.material_override = blob_mat; _sh_mm.custom_aabb = AABB(Vector3.ONE * -500, Vector3.ONE * 1000); _sh_mm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; root.add_child(_sh_mm)
	_sh_mm.position = Vector3.ZERO; var n := 0; var mm2 := _sh_mm.multimesh
	for q in _sh_fix:
		if n >= 40 or not is_instance_valid(q[0]): continue
		n = _put_sh(mm2, n, q[0].position, q[1], q[2])
	if fa: for h in fa.herd: if n < 64 and h.k.plan != "flyer": n = _put_sh(mm2, n, Vector3(h.node.position.x, h.y, h.node.position.z), h.k.foot * h.s, .2 * h.s)
	mm2.visible_instance_count = n
func _put_sh(mm: MultiMesh, n: int, p: Vector3, r: float, hh: float) -> int:
	if p.length_squared() > 160000: return n
	var x := p.x + ox; var z := p.z + oz; var e := maxf(r * .6, .4); var up := Vector3(height(x - e, z) - height(x + e, z), 2 * e, height(x, z - e) - height(x, z + e)).normalized(); var t := up.cross(Vector3.FORWARD).normalized(); mm.set_instance_transform(n, Transform3D(Basis(t * r, up * hh, Vector3(0, 0, 1)), Vector3(p.x, ground(x, z), p.z))); return n + 1
const SH_R := {"flag": [.5, 1.6], "light": [.6, 2.0], "habitat": [5.6, 2.0], "green": [5.2, 1.6], "solar": [3.2, 1.0], "drill": [2.6, 3.0], "pad": [7.4, .4], "antenna": [1.6, 5.0], "statue": [1.7, 3.0], "monolith": [2.4, 5.0], "obelisk": [3.2, 6.0], "wreck": [6.5, 1.5], "cache": [1.5, .8], "bones": [5.0, .8], "geyser": [3.0, .5], "dish": [3.4, 4.0], "apollo": [4.2, 1.5], "rover": [1.5, .6], "io": [3, .6], "europa": [3, .6]}
func _shadow_for(n: Node3D, t: String) -> void: var q: Array = SH_R.get(t, [2.0, 1.0]); _sh_fix = _sh_fix.filter(func(v): return is_instance_valid(v[0])); _sh_fix.append([n, q[0], q[1]])

func spawn_base(b: Dictionary) -> void:
	var n := Structs.base(b.t); root.add_child(n); var y0 := ground(b.x, b.z); var y := y0; var rr: float = SH_R.get(b.t, [1.0])[0] * .75; for i in 8: y = maxf(y, ground(b.x + cos(i * TAU / 8) * rr, b.z + sin(i * TAU / 8) * rr)) # 경사지: 높은 쪽에 맞추고 기초가 아래를 받친다
	n.position = Vector3(b.x - ox, lerpf(y0, minf(y, y0 + 3.2), .7), b.z - oz); n.rotation.y = b.get("r", 0.0); _shadow_for(n, b.t)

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
	if b.kind in ["toxic", "crystal"]: var gz := zen.get_luminance(); zen = zen.lerp(Color(gz, gz, gz), .42); gz = hor.get_luminance(); hor = hor.lerp(Color(gz, gz, gz), .25)
	if mars: hor = Color(.86, .66, .46) * sc; zen = Color(.50, .35, .25) * sc; dens = .82
	var thin := exp(-maxf(py, 0.0) / 9000.0); var fog := hor.lerp(setc, low * .45) * (day * minf(dens * 1.4, 1.0)); fog += Color(.012, .016, .03) * dens
	var hz := {"rain": 2.6, "snow": 2.2, "dust": 2.4, "ember": 1.6}.get(weather_kind, 1.0) as float
	if form == 5: hz = 2.2
	var sv := smoothstep(-.02, .06, sun_h) * space.sun_vis; var tint := sc.lerp(setc, low * dens * .7) * sv * lerpf(2.3, 1.5, dens)
	var gl := RenderingServer; gl.global_shader_parameter_set("u_suncol", tint); gl.global_shader_parameter_set("u_fogcol", fog); gl.global_shader_parameter_set("u_fog", dens * .00019 * hz * thin + 1e-7)
	var amb := (hor * day * .95 * dens + Color(.05, .055, .075) + (setc * .12 * low * day * dens) + gcol.lerp(Color.WHITE, .4) * sc * maxf(sun_h + .1, 0) * .13); if form == 5: amb += hor * day * .3
	var ag := amb.get_luminance(); amb = amb.lerp(Color(ag, ag, ag), .45)
	if _flash > 0: _flash = maxf(_flash - dt * 4.0, 0); amb += Color(.8, .85, 1) * _flash
	elif form == 5 and randf() < dt * .12: _flash = randf_range(.5, 1.2); if g < 3000: Sfx.play("thud", -8, .5)
	gl.global_shader_parameter_set("u_amb", amb); sky.visible = b.atm > .04 or b.kind == "ice"
	var S := sky_mat; S.set_shader_parameter("to_local", to_world.transposed()); S.set_shader_parameter("zen", zen); S.set_shader_parameter("hor", hor); S.set_shader_parameter("setc", setc); S.set_shader_parameter("dens", dens * thin); S.set_shader_parameter("day", day); S.set_shader_parameter("cloud", b.cloud if form != 5 else .8); S.set_shader_parameter("off", Vector2(px, pz) * 4e-5); S.set_shader_parameter("flash", _flash); S.set_shader_parameter("aurora", 1.0 if b.kind == "ice" else (.6 if absf(lat0) > 1.0 else 0.0)); if b.pal.size() == 4 and b.kind == "ice": S.set_shader_parameter("aur", Color(.2, 1, .6))
	blob_mat.set_shader_parameter("strength", lerpf(.93, .62, dens) * (.35 + .65 * sv))
	space.star_gain = 1.0 - clampf(day * 1.5, 0, 1) * smoothstep(.25, .7, dens * thin)
	if weather:
		var wv: Vector3 = {"snow": Vector3(wind * 2, -1.4, .4), "rain": Vector3(wind, -9, 0), "dust": Vector3(4 + wind * 9, -.1, 1), "ember": Vector3(.5, .9, .2), "spore": Vector3(.25, .08, .1)}[weather_kind]; _wt += (vel * -1.0 + wv) * dt
		wmat.set_shader_parameter("rot", to_world); wmat.set_shader_parameter("travel", -_wt); weather.visible = g < 900
	if fauna: fauna.tick(dt, px, pz, g)
	_shadows(fauna)
var _wt := Vector3.ZERO
