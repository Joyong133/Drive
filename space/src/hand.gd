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
var glove: MeshInstance3D
var bones: MultiMeshInstance3D
var over_ui := false
var vel := Vector3.ZERO
var _lp := Vector3.ZERO
var sim := {}                        # 개발용 입력 주입
var _pinch0 := Vector3.ZERO
var _pinching := false
var tool_mesh: Node3D
const BONES := [[1, 2], [2, 3], [3, 4], [4, 5], [1, 6], [6, 7], [7, 8], [8, 9], [9, 10], [1, 11], [11, 12], [12, 13], [13, 14], [14, 15], [1, 16], [16, 17], [17, 18], [18, 19], [19, 20], [1, 21], [21, 22], [22, 23], [23, 24], [24, 25]]

func setup(l: bool, origin: Node3D) -> void:
	left = l; var t := "left_hand" if l else "right_hand"; aim = XRController3D.new(); aim.tracker = t; aim.pose = "aim_pose"; origin.add_child(aim); grip_node = XRController3D.new(); grip_node.tracker = t; grip_node.pose = "grip_pose"; origin.add_child(grip_node)
	var c := Color(.9, .92, .96); var o := Color(.95, .5, .15); var m := MB.new(); var s := -1.0 if l else 1.0
	m.box(Vector3(0, 0, .03), Vector3(.045, .085, .095), c, Basis.IDENTITY, .018); m.cone(Vector3(0, -.005, .07), Vector3(0, -.01, .16), .04, .048, 12, c); m.torus(Vector3(0, -.008, .11), Basis.IDENTITY, .046, .007, 18, 6, o)
	for i in 4: var y := .032 - i * .021; m.path([Vector3(-s * .012, y, -.015), Vector3(-s * .014, y, -.055 + i * .003), Vector3(-s * .034, y, -.058 + i * .003), Vector3(-s * .04, y, -.03)] if i > 0 else [Vector3(-s * .01, y, -.015), Vector3(-s * .012, y, -.06), Vector3(-s * .016, y, -.098)], .0105, 7, c.darkened(.04 * i))
	m.path([Vector3(-s * .01, .035, .03), Vector3(-s * .03, .05, 0), Vector3(-s * .034, .046, -.035)], .012, 7, c)
	glove = m.add_to(grip_node, [_mat(), _mat(), _mat()], false)
	var cm := CapsuleMesh.new(); cm.radius = .5; cm.height = 2.0; cm.radial_segments = 8; cm.rings = 3; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = cm; mm.instance_count = BONES.size(); bones = MultiMeshInstance3D.new(); bones.multimesh = mm; var bm := StandardMaterial3D.new(); bm.albedo_color = c; bm.roughness = .7; bones.material_override = bm; origin.add_child(bones); bones.visible = false
	var b := MB.new(); b.cur = 1; b.cone(Vector3.ZERO, Vector3(0, 0, -1), .0016, .0006, 5, Color(.5, .85, 1), false, Color(.2, .4, .6)); var bmt := StandardMaterial3D.new(); bmt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; bmt.vertex_color_use_as_albedo = true; bmt.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; bmt.render_priority = 30; beam = U.inst(aim, b.build(), bmt); beam.visible = false
	var sp := SphereMesh.new(); sp.radius = .006; sp.height = .012; sp.radial_segments = 10; sp.rings = 5; var dm := StandardMaterial3D.new(); dm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; dm.albedo_color = Color(.6, .95, 1); dm.render_priority = 31; dm.no_depth_test = true; dm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; dot = U.inst(self, sp, dm); dot.top_level = true; dot.visible = false
	if not l:
		m = MB.new(); var d := Color(.16, .17, .2); m.box(Vector3(0, .02, -.05), Vector3(.05, .06, .2), c, Basis.IDENTITY, .015); m.box(Vector3(0, .055, -.02), Vector3(.03, .02, .12), o, Basis.IDENTITY, .006); m.cyl(Vector3(0, .02, -.15), Vector3(0, .02, -.24), .016, 10, d); m.torus(Vector3(0, .02, -.2), Basis.IDENTITY, .022, .005, 14, 5, o); m.cur = 1; m.cyl(Vector3(0, .02, -.24), Vector3(0, .02, -.243), .011, 10, Color(.4, .9, 1)); tool_mesh = Node3D.new(); aim.add_child(tool_mesh); m.add_to(tool_mesh, [_mat(), _emat(), _mat()], false); tool_mesh.visible = false

static func _mat() -> StandardMaterial3D: var m := StandardMaterial3D.new(); m.vertex_color_use_as_albedo = true; m.vertex_color_is_srgb = true; m.roughness = .65; m.cull_mode = BaseMaterial3D.CULL_DISABLED; return m
static func _emat() -> StandardMaterial3D: var m := _mat(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; return m

func poll(origin: Node3D, dt: float) -> void:
	_p = {"trigger": trigger, "grip": grip, "ax": ax, "by": by, "click": click, "menu": menu, "stick": stick}
	if not sim.is_empty():
		trigger = sim.get("trigger", 0.0); grip = sim.get("grip", 0.0); stick = sim.get("stick", Vector2.ZERO); ax = sim.get("ax", false); by = sim.get("by", false); menu = sim.get("menu", false)
		if sim.has("aim"): aim.transform = sim.aim; grip_node.transform = sim.aim
	else:
		trigger = aim.get_float("trigger"); grip = aim.get_float("grip"); stick = aim.get_vector2("primary"); ax = aim.is_button_pressed("ax_button"); by = aim.is_button_pressed("by_button"); click = aim.is_button_pressed("primary_click"); menu = aim.is_button_pressed("menu_button")
	if stick.length() < .14: stick = Vector2.ZERO
	var ht := XRServer.get_tracker("/user/hand_tracker/left" if left else "/user/hand_tracker/right") as XRHandTracker; var joints := ht != null and ht.has_tracking_data; bare = joints and ht.hand_tracking_source == XRHandTracker.HAND_TRACKING_SOURCE_UNOBSTRUCTED; bones.visible = joints; glove.visible = not joints and (aim.get_has_tracking_data() or not sim.is_empty())
	palm = grip_node.global_transform; tip = palm * Vector3(0, .032, -.1)
	if joints:
		var O := origin.global_transform; var jt := []; for i in 26: jt.append(ht.get_hand_joint_transform(i).origin)
		for i in BONES.size():
			var a: Vector3 = jt[BONES[i][0]]; var b: Vector3 = jt[BONES[i][1]]; var d := b - a; var l := maxf(d.length(), .004); var y := d / l; var x := y.cross(Vector3.FORWARD if absf(y.z) < .9 else Vector3.RIGHT).normalized(); var r := .024 if BONES[i][0] == 1 else .0205; bones.multimesh.set_instance_transform(i, Transform3D(Basis(x * r, y * (l * .5 + r * .5), x.cross(y) * r), (a + b) * .5))
		tip = O * jt[10]; palm = Transform3D(O.basis * ht.get_hand_joint_transform(0).basis, O * (jt[0] as Vector3))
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
func active() -> bool: return aim.get_has_tracking_data() or not sim.is_empty()
