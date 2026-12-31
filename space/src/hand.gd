class_name Hand
extends Node3D
## 컨트롤러와 맨손을 같은 인터페이스로 다룬다
var left := false
var aim: XRController3D
var grip_node: XRController3D
var trigger := 0.0
var grip := 0.0
var stick := Vector2.ZERO
var ax := false
var by := false
var click := false
var menu := false
var _p := {}
var bare := false                    # 맨손 추적 중
var tip := Vector3.ZERO              # 검지 끝 (월드)
var palm := Transform3D.IDENTITY     # 손바닥 (월드)
var held = null
var grab_id := ""
var g0 := Transform3D.IDENTITY
var g_val := 0.0
var beam: MeshInstance3D
var dot: MeshInstance3D
var las: MeshInstance3D              # 메뉴가 떠 있을 때 손에서 나가는 굵은 레이저
var _lm: StandardMaterial3D
var glove: MeshInstance3D
var over_ui := false
var vel := Vector3.ZERO
var _lp := Vector3.ZERO
var sim := {}                        # 개발용 입력 주입
var _pinch0 := Vector3.ZERO
var _pinching := false
var tool_mesh: Node3D
const GRIP_TILT := .61 # 막대를 비스듬히 쥔 각도

func setup(l: bool, origin: Node3D) -> void:
	left = l; var t := "left_hand" if l else "right_hand"; aim = XRController3D.new(); aim.tracker = t; aim.pose = "aim_pose"; origin.add_child(aim); grip_node = XRController3D.new(); grip_node.tracker = t; grip_node.pose = "grip_pose"; origin.add_child(grip_node)
	mat = U.shader_mat("res://shaders/gear.gdshader"); mat.set_shader_parameter("hull", U.tex_arr("res://assets/tex/hull.webp")); mat.set_shader_parameter("skin", true); mat.set_shader_parameter("side", -1.0 if l else 1.0)
	rest = PackedVector3Array(REST); if l: for i in 26: rest[i].x *= -1
	glove = U.inst(origin, load("res://assets/mesh/glove_%s.res" % ("l" if l else "r")), mat); glove.custom_aabb = AABB(Vector3.ONE * -3, Vector3.ONE * 6); glove.visible = false
	var b := MB.new(); b.cur = 1; b.cone(Vector3.ZERO, Vector3(0, 0, -1), .0016, .0006, 5, Color(.5, .85, 1), false, Color(.2, .4, .6)); var bmt := StandardMaterial3D.new(); bmt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; bmt.vertex_color_use_as_albedo = true; bmt.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; bmt.render_priority = 30; beam = U.inst(aim, b.build(), bmt); beam.visible = false
	var sp := SphereMesh.new(); sp.radius = .006; sp.height = .012; sp.radial_segments = 10; sp.rings = 5; var dm := StandardMaterial3D.new(); dm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; dm.albedo_color = Color(.6, .95, 1); dm.render_priority = 31; dm.no_depth_test = true; dm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; dot = U.inst(self, sp, dm); dot.top_level = true; dot.visible = false
	var lb := MB.new(); lb.cur = 1; lb.cone(Vector3.ZERO, Vector3(0, 0, -1), .0028, .0028, 6, Color.WHITE, false, Color.WHITE); _lm = StandardMaterial3D.new(); _lm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; _lm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; _lm.no_depth_test = true; _lm.render_priority = 32; las = U.inst(aim, lb.build(), _lm); las.visible = false; las.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if not l:
		gear = mat.duplicate(); gear.set_shader_parameter("skin", false); tool_mesh = Node3D.new(); aim.add_child(tool_mesh); U.inst(tool_mesh, load("res://assets/mesh/tool.res"), gear); tool_mesh.visible = false

# ---------- 장갑 스키닝 ----------
const REST := [Vector3.ZERO, Vector3(0, 0, .065), Vector3(-.020, -.012, .045), Vector3(-.043, -.024, .013), Vector3(-.060, -.032, -.017), Vector3(-.071, -.038, -.044), Vector3(-.018, 0, .035), Vector3(-.026, .002, -.030), Vector3(-.029, 0, -.068), Vector3(-.030, -.002, -.092), Vector3(-.031, -.004, -.114), Vector3(-.003, .002, .033), Vector3(-.003, .005, -.034), Vector3(-.003, .003, -.078), Vector3(-.003, .001, -.105), Vector3(-.003, -.001, -.128), Vector3(.010, 0, .034), Vector3(.018, .002, -.028), Vector3(.021, 0, -.069), Vector3(.022, -.002, -.095), Vector3(.023, -.004, -.117), Vector3(.022, -.003, .036), Vector3(.037, -.003, -.020), Vector3(.043, -.005, -.051), Vector3(.046, -.007, -.070), Vector3(.048, -.009, -.089)]
const CH := [[2, 3, 4, 5], [7, 8, 9, 10], [12, 13, 14, 15], [17, 18, 19, 20], [22, 23, 24, 25]]
var rest: PackedVector3Array
var mat: ShaderMaterial
var gear: ShaderMaterial
var _curl := [0.0, 0.0, 0.0]

