class_name VRPanel
extends Node3D
## 공중에 뜨는 터치 패널: SubViewport UI + 레이저/손끝 입력
var vp: SubViewport
var size_m := Vector2(1, .7)
var ui: Control
var quad: MeshInstance3D
var _down := false
var _last := Vector2.ZERO
var clickable := true

static func make(px: Vector2i, m: Vector2, hz := false) -> VRPanel:
	var p := VRPanel.new(); p.size_m = m; p.vp = SubViewport.new(); p.vp.size = px; p.vp.transparent_bg = true; p.vp.disable_3d = true; p.vp.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE if hz else SubViewport.UPDATE_DISABLED; p.add_child(p.vp)
	var q := QuadMesh.new(); q.size = m; var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; mt.albedo_texture = p.vp.get_texture(); mt.render_priority = 20; mt.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR; mt.cull_mode = BaseMaterial3D.CULL_DISABLED; p.quad = U.inst(p, q, mt); return p

func set_ui(c: Control) -> void:
	if ui: ui.queue_free()
	ui = c; vp.add_child(c); redraw()

func redraw() -> void: vp.render_target_update_mode = SubViewport.UPDATE_ONCE if vp.render_target_update_mode != SubViewport.UPDATE_WHEN_VISIBLE else SubViewport.UPDATE_WHEN_VISIBLE

func ray(o: Vector3, d: Vector3) -> Dictionary:
	if not is_visible_in_tree() or not clickable: return {}
	var i := global_transform.affine_inverse(); var a := i * o; var b := i.basis * d
	if absf(b.z) < 1e-5: return {}
	var t := -a.z / b.z
	if t < 0.0 or a.z < 0.0: return {}
	var h := a + b * t; var u := Vector2(h.x / size_m.x + .5, .5 - h.y / size_m.y)
	if u.x < 0 or u.y < 0 or u.x > 1 or u.y > 1: return {}
	return {"t": t, "uv": u, "p": global_transform * h}

func point(uv: Vector2, pressed: bool) -> void:
	var p := uv * Vector2(vp.size); var m := InputEventMouseMotion.new(); m.position = p; m.global_position = p; m.relative = p - _last; m.button_mask = MOUSE_BUTTON_MASK_LEFT if _down else 0; vp.push_input(m, true); _last = p
	if pressed != _down:
		_down = pressed; var b := InputEventMouseButton.new(); b.button_index = MOUSE_BUTTON_LEFT; b.pressed = pressed; b.position = p; b.global_position = p; b.button_mask = MOUSE_BUTTON_MASK_LEFT if pressed else 0; vp.push_input(b, true)

func leave() -> void:
	if _down: point(_last / Vector2(vp.size), false)
	var m := InputEventMouseMotion.new(); m.position = Vector2(-99, -99); vp.push_input(m, true)
