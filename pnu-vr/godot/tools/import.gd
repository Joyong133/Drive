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
		"pal": pal()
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
		var L: Array[Image] = []; var i := 0
		while FileAccess.file_exists("%s/tex/%s_%02d_%s.png" % [W, a[0], i, k]): L.append(cached("%s/tex/%s_%02d_%s.png" % [W, a[0], i, k], true, int(a[1 if k == "a" else 2]))); i += 1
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
	if sf.is_empty(): m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A, [], {}, fl | Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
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

func pal():
	var P: Array = JSON.parse_string(FileAccess.get_file_as_string("%s/export/pal.json" % W)); var im := Image.create(256, 1, false, Image.FORMAT_RGB8)
	for k in 256:
		var c = P[k] if k < P.size() else [1, 1, 1]; im.set_pixel(k, 0, Color(c[0] * .5, c[1] * .5, c[2] * .5))
	save(ImageTexture.create_from_image(im), "res://gen/tex/pal.res")
func noise() -> Texture:
	var im := Image.load_from_file("%s/export/noise.png" % W); im.convert(Image.FORMAT_RG8); im.generate_mipmaps(); return ImageTexture.create_from_image(im)
