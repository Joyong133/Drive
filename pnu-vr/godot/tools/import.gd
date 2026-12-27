extends SceneTree
# 블렌더 파이프라인 결과(/work/export, /work/tex) -> res://gen 리소스
# godot --headless --path godot --script res://tools/import.gd -- <작업> [인자...]
const TexPack = preload("res://scripts/texpack.gd")
var W := "/home/user/work"
func _init():
	if OS.has_environment("PNU_WORK"): W = OS.get_environment("PNU_WORK")
	var a := OS.get_cmdline_user_args()
	var t := Time.get_ticks_msec()
	DirAccess.make_dir_recursive_absolute("res://gen")
	match a[0] if a.size() else "":
		"arrays": arrays(a.slice(1))
		"tex": for x in a.slice(1): tex(x)
		"mesh": meshes(a.slice(1))
		"env": env()
		"inst": inst()
		"raw": raws(a.slice(1))
		"plants": plants()
		"pal": pal()
		"lm": lmpages()
		"inter": inter()
		"oplace": oplace()
		"nav": nav()
		"ui": packs("ui", ["b.ttf", "r.ttf", "map.webp"], ["fb", "fr", "map"])
		"sfx": packs("sfx", Array(DirAccess.get_files_at("%s/export/sfx" % W)), [])
		"noise": save(noise(), "res://gen/tex/noise.res")
	print("import ", a, " ", Time.get_ticks_msec() - t, " ms"); quit()
func astc(im: Image, q8 := true) -> Image:
	im.compress_from_channels(Image.COMPRESS_ASTC, Image.USED_CHANNELS_RGBA if im.get_format() == Image.FORMAT_RGBA8 else Image.USED_CHANNELS_RGB, Image.ASTC_FORMAT_8x8 if q8 else Image.ASTC_FORMAT_4x4)
	return im
func cached(p: String, q8: bool, size := 0) -> Image:
	var c := "%s/cache/astc/%s_%s_%d.res" % [W, p.get_file().get_basename(), "8" if q8 else "4", size]
	if FileAccess.file_exists(c) and FileAccess.get_modified_time(c) >= FileAccess.get_modified_time(p): 
		var r: Image = ResourceLoader.load(c, "", ResourceLoader.CACHE_MODE_IGNORE); r.resource_path = ""; return r
	DirAccess.make_dir_recursive_absolute(c.get_base_dir())
	var im := Image.load_from_file(p)
	if size and im.get_width() != size: im.resize(size, size * im.get_height() / im.get_width(), Image.INTERPOLATE_LANCZOS)
	im.generate_mipmaps(); astc(im, q8); ResourceSaver.save(im, c); return im
func save(r: Resource, p: String):
	DirAccess.make_dir_recursive_absolute(p.get_base_dir()); var e := ResourceSaver.save(r, p, ResourceSaver.FLAG_COMPRESS); if e: push_error("save %s %d" % [p, e])
# arrays <set> <albedo크기> <normal크기>
func arrays(a):
	for k in ["a", "n"]:
		var L: Array[Image] = []; var i := 0; var f := "%s/tex/%s_" + ("%03d" if a[0] == "bay" else "%02d") + "_%s.png"
		while FileAccess.file_exists(f % [W, a[0], i, k]): L.append(cached(f % [W, a[0], i, k], true, int(a[1 if k == "a" else 2]))); i += 1
		if L.is_empty(): continue
		var t := TexPack.new(); t.images = L; save(t, "res://gen/tex/%s_%s.res" % [a[0], k]); print(a[0], k, " layers ", L.size())
# tex <파일이름>[:4][:s크기]  export/*.png -> gen/tex
func tex(x: String):
	var s := x.split(":"); var sz := 0; var q8 := true
	for o in s.slice(1):
		if o == "4": q8 = false
		elif o.begins_with("s"): sz = int(o.substr(1))
	var t := ImageTexture.create_from_image(cached("%s/export/%s.png" % [W, s[0]], q8, sz)); save(t, "res://gen/tex/%s.res" % s[0])
func env():
	var b := PackedByteArray(); var n := 0
	for m in 8:
		var p := "%s/export/env_%d.png" % [W, m]; var im: Image
		if m < 6: im = Image.load_from_file(p)
		else: im = Image.load_from_file("%s/export/env_5.png" % W); im.resize(128 >> m, 128 >> m)
		im.convert(Image.FORMAT_RGB8); if m == 0: n = im.get_width()
		b.append_array(im.get_data())
	save(ImageTexture.create_from_image(Image.create_from_data(n, n, true, Image.FORMAT_RGB8, b)), "res://gen/tex/env.res")
