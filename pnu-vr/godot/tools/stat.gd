extends SceneTree
# 자리마다 삼각형/드로우 분포: godot --headless --xr-mode off --path . --script res://tools/stat.gd
func tri(m) -> int:
	var n := 0
	for s in m.get_surface_count(): n += m.surface_get_array_index_len(s) / 3
	return n
func _initialize():
	var W = load("res://scripts/world.gd").new(); root.add_child(W); var tc := {}
	for p in [Vector3(440, 0, 215), Vector3(160, 0, 131 + 40), Vector3(171, 0, -200), Vector3(-84, 0, -60), Vector3(-278, 0, -175), Vector3(-410, 0, -150), Vector3(-231, 0, -380), Vector3(20, 0, 60), Vector3(306, 0, 60)]:
		W.trees.update(p, true); W.props.update(p, true); var a := {}
		for par in [W.trees, W.props]:
			for q in par.get_children():
				if q is MultiMeshInstance3D and q.visible and q.multimesh.mesh and q.multimesh.instance_count:
					var m = q.multimesh.mesh; var id: int = m.get_instance_id()
					if not tc.has(id): tc[id] = tri(m)
					var nm := ("imp" if q.material_override == W.trees.mt.i else "bark" if q.material_override == W.trees.mt.b else "leaf") if par == W.trees else "prop"
					if nm in ["leaf", "bark"]:
						for key in W.trees.sets: if q in W.trees.sets[key]: nm += str(key & 1) + ("s" if W.trees.small[key >> 1] else "")
					var v = a.get(nm, [0, 0, 0]); v[0] += 1; v[1] += q.multimesh.instance_count; v[2] += tc[id] * q.multimesh.instance_count; a[nm] = v
		print(p, " ", a)
	quit()
