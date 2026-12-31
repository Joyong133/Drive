extends SceneTree
## 바이너리 메시 -> assets/mesh/<이름>.res. 인자: 파일
func _init() -> void:
	var f := FileAccess.open(OS.get_cmdline_user_args()[0], FileAccess.READ); var np := f.get_32(); var tot := 0
	for q in np:
		var nm := f.get_buffer(f.get_32()).get_string_from_utf8(); var n := f.get_32(); var ni := f.get_32(); var rd := func(k: int) -> PackedFloat32Array: return f.get_buffer(n * k * 4).to_float32_array()
		var v: PackedFloat32Array = rd.call(3); var no: PackedFloat32Array = rd.call(3); var c: PackedFloat32Array = rd.call(4); var u: PackedFloat32Array = rd.call(2); var w: PackedFloat32Array = rd.call(2); var c0 := f.get_buffer(n * 4); var ix := f.get_buffer(ni * 4).to_int32_array()
		var V := PackedVector3Array(); var N := PackedVector3Array(); var C := PackedColorArray(); var U1 := PackedVector2Array(); var U2 := PackedVector2Array()
		var cf := PackedFloat32Array(); cf.resize(n * 4) # 호환 렌더러는 RGBA8 커스텀 채널을 한 성분만 읽는다
		for i in n * 4: cf[i] = c0[i] / 255.0
		for i in n: V.append(Vector3(v[i * 3], v[i * 3 + 1], v[i * 3 + 2])); N.append(Vector3(no[i * 3], no[i * 3 + 1], no[i * 3 + 2])); C.append(Color(c[i * 4], c[i * 4 + 1], c[i * 4 + 2], c[i * 4 + 3])); U1.append(Vector2(u[i * 2], u[i * 2 + 1])); U2.append(Vector2(w[i * 2], w[i * 2 + 1]))
		var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = V; a[Mesh.ARRAY_NORMAL] = N; a[Mesh.ARRAY_COLOR] = C; a[Mesh.ARRAY_TEX_UV] = U1; a[Mesh.ARRAY_TEX_UV2] = U2; a[Mesh.ARRAY_CUSTOM0] = cf; a[Mesh.ARRAY_INDEX] = ix
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT); ResourceSaver.save(m, "res://assets/mesh/%s.res" % nm, ResourceSaver.FLAG_COMPRESS); tot += ni / 3; print(nm, " v ", n, " t ", ni / 3)
	print("total tris ", tot); quit()
