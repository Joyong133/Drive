extends Node3D
## 시작: XR 켜기 -> 불러오기 화면 -> 월드 조립(짧은 단계로) -> 셰이더 예열 -> 정문에서 시작
## 나머지 스크립트는 실행 중에 읽는다: 하나가 잘못돼도 불러오기 화면은 뜨고, 멈춘 이유가 그 화면에 보인다.
class Log extends Logger:                          # 엔진이 내는 오류 글을 모아 둔다
	var L := []; var mx := Mutex.new()
	func _log_error(_fn: String, file: String, line: int, code: String, why: String, _e: bool, type: int, _b: Array[ScriptBacktrace]) -> void:
		if type == 1: return                       # 경고는 뺀다
		mx.lock()
		if L.size() < 60: L.append("%s (%s:%d)" % [why if why else code, file.get_file(), line])
		mx.unlock()
var R := {}; var log := Log.new(); var note: Label3D; var last := 0; var step := ""; var ver: String = ProjectSettings.get_setting("application/config/version")
var W; var w; var S; var sfx; var P; var xr; var live := false; var ready_done := false; var o0: XROrigin3D; var c0: XRCamera3D; var L: Node3D; var bar: MeshInstance3D; var env0: WorldEnvironment; var msg: Label3D; var ql := 1.; var lv := 0; var rs := 1.; var n := 0; var slow := 0; var hold := 6.; var back := 40.; signal booted
func _ready():
	OS.add_logger(log)
	xr = XRServer.find_interface("OpenXR"); live = xr != null and xr.is_initialized(); Engine.physics_ticks_per_second = 10; loading()
	if live: get_viewport().use_xr = true; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); xr.session_begun.connect(begun)
	await get_tree().process_frame; await get_tree().process_frame; boot()
func begun():
	var r: Array = xr.get_available_display_refresh_rates()
	if r.has(72.0): xr.display_refresh_rate = 72.0
	xr.set_cpu_level(OpenXRInterface.PERF_SETTINGS_LEVEL_SUSTAINED_HIGH); xr.set_gpu_level(OpenXRInterface.PERF_SETTINGS_LEVEL_SUSTAINED_HIGH)
func loading():
	o0 = XROrigin3D.new(); c0 = XRCamera3D.new(); add_child(o0); o0.add_child(c0); c0.position.y = 1.6; env0 = WorldEnvironment.new(); var e := Environment.new(); e.background_mode = Environment.BG_COLOR; e.background_color = Color(.012, .022, .05); env0.environment = e; add_child(env0); L = Node3D.new(); add_child(L); L.position = Vector3(0, 1.6, -2.4)
	var f := FontFile.new(); f.data = load("res://gen/ui.res").d.fb; var y := .22
	for s in [["부산대학교", 110, Color.WHITE], ["VR 캠퍼스", 64, Color(.62, .78, 1.)], ["캠퍼스를 짓고 있어요", 34, Color(.6, .66, .76)]]: var l := Label3D.new(); l.font = f; l.text = s[0]; l.font_size = s[1]; l.pixel_size = .0022; l.outline_size = 0; l.modulate = s[2]; l.position.y = y; L.add_child(l); msg = l; y -= .001 * s[1] * 1.5 + .06
	for i in 2: var q := MeshInstance3D.new(); var m := QuadMesh.new(); m.size = Vector2(1.1, .018); q.mesh = m; var s := StandardMaterial3D.new(); s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; s.albedo_color = [Color(.12, .16, .25), Color(.25, .6, 1.)][i]; q.material_override = s; q.position = Vector3(0, -.36, .002 * i); L.add_child(q); bar = q
	bar.scale.x = .001; bar.position.x = -.55; note = Label3D.new(); note.font = f; note.font_size = 22; note.pixel_size = .0018; note.outline_size = 0; note.modulate = Color(.36, .42, .52); note.position.y = -.42; note.vertical_alignment = VERTICAL_ALIGNMENT_TOP; note.width = 900.; note.autowrap_mode = TextServer.AUTOWRAP_ARBITRARY; note.text = ver; L.add_child(note); last = Time.get_ticks_msec()