func light(inn: float) -> void: ## 1 = 실내, 0 = 바깥
	mat.set_shader_parameter("inn", inn); if gear: gear.set_shader_parameter("inn", inn)

static func _pf(j: PackedVector3Array) -> Array: # 손바닥 기저, 중심, 크기
	var z := (j[1] - (j[7] + j[22]) * .5).normalized(); var x := j[22] - j[7]; x = (x - z * x.dot(z)).normalized(); return [Basis(x, z.cross(x), z), (j[1] + j[7] + j[12] + j[17] + j[22]) / 5.0, j[1].distance_to(j[12]) + j[22].distance_to(j[7])]

func _skin(j: PackedVector3Array) -> void: # 관절 위치만으로 뼈 행렬을 만든다 (런타임별 축 차이에 영향 없음)
	var c := _pf(j); var r := _pf(rest); var Rp: Basis = c[0] * (r[0] as Basis).transposed(); var s := clampf(c[2] / r[2], .5, 1.8); var o := PackedVector4Array(); o.resize(48); _row(o, 0, Rp.scaled_local(Vector3.ONE * s), c[1], r[1])
	for f in 5:
		var R := Rp
		for k in 3:
			var a: int = CH[f][k]; var b: int = CH[f][k + 1]; var d0 := rest[b] - rest[a]; var l0 := d0.length(); d0 /= l0; var d := j[b] - j[a]; var l := d.length(); if l < .002: d = R * d0; l = l0 * s
			else: d /= l
			var q := (R * d0).normalized(); if q.dot(d) > -.999: R = Basis(Quaternion(q, d)) * R
			var e := l / (l0 * s) - 1.0; var S := Basis(Vector3(1 + e * d0.x * d0.x, e * d0.x * d0.y, e * d0.x * d0.z), Vector3(e * d0.x * d0.y, 1 + e * d0.y * d0.y, e * d0.y * d0.z), Vector3(e * d0.x * d0.z, e * d0.y * d0.z, 1 + e * d0.z * d0.z)); _row(o, 1 + f * 3 + k, (R * S).scaled_local(Vector3.ONE * s), j[a], rest[a])
	mat.set_shader_parameter("b", o)

static func _row(o: PackedVector4Array, i: int, M: Basis, to: Vector3, from: Vector3) -> void:
	var t := to - M * from; o[i * 3] = Vector4(M.x.x, M.y.x, M.z.x, t.x); o[i * 3 + 1] = Vector4(M.x.y, M.y.y, M.z.y, t.y); o[i * 3 + 2] = Vector4(M.x.z, M.y.z, M.z.z, t.z)

func _pose(T: Transform3D) -> PackedVector3Array: # 컨트롤러를 쥔 손: 트리거/그립에 따라 손가락이 굽는다
	var point := grip > .5 and trigger < .08; var ti := .02 if point else lerpf(.30, .78, trigger); var tg := lerpf(.50, 1.0, grip); _curl[0] = lerpf(_curl[0], ti, .35); _curl[1] = lerpf(_curl[1], tg, .35); _curl[2] = lerpf(_curl[2], .75 if ax or by or stick.length() > .2 else .35, .35)
	var j := PackedVector3Array(rest)
	for f in 5:
		var cu: float = _curl[2] if f == 0 else (_curl[0] if f == 1 else minf(_curl[1] + f * .02, 1.05)); var ax3 := Vector3(-.5, 1.0 if left else -1.0, 0).normalized() if f == 0 else Vector3(-1, 0, 0); var B := Basis.IDENTITY; var an: Array = [.30, .55, .60] if f == 0 else [1.05, 1.65, 1.0]
		for k in 3: B = B * Basis(ax3, an[k] * cu); j[CH[f][k + 1]] = j[CH[f][k]] + B * (rest[CH[f][k + 1]] - rest[CH[f][k]])
	for i in 26: j[i] = T * j[i]
	return j

