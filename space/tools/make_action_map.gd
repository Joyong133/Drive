extends SceneTree
## 기본 OpenXR 액션맵을 저장하되, 맨손 핀치를 trigger로 다시 묶는다.
func _init() -> void:
	var m := OpenXRActionMap.new(); m.create_default_action_sets(); var trig: OpenXRAction = null
	for a in m.action_sets[0].actions: if a.resource_name == "trigger": trig = a
	for p in m.interaction_profiles:
		if p.interaction_profile_path == "/interaction_profiles/ext/hand_interaction_ext":
			for b in p.bindings: if (b.binding_path as String).ends_with("pinch_ext/value"): b.action = trig
	print("saved ", ResourceSaver.save(m, "res://openxr_action_map.tres")); quit()