func fail(why: String):                            # 더 못 나갈 때: 이유를 화면에 보여 준다
	if not is_instance_valid(L): return
	msg.text = "불러오다가 멈췄어요. 이 화면을 찍어서 보내 주세요"; msg.modulate = Color(1., .72, .35); var E: Array = log.L.slice(0, 6); note.modulate = Color(.8, .84, .9); note.text = "%s · %s\n%s" % [ver, why, "\n".join(E) if E.size() else "기록된 오류 없음"]
func boot():
	var t0 := Time.get_ticks_msec()
	for n1 in ["world", "walk", "stream", "sfx", "player"]:
		step = "scripts/" + n1; var s1 = load("res://scripts/%s.gd" % n1)
		if s1 == null or not s1.can_instantiate(): fail(step); return
		R[n1] = s1
	step = "stages"; W = R.world.new(true); W.visible = false; add_child(W); var G: Array[Callable] = W.stages(); var i := 0; var t := Time.get_ticks_msec(); var worst := 0
	while i < G.size():
		var a := Time.get_ticks_msec(); step = "%d/%d" % [i + 1, G.size()]; G[i].call(); i += 1; worst = maxi(worst, Time.get_ticks_msec() - a)
		if Time.get_ticks_msec() - t > 30: step = "%d/%d" % [i + 1, G.size()]; prog(float(i) / G.size() * .4); await get_tree().process_frame; t = Time.get_ticks_msec()
	step = "walk"; w = R.walk.new(); w.setup(W.inner); prog(.4); await get_tree().process_frame; step = "stream"; S = R.stream.new(); add_child(S); S.setup(W, w); step = "sfx"; sfx = R.sfx.new(); add_child(sfx); sfx.setup(); S.sfx = sfx; await get_tree().process_frame
	step = "player"; P = R.player.new(); add_child(P); P.xr = live; P.setup(W, w, S, sfx); sfx.vol = P.opt.vol; o0.current = true; c0.current = true; step = "warm"; prog(.42); await warm(); step = "start"; prog(.97, "거의 다 됐어요")
	var s: Array = w.N.spots.gate; var q := Vector2(s[0], s[1]); w.place(q, w.ground(q, 27.)); S.settle(Vector3(q.x, w.foot + 1.6, -q.y)); prog(1.); await get_tree().process_frame
	P.rig.current = true; P.cam.current = true; P.cam.position = c0.position; P.cam.basis = c0.basis; P.veil.set_shader_parameter("fade", 1.); P.put(q, w.foot, s[2]); env0.queue_free(); L.queue_free(); o0.queue_free(); W.visible = true; await get_tree().process_frame; await get_tree().process_frame; ready_done = true; P.fade(0., .8); print("boot ", Time.get_ticks_msec() - t0, " ms, stages ", G.size(), ", longest ", worst, " ms"); booted.emit()
func prog(v: float, s := ""):
	bar.scale.x = maxf(v, .001); bar.position.x = -.55 * (1. - v); last = Time.get_ticks_msec(); note.text = "%s · %s" % [ver, step]
	if s: msg.text = s
