extends SceneTree
func _init() -> void:
	for f in DirAccess.get_files_at("res://assets/monsters"):
		if not f.ends_with(".glb"): continue
		var s: Node = load("res://assets/monsters/" + f).instantiate(); var ap: AnimationPlayer = s.find_children("*", "AnimationPlayer", true, false)[0]; var sk: Skeleton3D = s.find_children("*", "Skeleton3D", true, false)[0]; var tri := 0; var o := []
		for m in s.find_children("*", "MeshInstance3D", true, false): for k in m.mesh.get_surface_count(): tri += m.mesh.surface_get_array_index_len(k) / 3
		for c in ap.get_animation_list(): o.append("%s %.2f" % [c, ap.get_animation(c).length])
		print(f.get_basename(), " tris ", tri, " bones ", sk.get_bone_count(), " ", ", ".join(o)); s.free()
	quit()