func mesh_from(p: String) -> ArrayMesh:
	var f := FileAccess.open(p, FileAccess.READ); var n := f.get_32(); var h: Dictionary = JSON.parse_string(f.get_buffer(n).get_string_from_utf8()); var base := 4 + n
	var g := func(k): f.seek(base + int(h.arrays[k][0])); return f.get_buffer(int(h.arrays[k][1]))
	var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = g.call("pos").to_vector3_array(); A[Mesh.ARRAY_NORMAL] = g.call("nrm").to_vector3_array(); A[Mesh.ARRAY_TEX_UV] = g.call("uv").to_vector2_array()
	A[Mesh.ARRAY_COLOR] = g.call("col").to_color_array(); A[Mesh.ARRAY_INDEX] = g.call("idx").to_int32_array(); var fl := 0
	if h.arrays.has("uv2"): A[Mesh.ARRAY_TEX_UV2] = g.call("uv2").to_vector2_array()
	if h.arrays.has("cus"): A[Mesh.ARRAY_CUSTOM0] = g.call("cus").to_float32_array(); fl |= Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT
	var m := ArrayMesh.new()
	if A[Mesh.ARRAY_INDEX].size() == 0: return m
	var sf: Array = h.meta.get("surfaces", [])
	var lods := {}; var ks: Array = h.meta.get("lods", [])
	for i in ks.size(): lods[float(ks[i])] = g.call("lod%d" % i).to_int32_array()
	if sf.is_empty(): m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A, [], lods, fl | Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
	else:
		var I: PackedInt32Array = A[Mesh.ARRAY_INDEX]
		for s in sf: A[Mesh.ARRAY_INDEX] = I.slice(int(s[1]), int(s[1]) + int(s[2])); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A, [], {}, fl | Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES); m.surface_set_name(m.get_surface_count() - 1, s[0])
	m.set_meta("info", h.meta); return m
# mesh <폴더...>  export/<폴더>/*.bin -> gen/<폴더>/*.res
func meshes(a):
	for d in a:
		var n := 0
		for f in DirAccess.get_files_at("%s/export/%s" % [W, d]):
			if f.ends_with(".bin"): save(mesh_from("%s/export/%s/%s" % [W, d, f]), "res://gen/%s/%s.res" % [d, f.get_basename()]); n += 1
		print(d, " meshes ", n)

func pal():             # 256색 x 16행(마감 4 x 변형 4). rgb x 0.5, a = 재질 바꿔치기(층+1)
	var P: Array = JSON.parse_string(FileAccess.get_file_as_string("%s/export/pal.json" % W)); var im := Image.create(256, 16, false, Image.FORMAT_RGBA8)
	for r in P.size():
		for k in P[r].size(): var c = P[r][k]; im.set_pixel(k, r, Color(c[0] * .5, c[1] * .5, c[2] * .5, (c[3] if c.size() > 3 else 0.) / 255.))
	save(ImageTexture.create_from_image(im), "res://gen/tex/pal.res")
func lmpages():         # 실내 라이트맵: 회색 WebP 로 보관, 실행 때 R8 배열(층 2p = 등, 2p+1 = 창)
	var d := DataRes.new(); var L := []; var i := 0; var n := 0
	while FileAccess.file_exists("%s/export/int/lm_%02d.png" % [W, i]): var b := Image.load_from_file("%s/export/int/lm_%02d.png" % [W, i]).save_webp_to_buffer(false); L.append(b); n += b.size(); i += 1
	d.d = {pages = L}; save(d, "res://gen/tex/intlm.res"); print("lm pages ", i, " bytes ", n)
func inter():
	var M: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("%s/export/int/int.json" % W)); var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("%s/export/int/inter.json" % W)); var d := DataRes.new()
	for b in J.values(): for f in b.floors.values(): f.seg = PackedFloat32Array(f.seg)
	d.d = {mod = M, bld = J, dat = FileAccess.get_file_as_bytes("%s/export/int/inter.dat" % W).to_float32_array()}; save(d, "res://gen/inter.res")
