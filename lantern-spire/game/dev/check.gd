extends SceneTree
# prints the parse errors of every script: godot --headless --path . -s dev/check.gd
func _init() -> void:
	for f in DirAccess.get_files_at("res://scripts"): if f.ends_with(".gd"): print("== ", f); load("res://scripts/" + f)
	quit()
