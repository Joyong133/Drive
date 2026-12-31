extends Node
## 사운드 매니저: 원샷 풀 + 루프 레이어 + 음악 크로스페이드
var _pool: Array[AudioStreamPlayer] = []
var _i := 0
var _loops := {}
var _cache := {}
var _music: AudioStreamPlayer
var track := -1
var music_on := true

func _ready() -> void:
	for i in 10:
		var p := AudioStreamPlayer.new(); add_child(p); _pool.append(p)
	_music = AudioStreamPlayer.new(); add_child(_music); _music.volume_db = -60

func stream(n: String, loop := false) -> AudioStream:
	if not _cache.has(n):
		var s: AudioStreamOggVorbis = load("res://assets/audio/%s.ogg" % n); s.loop = loop; _cache[n] = s
	return _cache[n]

func play(n: String, vol := 0.0, pitch := 1.0) -> void:
	var p := _pool[_i]; _i = (_i + 1) % _pool.size(); p.stream = stream(n); p.volume_db = vol + linear_to_db(maxf(G.opt("sfx"), 0.001)); p.pitch_scale = pitch; p.play()

func loop(n: String, vol: float, pitch := 1.0) -> void:
	## vol 0..1, 매 프레임 호출해도 된다
	if not _loops.has(n):
		if vol < 0.01: return
		var p := AudioStreamPlayer.new(); add_child(p); p.stream = stream(n, true); p.volume_db = -60; p.play(); _loops[n] = [p, 0.0]
	var l: Array = _loops[n]; l[1] = U.damp(l[1], vol, 5.0, get_process_delta_time()); var q: AudioStreamPlayer = l[0]
	q.volume_db = linear_to_db(maxf(l[1] * G.opt("sfx"), 0.0005)); q.pitch_scale = clampf(pitch, 0.3, 3.0)
	if l[1] < 0.005 and q.playing: q.stop()
	elif l[1] >= 0.005 and not q.playing: q.play()

func music(i: int) -> void:
	if i == track: return
	track = i
	var t := create_tween(); t.tween_property(_music, "volume_db", -60.0, 1.5)
	t.tween_callback(func(): _music.stream = stream("music_%d" % (i % 4), true); _music.play())
	t.tween_property(_music, "volume_db", _mvol(), 3.0)

func _mvol() -> float: return linear_to_db(maxf(G.opt("music") * (0.45 if music_on else 0.0), 0.0005))
func refresh() -> void: _music.volume_db = _mvol()