func poll(origin: Node3D, dt: float) -> void:
	_p = {"trigger": trigger, "grip": grip, "ax": ax, "by": by, "click": click, "menu": menu, "stick": stick}
	if not sim.is_empty():
		trigger = sim.get("trigger", 0.0); grip = sim.get("grip", 0.0); stick = sim.get("stick", Vector2.ZERO); ax = sim.get("ax", false); by = sim.get("by", false); menu = sim.get("menu", false)
		if sim.has("aim"): aim.transform = sim.aim; grip_node.transform = (sim.aim as Transform3D) * Transform3D(Basis(Vector3.RIGHT, .75))
	else:
		trigger = aim.get_float("trigger"); grip = aim.get_float("grip"); stick = aim.get_vector2("primary"); ax = aim.is_button_pressed("ax_button"); by = aim.is_button_pressed("by_button"); click = aim.is_button_pressed("primary_click"); menu = aim.is_button_pressed("menu_button")
	if stick.length() < .14: stick = Vector2.ZERO
	var ht := XRServer.get_tracker("/user/hand_tracker/left" if left else "/user/hand_tracker/right") as XRHandTracker; var joints := ht != null and ht.has_tracking_data; bare = joints and ht.hand_tracking_source == XRHandTracker.HAND_TRACKING_SOURCE_UNOBSTRUCTED; glove.visible = joints or aim.get_has_tracking_data() or not sim.is_empty(); palm = grip_node.global_transform
	if joints or glove.visible:
		var O := origin.global_transform; var jt := PackedVector3Array()
		if joints: for i in 26: jt.append(ht.get_hand_joint_transform(i).origin)
		else: var c := cos(GRIP_TILT); var s := sin(GRIP_TILT); var m := -1.0 if left else 1.0; jt = _pose(O.affine_inverse() * palm * Transform3D(Basis(Vector3(0, -s * m, c * m), Vector3(m, 0, 0), Vector3(0, c, s)), Vector3(.031 * m, .022 * c, .022 * s)))
		_skin(jt); tip = O * jt[10]; if tool_mesh and tool_mesh.visible: var ab := aim.global_transform.basis; var hc := O * ((jt[13] + jt[18] + jt[6]) / 3.0) if joints else palm.origin; tool_mesh.global_transform = Transform3D(ab, hc - ab * Vector3(0, -.038, .006))
		if joints: palm = Transform3D(O.basis * ht.get_hand_joint_transform(0).basis, O * jt[0])
	# 맨손 가상 스틱: 핀치한 채 끌면 스틱이 된다
	if bare:
		var pl := origin.global_transform.affine_inverse() * palm.origin
		if trigger > .7 and not over_ui and grab_id == "" and held == null:
			if not _pinching: _pinching = true; _pinch0 = pl
			var cb: Basis = Basis(Vector3.UP, (origin as Player).cam.rotation.y).inverse(); var q := cb * (pl - _pinch0); stick = Vector2(clampf(q.x / .09, -1, 1), clampf(-q.z / .09, -1, 1)); if stick.length() < .22: stick = Vector2.ZERO
		else: _pinching = false
	var w := palm.origin; vel = vel.lerp((w - _lp) / maxf(dt, .001), .4); _lp = w

func hit(k: String) -> bool: ## 이번 프레임에 눌림
	if k == "trigger" or k == "grip": return get(k) > .6 and float(_p.get(k, 0.0)) <= .6
	return get(k) and not _p.get(k, false)
func released(k: String) -> bool: return get(k) < .4 and float(_p.get(k, 0.0)) >= .4
func flick() -> int: ## 스냅턴
	return int(signf(stick.x)) if absf(stick.x) > .7 and absf((_p.stick as Vector2).x) <= .7 else 0
func ray() -> Array: return [aim.global_position, -aim.global_transform.basis.z]
func buzz(a := .4, d := .04) -> void: if sim.is_empty(): aim.trigger_haptic_pulse("haptic", 0, a, d, 0)
func laser(l: float, on: bool) -> void: ## 메뉴 레이저. on = 메뉴에 닿아 있다
	las.visible = true; las.scale = Vector3(1, 1, l); _lm.albedo_color = Color(.35, .95, 1, .95) if on else Color(.35, .75, 1, .55); dot.scale = Vector3.ONE * 1.7
func active() -> bool: return aim.get_has_tracking_data() or not sim.is_empty()
