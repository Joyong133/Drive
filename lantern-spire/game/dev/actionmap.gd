extends SceneTree
# writes the OpenXR action map: godot --headless --path . -s dev/actionmap.gd
func _init() -> void:
	var m := OpenXRActionMap.new(); m.create_default_action_sets(); var act := {}
	for a in m.get_action_set(0).get_actions(): act[a.resource_name] = a
	for i in m.get_interaction_profile_count():   # palm poses are unused, and a runtime without that extension rejects the whole profile over them
		var p := m.get_interaction_profile(i); p.bindings = p.bindings.filter(func(b): return not ("grip_surface" in b.binding_path or "palm" in b.binding_path))
	var s := OpenXRInteractionProfile.new(); s.interaction_profile_path = "/interaction_profiles/khr/simple_controller"; var bs := []
	for h in ["left", "right"]: for q in [["default_pose", "aim/pose"], ["aim_pose", "aim/pose"], ["grip_pose", "grip/pose"], ["trigger_click", "select/click"], ["menu_button", "menu/click"]]: var b := OpenXRIPBinding.new(); b.action = act[q[0]]; b.binding_path = "/user/hand/%s/input/%s" % [h, q[1]]; bs.append(b)
	for h in ["left", "right"]: var b := OpenXRIPBinding.new(); b.action = act["haptic"]; b.binding_path = "/user/hand/%s/output/haptic" % h; bs.append(b)
	s.bindings = bs; m.add_interaction_profile(s); print("profiles ", m.get_interaction_profile_count(), " save ", ResourceSaver.save(m, "res://openxr_action_map.tres")); quit()
