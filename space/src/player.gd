class_name Player
extends XROrigin3D
var cam: XRCamera3D
var L: Hand
var R: Hand
var vig: ShaderMaterial
var _v := 0.0
var vel := Vector3.ZERO
var eye_fix := 0.0
var hud: Node3D
var toast_l: Label3D
var info_l: Label3D
var _toasts: Array = []
var flat := false

func _ready() -> void:
	cam = XRCamera3D.new(); cam.near = .05; cam.far = 45000; add_child(cam); L = Hand.new(); add_child(L); L.setup(true, self); R = Hand.new(); add_child(R); R.setup(false, self)
	vig = U.shader_mat("res://shaders/vignette.gdshader", 120); var q := QuadMesh.new(); q.size = Vector2.ONE; var m := U.inst(cam, q, vig); U.always_visible(m)
	hud = Node3D.new(); add_child(hud); toast_l = U.label(hud, "", .034, Vector3(0, .16, -1.25), Color(.8, .95, 1)); toast_l.render_priority = 40; toast_l.no_depth_test = true; toast_l.outline_size = 10; toast_l.outline_modulate = Color(0, .05, .1, .7); toast_l.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM; toast_l.width = 1500; toast_l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	info_l = U.label(hud, "", .026, Vector3(0, -.36, -1.15), Color(.7, .95, 1, .9)); info_l.render_priority = 40; info_l.no_depth_test = true; info_l.outline_size = 8; info_l.outline_modulate = Color(0, .05, .1, .6)
	G.toast.connect(func(t: String, c: Color): _toasts.append([t, c, 5.0 + t.length() * .05]); if _toasts.size() > 4: _toasts.pop_front())

func tick(dt: float) -> void:
	L.poll(self, dt); R.poll(self, dt)
	vig.set_shader_parameter("amt", _v)
	hud.basis = Basis(hud.basis.get_rotation_quaternion().slerp(Basis(Vector3.UP, cam.rotation.y).get_rotation_quaternion() * Quaternion(Vector3.RIGHT, clampf(cam.rotation.x, -.7, .7) * .85), 1.0 - exp(-dt * 5.0))); hud.position = hud.position.lerp(cam.position, 1.0 - exp(-dt * 18.0))
	var s := ""; for t in _toasts: t[2] -= dt; s += t[0] + "\n"
	while not _toasts.is_empty() and _toasts[0][2] <= 0: _toasts.pop_front()
	toast_l.text = s.strip_edges(); if not _toasts.is_empty(): toast_l.modulate = _toasts[-1][1]

func vignette(on: float, dt: float) -> void: _v = U.damp(_v, on * G.opt("vignette"), 7.0, dt)
func flood(a: float, c := Color.BLACK) -> void: vig.set_shader_parameter("flood", a); vig.set_shader_parameter("col", c)

func place(head: Vector3, yaw := 0.0, keep_y := false) -> void:
	## 머리가 head에, 시선이 yaw를 향하도록 원점을 옮긴다. keep_y면 head.y를 바닥 높이로 본다
	basis = Basis(Vector3.UP, yaw - cam.rotation.y); var o := head - basis * cam.position; position = Vector3(o.x, head.y if keep_y else o.y, o.z); vel = Vector3.ZERO; reset_physics_interpolation()

func turn(a: float) -> void:
	var c := cam.global_position; rotate(Vector3.UP, a); position += c - cam.global_position

func head() -> Vector3: return cam.global_position
func head_yaw() -> Basis: return Basis(Vector3.UP, cam.global_rotation.y)
func move_vec() -> Vector3:
	var s := L.stick; return head_yaw() * Vector3(s.x, 0, -s.y)