func packs(n: String, F: Array, K: Array):       # 파일을 그대로 묶음
	var d := DataRes.new(); var m := {}
	for i in F.size(): m[K[i] if K.size() else F[i].get_basename()] = FileAccess.get_file_as_bytes("%s/export/%s/%s" % [W, n, F[i]])
	d.d = m; save(d, "res://gen/%s.res" % n); print(n, " ", m.size())
func nav():           # 걷기 데이터
	var o := "%s/export/nav/" % W; var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(o + "nav.json")); var f := FileAccess.get_file_as_bytes(o + "nav.bin"); var d := DataRes.new(); var A = J.arrays; J.erase("arrays")
	for k in A:
		var b := f.slice(int(A[k][0]), int(A[k][0]) + int(A[k][1])); J[k + "_"] = b if k == "fur" else b.to_int32_array() if k in ["ss", "si", "cs", "ci", "bi", "fs", "fi"] else b.to_float32_array()
	J.hw = FileAccess.get_file_as_bytes(o + "h.webp"); J.ex = FileAccess.get_file_as_bytes(o + "ex.raw"); d.d = J; save(d, "res://gen/nav.res")
func oplace():        # 야외 소품: {이름: [시작, 개수]}, 20 float 행, 상자
	var o := "%s/export/oprop/" % W; var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(o + "place.json")); var f := FileAccess.get_file_as_bytes(o + "place.dat").to_float32_array(); var b := PackedFloat32Array(); var x := {}
	for i in f.size() / 16: b.append_array(f.slice(i * 16, i * 16 + 12)); b.append_array([1., 1., 1., 1.]); b.append_array(f.slice(i * 16 + 12, i * 16 + 16))
	for n0 in J: var n: String = n0.trim_prefix("pk_"); x[n] = JSON.parse_string(FileAccess.get_file_as_string(o + n + ".txt"))
	var d := DataRes.new(); d.d = {idx = J, buf = b, box = x}; save(d, "res://gen/oplace.res"); print("oplace ", J.size(), " ", b.size() / 20)
func noise() -> Texture:
	var im := Image.load_from_file("%s/export/noise.png" % W); im.convert(Image.FORMAT_RG8); im.generate_mipmaps(); return ImageTexture.create_from_image(im)

const DataRes = preload("res://scripts/datares.gd")
func inst():          # 건물별 LOD0 인스턴스 버퍼 + 정보
	var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("%s/export/fac/bld.json" % W)); var B := FileAccess.get_file_as_bytes("%s/export/fac/inst.dat" % W); var K: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("%s/export/kit.json" % W)); var names := {}
	for k in K: names[int(K[k].id)] = k
	for b in J:
		var r := []
		for g in J[b].inst:
			var f := B.slice(int(g[1]), int(g[1]) + int(g[2]) * 64).to_float32_array(); var o := PackedFloat32Array()
			for q in int(g[2]): o.append_array(f.slice(q * 16, q * 16 + 12)); o.append_array([1., 1., 1., 1.]); o.append_array(f.slice(q * 16 + 12, q * 16 + 16))
			r.append([names[int(g[0])], o])
		J[b].inst = r
	var d := DataRes.new(); d.d = J; save(d, "res://gen/bld.res")

func raws(a):          # raw <묶음> <크기>: 밉맵까지 들어 있는 RGBA8 -> ASTC 4x4 배열
	var L: Array[Image] = []; var i := 0
	while FileAccess.file_exists("%s/export/tree/%s_%02d.raw" % [W, a[0], i]):
		var im := Image.create_from_data(int(a[1]), int(a[1]), true, Image.FORMAT_RGBA8, FileAccess.get_file_as_bytes("%s/export/tree/%s_%02d.raw" % [W, a[0], i])); astc(im, false); L.append(im); i += 1
	var t := TexPack.new(); t.images = L; save(t, "res://gen/tex/%s.res" % a[0]); print(a[0], " layers ", L.size())
func plants():
	var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("%s/export/tree/tree.json" % W)); var d := DataRes.new()
	d.d = {names = J.names, info = J.info, buf = FileAccess.get_file_as_bytes("%s/export/tree/plants.bin" % W).to_float32_array(), typ = FileAccess.get_file_as_bytes("%s/export/tree/plants.typ" % W)}
	if FileAccess.file_exists("%s/export/tree/far.bin" % W): d.d.far = FileAccess.get_file_as_bytes("%s/export/tree/far.bin" % W).to_float32_array(); d.d.farn = JSON.parse_string(FileAccess.get_file_as_string("%s/export/tree/far.json" % W))
	save(d, "res://gen/plants.res")
