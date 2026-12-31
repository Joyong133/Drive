extends Node
## Pooled 3D/2D sounds and layered music.
var p3: Array[AudioStreamPlayer3D] = []; var p2: Array[AudioStreamPlayer] = []; var i3 := 0; var i2 := 0; var lib := {}; var mus: Array[AudioStreamPlayer] = []; var layer: AudioStreamPlayer; var cur := ""; var mi := 0; var fight := 0.0; var fight_t := 0.0; var last := {}
const VOICE := {"drake": "dragon", "armor": "knight", "clock": "machine", "bug": "insect", "hiss": "ghost", "puppet": "human", "ghoul": "human", "chime": "star", "flutter": "bird", "plant": "small", "stag": "beast", "boss_deep": "ghost", "boss_bell": "golem", "boss_king": "boss", "boss_dragon": "dragon", "boss_wood": "boss", "boss_opera": "ghost", "boss_queen": "ghost", "boss_stone": "golem", "boss_hiss": "dragon", "boss_bird": "bird"}
func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	for b in ["Music", "Fx"]: AudioServer.add_bus(); AudioServer.set_bus_name(AudioServer.bus_count - 1, b); AudioServer.set_bus_send(AudioServer.bus_count - 1, "Master")
	for k in 22: var a := AudioStreamPlayer3D.new(); a.bus = "Fx"; a.unit_size = 5.0; a.max_distance = 60; a.attenuation_filter_db = -10; add_child(a); p3.append(a)
	for k in 8: var a := AudioStreamPlayer.new(); a.bus = "Fx"; add_child(a); p2.append(a)
	for k in 2: var a := AudioStreamPlayer.new(); a.bus = "Music"; add_child(a); mus.append(a)
	layer = AudioStreamPlayer.new(); layer.bus = "Music"; add_child(layer); volumes()
func volumes() -> void: AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Music"), linear_to_db(maxf(.0001, Save.opt("mus") * .62))); AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Fx"), linear_to_db(maxf(.0001, Save.opt("sfx"))))
func get_s(n: String) -> AudioStream:
	if not lib.has(n): var p := "res://assets/audio/%s.ogg" % n; lib[n] = load(p) if ResourceLoader.exists(p) else null
	return lib[n]
func at(n: String, pos: Vector3, vol := 0.0, pitch := 1.0, vary := .07) -> void:
	var s := get_s(n); var t := Time.get_ticks_msec()
	if s == null or t - int(last.get(n, -999)) < 35: return
	last[n] = t; var a := p3[i3]; i3 = (i3 + 1) % p3.size(); a.stream = s; a.volume_db = vol; a.pitch_scale = maxf(.1, pitch * randf_range(1.0 - vary, 1.0 + vary)); a.global_position = pos; a.play()
func ui(n: String, vol := 0.0, pitch := 1.0) -> void:
	var s := get_s(n)
	if s == null: return
	var a := p2[i2]; i2 = (i2 + 1) % p2.size(); a.stream = s; a.volume_db = vol; a.pitch_scale = pitch; a.play()
func pick(b: String, k: int, pos: Vector3, vol := 0.0, pitch := 1.0) -> void: at(b + str(randi_range(1, k)), pos, vol, pitch)
func voice(v: String, k: String, pos: Vector3, vol := 0.0, pitch := 1.0) -> void: at("v_%s_%s" % [VOICE.get(v, v), k], pos, vol, pitch, .1)
func music(n: String, fade := 1.6) -> void:
	if n == cur: return
	cur = n; var o := mus[mi]; mi = 1 - mi; var a := mus[mi]; var t := create_tween().set_parallel(); t.tween_property(o, "volume_db", -60.0, fade); t.tween_property(layer, "volume_db", -60.0, fade * .6); t.chain().tween_callback(o.stop); fight = 0.0
	if n == "": return
	var s := get_s("m_" + n)
	if s == null: return
	s.loop = true; a.stream = s; a.volume_db = -40.0; a.play(); create_tween().tween_property(a, "volume_db", 0.0, fade); var c := get_s("c_" + n)
	if c:
		c.loop = true; await get_tree().create_timer(fade * .6).timeout
		if cur == n: layer.stream = c; layer.volume_db = -60; layer.play(a.get_playback_position())
	else: layer.stop()
func set_fight(on: bool) -> void: fight_t = 1.0 if on else 0.0
func _process(dt: float) -> void:
	fight = move_toward(fight, fight_t, dt * (.9 if fight_t > fight else .35))
	if layer.playing and layer.stream: layer.volume_db = linear_to_db(maxf(.001, fight)) - 1.0