func warm():                                      # 셰이더를 미리 한 번씩 그려 둔다(걷다가 멈칫하지 않게)
	var A := []; A.resize(Mesh.ARRAY_MAX); A[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3.ZERO, Vector3(.002, 0, 0), Vector3(0, .002, 0)]); A[Mesh.ARRAY_NORMAL] = PackedVector3Array([Vector3.BACK, Vector3.BACK, Vector3.BACK]); A[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2.ZERO, Vector2.ONE, Vector2.ONE]); A[Mesh.ARRAY_TEX_UV2] = A[Mesh.ARRAY_TEX_UV]; A[Mesh.ARRAY_COLOR] = PackedColorArray([Color.WHITE, Color.WHITE, Color.WHITE]); A[Mesh.ARRAY_CUSTOM0] = PackedFloat32Array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]); A[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 1]); var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A, [], {}, Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	# [재질, 1 = 메시 / 2 = 묶음(MultiMesh) / 3 = 둘 다]: 실제로 쓰는 짝만 만든다. 처음 실행 때 하나에 수백 ms 가 걸리고, 다음부터는 저장된 것을 쓴다
	var I: Dictionary = W.inner.mt; var M: Array = [[W.ground_mat, 1], [W.m0, 2], [W.m1, 1], [W.ms, 1], [W.props.mo, 2], [W.props.mn, 2], [W.props.mp, 2], [W.park_mat, 1], [W.trees.mt.l, 2], [W.trees.mt.b, 2], [W.trees.mt.i, 2], [I.inner, 2], [I.front, 2], [I.panel, 2], [I.corr, 1], [I.prop, 2], [I.leaf, 2], [I.pane, 2], [I.dark, 3]]; var N := []; var c := 0; var seen := "user://warm_" + ver; var hint := "그래픽을 준비하고 있어요  %d / %d" if FileAccess.file_exists(seen) else "처음 한 번만 오래 걸려요. 그래픽 준비  %d / %d"
	for m1 in W.fm: M.append([m1, 1])
	if W.props.marks.size(): M.append([W.props.marks[0].material_override, 1])
	for i in M.size():
		for k in 2:
			if not (int(M[i][1]) & (1 << k)): continue
			var g: GeometryInstance3D; c += 1
			if k: var u := MultiMesh.new(); u.transform_format = MultiMesh.TRANSFORM_3D; u.use_colors = true; u.use_custom_data = true; u.mesh = m; u.instance_count = 1; u.set_instance_transform(0, Transform3D.IDENTITY); u.set_instance_color(0, Color.WHITE); u.set_instance_custom_data(0, Color(0, 0, 0, 0)); g = MultiMeshInstance3D.new(); g.multimesh = u
			else: g = MeshInstance3D.new(); g.mesh = m
			g.material_override = M[i][0]; g.custom_aabb = AABB(Vector3(-1, -1, -1), Vector3(2, 2, 2)); L.add_child(g); g.position = Vector3(-.5 + i * .04, -.42 - k * .01, .01); N.append(g)
		step = "warm %d" % (i + 1); prog(.42 + .55 * float(i + 1) / M.size(), hint % [i + 1, M.size()]); await get_tree().process_frame
	for i in 3: await get_tree().process_frame
	for g in N: g.queue_free()
	FileAccess.open(seen, FileAccess.WRITE)
func _process(dt: float):
	if not ready_done:
		if last and Time.get_ticks_msec() - last > 45000: last = 0; fail(step)       # 45 초 동안 한 발짝도 못 나갔다
		if live and c0 and is_instance_valid(L): var f := -c0.global_basis.z; f.y = 0.; f = f.normalized() if f.length() > .3 else Vector3.FORWARD; var to := c0.global_position + f * 2.4; L.position = L.position.lerp(to, 1. - exp(-dt * 3.)); L.look_at(L.position * 2. - Vector3(c0.global_position.x, L.position.y, c0.global_position.z))
		return
	dt = minf(dt, .06); P.tick(dt); S.look = P.fwd2(); S.tick(P.cam.global_position, dt); sfx.mix(1. if w.mode != w.OUT else .8 if w.low else 0., dt); quality(dt)
const LV := [[1., 1.], [.85, 1.], [.7, .9], [.55, .8], [.45, .7]]       # [보이는 거리, 화면 해상도 배율]
func quality(dt: float):                          # 자동: 프레임이 자꾸 밀리면 한 단계씩 낮추고, 오래 괜찮으면 되돌린다. 높음: 해상도를 더 올린다
	var r := 1.2 if P.opt.q == 1 else .8; ql = 1. if P.opt.q == 1 else .55
	if P.opt.q == 0:
		if live and not P.busy:
			n += 1; hold -= dt
			if dt > .0205: slow += 1
			if n >= 144:
				if slow > 20 and lv < LV.size() - 1 and hold <= 0.: lv += 1; hold = 4.; back = minf(back * 1.6, 600.)      # 되돌렸다가 또 밀리면 점점 더 오래 기다린다
				elif slow < 2 and lv > 0 and hold < -back: lv -= 1; hold = 4.
				n = 0; slow = 0
		ql = LV[lv][0]; r = LV[lv][1]
	if live and absf(r - rs) > .01: rs = r; xr.render_target_size_multiplier = r
	S.q = ql
func _notification(what):
	if what == NOTIFICATION_APPLICATION_PAUSED and sfx: AudioServer.set_bus_mute(0, true)
	elif what == NOTIFICATION_APPLICATION_RESUMED: AudioServer.set_bus_mute(0, false)
