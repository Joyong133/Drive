extends Node3D
## 소리: 바깥/안 배경음, 발소리, 문·승강기(자리에서 들림)
var S := {}; var ao: AudioStreamPlayer; var ai: AudioStreamPlayer; var pool := []; var i3 := 0; var st: AudioStreamPlayer; var ln := -1; var vol := 1.
func setup():
	var d: Dictionary = load("res://gen/sfx.res").d
	for n in d: var a := AudioStreamOggVorbis.load_from_buffer(d[n]); a.loop = n.begins_with("amb"); S[n] = a
	ao = one("amb_out"); ai = one("amb_in"); st = AudioStreamPlayer.new(); add_child(st)
	for i in 8: var p := AudioStreamPlayer3D.new(); p.unit_size = 3.; p.max_distance = 40.; p.attenuation_filter_cutoff_hz = 20500.; add_child(p); pool.append(p)
func one(n: String) -> AudioStreamPlayer: var p := AudioStreamPlayer.new(); p.stream = S[n]; p.volume_db = -60.; add_child(p); p.play(); return p
func mix(ins: float, dt: float):                  # ins 0 바깥 .. 1 안
	var f := func(p, g): p.volume_db = move_toward(p.volume_db, linear_to_db(maxf(g * vol, .0008)), dt * 50.)
	f.call(ao, (1. - ins) * .85 + ins * .035); f.call(ai, ins * .5)
func at(n: String, p: Vector3, db := 0.):
	if vol <= 0.: return
	var q: AudioStreamPlayer3D = pool[i3]; i3 = (i3 + 1) % pool.size(); q.stream = S[n]; q.position = p; q.volume_db = db + linear_to_db(vol); q.pitch_scale = randf_range(.96, 1.04); q.play()
func step(kind: String, db := -13.):
	if vol <= 0.: return
	var k := randi() % 5; if k == ln: k = (k + 1) % 5
	ln = k; st.stream = S["step_%s%d" % [kind, k]]; st.volume_db = db + randf_range(-2., 0.) + linear_to_db(vol); st.pitch_scale = randf_range(.92, 1.08); st.play()
func flat(n: String, db := -8.):
	if vol <= 0.: return
	var q: AudioStreamPlayer3D = pool[i3]; i3 = (i3 + 1) % pool.size(); q.stream = S[n]; q.position = get_viewport().get_camera_3d().global_position + Vector3(0, -.3, 0); q.volume_db = db + linear_to_db(vol); q.pitch_scale = 1.; q.play()
