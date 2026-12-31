extends Node
## who costs what: add "prims" to the arguments
var t := 0.0
func _process(dt: float) -> void:
	if Game.stage == null or Game.player.frozen: return
	t += dt
	if t < 1.0: return
	var cam := get_viewport().get_camera_3d(); var fr := cam.get_frustum(); var by := {}
	for g: GeometryInstance3D in get_tree().root.find_children("*", "GeometryInstance3D", true, false):
		if not g.is_visible_in_tree(): continue
		var ab := g.global_transform * g.get_aabb(); var out := false
		for p: Plane in fr:
			if p.distance_to(ab.get_support(-p.normal)) > 0: out = true
		var d := ab.get_center().distance_to(cam.global_position)
		if g.visibility_range_end > 0 and d > g.visibility_range_end + g.visibility_range_end_margin: out = true
		if out: continue
		var m: Mesh = null; var n := 1
		if g is MeshInstance3D: m = g.mesh
		elif g is MultiMeshInstance3D: m = g.multimesh.mesh; n = g.multimesh.visible_instance_count if g.multimesh.visible_instance_count >= 0 else g.multimesh.instance_count
		if m == null or m is ImmediateMesh: continue
		var tr := 0
		for s in m.get_surface_count():
			var a := m.surface_get_arrays(s); tr += (a[Mesh.ARRAY_INDEX].size() if a[Mesh.ARRAY_INDEX] != null and a[Mesh.ARRAY_INDEX].size() else a[Mesh.ARRAY_VERTEX].size()) / 3
		var k := ("MM " if g is MultiMeshInstance3D else "") + (m.resource_path.get_file() if m.resource_path else g.name.validate_node_name().rstrip("0123456789@")) + " " + str(tr); var q: Array = by.get(k, [0, 0]); by[k] = [q[0] + tr * n, q[1] + n]
	var ks := by.keys(); ks.sort_custom(func(a, b): return by[a][0] > by[b][0])
	for k in ks.slice(0, 14): print("prims ", k, " x", by[k][1], " = ", by[k][0])
	print("prims total ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)); get_tree().quit()
