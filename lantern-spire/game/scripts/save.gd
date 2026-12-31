extends Node
const PATH := "user://save.json"
var d := {}
const DEF := {"cleared": 0, "lv": 1, "xp": 0, "ash": 0, "sword": 1, "swords": {"1": 0}, "charms": [], "worn": [], "arts": {}, "stars": {}, "talked": -1, "kills": 0, "deaths": 0, "time": 0.0, "hints": {}, "ended": false,
	"set": {"turn": 0, "vig": true, "left": false, "hand_dir": false, "diff": 1, "mus": .7, "sfx": .9, "hap": true, "height": 0.0, "tilt": 25.0, "gfx": 1}}
func _ready() -> void: load_it()
func load_it() -> void:
	d = DEF.duplicate(true)
	for p in [PATH, PATH + ".bak"]:   # a half-written save falls back to the previous one
		if FileAccess.file_exists(p):
			var j = JSON.parse_string(FileAccess.get_file_as_string(p))
			if j is Dictionary and j.has("cleared"):
				var s: Dictionary = d["set"]; s.merge(j.get("set", {}), true); d.merge(j, true); d["set"] = s; return
func write() -> void:
	if OS.has_environment("LS_NOSAVE"): return
	if FileAccess.file_exists(PATH): DirAccess.copy_absolute(ProjectSettings.globalize_path(PATH), ProjectSettings.globalize_path(PATH + ".bak"))
	var f := FileAccess.open(PATH, FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(d)); f.close()
func wipe() -> void: var s: Dictionary = d["set"]; d = DEF.duplicate(true); d["set"] = s; write()
func opt(k: String): return d["set"][k]
func has_charm(id: String) -> bool: return id in d.worn
func sword_up() -> int: return int(d.swords.get(str(int(d.sword)), 0))
