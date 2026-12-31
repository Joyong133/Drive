extends Node
func _ready():
	for f in DirAccess.get_files_at("res://src"): if f.ends_with(".gd"): var s = load("res://src/" + f); if s == null or not s.can_instantiate(): print("BAD ", f)
	print("chk done"); get_tree().quit()
